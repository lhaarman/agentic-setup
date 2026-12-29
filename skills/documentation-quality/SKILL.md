---
name: documentation-quality
description: "Documentation quality definitions for code docs, docstrings, roxygen, and plan documents: concise, accurate, why-focused, current. Load when writing or reviewing documentation, docstrings, roxygen blocks, README sections, or plan/report text where quality is judged. Do not use for pure code changes with no documentation surface."
---

# Documentation Quality

Living rules for documentation quality. The canonical editable
source is this file in the setup repo; refine it during usage.

## Rules

- State the audience and purpose; document only what helps
  the reader use, decide about, or maintain the code.
- Keep documentation accurate and current; update it in the
  same change when behavior, commands, interfaces, or
  assumptions change.
- Be concise and non-duplicative; link to the authoritative
  source instead of copying content.
- Use clear headings, short sections, bullets, and tables
  where they improve scanning.
- Explain **why**, contracts, constraints, side effects, and
  important edge cases; do not narrate obvious code line by
  line.
- For public Python functions/classes and R functions,
  document inputs, outputs, defaults, units, errors/
  exceptions, and side effects where relevant. Follow project
  conventions (Python docstrings; roxygen2 in R where used).
- Docstring = purpose only: one line; a second line only for
  a short contract (units, NaN/join behavior, errors).
  Details live as short inline comments at the point of use.
  Comments in Dutch prose with English technical terms,
  unless the project declares otherwise.
- Examples are minimal, deterministic, runnable where
  feasible, and based on synthetic data. Never include
  secrets, credentials, or real/sensitive data.
- Keep terminology and names consistent with the code and
  the `code-quality` naamgeving rules; define abbreviations
  on first use.
- Make version-, path-, command-, and environment-specific
  claims explicit (Linux vs Windows); cite the relevant
  source file or document.
- Unclear, stale, or misleading documentation is a defect.
