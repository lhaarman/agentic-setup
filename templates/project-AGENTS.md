# AGENTS.md — `<project name>`

Project-local rules and facts for `<project name>`.
Machine-wide rules live in the deployed global file
(`~/.config/opencode/AGENTS.md`); this file adds project facts
only.

> Template note: replace every `<...>` placeholder and delete
> this note. Never write a command you have not run in this
> repository: fill each command placeholder only after running
> it here.

**Last verified: `<YYYY-MM-DD>`**

## 0. How to use this file

This file holds the rules and facts for this project. Sections
2–5 are a factual snapshot: if a fact in this file conflicts
with the repository, the repository wins — record the
discrepancy as a loose end and keep working. The agent may edit
sections 2–5 directly; sections 0–1 are user-owned and change
only after user approval.

## 1. Local rules

`<project-specific user-owned rules; if none, say so explicitly>`

- **Comments and docstrings.** Dutch prose with English
  technical terms (`<overriding project convention, if any>`).
- **Naming (naamgeving).** Follow the rules in the deployed
  `code-quality` skill; keep names consistent across code,
  tests, docs, and plans.

## 2. Further Reading

| Document | Contents |
|---|---|
| `<docs/data-contracts.md>` | `<data contracts: tables, grains, keys, SQL dialect>` |
| `<other project document>` | `<one-line contents>` |

Content belongs in its named document, not scattered here.

## 3. Current status

`<what the project is and how it works today; date volatile facts>`

## 4. Environment & commands

Key locations:

| Location | Contents |
|---|---|
| `<path>` | `<contents>` |
| `docs/data-contracts.md` | Data contracts: tables, grains, keys, SQL dialect |

Tool versions and environment: `<Python/R/SQL versions, package
manager, database access, OS notes>`.

Stack defaults (project-scoped):

- **R:** tidyverse with explicit namespaces; `<-` for
  assignment; lint via `Rscript -e 'lintr::lint(...)'`.
- **Python:** pandas for tabular work and `.parquet` for tabular
  output where appropriate; double quotes, single quotes for
  strings-within-strings; when the project provides a venv or
  `uv` environment, use its interpreter
  (`<venv>/bin/python` or `uv run ...`).
- **SQL:** dialect is `<declared SQL dialect>`; keep dialect
  spelling in queries and state it in this file.

Verified commands (run each before keeping it here):

- Install: `<command>`
- Run: `<command>`
- Tests: `<command>`
- Lint: `<command>`
- Typecheck/build: `<command or "none">`

## 5. Project gotchas (non-obvious facts)

1. `<trap — correct behavior — why it exists>`
