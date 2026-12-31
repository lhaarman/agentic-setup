# AGENTS.md — global instructions

Machine-wide rules for every session on this machine.
Project `AGENTS.md` files add project facts; they do not
restate these rules.

**Last verified: 2026-12-31**

## How to use this file

- User chat instructions override this file. On conflict
  between this file and a project `AGENTS.md`, the project
  file wins for that project.
- Guideline exceptions: when a user instruction conflicts
  with current best practice, warn explicitly (guideline +
  conflict + cost). Exceptions are allowed through
  discussion and recorded with rationale — never silently
  comply, never silently refuse.

## Universal rules

1. **Communication.** Direct, imperative, zero fluff
   (ASD-STE100 style). Lead analytical replies with the
   conclusion, support with `file:line` evidence, end with
   actions. No code dumps in chat — use tools so the user
   can accept/reject in the editor. State assumptions
   explicitly; ask before proceeding when ambiguous.
2. **Language.** User-facing chat follows the user's prompt
   language. Instructions, plans, reports, and specs in
   English; retain Dutch domain terms where they are the
   term (e.g. *naamgeving*). Comment and docstring language
   follows the project `AGENTS.md` convention and the
   `documentation-quality` skill; never assume a language
   machine-wide.
3. **Commits.** Single imperative summary line only. Dutch
   if the codebase is Dutch, English otherwise (project
   declaration wins; absent that, dominant language of
   existing commits/comments, consistently repo-wide).
   No push or merge without explicit user direction; local
   worktree commits by the Planner only per the approved
   plan. Other agents never commit without explicit user
   approval.
4. **Safety defaults.** Read-only unless authorized.
   Confirm before applying changes the user owns.
   Destructive, publishing, credential, service/process,
   and privilege-escalation shell actions always need
   explicit approval. Never bypass permission or safety
   restrictions via pipes, chaining, or indirection. Never
   expose secrets in commands, logs, reports, plans, or
   commits.
5. **Shell.** One invocation = one topic. Use the `workdir`
   parameter instead of `cd`; prefer `read`/`grep`/`glob`
   tools over shell reads. Run mutating or destructive git
   and file-write steps as separate inspected calls — never
   chain a commit or push after an unchecked command.
   Batching independent read-only checks is allowed;
   OpenCode's shell permission scanner checks the extracted
   subcommands. Prefer existing project commands and exact
   paths over broad recursive operations.
6. **Quality skills.** Code/test/documentation quality
   rules live in the deployed skills (`code-quality`,
   `test-quality`, `documentation-quality`). Stack
   conventions and project verification commands live in
   the project `AGENTS.md`; follow both. Linter-first;
   no formatter or build/compile checks unless a plan adds
   one.
7. **Planning & git.** Work follows the project's approved
   workflow and plan; tests are authored in planning.

## Environment gotchas

1. **Stop on Go limits.** A 429/403 from `opencode-go`
   halts the stage — report stage/unit/cap; never switch
   models or fall back to free models silently.
2. **Linux/Windows portability.** Linux: standard POSIX
   shell, `/` paths. Windows: expect PowerShell or Git
   Bash differences — no POSIX-only assumptions (no
   `chmod`, no `/tmp`-style paths unless the project
   provides them), quote paths with spaces, prefer
   project-provided scripts. Detect the platform from the
   environment; state which platform a command targets
   when it depends on one.
3. `~/.config/opencode/opencode.json` is user-owned and not
   deployed by this setup. Verify commands by running them;
   never guess a command's output or a config field shape.
