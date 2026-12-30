---
name: planning-templates
description: "Plan-file template, tier calibration (0-3), spawn packet, plan presentation, revision/reviewer loops, merge grill, commit and shell protocols. Load when drafting or updating a plan, proposing a tier at a spawn question, composing a spawn packet, or running review/revision/merge-grill loops. Do not use for Tier 0 direct actions (no plan artifacts) or for implementation work."
---

# Planning Templates

Template for the Planner agent to draft plans. Summary/info is
also available to the Orchestrator (Head) to properly delegate
and track state. Language: English, with Dutch domain terms
retained where they are the term (e.g. *naamgeving*).

## Generic planning artifacts (tier-independent)

The same artifacts exist at tiers 1–3; tiers scale depth and
brevity, never the workflow gates (spawn approval → plan
approval → build → review → merge grill → user merge).
Tier 0 is the defined exception: no plan artifacts at all.

| Artifact | Produced by | Used by |
|---|---|---|
| Spawn packet (Head → Planner) | Head Orchestrator | Planner starts drafting with sufficient notes |
| Plan file `plans/plan_<worktree>_YYYYMMDD.md` | Planner (single writer) | Head tracking, Coder, Reviewer, plugin (later) |
| Plan presentation (chat) | Head Orchestrator | User approves / comments |
| Revision log (in plan file) | Planner | Audit of user comments → plan changes |
| Assumptions log (in plan file) | Planner, confirmed by user findings | Grill + mid-build change control |
| Verification evidence (in plan file) | Coder runs, Planner records | Reviewer, merge grill |
| Merge grill + outcome (in plan file) | Head Orchestrator with user | Gate to `done`; user merges |

Worktree slug: Head proposes (lowercase, hyphenated, derived
from trigger, e.g. `issue-52-fix`), unless user-specified.
Same-day filename collision: append `-2`, `-3`, … (draft
default, refine with usage).

## Plan file template (tiers 1–3)

```markdown
# Plan — <goal in one line>

- Repo: <repo>   Worktree: <slug>   Branch: <branch>
- Tier: <1|2|3> — <rationale>   Phase: planning|building|reviewing|verifying|done
- Source: <prompt -> orchestrator -> planner |
            prompt -> issue -> orchestrator -> planner | …>
- Units: X/Y done   Verification: <pending|passed|failed>
- Deltas: <N>
- Grill outcome: <pending|passed|passed-after-correction|waived|not-ready>

## Goal (in your own words)
<What the user asked for, in the user's terms — restated by the
user, not paraphrased by the Planner. Outcome is whatever the
request demands: report, fix, feature, refactor.>

## Assumptions
| # | Assumption | Status | If wrong |
|---|---|---|---|
| A1 | … | open|confirmed|wrong | … |

## Change units
| Unit | Status | Files | Change | Planned commit | Test/verify |
|---|---|---|---|---|---|
| U1 | ☐ | `path` | … | C1 | T1 |

## Planned commits
| Commit | Units | Notes |
|---|---|---|
| C1 | U1 | Message drafted at commit time (see Commit protocol). |

## Testing plan (tests are part of planning)
| Test | Unit | Type | Expected behavior | Command / evidence |
|---|---|---|---|---|
| T1 | U1 | unit|integration|characterization|manual|command | … | … |

## Verification evidence
<Commands run, results, per unit. Record outcomes, not dumps.>

## Revision log
| Date | From | Comment / delta | Plan change |
|---|---|---|---|

## Merge grill log
- Date: … · Outcome: …
- Gaps found: … · Corrections: …
```

Notes:

- **Header `Source`** records provenance as an arrow chain
  (e.g. `prompt -> orchestrator -> planner`,
  `prompt -> issue -> orchestrator -> planner`). Issue naming
  is sufficient reference; the user supplies issue text at
  intake.
- **Planned commits are always listed** (every tier). Current
  granularity expectations: Tier 1 usually 1 commit, Tier 2
  usually 1–2; refined through usage testing. Commits group
  units; they need not map 1:1. Commit messages are drafted
  at commit time per the Commit protocol below.
- **Deltas** counts commit-producing post-approval revisions;
  Units remain approved scope.
- **Testing plan is authored by the Planner** before Coder
  starts. Each test row states expected behavior and evidence.
  *Characterization tests* (locking in current behavior of
  existing code) are proposed like any other test, flagged
  in the Type column, outlined identically, and approved
  per unit as part of plan approval — no blanket mandate.
  Regression tests preserving existing behavior follow the
  same rule; where coverage is absent the Planner may propose
  adding them.
- **Assumptions:** full table Tier 2+; Tier 1 one-line entries
  in the same table. Status `wrong` triggers correction via
  the revision log and, if scope changes, re-approval.
  **Any plan error is reported to the orchestrator**, who
  triages: record-only correction stays in-plan; scope-
  affecting deltas go to the user.
- **Phases:** `ready-to-merge` ≡ `done`. The merge grill is
  the `verifying → done` transition; merging itself is the
  user's action outside the plan lifecycle.

## Tier selection

