---
name: flutter-project-bootstrap
description: Use when the user asks to create, start, scaffold or set up a new Flutter app or project, even a small or simple one, or to adopt this Flutter blueprint (BLoC/Cubit layers, setup interview, project docs and memory) into an existing Flutter project, in Claude Code or Codex. Interviews the owner before generating anything.
---

# Bootstrap a Flutter project

The bundled `assets/project-template/` is read-only source material, not facts about the destination.
**Never install a plugin, marketplace, MCP server or skill pack, or copy skills into a skills folder,
without asking.** For each one, ask the user in plain words, naming what it is, where it comes from and
which settings or folders it changes, and go ahead only after they say yes. A selection in the setup
interview is not that yes; a permission prompt is not that yes. If they decline, record it as declined or
pending with a link to the tool's own install instructions.
The plugin ships only documents, so three template files carry a stand-in name: write
`AGENTS.template.md` as `AGENTS.md`, `CLAUDE.template.md` as `CLAUDE.md` and
`architect-agent/project-architect.md` as `.claude/agents/project-architect.md`. Code and scripts
(Dart, `build.sh`, `ci.yml`) ship as Markdown in [reference code](assets/reference-code/INDEX.md):
write each block out exactly and check its SHA-256 before any edit.
Resolve the destination from the user's request; ask if ambiguous. Never scaffold inside this skill
directory. Work through the phases in order and record each phase's status in the destination's
`docs/PROJECT_SETUP.md` bootstrap table. Detail lives in the linked template guides.

Mandatory stack: Flutter, BLoC/Cubit, Equatable, constructor injection, ordered provider registration,
GoRouter, typed repository failures, Swift Package Manager for every Apple target (never CocoaPods).
Release scripts automatically bump and commit versions.

## A. Discover and check health

1. Read existing instructions, manifest, source, native projects, Firebase config, Git status and
   feature tracker. Do not read credential contents. Existing apps follow
   [the adoption audit](assets/project-template/docs/ADOPTION_AUDIT.md): an adoption plan, never
   wholesale replacement or platform regeneration.
2. Run [project health checks](assets/project-template/docs/PROJECT_HEALTH.md), including
   `flutter config --list` (global flags such as a disabled Swift Package Manager change what
   `flutter create` and the first build generate). Record ready, blocked and unknown checks.
3. Inventory agent tools per [agent tooling](assets/project-template/docs/AGENT_TOOLING.md). After the
   interview, ask the user first, naming the plugin, marketplace or skill, its source and the scope it would change, and install only after they say yes (see the rule above). Never copy machine settings.

## B. Interview

Offer [Dart MCP](assets/project-template/docs/DART_MCP.md) as an optional SDK integration.
Check for existing providers first. Follow its setup and discovery steps only for selected
hosts after the interview, with separate approval for configuration or downloads.

4. Ask the [setup interview](assets/project-template/docs/PROJECT_SETUP.md) in small related groups,
   skipping answered questions. Ask the **project tier** first
   ([tiers](assets/project-template/docs/PROJECT_TIERS.md)); it sets how deep docs and checklists go,
   never whether PLAN/REVIEW run.
5. Select platforms individually. Ask separately about Firebase services, identities/regions, sign-in,
   offline scope, environments, CI, device backups, keystore source, flags and optional tools.
   Ask what Git actions are authorized (initialize, initial commit, and when).
6. Persist every answer as owner choice, agent proposal or verified fact, plus the authorization scope.
   An unresolved environment is not consent to use production. Declining Firebase in a new project
   means no Firebase dependencies or folders. In adoption, never remove existing Firebase without an
   approved migration. Template adoption never implies cloud creation, billing, destructive migration
   or deployment permission.

## C. Plan and approval

7. Check current official Flutter/plugin/toolchain docs; build a platform/service compatibility matrix.
   Desktop support is demonstrated per plugin; web never proves native desktop. If unsupported, ask
   whether to drop the capability, defer the platform or approve an alternative adapter.
