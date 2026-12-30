---
description: Retrospective over the current session against the v2 agent specs. Produces an edit manifest, or a justified no-op.
agent: head-orchestrator
---
Retrospective. Scope: $ARGUMENTS (default = this session).

Read fresh before analysing, do not cite from memory: the loaded
global `AGENTS.md` and the agent definitions, commands, and skills
that this session discovered. When a canonical source for those
specs is known (e.g. a setup repo), read from the canonical source,
not the deployed copy — when the two disagree, the canonical source
wins and the deployed copy is stale. List the directories
explicitly before reading; read only the files named by a friction
point.

1. List friction points observed in this session:
   - Places where an agent behaved worse than its spec intends:
     user had to interrupt or correct, user expressed frustration,
     agent hit a dead end, or agent retried a step.
   - Rule-caused friction — the rule was followed and produced the
     friction. The rule is defective; rewrite or delete it.
   - Permission requests that should have been auto-passed.
   - Reasoning-trace friction, cite only with observable cost:
       * Redundant re-read — same file read ≥2×, no intervening write.
       * Unplanned exploration — tool calls or reasoning outside the plan.
       * Repeated analysis — same conclusion restated ≥2×, no new evidence.
       * Retry without change — failed step retried with the same approach.
       * Rethink of an approved plan — re-evaluation without new evidence.
     Include a count where cheap ("re-read planner.md, no intervening write").
   - Tier mismatch — tier above or below the plan's footprint;
     note which way and what it cost.
   Proposals for problems not seen in this session are discarded.
   Exclude friction caused by user instructions, ambiguity, or
   changing requirements — those are not agent-spec issues.
   Cite each friction point with one-line evidence (user words or
   agent action). If you cannot quote the evidence verbatim, do
   not list the point — say "cannot recall" and ask; do not
   reconstruct from inference.

2. Classify each:
   a. Codebase fact — route to a comment/doc, or a test only if the
      user approved one, not an agent-spec edit.
   b. One-off or no real cost — discard.
   c. Agent-spec issue — continue.

3. For each (c):
   - SPEC GAP: no rule covers this. Name the owning file and section.
   - SPEC VIOLATION: a rule exists and was ignored. Quote file:line.
     Default fix is rewrite (move/sharpen/split), not "add another
     rule". Delete only if the rule is defective — contradicted,
     redundant, wrong-scoped, or obsolete — and name the ground.
     Rarely append specs to an existing rule with zero rewrite.
   - If the friction is a permission prompt that should have been
     auto-passed: if the agent spec caused it, it is (c) and the
     edit is to the spec; if only the config is wrong, the edit is
     to the config file.

4. Necessity test per candidate edit. Keep only if ALL hold:
   - the friction had real cost in this session (wasted time,
     rework, a broken run) and was not caused by an existing rule
     being ignored (that is a violation, see 3);
   - the edit would plausibly have prevented it (state how);
   - it does not contradict an existing rule.
   If any fails, discard. Expect most candidates to fail.
   Prefer editing an existing rule over adding a rule; prefer
   adding a rule over adding a file, skill, or command. New
   artifacts must name the rule they cannot live in.
   Deletion skips the prevention test; it needs a named defect
   ground (step 3) and a clean dependency grep (step 5).

5. Output, in this order. Total output ≤ 40 lines.
   FIRST — verdict: "no change" or "manifest". A clean session, a
   session with only codebase facts, or only one-off frictions,
   yields "no change". That is a normal and expected result, not
   a failure.
   If "no change": one line per friction point stating its bucket.
   THEN — if and only if the verdict is "manifest", the change
   units: ID, FILE, ACTION (add | modify | delete), PRECONDITION
   (friction + evidence), VERIFY, STATUS:pending. VERIFY for spec
   edits = textual conformance (quote the rule's new section);
   behavioral proof comes at the next retro. For delete: VERIFY =
   rule absent and no dependents (grep across AGENTS.md, agents/,
   commands/, skills/).

6. Do not write. Present verdict and manifest. Approved changes
   follow the normal workflow: Head → Planner → Coder.

Bias: no edit over edit. When uncertain whether a rule is missing
or was ignored, say so and default to no change. One session is
weak evidence; prefer fixing the codebase or the code, not the
specs. Default to rewrite; deletion needs a named defect ground.
