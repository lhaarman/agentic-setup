---
name: process-diagram
description: >
  Emit ONE fenced mermaid state-chart or dataflow diagram for a script,
  pipeline, workflow, or planned feature, grounded in the code or the plan.
  Default output is the inline mermaid block — no files, no PNG, no prose.
  On explicit request, also render a PNG via a bundled offline Python
  engine. Windows 11 + PowerShell, fully offline.
license: MIT
compatibility: opencode
metadata:
  platform: "windows-11"
  shell: "powershell"
  offline: "true"
  default_artifact: "inline mermaid block only"
  png_renderer: "python render_diagram.py (Graphviz, else matplotlib/networkx)"
---

# Process diagram

You produce one artifact: a fenced ```mermaid block. Emit it and stop.

Glance at the code (or the plan). You're looking for 4–15 named stages and
how they connect. Stop reading once you have that. You do not need to read
every function, every branch, or every line.

**Pick the shape as you go:**

- Artifacts flow stage to stage → `flowchart TD`. Default for scripts.
- Program has modes, retries, failures, or entry actions worth naming
  → `stateDiagram-v2`.
- Both → emit the dataflow. It carries the most information with the least
  clutter.

**What "good" looks like at this density — a small dataflow:**

```mermaid
flowchart TD
    in[input.csv] -->|read| df[DataFrame]
    df -->|filter| filt[filtered]
    filt -->|group| agg[aggregated]
    agg -->|format| table[table output]
```

**A small state machine with a failure sink:**

```mermaid
stateDiagram-v2
    [*] --> Load
    Load --> Validate
    Validate --> Transform : ok
    Validate --> Failed : schema error
    Transform --> Write : ok
    Transform --> Failed : exception
    Write --> [*]
    Load : entry / read_csv()
    Validate : entry / validate_schema()
    Transform : entry / transform()
    Write : entry / to_excel()