8. Obtain the architect PLAN before any destination code or scaffolding edit (the setup record in
   `docs/PROJECT_SETUP.md` may be written earlier). Classify the work with `docs/CHANGE_WORKFLOW.md` and
   scale the plan to its risk. Apply the secure-coding/exposure checklist to actual data paths. For
   Firebase, include the operation-cost record from `docs/FIREBASE_COST_DESIGN.md` in this plan; minimize
   unnecessary work without weakening authorization or sync. During bootstrap the project's own
   `project-architect` agent does not exist yet: use `flutter-blueprint:flutter-blueprint-architect`
   when this plugin is loaded, otherwise give the bundled
   [architect prompt](assets/project-template/architect-agent/project-architect.md) to an independent
   general-purpose or forked subagent. If none is available and project rules and tier permit it, read
   the full prompt, run a separate PLAN and later REVIEW recorded as `reviewMode: self`, and label the
   verdict as self-review. If rules require independence, report the blocker and continue only
   independent preparation.
9. Present scope, identifiers, dependencies, file map, data/auth contracts, tests, prerequisites and
   open questions. Get the owner's approval and answers to blocking product/security choices before
   dependent work; continue independent authorized preparation.

## D. Scaffold

10. Create only selected platforms with the chosen SDK's tooling (`flutter create --org ... --platforms`).
    If iOS or macOS is selected, enable Swift Package Manager in `pubspec.yaml` (step 12) immediately,
    before adding any package or building: a plugin added while SPM is off makes Flutter generate a
    CocoaPods integration that then has to be removed.
11. Compare identifiers with the interview answer: Android `applicationId`, iOS
    `PRODUCT_BUNDLE_IDENTIFIER` for Runner and RunnerTests (and other selected targets). Flutter may
    derive them differently (`my_app` vs `myApp`); fix mismatches. The Android Kotlin `namespace`
    is code-only and may differ.

## E. Native configuration

12. Apple targets use Swift Package Manager only; CocoaPods is not an option. If the global flag
    disables SPM, enable it per project (see [platforms](assets/project-template/docs/PLATFORMS.md))
    without changing global config. Check every native plugin has Swift package support before adding it.
    Verify no Podfile, Podfile.lock or Pods/ exists after the first iOS/macOS build.
13. Android release signing fails without credentials, never falls back to the debug key, and keeps
    keystores/passwords outside Git; never print secrets.
14. Firebase, only if selected: follow `docs/FIREBASE.md`, verify the exact account/project/environment,
    generate config with FlutterFire tooling, connect emulators explicitly for local mode, never hand-edit
    generated options or copy another app's registrations. Deny-by-default rules with allow/deny tests.

## F. Instructions, skills and memory

15. Copy and tailor the core template docs plus the selected optional guides, under their destination
    names (above); merge existing files after reading them. In adoption, use the guide map (see the
    adoption audit) for guides the app's own documents already cover. Keep AGENTS.md canonical and CLAUDE.md a
    thin pointer. Fill the AGENTS.md
    "This project" section, including the third-party plugin override when such plugins are enabled.
16. Remove `<!-- if:name -->…<!-- /if -->` blocks for guides not adopted (keep the content and drop
    the markers for adopted ones), then check that every relative link in the destination resolves.
    The `ci` blocks are kept, and `.github/workflows/ci.yml` written from the reference code, only when
    the interview selected GitHub Actions; never touch an existing project's workflows otherwise.
17. Populate `.claude/agents/project-architect.md` invariants, Feature.md and `.project/memory/`.
18. For each runtime already loading both skills from the plugin, skip local skill copies.
    Otherwise offer both skills in `.agents/skills/` for Codex or `.claude/skills/` for Claude.
    Copy only with explicit agreement, preserving existing versions. Record missing companions.
    For Codex, offer the optional [project architect](assets/codex-architect.md). Explain its
    source and destination, get approval before writing it, and preserve existing agent files.
    Offer the [effort-level builders](assets/codex-builders.md) for docs/WORKFLOW.md the same way.
