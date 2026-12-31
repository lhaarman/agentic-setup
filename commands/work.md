---
description: Start v2 work orchestration (Head Orchestrator) from repo root
agent: head-orchestrator
subagent: false
---

Start v2 work orchestration from the repository root.

Run Head intake on: $ARGUMENTS

- Keep the session at repo level; do not create or enter a worktree yet.
- Inspect the repo with ordinary tools and follow the Head intake and
  tier rules.
- Propose the tier (with rationale) and a worktree slug.
- Ask for spawn approval before spawning a Planner.
