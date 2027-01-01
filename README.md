# Agentic setup

A library of agents, commands, skills, and plugins for OpenCode
v2.7.0, plus the canonical deployable global `AGENTS.md`, a project
`AGENTS.md` template, policy tooling, and linter fallbacks.

Canonical sources live in this repo; deployed copies in
`~/.config/opencode/` are generated. Edit here, then re-deploy.

## Layout

| Path | Contents |
|---|---|
| `global/AGENTS.md` | Canonical global (machine-wide) instructions; deployed to `~/.config/opencode/AGENTS.md` |
| `AGENTS.md` | This repository's project-local instructions; not deployed — do not copy it to the global location |
| `templates/project-AGENTS.md` | Template for target project `AGENTS.md` files |
| `agents/` | Head Orchestrator, Planner, Coder, Reviewer, Q&A |
| `commands/work.md` | `/work` — enter Head Orchestrator work orchestration from the repo root |
| `commands/retro.md` | `/retro` — session retrospective producing an edit manifest or justified no-op |
| `skills/` | Quality and procedure skills; `skills/planning-templates/` holds the core and its `references/` |
| `config/policies.fragment.json` | Canonical policy fragment merged into the `policies` array of the user's `opencode.json` |
| `scripts/apply_policies.py` | Idempotent policy merge tool with dry-run and timestamped backup |
| `scripts/check_specs.py` | Read-only spec lint for agents, commands, skills, template parity, and README links |
| `.github/workflows/spec-lint.yml` | CI running the spec lint, the Python test suite, and the plugin tests on Node 26 |
| `deploy.py` | Single deploy implementation; `deploy.sh` and `deploy.fish` are thin wrappers |
| `lint/` | Canonical linter fallbacks (`lint/ruff.toml`, `lint/.lintr`); deployed to user-level config dirs, per-project config replaces them |
| `plugins/worktree-overview/` | Worktree/plan-overview plugin (deployed to `~/.config/opencode/plugins/worktree-overview/`) |
| `sessions.sh` | Onyxia helper: point the shared service `OPENCODE_DB` at the persisted workspace |
| `plans/` | Per-worktree plan archive at the deploy target (runtime) |

Local untracked design notes (the decision log) are not in clones and
are not needed to install this setup.

## Setup mechanics

- One planner-owned `plans/plan_<worktree>_YYYYMMDD.md` per worktree
  is the state; no separate handoff documents. Compaction is not
  memory.
- Tier 0 (direct action) is planless and non-code only; tracked-code
  changes promote to Tier 1. Agents never commit in Tier 0.
- The Planner uses `mode: all`: user-selectable primary and
  Head-spawnable subagent, same permissions either way.
- The root `AGENTS.md` describes this repository; the deployed global
  instructions come only from `global/AGENTS.md`.

## Chain

Me → Head Orchestrator → Planner → Coder / Reviewer. The user approves
every Planner spawn and every plan; the user merges and cleans up.

## Usage

1. Clone this repo.
2. Run `./deploy.sh` (or `./deploy.fish`). It copies `agents/`,
   `commands/`, `skills/`, `plugins/` (when present), and
   `global/AGENTS.md` to `~/.config/opencode/AGENTS.md` in the config
   dir, and the `lint/` fallbacks to `~/.config/ruff/ruff.toml` and
   `~/.lintr`. Deploy is idempotent, backs up a differing linter config
   once per day, and cleans only previously manifest-managed files that
   no longer exist in the source. Deploy also merges the default model
   (`opencode-go/glm-5.3-flash`) and a `./plugins/<name>` registration per deployed
   plugin into `opencode.json(c)` (timestamped backup before writing; providers,
   credentials, and other keys are preserved; registrations of plugins that are
   no longer deployed are dropped).
