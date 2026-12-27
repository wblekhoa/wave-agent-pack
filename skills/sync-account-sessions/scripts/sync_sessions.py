#!/usr/bin/env python3
"""Show one Claude account's Code sessions in another account of yours, on the same Mac.

  sync_sessions.py --list                        accounts on this Mac, read only
  sync_sessions.py --from A --to B               preview, copies nothing
  sync_sessions.py --from A --to B --apply       copy, after a backup
  sync_sessions.py --bring-back [--apply]        after a switch: from your other accounts to the signed-in one
  sync_sessions.py --prepare [--apply]           before a switch: to your other accounts, then says READY or NOT READY
  sync_sessions.py --verify                      are the records of the last copy still in place
  sync_sessions.py --undo BACKUP_DIR             put things back
  sync_sessions.py --old-backups 30 [--apply]    list backups older than 30 days, or move them to the Trash

--bring-back and --prepare use every account you agreed to and name the ones they left out. To save the user's
yes for two accounts, name both sides and add --agree copy, or --agree messages when running sessions may be messaged too. A and B are
the first 8 or more characters of an account id, or account/org. macOS only, not an Anthropic tool.
"""
import argparse, datetime, json, os, shlex, sys
import session_core as core

CONSENT = os.path.expanduser("~/.claude/sync-account-sessions.json")
REASONS = {"no-transcript": "its transcript is gone, so it could not open", "deleted": "deleted in the target account",
           "closed": "closed or deleted later in another of your accounts"}


def when(ms):
    return datetime.datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d %H:%M") if ms else "-"


def pick(all_orgs, key, target=False):
    hits = [o for o in all_orgs if o[0].startswith(key)] if len(key) >= 8 else []
    here = [o for o in hits if o[0] == core.active_org()]
    if target and here:
        return here[0]  # the app shows only the open organization, even when an older one holds more sessions
    used = [o for o in hits if o[2]]  # most accounts also have organization folders that never held a session
    hits = used if used else hits
    if len(hits) != 1:
        sys.exit(f"'{key}' matches {len(hits)} account folders. Run --list and give 8 or more characters, or account/org.")
    return hits[0]


def consent():
    """What the user agreed to: {"pairs": [[account/org, account/org]], "messages": [pairs]}. Unreadable means nothing agreed."""
    c = core.load(CONSENT)
    c = c if isinstance(c, dict) else {}
    ok = lambda key: [p for p in (c.get(key) if isinstance(c.get(key), list) else []) if isinstance(p, list) and len(p) == 2 and all(isinstance(x, str) for x in p)]
    return {"pairs": ok("pairs"), "messages": ok("messages")}


def save_consent(c):
    os.makedirs(os.path.dirname(CONSENT), exist_ok=True)
    core.write_atomic(CONSENT, json.dumps(c, indent=1).encode())


def other_sides(all_orgs, here, pairs):
    """(the accounts to use, did the user agree to them, used ones left out)."""
    used = [o for o in all_orgs if o[2] and o[0].split("/")[0] != here.split("/")[0]]
    known = [o for o in used if sorted([here, o[0]]) in pairs]
    if not used:
        sys.exit("No other account has used the Code tab on this Mac, so there is nothing to copy from or to.")
    return known or used, bool(known), [o for o in used if known and o not in known]


def one_of_each(runs, idx):
    """Several accounts can hold the same session. Keep the newest version, and none when another account closed it later:
    what is copied first into the signed-in account is never replaced there."""
    best = {}
    for i, run in enumerate(runs):
        for name, r in run["new"]:
            if name not in best or core.newer(r, best[name][1], idx):
                best[name] = (i, r)
    closed = {name for name, (i, r) in best.items() if not r.get("isArchived")
              # The app marks a deletion with the id of the session or of its conversation.
              and any(core.flips(run["src"], (None, {name: r} if name in run["src"][1] else {name: r, f"local_{r['cliSessionId']}.json": r}, 0, set()), idx)
                      for j, run in enumerate(runs) if j != i)}
    told, key = {name[:-5] for name in best}, lambda r: r.get("sessionId") or id(r)
    for i, run in enumerate(runs):
        mine = {name for name, (j, _) in best.items() if j == i}
        lost = [r for name, r in run["new"] if name in mine & closed]
        run["new"] = [(name, r) for name, r in run["new"] if name in mine - closed]
        kept = {id(r) for _, r in run["new"]}
        run["notes"] = [(r, cwd) for r, cwd in run["notes"] if id(r) in kept]
        run["skip"] = [(r, why) for r, why in run["skip"] if key(r) not in told] + [(r, "closed") for r in lost]
        told |= {key(r) for r, _ in run["skip"]}


