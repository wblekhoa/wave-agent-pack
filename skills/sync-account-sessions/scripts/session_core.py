"""Rules for copying Claude Code session records between accounts in the Claude desktop app on one Mac.

Returns data and prints nothing, so more than one command line can share it. Python 3.9, standard library only.

The app keeps one record per session at <ROOT>/<account>/<org>/local_<id>.json and leaves deleted_<id> behind when a
session is deleted. Transcripts live in ~/.claude/projects and are shared by every account; nothing here writes to them.
The format is not documented by Anthropic, so check_format() refuses records that no longer look as expected.
"""
import datetime, fcntl, glob, hashlib, json, os, re, shutil, time

ROOT = os.path.expanduser("~/Library/Application Support/Claude/claude-code-sessions")
BACKUPS = os.path.dirname(ROOT)
PROJECTS = os.path.expanduser("~/.claude/projects")
TRASH = os.path.expanduser("~/.Trash")
CACHE = os.path.expanduser("~/Library/Caches/sync-account-sessions.json")
CONFIG = os.path.join(BACKUPS, "config.json")
LOCK = os.path.expanduser("~/Library/Caches/sync-account-sessions.lock")
BACKUP_PREFIX = "claude-code-sessions-backup-"
FIELDS = ("cliSessionId", "cwd", "title", "isArchived", "scheduledTaskId", "lastActivityAt", "archiveSetAtMs", "sessionId")
SLACK_MS = 1000
DELETE_SLACK_MS = 5 * 60 * 1000  # a transcript still gets its last lines after its session is deleted
KEEP_BACKUPS = 3
MIN_ODD = 3  # one or two odd records prove nothing
HALF_WRITTEN_S = 10 * 60


class FormatError(Exception):
    """The records on disk do not look like the ones these rules were written for."""


def load(f):
    try:
        with open(f) as fh:
            return json.load(fh)
    except Exception:
        return None


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def write_atomic(path, data, mtime_ns=None, ready=lambda: True):
    """A reader (the app, a parallel run) sees the old file or the new one, never half of it. Always private to the user.
    ready() is asked last, once the slow part is done; false leaves path as it is. Returns whether path was written."""
    tmp = os.path.join(os.path.dirname(path), f".sync-tmp-{os.getpid()}-{os.path.basename(path)}")
    try:
        with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        if mtime_ns is not None:
            os.utime(tmp, ns=(mtime_ns, mtime_ns))
        if not ready():
            return False
        os.replace(tmp, path)
        return True
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def lock(wait):
    """One writer at a time: a background copy and a manual one must not interleave. None = busy."""
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    fh = open(LOCK, "w")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | (0 if wait else fcntl.LOCK_NB))
        return fh
    except BlockingIOError:
        fh.close()
        return None


def signed_in():
    """Id of the account the app last had signed in, or "" when it does not say."""
    return (load(CONFIG) or {}).get("lastKnownAccountUuid") or ""


def active_org():
    """account/org the app has open; an account can have several organizations."""
    return f"{signed_in()}/{(load(CONFIG) or {}).get('lastActiveOrgUuid')}"


def readable(r):
    """A field of another type would break the comparisons below, so such a record counts as unreadable and is left alone."""
    kinds = {"lastActivityAt": (int, float), "archiveSetAtMs": (int, float), "cliSessionId": str, "cwd": str}
    return isinstance(r, dict) and bool(r) and all(r.get(k) is None or isinstance(r[k], kind) for k, kind in kinds.items())


def odd(path):
    """Something these rules cannot judge and that waiting will not fix, unlike a record the app is writing right now."""
    if os.path.islink(path) or not os.path.isfile(path):
        return os.path.lexists(path)
    r = load(path)
    return not readable(r) if r is not None else time.time() - os.path.getmtime(path) > HALF_WRITTEN_S


