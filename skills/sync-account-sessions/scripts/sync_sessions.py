#!/usr/bin/env python3
"""Show one Claude account's Code sessions in another account of yours, on the same Mac.

  sync_sessions.py --list                        accounts on this Mac, read only
  sync_sessions.py --from A --to B               preview, copies nothing
  sync_sessions.py --from A --to B --apply       copy, after a backup
  sync_sessions.py --bring-back [--apply]        after a switch: from your other account to the signed-in one
  sync_sessions.py --prepare [--apply]           before a switch: from the signed-in account to your other one
  sync_sessions.py --verify                      are the records of the last copy still in place
  sync_sessions.py --undo BACKUP_DIR             put things back
  sync_sessions.py --old-backups 30 [--apply]    list backups older than 30 days, or move them to the Trash

--bring-back and --prepare find the other account themselves. Their --apply works only between two accounts you agreed to: the
first copy names both sides and adds --agree copy, or --agree messages when running sessions may be messaged too. A and B are the first 8 or more characters of an account id, or account/org. macOS only, not an Anthropic tool.
"""
import argparse, datetime, json, os, shlex, sys
import session_core as core

CONSENT = os.path.expanduser("~/.claude/sync-account-sessions.json")
REASONS = {"no-transcript": "its transcript is gone, so it could not open", "deleted": "deleted in the target account"}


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


