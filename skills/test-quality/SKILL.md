---
name: test-quality
description: "Test quality definitions: tests are authored in planning, mock external connections, and use small reusable synthetic data generated on the fly. Load when designing a testing plan, writing or reviewing tests, proposing characterization or regression tests, or judging test quality. Do not use to add tests beyond the approved plan."
---

# Test Quality

Living rules for test quality. The canonical editable source
is this file in the setup repo; refine it during usage.
Tests are **part of planning**: the Planner authors them
(per unit: type, expected behavior, command/evidence) before
Coder starts. Coder implements and runs them; test-scope
changes are plan deltas via the orchestrator.

## Rules

- Test observable behavior and contracts, not implementation
  details, where feasible.
- Cover what the plan states: happy path, boundaries/edge
  cases, error paths, regression behavior. No blanket
  coverage target; the approved testing plan defines scope.
- **Mock external connections where relevant** — databases,
  APIs/network, external services. Tests must not depend on
  live external systems unless the approved testing plan
  explicitly defines an integration check.
- **Synthetic data, as small as possible, generated on the
  fly** — prefer a shared helper/fixture function so multiple
  tests reuse the same generator; parameters allow minimal
  variants for specific cases. No production/sensitive data.
  Generators must be deterministic: same input, same data.
- Tests are deterministic and isolated; control randomness,
  time, and external state.
- Prefer test-first where expected behavior can be specified
  before implementation. For bug fixes, reproduce the failure
  with a test first where feasible.
- **Characterization tests** (locking in current behavior of
  existing code) and **regression tests** preserving existing
  behavior are proposed like any other test, outlined
  identically (expected behavior + evidence), and approved
  per unit. No blanket mandate.
- Never weaken, skip, or delete a planned test to make it
  pass. Suspected plan errors go to the orchestrator.
- Test names describe behavior; comments explain only
  non-obvious setup or expectations.
- Non-code changes use a planned command/manual evidence
  check instead of a forced unit test.

## Conventions

- **Python:** pytest; `test_*.py` files; fixtures for shared
  synthetic-data generators.
- **R:** testthat; `test-*.R` files; helper files for shared
  generators (e.g. `helper-data.R`).