def metas(files):
    """{path: the few fields the rules need, plus "_sig", the file as it was when read}. Records can be ~1 MB each, so a cache keyed by mtime+size re-reads only changed ones."""
    cache = load(CACHE) or {}
    out, fresh_cache = {}, {}
    for f in files:
        try:
            st = os.stat(f)
        except OSError:
            continue  # deleted by the app since it was listed
        key = f"{st.st_mtime_ns}:{st.st_size}"
        hit = cache.get(f)
        if hit and hit[0] == key and len(hit[1] or FIELDS) == len(FIELDS):  # a record cached before a field was added is read again
            meta = hit[1]
        else:
            r = load(f)
            meta = {k: r.get(k) for k in FIELDS} if readable(r) else None
        if meta:
            out[f] = {**meta, "_sig": (st.st_ino, st.st_mtime_ns, st.st_size)}
            fresh_cache[f] = [key, meta]
    try:
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        write_atomic(CACHE, json.dumps(fresh_cache).encode())
    except OSError:
        pass  # cache is only a speed-up
    return out


def record_files(d):
    return [f for f in glob.glob(os.path.join(d, "local_*.json")) if not os.path.islink(f)]


def orgs():
    """[(account/org path, records{basename: meta}, newest file mtime, tombstoned basenames)]. Links are not followed."""
    dirs = [d for d in sorted(glob.glob(os.path.join(ROOT, "*", "*")))
            if os.path.isdir(d) and not os.path.islink(d) and not os.path.islink(os.path.dirname(d))]
    listed = {d: record_files(d) for d in dirs}
    meta = metas([f for files in listed.values() for f in files])
    out = []
    for d, files in listed.items():
        recs = {os.path.basename(f): meta[f] for f in files if f in meta}
        newest = max((os.path.getmtime(f) for f in files if os.path.exists(f)), default=0)
        dead = {f"local_{os.path.basename(f)[8:]}.json" for f in glob.glob(os.path.join(d, "deleted_*"))}
        out.append((os.path.relpath(d, ROOT), recs, newest, dead))
    return out


def check_format(org):
    """Stop before writing when an app update changed the records. Looks only at the fields the rules use:
    records hold about 120 others that come and go with every release."""
    files = len(record_files(os.path.join(ROOT, org[0])))
    if files - len(org[1]) >= MIN_ODD and len(org[1]) * 2 < files:
        raise FormatError(f"{org[0]}: only {len(org[1])} of {files} records could be read")
    recent = sorted(org[1].items(), key=lambda x: -(x[1].get("lastActivityAt") or 0))[:20]
    good = [n for n, r in recent if r.get("lastActivityAt") and r.get("sessionId") in (None, n[:-5])]
    if len(recent) - len(good) >= MIN_ODD and len(good) * 2 < len(recent):
        raise FormatError(f"{org[0]}: {len(recent) - len(good)} of the {len(recent)} latest records have an unknown shape")
    # A session that was opened but never used has no conversation yet, so only a long row of them means the field is gone.
    if len(recent) == 20 and not any(r.get("cliSessionId") for _, r in recent):
        raise FormatError(f"{org[0]}: the 20 latest records have an unknown shape")


def transcripts():
    """{cliSessionId: transcript mtime in ms}, built once instead of one glob per record."""
    idx = {}
    for f in glob.glob(os.path.join(PROJECTS, "*", "*.jsonl")):
        try:
            idx[os.path.basename(f)[:-6]] = int(os.path.getmtime(f) * 1000)
        except OSError:
            pass
    return idx


def fresh(rec, idx):
    # lastActivityAt alone lags: a session continued later can keep an old lastActivityAt while its transcript grows.
    return max(rec.get("lastActivityAt") or 0, idx.get(rec.get("cliSessionId"), 0))


def newer(r, e, idx):
    # Two records on one transcript would tie on its mtime, so only their own last activity can tell them apart.
    if r.get("cliSessionId") == e.get("cliSessionId"):
        return (r.get("lastActivityAt") or 0) > (e.get("lastActivityAt") or 0) + SLACK_MS
    return fresh(r, idx) > fresh(e, idx) + SLACK_MS


