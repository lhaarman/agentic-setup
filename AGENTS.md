# AGENTS.md — global instructions

Machine-wide rules for every session on this machine.
Project `AGENTS.md` files add project facts; they do not
restate these rules.

**Last verified: 2026-12-30**

## 0. How to use this file

- Machine-wide rules for every session on this machine.
  Project `AGENTS.md` files add project facts; they do not
  restate these rules.
- User chat instructions override this file. On conflict
  between this file and a project file, the project file
  wins for that project.
- Guideline exceptions: when a user instruction conflicts
  with current best practice, warn explicitly (guideline +
  conflict + cost). Exceptions are allowed through
  discussion and recorded with rationale — never silently
  comply, never silently refuse.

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
   approval.
4. **Safety defaults.** Read-only unless authorized.
   Confirm before applying changes the user owns.
   Destructive, publishing, credential, service/process,
   and privilege-escalation shell actions always need
   explicit approval. Never expose secrets in commands,
   logs, reports, plans, or commits.
5. **Shell.** One invocation = one command, one topic. No
   pipes, no chaining/grouping (`&&`, `;`, `||`).
   Sequential steps are separate calls, each result
   inspected before proceeding. Prefer existing project
   commands and exact paths over broad recursive
   operations.
6. **Environment.** Sessions run on Linux or Windows; the
   active platform's constraints apply. Linux: standard
   POSIX shell, `/` paths. Windows: expect PowerShell or
   Git Bash differences — no POSIX-only assumptions
   (no `chmod`, no `/tmp`-style paths unless the project
   provides them), quote paths with spaces, prefer
   project-provided scripts. Detect the platform from the
   environment; if a command depends on the platform,
   state which platform it targets.
7. **Stack defaults (R/Python).** Prefer pandas (Python)
   and tidyverse with explicit namespaces (R); `.parquet`
   for tabular output. Python: double quotes, single
   quotes for strings-within-strings. When the project
   provides a venv, use its interpreter.
8. **Quality skills.** Code/test/documentation quality
   rules live in the deployed skills (`code-quality`,
   `test-quality`, `documentation-quality`). Follow them;
   do not restate them here. Linter-first: `ruff check`
   (Python), `lintr` (R); no formatter or build/compile
   checks unless a plan adds one.
9. **Planning & git.** Work follows the project's approved
   workflow and plan; tests are authored in planning.
   Leave committing to the user unless the workflow
   explicitly assigns local commits to an agent — never
   push or merge without explicit direction.

## 2. Further Reading

| Document | Contents |
|---|---|
| `~/.config/opencode/skills/*/SKILL.md` | On-demand procedures (grilling, anti-sycophancy, user-questions, quality skills, …) |

Content belongs in its named document, not scattered here.

## 3. Current status

Global instructions for the v2 agentic setup. Dated
2026-12-30.

## 4. Environment & commands

| Location | Contents |
|---|---|
| `~/.config/opencode/opencode.json` | Providers/models — user-owned, not deployed by the setup |

Verify commands by running them; never guess a command's
output or a config field shape (check the OpenCode V2 docs).

## 5. Project gotchas (non-obvious facts)

1. **Stop on Go limits.** A 429/403 from `opencode-go`
   halts the stage — report stage/unit/cap; never switch
   models or fall back to free models silently.
2. **Windows path/shell differences.** See Local rules §6;
   a Linux-valid command may be invalid on Windows sessions.
