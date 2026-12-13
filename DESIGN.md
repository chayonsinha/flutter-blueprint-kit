# Portable Flutter project blueprint

## Intent and confirmed choices

Turn the engineering approach of a production Flutter app into a portable starting kit for new Flutter
applications, primarily built with Claude Code and sometimes Codex. The user confirmed Flutter
only; BLoC/Cubit and constructor injection are mandatory; release scripts automatically bump
versions and make Git commits. Platforms, Firebase, authentication, offline behavior, environments,
and CI are selected during each project's interview.

## Approach

A single Markdown guide is easy to paste but insufficient for durable project memory and automatic
skill discovery. A prebuilt Flutter app would impose unknown identifiers, platform requirements,
backend services, and stale dependency pins. The selected approach combines a portable project
template with two installable skills: bootstrap and architecture plan/review. Shared project
documents hold facts; runtime-specific files only point to them.

Follow-up confirmed by the user: require Anthropic frontend-design for UI planning, coding and
review, with runtime-specific missing-install handling. Inventory other tools and offer relevant
ones during setup rather than installing every enabled workstation plugin. Optional-tool choices
remain per project. Project theme tokens and BLoC/Cubit architecture govern third-party guidance.

The bootstrap skill carries the project-template assets so it remains usable when installed alone.
The architecture skill reads the resulting project's local documents. Both can be copied into the
project's Claude and Codex skill directories; installation is documented, not performed globally.

## Deliverables and boundaries

User-approved packaging: add a root Claude plugin manifest, single-entry marketplace using this
repository root, read-only architect adapter, Git hygiene files, changelog and copy/test guide.
Keep the same canonical skill assets for Codex skill-only use. No server, hooks, account-plugin
upload, marketplace registration, global installation or GitHub publication is performed.

Further user-approved scope: project health, dependency upgrades, release recovery, security/privacy,
localization, accessibility, performance/cost budgets, safe existing-project adoption, and a change-size
rule. These are actionable procedures routed from setup and architecture skills. Optional app features
remain interview decisions; routine changes use short plans while major changes need compatibility,
migration and rollback detail. No measured budgets or verified device behavior are invented.

- Setup interview and persisted answers, including unresolved decisions and prerequisites.
- Architecture, Firebase, authentication, platform/toolchain, release, and verification contracts.
- AGENTS.md, CLAUDE.md, a project architect prompt, Feature.md, and shared local memory.
- Tested skill frontmatter, local links, and independent scenario walkthroughs.

This is an instruction/template artifact. It does not create a live Firebase project, install SDKs,
publish an app or alter the source app's files. Since 0.2.0 it ships one tested reference script,
the Android/iOS `scripts/build.sh` with its stubbed scenario suite. Projects configure and re-verify it.
Other release tooling (deploy.sh, web, desktop) is still generated in the destination from the
release contract once its choices and toolchain are known.

## Decisions left to each destination project

Product behavior and identity; selected OS targets and minimum versions; Firebase project identities,
services, regions, billing, providers and enforcement; offline scope and conflict policy; environment
and CI choices; design system; distribution and signing. Missing answers stay unresolved and block
dependent work rather than becoming guessed defaults. Routine implementation choices remain agent-owned.

## Verification and limitations

User-approved follow-up: feature flags/staged rollout, end-to-end acceptance journeys, and repository
hygiene are now dedicated guides, integrated with planning, review, setup and feature/release records.
Flag infrastructure remains optional. Acceptance evidence distinguishes real composition from mocks
and emulator coverage from live/native services. Hygiene preserves dirty work and does not authorize
history rewrites or tool installation. No product application or rollout is implemented by this kit.

User-requested security/cost expansion: implement an evidence-based secure-coding/exposure checklist
and mandatory Firebase workflow-cost design in PLAN/REVIEW. Include public/private data separation,
auth/field/file/log boundaries, denied-access cases, schema/query fit, read/write/listener lifecycle
and background amplification. Preserve authorization, privacy and durable sync while optimizing.
Verify provider-specific billing guidance without copying fixed price tables or promising zero exposure.

Validate both skills with the skill-creator validator, resolve all relative Markdown file links,
check the package contains only intended documentation, and review realistic bootstrap/review
scenarios independently. No Flutter/runtime test result is implied by checking this package.