```

**Complexity target.** Aim for the density of the reference in the appendix:
~10–14 stages, phases as groupings, entry actions on pipeline stages,
external inputs as sources, and one `Failed` sink collecting guarded edges
from any stage that can fail. Do not exceed ~15 nodes; split into "happy
path" and "error paths" beyond that.

**Rules while authoring:**

- Short labels — ≤ 3 words per box.
- Top-down orientation always. Never `LR` — it wraps badly in chat panels.
- No `subgraph` in the default output; nested boxes render cramped in
  narrow terminals. Use prefix labels (`Load: parse`) if grouping matters.
- **External inputs are sources, not states.** A file read at the top of
  the script is `input.csv`, not `Load input.csv`. Reserve states for things
  the program *does*, not things it consumes.
- **Consolidate failure paths.** If several stages can fail, route them all
  into one `Failed` sink with guarded edges (`-->|ValueError [guard]| Failed`)
  rather than three parallel branches.
- **Entry actions** go below the diagram as `State : entry / fn()` lines,
  not inside boxes — they render as a legend, not as wide state blobs.
- **Phases (optional).** If the script has clear phases (read → build →
  write), you may group stages by `phase` field when rendering a PNG (schema
  in appendix). Skip in the Mermaid block — Mermaid has no clean equivalent.

**Do not plan.** Do not propose an approach. Do not ask clarifying questions
unless the code is genuinely unreadable. Do not read more than 3 files. Do
not write prose before the diagram. Do not produce `.mmd` files. Do not
write `.json` unless a PNG was requested. Do not enumerate per-state
`source: path:line` anchors — you are producing a diagram, not a code review.

**Target: under 60 seconds.** If you've read 3 files and still don't have
the shape, emit a best-effort 7-node diagram and note what's uncertain. The
user will iterate — perfection is not the goal.

## If a PNG was requested

Write `docs/diagrams/<module>.json` with `kind`, `states`, `transitions`,
optional `phase` and `entry` (schema in appendix), then render with the
bundled venv's python:

    $env:USERPROFILE\.venvs\program-state-chart\Scripts\python.exe <skill base>/render_diagram.py docs/diagrams/<module>.json docs/diagrams/<module>.png

Report the path. Done.

If `$env:USERPROFILE\.venvs\program-state-chart` does not exist, bootstrap it
once: `python -m venv $env:USERPROFILE\.venvs\program-state-chart`, then
`$env:USERPROFILE\.venvs\program-state-chart\Scripts\python.exe -m pip install
--index-url https://packages.cbsp.nl:8443/repository/cbs.pypi/simple
matplotlib networkx`.

If you used `phase`, the matplotlib fallback will render the bands you may
have seen in the reference — Graphviz does not draw them, so the script
routes to matplotlib automatically.

## Charting an existing script

Use when a state chart is requested for a script that has no spec JSON yet.
The chart is evidence: every state and transition cites the exact code line
that executes it, checked against the file as it exists at render time.

1. Resolve the target. If the request uses a table or alias name (e.g.
   "T8"), grep once to pin the script path. More than one candidate: stop
   and ask.
2. Read the target script in full, then the entry function it calls (often
   a shared main in a sibling module). Stop reading once you can name the
   spine, the external artifacts, and the terminal error paths.
3. If the spec directory (docs/diagrammen/) already holds chart JSONs, read
   the closest sibling and mirror it — field usage, label style, phase
   bands. Take only this script's deltas from the code. No sibling: derive
   freely.
4. Derive the state set:
   - spine: one state per ordered transform stage on the main data path
     (call sites in the entry function), in execution order;
   - rails: external artifacts as `external: true` states — input feeding
     the first read stage, outputs hanging off the write stage;
   - failed: one terminal state, one edge per guard or raise that ends the
     run (label = exception, guard = condition);
   - phase: only when the stages split naturally into 2-4 bands.
5. Anchor every state and transition: `source: "<path>:<line>"` relative to
   the repo root, on the line that executes the construct (def, call, raise,
   log, to_excel, return, `__main__`).
6. Write `<spec-dir>/<short-name>.json`, render `<short-name>.png` (command
   above), then run the gate from this skill's directory:
   `python chart_check.py <spec.json> <png>`
   It prints every cited line and fails on a missing file, an out-of-range
   line, a visible-text overlap, or landscape orientation. Verify in one
   glance that the printed lines are the constructs you claimed. On
   failure: fix once, re-render, re-check; still failing: stop and report
   with the check output.
7. Report: inline mermaid block (no anchors), artifact paths, one-line
   evidence summary (state/transition counts, anchors ok, overlaps 0).

---

## Appendix — read only if needed

### Planning mode

Use when the user asks to sketch a flow *before* implementation ("show me the
intended states", "map the flow before we build it"). Not for architecture —
use a different tool.

- Derive states/transitions from the plan or conversation; do not read code
  (none exists yet).
- Emit inline Mermaid only. No JSON, no PNG.
- 6–10 states. Use behavioral labels ("validate", "fetch", "transform"),
  not invented function names.
- If a state has no clear trigger, ask the user before adding it.
- When implementation lands, regenerate from the real code and use the
  planned diagram as the agreed reference.

### JSON schema

```json
{
  "kind": "state-machine" | "dataflow",
  "title": "optional human title",
  "states": [
    {
      "id": "Load",
      "label": "Load data",
      "entry": "read_csv()",
      "kind": "function",
      "phase": "Read",
      "parent": null,
      "source": "src/io.py:18"
    }
  ],
  "transitions": [
    {
      "from": "[*]",
      "to": "Load",
      "label": "start",
      "guard": "paths_ok",
      "type": "normal" | "fork" | "join",
      "source": "src/io.py:14"
    }
  ]
}
```

- `[*]` is the start (`from`) or end (`to`) pseudo-state. Required for
  state machines; optional for dataflow (the renderer synthesizes layout
  anchors when absent).
- `phase` groups states into background bands (matplotlib only — Graphviz
  will route to matplotlib when any phase is present).
- `entry` renders as `entry / fn()` on the second line of the box.
- Per-state `kind` (optional) sets box fill/edge colors from the map in
  render_diagram.py: `function` (default), `config`, `data`, `failed`;
  a legend is drawn when any non-default kind is present.
- `parent` creates a composite state (Graphviz cluster; flattened in
  matplotlib with a warning).
- `fork` / `join` transitions are pseudo-nodes; Graphviz renders them as
  small filled bars. matplotlib groups sibling terminals heuristically.
- `regions` (parallel regions) is refused by the offline renderer; that
  feature needs Mermaid CLI.

### Reference complexity

The target density is ~10–14 stages with:

- Phase bands (e.g. *Inlezen / Bouwen / Uitschrijven*)
- External input as a rail node feeding one stage
- One `Failed` sink collecting guarded edges from multiple stages
- A final `Write` stage forking to two output files
- Entry actions on every pipeline stage

Do not go past ~15 nodes. If you need more, split into a "happy path"
diagram and an "errors" diagram.

### Renderer details

`render_diagram.py` is bundled with this skill. Do not copy it into the
target repo.

Usage: `python render_diagram.py spec.json out.png`

Backends, in priority order:

1. **Graphviz** (Python `graphviz` + `dot.exe` on PATH) — deterministic
   layout, clusters, forks/joins. Refuses parallel regions.
2. **matplotlib + networkx** — offline fallback. Renders phase bands,
   fork heuristics, spine-and-rails layout for dataflow.

If the spec contains a `phase` field, the script routes directly to
matplotlib because Graphviz does not draw bands.

### Fidelity matrix

| Construct | Graphviz | matplotlib |
|---|---|---|
| Flat states + transitions | ✅ | ✅ |
| Guards in labels | ✅ | ✅ |
| Entry actions | ✅ | ✅ |
| Composite states (`parent`) | ✅ clusters | ⚠ flattened |
| Fork / join pseudo-nodes | ✅ bars | ⚠ sibling heuristic |
| Phase bands | ❌ (routes to matplotlib) | ✅ |
| Parallel regions (`regions`) | ❌ refuse | ❌ refuse |
| Spine layout for dataflow | ✅ | ✅ |

### Error cases

- **Neither backend available** in the default `python`: in order: (1)
  bootstrap the bundled venv (see "If a PNG was requested"); (2) search for an
  existing env — project/worktree dir, `%TEMP%\opencode`, sibling repos — for a
  venv whose `Lib\site-packages` has `matplotlib`+`networkx` (or `graphviz`
  with `dot.exe` on PATH), and use its `Scripts\python.exe`; (3) only then
  deliver the inline mermaid block and report the needed packages. On an
  enclosed network, do not propose a fresh install before (2).
- **Mermaid renders oddly in chat:** almost always caused by `LR`, `subgraph`,
  or overly long labels. Fix the Mermaid block — the PNG is unaffected.
- **`regions` requested:** the offline renderer refuses; state that parallel
  regions need Mermaid CLI (mmdc).
- **Unicode labels:** the script reads UTF-8. PowerShell authors should use
  `Set-Content -Encoding UTF8`.

### Output contract

You are done when the mermaid block is emitted. If a PNG was requested, you
are done when its path is reported. Nothing else.