def state_at(r):
    return max(r.get("archiveSetAtMs") or 0, r.get("lastActivityAt") or 0)


def archived_after(r, e, idx):
    """Open or archived when two accounts disagree: the latest change wins, and work after an archive reopens the session.
    A tie stays archived: old copies carry no archive time.
    An open record on its own conversation also counts that transcript; a shared one is written to after archiving too."""
    if bool(r.get("isArchived")) == bool(e.get("isArchived")):
        return bool(r.get("isArchived"))
    shut, opened = (r, e) if r.get("isArchived") else (e, r)
    own = opened.get("cliSessionId") != shut.get("cliSessionId")
    return max(state_at(opened), fresh(opened, idx) if own else 0) <= state_at(shut)


def tombstone(org, name):
    return os.path.join(ROOT, org, f"deleted_{name[6:-5]}")


def flips(src, dst, idx):
    """{record name: archived?} for sessions whose open/archived state in dst is out of date.
    A session deleted in src is archived in dst, never deleted."""
    out = {}
    for name, e in dst[1].items():
        r = src[1].get(name)
        if e.get("scheduledTaskId"):
            continue
        if r:
            want = archived_after(r, e, idx)
        elif name in src[3] and not e.get("isArchived"):
            at = os.path.getmtime(tombstone(src[0], name)) * 1000
            want = at >= state_at(e) and at + DELETE_SLACK_MS >= fresh(e, idx)
        else:
            continue
        if want != bool(e.get("isArchived")):
            out[name] = want
    return out


def turned_at(src, name):
    r = src[1].get(name)
    return state_at(r) if r else int(os.path.getmtime(tombstone(src[0], name)) * 1000)


def with_state(rec, archived, at):
    return json.dumps({**rec, "isArchived": archived, "archiveSetAtMs": at}, separators=(",", ":")).encode()


def on_disk(org, names):
    return {name: bool((load(os.path.join(ROOT, org, name)) or {}).get("isArchived")) for name in names}


def reindex(org, archived):
    """Bring archived-sessions.idx in step with {record name: archived?}: the app loads the ids in it later than the rest."""
    path = os.path.join(ROOT, org, "archived-sessions.idx")
    idx = load(path)
    if not isinstance(idx, dict) or not isinstance(idx.get("archived"), list):
        return  # no index, or a format this script does not know: the app builds its own
    ids = set(idx["archived"])
    for name, shut in archived.items():
        (ids.add if shut else ids.discard)(name[:-5])
    if ids != set(idx["archived"]):
        write_atomic(path, json.dumps({**idx, "archived": sorted(ids)}, separators=(",", ":")).encode())


def plan(src, dst, idx, include_archived=False, include_scheduled=False):
    """(new [(name, record)], updated [(name, record, record in dst)], skipped [(record, why)],
    missing folders [(record, cwd)], number of scheduled runs left out). why: "no-transcript" or "deleted"."""
    new, upd, skip, notes = [], [], [], []
    sched = 0
    for name, r in src[1].items():
        e = dst[1].get(name)
        if r.get("isArchived") and not include_archived and (e is None or e.get("isArchived") or not archived_after(r, e, idx)):
            continue  # an archived session is only worth copying when it closes one that is still open in dst
        if r.get("scheduledTaskId") and not include_scheduled:
            sched += 1  # every scheduled run is a session of its own; copying them all would bury the sidebar
            continue
        if r.get("cliSessionId") not in idx:
            skip.append((r, "no-transcript"))
            continue
        if e is None and dst[3] & {name, f"local_{r['cliSessionId']}.json"}:
            skip.append((r, "deleted"))
            continue
        if e is None:
            new.append((name, r))
        elif newer(r, e, idx):
            upd.append((name, r, e))
        else:
            continue
        if r.get("cwd") and not os.path.isdir(r["cwd"]):
            notes.append((r, r["cwd"]))
    return new, upd, skip, notes, sched


