---
name: flutter-project-architecture
description: Use for current app UI audits, change planning and code review in Flutter projects using this blueprint, including new features, backend contracts, dependency upgrades and major architecture changes.
---

# Flutter architecture plan and review

For an explicit `help` or `help save` request, go directly to the Codex workflow below
before reading project files. It works even before bootstrap. Stop after showing or saving
the guide.

For explicit `doctor`, `run`, `inspect`, `debug` or `ui-check` requests, dispatch below before
requiring adoption files. Respect existing project instructions even in an unadopted app.

Work from the destination project root. Read AGENTS.md, `docs/PROJECT_SETUP.md`,
`docs/FLUTTER_BLUEPRINT.md`, Feature.md and `.project/memory/CONTEXT.md`, then relevant source,
tests, contracts and decisions. Read `.claude/agents/project-architect.md` for project-specific
invariants and output formats. Do not assume the source kit's paths exist in unrelated projects.
In an adopted app, a guide that is not a file may be covered by the guide map in
`docs/PROJECT_SETUP.md`: read the document it names, and report a deferred guide as a known gap.
If these files are absent, request/adopt the bootstrap template rather than inventing project facts;
a focused review of supplied code may proceed with assumptions explicitly marked.

## Explicit Codex workflows

Only when explicitly requested with this installed plugin, use the matching workflow below.
Resolve paths from this skill's directory, two levels up to the plugin root. Read the named
Markdown body as instructions. Ignore Claude frontmatter and use the user's remaining text
for `$ARGUMENTS`. With standalone skill copies, report missing workflow files and offer
the regular PLAN or REVIEW when applicable.

- `help` → `../../commands/help.md` (print the guide, optionally `help save`)
- `plan` → `../../commands/plan.md` (read-only)
- `feature` → `../../commands/feature.md` (wait for approval before edits)
- `work` → `../../commands/work.md` (tracked work: intent, plan, build, review, dashboard)
- `verify` → `../../commands/verify.md` (checks and evidence only)
- `review` → `../../commands/review.md` (read-only)
- `upgrade` → `../../commands/upgrade.md` (plan first, preserve project customizations)
- `doctor` → `../../commands/doctor.md` (check development tools)
- `run` → `../../commands/run.md` (launch a debug app)
- `inspect` → `../../commands/inspect.md` (inspect widgets)
- `debug` → `../../commands/debug.md` (diagnose a failure)
- `ui-check` → `../../commands/ui-check.md` (check a screen)

For Codex, follow nested workflow references by reading the corresponding files, never by
executing Claude slash commands. Resolve `${CLAUDE_PLUGIN_ROOT}` to the installed plugin root
and use its root `plugin.json` for version checks. Skip Claude installation steps for Codex.
Never modify the plugin cache. Use the Codex architect or portability fallback below in place
of Claude agent names. An architect receiving a delegated PLAN or REVIEW performs it directly
without delegating again.

## UI design guidance

For UI plans, implementation, reviews and audits, read the project's docs/DESIGN.md. Plans include
its screen brief, and plans and reviews apply its core UI rules. If an older project's guide lacks
the core UI rules, use them as recommendations, not approved requirements, from the design guide at
../flutter-project-bootstrap/assets/project-template/docs/DESIGN.md relative to this skill
when available. Preserve project decisions and report any missing guidance.

## Current app UI audit

For a user-requested audit of existing screens, follow the UI skill loading rules below and
the current app UI audit in docs/DESIGN.md. This is a read-only assessment independent of
a diff, prior PLAN or approval verdict.

## Tracked work

When the project has docs/WORKFLOW.md, an item in `.project/work/` holds its approved intent and plan. A PLAN
request fills that item's plan.md through the caller; a REVIEW compares the diff with its approved intent and
plan, and treats work that skipped an approval as Blocking. Review every commit on the work
branch since its base plus uncommitted changes. A check the plan leaves to the owner is Missing verification,
not a finding. Reviewers never record approvals.

## PLAN — before code edits

Use docs/CHANGE_WORKFLOW.md to classify routine/feature/major scope and the project tier in
docs/PROJECT_SETUP.md (docs/PROJECT_TIERS.md) for evidence depth; the tier never waives PLAN/REVIEW; keep routine plans short
without dropping the PLAN/REVIEW gates. For existing-project adoption use docs/ADOPTION_AUDIT.md.
Dependency/toolchain changes follow docs/DEPENDENCY_UPGRADES.md; release corrections also use
docs/RELEASE_RECOVERY.md. Read security/privacy, accessibility, localization and performance/cost
guides only for the capabilities touched; verify selected requirements without inventing features.
Plan flags/rollout under docs/FEATURE_FLAGS.md when selected, critical acceptance journeys under
docs/ACCEPTANCE_TESTS.md, and repository handling under docs/REPOSITORY_HYGIENE.md. Specify relevant
on/off/link/offline cases, real integration boundaries and safe fixture/cleanup scope.

