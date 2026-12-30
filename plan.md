# Agentic setup — full plan (v2 redesign)

**Status:** integrated, 2026-12-29. Branch `redesign/v2`.
**Started:** 2026-12-21.
**How to use:** this file records the full, settled plan for the
new agentic setup: principles, decisions, workflow, and the
remaining/deferred items. Sources of truth, in precedence order:
(1) user's direct instructions in discussion, (2) worked notes in
`screenshot_text.md`, (3) `outline_agentic_setup.md`,
(4) `planning_templates.md` (templates, synced), (5) current best
practice — warn on conflict, exceptions recorded by discussion
per `AGENTS.md`, (6) `previous_version_lessons.md` — background
evidence only, explicitly non-leading.

Tags: `[user]` — stated by the user; `[v1]` — history only;
`[practice]` — 2026 best practice (Appendix B); `[OPEN]` —
deferred, not yet decided; do not assume.

Related documents:

| Document | Contents |
|---|---|
| `outline_agentic_setup.md` | The leading outline of the v2 setup: chain, roles, canonical flow, supporting protocols, deferred list |
| `planning_templates.md` | Plan-file template, tiers 0–3, spawn packet, presentation, revision/reviewer loops, merge grill |
| `AGENTS.local.md` | This repo's local redesign instructions (created at integration; gitignored). The tracked root `AGENTS.md` is the deployable global file |
| `previous_version_lessons.md` | Distilled v1 philosophies; local-only, gitignored, background evidence only — explicitly non-leading |
| `plan.md` (this file) | Full settled plan: principles, decision log, subsystem design, remaining frontier, roadmap, risks |

---

## 0. Intent and confirmed restatement

**Goal** `[user]` — Redo the entire agentic setup from scratch on a
new branch. Distill the previous version's wisdom/philosophies into
`previous_version_lessons.md` first, framed so it is useful but not
leading. The new setup's specifics come from the user's forthcoming
notes/ideas, worked out into specifics together during discussion.

**Problem** — v1 was replaced wholesale. Without compression, v1's
tacit lessons would be lost; with the wrong framing, v1 would
silently dictate v2. The redesign therefore needs both
preservation *and* neutrality.

**Constraints** `[user]`

- The non-leading instruction for this redesign lives in the
  repo's local instructions (`AGENTS.local.md`, formerly root
  `AGENTS.md:3-12`), scoped to this branch/worktree.
- New-setup specifics are **not** inherited from v1; elements are
  adopted only when explicitly approved during discussion.
- Model: from OpenCode Go/free; paying more for an excellent model
  is acceptable, **but** remaining usage limit is low — the chosen
  models must leave enough budget to build the setup and
  test-drive it, not only to plan it. (Resolved in §6.6.)
- When the user goes against current best-practice guidelines, the
  agent warns explicitly (guideline + conflict + cost); exceptions
  are allowed through discussion and are recorded with rationale
  (`AGENTS.md` guideline-exception rule, added 2026-12-21;
  carried into the deployable global file as a permanent rule —
  Decision D5/D18).
- **Notes-led precedence:** the user's notes lead in conflicts
  with `plan.md` candidate text and with best practice (best
  practice still gets warned + recorded as an exception).

**Out of scope** `[user]` — Deferred items in §5 (plugin,
formal context protocol, exact permission matrices, deploy
execution) are parked by explicit decision, not yet to be built.

## 1. Current state (verified 2026-12-29)

- Branch `redesign/v2`; `main` untouched at `06ae8e2`.
- Tracked tree after the reset: `AGENTS.md`, `.gitignore` +
  staged v1 deletions (uncommitted). Untracked: `plan.md`,
  `outline_agentic_setup.md`, `planning_templates.md`,
  `screenshot_text.md`, `Screenshot_20261222_152729.png`.
  Editor artifact `.outline_agentic_setup.md.kate-swp` removed
  during integration.
- `previous_version_lessons.md` exists locally (205 lines),
  gitignored; absent on fresh clones by design `[user D3]`.
- Live v1 still deployed in `~/.config/opencode/` (verified
  2026-12-29: all v1 agents/skills/commands byte-identical to
  `main`; `Mentor.md` and `wow-forever-profit-check` not on git;
  global `AGENTS.md` differs from `main`). Removal + deploy
  happens only after build (Decision D25).
