# Project tiers

Ask the tier first in the setup interview and record it in PROJECT_SETUP.md. The tier scales the
documentation and evidence the kit asks for. It never relaxes the architecture, security boundaries,
authorization limits or the rule that only checks actually run are reported.

| Tier | Use for |
| --- | --- |
| Prototype | Demos, spikes and internal validation apps with no real user data and no store release planned |
| Product | Apps intended for real users or store distribution (the default) |
| Regulated | Apps handling health, financial, children's or otherwise regulated data, or contractual audit needs |

## What each tier adopts

| Area | Prototype | Product | Regulated |
| --- | --- | --- | --- |
| Architect PLAN and REVIEW, until APPROVE | Required | Required | Required, independent reviewer only (no self-review) |
| Fixed architecture and stack | Required | Required | Required |
| Core docs (every guide except the optional ones below, including this file) | Adopted. Complete only the sections that apply; mark the rest "not applicable at prototype tier" in one line | Adopted and completed | Adopted, completed, with linked evidence |
| Optional guides (FIREBASE, FIREBASE_COST_DESIGN, AUTHENTICATION, ADOPTION_AUDIT) | Only when selected | Only when selected | Only when selected |
| Cross-cutting checklists | Baseline: secrets, data stored, contrast and semantics on built screens | Full checklist for touched capabilities | Full checklist with linked evidence per item |
| ADRs | Only for major changes per CHANGE_WORKFLOW.md (for example storage or architecture choices that are costly to reverse) | Per CHANGE_WORKFLOW.md | Every feature-class or major change |
| Release tooling | Optional. If `build.sh` is adopted, its scenario suite is required | Reference `build.sh` plus suite when native release is selected | Same, plus a recorded release authority before the first release |
| Acceptance journeys | One critical journey, automated where practical | Critical journeys per ACCEPTANCE_TESTS.md | Same, plus assistive-technology and device evidence before release |
| Session notes | Short note: decisions, checks run, next action | Full template | Full template plus review history |
| Feature.md and CONTEXT.md | Required | Required | Required |

The core docs stay in every tier so cross-references always resolve; a prototype saves work through
shallow completion, fewer ADRs, short session notes and optional release tooling, not by deleting
guides. Optional guides that aren't selected are omitted: remove their `<!-- if:... -->` blocks during
bootstrap and check that every link resolves. An adopted app may instead cover a core guide with its own
document through the guide map in PROJECT_SETUP.md. Changing tier later is a recorded decision. Moving up
completes the sections marked not applicable and backfills their decisions. Moving down never deletes evidence that has
already been recorded.

A prototype that gains real users, real personal data or a store listing moves to Product before that
release.
