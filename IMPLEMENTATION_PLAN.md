# Flutter blueprint kit implementation plan

**Goal:** Deliver a portable template and two locally installable Flutter workflow skills.

**Architecture:** Bootstrap owns reusable template assets; the destination project owns its
configuration and current facts. Architecture review reads those facts and produces an explicit verdict.

**Tech stack:** Markdown templates and skill frontmatter; generated projects use Flutter BLoC/Cubit.

**Spec:** [DESIGN.md](DESIGN.md).

## Constraints

Keep changes inside blueprint-kit. Preserve automatic release version commits. Ask per project about
platforms, Firebase, auth, offline scope, environments and CI. No inherited product identity or credentials.

## Tasks

- [x] Write bootstrap and architecture skills, with project-relative discovery and missing-tool fallback.
- [x] Write setup, architecture, backend, native-toolchain and release contracts under bootstrap assets.
- [x] Add feature tracking, shared memory, agent instructions, and architect plan/review formats.
- [x] Document portable/global installation and retain a concise source-study report.
- [x] Validate frontmatter and links; exercise independent skill scenarios; fix findings and record evidence.
- [x] Add the eight approved operational procedures and change-size rule; route them from setup,
      contributor/architect skills and relevant platform, release, design and testing guides.
- [x] Complete independent operational-scenario review and refresh the portable ZIP.
- [x] Expand security/privacy into an actionable secure-coding/exposure checklist; add Firebase
      per-workflow database/read/write/listener/fan-out cost design and architect enforcement.
- [x] Verify the security/cost follow-up and refresh its portable archive/evidence.
- [x] Add feature flags/staged exposure, end-to-end acceptance tests and repository hygiene to
      setup, architect PLAN/REVIEW, release/test guidance and feature tracking.
- [x] Verify these additions and refresh the portable archive.
- [x] Add Claude plugin/marketplace metadata, architect adapter, repository hygiene files and local
      copy/install/test instructions without publishing or selecting a redistribution license.
- [x] Validate the copied repository/skill components, obtain packaging review and refresh the ZIP.

## Review focus

Linux with unsupported Firebase plugins; Firebase declined; existing dirty project; destination
environment unresolved; release script committing unrelated staged changes. Also verify the skills
do not require unselected optional plugins and never treat historical test claims as fresh results.
Frontend-design is now an explicit user-required UI dependency; missing installation blocks only UI work.