- No v2 agents/skills/commands/config exist yet. `plan.md`,
  `outline_agentic_setup.md`, and `planning_templates.md` are
  the design surface from which they will be built.

## 2. Design principles (adopted)

Adopted by explicit discussion, 2026-12-23/29. The
guideline-exception rule applies to every conflict with best
practice: warn first, exception only by discussed agreement,
recorded with rationale.

1. **Thin always-on instructions, detail on demand** `[practice]`.
   `AGENTS.md` is an index sent with every prompt: commands
   early, stack with versions, boundaries, pointers to deeper
   docs. Test every line: "would removing this cause a
   mistake?" — if not, delete.
2. **Layered context, each layer one job** `[practice]`. Stable
   rules in `AGENTS.md`; task facts from current repo evidence;
   procedures in skills loaded on demand; capabilities via
   scoped tools. Authority: current source/schema/tests >
   approved decisions/policy > generated summaries > inference.
3. **Compaction is not memory** `[practice]`. Durable knowledge
   lives in tracked documents (plan files, specs, decision
   records), never in session recall.
4. **Clean, minimal context at all times, for every agent**
   `[user]`. Each agent keeps only task-relevant entries; drops
   irrelevant files/outputs once state is externalized to the
   plan file; passes subagents only the right packet (paths,
   ranges, decisions — not accumulated context). Day-one rule;
   detailed mechanics deferred (D16).
5. **Intent before plan; axes surfaced, never assumed** `[v1]`.
   Restate intent (audit for larger work); batched questions
   with recommendations for every unpinned axis; approval-gate
   destructive or scope-changing work. In v2 this is the
   **intake grill** (Head ↔ user) plus spawn approval.
6. **Smallest pipeline that fits the risk** `[user]`. Tiers 0–3
   calibrate grill/review/verification depth (§6.7). Tier is
   proposed by Head at the spawn question and approved by the
   user; user-defined tiers stand, subject to anti-sycophancy
   pushback. Unsure → round up.
7. **Independence of checkers** `[v1]`. Whoever builds does not
   approve their own work. Reviewer re-runs checks; summaries
   are claims, not evidence. Plan conformity is owned by the
   Reviewer; plan approval is owned by the user (via Head).
8. **Verify by execution on the real target** `[user]`. Tests
   are part of planning: the Planner authors tests *to test the
   plan* before Coder starts. Acceptance is demonstrated by
   running planned tests/commands and recording evidence.
9. **Least privilege, ask on danger** `[user]`. Per-agent
   permissions for edit/subagent/question/skill/shell;
   destructive or publishing actions require confirmation.
   No secrets in config or repo. Role boundaries in §6.5;
   exact matrices deferred.
10. **One job per agent, one job per skill** `[practice]`.
    Agents own execution/scheduling/permissions; skills package
    reusable procedures. Skill `description` is the trigger —
    clear "use when…" plus negative boundaries.
11. **Precedent-first** `[v1]`. Anchor new artifacts to the
    closest existing analogue; when none exists, say so.
12. **Freshness at point of use** `[v1]`. Re-verify files,
    facts, and git state where a decision is taken, not from
    earlier reads; state expectations as deltas when
    re-verification is impossible.
13. **Anti-sycophancy as procedure** `[v1]`. Extract the claim,
    assess on evidence, conclude first. Pushback triage: new
    evidence updates the position; repeated opinion does not.
14. **Ownership before merge (merge grill)** `[user]`. The
    user merges; before merging, the Head Orchestrator grills
    the user until they can explain the change as if defending
    it to a colleague or in a PR — understanding of the
    codebase is not offloaded to the agent.
15. **Stop on limits, never silently downgrade** `[v1]`
    `[practice]`. Rate-limit/entitlement errors halt the
    stage; exact model assignments in §6.6.
16. **Instructions are code** `[practice]`. Update them in the
    same change as what they describe; review diffs like code;
    strip auto-generated filler.
17. **Communicate for the reader** `[v1]`. Direct, zero-fluff,
    conclusion-first with `file:line` evidence; no code dumps
    in chat (tools instead); identifiers name domain objects.

## 3. Proposed v2 architecture (detail in §6)

