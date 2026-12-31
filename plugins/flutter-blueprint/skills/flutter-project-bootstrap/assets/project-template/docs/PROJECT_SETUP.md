# Project setup interview and recorded answers

Status: INTERVIEW REQUIRED. This file is a template until answers are recorded.

Ask related questions in small groups. Inspect existing files first. Record answers and their date;
do not re-ask confirmed choices. A deferred answer blocks only work that depends on it. Never fill
product/security answers with assumptions. Distinguish user choices, agent proposals, and verified facts.

## Fixed conventions

Flutter only; BLoC/Cubit; Equatable immutable state; constructor injection; GoRouter; repository
Result/failure boundaries; layered folders; Swift Package Manager for Apple targets (no CocoaPods);
architecture PLAN and REVIEW. Release scripts
automatically bump versions and commit the version file. Environments and CI are chosen below.

## 1. Product and identity

Ask the project tier first: prototype, product (default) or regulated. See
[PROJECT_TIERS.md](PROJECT_TIERS.md). It sets how deep docs and checklists go (core docs are
adopted in every tier; optional guides only when selected); architect PLAN/REVIEW is required in every tier.

Ask: What does the app do, for whom, and what is the first useful workflow? What is explicitly
outside v1? Is this a new app or adoption into an existing codebase? What name, Dart package name,
organization/bundle identifiers, repository location, domain and ownership should be used?
Which Git actions may the agent take: initialize, make the initial commit (and when), later commits?
Which assets/design references exist? Before the first UI work, settle the
design decisions table in DESIGN.md with the owner: propose defaults, record what they approve. Do localization, accessibility, data sensitivity or regulatory
requirements affect the first release? Ask only follow-ups relevant to the actual product.

| Setting | Answer | Evidence/date |
| --- | --- | --- |
| Blueprint kit version / source revision / adoption date | UNRESOLVED | |
| Project tier (prototype / product / regulated) | UNRESOLVED | |
| Git authorization: initialize, initial commit and when, later commits | UNRESOLVED | |
| Product, audience, first workflow, exclusions | UNRESOLVED | |
| New/adopt, destination root, Git repository | UNRESOLVED | |
| App name, package, organization, per-platform IDs | UNRESOLVED | |
| Domain/design/locales/accessibility/data requirements | UNRESOLVED | |
| Required frontend-design source/scope/version/path/load status per runtime | NOT CHECKED | See UI_SKILL_SETUP.md |

## 2. Platforms and distribution

Ask individually about Android, iOS (phone/tablet), web, Windows, macOS and Linux. For each selected
target ask minimum supported OS/browser, distribution channel, available development/build hosts,
signing ownership, and target-specific capabilities. For Android ask whether to generate a local
upload keystore outside the repository or use one the owner supplies. For iOS ask who owns the team and
provisioning profiles. A desktop browser is web, not a native desktop app.
Ask how desktop updates/installers, web links and mobile deep links should work when relevant.

| Platform | Selected yes/no | Minimum/runtime | Build host | Distribution/signing |
| --- | --- | --- | --- | --- |
| Android | UNRESOLVED | | | |
| iOS | UNRESOLVED | | | |
| Web | UNRESOLVED | | | |
| Windows | UNRESOLVED | | | |
| macOS | UNRESOLVED | | | |
| Linux | UNRESOLVED | | | |

## 3. Backend and Firebase

Ask whether Firebase is used at all. If no, ask local-only versus another backend and skip Firebase
setup entirely. If yes, choose Auth, Firestore, Storage, Functions, Hosting, Messaging, Analytics,
Crashlytics, App Check and any other actual need separately. Do not install the whole suite.
Ask existing versus new projects, exact project IDs per environment, account/owner, billing readiness,
Firestore/Storage/Functions regions, expected scale and budget controls. Region choices affect data
residency and latency; do not inherit a source project's regions.

Record each service, purpose, environments, region and platform support. Ask consent/retention
requirements for analytics, crash reports, notifications and email only if selected. Identify console
actions the user must perform and what resource creation/linking/deployment they authorize.

| Setting | Answer | Verified versus intended |
| --- | --- | --- |
| Backend mode and selected services | UNRESOLVED | |
| Project IDs, account ownership, billing and regions | UNRESOLVED | |
| Local emulator strategy and seed/test data | UNRESOLVED | |
| Authorized cloud actions and deployment scope | UNRESOLVED | |

## 4. Authentication and authorization

Ask whether sign-in is needed and choose methods: email/password, Google, Apple, others or guest.
For each platform verify actual SDK support and OAuth redirect/callback/fingerprint requirements.
Ask email verification, session/profile readiness, blocked/deleted users, account linking, role/admin
source, recovery, account deletion/export and signed-out cache retention. Define whether profile
failure denies entry or permits a limited state. Do not conflate Firebase session presence with permission.

Answer: UNRESOLVED.
<!-- if:auth -->
See AUTHENTICATION.md for the contract to complete.
<!-- /if -->

## 5. Offline and persistence

Ask online-only, offline cached reads, or durable offline editing. List which entities support each.
For edits ask conflict behavior, pending-operation visibility, deletion, photo/file queues, multi-device
sync, encrypted local data, logout behavior and restore/backups. Ask explicitly whether platform
device backups (Android Auto Backup, iCloud/iTunes backup) may keep user data, and record the
manifest/entitlement settings that implement the answer. Do not impose a complex sync engine
on an online-only app or silently reduce offline editing to Firestore persistence.

Answer: UNRESOLVED. Record per-entity contracts in DATA_CONTRACTS.md.

## 6. Environments, CI and release workflow

