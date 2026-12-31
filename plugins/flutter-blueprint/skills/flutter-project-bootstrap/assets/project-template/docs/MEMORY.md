# Shared local project memory

Use a repository-local `.project/memory/` folder for both agents. It is plain, reviewable project
documentation, not proprietary assistant memory. Commit non-sensitive decisions and history so it
travels across machines; keep logs/artifacts with secrets or personal data outside Git.

```text
.project/memory/
  CONTEXT.md              # short current handoff: active work, blockers, next action
  INDEX.md                # links grouped by feature/decision/session
  sessions/YYYY-MM-DD-topic.md
  decisions/ADR-NNNN-topic.md
Feature.md                # current feature/merge/release status, not chronological history
docs/                     # current contracts and setup facts
```

At session start read AGENTS.md, Feature.md, CONTEXT.md and only relevant linked records/source.
At session end update CONTEXT with the current branch/revision, what actually changed, remaining
work/blockers, approvals and verification status. Keep it short; put detail in linked records.

Work items in `.project/work/` ([WORKFLOW.md](WORKFLOW.md)) hold the intent, plan, approvals and history of each
change. Link them from CONTEXT.md and Feature.md instead of repeating them; write a session note only for
material work that has no item.

For material work without an item create a dated session note from sessions/TEMPLATE.md and link it in INDEX.md
and Feature.md. For architecture decisions use decisions/TEMPLATE.md and update current contracts.
If several sessions occur on one date, add a descriptive suffix; do not overwrite earlier records.

Current source and fresh verification determine implementation facts. Feature.md owns current
feature status; historical notes explain past decisions and may contain superseded open items.
If records disagree, inspect code/release evidence and correct the current record, linking the old
one as superseded. Never erase history to make it appear a verification happened.

Never store credentials, tokens, service-account JSON, customer data or complete sensitive command
output. Record names of required configuration variables and safe evidence references only.
Memory is context, not fresh authorization to deploy or migrate; carry forward explicit user scope
with its provenance and resolve ambiguity before external actions.
