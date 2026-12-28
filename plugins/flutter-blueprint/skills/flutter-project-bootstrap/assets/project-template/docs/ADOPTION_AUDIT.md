# Adopt the kit into an existing project

Adoption is a migration of contributor workflow, not permission to rebuild the app or replace its
architecture. Read existing instructions first; preserve stricter gates, user decisions and dirty work.
Never run flutter create, Firebase initialization or a blanket template copy over existing files.

## Read-only audit

Inventory source layout/state/DI, backend/data/auth contracts, platform projects/toolchain/locks,
rules/indexes/tests, release scripts, design/accessibility/locales, agent tools and memory/feature
records. Search for existing behavior before proposing replacements. Capture baseline Git status,
build/test evidence and unavailable checks. Inspect credential presence/tracking without contents.

If the user requests a UI audit, include the current app UI audit from [DESIGN.md](DESIGN.md)
and keep optional styling suggestions separate from migration requirements.

## Adoption map

| Template area | Existing equivalent | Keep / merge / proposed migration | Risks and evidence | Required decision |
| --- | --- | --- | --- | --- |

Map the reference code (Result, Failure, BaseRepository, AppProviderSetup, analysis options and the
layer rule test) onto existing equivalents. When the approved plan adds the layer rule test, run it
first and list existing violations in the plan. Fix them in a bounded phase or record each as a named,
dated exception under an ADR; never loosen the rules themselves to make an existing tree pass.
Merge instructions and link canonical existing documents instead of maintaining conflicting copies.
Preserve project identity, Firebase projects, signing, CI, version history, design tokens and live
data contracts. Back up or retain reviewable diffs for edited docs; don't overwrite user memory.

The kit mandates BLoC/Cubit for its target architecture. If the existing app uses another state
framework, document the mismatch and ask whether to plan a contained migration or adopt only the
compatible workflow/docs first. Do not silently mix state systems or migrate the app under a docs task.
Declining Firebase for future work does not authorize deleting existing Firebase integrations.

An existing iOS/macOS project on CocoaPods is migrated to Swift Package Manager as its own planned,
reviewed phase: inventory every pod and plugin's Swift package support, decide replacements for any
without it, then deintegrate and rebuild per PLATFORMS.md with the app's behavior verified. Until that
phase lands, do not add new pods or CocoaPods-only plugins.

## Implement in bounded phases

Present the audit and concrete adoption plan with conflicts, exact file merges, tests, rollback and
unresolved choices. Continue authorized docs-only preparation; code changes still need architect PLAN
and REVIEW. Stricter independent-review rules stay binding when no subagent exists. Classify changes
using CHANGE_WORKFLOW.md and separately approve material product/security/architecture changes.

Apply the smallest useful phase, verify existing behavior, and record what was adopted versus deferred.
Update Feature.md and shared handoff without rewriting history. Upgrade future template versions via
diff/review; never reapply the entire template to a working project automatically.