def other_side(all_orgs, here, pairs):
    me = here.split("/")[0]
    used = [o for o in all_orgs if o[2] and o[0].split("/")[0] != me]
    known = [o for o in used if sorted([here, o[0]]) in pairs]
    if not used:
        sys.exit("No other account has used the Code tab on this Mac, so there is nothing to copy from or to.")
    hits = known or used
    # An account nobody agreed to, with newer work than the agreed one, may be the one the user means.
    if len(hits) > 1 or any(o[2] > hits[0][2] for o in used):
        sys.exit("More than one other account or organization is possible. Ask the user which one, then name both sides with --from and --to:\n"
                 + "\n".join(f"  {o[0]}  last change {when(o[2] * 1000)}" for o in used))
    return hits[0]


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
    ap.add_argument("--agree", choices=["copy", "messages"], help="remember the user's yes for this pair, with --from --to --apply")
    ap.add_argument("--include-archived", action="store_true")
    ap.add_argument("--include-scheduled", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--undo", metavar="BACKUP_DIR")
    ap.add_argument("--old-backups", type=int, metavar="DAYS")
    a = ap.parse_args()
    short = a.bring_back or a.prepare
    if a.bring_back and a.prepare or short and (a.src or a.dst or a.list or a.verify or a.undo or a.old_backups is not None):
        ap.error("--bring-back and --prepare each stand alone, with --apply or the --include options only")
    if a.agree and not (a.src and a.dst and a.apply):
        ap.error("--agree needs --from, --to and --apply")
    sys.stdout.reconfigure(errors="replace")  # a title can hold half an emoji
    if not os.path.isdir(core.ROOT):
        sys.exit(f"No {core.ROOT}. This works only with the Code tab of the Claude desktop app on macOS.")
    held = core.lock(wait=False) if a.apply or a.undo else True  # held until the process ends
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
    first = False
    if short:
        if not me:
            sys.exit("The app does not say which account is signed in. Name both sides: --from ACCOUNT --to ACCOUNT.")
        c = consent()
        here = pick(all_orgs, me, target=True)
        there = other_side(all_orgs, here[0], c["pairs"])
        src, dst = (there, here) if a.bring_back else (here, there)
        pair = sorted([src[0], dst[0]])
        first = pair not in c["pairs"]
    else:
        src = pick(all_orgs, a.src)
        dst = pick(all_orgs, a.dst, target=True)
    if src[0].split("/")[0] == dst[0].split("/")[0]:
        sys.exit("Both sides are the same account.")
    core.check_format(src)
    core.check_format(dst)

    if a.agree:
        c, pair = consent(), sorted([src[0], dst[0]])
        c = {key: [p for p in pairs if p != pair] for key, pairs in c.items()}
        c["pairs"].append(pair)
        if a.agree == "messages":
            c["messages"].append(pair)
        save_consent(c)

    c, pair = consent(), sorted([src[0], dst[0]])
    print("Messages to sessions: " + ("agreed" if pair in c["pairs"] and pair in c["messages"] else "ask the user first"))
    idx = core.transcripts()
    new, upd, skip, notes, sched = core.plan(src, dst, idx, a.include_archived, a.include_scheduled)
    turn = core.flips(src, dst, idx)
    # The app keeps the signed-in account's records in memory and writes them back, so replacing one there can be lost
    # or can undo newer work. New records are safe: the app does not know them yet.
    open_target = not me or dst[0].split("/")[0] == me
    held_back = len(upd) + len([n for n in turn if n not in {x[0] for x in upd}]) if open_target else 0
    print(f"From {src[0]}\nTo   {dst[0]}{'  (signed in)' if me and open_target else ''}\n")
    for _, r in sorted(new, key=lambda x: -core.fresh(x[1], idx)):
        print(f"  + {when(core.fresh(r, idx))}  {r.get('title')}")
    if not open_target:
        for _, r, e in sorted(upd, key=lambda x: -core.fresh(x[1], idx)):
            print(f"  ~ {when(core.fresh(r, idx))}  {r.get('title')}  (target is at {when(core.fresh(e, idx))})")
        for name, shut in turn.items():
            print(f"  {'archive' if shut else 'reopen'}  {dst[1][name].get('title')}")
    for r, why in skip:
        print(f"  skipped  {r.get('title')}: {REASONS[why]}")
    for r, cwd in notes:
        print(f"  note  {r.get('title')}: its folder is gone ({cwd}); it opens, but work there needs the folder")
    print(f"\n{len(new)} to add, {0 if open_target else len(upd)} to update, {0 if open_target else len(turn)} to archive or reopen, {len(skip)} skipped"
          + (f", {sched} scheduled runs left out (--include-scheduled)" if sched else ""))
    if held_back:
        print(f"{held_back} existing records differ and stay as they are: "
              + ("the target account is signed in. To update them, sign in to the other account and run this again." if me
                 else "the app does not say which account is signed in."))
    if open_target:
        upd, turn = [], {}
    if first:
        print("Nothing copied: the user has not agreed to copies between these two accounts yet. Ask whether both are theirs, whether to copy, "
              f"and whether to message sessions. On a yes: --from {src[0]} --to {dst[0]} --apply --agree copy (or --agree messages).")
        return
    if not (new or upd or turn):
        print("Nothing to copy.")
        return
    if not a.apply:
        print("Preview only. Add --apply to copy.")
        return
    done = core.apply(src, dst, new, upd, core.new_stamp(), turn, idx,
                      stop=lambda: core.signed_in() != me)
    root = os.path.dirname(os.path.dirname(done["backup"]))
    print(f"\nWrote {len(done['written'])} records: {len(done['added'])} added, {len(done['overwritten'])} replaced.")
    for name in done["busy"]:
        print(f"  not written: {name} is in use by the app. Run this again in a few minutes.")
    for name in done["odd"]:
        print(f"  not written: the target already has a {name} that this script cannot read. It was left alone.")
    if done["stopped"]:
        print("Stopped early: the signed-in account changed. Run this again once you are signed in.")
    print(f"Backup: {root}\nUndo:   python3 {shlex.quote(os.path.abspath(__file__))} --undo {shlex.quote(root)}")
    if done["error"]:
        sys.exit(f"Stopped early, {done['error']}. What was written before that is in place and can be undone.")
    print("Next: quit the Claude app with Cmd+Q and open it again, then run --verify. Quitting stops sessions that are running."
          if me and dst[0].split("/")[0] == me else "Next: the sessions show the next time you sign in to that account.")


if __name__ == "__main__":
    try:
        main()
    except core.FormatError as err:
        sys.exit(f"Stopped, nothing was written. {err}.\nThe Claude app may have changed its format; check for a newer version of this skill.")
    except OSError as err:
        sys.exit(f"Stopped: {err}")
