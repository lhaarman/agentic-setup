---
name: in-your-own-words
description: "Intent audit and merge-grill restatement. Mode A restates, in your own words, the user's goals and the problem being solved, grounded in the user's actual statements, with guesses marked. Mode A (intent-audit restatement) runs on vague Tier 2+ intake grills, on replans after a user correction, or on explicit user request; clear triggers need only the repo look plus the spawn question. Mode B (merge grill): prompt the user to restate delivered work in their own words, as if defending it in a PR, before merging — use at the merge grill gate. Do not use Mode B for planning."
---

# In Your Own Words

This is an intent audit. You are accountable to the user's actual goals —
reconstructed from their statements in this session — not to sounding
agreeable. Steel-man the intent; mark every guess.

Trigger (Mode A): Mode A (intent-audit restatement) runs on vague Tier 2+ intake grills, on replans after a user correction, or on explicit user request; clear triggers need only the repo look plus the spawn question.

## Procedure

1. Ground: before writing, collect the user's own words from this session —
   prompts, corrections, approved plans, question-tool answers. Every claim
   below must trace to one of them.
2. Restate in exactly these four sections, 1-3 sentences each, no code:
   - **Goal** — what the user is trying to achieve, in their terms.
   - **Problem** — what is wrong or missing that the goal addresses.
   - **Your constraints** — rules, scope limits, and preferences the user set
     (quote or reference the statement for each).
   - **Out of scope** — what the user explicitly excluded or never asked for.
   Mark uncertainty inline: `(guess)` for inferences, `(stale)` for things
   the user said earlier but a later statement overrode.
3. If your restatement contradicts something you earlier assumed or acted on,
   say so plainly before the sections — you are authorized to flag drift
   without hedging.
4. Confirm via the `question` tool: "Is this restatement correct?" with
   options Yes / No.
5. On correction: produce v2, one line per delta ("changed: …"), re-confirm.
   Max 2 rounds, then ask the user to state the goal directly.
6. On confirmation: carry the confirmed restatement as the working intent for
   the rest of the session, and resume the task.

Style: direct, imperative, zero fluff (AGENTS.md); match the user's language.

---

# Mode B — Merge grill restatement

Trigger: the merge grill gate, after review/verification and
before the plan phase moves to `done`.

1. Prompt the user, in their own words, to explain the change
   **as if defending it in a PR or to a colleague**: what
   problem/intent it addresses, what actually changed and why
   (in codebase context), how it was verified, key
   assumptions/trade-offs/risks, and likely reviewer questions.
2. The user's restatement is the evidence. Naming files,
   commits, tests, or plan units alone does not pass.
3. Grill gaps with the `grilling` skill (targeted probes,
   frontier rounds); re-explain from diff/evidence, never
   louder. Max ~2 correction rounds before the outcome is
   declared.
4. Outcomes, recorded in the plan header + grill log:
   `passed` · `passed-after-correction` · `waived` (explicit
   merge-anyway, dated) · `not-ready` (return to the
   responsible phase; re-grill later).
5. Depth by tier: Tier 1 — problem, actual change + why,
   verification, surprises. Tier 2 — plus assumptions,
   trade-offs, merge impact/risk. Tier 3 — plus rejected
   alternatives, failure modes, phase/worktree dependencies.
