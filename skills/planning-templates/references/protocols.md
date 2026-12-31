# Plan protocols

Detailed protocols referenced by the planning core. Read this file
with `templates.md` before drafting or revising a plan.

## Spawn packet (Head → Planner)

Sent when the user approves the spawn. Fields:

- `worktree_path`: absolute path of the assigned worktree.
- `plan_path`: absolute path of the plan file in the main checkout
  `plans/` archive, Head-assigned unique (collision-checked).
- `base_commit`: Base commit sha for diffs and the merge-grill basis.
- `branch`: worktree branch name.
- `target_branch`: branch the user merges into.
- Scope limits and known assumptions.
- Verbatim user prompt and/or issue reference; Head's repo findings,
  the user notes from intake, and the proposed tier + rationale.

## Commit protocol

Coder builds the group's units and self-verifies without committing; Reviewer reviews the group's uncommitted working-tree diff against the plan; the Planner commits the group only after that review passes with blockers/majors fixed or formally accepted.

- The Planner owns `git add` and local commits **inside its worktree
  branch only**, after Coder self-verification passes, per-group
  review passes, and verification evidence is recorded. No agent
  pushes, merges, or rebases. **Never commits in Tier 0.**
- A planned commit contains exactly the units/files listed for it in
  the plan. The Planned commits table lists intended messages,
  drafted at commit time per the single-imperative-line protocol.
- **No plan file inside commits** (S6): the plan file lives only at
  the absolute Head-assigned `plan_path`.
- Material deviation from planned grouping during build → report to
  Head; delta route (change control) before committing.
- **Message format — single imperative summary line only.** No type
  prefix, no body, no unit/test lists (that evidence lives in the plan
  file). **Dutch if the codebase is Dutch, English otherwise**
  (project `AGENTS.md` declaration wins; absent that, dominant
  language of existing commits/comments, consistently repo-wide).
  Never claim tests passed upstream of recorded evidence.

## Async v2.7.0 Planner and Reviewer loops

- `subagent` is always async: it returns `{sessionID, status:
  "running"}`; the result arrives as `<background-result
  kind="subagent">` when the child goes idle. Pass only
  `agent/description/prompt/model/sessionID` (omit `model` when the
  agent default applies); there is no `background` argument.
- `state="completed"` on a background result means the child's turn
  ended, **not** that the plan is done or the unit is complete.
- Match each wake-up by `sessionID` to tracked children; ignore or
  record stale duplicate results.
- End your turn with `**Status**: waiting-children` while children
  run; never poll.
- `sessionID` resume is allowed only for direct children whose
  `parentID` equals your session; never resume a Code Mode `agent()`
  session.
- Reviewer findings loop: Reviewer → Planner → Coder. The Reviewer
  reports findings; the Planner resumes the finished Coder via its
  `sessionID` with the findings to fix; the Planner resumes the same
  Reviewer via its `sessionID` for round-2 fix verification within the
  2-round cap (a fresh Reviewer only on a major scope change). The
  Coder does not re-read unchanged files.
- Record child `sessionID`s and assigned units; update plan Phase,
  Deltas, and Revision log on each status change.

## D30 delta depth

A fast-track delta is a user-directed change that does not alter data or parsing contracts, exported behavior, or planned test expectations; it may span its implementation file plus matching test-fixture updates. Record it verbatim in the Revision log and mark review: pending batch until reviewed. Implement and self-verify; Planner sends one batched Reviewer pass for the pending fast-track batch BEFORE committing it. After that review passes (blockers/majors fixed or formally accepted), Planner makes one local batch commit, increments header Deltas by the number of commit-producing deltas in the batch, and clears review: pending batch. Never run the merge grill while review: pending batch is present and never set Phase done until it clears. Anything else is a full-route delta: Head triage, user decision, per-delta Reviewer loop.

- `Deltas` counts commit-producing post-approval revisions; Units
  remain approved scope. Header `Deltas` is incremented per S5 (by the
  number of commit-producing deltas in a batch) — never before the
  batched review passes.
- Record every delta in the Revision log; a fast-track delta is
  recorded verbatim and marked `review: pending batch`. The merge
  grill never runs while `review: pending batch` is present, and
  Phase never moves to `done` until it clears.

Mid-build deltas are classified with the same tier-decision criteria
(planning-templates core, `## Tier decision`). The Planner tags each
delta Revision-log row `track: fast` or `track: full` with a 1-line
reason. Canonical definition:
`track: fast = no contract, parsing, exported-behavior, or planned-test-expectation change, with ≤3 files touched including fixtures; track: full = anything else`.
Test-implementation fixes inside
approved test cases stay record-only per S4. `track: fast` deltas ride
the S5 batch route above; `track: full` deltas follow the full route
(Head triage, user decision, per-delta Reviewer loop). The Planner
reports a `Track suggestion:` line for pending deltas in each checkpoint
report. Head's delta-input batching stays unchanged.
Reviewer alignment: logged `track: fast` rows and their files/fixtures
are approved batch scope — verify contract preservation and the planned
verification commands; do not flag them as silent additions.

