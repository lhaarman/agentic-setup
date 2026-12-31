---
name: grilling
description: Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases.
---

Interview the user relentlessly until you reach a shared understanding. Map this as a **design tree**: every decision branches into the decisions that hang off it.

Work the tree in **rounds**, asking through the built-in `question` tool. The **frontier** is every decision whose prerequisites are already settled: the questions you can ask _now_ without guessing at answers you haven't heard yet. Ask the whole frontier in one round, then wait for the user's answers before the next round.

## Asking a round with the question tool

Structure every round according to the **user-questions skill** (load
it first). A round is one `question` call carrying the whole frontier;
if the frontier has more than 5 questions, ask the first batch and
tell the user that follow-ups are coming. Question formatting, including
marking the recommended option first with a `(Recommended)` suffix on
its label, is defined in the user-questions skill. Wait for the user's
answers; never ask the next round before they arrive.

Each round's answers reshape the tree: settled decisions push the frontier outward and unblock questions that depended on them. Recompute the frontier and ask the next round. A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one.

Finding _facts_ is your job, never the user's. When a frontier question needs a fact from the environment (filesystem, tools, etc.), look it up yourself via read-only tools, respecting your subagent permissions; don't ask the user for anything you could look up yourself. Don't block the frontier on an unsettled fact: only the questions downstream of it wait while you resolve it; ask the rest of the frontier now. The _decisions_ are the user's: put each to them through `question` and wait.

The session is done when the frontier is empty: every branch of the design tree visited, nothing left silently assumed. Do not act on it until the user confirms you have reached a shared understanding.
