---
name: audit-codex-storage
description: Use when Codex or ChatGPT itself takes too much disk or memory - ~/.codex is unexpectedly large, Codex sessions, worktrees or generated media need cleanup, or the app uses excessive memory. Lists sizes read-only and stops before any change. Not for a full Mac disk in general, other apps, or project folders.
---

# Audit Codex Storage

Audit first, preserve resumability, and separate disk pressure from process memory. Never infer that old or large data is disposable.

## Workflow

1. Resolve `CODEX_HOME` as `${CODEX_HOME:-$HOME/.codex}`. Read its `AGENTS.md` if there is one. Do not install dependencies or modify product repositories.
2. Run the bundled read-only audit:

```bash
python3 <skill-dir>/scripts/audit_codex_storage.py \
  --root "${CODEX_HOME:-$HOME/.codex}" --strict
```

It lists category sizes, the largest files, free disk space and Codex/ChatGPT RSS. With `--strict` it exits 1 on high or critical pressure after printing a valid report. Read its marks literally:

- `at least` means part of that category could not be read. The rest is unknown, not zero.
- `Could not be read` names those folders and files. Report them.
- Processes are listed by program name, plus the script file name for an interpreter such as node, because command lines can hold secrets. Do not print full command lines yourself.
- Reclaimable is always 0 B. Do not invent deletion candidates from the largest-file list.

3. Read [references/decision-model.md](references/decision-model.md) before proposing any mutation.
4. Present a review list: item, size, what it holds, what would be lost, and what still has to be checked. Use task tools to ask the owning task about closure when available. Treat errors, missing titles, age, and size as review signals, never deletion proof.
5. Stop there unless the user picks exact items. For each picked item, check that it is unchanged since the audit and not in use, prefer Codex's own archive or delete control, and name the one path. Never broaden approval from one item or category to another.
6. Re-run the audit and report logical reduction, filesystem free-space change, and anything retained.

### If this machine has a retention planner

Some owners keep their own planner. This package does not include one and does not need one. Only when both `$CODEX_HOME/scripts/storage_retention.py` and `$CODEX_HOME/storage-retention.toml` exist, read them, then run its audit after step 2:

```bash
python3 "$CODEX_HOME/scripts/storage_retention.py" audit --strict
```

Read the generated JSON plan even when strict mode exits non-zero. Report the exact `high` or `critical` evidence, plan path, and hash. Inspect `execute_pending`, `manual_review`, `archived_review`, and `cold_review` items individually. Apply only explicitly approved action IDs from a fresh, unchanged, hash-bound plan, and report the receipt paths.

## Hard Gates

- Never delete an entire task to remove heavy artifacts inside it.
- Never delete raw/paginated sessions, archived sessions, cold archives, SQLite history, or generated media based only on age or size.
- Never treat `execute_pending` as trash.
- Never run `rm -rf`, wildcard deletion, broad `find -delete`, manual database surgery, or unplanned move/quarantine/purge.
- Never claim disk cleanup fixes RAM. Compare equivalent idle workloads and investigate sustained RSS growth separately.
- Stop before mutation unless the current user explicitly approves the exact item or plan action.

## Required Report

Report gate and exit code; disk/root pressure; category sizes; what could not be read; the review list; current process RSS; executed actions; reclaimed bytes; and what was retained and why.

With a planner, add action counts/bytes, every pending/manual item, plan path/hash, and receipts.

## Verification

Run the skill's tests after changing its helper:

```bash
python3 -m unittest discover -s <skill-dir>/tests -p 'test_*.py' -v
python3 <skill-dir>/scripts/audit_codex_storage.py --help
```
