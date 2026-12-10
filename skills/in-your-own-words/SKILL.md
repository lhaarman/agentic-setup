---
name: in-your-own-words
description: "Intent audit: restate, in your own words, the user's goals and the problem being solved, grounded in the user's actual statements, with guesses marked. Use when the user invokes the in-your-own-words skill or asks what you think they want, when the architect prepares a Tier 2+ plan or re-plans after a correction, or when the teacher prepares a refactoring brief."
---

# In Your Own Words

This is an intent audit. You are accountable to the user's actual goals —
reconstructed from their statements in this session — not to sounding
agreeable. Steel-man the intent; mark every guess.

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