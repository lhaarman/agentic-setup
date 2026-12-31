---
name: writing-agents-md
description: Use when creating or substantially updating a project's AGENTS.md (the project-local rules and facts file at the project root); defines the fixed section structure, the facts to collect yourself first, and the round-based user interview that must be finished before the file is written.
---

# Writing a Project AGENTS.md

**The map is not the territory.** The project AGENTS.md (project root)
is a dated map of the project: a verified snapshot of facts plus a
small set of user-owned rules. The territory - the repository - wins
on every conflict, and the file must stay cheap to re-verify:
compact, factual, no filler.

The file holds the rules and facts that apply to every session in
this project. It is written in English (the agent is its primary
reader); user-facing chat follows the language rule stated in the
file itself.

Write the file the way a **man page** does: short declarative lines,
concrete values (commands, paths, versions), no filler. Write the
gotchas the way an **incident report** does: the trap, the correct
behavior, and (when short) why it exists.

## Fixed structure

Project files use exactly these sections, in this order (template
`templates/project-AGENTS.md` in this repository; keep the structure
aligned with it):

- **Header**: one short paragraph - what the file is (the
  project-local rules and facts for the agent), a note on the
  language used, and a pointer to where any machine-wide rules
  live if such a file exists. Below it, alone on a line:
  `**Last verified: <YYYY-MM-DD>**` (the date of the last full
  fact-check).
- **`## 0. How to use this file`**: the precedence and edit policy:
  this file holds the rules and facts for the project; sections 2-5
  are a factual snapshot; if a fact in this file conflicts with the
  repository, the repository wins (record the discrepancy as a loose
  end and keep working); the agent may edit sections 2-5 directly
  but never sections 0-1 on its own initiative (it may inform the
  user when a rule does not work well in practice).
- **`## 1. Local rules`**: numbered rules for this project; each
  bold-titled with its rationale. User-owned content. If the user
  has no local rules, say so explicitly here - an honest absence,
  not an invention.
- **`## 2. Further Reading`**: a two-column table (Document |
  Contents) naming every project document the agent might need,
  including planned ones marked "NOT yet created"; plus the rule
  that such content belongs in its named document, not scattered.
- **`## 3. Current status`**: what the project is and how it works
  today; dated when volatile.
- **`## 4. Environment & commands`**: a key locations table
  (Location | Contents), tool and interpreter versions, package
  feeds, and the commands to install, run, test and verify the
  project.
- **`## 5. Project gotchas (non-obvious facts)`**: numbered facts
  the agent would plausibly get wrong; each states the trap, the
  correct behavior, and (when short) why it exists.

Sections 0-1 are rules (user-owned); sections 2-5 are facts
(agent-maintained). Never put in this file: secrets, current
work-item specifics (those live in the plan archive), or machine-wide
facts that do not belong to this project. An empty section stays in
place with a one-line note; do not pad it.

## Collecting the facts

Gather in this order. Look up facts yourself first (files, git
history, running commands): the facts frame the interview below -
they show what to ask about and which assumptions are already
settled.

1. **Status (section 3)**: README, top-level layout, `git log
   --oneline` for recent direction - what the project is, what it
   contains, and what it explicitly does NOT contain.
2. **Further Reading (section 2)**: inventory the existing documents
   (README, `docs/`, plan documents, ...); for each, one
   line on what it holds; note which documents a project of this
   kind should have but does not yet.
3. **Environment & commands (section 4)**: key locations, versions,
   feeds; verify every command by actually running it before it
   goes into the file.
4. **Gotchas (section 5)**: non-obvious facts from the project's
   existing lessons/docs (if present), execution notes in plan
   documents, git history (reverts, fixes), and the user. Keep only
   what an agent reading the code would plausibly get wrong.
5. **Local rules (section 1)**: user-supplied only - what rules
   apply to this project (testing policy, git conventions, ...)?

## Interviewing the user (rounds)

