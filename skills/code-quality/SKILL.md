---
name: code-quality
description: "Code quality definitions for R and Python, linter-first with no formatter or build checks. Load before writing or reviewing code when the task involves R or Python, code changes, refactors, or quality judgments about naamgeving, minimality, and complexity. Do not use for non-code tasks or when the project declares contrary quality rules in its AGENTS.md."
---

# Code Quality

Living rules for code quality. The canonical editable source
is this file in the setup repo; refine it during usage.
Push quality into deterministic tools wherever possible.
Prose covers only what tools cannot judge.

## Deterministic checks

Run the linter on changed files as part of self-verification:

- **Python:** `ruff check` on changed files.
- **R:** `lintr::lint()` on changed files or the package.

Config precedence (highest first): per-project config
(`pyproject.toml`/`ruff.toml`/`.lintr` in the repo being worked
on) → user config (deployed fallbacks from the setup repo's
`lint/` directory: `~/.config/ruff/ruff.toml`,
`~/.config/R/.lintr`) → tool defaults (only if neither exists;
say so in the report). The canonical fallbacks enforce this
setup's rules; per-project config may tighten further.

No `ruff format --check`. No build/compile requirement
unless a plan explicitly adds one.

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