3. Apply the policy fragment: run `python3 scripts/apply_policies.py
   --dry-run` first, then `python3 scripts/apply_policies.py`. The
   script merges into the config dir's `opencode.json`, makes a
   `.bak-YYYYMMDD-HHMMSS` backup before modifying, deduplicates by
   `(action, resource)`, and never touches `providers`, `models`, or
   other top-level keys.
4. Start work with `/work <task>` from the repository root, or select
   the Head Orchestrator agent directly. `default_agent` is deliberately
   not changed so non-work sessions can keep using build/plan agents.
5. Restart OpenCode or start a fresh session and verify with `/models`.

- Plans archive: plan files live in the main checkout's `plans/`
  directory, excluded locally via `.git/info/exclude`, never committed
  to feature branches. The plugin sidebar reads that archive.
- Built-in `/goal`: run it on a Planner or worker agent with edit and
  commit rights, not on Head; it pauses automatically on server
  restart.

## Onyxia sessions

`sessions.sh` requires `WORKSPACE_DIR`. It points the shared background
`opencode` service `OPENCODE_DB` at `$WORKSPACE_DIR/opencode.db`
because `$HOME/.config` resets on Onyxia. The script makes a safe
sqlite backup (`sqlite3` backup API), runs `PRAGMA integrity_check`, is
idempotent, and verifies the service environment and URL. Restarting
the shared `opencode` service affects other active sessions. Two-env
config persistence is not yet set up.

## Models

Roles and Go allowance (prices and monthly caps are a 2026-12-31
snapshot; re-verify them in the Go console):

| Role | Model (variant) | Allowance family |
|---|---|---|
| Head Orchestrator | `opencode-go/glm-5.3-flash#max` | GLM |
| Planner | `opencode-go/glm-5.3-flash#max` | GLM |
| Coder | `opencode-go/deepseek-v4.1-flash#high` (`max` for difficult units) | DeepSeek |
| Reviewer | `opencode-go/muse-ember-1.1#max` | Muse |
| Q&A | `opencode-go/muse-ember-1.1#max` | Muse |

| Allowance family | Model | In $/M | Out $/M | Cache read $/M | Monthly cap |
|---|---|---|---|---|---|
| Kimi | `opencode-go/kimi-k3.2-flash` (unassigned) | 0.30 | 1.20 | 0.006 | $15 |
| GLM | `opencode-go/glm-5.3-flash` | 0.15 | 0.50 | 0.03 | $60 |
| DeepSeek | `opencode-go/deepseek-v4.1-flash` | 0.15 | 0.60 | 0.003 | $100 |
| Muse | `opencode-go/muse-ember-1.1` | 0.07 | 0.35 | 0.002 | $60 |

Cache-read note per 1M tokens: GLM $0.03 vs DeepSeek $0.003 vs Muse
$0.002. Meter-matched allowance estimate:
`allowance % ≈ Σ(list-$ per model / model monthly cap $)`. Start a new
Head session per task so stale context does not consume the expensive
families. Go usage: https://opencode.ai/inference/go/v1/usage

## Skills

| Skill | Loaded by |
|---|---|
| `anti-sycophancy` | Head, Planner, Reviewer, Q&A |
| `grilling` | Head, Planner |
| `in-your-own-words` | Head, Q&A |
| `user-questions` | Head, Planner, Q&A |
| `writing-agents-md` | Head, Planner |
| `planning-templates` | Head, Planner |
| `code-quality` | Planner, Coder, Reviewer |
| `test-quality` | Planner, Coder, Reviewer |
| `documentation-quality` | Planner, Coder, Reviewer |

## Agents

| Agent | Mode | Model |
|---|---|---|
| Head Orchestrator | primary | `opencode-go/glm-5.3-flash#max` |
| Planner | all | `opencode-go/glm-5.3-flash#max` |
| Coder | subagent | `opencode-go/deepseek-v4.1-flash#high` |
| Reviewer | subagent | `opencode-go/muse-ember-1.1#max` |
| Q&A | primary | `opencode-go/muse-ember-1.1#max` |
