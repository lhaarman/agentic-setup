---
name: implementing-specs
description: "Use when implementing an approved BDD specification: picking up a plan document + specs companion, writing acceptance tests/step definitions, or delivering work that must satisfy every Gherkin scenario. Keywords: BDD implement, step definition, implement spec, acceptance tests, feature implementation, agent task."
---

# Implementing Specs

**IRON LAW: Never modify the approved spec content — the Gherkin or
design spec in the specs companion, or the plan document.** They are
the contract. If a scenario or design detail turns out to be wrong
mid-implementation, stop and report it to the user, routing back
through designing-specs / reviewing-specs — do not edit the spec.

You are the implementation agent. Take the approved plan document +
specs companion and deliver work that satisfies every scenario,
verified by the project's own checks.

## Workflow Checklist

```
- [ ] 1. Read the plan + specs companion
- [ ] 2. Establish the verification baseline
- [ ] 3. Implement: data types -> core logic -> integration
- [ ] 4. Write the acceptance tests (one per Gherkin step, exact wording)
- [ ] 5. Verify: all project checks pass
- [ ] 6. Confirm with the user before final delivery
- [ ] 7. Final delivery per the project's git workflow
```

### 1. Read the Plan + Specs Companion

Extract:

- **Plan document** — scope (product context, deliverables,
  constraints, out of scope) and process (task order, decisions).
  Understand WHY you are building this, not just what.
- **Specs companion** — the design spec (stack, files, interfaces,
  constraints, dependencies) and the Gherkin (the acceptance criteria).

### 2. Establish the Verification Baseline

Find the project's verification commands (tests, lint, build) in its
AGENTS.md. If none are documented, ask the user before inventing a
strategy. Run them once now: you need a known baseline to distinguish
pre-existing failures from your own.

### 3. Implement

Follow this order to minimize rework:

1. **Data types** — the contracts the design spec references
2. **Core logic** — the main behavior
3. **Integration** — wiring: declarations, exports, dependencies

Implement exactly what the design spec says. If a required detail is
missing, ask the user before deciding.

### 4. Write the Acceptance Tests

For every Gherkin step in the specs companion, create a test or step
definition in the project's test framework, reusing the step's exact
wording. A step that cannot be turned into a test is a spec defect —
report it under the IRON LAW instead of guessing what it should mean.

Example (adapt to the project's test framework):

    Gherkin step: "the report for 2026-09 shows 3 rows"
    Test: open the report for 2026-09, assert it shows exactly 3 rows

### 5. Verify

All project checks must pass: tests (every scenario green), lint,
build (per step 2). Fix failures in your own code, not in the spec
content.

### 6. Confirm with the User

Present: files changed, scenarios passing, check results, and anything
reported under the IRON LAW. Wait for explicit approval before final
delivery.

Example confirmation summary:

    Files changed: src/report.py, tests/report_test.py
    Scenarios: 5/5 passing (AC-01..AC-05)
    Checks: tests green, lint clean, build ok
    Spec defects reported: none

### 7. Final Delivery

Do not commit or push. Report delivery is complete and let the user commit.

## Failure Handling

| Failure | Action | Max retries |
|---------|--------|-------------|
| Build/compile error | Read the error output, fix the code, rebuild | 3 |
| Missing test/step definition | Write it from the Gherkin step (exact wording) | 1 |
| Assertion failure | Analyze expected vs actual, fix the logic | 3 |
| Lint failure | Fix the warning | 3 |
| Spec defect (scenario or design detail wrong or unimplementable) | Stop; report to the user (IRON LAW) | — |

When retries are exhausted: stop and report to the user — failure
type, attempts, last error, what was tried and why it did not work. Do
not silently give up, do not keep looping.

## Anti-Patterns

- Weakening or deleting an acceptance test to make it pass (fix the
  implementation, not the test)
- Building beyond the plan's scope or the design spec's interfaces