- **Instruction layer** — this repo's tracked `AGENTS.md` *is*
  the canonical deployable global file (copied to
  `~/.config/opencode/AGENTS.md` at deploy). Local redesign
  instructions live in gitignored `AGENTS.local.md`. Target
  projects get thin project-local `AGENTS.md` only.
- **Agents** — Head Orchestrator (primary, user interface) →
  Planner (`mode: all`, spawned by Head only with user
  approval; user may also talk to Planner directly) →
  Coder + Reviewer inside the planner's worktree. No
  verifier/teacher/explorer agents in v0.
- **Skills** — 8 in v0: 5 reused from live v1, 3 written from
  scratch (`code-quality`, `test-quality`,
  `documentation-quality`). `ponytail`/`ponytail-review`
  dropped for v0. Canonical editable sources in this repo's
  `skills/`; deployed copies are generated.
- **Commands** — `/retro` reinstated, adapted to v2 (D27).
  Built-in `/goal` covers unattended work.
- **Permissions & safety** — role boundaries now (§6.5);
  exact matrices deferred; no MCP in v0; shell protocol one
  command/one topic, no pipes.
- **Models & cost** — Setup B (§6.6): GLM-5.3-Flash
  Head/Planner, DeepSeek Coder, Muse Ember Reviewer.
  Setup A (Qwen4 35B A3B work environment, all roles) remains
  the documented alternative.
- **Workflow** — intake grill → spawn approval → Planner
  drafts plan in its worktree → user plan approval (revision
  loop via Head) → Coder builds + tests per plan → Reviewer
  (adversarial, plan conformity) → merge grill → user merges.
  Worktree-per-plan; Tier 3 may exceptionally split with
  per-spawn approval.
- **Verification/test policy** — tests are part of planning;
  Planner authors them, Coder implements/runs them; quality
  rules live in the `test-quality` skill.
- **Lifecycle** — fully remove live v1 from
  `~/.config/opencode/` (backup first, in this repo,
  gitignored), deploy v2 for test-driving, rollback from
  backup/`main`. OpenCode **V2 only**.

## 4. Decision log