def new_stamp():
    """Runs chained in one shell line can share a second; a shared folder let the later manifest replace the earlier one."""
    base = f"{datetime.datetime.now():%Y%m%d-%H%M%S}"
    stamp, n = base, 2
    while os.path.exists(os.path.join(BACKUPS, BACKUP_PREFIX + stamp)):
        stamp, n = f"{base}-{n}", n + 1
    return stamp


def backup_dir(stamp, org):
    """Records hold titles, folders and connector settings, so a backup is as private as the original."""
    path = os.path.join(BACKUPS, BACKUP_PREFIX + stamp)
    for part in ("", *org.split("/")):
        path = os.path.join(path, part) if part else path
        os.makedirs(path, mode=0o700, exist_ok=True)
    return path


def signature(path):
    try:
        st = os.stat(path)
    except FileNotFoundError:
        return None
    return st.st_ino, st.st_mtime_ns, st.st_size


def apply(src, dst, new, upd, stamp, turn, idx, stop=lambda: False):
    """Write the plan into dst, saving first what gets replaced. A record is written only if it is still the file the plan
    was made from. stop() is asked right before each write; true ends the run.
    {"backup", "written", "added", "overwritten", "busy", "odd", "stopped", "error"}. busy clears up by itself, odd does not."""
    dst_dir = os.path.join(ROOT, dst[0])
    bk = backup_dir(stamp, dst[0])
    man = {"dst": dst[0], "src": src[0], "at": stamp, "added": [], "overwritten": [], "sha256": {}}
    save = lambda: write_atomic(os.path.join(bk, "manifest.json"), json.dumps(man, indent=1).encode())
    save()
    todo = {name: None for name, _ in new}
    todo.update({name: (archived_after(r, e, idx), state_at(e)) for name, r, e in upd})
    whole = set(todo)
    todo.update({name: (shut, turned_at(src, name)) for name, shut in turn.items() if name not in whole})
    busy, strange, stopped, error = [], [], False, None
    for name, state in todo.items():
        source, target = os.path.join(ROOT, src[0], name), os.path.join(dst_dir, name)
        read = source if name in whole else target
        planned = dst[1].get(name, {}).get("_sig")
        try:
            if signature(target) != planned or os.path.islink(target):
                (strange if planned is None and odd(target) else busy).append(name)  # written since the plan: its version is newer
                continue
            mtime_ns = os.stat(read).st_mtime_ns if name in whole else None
            with open(read, "rb") as fh:
                data = fh.read()
            rec = json.loads(data)
            old = None
            if planned:
                with open(target, "rb") as fh:
                    old = fh.read()
        except (OSError, ValueError):
            busy.append(name)  # the app is rewriting it
            continue
        if state and state[0] != bool(rec.get("isArchived")):
            data = with_state(rec, *state)

        def ready():
            nonlocal stopped
            stopped = stop()
            return not stopped and signature(target) == planned

        kind, wrote = "added" if old is None else "overwritten", False
        try:
            if old is not None:
                write_atomic(os.path.join(bk, name), old, planned[1])
            man[kind].append(name)
            man["sha256"][name] = hashlib.sha256(data).hexdigest()
            save()  # before the target, so a run that dies here can still be undone
            wrote = write_atomic(target, data, mtime_ns, ready)
        except OSError as err:
            error = f"{name}: {err}"  # a full disk or a lost permission would fail for the rest as well
        if not wrote:
            if name in man["sha256"]:
                man[kind].remove(name)
                del man["sha256"][name]
            try:
                save()
            except OSError:
                pass  # the manifest then names a record that was not written; undo sees its content differs and leaves it alone
            if stopped or error:
                break
            busy.append(name)
    if not stopped and not stop():
        try:
            reindex(dst[0], on_disk(dst[0], man["sha256"]))
        except OSError as err:
            error = error or f"archived-sessions.idx: {err}"
    return {"backup": bk, "written": list(man["sha256"]), "added": man["added"], "overwritten": man["overwritten"],
            "busy": busy, "odd": strange, "stopped": stopped, "error": error}


def manifests():
    return sorted(glob.glob(os.path.join(BACKUPS, BACKUP_PREFIX + "*", "*", "*", "manifest.json")))


