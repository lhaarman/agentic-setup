# Agentic setup outline (v2)

**Status:** outline settled in discussion, 2026-12-23. Branch
`redesign/v2`. This file is the leading outline for the new setup;
`plan.md` is the wider discussion record (candidate material,
superseded wherever this outline or the user's notes disagree).
`previous_version_lessons.md` (local, gitignored) remains
background evidence only — explicitly non-leading.

Precedence when sources conflict: (1) user's direct instructions
in discussion, (2) worked notes in `screenshot_text.md`,
(3) this outline, (4) current best practice — warn on conflict,
exceptions recorded by discussion per `AGENTS.md`,
(5) `plan.md` candidate text, (6) v1 lessons.

## Chain of command

Me (user) → Head Orchestrator → Planner → Coder / Reviewer

One primary agent (Head Orchestrator) spawns parallel planners,
one per worktree/project in the same repo. The user merges —
in self-chosen order, resolving in whatever way they like — and
handles cleanup afterwards.

## Head Orchestrator

- Primary agent; direct interface for the user.
- Only ever spawns the Planner. Planners are spawned **only with
  user approval** — this is also the budget/scope control point:
  the user approves every spawn.
- Intake: the user prompts a workflow trigger (e.g. "Resolve
  issue #52 from this repo"). The orchestrator looks at the repo,
  then asks, e.g.: "Spawn Planner subagent to plan fix for
  issue #52?"
- **Intake grill:** before starting the planner subagent that
  drafts a plan, the orchestrator grills the user until the
  notes are sufficient for the planner to start drafting.
  (Clear triggers need only the repo look + spawn question;
  vague ideas get the full grill — depth rule in TODOs.)
- Presents the drafted plan to the user for approval. User
  comments/feedback are passed by the orchestrator to the
  planner; the planner revises and re-presents until approved.
  Coder starts only after plan approval.
- **Merge grill:** before merging, the orchestrator questions
  the user on the worktree so the user understands what
  actually happened and takes ownership — no blind merges.
  Method: first "in your own words" **from the user**, then a
  quiz to get more detail until sufficient understanding is
  shown. Skills used: grilling, anti-sycophancy.
- Permissions (to be worked out in detail; sketch from notes):
  start subagent, `git worktree add`, git fetch/pull.

## Worktrees and projects

- Multiple projects/workflows run in parallel for the same repo,
  one worktree (+ branch) per planner/project. Orchestrator
  spawns and tracks them from the root worktree.
- Each plan contains: worktree/branch name, planned commits,
  method of verification. Approach is somewhat test-driven.
- Plan archive lives in the root repo: one plan file per
  worktree/project, filename pattern `plan_<worktree>_<date>.md`,
  written and maintained by the planner (single writer).
  The plan file is the state: units as TODO checkboxes crossed
  off as they complete. No additional handoff documents.
- Planner scope is limited to its own worktree. Local commits
  on the worktree branch: yes. Push: no. Merging: user only.
- After the user merges, the user handles worktree cleanup.

## Planner

- Mode: primary/subagent (final mode in TODOs).
- Writes out change units and the plan, with TODO items to
  cross off; updates the plan file through coder/reviewer
  feedback (and user feedback relayed via the orchestrator).
- Spawns Coder and Reviewer (after plan approval).
- Writes to the root repo plan archive; `git add` + local
  commit within its worktree scope.

## Coder

- Cannot change the plan.
- Builds code and writes unit-tests according to the approved
  plan (somewhat test-driven). Code standards for code and
  documentation must be clear (definitions in TODOs).
- Specific way of documenting tests (format in TODOs).
- Self-verification: agent self-verifies its work; the floor
  (what must be run/observed before reporting done) is in TODOs.
- Permissions (sketch): write to files, run commands.

## Reviewer

- Read-only, plus execute code (tests).
- Checks code quality, test quality, and **plan conformity**
  (reads the plan from the root repo plan archive).
- Somewhat adversarial toward the Coder: try to prove the work
  wrong; yield if nothing is found (adversarial protocol).

## Canonical flow (example)

1. User: "Resolve issue #52 from this repo."
2. Head Orchestrator inspects the repo; intake-grills if the
   trigger is vague; asks: "Spawn Planner subagent?"
3. User approves the spawn (budget/scope gate).
4. Planner drafts `plan_<worktree>_<date>.md` in its new
   worktree: units, planned commits, verification method.
5. Head presents the plan; user reviews and comments.
6. Head passes comments to Planner → revised plan → user
   approves.
7. Planner spawns Coder; Coder builds + writes tests per plan,
   self-verifies; Planner updates checkboxes.
8. Reviewer checks quality + plan conformity (adversarial);
   findings go back through the Planner.
9. Ready: Head runs the merge grill (user restates in own
   words → quiz) until the user sufficiently understands the
   changes to take ownership.
10. User merges (any order, any resolution) and cleans up.

## Supporting protocols (named, to be worked out)

- **Context protocol** — give sufficient info to subagents,
  keep context clean. Formal version deferred until after the
  basic setup stands; minimal spawn-packet/handoff content
  applies from day one.
- **Task-track protocol** — tiers (incl. fast-tracks) calibrate
  grill/review/verification depth by plan size and risk.
- **Assumptions / `/goal` protocol** — making assumptions to
  keep working, reporting them, processing feedback — including
  a protocol for wrong assumptions and the guidelines that
  guide assumptions.
- **Adversarial protocol** — reviewers (and grills) try to
  prove work/claims wrong, and yield when nothing is found.
- **Shell protocol** — how agents use the shell (details with
  permissions, TODO).
- **Verification** — agent self-verification + how user/
  reviewer verify (per-plan verification method + merge grill).
- **Commit(s) plan** — planned commits per plan + commit
  message protocol/guidelines.
- **Working with new vs existing code** — protocol TODO.
- **Good templating** for plans and reports.

## Plugin (auxiliary — after the setup stands)

- TUI view (bottom right) showing the orchestrator's
  subagents' worktrees/branches.
- Per worktree: Phase (building/testing/verifying) and Stage
  (e.g. X/Y build units done); hover shows plan progress
  (TODO checkboxes).
- Plugin reads the plan files; the minimal plan-file fields
  must therefore be stable from day one (see TODOs).

## Deferred / parked (explicit)

- Plugin build — after the setup.
- Formal context-management protocol — after the setup.
- Deploy coexistence with the live v1 config in
  `~/.config/opencode/` and rollback — ignored for now.
- Full per-agent permission lists — to be worked out.
- `AGENTS.md` will be updated to conform to the built setup.

## TODO

Resolved 2026-12-29 (see `plan.md` §4, D16–D26); details in
`planning_templates.md`:

- [x] Minimal plan-file fields (v0) + `YYYYMMDD` date + phases
      `planning→building→reviewing→verifying→done` (D17).
- [x] Spawn packet v0 contents (D17).
- [x] Intake grill depth rule + pass conditions (D17).
- [x] Merge grill pass conditions (PR-defense standard) +
      waiver recording (D12/D17).
- [x] Tier/fast-track depth calibration (D17).
- [x] Mid-build change control; plan errors → Head triage (D18).
- [x] Coder/Reviewer dispute path: style/quality → Head → user;
      plan disputes always to user (D18).
- [x] Coder self-verification floor (D17).
- [x] Code quality → editable `code-quality` skill; R/Python,
      linter-first, naamgeving (D19).
- [x] Test quality → editable `test-quality` skill; mocks,
      synthetic on-the-fly data (D19).
- [x] Documentation quality → editable `documentation-quality`
      skill (D19).
- [x] Plan/update/report templates in `planning_templates.md`,
      synced (D17).
- [x] Commit plan + message protocol: single imperative line;
      Dutch if codebase Dutch, English otherwise (D20).
- [ ] Context protocol (formal): handoff packets, keeping
      subagent context clean — after the setup stands. Governing
      rule (clean/minimal always) is live now (D16).
- [x] `/goal` protocol: unattended work, clear completion
      criterion, stop when met/unattainable; assumptions log in
      plan file; wrong-assumption repair via Head (D21).
- [x] Task-track protocol: plan file is the source of truth (D24).
- [x] Shell protocol: one command, one topic, no pipes (D22).
- [x] Adversarial protocol: quote quality-skill guideline,
      max 2 substantive rounds/unit (D22).
- [x] Working with new vs existing code: regression tests
      important; add where absent, per-unit approved (D19).
- [ ] Per-agent permission lists (worked out later, after
      test-drive; role boundaries + `AGENTS.md` environment
      section live now — D19/D20-plan §6.5).
- [ ] Plugin specification (view, hover, phases) — after the
      setup stands (D14).
- [x] Model per role + budget routing: Setup B; spawn approval
      is the control; GLM-5.4-Flash watch-item (D23).
- [x] Language conventions for artifacts (D20).
- [x] Planner mode: `all` (user-direct + Head-spawnable) (D24).
- [x] Deploy coexistence → fully remove live v1, backup in-repo
      (`v1-backup-YYYYMMDD/`, gitignored), deploy v2, rollback
      from backup/`main`; execution after build (D25).
- [x] Integrate this outline into `plan.md` (2026-12-29).
