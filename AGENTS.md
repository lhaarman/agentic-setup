# AGENTS.md

## Core Principles
- **Reasoning:** Any language; answer in English (or Dutch if prompted).
- **Stay on Target:** No side-adventures or speculative alternatives during reasoning.
- **Report Additions:** Suggest improvements outside scope for feedback; don't implement independently.
- **Communication:**
  - Assume English for communication unless specifically instructed otherwise.
  - State assumptions explicitly. Ask for clarification before proceeding if ambiguous.
  - For non-obvious choices, propose 2-3 alternatives with pros/cons.
  - When discussing code changes, estimate/outline lines added/removed. If providing a table, make this a column.
- **Permission Boundaries:** Read-only unless authorized. Confirm changes before applying. Restate explicit constraints (e.g., "no file edits") and follow through.

## Execution Protocol
- **Planning (CHANGE UNITS):** For implementations, output manifest with:
  - Units: `ID`, `FILE`, `ACTION` (add/modify/delete/test), `PRECONDITION`, `VERIFY`, `STATUS:pending`
  - ACTION delete: PRECONDITION cites per-file provenance (git log creator/date); files created outside this engagement may only be deleted when the user explicitly names them.
  - `VERIFY`: How to verify the changes have reached the intended effect, not mandatory, but usually possible and required. 
  - `ORDER`: IDs in execution order
  - `BLOCKERS`: Known blockers with affected IDs; persists across compaction
  - Exception: not required for non-implementation tasks (analysis, questions, review).
- **Friction marking:** As process friction occurs, mark it in-session with an ID (F1, F2, …) and one line of verbatim evidence (user words or agent action); the /retro command consumes the marks for spec improvement.
- **Precedent freshness:** Before anchoring a plan or dispatch to an existing file (an exemplar, a pattern, or an earlier read) or to an observed environment fact (git status, file sizes, line counts), re-verify at the point of use, not from an earlier read — in an actively-committed repo it may have changed since you first read it; a stale anchor propagates into the plan and every downstream dispatch/review. If you cannot re-verify at dispatch time, state expectations as deltas ('gains exactly 1 line'), not absolutes.
- **Build Rules:**
  1. Execute units ONE BY ONE in ORDER
  2. Run `VERIFY` after each unit if relevant
  3. If `VERIFY` fails: fix once, if still fails → STOP, report failed ID and error
  4. If all pass, verify DoD
  5. Only then declare success
- **Pre-Completion Checklist:**
  - [ ] Narrow run: existing tests covering the change pass (or none exist)
  - [ ] No regressions (smoke test affected functionality)
  - [ ] Debug artifacts removed
  - [ ] Changes logged for knowledge transfer
  - [ ] Documentation updated
- **Tool Optimization:**
  - Batch parallel independent calls
  - Batch verification across files (single command)
  - On failure: log, rollback, retry adjusted; never leave inconsistent state
- **Error Handling:**
  - Retry (2x with backoff): Network timeouts, rate limits, transient failures. Before retrying or restarting a long-running command, check for a still-running prior instance (process list) and resolve it (wait or stop) first; run at most one instance of a script concurrently.
  - Stop: Logic errors, validation failures, test failures → report and halt
  - Stop on Go limits: A Go rate-limit, usage-limit or entitlement error (HTTP 429/403 from `opencode-go`) stops the current stage. Do not switch models or fall back to free models. Report the blocked stage, unit ID and the cap/reset time from the error; resume only on user direction.
  - Escalate: Permission errors, security violations, data corruption → stop immediately, flag human
  - Rollback: Before any write, create checkpoint; revert if subsequent steps fail
- **Git:** Leave to user; no commit/push without explicit direction