| ID | Date | Decision | Rationale / source |
|---|---|---|---|
| D1 | 2026-12-21 | Branch `redesign/v2` in this checkout | `[user]`; `main` remains untouched v1 record |
| D2 | 2026-12-21 | Delete all v1 tracked content; keep `AGENTS.md` + `.gitignore` | `[user]` reset scope |
| D3 | 2026-12-21 | `previous_version_lessons.md` local-only, gitignored | `[user]`; fresh clones lack it (accepted) |
| D4 | 2026-12-21 | Non-leading instruction in repo instructions, scoped to this branch | `[user]` |
| D5 | 2026-12-21 | Guideline-exception rule: warn on best-practice conflicts; exceptions by discussion, recorded | `[user]`; permanent global rule |
| D6 | 2026-12-21 | Compression/planning model `kimi-k3.1-pro` non-fast `max`; cheaper routing thereafter | `[user]` + low-limit constraint |
| D7 | 2026-12-21 | `plan.md` created as tracked discussion document | `[user]` request |
| D8 | 2026-12-23 | Notes-led precedence: user notes lead over `plan.md` candidates and best practice (warned + recorded) | `[user]` |
| D9 | 2026-12-23 | Chain: Me → Head Orchestrator → Planner → Coder/Reviewer; Head spawns only Planner; user is sole merger (any order/resolution) + cleanup | `[user]` worked notes |
| D10 | 2026-12-23 | Worktree-per-plan parallelism from one primary agent; user approves every Planner spawn (budget/scope gate) | `[user]` |
| D11 | 2026-12-23 | Plan archive: root `plans/`, one file per worktree/project `plan_<worktree>_YYYYMMDD.md`, Planner single writer | `[user]` + reconciled with parallel planners |
| D12 | 2026-12-23 | Head intake grill (sufficient notes to draft) + merge grill (user restates own words → quiz till ownership shown); grilling + anti-sycophancy skills | `[user]` |
| D13 | 2026-12-23 | Planner scoped to its worktree; local commits yes, no push; plan conformity owned by Reviewer; plan approved by user via Head, feedback relayed Head → Planner | `[user]` |
| D14 | 2026-12-23 | Plugin and formal context protocol deferred until after setup stands; minimal plan-header interface retained | `[user]` |
| D15 | 2026-12-23 | Deploy coexistence parked, then superseded by D25 | `[user]` |
| D16 | 2026-12-29 | Clean/minimal context at all times is a day-one governing rule; detailed mechanics deferred | `[user]` TODO 14 amendment |
| D17 | 2026-12-29 | Plan-file fields/phases/spawn packet/tier calibration approved (TODOs 1–5), sync in `planning_templates.md` | `[user]` TODO rounds |
| D18 | 2026-12-29 | Change control: plan errors reported to Head, Head triages (user decides plan disputes always); style/quality disputes Head → user (TODOs 6–7) | `[user]` TODO rounds |
| D19 | 2026-12-29 | Quality definitions live in editable skills (`skills/code-quality/`, `test-quality/`, `documentation-quality/`); R/Python, linter-first, no formatter/build checks; mocks + synthetic on-the-fly data (TODOs 9–11) | `[user]` TODO rounds |
| D20 | 2026-12-29 | Commit protocol: single imperative summary line only; Dutch if codebase Dutch, English otherwise (TODO 13/23) | `[user]` |
| D21 | 2026-12-29 | `/goal` amended: unattended work, clear completion criterion, stop when met or proven unattainable incl. lacking permission (TODO 15) | `[user]` |
| D22 | 2026-12-29 | Shell protocol: one command, one topic, no pipes/chaining (TODO 17). Adversarial: quote quality-skill guideline, max 2 substantive rounds/unit (TODO 18) | `[user]` TODO rounds |
| D23 | 2026-12-29 | Models: Setup B final — `glm-5.3-flash` Head/Planner `max`, `deepseek-v4.1-flash` Coder, `muse-ember-1.1` Reviewer `max`; watch for GLM-5.4-Flash (TODO 22) | `[user]`; pricing/budgets from console.go, 2026-12-29 |
| D24 | 2026-12-29 | Planner `mode: all` (direct user access + Head-spawnable) (TODO 24). No explorer, no custom commands, no GitHub MCP, no graph layer in v0; README-only docs, ad hoc retro | `[user]` frontier rounds |
| D25 | 2026-12-29 | Deploy: fully remove live v1 from `~/.config/opencode/` (backup in this repo `v1-backup-YYYYMMDD/`, gitignored), deploy v2 for test-drive, rollback from backup/`main` (TODO 25) | `[user]` |
| D26 | 2026-12-29 | Instructions: tracked root `AGENTS.md` = canonical deployable global file; current file renamed `AGENTS.local.md`, gitignored; OpenCode **V2 only** | `[user]` frontier rounds |
| D27 | 2026-12-30 | `/retro` reinstated, adapted to v2 (canonical sources, Head owner, no-write rule); supersedes D24's "no custom commands in v0". Linter configs canonical in `lint/` (deployed user-level fallbacks; per-project config wins) | `[user]`; `commands/retro.md`, `skills/code-quality/SKILL.md` |
| D28 | 2026-12-30 | Global `AGENTS.md` generalized to machine-wide rules only; setup mechanics moved to repo docs (`README.md`); same stripping applied to deployed specs/skills/commands (no setup-repo paths, no redesign history) | `[user]`; `AGENTS.md`, `README.md`, `agents/planner.md`, `commands/retro.md`, `skills/*/SKILL.md` (quality + writing-agents-md) |

## 5. Open frontier — remaining and deferred

Resolved 2026-12-23/29 (former frontier items 1–12): instruction
split, test stance (tests in planning), V2-only config, model
routing (D23), roster (D9), skill set (D24/§6.3), language
conventions (D20), deploy mechanism decision (D25), pipeline
shape/tiers (§6.7), permission boundaries (§6.5), plan-archive
format (D11), acceptance criteria (§7 updated).

**Deferred (explicit, by decision):**

1. Formal context-protocol mechanics (packets, budgets,
   compaction/resume) — after setup stands (D14/D16).
2. Exact per-agent permission matrices — after test-drive (§6.5).
3. Plugin specification and build — after setup stands (D14).
4. Deploy execution (v1 removal + v2 deploy + rollback) —
   after build (D25); backup location decided.
5. GLM-5.4-Flash watch-item — re-check at model selection (D23).
6. `ponytail`/`ponytail-review` re-addition — only on observed need.
7. Micro-formats to settle in templates at build: slug charset,
   same-day filename collision, Tier 3 master/child linkage
   fields, grill header value wording.

