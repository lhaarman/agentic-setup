---
name: planning-templates
description: "Planning core: intake, tier depth (0-3), strict plan header and metadata contract, change-unit IDs, and pointers to the full plan template and protocols in references/. Load when drafting or revising a plan, proposing a tier at a spawn question, or composing a spawn packet. The Planner reads references/templates.md and references/protocols.md from this skill's base directory before drafting or revising. Do not use for Tier 0 direct actions (no plan artifacts) or for implementation work."
---

# Planning Templates

Core contract for plans (Tiers 1–3) and the tier model (0–3).
Language: English with Dutch domain terms retained where they are
the term (e.g. *naamgeving*).

## Read the references first

Before drafting or revising any plan, read `templates.md` and
`protocols.md` from this skill's base directory (relative to the
base directory returned when this skill loads). They hold the full
plan template, spawn packet, commit and review loops, delta rules,
merge grill, `/goal`, assumptions, and shell protocol.

## Tiers (depth scales, gates do not)

Gates for Tiers 1–3 are unchanged: spawn approval → plan approval →
build → review → merge grill → user merge.

| Tier | Depth |
|---|---|
| 0 — Direct action | Head runs plain non-tracked commands directly when its own permissions allow; no plan file, worktree, approval gate, or commit. |
| 1 — Fast-track | Repo look + spawn question; minimal complete plan; light review; light merge grill (2–3 questions). |
| 2 — Feature | Standard intake grill; full plan (units, planned commits, testing plan, assumptions); full review; standard merge grill. |
| 3 — Large-scale | Full grill and phase planning; per-phase gate; deep review and merge grill. |

Tier 0 promotion: the action needs interpretation or choices,
expands beyond the command, or would change tracked code → stop
and promote. If Head edit-deny blocks a write a promotion needs,
classify tracked code as Tier 1 and a user-commanded non-repo
scratch doc write as an approved single Coder dispatch.

Tier 3 multi-worktree: Head spawns parallel worktree Planners
directly from the root session. A coordinator plan may track lanes;
never a master Planner spawning child worktree Planners.

## Header contract (strict)

The plan header is exactly six single-line `- ` bullets covering
the keys `Repo`, `Worktree`, `Branch`, `Tier`, `Phase`, `Source`,
`Units`, `Verification`, `Deltas`, `Grill outcome`. Each field is
`Key: value`; shared-line fields are separated by three spaces.
Free-text values (e.g. the Tier rationale) must not contain a
colon-terminated header-key token. `Phase` is one of exactly:
`planning | building | reviewing | verifying | done` (`done` means
the merge grill passed and the work is ready for the user to merge).

Never write a header-key bullet (e.g. a `- Phase:` line) outside the
header block: the plugin parser reads all `- ` lines.

Change units table: status uses `☐` / `☑`. Change-unit IDs are
`U<n>` and appear only in the Change units table.

`## Plan metadata` table fields: `Base commit`, `Target branch`,
`Archive plan path`, `Planner session`, `Coder sessions` (extra
rows are allowed). First cells never `U<digits>`.

Plan file: The plan file is written only at the absolute plan_path assigned by Head (main checkout `plans/` archive). Never `git add` or commit the plan file; never write a `plans/` directory inside a worktree.

`plan_path` is Head-assigned: Head picks a unique absolute
`plan_path` in the spawn packet, checking existing archive files for
collisions. The Planner uses it as given — no Planner-side filename
race.
