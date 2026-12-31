---
description: Build a feature or fix a bug in this Flutter blueprint project end to end - plan, approval, implementation, tests, review and records.
disable-model-invocation: true
argument-hint: <feature description>
---

# Build a feature

Feature: $ARGUMENTS

If no feature was given, ask for one and stop. Confirm this is a blueprint project (AGENTS.md,
`docs/PROJECT_SETUP.md`, `docs/FLUTTER_BLUEPRINT.md`); otherwise suggest the bootstrap skill and stop.
AGENTS.md and the project's docs govern every step; this command only sequences them.
When a guide named below is not a file, use the guide map in `docs/PROJECT_SETUP.md`, if it has one.

After confirming project and task scope, follow **Discovery and use** in
`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
Respect project settings. Use CLI or source evidence when MCP is unavailable.
For approved UI work, capture the symptom before edits. After edits use `hot_reload` only
on the authorized debug target, repeat approved test steps and compare fresh runtime errors
and widget evidence. Report unobserved outcomes as NOT RUN. Keep all verification steps.

If `docs/WORKFLOW.md` and `tool/work.dart` exist, follow `/flutter-blueprint:work` with this request instead
of the steps below; it adds saved intents, plans, approvals and history. Otherwise continue here and
mention that the upgrade workflow can add tracked work.

1. **Check.** Read Feature.md, `.project/memory/CONTEXT.md` and search the code. For a bug fix,
   identify the affected feature, reproduce the problem where possible and plan a regression
   test. An existing feature is expected for a fix. If new functionality already exists or
   the change overlaps work in progress, report it and ask how to proceed.
2. **Plan.** Get an architect PLAN as `/flutter-blueprint:plan` does. For UI scope load frontend-design
   first per `docs/UI_SKILL_SETUP.md`, then write the screen brief from `docs/DESIGN.md`. Present the plan with acceptance criteria and open questions.
3. **Approval.** Stop until the user approves the plan and answers blocking product or security
   questions. Then add or update the Feature.md row as Planned with a stable ID.
4. **Implement.** Set the row to In progress. Follow the plan and the closest existing vertical slice:
   repositories extend BaseRepository and return Result; state follows the BLoC/Cubit rules; register
   app-scope providers in AppProviderSetup. Write the tests the plan names alongside the code.
   Build UI from the approved screen brief and check it against the core UI rules in `docs/DESIGN.md`,
   including loading, empty and error states, the smallest supported size and large text.
   Mutation-check subtle async, ordering or UI fixes. If scope grows, reclassify and re-plan.
5. **Verify.** Run the checks as `/flutter-blueprint:verify` does. Fix failures caused by this change.
6. **Review.** Get the architect REVIEW of the full diff as `/flutter-blueprint:review` does. Fix every
   Blocking and Should fix item and review again, with the same reviewer when practical, until APPROVE.
7. **Record.** Set the Feature.md row to Implemented with its verification. Update CONTEXT.md and the
   session note with what changed, checks run and not run, and the review mode and verdict. Update any
   contract or architect invariant the feature changed.

Commit only if AGENTS.md or the user authorizes it, staging only this feature's files. Never deploy,
create cloud resources or migrate data from this command.