Ask single environment versus dev/prod (or staging); these are not predetermined. If one environment
is selected, explicitly record how local tests avoid real user data. Choose the CI provider or none,
host runners for selected OS targets, check gates, credentials and whether CI can deploy.
Ask web hosting provider, CDN, release version source/order, store artifact formats and whether
web and native releases share a version. Automatic release bump/commit is fixed; build order and
version-reuse behavior are selected. Record the single release authority and cross-machine
build-number allocation/recovery strategy; a local lock alone does not coordinate separate clones. Record that version commits remain after failed builds.

Answer: UNRESOLVED. Follow RELEASES.md and TESTING.md.

### Feature flags and staged rollout

Ask whether flags are needed or deliberately declined. If selected, choose the existing/local/remote
source, privileged writer, eligibility/cohort model, platform/version support, defaults, offline/cache
policy, pilot stages, stop criteria and operator. Follow FEATURE_FLAGS.md; do not assume Firebase
Remote Config or create an admin console. Record store rollout separately from in-app exposure.

Flag/rollout choice and first feature's rollout record: UNRESOLVED.

### Acceptance and repository practices

Identify critical user journeys, safe fixture/environment setup, automation versus manual native/
provider cases, available hosts/devices and release coverage using ACCEPTANCE_TESTS.md. CI remains
optional. Agree repository artifact/large-file handling and any optional hooks/scanners using
REPOSITORY_HYGIENE.md; preserve current instructions/work and keep secrets untracked.

Acceptance coverage and repository practices: UNRESOLVED.

### Tracked work

[WORKFLOW.md](WORKFLOW.md) governs how changes are requested, approved and recorded. Ask whether one person
or a team works on the app, who may approve, and whether full-lane work needs a second approver. Ask which
ticket system is used and whether it is connected here, and which models to use for low, mid and high
work. Save the choices in `.project/work/settings.json`. Offer to give the dashboard the owner's logo and
color; otherwise it uses the app icon.

Owners/approvers, ticket system and model levels: UNRESOLVED.

### Agent tooling

Follow AGENT_TOOLING.md. Frontend-design is required for UI. Ask whether to use Superpowers,
official Flutter/Dart tools, Firebase MCP (if applicable), browser automation (web), and security/
repository/research integrations as needed. Record choices and installation/load/connection status
per runtime. Before installing a selected missing tool, ask the user again by name and scope; install only after a
yes, otherwise record the blocked/user-only step. Do not install
every available plugin or import another machine's settings.

Offer [Dart MCP](DART_MCP.md) for diagnostics and live inspection independently of the full
Flutter plugin. Record per host whether to reuse, configure or skip it and any approved extras.

Dart MCP choice and probe result by host: UNRESOLVED.
Tool choices and status: UNRESOLVED.

## 7. Confirm before implementation

### Cross-cutting requirements

Complete only the relevant decisions using these guides:

- [Health check](PROJECT_HEALTH.md): selected-platform readiness, signing/config/tool availability.
<!-- if:adopt -->
- [Adoption audit](ADOPTION_AUDIT.md): preserve existing behavior/instructions/work; list phased merges.
<!-- /if -->
- [Security/privacy](SECURITY_PRIVACY.md): data inventory, ownership, permissions, retention/deletion.
- [Localization](LOCALIZATION.md): single vs multiple locales, RTL, formatting, translation ownership.
- [Accessibility](ACCESSIBILITY.md): basic UI acceptance plus audience-specific/platform test needs.
- [Performance/cost](PERFORMANCE_COST.md): representative devices/data/network, baseline and agreed budgets.
<!-- if:firebase -->
- [Firebase operation costs](FIREBASE_COST_DESIGN.md), when selected: projected users/workflows/data
  sizes, freshness needs, query/listener/write model, monitoring recipients and spend-response owner.
<!-- /if -->
- [Upgrades](DEPENDENCY_UPGRADES.md) and [recovery](RELEASE_RECOVERY.md): support ownership,
  known-good artifacts, compatibility and recovery prerequisites before the first release.

Record selections, owners, evidence and unresolved requirements here. Budgets are not guessed;
localization/telemetry/providers are not automatically added. Use [change sizing](CHANGE_WORKFLOW.md)
for the implementation plan.

Cross-cutting decisions and evidence: UNRESOLVED.
Security/privacy checklist status and Firebase workflow-cost records: NOT YET RECORDED.

### Implementation scope

Present the answers, compatibility matrix, proposed file map and first vertical slice. List unresolved
decisions, manual prerequisites, tests, review mode and authorized external actions. Capture the
user's approval/corrections here. Routine code choices can be agent-owned and documented as such.

Approval and scope: NOT YET RECORDED.

<!-- if:adopt -->
## Guide map

One row for each kit guide, tracker or agent that is not a file under its kit name; see
[the adoption audit](ADOPTION_AUDIT.md). Commands and agents look here when a guide they name is missing.

| Kit guide | Here (document and section), Deferred or Not applicable | Reason/date |
| --- | --- | --- |
<!-- /if -->

## Bootstrap status

| Item | Status | Evidence/link or remaining action |
| --- | --- | --- |
| Interview and plan | pending | |
| Platform/toolchain compatibility | pending | |
| Health report / adoption map when applicable | pending | |
| Security, accessibility and selected regional/budget requirements | pending | |
| Project instructions/skills/memory | pending | |
| frontend-design installed/loaded for implementer and UI architect | pending | |
| First vertical slice | pending | |
| Selected backend/native configuration | pending | |
| Tests and architect review | pending | |
| Critical acceptance journeys / safe fixtures / platform evidence | pending | |
| Flag choice / rollout plan when selected | pending | |
| Repository hygiene / ignore-lock-artifact review | pending | |
| Manual console/signing tasks | pending | |
