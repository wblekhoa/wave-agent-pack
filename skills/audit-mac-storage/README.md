# Audit Mac Storage

Shows what takes space on a Mac, sorts it by how safe it is to clean, and touches nothing until the user picks the exact
item.

Not for: Codex storage internals (use the audit-codex-storage skill), deleting project data, scheduled clean-ups, or
other systems than macOS.

## Example

```text
My disk is almost full. Use audit-mac-storage to show me what is safe to clean.
```

Real output of the scanner on a small demo home folder, without its first line (free disk space), its last line (how much used
space was not measured) and with the home
folder shortened to `~`. The AI then explains it and asks what to clean:

```text
Sizes come from du, which counts copy-on-write files once per copy. Judge gains by df.

[cache] rebuildable; delete after the user picks it
           615.0 MiB  Library caches  ~/Library/Caches
           615.0 MiB  Playwright browsers  ~/Library/Caches/ms-playwright  (inside Library caches)
           353.0 MiB  npm cache  ~/.npm
           250.0 MiB  Xcode DerivedData  ~/Library/Developer/Xcode/DerivedData
           120.0 MiB  User cache folder  ~/.cache
           120.0 MiB  uv cache  ~/.cache/uv  (inside User cache folder)

[state] history or backups; never delete on age or size alone
           494.0 MiB  Codex home  ~/.codex

[worktree] 1 linked worktree(s)
               8 KiB  ~/code/shop-new-cart  [new-cart] next: user decides: 1 uncommitted change(s)
```

## Install

From the folder that holds your clone of this collection, copy the package into your project:

```sh
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/audit-mac-storage .claude/skills/
```

Codex and Gemini CLI read `.agents/skills/` instead of `.claude/skills/`. Do not copy over an existing skill with the same
name unless you know who owns it and how to restore it.

The scanner needs Python 3.9 or newer and runs on macOS only. It uses `du`, `lsof`, `git` and `tmutil` to read, writes only the
report you name with `--out`, and deletes nothing:

```sh
python3 scripts/scan_mac_storage.py --help
```

## Personalize

Keep the package as it is and put these in your project's own instructions, or in a fork you own: folders to search for
git worktrees, transcript retention and anything that must never be offered for cleaning.

## Verify

```sh
node evals/verify.mjs
```

It checks that the skill still contains its rules and that its 20 trigger cases and 8 report cases are well formed, and runs
the scanner's unit tests. It does not prove that an
agent follows them. Start a fresh session, then try one request that should trigger the skill and one that should not.

## License

[MIT](LICENSE).