## Worked tier examples

Calibration against the tier-decision table in the planning-templates
core; hard escalation triggers rule out fast-track; examples fix
classifications, not defaults.

- (a) Cosmetic spacing/colour/legend tweak plus its fixture snapshot, ≤3 files → Tier 1; as a mid-build delta `track: fast` (fixture bytes follow a user-directed change, no assertion or threshold change). Nearest alternative: none lower (tracked code rules out Tier 0); Tier 2 only if the snapshot update would change assertions.
- (b) Join-grain/SQL aggregation change (query-result semantics = data contract) → Tier 2; `track: full`. Nearest alternative: Tier 3 when several pipelines/consumers inherit the change.
- (c) Unknown-cause bug needing a spike first → Tier 2 with a spike/decision unit first; deltas stay `track: full` until the cause is confirmed. Nearest alternative: reclassify Tier 1 at the spike checkpoint only when the confirmed fix is ≤3 files with known behavior.
- (d) Parallel independent lanes → Tier 3 multi-worktree (master plan + per-lane child plans, Head spawns lane Planners from the root session with per-spawn approval; per-lane merge grill + final integration grill); each lane alone may be Tier 1 — orchestration raises the tier; lane deltas classify per (a)/(b). Nearest alternative: Tier 2 single worktree when the lanes share a dependency and run sequentially.

## Merge grill (Head → user)

Runs after review/verification, before the user merges. Method:
first "in your own words" **from the user** (problem/intent, what
changed and why in codebase context, verification evidence,
assumptions/trade-offs/risks, likely reviewer questions), then quiz
until sufficient understanding to take ownership is shown. Skills:
grilling + anti-sycophancy. Depth by tier: Tier 1 light 2–3
questions; Tier 2 standard; Tier 3 deep.

Diff basis: quiz and review diffs run `git diff <Base>...<Branch>`
from the Base commit in the plan metadata table, never a root
working-tree diff.

Outcomes recorded in the plan header + grill log:

- `passed` — understanding shown; phase → `done`.
- `passed-after-correction` — gaps found, re-explained from the
  diff, understanding shown on re-check; → `done`.
- `waived` — user merges despite remaining gaps, explicitly recorded
  with date; → `done`.
- `not-ready` — insufficient understanding, no waiver; plan returns
  to the responsible phase, grill re-runs later.

Merging itself is the user's action outside the plan lifecycle. The
merge grill is the `verifying → done` transition.

## `/goal`

- `/goal <objective>` runs an agent unattended toward a stated
  completion criterion. Real v2.7.0 controls: pause, resume, clear;
  `rounds` / `maxRounds` / `stalls` report progress; `/goal`
  auto-pauses on server restart.
- Run `/goal` on an agent with execution permissions, never on Head
  where edit-deny blocks the work, and never where `git commit: ask`
  blocks progress.
- A clear completion criterion must be defined up front; work
  continues until the criterion is met or proven unattainable —
  including requiring an action the agent lacks permission for. On
  unattainable: stop and report the blocker; lack of permission never
  authorizes escalation.
- `/goal`'s completion loop is not a substitute for Reviewer or the
  merge grill.

## Assumptions protocol

- The plan file's **Assumptions** table is the single assumptions
  log: `assumption | status: open|confirmed|wrong | basis/evidence |
  if wrong`. `confirmed` requires evidence, not confidence.
- Assumptions are guided by facts first: inspect current
  code/files/config before assuming; prefer the closest existing
  precedent; prefer reversible, narrow assumptions.
- If an assumption becomes `wrong`: report to Head immediately → Head
  triages (record-only correction vs plan-affecting delta → user, per
  change control) → superseded assumption + correction recorded in
  the revision log.

## Shell protocol

- Use the shell tool's `workdir` parameter instead of `cd`.
- One shell invocation = **one command, one topic only**. No pipes
  (`|`), no chaining/grouping (`&&`, `;`, `||`). Flags/arguments of
  that single command are allowed.
- Run mutating steps (file writes, git mutations, commits) as
  separate inspected calls; inspect each result (command, exit code,
  relevant output) before proceeding. Batching independent read-only
  checks is allowed.
- Prefer the narrowest tool and existing project commands; keep scope
  explicit (exact paths, no broad recursive mutation by default).
- Destructive, publishing, credential, service/process, and
  privilege-escalation actions require their approval gate; general
  task approval never implies them. Never bypass restrictions via
  redirects, scripts, or indirection.
- Never expose secrets in commands, logs, reports, or plans.
