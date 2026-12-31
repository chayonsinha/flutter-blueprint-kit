# Project contributor instructions

## This project

Bootstrap replaces this section with a short summary: the app and its tier, the selected platforms and
integrations, the guides deliberately not adopted, and where the facts live (docs/PROJECT_SETUP.md).

Third-party agent plugins are tooling only. When an enabled plugin ships architecture, state-management
or serialization guidance (for example the Dart & Flutter plugin's MVVM/ChangeNotifier architecture
skill and code-generated serialization guidance), this project's BLoC/Cubit architecture, layered
folders and handwritten codecs take precedence. Use such plugins' testing, analysis and layout help
selectively. List the specific conflicting skills here.

## Read first

Read `docs/PROJECT_SETUP.md`, `docs/FLUTTER_BLUEPRINT.md`, Feature.md and
`.project/memory/CONTEXT.md` before implementation. Setup answers define selected platforms and
integrations. Unknown answers stay unresolved; ask before dependent work. The current user's
instructions and runtime security constraints take precedence over this template.
Follow docs/AGENT_TOOLING.md for required/selected developer integrations and their installation.
When Dart MCP is selected, follow docs/DART_MCP.md for scoped diagnostics, live widget
inspection and fallback checks. Keep CLI verification and architect review mandatory.
Do not enable unselected plugins or let third-party state/architecture skills override this project.

Security and correctness contracts enforced by backend rules/tests must be preserved. If a proposed
change intentionally alters them, update the documented contract, rules and tests together; do not
treat an existing permissive rule as justification to weaken the approved security design.
Architecture docs govern structure; current source/tests establish what is actually implemented.
Report disagreements, verify them and update stale docs instead of silently choosing convenient text.

## Tracked work

Follow docs/WORKFLOW.md for every change that needs a plan. Start a session with
`dart tool/work.dart status`. Save the intent and plan, ask instead of guessing, and stop for each approval.
Record an approval only in the person's own words. Never push, merge, open a pull request, change a ticket or
release without their yes for that action.

## Architecture plan and review

Every code change requires the project architect twice: PLAN before edits, REVIEW after edits and
before completion; without a work item, also before commit. Use `flutter-project-architecture` with
`.claude/agents/project-architect.md`; if the companion skill is unavailable, use the complete
bundled architect prompt directly and record the missing installation. Ask the user about open
product/security questions in the plan.
Fix every Blocking and Should fix finding and re-review until APPROVE. Include staged, unstaged
and untracked files. Only non-contract documentation, comment typo fixes and script-generated version-only changes
are exempt. Changes to governing architecture, security or release contracts require PLAN and REVIEW; substantive script changes are code changes. Major architecture changes also need an ADR.
Scale plans using docs/CHANGE_WORKFLOW.md: short for routine work, full migration/rollback evidence
for major changes. In Claude Code with the flutter-blueprint plugin, `/flutter-blueprint:plan`,
`:feature`, `:verify` and `:review` run these steps; they add no rules beyond this file.
<!-- if:adopt -->
Follow docs/ADOPTION_AUDIT.md when introducing this kit into an existing app. When a guide named here
is not a file, use the guide map in docs/PROJECT_SETUP.md.
<!-- /if -->

Use an independent reviewer when available. Regulated-tier projects (docs/PROJECT_TIERS.md) require
one and do not permit the fallback. Otherwise, if unavailable, this template permits a separate
self-review with `reviewMode: self`, explicitly disclosed and recorded. Never claim delegation
occurred when it did not. A stricter existing project rule overrides this fallback.

## Engineering rules

- Flutter BLoC/Cubit, constructor injection and ordered AppProviderSetup registration are mandatory.
  No new Riverpod or parallel domain-state framework. Focused ephemeral widget state is acceptable.
- No Firebase, Storage or local database access from widgets. Repositories own integrations;
  fallible operations return typed Result values. Navigation/dialogs belong in presentation.
- Store/cancel subscriptions; guard duplicate submissions; reject stale async results after reset,
  account switches or close. Use typed setters and immutable Equatable state/models.
- Honor the selected offline contract. A transient remote failure never authorizes erasing pending
  local data. Separate local-safe and Firestore serialization when Firebase is selected.
- Use package imports, final/const where appropriate, debugPrint rather than print, and mounted
  checks after async gaps in State objects. Never edit generated plugin/Firebase files by hand.
- Centralize UI tokens. Read docs/DESIGN.md and docs/UI_SKILL_SETUP.md before UI changes or audits. Write
  its screen brief before UI code and apply its core UI rules; its optional styling needs the user's choice. Both
  implementer and architect must load frontend-design before UI planning/coding/review. If it is
  missing, ask the user before installing it; if they decline, keep dependent UI work pending. Apply it
  inside the approved Flutter design language. Record explicit task-specific waivers if given.
- Never discard pre-existing work, stage broadly, expose credentials, deploy an unidentified target,
  or create backend resources merely because this template mentions them.

## Verification and history

Use docs/PROJECT_HEALTH.md for readiness and docs/DEPENDENCY_UPGRADES.md for upgrades. Apply
docs/SECURITY_PRIVACY.md to real capabilities, docs/ACCESSIBILITY.md to UI, docs/LOCALIZATION.md
when selected, and docs/PERFORMANCE_COST.md to agreed budgets. Do not install optional app features
or scanners simply to satisfy a checklist.
Apply SECURITY_PRIVACY.md's secure-coding/exposure checklist during feature design and review.
Do not fetch or write from rebuilds, leak private data for simpler queries, or weaken offline
durability to cut cost.
<!-- if:firebase -->
For changed Firebase access, docs/FIREBASE_COST_DESIGN.md requires a bounded query/data model and
per-workflow read/write/listener/trigger analysis, with meaningful regression checks.
<!-- /if -->
Use docs/FEATURE_FLAGS.md for selected staged rollouts, docs/ACCEPTANCE_TESTS.md for critical real
user journeys and docs/REPOSITORY_HYGIENE.md before adding/committing files. No automatic flag
provider, test service, hooks or CI selection is implied. Keep existing stricter repository policies.

Follow docs/TESTING.md; format touched Dart files only. Test loading, empty, success, offline and
failure behavior as relevant. Rules/write-shape changes require allow/deny emulator tests. Functions
changes require backend tests. Selected-platform builds require compatible hosts and toolchains.

Update Feature.md and shared memory as described in docs/MEMORY.md. Link changes, decisions, reviews
and exact verification evidence. Keep implementation, merge and per-platform release states separate.
Never mark work tested, released or reviewed based solely on an older note or another agent's claim.

## Releases

Use docs/RELEASES.md. Release scripts automatically bump and commit version changes; ordinary tests
and debug builds do not. Version commits must isolate the manifest and preserve unrelated Git state.
Use exact selected environment/project and explicit deployment scope. Build/deploy authorization
comes from the user's request/session, not this contributor document.
Prepare and use docs/RELEASE_RECOVERY.md for failed builds, partial deployments and store issues.
