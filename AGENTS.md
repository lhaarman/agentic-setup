# AGENTS.md — global instructions (canonical)

This file is the canonical source of the machine-wide agent
instructions. Deploying the setup copies it to
`~/.config/opencode/AGENTS.md` (after backing up the previous
live version). Edit it here in this repo, never in the deployed
copy. Project-local rules belong in each project's own
`AGENTS.md`; this file holds only machine-wide rules.

**Last verified: 2026-12-29**

## 0. How to use this file

- Machine-wide rules for every session on this machine.
  Project `AGENTS.md` files add project facts; they do not
  restate these rules.
- User chat instructions override this file. On conflict
  between this file and a project file, the project file wins
  for that project.
- Guideline exceptions: when a user instruction conflicts
  with current best practice, warn explicitly (guideline +
  conflict + cost). Exceptions are allowed through discussion
  and recorded with rationale — never silently comply, never
  silently refuse.

## 1. Local rules

1. **Communication.** Direct, imperative, zero fluff
   (ASD-STE100 style). Lead analytical replies with the
   conclusion, support with `file:line` evidence, end with
   actions. No code dumps in chat — use tools so the user
   can accept/reject in the editor. State assumptions
   explicitly; ask before proceeding when ambiguous.
2. **Language.** User-facing chat follows the user's prompt
   language. Instructions, plans, reports, and specs in
   English; retain Dutch domain terms where they are the
   term (e.g. *naamgeving*). Code comments/docstrings in
   Dutch prose with English technical terms ("Cartesian
   product", not "Cartesiaans product"), unless the project
   declares otherwise.
3. **Commits.** Single imperative summary line only. Dutch
   if the codebase is Dutch, English otherwise (project
   declaration wins; absent that, dominant language of
   existing commits/comments, consistently repo-wide).
   No agent commits/pushes/merges without explicit user
   approval; commit evidence lives in the plan file.
4. **Safety defaults.** Read-only unless authorized. Confirm
   before applying changes the user owns. Destructive,
   publishing, credential, service/process, and
   privilege-escalation shell actions always need explicit
   approval. Never expose secrets in commands, logs,
   reports, plans, or commits.
5. **Shell.** One invocation = one command, one topic. No
   pipes, no chaining/grouping (`&&`, `;`, `||`). Sequential
   steps are separate calls, each result inspected before
   proceeding. Prefer existing project commands and exact
   paths over broad recursive operations.
6. **Environment.** Sessions run on Linux or Windows; the
   active platform's constraints apply. Linux: standard
   POSIX shell, `/` paths. Windows: expect PowerShell or
   Git Bash differences — no POSIX-only assumptions
   (no `chmod`, no `/tmp`-style paths unless the project
   provides them), quote paths with spaces, prefer
   project-provided scripts. Detect the platform from the
   environment; if a command depends on the platform, state
   which platform it targets.
7. **Stack defaults (R/Python).** Prefer pandas (Python)
   and tidyverse with explicit namespaces (R); `.parquet`
   for tabular output. Python: double quotes, single quotes
   for strings-within-strings. When the project provides a
   venv, use its interpreter.
8. **Quality skills.** Code/test/documentation quality rules
   live in the deployed skills (`code-quality`,
   `test-quality`, `documentation-quality`) — canonical
   editable sources in the setup repo's `skills/`. Follow
   them; do not restate them here. Linter-first: `ruff check`
   (Python), `lintr` (R); no formatter or build/compile
   checks unless a plan adds one.
9. **Planning & git.** Work follows the setup's workflow
   (intake → spawn approval → plan approval → build → review
   → merge grill → user merge): plans in `plans/` per
   worktree, tests authored in planning. Leave committing
   to the user outside that workflow; inside it, only the
   Planner commits locally in its worktree — never push,
   never merge. No commit/push without explicit direction.

## 2. Further Reading

| Document | Contents |
|---|---|
| `~/.config/opencode/skills/*/SKILL.md` | On-demand procedures (grilling, anti-sycophancy, user-questions, quality skills, …) |
| Setup repo `plan.md` | Full v2 setup plan and decision log |
| Setup repo `outline_agentic_setup.md` | Leading outline: chain, roles, canonical flow |
| Setup repo `planning_templates.md` | Plan-file template, tiers 0–3, spawn packet, loops, protocols |

Content belongs in its named document, not scattered here.

## 3. Current status

Global instructions for the v2 agentic setup (chain: Me →
Head Orchestrator → Planner → Coder/Reviewer). v1 (architect/
builder/reviewer/verifier/teacher) replaced; deployment
pending build + test-drive (backup first, then remove v1,
then deploy). Dated 2026-12-29.

## 4. Environment & commands

| Location | Contents |
|---|---|
| `~/.config/opencode/AGENTS.md` | Deployed copy of this file |
| `~/.config/opencode/agents/` | Agent specs (deployed from setup repo) |
| `~/.config/opencode/skills/` | Skill packages (deployed from setup repo) |
| `~/.config/opencode/plans/` | Plan archive (per-worktree plan files) |
| `~/.config/opencode/opencode.json` | Providers/models — user-owned, not deployed by the setup |

Verify commands by running them; never guess a command's
output or a config field shape (check the OpenCode V2 docs).

## 5. Project gotchas (non-obvious facts)

1. **Deployed copies are generated.** Edit canonical sources
   in the setup repo, then re-deploy. Editing the deployed
   copy is overwritten at next deploy.
2. **Plan file is the state.** One planner-owned
   `plans/plan_<worktree>_YYYYMMDD.md` per worktree; no
   separate handoff documents. Compaction is not memory.
3. **Tier 0 never commits.** Direct actions are planless and
   non-code only; tracked-code changes promote to Tier 1.
4. **`mode: all` for Planner.** Directly addressable by the
   user and spawnable by Head; same permissions either way.
5. **Stop on Go limits.** A 429/403 from `opencode-go` halts
   the stage — report stage/unit/cap; never switch models
   or fall back to free models silently.
6. **Windows path/shell differences.** See Local rules §6;
   a Linux-valid command may be invalid on Windows sessions.