**Blocked:** none remaining for the build. Items 1–7 above are
scheduled after build/test-drive, not prerequisites.

## 6. Subsystem details (settled design)

### 6.1 Instruction layer

- Tracked root `AGENTS.md` is the canonical, deployable global
  file; deployment copies it to `~/.config/opencode/AGENTS.md`
  after backing up the previous live version. Local redesign
  instructions live in gitignored `AGENTS.local.md` (D26).
- Global file carries: environment section (Linux/Windows
  restrictions, TODO 20), language/comment conventions,
  communication style, safety defaults (no commit/push/merge
  without user approval), R/Python defaults, guideline-exception
  rule (D5).
- Target projects: thin project-local `AGENTS.md` only (repo
  facts, commands, boundaries, pointers); no duplicated global
  rules. Nested `AGENTS.md` only where a subproject diverges.

### 6.2 Agents

- **Head Orchestrator** — primary; direct user interface;
  intake grill; proposes tier at spawn; spawns Planner only
  after user approval; presents plans; relays feedback;
  merge grill; triages plan errors reported to it (D18).
  Does not implement plans or merge.
- **Planner** — `mode: all` (D24): user-selectable primary
  *and* Head-spawnable subagent. Drafts plan + test plan,
  owns plan-file updates, spawns Coder/Reviewer inside its
  worktree, local commits only (no push/merge), never Tier 0
  commits.
- **Coder** — cannot change the plan; builds code + implements
  planned tests; self-verification floor (§6.8); edits/runs
  commands within the approved worktree.
- **Reviewer** — read-only + test execution; checks code
  quality, test quality, and plan conformity; adversarial
  (TODO 18 budget); findings quote the applicable quality-skill
  guideline.
- No verifier, teacher, or explorer agent in v0 (D24). Plan
  drift is covered by user plan approval (front) + reviewer
  conformity (build) + merge grill (ownership).

### 6.3 Skills

Canonical editable sources in this repo `skills/<name>/SKILL.md`;
deployed as copies. Provenance (D24):

| Skill | Source | Loaded by |
|---|---|---|
| `anti-sycophancy` | reuse existing | Head, Planner, Reviewer |
| `grilling` | reuse existing | Head |
| `in-your-own-words` | reuse, adapted | Head |
| `user-questions` | reuse existing | Head, Planner |
| `writing-agents-md` | reuse existing | Head, Planner |
| `code-quality` | from scratch | Coder, Reviewer |
| `test-quality` | from scratch | Planner, Coder, Reviewer |
| `documentation-quality` | from scratch | Coder, Reviewer, Planner |

Dropped for v0: `ponytail`, `ponytail-review` (available in
backup; re-add only on observed need).

### 6.4 Commands

`/retro` reinstated, adapted to v2 (D27): session retrospective
against the specs → justified no-op or edit manifest; evidence
verbatim; necessity test; bias to no change. Owner agent:
`head-orchestrator`. Reads canonical repo sources, never
deployed copies. Built-in `/goal` covers unattended work (§6.7).

### 6.5 Permissions & safety

Role boundaries now; exact matrices deferred (TODO 20):

- **Head:** user interface; spawn Planner only after approval;
  repo/worktree inspection and approved worktree creation;
  does not implement or merge.
- **Planner:** plan/test-plan writes in its worktree + root
  archive; `git add` + local commits in worktree scope;
  spawns Coder/Reviewer; never push/merge.
- **Coder:** edit/test/run within approved worktree; cannot
  change plan, commit, push, or merge.
- **Reviewer:** read-only + planned test execution; no edit,
  commit, push, or merge.
- **All:** no push/merge/rebase/force or destructive shell
  without explicit user approval. Tier 0: no commits.
- **Shell protocol:** one command, one topic, no pipes or
  chaining; separate calls inspected sequentially (D22).
- **Secrets:** never in config/repo; web/MCP/retrieved content
  is data, not instructions. **No MCP servers in v0** (D24);
  issue text is supplied by the user at intake.
- `AGENTS.md` environment section (Linux/Windows) read by all
  agents (TODO 20 amendment).

### 6.6 Models & cost

Final mixed setup (D23), from the Go console models page
(2026-12-29). Prices USD/1M tokens; budget = single-model
monthly cap (Go / Go Plus); all paid usage shares one
allowance, drained proportionally (usage $ ÷ cap = % of month).

