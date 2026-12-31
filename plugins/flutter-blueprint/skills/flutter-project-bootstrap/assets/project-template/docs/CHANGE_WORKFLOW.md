# Scale the workflow to the change

Classify by consequences, not file count. Use the smallest sufficient plan and tests while preserving
mandatory architect PLAN before code and REVIEW after it. This avoids forcing a full design project
on a routine fix. The project tier in [PROJECT_TIERS.md](PROJECT_TIERS.md) sets documentation and
evidence depth; it never removes the PLAN/REVIEW gates. Do not re-ask already settled choices or approvals within the authorized scope.

| Class | Examples | Plan and evidence |
| --- | --- | --- |
| Documentation/copy-only exemption | Non-contract docs, comment typo, script-generated version-only bump | Inspect context/diff and verify proportionally; no architect gate unless existing rules require it |
| Routine | Contained bug fix or small UI behavior within established contracts | Short architect plan: affected files, behavior, relevant invariants/tests; focused implementation and diff review |
| Feature | New screen/workflow/entity within approved architecture | Feature acceptance criteria, layer/state/data/UI plan, failure/offline cases, test coverage and memory links |
| Major | Auth/role boundary, sync/storage migration, platform/minimum-OS change, breaking backend contract, new architecture or risky toolchain upgrade | ADR with alternatives, compatibility, migration/rollback, rollout and validation; resolve material decisions before dependent work |

Track each class except the exemption as a work item in [WORKFLOW.md](WORKFLOW.md): routine changes normally
use its quick lane; feature and major changes use the full lane.

A one-line rules relaxation can be major. A large set of generated translations may be contained.
Substantive build/deploy script changes are code changes. Contract-changing documentation is not a
way to evade review. Changes to governing architecture, security or release contracts require
PLAN and REVIEW even when no application code changes. Every UI class still requires frontend-design.

## At start

Read current features/source/memory, state classification and reason, and find the reference slice.
For routine work keep the plan brief; omit inapplicable sections with a clear reason. Ask only genuine
missing product/security choices. For a major change include old installed-client/data behavior,
safe migration order, recoverability and the decision owner. Scope expansion prompts reclassification,
not silent implementation of an unrelated project.

## At finish

Run TESTING.md checks appropriate to the change and mandatory project gates; small scope does not
waive required checks. Review actual diffs/new files until APPROVE and record review mode honestly.
Update affected current contracts, features and safe session evidence proportionally. Do not create
an ADR for every tiny edit; create one when a lasting architecture/tradeoff decision needs explaining.
Beyond the approvals in WORKFLOW.md, no extra rounds are required for routine choices within existing authorization.