def free_stamp(base):
    """Backups of one run share their first 15 characters, which is how core.verify() finds them all."""
    stamp, n = base, 2
    while os.path.exists(os.path.join(core.BACKUPS, core.BACKUP_PREFIX + stamp)):
        stamp, n = f"{base[:15]}-{n}", n + 1
    return stamp


def why_not(r, why):
    return REASONS[why] if why != "no-transcript" or r.get("cliSessionId") else "it has no conversation yet"


def readiness(here, there, idx, scheduled):
    """What is on disk now, not what a copy meant to write: (open sessions here, will show there, [(record, why not)], [not copied]).
    Not copied is only what another run can still fix."""
    total, shown, known, missing = 0, 0, [], []
    for name, r in here[1].items():
        if r.get("isArchived") or r.get("scheduledTaskId") and not scheduled:
            continue
        total += 1
        e = there[1].get(name)
        if (e or r).get("cliSessionId") not in idx:
            known.append((r, why_not(e or r, "no-transcript")))
        elif e is None and there[3] & {name, f"local_{r['cliSessionId']}.json"}:
            known.append((r, REASONS["deleted"]))
        elif e is None:
            if core.odd(os.path.join(core.ROOT, there[0], name)):
                known.append((r, "that account has a record of it that cannot be read"))
            else:
                missing.append(r)
        elif e.get("isArchived"):
            if core.archived_after(r, e, idx):
                known.append((r, "closed there later"))
            else:
                missing.append(r)
        elif e.get("cliSessionId") != r.get("cliSessionId") and core.newer(r, e, idx):
            if r.get("cliSessionId") in idx:
                missing.append(r)
            else:
                known.append((r, "its latest conversation is gone, an older one shows there"))
        else:
            shown += 1
    return total, shown, known, missing