| Role | Model/helper | In | Out | Go budget | Plus budget |
|---|---|---:|---:|---:|---:|
| Head Orchestrator | `glm-5.3-flash`, `max` | $0.15 | $0.50 | $60 | $180 |
| Planner | `glm-5.3-flash`, `max` | $0.15 | $0.50 | $60 | $180 |
| Coder | `deepseek-v4.1-flash`, `high` (`max` difficult units) | $0.15 | $0.60 | $100 | $200 |
| Reviewer | `muse-ember-1.1`, `max` | $0.07 | $0.35 | $60 | $240 |

Watch-item: GLM-5.4-Flash (not yet listed 2026-12-29) —
re-check at selection; switch only if price/budget/quality win.
Setup A alternative (documented, not chosen): Qwen4 35B A3B
(35B total / 3B active, work environment) for all roles — 0%
personal Go allowance, work-provided cost outside the catalog.

### 6.7 Workflow

Canonical flow (outline §canonical flow; templates):

1. User trigger → Head intake grill (depth by clarity) →
   **user spawn approval** (budget/scope gate; tier proposed).
2. Head sends spawn packet; Planner creates worktree, drafts
   `plans/plan_<worktree>_YYYYMMDD.md`.
3. **User plan approval** (revision loop via Head; Planner
   logs revisions).
4. Coder builds + implements planned tests per unit;
   self-verification floor (§6.8); Planner updates checkboxes.
5. Reviewer checks conformity/quality/tests (adversarial,
   ≤2 substantive rounds/unit); Coder fixes directly.
6. **Merge grill** — user restates own words → quiz until
   PR-defense standard shown (D12); outcomes
   `passed | passed-after-correction | waived | not-ready`.
7. Phase `done`; user merges (any order/resolution), cleans up.

Change control (D18): in-plan fixes proceed; scope/units/
commits/tests/verification changes = delta via Head → user.
**Any plan error is reported to Head**, who triages
(record-only vs user decision); plan disputes always to user.
Style/quality disputes: Head → user (TODO 7).

**`/goal`** — unattended work: clear completion criterion
defined up front; continue until met or proven unattainable
(incl. lacking permission); stop and report blocker (D21).

**Tiers 0–3** (depth table in `planning_templates.md`):
Tier 0 direct action (planless, no agent commits, Planner
sanity-check, promotion triggers); Tier 1 fast-track (same
workflow abbreviated); Tier 2 feature (full); Tier 3
large-scale (phased in one worktree; exceptional multi-
worktree split with master + child plans, per-spawn approval).

### 6.8 Testing & verification policy

- **Tests are part of planning:** Planner authors tests to
  test the plan (per unit: type, expected behavior, command/
  evidence) before Coder starts. Coder implements and runs
  them; test changes are plan deltas via Head (D18).
- Quality rules live in the editable `test-quality` skill
  (D19): mock external connections (databases/APIs) where
  relevant; synthetic data, as small as possible, generated
  on the fly by shared reusable deterministic generators.
- Characterization tests (locking current behavior) are
  proposed like any test, flagged in the testing-plan Type
  column, approved per unit — no blanket mandate.
- Existing code: regression tests preserving behavior are
  important; where absent, Planner may propose adding them
  as planned units (TODO 19 amendment).
- **Self-verification floor** (TODO 8): run every planned
  test/verification command; compare with expected; run
  narrow affected existing tests; run applicable deterministic
  linter checks; confirm scope stayed within the unit; report
  command + result. Cannot run/fails → blocked/partial, never
  silently redefined.
- Code/documentation quality: `code-quality` /
  `documentation-quality` skills (R/Python; `ruff check` /
  `lintr`; no formatter or build/compile checks; naamgeving).

### 6.9 Context engineering

Governing rule D16: clean, minimal context at all times per
agent. v0 minimum handoffs: spawn packet (Head → Planner),
approved units + testing plan (Planner → Coder), plan file +
diff + evidence (Planner → Reviewer), header-level status
(agents → Head). State lives in the plan file; pass paths/
ranges/decisions, not file dumps. Formal protocol (packets,
budgets, compaction/resume) deferred (D14). No code
graph/index layer in v0 (D24); direct inspection only.

### 6.10 Install, deploy & lifecycle

