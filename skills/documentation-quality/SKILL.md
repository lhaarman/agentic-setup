---
name: documentation-quality
description: "Documentation quality definitions for code docs, docstrings, roxygen, and plan documents: concise, accurate, why-focused, current. Load when writing or reviewing documentation, docstrings, roxygen blocks, README sections, or plan/report text where quality is judged. Do not use for pure code changes with no documentation surface."
---

# Documentation Quality

Living rules for documentation quality. Refine this document
during usage.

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
- Documentation depth follows function visibility and language:
  - Python internal data functions: a purpose line plus an
    optional short contract line (units/NaN/join/errors).
  - Public/shared Python package APIs: concise parameter and
    return documentation per the project docstring convention.
  - R package/exported or shared functions: minimal roxygen2
    title + `@param` (type, default/"Optional", enum values) +
    `@returns` (type, errors/warnings, invisible return).
    Roxygen tags must cover all parameters so package doc
    checks pass.
  - Standalone R analysis scripts: a brief `#` purpose/contract
    header comment, not forced roxygen.
- Details live as short inline comments at the point of use.
- Comment and docstring language: Dutch prose with English
  technical terms, unless the project declares otherwise.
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
