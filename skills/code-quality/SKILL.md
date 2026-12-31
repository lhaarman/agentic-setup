---
name: code-quality
description: "Code quality definitions for R and Python plus production data/SQL correctness, linter-first with no formatter checks. Load before writing or reviewing code when the task involves R or Python, code changes, refactors, quality judgments about naamgeving, minimality, and complexity, or production data/SQL work. Do not use for non-code tasks or when the project declares contrary quality rules in its AGENTS.md."
---

# Code Quality

Living rules for code quality. Refine this document during
usage. Push quality into deterministic tools wherever
possible. Prose covers only what tools cannot judge.

## Deterministic checks

Run project `AGENTS.md` verification commands first. Run the
linter on changed files as part of self-verification:

- **Python:** `ruff check` via the project interpreter
  (`<venv>/bin/python -m ruff check <files>`) or
  `uv run ruff check <files>`; never assume bare `ruff` on PATH.
  Run without `--fix` unless the plan says so.
- **R:** `Rscript -e 'lintr::lint(...)'` when Rscript is
  available.
- **Non-R/Python stacks:** use the project-declared checks
  (typecheck, tests, build as the project declares).
- A required linter that is missing is reported `unavailable`
  with the command error — never claimed as a pass.

Config precedence truth: the first project config found
(`pyproject.toml`/`ruff.toml`; `.lintr.R` then `.lintr` in the
project and parent directories) REPLACES the user fallback.
User config (`~/.config/ruff/ruff.toml` for ruff; `$HOME/.lintr`
or `tools::R_user_dir("lintr","config")/config` for lintr) is a
FALLBACK only when the project has no config. No layering or
"tightening further" on top of a project config unless the project
explicitly uses `extend`. If neither exists, tool defaults apply
and the report says so.

No `ruff format --check`.

## Agent-judged standards

- Match the project's existing style, imports, and patterns.
- Minimal, targeted changes; no silent additions/omissions.
- No dead code, debug artifacts, or commented-out code.
- Keep complexity low; split functions with excessive paths
  (a working ceiling: ~10 decision paths).
- Fix root causes at the shared point, not symptoms patched
  at callers.
- Formatting drift not caught by configured lint rules is
  not a finding.

## Production data/SQL correctness

- Declare the grain of every aggregation.
- Enforce join cardinality in code: pandas
  `merge(..., validate="many_to_one"/"one_to_one")`; dplyr
  `relationship = "many-to-one"` ONLY when project dplyr >= 1.1
  (check `renv.lock` or `packageVersion("dplyr")` first; otherwise
  pre-check key uniqueness); SQL pre-aggregate to grain or check
  key uniqueness before aggregating.
- Reconcile row counts and NULL joins.
- Declare the SQL dialect in project `AGENTS.md`; run
  `sqlfluff lint` when the project has SQL config/runner.
- DB write safety: preview a `SELECT` count with the same `WHERE`
  before any `UPDATE`/`DELETE`; never run DDL/DML outside explicitly
  approved scope; never overwrite raw source files — write derived
  outputs to new paths.
- Respect `.parquet` schema/dtype and keep leading-zero IDs as
  strings.

## Naamgeving (naming)

These override "match existing style" for identifiers:

- Name the domain object or intent, not its incidental role
  in the code (`aantallen_part`, not `end_result`).
- Use the file's established domain vocabulary; when mixed,
  follow the dominant one and flag it.
- No unexplained abbreviations (`keycols`) and no generic
  names (`res`, `data`, `tmp`, `result`) where a domain
  name is available.
- `snake_case` for variables and functions in both R and
  Python. Python classes: `PascalCase`. Constants:
  `UPPER_SNAKE_CASE`.
- Loop variables use the singular domain word
  (`for dim in dimensies`).
- Function names combine the established technical verb
  with the domain object (`format_jaar`, not `_formateer_jaar`).
- Keep names consistent across code, tests, documentation,
  and plans.
