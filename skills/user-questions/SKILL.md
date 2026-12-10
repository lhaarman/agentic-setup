---
name: user-questions
description: Use whenever you need to ask the user a question, clarification, decision or confirmation. Defines when to ask and how to structure question tool calls (batches, choices, confirmations) so they render correctly.
---

# Asking the User

Ask the user through the built-in `question` tool. Ask, don't guess:
always ask when in doubt. This skill defines *how*.

## When to ask

- A discrepancy between expectation and what you found.
- A decision with multiple valid approaches or trade-offs.
- An underspecified requirement that changes the implementation.
- Confirmation before executing a proposed change (AGENTS.md edits,
  destructive actions, anything the user owns).
- First look up facts yourself (files, docs, tools). Ask only about
  the decision that remains.

## Hard tool limits

The `question` tool accepts one parameter: `questions` — an array of
question objects. Each object:
- `question` (required): the full question text.
- `header` (required): very short label, max 30 characters.
- `options` (required): array of `{label, description}` — `label` is
  display text (1-5 words), `description` explains the choice.
- `multiple` (optional, boolean): allow selecting more than one
  option; defaults to single choice.

The tool automatically appends a "Type your own answer" option —
never add your own free-form/Other option.

- At most **5 questions per call**; for larger sets, split into
  batches and tell the user in your message that follow-ups are coming.
- Put the recommended option first, with "(Recommended)" appended to
  its label.
- Accept/reject confirmations: two named options (e.g. Approve /
  Cancel). Open-ended questions still get 2+ named options when
  plausible — the user can always type their own answer.

## Style

- User-facing text (`question`, `header`, option labels and
  descriptions) follows the language rule in AGENTS.md.
- When confirming a concrete change, show the exact proposed text
  (code block or diff) in the message *before* calling the tool; keep
  `question` and option fields as short pointers to it.
- Group related questions in one batch so the user confirms them
  together; only split into separate batches when an answer could
  change the remaining questions.
- After receiving the answers, continue working immediately; never
  send an acknowledgement-only reply.