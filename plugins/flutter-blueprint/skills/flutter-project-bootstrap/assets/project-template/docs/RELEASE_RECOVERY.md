# Release failure and recovery

Prepare this before a first release; use it when a build/deploy/store step fails. Identify exact
environment, app version, artifact revision, affected target and last known-good release. Preserve
logs safely and stop dependent release steps; do not claim the entire release failed or succeeded
when only some targets changed. Recovery cloud writes require authorization for that target/action.

| Failure | Response |
| --- | --- |
| Version commit failed | Inspect exact manifest/index state; abort build/deploy, preserve unrelated work |
| Build failed after version commit | Keep commit; fix/retry with --reuse-version when appropriate; do not auto-bump repeatedly |
| Artifact missing/stale/mismatched | Rebuild identified inputs; reject deploy-only without matching provenance |
| Partial Firebase/provider deploy | Inventory actual deployed targets, versions and index readiness; plan only remaining or corrective actions |
| Web regression | Verify compatibility of a known-good artifact/backend before authorized redeploy/provider rollback; test routing/cache/service worker |
| Function/job regression | Assess queued/in-flight work and side effects before redeploy; deduplication/leases and replay bounds still apply |
| Rules regression | Restore a verified secure contract or fix forward; never publish permissive rules as a rollback shortcut |
| Store rejection | Record reason, metadata vs binary fix, affected platform and next action; verify current resubmission/build-number requirements |
| Live native-app regression | Consider disabling the affected flag/capability if safely supported, then ship a compatible fix; installed apps cannot be instantly rolled back |
| Data migration incident | Stop authorized writers/jobs as appropriate, preserve evidence, and use the preplanned restore/roll-forward procedure |

## Before any rollback

Check old clients and old code against current schema, rules, indexes, stored data, secrets and job
queues. Deploying old source is not a data restore. Never replay mail/push/payments or migrations
blindly. Backups must have a verified scope and restore procedure; their existence alone proves no
recoverability. If rollback would lose new writes or violate an access boundary, seek the necessary
product/security decision and prefer a bounded fix forward.

Record decision owner, authorized actions, exact artifact/targets, compatibility checks, smoke tests
and remaining uncertainty. Don't rewrite Git history or erase failed-release evidence. Update
Feature.md per-platform status, memory, known limitations and a dated follow-up. Run relevant
TESTING.md checks and re-review corrective code before declaring recovery complete.
