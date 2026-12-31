# Plan templates

Full plan markdown template and the canonical filled sample header.
Read `protocols.md` for spawn packet, commit, review, delta, merge
grill, `/goal`, assumptions, and shell protocols.

## Plan file template (Tiers 1–3)

```markdown
# Plan — <goal in one line>

- Repo: <repo>   Worktree: <slug>   Branch: <branch>
- Tier: <1|2|3> — <rationale>   Phase: planning|building|reviewing|verifying|done
- Source: <prompt -> orchestrator -> planner>
- Units: 0/N done   Verification: <pending|passed|failed>
- Deltas: <N>
- Grill outcome: <pending|passed|passed-after-correction|waived|not-ready>

## Goal (in your own words)
<What the user asked for, in the user's terms — restated by the
user, not paraphrased by the Planner.>

## Assumptions
| # | Assumption | Status | If wrong |
|---|---|---|---|
| A1 | … | open|confirmed|wrong | … |

## Plan metadata
| Field | Value |
|---|---|
| Base commit | <sha> |
| Target branch | origin/main |
| Archive plan path | <absolute plan_path> |
| Planner session | <sessionID> |
| Coder sessions | <unit -> sessionID, …> |

## Change units
| Unit | Status | Files | Change | Planned commit | Test/verify |
|---|---|---|---|---|---|
| U1 | ☐ | `path` | … | C1 | T1 |

## Planned commits
| Commit | Units | Files | Message intent (single imperative line) |
|---|---|---|---|
| C1 | U1 | `path` | … |

## Testing plan (tests are part of planning)
| Test | Unit | Type | Expected behavior | Command / evidence |
|---|---|---|---|---|
| T1 | U1 | unit|integration|characterization|invariant|reconciliation|manual|command | … | … |

## Verification evidence
<Commands run, results, per unit. Record outcomes, not dumps.>

## Revision log
| Date | From | Comment / delta | Plan change |
|---|---|---|---|

## Merge grill log
- Date: … · Outcome: …
- Gaps found: … · Corrections: …
```

Notes:

- **Header:** exactly the six single-line `- ` bullets above; shared-line
  fields separated by three spaces; `Phase` uses exactly the S2 values
  `planning | building | reviewing | verifying | done`. Free-text header
  values must not contain any colon-terminated header-key token inside a
  value (the parser splits on a header-key lookahead). Never write a
  header-key bullet (e.g. a `- Phase:` line) outside the header block:
  the parser reads all `- ` lines.
- **Source:** provenance arrow chain (e.g. `prompt -> orchestrator ->
  planner`, `prompt -> issue -> orchestrator -> planner`).
- **Planned commits are always listed** (every tier); the message intent
  is drafted at commit time per the single-imperative-line protocol.
- **Deltas** counts commit-producing post-approval revisions; Units
  remain approved scope.
- **Plan metadata:** first cells never `U<digits>`. Extra rows are
  allowed; the five rows shown are the convention.
- **Testing plan is authored by the Planner** before Coder starts; each
  row states expected behavior and evidence. Type is one of exactly:
  `unit|integration|characterization|invariant|reconciliation|manual|command`.
- **Change units:** status uses `☐` / `☑`; change-unit IDs `U<n>` appear
  only in the Change units table.
- **Revision log:** every user comment, plan-error triage, assumption
  change, and approved delta gets a row. Delta rows are tagged
  `track: fast` or `track: full` with a 1-line reason (definition and
  batching in protocols.md, D30 delta depth).
- **Merge grill log:** records date, outcome, gaps found, corrections.

## Canonical filled sample header

```markdown
- Repo: /home/me/repo   Worktree: sample   Branch: feature/sample
- Tier: 2 — multi-file setup change in one worktree   Phase: planning
- Source: prompt -> orchestrator -> planner
- Units: 0/4 done   Verification: pending
- Deltas: 0
- Grill outcome: pending
```

The sample is the byte source for the plugin fixture
`plugins/worktree-overview/test/fixtures/template-header.md`; only
the S2 Phase values are valid.