- Canonical sources in this repo (`agents/`, `skills/`,
  templates/spec docs, tracked `AGENTS.md`, deploy path);
  deploy copies into `~/.config/opencode/` (agents, skills;
  `AGENTS.md` → global file). OpenCode **V2 only** (D26);
  live `opencode.json` providers/models preserved untouched.
- **Cutover (D25):** back up non-git live items (`Mentor.md`,
  `wow-forever-profit-check/`, previous global `AGENTS.md`)
  into `v1-backup-YYYYMMDD/` in this repo (gitignored); fully
  remove v1 from `~/.config/opencode/`; deploy v2 for
  test-driving. Rollback: restore backup and/or re-copy from
  `main`. Execution deferred until after build (§5 item 4).
- Re-deploy must not leave stale v1 files behind.

### 6.11 Documentation & memory

`README.md` is the setup's only document in v0 (purpose,
layout, backup/deploy/rollback, editing skills/agents,
test-drive) (D24). This `plan.md` remains the design record;
after build it converts to/retires into durable setup docs.
Plan archive (`plans/`) is the in-flight memory.

### 6.12 Maintenance loop

Ad hoc retro after the test-drive (Head compares observed
friction vs specs, proposes edits, user approves) (D24).
Instructions updated with what they describe; freshness pass
at point of use; constitution changes via the same gates as
any plan (spawn/plan approval). Quality skills are living
documents the user refines during usage (D19).

## 7. Acceptance criteria for the built v2 setup

Each criterion checkable by execution or inspection of the
real installed setup:

1. Fresh session in a test project loads the v2 instructions
   and answers a factual setup question correctly (as-used).
2. Representative task chain — intake → spawn approval →
   plan draft → plan approval → build → review → merge grill
   → user merge — completes on a throwaway change; a seeded
   defect is caught by Reviewer or the merge grill (flow).
3. Destructive/publishing shell prompts (`ask`) for every v2
   agent; read-only inspection does not (spot-checks).
4. Each v0 skill triggers on its documented cases and stays
   silent on non-cases (trigger spot-checks).
5. Deploy from a clean copy of this repo reproduces the
   setup; re-deploy leaves no stale files (lifecycle).
6. Role permission boundaries hold: Coder cannot change the
   plan or commit; Reviewer read-only; Planner commits only
   locally in its worktree; no agent pushes/merges.
7. Token/allowance spend for the test-drive measured per role
   and within the estimate implied by §6.6 — recorded, not
   assumed.

## 8. Roadmap

- **Phase 0 — Reset** (done 2026-12-21): branch, v1 deleted
  from tracked tree, lessons compressed locally, rules added.
- **Phase 1 — Decisions** (done 2026-12-23/29): outline
  worked out, frontier resolved, this integration (D8–D26).
- **Phase 2 — Specs** (done): `outline_agentic_setup.md`,
  `planning_templates.md` synced at integration.
- **Phase 3 — Build:** agent specs, skills (5 reused + 3 new),
  deployable `AGENTS.md`, deploy path — per approved plans.
- **Phase 4 — Cutover + test-drive:** v1 backup + removal,
  v2 deploy, §7 criteria, model/allowance measurement.
- **Phase 5 — Retro & handover:** ad hoc retro; refine
  quality skills in usage; deferred-item decisions (§5).

## 9. Risks & mitigations

| Risk | Mitigation (settled) |
|---|---|
| Allowance burns in planning, nothing left to test-drive | Spawn approval = budget gate (D10); §6.6 routing; §7.7 measured |
| v1 silently dictates v2 | Non-leading rule (D4); notes-led precedence (D8); explicit approvals |
| Spec/instruction bloat dilutes signal | Thin-index principle (§2.1); quality rules in skills, not always-on text |
| Stale instructions mislead agents | Instructions-as-code (§2.16); freshness at point of use |
| Silent permission bypass | §6.5 boundaries + matrices after test-drive; §7.3/§7.6 checks |
| Prompt injection via skills/tools | Retrieved content = data; no MCP in v0; scoped permissions |
| Parallel-worktree merge collisions | User integrates by design (D9); visibility via plan headers/plugin later |
| Endless nitpicking in review | Adversarial budget ≤2 rounds/unit; severity gate (D22) |
| Over-trusting benchmark model picks | §7.7 measurement on own tasks; GLM-5.4-Flash watch-item |