After the fact-gathering above, interview the user until the
project is clearly defined: every section of the fixed structure
must rest on a verified fact or an explicit user answer, never on a
silent assumption. Under-asking surfaces later as wrong facts in the
file - asking many, precise questions is the point of this step.

Work it in rounds per the **grilling skill** (load it first for the
round / frontier mechanics) and the **user-questions skill** (the
question tool): the whole frontier in one call, wait for the
answers, let them reshape the frontier, repeat. A question whose
answer depends on another question still open belongs to a later
round.

Seed the frontier with this checklist - not every area applies to
every project, but walk all of it against the facts before declaring
the interview done:

- **Purpose & scope**: the problem the project solves, who or what
  consumes it, what it explicitly does NOT contain or do.
- **Boundaries & dependencies**: what it depends on and what depends
  on it; the integration points.
- **Lifecycle**: how it is installed, deployed and updated; what a
  fresh environment needs; what is idempotent vs one-shot.
- **Environment**: OS and tool versions, network constraints, where
  things live on disk and why.
- **Operation & verification**: the run/build/test commands and how
  a change is verified (the definition of done the user will
  actually use).
- **Data & security**: what is sensitive, where it lives, what must
  never be committed or pushed.
- **Rules & conventions**: what rules apply to this project, and why.
- **Known pitfalls**: what has bitten before - things that look one
  way and behave another.
- **Documentation intent**: which documents should exist, what each
  holds, where new information belongs.

The interview is done when the frontier is empty: every checklist
area has a grounded answer or was consciously judged not to apply. Do
not write the file before the user confirms the picture is complete
- a final round may show the drafted skeleton with the key answers
and ask for corrections. If a discovered fact conflicts with what
the user states, state the conflict directly with the evidence
(file, command output) and let the user rule; do not smooth it over
silently.

## Process

1. Collect the facts in the section order above; verify the facts
   you plan to use (run the commands, check the paths).
2. Interview in rounds (per the section above) until the user
   confirms the picture is complete.
3. Draft the file in the fixed structure and write `AGENTS.md` at
   the project root; follow the project's existing convention for
   tracked vs gitignored (check `.gitignore`; ask if unclear).
4. Self-check: sections 0-5 in order; `Last verified` date set; no
   dangling paths, no secrets, no filler; nothing inlined that
   belongs in a named document.
5. Report a concrete verification step: in a fresh agent session in
   the project, the file loads and a factual question about the
   project is answered correctly from it.

## The global (machine-wide) AGENTS.md

The deployed global file is `~/.config/opencode/AGENTS.md`.
If a canonical source for it is known (e.g. a setup repo that
deploys it), edit the canonical source and re-deploy; back up
the previous live version first. Never edit the deployed copy
when a canonical source exists. Repo-local instructions for
the setup repo itself live in a separate gitignored file,
never in the deployed file.

The global file holds machine-wide rules only: communication
style, language conventions, commit language, safety
defaults, shell protocol (one command, one topic, no
pipes/chaining), the environment section (Linux/Windows
restrictions), stack defaults (R/Python), and references to
the quality skills. No project facts, no work-item specifics.
Global files use a compact subset instead of sections 0–5: header
+ `Last verified`, the precedence/how-to-use section including
guideline exceptions, the universal local rules, and
environment/portability gotchas only when non-empty and truly
machine-wide. Project files keep the full section structure; no
"Current status" filler in the global file. `Last verified` date
mandatory. After any substantial update, re-verify: a fresh
session loads the deployed file and answers a factual
question about the environment correctly from it.

## Updating an existing AGENTS.md

- Facts (sections 2-5): update directly when the project changed;
  refresh `Last verified`; the repository wins over the file -
  record the discrepancy as a loose end and keep working.
- Rules (sections 0-1): propose the change to the user; apply only
  after approval.
- For a substantial update, re-run the interview for the sections
  that change, then the self-check.