def verify():
    """Are the records of the last manual run still the bytes it wrote? [{"dst", "written", "same", "changed", "gone"}]
    changed is normal once the session has been opened again."""
    ms = [m for m in (load(x) or {} for x in manifests()) if m.get("sha256") is not None and not m.get("mirror")]
    # Stamps are YYYYmmdd-HHMMSS plus an optional -N for runs in the same second; check that whole second together.
    last = max((m["at"][:15] for m in ms), default=None)
    out = []
    for man in [m for m in ms if m["at"][:15] == last]:
        r = {"dst": man["dst"], "written": len(man["sha256"]), "same": 0, "changed": 0, "gone": 0}
        for name, h in man["sha256"].items():
            p = os.path.join(ROOT, man["dst"], name)
            r["gone" if not os.path.exists(p) else "same" if sha(p) == h else "changed"] += 1
        out.append(r)
    return out


def read_backup(bk_root):
    """[(manifest path, manifest)]. A manifest names files to write, so one that points outside the records is refused."""
    bk_root = os.path.abspath(os.path.expanduser(bk_root))
    out = []
    for m in sorted(glob.glob(os.path.join(bk_root, "*", "*", "manifest.json"))):
        man = load(m)
        try:
            names, hashes = man["overwritten"] + man["added"], man["sha256"]
            ok = all(re.fullmatch(r"local_[^/]+\.json", n) and hashes[n] for n in names) \
                and man["dst"] == os.path.relpath(os.path.dirname(m), bk_root) and man["src"] and re.fullmatch(r"[\d-]+", man["at"])
        except (TypeError, KeyError):
            ok = False
        if not ok:
            raise FormatError(f"{m}: not a manifest written by this tool")
        out.append((m, man))
    return out


def undo(backup, stop=lambda: False):
    """Put back only what is still exactly what that run wrote; a record changed since then holds newer work and stays.
    stop() is asked right before a record is put back; true leaves that record.
    backup comes from read_backup(). Added records go to the Trash. [{"dst", "src", "back", "away", "kept"}], each a list of names."""
    out = []
    for m, man in backup:
        d, r = os.path.join(ROOT, man["dst"]), {"dst": man["dst"], "src": man["src"], "back": [], "away": [], "kept": []}
        for name in man["overwritten"] + man["added"]:
            target = os.path.join(d, name)
            if not os.path.exists(target):
                continue
            saved = os.path.join(os.path.dirname(m), name)
            if sha(target) != man["sha256"].get(name) or name in man["overwritten"] and not os.path.exists(saved):
                r["kept"].append(name)
            elif name in man["overwritten"]:
                with open(saved, "rb") as fh:
                    put = write_atomic(target, fh.read(), ready=lambda: not stop() and sha(target) == man["sha256"][name])
                r["back" if put else "kept"].append(name)
            else:
                os.makedirs(TRASH, exist_ok=True)
                shutil.move(target, os.path.join(TRASH, f"{name}.{man['at']}"))
                r["away"].append(name)
        reindex(man["dst"], on_disk(man["dst"], man["overwritten"] + man["added"]))
        out.append(r)
    return out


def old_backups(days):
    """Backup folders written by this tool more than `days` ago, oldest first. The latest KEEP_BACKUPS always stay."""
    mine = sorted({os.path.dirname(os.path.dirname(os.path.dirname(m))) for m in manifests()})
    limit = datetime.datetime.now() - datetime.timedelta(days=days)
    out = []
    for path in mine[:-KEEP_BACKUPS]:
        try:
            at = datetime.datetime.strptime(os.path.basename(path)[len(BACKUP_PREFIX):][:15], "%Y%m%d-%H%M%S")
        except ValueError:
            continue
        if at < limit and not os.path.islink(path):
            out.append(path)
    return out


def trash_backups(paths):
    os.makedirs(TRASH, exist_ok=True)
    for path in paths:
        shutil.move(path, os.path.join(TRASH, os.path.basename(path)))