def show_accounts(all_orgs, me):
    used = {o[0].split("/")[0] for o in all_orgs if o[2]}
    here = core.active_org()
    here = here if here in {o[0] for o in all_orgs} else me
    for path, recs, newest, _ in sorted(all_orgs, key=lambda o: -o[2]):
        if not newest and path.split("/")[0] in used and path != here:
            continue
        active = sum(1 for r in recs.values() if not r.get("isArchived") and not r.get("scheduledTaskId"))
        mark = "  <- signed in" if me and path.startswith(here) else ""
        print(f"{path}  {active} open of {len(recs)} records  last change {when(newest * 1000)}{mark}")
    if len({o[0].split("/")[0] for o in all_orgs}) < 2:
        print("Only one account has used the Code tab on this Mac, so there is nothing to copy.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--from", dest="src", metavar="ACCOUNT")
    ap.add_argument("--to", dest="dst", metavar="ACCOUNT")
    ap.add_argument("--bring-back", action="store_true")
    ap.add_argument("--prepare", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--agree", choices=["copy", "messages"], help="remember the user's yes for this pair, with --from and --to")
    ap.add_argument("--include-archived", action="store_true")
    ap.add_argument("--include-scheduled", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--undo", metavar="BACKUP_DIR")
    ap.add_argument("--old-backups", type=int, metavar="DAYS")
    a = ap.parse_args()
    short = a.bring_back or a.prepare
    if a.bring_back and a.prepare or short and (a.src or a.dst or a.list or a.verify or a.undo or a.old_backups is not None):
        ap.error("--bring-back and --prepare each stand alone, with --apply or the --include options only")
    if a.agree and not (a.src and a.dst):
        ap.error("--agree needs --from and --to")
    sys.stdout.reconfigure(errors="replace")  # a title can hold half an emoji
    if not os.path.isdir(core.ROOT):
        sys.exit(f"No {core.ROOT}. This works only with the Code tab of the Claude desktop app on macOS.")
    held = core.lock(wait=False) if a.apply or a.undo else core.lock(wait=True) if a.agree else True  # held until the process ends
    if not held:
        sys.exit("Another copy is running. Try again in a minute.")
    me = core.signed_in()

    if a.verify:
        runs = core.verify()
        if not runs:
            sys.exit("Nothing has been copied yet.")
        for r in runs:
            print(f"{r['dst']}: {r['written']} written, {r['same']} unchanged, {r['changed']} since updated by the app, {r['gone']} missing")
        return
    if a.old_backups is not None:
        paths = core.old_backups(max(a.old_backups, 0))
        print("\n".join(paths) or "No backup that old. The latest three are always kept.")
        if paths and a.apply:
            core.trash_backups(paths)
            print(f"Moved {len(paths)} backups to the Trash.")
        elif paths:
            print("Nothing moved. Add --apply to move these to the Trash.")
        return
    if a.undo:
        backup = core.read_backup(a.undo)
        if not backup:
            sys.exit(f"No manifest.json in {a.undo}.")
        # Before the refusal below: wanting to undo is reason enough to ask again.
        undone = [sorted([man["src"], man["dst"]]) for _, man in backup]
        c = consent()
        if any(p in undone for p in c["pairs"]):
            save_consent({key: [p for p in pairs if p not in undone] for key, pairs in c.items()})
            print("The next copy between these accounts asks first again.")
        if any(man["overwritten"] and me in ("", man["dst"].split("/")[0]) for _, man in backup):
            sys.exit("This backup holds replaced records of the account that is signed in, or the app does not say who is. Undo it while another account is signed in.")
        for r in core.undo(backup, stop=lambda: core.signed_in() != me):
            print(f"{r['dst']}: {len(r['back'])} records put back, {len(r['away'])} added records moved to the Trash")
            for name in r["kept"]:
                print(f"  left alone: {name} changed after that copy, or you switched accounts")
        print("If the app is open, quit it with Cmd+Q and open it again.")
        return

    all_orgs = core.orgs()
    if a.list or not (short or a.src and a.dst):
        show_accounts(all_orgs, me)
        if not a.list:
            sys.exit("Name both sides: --from ACCOUNT --to ACCOUNT.")
        return
    agreed, left_out = True, []
    if short:
        if not me:
            sys.exit("The app does not say which account is signed in. Name both sides: --from ACCOUNT --to ACCOUNT.")
        here = pick(all_orgs, me, target=True)
        sides = lambda org: "--from {} --to {}".format(*((org, here[0]) if a.bring_back else (here[0], org)))
        others, agreed, left_out = other_sides(all_orgs, here[0], consent()["pairs"])
        if a.bring_back:  # a refused account would otherwise come up on every run; before a switch it may be the next one
            quiet = [o for o in left_out if o[2] <= max(x[2] for x in others)]
            left_out = [o for o in left_out if o not in quiet]
            if quiet:
                print(f"Not included: {len(quiet)} older account folder{'s' if len(quiet) > 1 else ''} the user has not agreed to. --list shows them.")
        pairs = [(o, here) if a.bring_back else (here, o) for o in others]
    else:
        pairs = [(pick(all_orgs, a.src), pick(all_orgs, a.dst, target=True))]
    for src, dst in pairs:
        if src[0].split("/")[0] == dst[0].split("/")[0]:
            sys.exit("Both sides are the same account.")
        core.check_format(src)
        core.check_format(dst)

    keys = [sorted([src[0], dst[0]]) for src, dst in pairs]
    if a.agree:
        c = {key: [p for p in saved if p not in keys] for key, saved in consent().items()}
        c["pairs"] += keys
        if a.agree == "messages":
            c["messages"] += keys
        save_consent(c)

    c = consent()
    print("Messages to sessions: " + ("agreed" if all(k in c["pairs"] and k in c["messages"] for k in keys) else "ask the user first"))
    for o in left_out:
        print(f"Left out, the user has not agreed to it: {o[0]}  last change {when(o[2] * 1000)}\n"
              f"  On a yes: {sides(o[0])} --agree copy (or --agree messages)")
    idx = core.transcripts()
    runs = []
    for src, dst in pairs:
        new, upd, skip, notes, sched = core.plan(src, dst, idx, a.include_archived, a.include_scheduled)
        runs.append({"src": src, "dst": dst, "new": new, "upd": upd, "skip": skip, "notes": notes, "sched": sched,
                     "turn": core.flips(src, dst, idx)})
    if a.bring_back and len(runs) > 1:
        one_of_each(runs, idx)
    for run in runs:
        show(run, me, idx)
    if not agreed:
        print("Nothing copied: the user has not agreed to copies between these accounts yet. Ask which are theirs, whether to copy, and whether "
              "to message sessions. For each yes, save it with the line below (or with --agree messages). Then run this command again with --apply.\n"
              + "\n".join(f"  {sides(o[0])} --agree copy    last change {when(o[2] * 1000)}" for o in others))
        return
    if a.agree and not a.apply:
        print("Saved the yes. Nothing copied yet: run --bring-back --apply or --prepare --apply, which weighs all agreed accounts together.")
        return
    todo = [run for run in runs if run["new"] or run["upd"] or run["turn"]]
    if not todo:
        print("Nothing to copy.")
    elif not a.apply:
        print("Preview only. Add --apply to copy.")
    if not a.apply:
        return
    base, trouble = core.new_stamp(), None
    for run in todo:
        trouble = copy(run, me, idx, free_stamp(base))
        if trouble:
            break
    if a.prepare:
        if not say_ready(here[0], [dst[0] for _, dst in pairs], a.include_scheduled, trouble):
            sys.exit(1)
    elif trouble:
        sys.exit(trouble)
    if todo:
        print("Next: quit the Claude app with Cmd+Q and open it again, then run --verify. Quitting stops sessions that are running."
              if me and dst[0].split("/")[0] == me else "Next: the sessions show the next time you sign in to that account.")


def show(run, me, idx):
    """Print one source and target, and drop from the plan what must not be written into the signed-in account."""
    src, dst, new, upd, skip, turn = (run[k] for k in ("src", "dst", "new", "upd", "skip", "turn"))
    # The app keeps the signed-in account's records in memory and writes them back, so replacing one there can be lost
    # or can undo newer work. New records are safe: the app does not know them yet.
    open_target = not me or dst[0].split("/")[0] == me
    held_back = len(upd) + len([n for n in turn if n not in {x[0] for x in upd}]) if open_target else 0
    print(f"\nFrom {src[0]}\nTo   {dst[0]}{'  (signed in)' if me and open_target else ''}\n")
    for _, r in sorted(new, key=lambda x: -core.fresh(x[1], idx)):
        print(f"  + {when(core.fresh(r, idx))}  {r.get('title')}")
    if not open_target:
        for _, r, e in sorted(upd, key=lambda x: -core.fresh(x[1], idx)):
            print(f"  ~ {when(core.fresh(r, idx))}  {r.get('title')}  (target is at {when(core.fresh(e, idx))})")
        for name, shut in turn.items():
            print(f"  {'archive' if shut else 'reopen'}  {dst[1][name].get('title')}")
    for r, why in skip:
        print(f"  skipped  {r.get('title')}: {why_not(r, why)}")
    for r, cwd in run["notes"]:
        print(f"  note  {r.get('title')}: its folder is gone ({cwd}); it opens, but work there needs the folder")
    print(f"\n{len(new)} to add, {0 if open_target else len(upd)} to update, {0 if open_target else len(turn)} to archive or reopen, {len(skip)} skipped"
          + (f", {run['sched']} scheduled runs left out (--include-scheduled)" if run["sched"] else ""))
    if held_back:
        print(f"{held_back} existing records differ and stay as they are: "
              + ("the target account is signed in. To update them, sign in to the other account and run this again." if me
                 else "the app does not say which account is signed in."))
    if open_target:
        run["upd"], run["turn"] = [], {}


def copy(run, me, idx, stamp):
    """Write one plan and report it. Returns why the whole command must stop, or None."""
    done = core.apply(run["src"], run["dst"], run["new"], run["upd"], stamp, run["turn"], idx, stop=lambda: core.signed_in() != me)
    root = os.path.dirname(os.path.dirname(done["backup"]))
    print(f"\n{run['dst'][0]}: wrote {len(done['written'])} records: {len(done['added'])} added, {len(done['overwritten'])} replaced.")
    for name in done["busy"]:
        print(f"  not written: {name} is in use by the app. Run this again in a few minutes.")
    for name in done["odd"]:
        print(f"  not written: the target already has a {name} that this script cannot read. It was left alone.")
    print(f"Backup: {root}\nUndo:   python3 {shlex.quote(os.path.abspath(__file__))} --undo {shlex.quote(root)}")
    if done["stopped"]:
        return "Stopped early: the signed-in account changed. Run this again once you are signed in."
    if done["error"]:
        return f"Stopped early, {done['error']}. What was written before that is in place and can be undone."


def say_ready(here, targets, scheduled, trouble):
    now, idx, ok = {o[0]: o for o in core.orgs()}, core.transcripts(), True
    count = lambda n: f"{n} record{'s' if n > 1 else ''} of this account"
    unread = [f for f in core.record_files(os.path.join(core.ROOT, here)) if os.path.basename(f) not in now[here][1]]
    lost = [f for f in unread if core.odd(f)]
    half = len(unread) - len(lost)
    again = "Run this again in a few minutes."
    print()
    for t in targets:
        total, shown, known, missing = readiness(now[here], now[t], idx, scheduled)
        problem = trouble or (f"{len(missing)} of {total} open sessions are not there yet. {again}" if missing
                              else f"{count(half)} {'are' if half > 1 else 'is'} being written. {again}" if half
                              else f"none of the {total} open sessions can show there up to date." if total and not shown else None)
        ok = ok and not problem
        print(f"NOT READY for {t}: {problem}" if problem else f"READY: {shown} of {total} open sessions will show in {t}")
        for r in missing:
            print(f"  not there yet  {r.get('title')}")
        for r, why in known:
            print(f"  {'note' if 'shows there' in why else 'will not show'}  {r.get('title')}: {why}")
    if lost:
        print(f"{count(len(lost))} cannot be read and {'were' if len(lost) > 1 else 'was'} not counted.")
    return ok


if __name__ == "__main__":
    try:
        main()
    except core.FormatError as err:
        sys.exit(f"Stopped, nothing was written. {err}.\nThe Claude app may have changed its format; check for a newer version of this skill.")
    except OSError as err:
        sys.exit(f"Stopped: {err}")
