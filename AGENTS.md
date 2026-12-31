# AGENTS.md — agentic-setup project instructions

Project-local rules and facts for the agentic-setup repository.
Machine-wide rules live in the deployed global file
(`~/.config/opencode/AGENTS.md`, canonical source
`global/AGENTS.md`); this file adds project facts only.

**Last verified: 2026-12-31**

## 0. How to use this file

This file holds the rules and facts for this project. Sections
2–5 are a factual snapshot: if a fact in this file conflicts
with the repository, the repository wins — record the
discrepancy as a loose end and keep working. The agent may edit
sections 2–5 directly; sections 0–1 are user-owned and change
only after user approval.

## 1. Local rules

No project-specific local rules beyond the global file. All
rules for this repository come from the deployed global
`AGENTS.md` and the quality skills.

## 2. Further Reading

| Document | Contents |
|---|---|
| `README.md` | Setup layout, deploy usage, policies, models |
| `global/AGENTS.md` | Canonical global (machine-wide) instructions, deployed to `~/.config/opencode/AGENTS.md` |
| `templates/project-AGENTS.md` | Template for target data-repo project `AGENTS.md` files |
| `skills/writing-agents-md/SKILL.md` | How to author a project `AGENTS.md` |
| `skills/planning-templates/SKILL.md` | Plan header and template contract; support files in `skills/planning-templates/references/` |
| `config/policies.fragment.json` | Permission policy fragment (added in C4 — verify once C4 lands) |

Content belongs in its named document, not scattered here.

## 3. Current status

Canonical OpenCode v2.7.0 agent, command, skill, and plugin
setup. Deployed copies in `~/.config/opencode/` are generated:
edit the canonical repo, then run `./deploy.sh`. The repository
also holds the canonical global `AGENTS.md` (`global/AGENTS.md`),
a project `AGENTS.md` template, and linter fallback configs.

## 4. Environment & commands

Key locations:

| Location | Contents |
|---|---|
| `global/AGENTS.md` | Canonical machine-wide AGENTS.md, deployed to `<config>/AGENTS.md` |
| `AGENTS.md` | Project-local instructions for this repo; **not deployed** |
| `templates/` | `templates/project-AGENTS.md` template for target repos |
| `config/` | `config/policies.fragment.json` permission fragment (added in C4) |
| `scripts/` | `scripts/check_specs.py` CI spec check (added in C4); `scripts/apply_policies.py` (added in C4) |
| `plugins/worktree-overview/` | OpenCode plugin (TypeScript, Node test runner) |
| `lint/` | `lint/ruff.toml` and `lint/.lintr` user-level linter fallbacks |
| `deploy.py` | Single deploy implementation; `deploy.sh` and `deploy.fish` are thin wrappers |
| `tests/` | Stdlib `unittest` suites |

Environment (verified 2026-12-31): Linux; Python 3.14.10;
Node v26.15.1; `fish` at `/usr/bin/fish`; `uv` at `/usr/bin/uv`;
`ruff` is NOT on PATH (run via `uv run --with ruff`); `Rscript`
is NOT installed.

Verified commands:

- Deploy: `./deploy.sh` (fish twin `./deploy.fish`; both exec
  `python3 deploy.py`; honors `OPENCODE_CONFIG_DIR`,
  `XDG_CONFIG_HOME`, and `--config-dir`). Wrappers parse-check
  with `bash -n deploy.sh` and `fish --no-exec deploy.fish`.
- Deploy tests: `python3 -m unittest discover -s tests -v`
  (stdlib `unittest`; no pytest install needed).
- Plugin tests: from `plugins/worktree-overview/`, run
  `node --test test/plan-parse.test.ts test/plan-scan.test.ts
  test/manifest.test.ts`.
- Spec lint: `python3 scripts/check_specs.py` (added in C4 —
  verify once C4 lands).

## 5. Project gotchas (non-obvious facts)

1. **Header contract is coupled to the plugin parser.** The
   filled sample header in
   `skills/planning-templates/references/templates.md` is parsed
   by `plugins/worktree-overview/src/plan-parse.ts`; change the
   header template and the parser (and their tests) together or
   the sidebar shows wrong plan summaries.
2. **Gitignored local files are absent on fresh worktrees.**
   `plan.md`, `previous_version_lessons.md`, and
   `AGENTS.local.md` are gitignored and not in clones; their
   absence is expected — never recreate or commit them to fill
   the gap.
3. **Deploy overwrites deployed copies.** Never edit
   `~/.config/opencode/`, `~/.config/ruff/ruff.toml`, or
   `~/.lintr` directly: edit the canonical repo then re-deploy.
   Linter targets are backed up once per day to `.bak-YYYYMMDD`
   when their bytes differ from source.
4. **Never commit `plans/` files.** The plan archive lives in
   the main checkout `plans/` directory, excluded locally via
   git metadata; worktree plan files are untracked and stay
   uncommitted.
