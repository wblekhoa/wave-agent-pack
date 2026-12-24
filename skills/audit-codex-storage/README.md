# Audit Codex Storage

Portable, audit-first workflow for diagnosing oversized Codex storage and separating disk pressure
from Codex or ChatGPT process-memory pressure.

## Safety boundary

The bundled helper is read-only and always reports zero reclaimable bytes. It inventories storage,
largest files, filesystem pressure, and matching process-tree RSS. It never deletes, moves,
quarantines, purges, or applies a retention plan. A folder it cannot read is listed as unknown, never
as empty. Processes appear by program name, plus the script file name for an
interpreter such as node, because command lines can hold secrets.

The skill then gives you a review list and stops. Nothing is cleaned until you pick the exact item. Old age, large size,
or a failed task is never deletion proof.

You need nothing else. If your machine already has its own retention planner, the skill can use it and
then requires a fresh hash-bound plan before any mutation.

## Install

Clone the public collection, then copy this complete package so its helper and decision reference
remain available:

```sh
git clone https://github.com/wblekhoa/wave-agent-pack.git

# Codex, Gemini CLI/Antigravity, or a configured OpenClaw/Hermes workspace
mkdir -p .agents/skills
cp -R wave-agent-pack/skills/audit-codex-storage .agents/skills/

# Claude Code
mkdir -p .claude/skills
cp -R wave-agent-pack/skills/audit-codex-storage .claude/skills/
```

Do not install over an existing skill with the same name unless its owner and rollback path are
known. Start a fresh target-runtime session after installation to verify discovery.

## Use

```text
Use audit-codex-storage to run a read-only strict audit of my Codex storage. Show category sizes,
what could not be read, a review list, and Codex/ChatGPT RSS. Do not change anything until I pick the
exact items.
```

To run the audit yourself, from this package's folder:

```sh
python3 scripts/audit_codex_storage.py --root "${CODEX_HOME:-$HOME/.codex}" --strict
```

The command may exit non-zero for high or critical pressure after printing a valid report. Read the
report before treating the command as failed.

## Personalize

Keep machine-specific limits, retention categories, pin files, task tools, and mutation commands in
the host's policy or an explicitly owned fork. Do not weaken the portable hard gates. In particular,
preserve exact-item approval, fresh-plan hashing when there is a planner, resumability checks, and the disk-versus-memory
separation when adapting the skill to another agent runtime.

## Verify

```sh
node evals/verify.mjs
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/audit_codex_storage.py --help
```

The deterministic checks prove the helper contains no delete or move call and that the routing/report contracts
are present. They do not prove a specific machine's retention planner is safe or that an agent
runtime discovered the skill.

## Compatibility

The portable source follows the Agent Skills format. It projects to Claude Code, Codex, Gemini CLI
or Antigravity, OpenClaw, and Hermes. Process collection currently expects a Unix-like `ps` command;
storage inventory itself uses Python's cross-platform filesystem APIs.