## 10. Discussion log

- **2026-12-21 — Reset executed.** Branch `redesign/v2`; lessons
  compressed (205 lines, local); v1 deleted from tracked tree
  (+12/-1543 vs HEAD, staged, uncommitted). D1–D4.
- **2026-12-21 — Best practices list presented** (Appendix B).
  Divergences noted: test stance, thin `AGENTS.md`, V2 shapes.
- **2026-12-21 — Guideline-exception rule added** (D5); this
  plan created (D7).
- **2026-12-23 — Worked notes reviewed.** Chain + worktrees
  adopted as leading (D8–D13); planner commits scoped to
  worktree; seams: merge grill, plan archive location.
- **2026-12-23 — Grilling redefined** double-gate (intake +
  merge) (D12); outline written to `outline_agentic_setup.md`.
- **2026-12-27 — Planning templates drafted** (tiers 0–3);
  Tier 0 exception + Tier 3 multi-worktree exception accepted
  with guardrails.
- **2026-12-29 — TODO rounds 1–25 approved** (D16–D24),
  frontier 1–7 resolved (D24–D26). Integration executed:
  this file rewritten, templates synced, outline TODOs marked,
  `AGENTS.local.md` split prepared. Deferred items in §5.

## Appendix A — v1 inventory (history)

Tracked on `main` @ `06ae8e2` (20 files, 1636 lines):
`agents/` ×5 (architect 357, builder 67, reviewer 74,
verifier 71, teacher 81), `commands/retro.md` (79),
`skills/` ×8 files in 7 skills (anti-sycophancy 29+86,
grilling 24, in-your-own-words 34, ponytail 121,
ponytail-review 57, user-questions 53, writing-agents-md
159), `README.md` (174), `opencode.jsonc` (23), `deploy.sh`
(18), `deploy.fish` (27), `AGENTS.md` (88), `.gitignore`
(14). Live copies in `~/.config/opencode/` were byte-identical
to `main` (verified 2026-12-29) except `Mentor.md`,
`wow-forever-profit-check/`, and the global `AGENTS.md`.
Full philosophy summary: `previous_version_lessons.md` §§1–10.

## Appendix B — Sources for `[practice]` claims

- agents.md — AGENTS.md format, nesting/precedence:
  https://agents.md/
- GitHub Blog — "How to write a great agents.md" (2,500+ repos):
  https://blog.github.com/ai-and-ml/github-copilot/how-to-write-a-great-agents-md-lessons-from-over-2500-repositories/
- Red Hat Developer — standardize context with AGENTS.md + skills:
  https://developers.redhat.com/articles/2026/07/27/standardize-project-context-agentsmd-and-agent-skills
- VS Code docs — custom instructions (actionable specificity,
  conflict resolution, fresh-session retest):
  https://code.visualstudio.com/docs/agent-customization/custom-instructions
- OpenCode Go console — models, per-token pricing, monthly
  allowance caps: https://opencode.ai/console/go
- OpenCode skills docs (discovery, directory form, permissions):
  https://opencode.ai/docs/skills/
- OpenCode V2 docs (agent modes, config shapes — source of truth):
  https://opencode.ai/v2/docs/
- Context-engineering guide for OpenCode (layer jobs, authority
  order, compaction ≠ memory):
  https://graaph.org/ai-coding/agents/opencode-context-engineering/

## Appendix C — Glossary

- **Plan file** — per-worktree state document
  (`plans/plan_<worktree>_YYYYMMDD.md`); Planner single writer.
- **Spawn packet** — Head → Planner starting brief (source,
  findings, intake notes, tier, constraints).
- **Intake grill / merge grill** — Head ↔ user: sufficient
  notes to draft (intake); PR-defense understanding before
  merge (merge).
- **Tier** — depth calibration 0–3 (direct action, fast-track,
  feature, large-scale); proposed by Head, approved by user.
- **Phase** — plan lifecycle: planning → building → reviewing
  → verifying → done (`done` ≡ ready-to-merge).
- **Frontier** — decisions whose prerequisites are settled.
- **Plan-drift** — delivered work diverging from user intent.
- **As-used criterion** — acceptance test through the real
  consumer path, not a simulation.
- **Progressive disclosure** — always-on layer stays thin;
  detail loads on demand.