For any UI scope, first follow the destination's docs/UI_SKILL_SETUP.md and load frontend-design
in this reviewer's own context. If it is absent, ask the user to install it (never install it
yourself) and keep dependent UI work pending unless the user explicitly waives it. Apply the skill within approved Flutter/theme conventions.
The core UI rules in the project's docs/DESIGN.md are required in PLAN and REVIEW. Its optional
styling is a project requirement only where the user adopted it.

Check the feature tracker and search code to avoid rebuilding existing behavior. Identify an
existing vertical slice to follow. State affected files/layers, BLoC versus Cubit rationale, DI order,
state ownership, concurrency and cancellation, repository failures, data serialization, offline
behavior, auth/role boundaries, routes, theme tokens and tests.

For Firebase changes include ownership, allowlisted fields/types, server-owned fields, indexes,
Storage paths/limits, callable regions, retry/idempotency, deletion coverage and emulator cases.
Apply docs/SECURITY_PRIVACY.md's exposure/secure-coding checklist to affected paths. For changed
Firebase data access use docs/FIREBASE_COST_DESIGN.md: schema/query bounds, indexes, cache/freshness,
listener ownership, expected reads/writes and trigger/summary amplification. Record unknown estimates
honestly; missing access-cost analysis is a Should fix, not a reason to invent rates or volumes.
For native/plugin upgrades verify selected-platform support and SPM/Gradle toolchain compatibility.
Apple targets use Swift Package Manager only: a plugin or change that needs CocoaPods (a Podfile,
`pod install`, a Pods/ reference) is Blocking unless it is the planned removal of CocoaPods.
Read the relevant destination integration guides; do not load every optional guide.

List genuine product/security questions and block dependent work until answered. Routine choices
within established conventions can be settled directly. For major architecture changes require an
ADR covering alternatives, migration/rollback, old-client compatibility, rollout and validation.
Never bypass the declared backend security boundary to fit an implementation.

## REVIEW — after edits

Read the actual unstaged/staged diff and all new files, not only an implementation summary.
Loosening the layer rule test or analysis options, or adding lint ignores, is Blocking without an ADR;
new repositories should extend BaseRepository and return Result rather than add parallel types.
Compare behavior with the approved plan, current rules/tests and product requirements. Check
loading/empty/error/offline/success states, duplicate taps, async disposal and user switching,
nullable clearing, sync durability, account deletion, unsupported platform code, secrets exposure,
release commit isolation, and feature/memory consistency. Report drift in the local architect prompt.
For UI review, load frontend-design again in this review context and verify its recorded source/use.
Review the security checklist evidence and actual public/private boundaries, rules/handler ownership,
media/export/log leakage and cross-account tests. Inspect query/listener/write paths for duplicate
work, full scans, N+1 lookups, no-op writes and retry/trigger loops. Cost savings never justify unsafe
access, stale authorization or dropped local edits. Verify behavior/call bounds with relevant tests.
Check selected flag defaults/eligibility/disable behavior and rollout evidence; flags are not auth.
Verify acceptance coverage and mock/emulator/device limitations honestly. Inspect staged/new files
for secrets, unintended generated/large artifacts, lockfile policy and unrelated commit contamination.

Output `APPROVE` or `CHANGES REQUIRED`, with Blocking, Should fix, Nits, Missing verification,
and Drift. Cite file:line and a concrete remedy for actual findings. Missing required checks block
completion unless explicitly waived by the user and recorded; optional unavailable platform checks
must remain visibly unverified. Configuration alone does not verify cloud state or device behavior.

Review is read-only. The implementer fixes Blocking and Should fix items and sends the revised
diff again until APPROVE. Reuse the same reviewer for follow-up when practical.

## Agent portability

Prefer an independent agent using the project's architect prompt. Claude Code discovers the
project's `.claude/agents/project-architect.md` only after the file exists and the session reloads;
until then (for example during bootstrap) use the plugin's `flutter-blueprint:flutter-blueprint-architect`
or give the prompt to a general-purpose or forked subagent; Codex uses the project-local `flutter_blueprint_architect`
when available, otherwise passes the same prompt to an available subagent. Native custom-agent
registration is optional; do not assume another runtime recognizes Claude metadata.

If no independent-agent capability exists, explicitly record `reviewMode: self` and perform a
separate pass using the same checklist. Never invent an independent review or APPROVE result.
Respect existing instructions that require an independent reviewer; if they forbid fallback,
report the exact blocker rather than silently replacing the requirement.

## Kit version provenance

Read the adjacent `VERSION` file to identify this installed skill version. Both blueprint skills
share one kit version; report a mismatch before combining their instructions. Record the kit
version and source revision (when available) in the destination setup record. Updates to the kit
do not automatically migrate existing project code or overwrite tailored instructions.
