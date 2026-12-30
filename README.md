# Agentic setup

A library of agents and skills for OpenCode, plus the canonical
deployable global `AGENTS.md`.

Canonical sources live in this repo; deployed copies in
`~/.config/opencode/` are generated. Edit here, then re-deploy.
Deployed-copy locations: `agents/`, `commands/`, `skills/`,
`AGENTS.md` (global instructions), `plans/` (plan archive),
`plugins/` (plugin dir, deployed when present).

Setup mechanics (not in the global `AGENTS.md`, which holds
machine-wide rules only):

- One planner-owned `plans/plan_<worktree>_YYYYMMDD.md` per
  worktree is the state; no separate handoff documents.
  Compaction is not memory.
- Tier 0 (direct action) is planless and non-code only;
  tracked-code changes promote to Tier 1. Agents never commit
  in Tier 0.
- Planner uses `mode: all`: user-selectable primary and
  Head-spawnable subagent, same permissions either way.

## Layout

| Path | Contents |
|---|---|
| `AGENTS.md` | Canonical global instructions (deployed to `~/.config/opencode/AGENTS.md`) |
| `AGENTS.local.md` | This repo's local redesign instructions (gitignored, never deployed) |
| `agents/` | Head Orchestrator, Planner, Coder, Reviewer, Q&A (explains code/intent, read-only) |
| `commands/` | `/retro` (session retrospective → justified no-op or edit manifest) |
| `lint/` | Canonical linter fallbacks (`ruff.toml`, `.lintr`); deployed to user-level config dirs, per-project config wins |
| `skills/` | Quality skills (new) + reused procedures |
| `plugins/worktree-overview/` | TUI worktree/plan-overview plugin (deployed to `~/.config/opencode/plugins/worktree-overview/`) |
| `plan.md` | Full settled plan and decision log |
| `outline_agentic_setup.md` | Leading outline: chain, roles, canonical flow |
| `previous_version_lessons.md` | v1 lessons, local-only/gitignored, non-leading background |
| `plans/` | Per-worktree plan archive at deploy target (runtime) |
| `deploy.sh` / `deploy.fish` | Deploys agents/commands/skills/AGENTS.md + lint fallbacks + plugin dir (when present) into the config dirs (twins — keep in sync) |

## Chain

Me → Head Orchestrator → Planner → Coder / Reviewer.
User approves every Planner spawn and plan; user merges and
cleans up. Details: `outline_agentic_setup.md`, `plan.md` §6.

## Usage

1. Clone this repo.
2. Run `./deploy.sh` — copies `agents/`, `commands/`, `skills/`,
   `plugins/` (when present), and `AGENTS.md` into
   `${OPENCODE_CONFIG_DIR:-~/.config/opencode/}`, and the `lint/`
   fallbacks into `~/.config/ruff/` and `~/.config/R/`.
3. Restart OpenCode (or start a fresh session) and verify with
   `/models` and a factual question answered from `AGENTS.md`.

For first cutover from the previous setup: back up live-only
files (`Mentor.md`, `wow-forever-profit-check/`, previous
global `AGENTS.md`) into `v1-backup-YYYYMMDD/` in this repo
(gitignored), remove the previous agents/skills/commands,
deploy this setup, test-drive, rollback from backup/`main`
if needed.

## Skills

| Skill | Source | Loaded by |
|---|---|---|
| `anti-sycophancy` | reused | Head, Planner, Reviewer |
| `grilling` | reused | Head |
| `in-your-own-words` | reused, adapted (merge-grill mode B) | Head |
| `user-questions` | reused | Head, Planner |
| `writing-agents-md` | reused, extended (global file) | Head, Planner |
| `code-quality` | new (R/Python, linter-first, naamgeving) | Coder, Reviewer |
| `test-quality` | new (planning-authored tests, mocks, synthetic data) | Planner, Coder, Reviewer |
| `documentation-quality` | new | Coder, Reviewer, Planner |
| `planning-templates` | new (templates, tiers, protocols) | Head, Planner |

## Models (Setup B)

| Role | Model/helper |
|---|---|
| Head Orchestrator | `opencode-go/glm-5.3-flash#max` |
| Planner | `opencode-go/glm-5.3-flash#max` |
| Coder | `opencode-go/deepseek-v4.1-flash#high` (`max` for difficult units) |
| Reviewer | `opencode-go/muse-ember-1.1#max` |
| Q&A | `opencode-go/muse-ember-1.1#max` |

Watch-item: GLM-5.4-Flash when listed. Pricing/budgets:
`plan.md` §6.6.