Head proposes the tier at the spawn question, with rationale.
Cues: files/units touched, existing tests or behavior
affected, ambiguity, reversibility. Unsure → round up.
If the user explicitly defines/requests a tier, it stands —
but pushback is allowed via the **anti-sycophancy** process
(treat the tier claim as a claim: extract, assess on
evidence, conclude first). Record tier + rationale in the
plan header. Outgrowing the tier mid-plan: Planner flags
through Head; user re-approves the delta (see change control).

## Tier depth calibration

| Dimension | Tier 0: Direct action | Tier 1: Fast-track | Tier 2: Feature | Tier 3: Large-scale |
|---|---|---|---|---|
| **Intake grill** | None; command must fully define action + done criterion | Light: repo inspection + spawn question if clear | Standard: grill until notes suffice to draft | Full: ambiguities, assumptions, alternatives; may include spike/decision units |
| **Plan approval** | None; no plan file | Minimal but complete abbreviated plan | Full plan: units, planned commits, testing plan, assumptions | Full master plan; per-phase approval; child plans if split across worktrees |
| **Build/testing** | Execute commanded action only; no tracked-code changes | Implement planned unit(s); planned verification command/test | Implement per units; tests authored in planning, run as evidence | Build per phase; phase gate only after verification evidence |
| **Review** | None | Light conformity check: scope/units match plan; verification rerun | Full reviewer check: plan conformity, code quality, test quality, adversarial | Full review per phase/worktree + final integration review |
| **Verification** | Reported command result only | One/few planned checks with expected result | Full testing plan evidence per unit | Per-unit + per-phase + integration evidence |
| **Merge grill** | None; no merge/commit | Light ownership check: problem, actual change + why, verification, surprises | Standard ownership defense: assumptions, trade-offs, merge impact/risk | Deep defense: alternatives, failure modes, phase/worktree dependencies |
| **Worktree** | None | One | One | One by default; exceptional split only with per-spawn approval |

## Tier 0 — Direct action

