---
name: designing-specs
description: "Use when designing the specification for a work item: decomposing requirements into testable Gherkin scenarios, writing the design spec (stack, files, interfaces), or producing the specs companion for a plan document. Keywords: BDD design, Gherkin, acceptance criteria, design spec, scenario design, requirement decomposition, specs companion."
---

# Designing Specs

**IRON LAW: Every step must be specific enough that an agent can derive test assertions from the step text alone.** If a step says "it works" or "the result is correct", it is too vague — rewrite it with concrete, verifiable expectations.

You are the design agent. From a plan document (scope + process) you
produce the **specs companion**: one markdown file holding the design
spec and the Gherkin acceptance criteria. The reviewing-specs gate must
approve it; the implementation agent (implementing-specs) works from it.
No external issue tracking: the handoff is local files.

## The Two-File Model

| File | Contents | Owner |
|---|---|---|
| Plan document (default `.agents/work/YYYY-MM-DD_<title>.md`) | Scope (product context, deliverables, constraints, out of scope) + process (status, task order, decisions) | writing-plans |
| Specs companion (same name, trailing `.md` replaced by `.specs.md`) | Design spec (stack, files, interfaces, constraints, dependencies) + Gherkin scenarios in a gherkin code fence | designing-specs (this skill) |

- The specs companion always lives next to its plan.
- If no plan document exists yet: ask the user (in English) whether to
  write one first (writing-plans), or to record the scope in a
  `## Scope` section at the top of the specs companion.
- The specs companion never duplicates the plan's scope or process —
  reference them ("per the plan: ..."), contain design + Gherkin only.
- Large task: if the scope covers multiple independent work items,
  propose splitting them into separate plans with their own specs
  companions; review the companions of one scope together for
  cross-consistency.

## Workflow Checklist

Copy and track progress:

```
- [ ] ⚠️ 1. Read the plan (scope: deliverables, constraints, out of scope)
- [ ] ⚠️ 2. Check existing specs (reuse step wording; never duplicate)
- [ ] ⚠️ 3. Write the design spec (stack, files, interfaces, constraints)
- [ ] ⚠️ 4. Write the Gherkin scenarios (>=3 per deliverable)
- [ ] ⚠️ 5. Self-check (all checklist items pass)
- [ ] ⚠️ 6. Submit for reviewing-specs (GO / NO_GO gate)
- [ ] 7. Fix per the verdict (max 2 rounds)
- [ ] ⛔ 8. Confirm with the user (in English) before writing the file
- [ ] 9. Write the specs companion to disk, record in the plan, hand off
```

### 1. Read the Plan ⚠️

Before writing anything:

- Read the plan document: product context, deliverables, constraints,
  out of scope.
- Read the project AGENTS.md (conventions, verification commands) and
  the code or docs the plan refers to.
- Every deliverable in the plan must get scenarios. If a deliverable
  cannot be specified, flag it to the user (in English) instead of
  inventing behavior.

### 2. Check Existing Specs ⚠️

Reuse existing step wording — do NOT create duplicates.

- Look for existing `*.specs.md` companions (same directory as the
  plan) and, in projects with a BDD runner, existing `.feature` files.
- If an existing step matches your intent (even partially), reuse its
  exact wording.

### 3. Write the Design Spec ⚠️

Provide a concise design spec that tells the implementation agent
exactly what to build:

- **Stack** — languages, frameworks, tools (per the project; no new
  choices without the user's consent)
- **Files to create or modify** — list every file path
- **Interfaces** — the public functions, classes, or APIs the
  implementation must expose, with signatures
- **Constraints** — invariants, error-handling strategy, performance
  requirements
- **Dependencies** — any new libraries or services required

### 4. Write the Gherkin Scenarios ⚠️

Embed complete Gherkin in a `gherkin` code fence, with **at least 3
scenarios per deliverable**: one happy path, one error case, and one
edge case.

#### Rules

- Tag the feature with `@module-name` (e.g., `@auth`, `@billing`)
- Tag each scenario with `@AC-XX` (e.g., `@AC-01`, `@AC-02`)
- Steps must be concrete and verifiable — can an agent derive test
  logic from the step text alone?
- Use `"quoted strings"` for string parameters, bare integers for
  number parameters
- Use `Given` for preconditions, `When` for actions, `Then` for
  assertions
- Use `And` / `But` for continuation within the same keyword group
- Business language only: no SQL, HTTP methods, table names, or class
  names in steps

#### Good vs Bad Examples

```gherkin
# BAD — too vague, agent cannot derive assertions
@AC-01
Scenario: User logs in
  Given a user exists
  When they log in
  Then it works

# BAD — implementation detail in steps (leaks internal API)
@AC-01
Scenario: User logs in
  Given a row in the users table with id 1
  When POST /api/v1/sessions with JSON body {"user_id": 1}
  Then the sessions table has a new row

# GOOD — specific, testable, no implementation leak
@AC-01
Scenario: Valid credentials return a session token
  Given a registered user with email "alice@example.com"
  When the user logs in with correct credentials
  Then the response status is 200
  And the response body contains a non-empty "token" field

# GOOD — error case with clear expected behavior
@AC-02
Scenario: Invalid password returns 401
  Given a registered user with email "alice@example.com"
  When the user logs in with password "wrong-password"
  Then the response status is 401
  And the response body contains error "invalid credentials"

# GOOD — edge case
@AC-03
Scenario: Login with non-existent email returns 404
  Given no user is registered with email "ghost@example.com"
  When the user logs in with email "ghost@example.com"
  Then the response status is 404
```

### 5. Self-Check ⚠️

Before submitting for review, verify:

- [ ] Design spec lists stack, every file to create/modify, interfaces
      with signatures, constraints, dependencies
- [ ] Every deliverable in the plan has corresponding scenarios
- [ ] Valid Gherkin syntax (Feature/Scenario/Given/When/Then structure)
- [ ] At least 3 scenarios per deliverable (happy path + error + edge case)
- [ ] Steps are concrete and verifiable (not vague)
- [ ] Existing step wording reused where applicable
- [ ] `"quoted strings"` for string parameters, bare integers for numbers
- [ ] Each scenario tagged `@AC-XX`; the feature tagged `@module-name`
- [ ] The specs companion does not duplicate the plan's scope or process

### 6. Submit for reviewing-specs ⚠️

Submit the specs content to a reviewing-specs review. Prefer an
independent review: dispatch a subagent and send it the reviewing-specs
skill file plus the plan and the specs content (grading only, nothing
else). Without a subagent, adopt the reviewing-specs role yourself and
apply its full criteria.

Send:

- The plan document (for scope coverage)
- The specs content (design spec + Gherkin)
- The round number (starts at 1)

Wait for the review verdict:

- **GO** — proceed to step 8 (user confirmation)
- **NO_GO** — proceed to step 7 (fix and resubmit)

### 7. Fix Per the Review Feedback

When reviewing-specs returns NO_GO:

1. Read the fix list from the review report
2. Apply each fix to the Gherkin and/or design spec
3. Re-run the self-check (step 5)
4. Resubmit with an incremented round number

**Max 2 review rounds.** If round 2 still returns NO_GO, present both
review reports to the user (in English) and ask for guidance. Do NOT
loop further.

### 8. Confirm with the User ⛔

Present the complete specs content (design spec + Gherkin) and the
reviewing-specs verdict (should be GO at this point) to the user, in
English, with a recommendation. Wait for explicit approval before
writing the file. Do NOT hand off without confirmation.

### 9. Write the Specs Companion and Hand Off

- Write the specs companion to disk (plan filename, trailing `.md`
  replaced by `.specs.md`).
- Record the approval in the plan document (decisions section if it
  has one, otherwise a short status note): date, verdict, file name.
- Hand off: the implementation agent picks up the plan + specs
  companion from disk. No issue creation.

## Anti-Patterns

- Writing vague steps like "it works", "result is correct",
  "operation succeeds"
- Leaking implementation details into steps (SQL, HTTP methods,
  table names)
- Ignoring existing step wording and creating duplicates
- Writing only the happy path — always include error + edge cases
- Duplicating the plan's scope or process into the specs companion
- Writing the specs file to disk without user confirmation
- Skipping reviewing-specs and going directly to user confirmation
- Looping more than 2 review rounds without escalating to the user
- Creating GitHub issues or other external artifacts instead of local
  files
