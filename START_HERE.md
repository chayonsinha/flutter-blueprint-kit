# Paste this into the new project's agent

Use the `flutter-project-bootstrap` skill in this kit. If it is not installed, read
`plugins/flutter-blueprint/skills/flutter-project-bootstrap/SKILL.md` relative to the kit directory I provided, then use
its `assets/project-template/` files. Work in my destination project, not in the source kit.

Ask me the project tier (prototype, product or regulated) first and scale the adopted docs to it;
architecture PLAN and REVIEW stay mandatory in every tier. Interview me before making product, platform, authentication, Firebase, environment, or offline
decisions. Inspect existing project files first and avoid asking questions they already answer.
Record unresolved answers and continue independent work; do not guess or repeatedly ask answered questions.

This project must use Flutter with BLoC/Cubit and constructor injection. Release scripts must
automatically bump versions and commit version changes, following the release contract. Ask which
platforms, backend services, environments, and CI I want. Do not inherit the source application's
identity, credentials, domain, design, or Firebase project.

Require Anthropic's frontend-design before UI planning, coding and review. Check whether it is
installed for the active runtime; install it if missing or provide the exact user-only installation
step and keep dependent UI work pending. Follow docs/UI_SKILL_SETUP.md in the template and preserve
the app's Flutter architecture and approved design tokens.
Check docs/AGENT_TOOLING.md for other tools. Ask which optional workflow, Flutter/Dart, Firebase,
browser and security plugins I want. Install missing required/selected tools when authorized;
give exact user-only setup steps when needed. Do not clone the source machine's plugin settings.

Create project-specific AGENTS.md and CLAUDE.md, architecture docs, a project architect agent,
Feature.md, shared local memory, and the selected build/deploy tooling. Install the two skills
locally for Claude Code and Codex if absent, preserving existing instructions. Reuse already loaded
Claude plugin skills instead of duplicating them; Codex skill setup remains separate. Make the architecture
plan and diff review mandatory for code changes and major architecture changes. If independent
review is unavailable, preserve any stricter existing requirement and report that blocker. Use the
documented self-review fallback only where the destination project's instructions permit it.

Show me the setup decisions and concrete implementation plan before executing dependent setup.
Use current official compatibility documentation and record tested tool versions. Creating or linking
cloud resources and deploying require an identified target and authorization for that action.
Finish by reporting files created, checks actually run, and any remaining manual setup.

Use the health/adoption procedures before setup, and add the relevant security/privacy,
accessibility, localization and performance/cost decisions to the interview. Prepare dependency
upgrade and release recovery procedures. Keep routine change plans short and major change plans
explicit about compatibility, migration and rollback. Do not enable optional app features by default.
Apply the secure-coding/data-exposure checklist during every relevant change. For Firebase data
models and logic, design bounded queries, cache/listener lifetimes, minimal safe writes and bounded
background work before coding; include expected operation counts and cost review in the architect plan.
Ask whether feature flags/staged exposure are wanted and plan safe defaults, cohorts and disable
behavior if selected. Define end-to-end acceptance journeys with safe test data and truthful device/
backend coverage. Apply repository hygiene for secrets, generated files, locks, artifacts and staged
changes. Read the corresponding template guides; do not install optional providers/hooks/services.