Not a plan: a direct motion to action. The user's command
fully defines the action and its done criterion ("Make the
venv", "Re-run all regression tests"). User approaches the
Orchestrator as direct intermediary; the Planner is only
minimally involved.

Rules (explicit exception, by definition planless):

- No plan file, no worktree, no plan approval gate, no
  testing plan — tests are neither required nor defined,
  because the command defines done.
- **Agent never commits in Tier 0.**
- Planner's minimal role: sanity-check the action —
  validity, prerequisites present, inconsistencies/errors
  that motivate moving beyond Tier 0, improvements within
  the commanded scope. Coder executes (or plain command run).
- **Promotion triggers:** the action needs interpretation
  or choices, expands beyond the command, or turns out to
  change tracked code → stop, promote to Tier 1.

## Tier 1 — Fast-track

Same workflow, abbreviated artifacts. Small refactoring or
simple bug fix outsourced to the agent (e.g. "One unit-test
is failing, report why and propose a fix" — outcome is
whatever the request demands, report or fix, at smaller
scale). Intake: repo look + spawn question normally suffice.
Plan file: minimal but complete (usually 1 unit, 1 planned
commit, testing plan = the one verification command with
expected result). Light merge grill (2–3 ownership questions:
what changed, how verified, anything surprising).

## Tier 2 — Feature

Minor/medium change beyond fast-track scope; more user
feedback, user kept in the loop. Full plan file: units in
tabular format, planned commits (usually 1–2), testing plan
in tabular format — unit/code tests, or a plan for a
different test type operated by the agent, or by the user
if necessary or requested. Assumptions table mandatory.
Standard intake grill and standard merge grill.

## Tier 3 — Large-scale feature and changes

Major change requiring extensive pre-planning and analysis
so implementation can proceed effectively one-shot per
phase. Plan may be split into phases within the one
worktree, with user feedback/approval between phases.
Exceptionally (supported case), a Tier 3 plan may outgrow
one worktree: plans are saved in the repo-root archive and
each Planner works in its own git worktree. Structure:
one master plan file (phases, worktree map, planned commits
per phase) plus one child plan file per worktree, cross-
linked in both headers; every parallel Planner spawn is
communicated to the user and individually approved.
Merge grill per worktree on completion, plus a final
integration grill on the master plan. Deep grills.

## Spawn packet (Head → Planner)

Sent when the user approves the spawn. Minimum contents:

- Source: provenance chain, user's verbatim prompt and/or
  issue reference (the user supplies issue text at intake).
- Head's repo findings from the intake look.
- User notes from the intake grill (sufficient to draft).
- Tier proposed (+ rationale) and tier requested by user, if any.
- Constraints: repo, worktree slug/branch, archive filename,
  scope limits, known assumptions.

## Plan presentation (Head → user, chat)

Short chat summary, file linked: goal, tier + rationale,
units table (condensed), planned commits, testing plan
(one line per test unit), top assumptions, verification
method, open questions. Ends with approval question:
Approve / Modify (comments relayed to Planner) / Cancel.

## Plan updates (inside the plan file)

- Header fields (`Phase`, `Units`, `Verification`,
  `Grill outcome`) updated in place as work progresses.
- Header `Deltas` incremented with each commit-producing
  delta.
- Units checked off (Status column / `☐`→`☑`) only on
  verified evidence recorded in Verification evidence.
- Revision-log row for: user comments, **plan errors
  reported to Head + Head's triage decision**, assumption
  status changes, approved deltas.
- No separate update documents; the plan file stays the state.

## Revision loop

User comments → Head passes to Planner → Planner records
them in the revision log, revises the plan file, Head
re-presents. Loop until user approves. Coder starts only
after approval. Mid-build scope/affecting changes follow
the same loop for the delta (change control).

## Delta depth

**Delta depth.** A mid-build delta is scaled by the delta
itself, not the parent tier. *Fast-track deltas* — user-
directed, single-file, within the approved unit's artifact
type (presentation/wording/formatting) — are recorded in
the revision log, implemented by the Coder, and reviewed
as a batch: one Reviewer pass covering consecutive
fast-track deltas, or at the next natural gate (phase
transition, merge grill), with one batched commit.
*Full-route deltas* — anything changing scope, units,
tests, verification method, or touching files outside the
approved unit — keep the per-delta Reviewer loop.

## Reviewer loop

Reviewer checks code quality, test quality, and plan
conformity against the plan file. Coder fixes findings
directly. Only plan-level changes (scope, units, tests)
loop Planner → Head → user. Disputes on style/quality:
both sides present evidence → Head Orchestrator →
user if unresolved. **Plan disputes always go to the
user.** Findings quote the applicable quality-skill guideline.

## Merge grill (Head → user)

Runs after review/verification, before user merges.
Method: first "in your own words" **from the user**
(the user must be able to explain the change as if
defending it in a PR or to a colleague — problem/intent,
what changed and why in codebase context, verification
evidence, assumptions/trade-offs/risks, likely reviewer
questions), then quiz until sufficient understanding to
take ownership is shown. Skills: grilling +
anti-sycophancy. Depth by tier (see table).

Outcomes recorded in the plan header + grill log:

- `passed` — understanding shown; phase → `done`.
- `passed-after-correction` — gaps found, re-explained
  from the diff, understanding shown on re-check; → `done`.
- `waived` — user merges despite remaining gaps,
  explicitly recorded with date; → `done`.
- `not-ready` — insufficient understanding, no waiver;
  plan returns to the responsible phase, grill re-runs later.

## Phase enum

`planning → building → reviewing → verifying → done`
(`building` = coding + software testing; `reviewing` =
code review; `verifying` = did actions match the plan and
hit the intent). `done` = ready-to-merge; the user merges
outside the plan lifecycle and handles cleanup. Tier 0 has
no phases.

## Commit protocol

- The Planner owns `git add`/local commits **inside its
  worktree only**. No agent pushes, merges, or rebases.
  **Never commits in Tier 0.**
- A planned commit contains exactly the units/files listed
  for it in the plan. Planner commits a unit only after
  Coder self-verification passes, reviewer findings are
  fixed or formally accepted, and verification evidence is
  recorded. Plan-file updates ride in the relevant planned
  commit, or in a separate `plan` commit listed in the plan.
- Material deviation from planned grouping during build →
  report to Head; delta route (change control) before
  committing.
- **Message format — single imperative summary line only.**
  No type prefix, no body, no unit/test lists (that evidence
  lives in the plan file). **Dutch if the codebase is Dutch,
  English otherwise** (project `AGENTS.md` declaration wins;
  absent that, dominant language of existing commits/comments,
  consistently repo-wide). Never claim tests passed upstream
  of recorded evidence.

## `/goal` and assumptions protocol

- `/goal` is used when the user wants an agent to work
  something **unattended for a while**. A clear completion
  criterion must be defined up front; work continues until
  the criterion is met or proven unattainable — including
  requiring an action the agent lacks permission for. On
  unattainable: stop and report the blocker; lack of
  permission never authorizes escalation.
- The plan file's **Assumptions** table is the single
  assumptions log: `assumption | status: open|confirmed|wrong
  | basis/evidence | if wrong`. `confirmed` requires
  evidence, not confidence.
- Assumptions are guided by facts first: inspect current
  code/files/config before assuming; prefer the closest
  existing precedent; prefer reversible, narrow assumptions.
- If an assumption becomes `wrong`: report to Head
  immediately → Head triages (record-only correction vs
  plan-affecting delta → user, per change control) →
  superseded assumption + correction recorded in the
  revision log.
- `/goal`'s completion reviewer is not a substitute for
  Reviewer or the merge grill.

## Shell protocol

- One shell invocation = **one command, one topic only**.
  **No pipes** (`|`), no chaining/grouping (`&&`, `;`, `||`).
  Flags/arguments of that single command are allowed.
- Sequential steps are separate calls; inspect each result
  (command, exit code, relevant output) before proceeding.
- Prefer the narrowest tool and existing project commands;
  keep scope explicit (exact paths, no broad recursive
  mutation by default).
- Destructive, publishing, credential, service/process, and
  privilege-escalation actions require their approval gate;
  general task approval never implies them. Never bypass
  restrictions via redirects, scripts, or indirection.
- Never expose secrets in commands, logs, reports, or plans.