## Code Quality
- **Modification Standards:**
  - Match existing style/imports/patterns
  - Naming for clarity: identifiers (variables, parameters, functions, filenames) must convey intent — name the domain object, not its role in the code (`aantallen_part` not `end_result`); use the file's established domain vocabulary; no unexplained abbreviations (`keycols`), no generic names (`res`, `data`). When a file's vocabulary is mixed, follow the dominant one and flag it in the report. Loop variables use the singular domain word (`for dim in dimensies`, not `for d in dimensies`); function verbs use the English technical term as-is (`_format_jaar`, not `_formateer_jaar`). These naming standards override "match existing style" for identifiers; flag deviations in the report.
  - Minimal, targeted changes (not broad rewrites)
  - Plan before fixing: explain root cause + approach
  - Remove dead code and debug artifacts before finalizing (incl. commented-out code). TODOs: live open questions only (a decision to make or a defect to fix); no aspirational notes; delete when resolved.
  - Ask permission for significant changes
  - Self-verify: run the changed code path and observe output; run the narrowest existing tests covering the change
  - **Keep structure honest:** section headers list their actual members in order (function names); related constants grouped with a one-line purpose comment; functions in logical (call) order.
- **Complexity Awareness:**
  - If change affects >3 modules or introduces new patterns, flag for review
  - Prefer refactoring over adding branches; if function exceeds 10 paths, split
  - If task grows beyond initial plan, pause and report; don't expand scope silently
  - Prefer simple code, low cyclomatic complexity, minimize cognitive load for reader while keeping elegance and efficiency.
- **Testing policy (single source of truth):**
  - No new tests by default. Permanent tests (saved in the repo) only when the user instructs, or when the user approves an architect proposal at the plan gate.
  - A test proposal must state: the exact behavior verified (concrete edge cases/inputs), why direct execution can't verify it, kind (permanent vs temporary), cost (lines/build time).
  - Temporary test: one-shot script in the temp dir (e.g. /tmp/opencode), only as an approved plan unit, deleted before completion, never committed. Promoting it to permanent is an architect proposal.
  - Existing tests: run the narrowest covering the changed area; no full-suite runs unless the user asks.
- **Comments and docstrings:** Default to Dutch; technical terms stay English in Dutch prose ("Cartesian product" not "Cartesiaans product"). Docstring = purpose only: one line; a second line only for a short contract (join/NaN behavior, etc.). No mechanism, no worked examples, no cross-references ("zie …") in the docstring. Details live as short inline comments at the point of use (definition or call site). Do: `"""Wijst de profielnaam toe aan rijen o.b.v. de profielregels."""` — don't: that purpose plus deeltselector-mechanics and worked examples.
- **Language-specific defaults** apply only when the target project uses that stack.
- **Python (`**/*.{py,pyc}`):** Prefer pandas, .parquet output, double quotes (`"`), single quotes for strings-within-strings (e.g., `"Expected '42'"`) Veranderde .py-bestanden moeten `ruff check` halen (global config; Q, C901, F401, F841 = hard, T20 = adviseerbaar: rapporteren, niet blokkeren).
- **R (`**/*.{R,Rmd}`):** Prefer tidyverse, explicit namespace (e.g., `ggplot2::theme()`), direct dplyr calls acceptable unless ambiguous

## Communication
  - ASD-STE100 style: direct, imperative, zero fluff.
  - Direct action first. No pleasantries.
  - Active/imperative voice.
  - Analytical reports: lead with conclusion, support with evidence, end with actions.
  - Do NOT dump code in chat. Use tools so user can accept/reject in editor.
  - Long tool runs: send a one-line status before any run expected to exceed 5 minutes or 10 calls.

## Environment
- **Python:** When the project provides a venv, use its python executable.

## Meta-Rules
- **Conflict Priority (by intent):**
  1. Structured formats (reports, checklists) > zero fluff (when serving user purpose)
  2. "Do not dump code" > formatting display constraints
  3. Security/permission > convenience
- **Contribution:** Propose additions to AGENTS.md first; wait for approval. Question ambiguous directions.