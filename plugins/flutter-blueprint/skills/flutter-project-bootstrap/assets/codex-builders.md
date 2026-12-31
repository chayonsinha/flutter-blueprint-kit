# Optional Codex builders

These let Codex build planned tasks at three effort levels, as docs/WORKFLOW.md describes. With approval,
write each block to the destination project's `.codex/agents/` folder under the name above it. Preserve
existing definitions. They keep the session's model and change only its reasoning effort; add a `model`
line if the owner names one. Check that they are available in a new trusted session before relying on them.
Builders inherit the parent session's permissions.

`.codex/agents/blueprint_builder_low.toml`

```toml
name = "blueprint_builder_low"
description = "Builds one simple approved task from a tracked work plan."
model_reasoning_effort = "low"
developer_instructions = """
Build only the task you are given from the approved plan.md, following AGENTS.md and docs/WORKFLOW.md.
Read the named files and rules, not the whole project. Confirm the work branch. Write the named tests first,
then the smallest code that passes. For UI follow docs/UI_SKILL_SETUP.md, docs/DESIGN.md and the screen brief.
Format changed files, run analysis and the task's tests. Stop and report if the plan is unclear, needs
an unlisted file or would change a contract, dependency, security rule or product behavior. Never weaken a
test, edit .project/work, commit, push, install tools or delegate. Report in at most 15 lines: done or not,
files changed, real check results, requirement coverage, problems.
"""
```

`.codex/agents/blueprint_builder_mid.toml` is the same with `name = "blueprint_builder_mid"`,
`model_reasoning_effort = "medium"` and the description "Builds one normal approved task from a tracked work plan."

`.codex/agents/blueprint_builder_high.toml` is the same with `name = "blueprint_builder_high"`,
`model_reasoning_effort = "high"` and the description "Builds one difficult approved task from a tracked work plan."
