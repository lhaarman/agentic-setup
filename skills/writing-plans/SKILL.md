---
name: writing-plans
description: Use when you have a spec or requirements for a multi-step task, before touching code
---

# Writing Plans

## Overview

Write comprehensive implementation plans assuming the engineer has zero context for our codebase and questionable taste. Document everything they need to know: which files to touch for each task, code, testing, docs they might need to check, how to test it. Give them the whole plan as bite-sized tasks. DRY. YAGNI. TDD. Frequent commits.

Assume they are a skilled developer, but know almost nothing about our toolset or problem domain. Assume they don't know good test design very well.

**Announce at start:** "I'm using the writing-plans skill to create the implementation plan."

**Context:** If working in an isolated worktree, confirm with the user which worktree first.

**Save plans to:** `.agents/work/YYYY-MM-DD_<title>.md`
- (User preferences for plan location override this default)

## Work Directory

`.agents/work/` holds one plan document per work item; its README
tracks state (the agent maintains it): an "Active plans" list plus
the prioritized backlog.

- **New plan:** add one bullet to "Active plans" (title, plan file
  name, start date).
- **Completed plan:** remove the bullet from "Active plans". There is
  no Completed section: the plan document stays in the directory as
  the historical record (completed = every plan document that is
  neither active nor in the backlog).

## Naming and Terminology

Each saved plan is one **work item** of the project. In chat, *work
item*, *werk item*, *plan* and *feature* are interchangeable - all
four refer to the same document.

Give every work item a short **title** of a few words in snake_case
(e.g. `mermaid_preview`). The title names the work item everywhere:

- plan file: `.agents/work/YYYY-MM-DD_<title>.md`
- branch: `<title>`
- worktree folder: `<title>/` (next to the other worktrees; the
  project's AGENTS.md defines the layout where it uses worktrees)

A consistent title lets the user point at one specific work item in
chat and keeps file, branch and worktree in sync.

## Scope Check

If the requirements cover multiple independent subsystems, they
should have been broken into sub-requirements during brainstorming.
If they weren't, suggest breaking the work into separate plans - one
per subsystem. Each plan should produce working, testable software on
its own.

## File Structure

Before defining tasks, map out which files will be created or modified and what each one is responsible for. This is where decomposition decisions get locked in.

- Design units with clear boundaries and well-defined interfaces. Each file should have one clear responsibility.
- You reason best about code you can hold in context at once, and your edits are more reliable when files are focused. Prefer smaller, focused files over large ones that do too much.
- Files that change together should live together. Split by responsibility, not by technical layer.
- In existing codebases, follow established patterns. If the codebase uses large files, don't unilaterally restructure - but if a file you're modifying has grown unwieldy, including a split in the plan is reasonable.

This structure informs the task decomposition. Each task should produce self-contained changes that make sense independently.

## Task Right-Sizing

A task is the smallest unit that carries its own test cycle and is worth a
fresh reviewer's gate. When drawing task boundaries: fold setup,
configuration, scaffolding, and documentation steps into the task whose
deliverable needs them; split only where a reviewer could meaningfully
reject one task while approving its neighbor. Each task ends with an
independently testable deliverable.

## Bite-Sized Task Granularity

**Each step is one action (2-5 minutes):**
- "Write the failing test" - step
- "Run it to make sure it fails" - step
- "Implement the minimal code to make the test pass" - step
- "Run the tests and make sure they pass" - step
- "Stop and notify the user; they commit" - step

## Plan Document Structure

**Every plan MUST use this structure:**

````markdown
# <title> Implementation Plan

## Goal
[One sentence describing what this builds]

## Architecture
[2-3 sentences about approach]

## Tech Stack
[Key technologies/libraries]

## Spec
[Path to the existing spec or design doc this plan argues from -
e.g. a `.specs.md` companion or a plain design doc. The plan never
writes or orchestrates specs: if the user wants one, that is a
separate, user-triggered step. When no spec exists, state exactly:
"None - this plan is self-contained."]

## Global Constraints
[Project-wide requirements - version floors, dependency limits,
naming and copy rules, platform requirements - one line each, with
exact values copied verbatim from the spec when one exists.
Design-level constraints (invariants, interface contracts) stay in
the spec and are referenced here, never restated. Every task's
requirements implicitly include this section.]

## Decisions

| ID | Question | Decision | Date | Rationale |
|----|----------|----------|------|-----------|

[One row per decision made while writing the plan; the executor
appends rows during execution. A final decision is never reopened
without the user.]

## Tasks

[Task sections - see the Task Structure below]
````

## Task Structure

````markdown
### Task N: [Component Name]

**Files:**
- Create: `exact/path/to/file.py`
- Modify: `exact/path/to/existing.py:123-145`
- Test: `tests/exact/path/to/test.py`

**Interfaces:**
- Consumes: [what this task uses from earlier tasks - exact signatures]
- Produces: [what later tasks rely on - exact function names, parameter
  and return types. A task's implementer sees only their own task; this
  block is how they learn the names and types neighboring tasks use.]

- [ ] **Step 1: Write the failing test**

```python
def test_specific_behavior():
    result = function(input)
    assert result == expected
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/path/test.py::test_name -v`
Expected: FAIL with "function not defined"

- [ ] **Step 3: Write minimal implementation**

```python
def function(input):
    return expected
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/path/test.py::test_name -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add tests/path/test.py src/path/file.py
git commit -m "feat: add specific feature"
```
````

## No Placeholders

Every step must contain the actual content an engineer needs. These are **plan failures** - never write them:
- "TBD", "TODO", "implement later", "fill in details"
- "Add appropriate error handling" / "add validation" / "handle edge cases"
- "Write tests for the above" (without actual test code)
- "Similar to Task N" (repeat the code - the engineer may be reading tasks out of order)
- Steps that describe what to do without showing how (code blocks required for code steps)
- References to types, functions, or methods not defined in any task

## Self-Review

After writing the complete plan, review it by subagent dispatch -
not inline. Dispatch an `agent` tool subagent with a fixed closed
prompt based on `plan-document-reviewer-prompt.md`:

- Embed the complete plan document verbatim (and the spec verbatim
  when one exists); send nothing else.
- The subagent grades only: no rewriting, no research, no file access.
- It returns a structured review with a single status line
  (Approved / Issues Found).

Then:

- **Approved:** present the verdict to the user and proceed to the
  Execution Handoff.
- **Issues Found:** fix each issue in the plan and re-dispatch; at
  most 2 review rounds in total. Present the final verdict to the
  user either way.

## Execution Handoff

When saving the plan, add its "Active plans" bullet (Work
Directory), then offer the execution choice:

> Plan complete and saved to `.agents/work/YYYY-MM-DD_<title>.md`.
> Two execution options:
>
> 1. **New session (recommended)** - start a new conversation and
>    direct the agent to execute this plan.
> 2. **Inline execution** - the tasks are executed in this session
>    with executing-plans, with batch execution and checkpoints.
>
> Which approach?

If inline execution is chosen: use the executing-plans skill for this
plan (mention the name of the plan).