19. For UI work follow [UI skill setup](assets/project-template/docs/UI_SKILL_SETUP.md): load
    frontend-design if it is available. If it is absent, ask the user first, naming the plugin, marketplace or skill, its source and the scope it would change, and install only after they say yes; if they decline, link its install
    instructions and keep only dependent UI work pending. Do not copy machine settings or enable conflicting
    state-management guidance.

## G. First slice, release tooling and tests

20. Write the reference code per `docs/FLUTTER_BLUEPRINT.md` ("Reference implementation") and the
    [reference code index](assets/reference-code/INDEX.md), checking each file's SHA-256: `lib/utils/`,
    `lib/logic/repositories/base_repository.dart`, `lib/logic/providers/app_provider.dart`, their
    tests, `test/architecture/`, `tool/` (tracked work, docs/WORKFLOW.md) and the lint settings (merged into the generated `analysis_options.yaml`).
    Replace `package:blueprint_app/` with the app's package name (after the hash check), add `flutter_bloc`
    and `equatable` as dependencies (keep the generated `flutter_lints`), and run analyze and test before building on it. In adoption,
    map these onto existing equivalents in the audit instead of copying over them. Then build models,
    state, routes, theme and one minimal real vertical slice. No demo domains, unused packages or
    empty infrastructure. Create the first slice's work item with `dart tool/work.dart new` and record the
    owner's second-approver, ticket-system and model choices in `.project/work/settings.json`.
21. Apply the security/privacy, accessibility, localization, performance/cost, flags, acceptance and
    repository-hygiene guides at the tier's depth. Do not enable optional app features, or add a flag
    provider or a CI/test service, automatically. Firebase needs the cost design before schema work.
    If GitHub Actions was selected, tailor `.github/workflows/ci.yml` per `docs/TESTING.md` (pinned
    Flutter version, default branch, release-script job only with `./build.sh`); in adoption, merge
    with existing workflows instead of replacing them. Other CI providers follow the same contract.
22. When Android/iOS release tooling is selected, write `./build.sh` and
    `tests/scripts/build_sh_test.sh` from the bundled [reference code](assets/reference-code/INDEX.md).
    Preserve existing scripts during adoption and plan any merge first. Verify both SHA-256 hashes
    before edits, make both files executable, configure only the script's project config block per
    `docs/RELEASES.md`, then run the scenario suite. A real release build can create a version commit.
    Run it only with authorization. Other targets and `deploy.sh` follow the release contract and
    need their own tests. On Windows use the selected PowerShell/WSL strategy.
23. Run `docs/TESTING.md` checks for the selected scope; do not introduce unrelated third-party
    prerequisites. Mutation-check tests for subtle UI/async fixes.

## H. Review and hand off

24. Architect REVIEW of the full diff, including new files, until no Blocking/Should fix items remain
    and the verdict is APPROVE. Reuse the same reviewer when practical; record review mode honestly.
25. Commit only if authorized, isolating intended files after the hygiene review.
26. Record exact commands, outcomes and not-run reasons in `.project/memory/`; update Feature.md and
    CONTEXT.md. Never claim builds, emulator connectivity, live enforcement or deployments from
    configuration alone. Report files created, checks run and pending manual console/signing actions.

## Kit version provenance

Read the adjacent `VERSION` file. Both blueprint skills share one kit version; report a mismatch before
combining their instructions. Record the kit version, source revision and adoption date in the
destination setup record. The plugin cache holds no Git metadata: take the revision from how the kit
was installed (the Codex marketplace revision when available, the Claude marketplace `ref` tag or commit in `.claude/settings.json`, or the copied skills'
release tag); write "unknown" with the reason only when none exists. Kit updates never migrate existing project code or overwrite tailored
instructions automatically.
