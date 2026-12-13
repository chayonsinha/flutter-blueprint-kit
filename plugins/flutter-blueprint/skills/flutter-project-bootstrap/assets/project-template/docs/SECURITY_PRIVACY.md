# Security and privacy baseline

Apply to actual app capabilities; do not scaffold auth, telemetry or uploads merely to complete a
checklist. Capture decisions in setup and DATA_CONTRACTS.md. This is engineering review, not a claim
of legal compliance. Ask the owner about applicable legal/product requirements rather than guessing.

## Define and check

| Area | Questions and evidence |
| --- | --- |
| Data inventory | What personal/sensitive data exists, where, who owns it, why collected, and retention? |
| Authentication/session | Provider security, profile/verification/block gates, recovery, account switching and reauthentication requirements |
| Authorization | Owner/role checks at backend boundary, server-owned fields, least privilege, client/admin mismatch tests |
| Secrets | No server secrets in app/dart-defines/assets/Git/logs; safe CI secrets/identity, ignored and untracked local config |
| Local data | Selected encryption guarantees, browser limitations, backups, logout/pending-write policy and cross-user isolation |
| Permissions/uploads | Request only actual capabilities; denied/revoked behavior, path/size/MIME validation, content checks where required |
| External inputs | Validate callable/deep-link/file inputs, allowlisted redirects, bounded/rate-limited costly requests |
| Background effects | Idempotency, retry/lease bounds, least-privilege service accounts, no unauthenticated server queues |
| Deletion/export | Inventory Auth, databases, every file prefix, tokens, queues, external references/backups and retryable failures |
| Telemetry/notifications | Selected consent/preferences, minimal payloads, retention, access and safe logging |

<!-- if:firebase -->
For Firebase use FIREBASE.md: deny-by-default rules, schema validation, allow/deny tests, explicit
App Check activation versus verified enforcement.
<!-- /if -->
For any remote backend, enforce authorization in server-side rules or
handlers; widgets and route guards are insufficient authorization. Local-only apps still protect files,
exports, logs and account/device boundaries that actually exist.

## Secure coding and exposure checklist

Complete for each affected workflow during PLAN and REVIEW, not only before launch. Record pass,
fail, unknown or not applicable with evidence/reason in the feature's session note. Unchecked boxes
are not passes; fix access/data-exposure failures before completion. Unknown required checks remain
unverified under TESTING.md. Never describe the whole application as secure from a checklist alone.

### Data boundaries and least exposure

- [ ] Inventory public, user-private, privileged and sensitive fields, including derived fields,
  exports, temporary files, cached data, notifications and operational logs. Collect only what the
  feature needs; identify purpose, retention, owner and permitted readers for each location.
- [ ] Separate public summaries from private records. Do not put sensitive fields in a publicly
  readable document and hide them in widgets. Firestore reads authorize the whole document, not
  selected fields; split differently protected data into separate documents/paths. See
  [field access guidance](https://firebase.google.com/docs/firestore/security/rules-fields).
- [ ] Test anonymous, owner, other-user, privileged and revoked/blocked access to reads, lists,
  collection-group queries, writes, uploads and exports as applicable. No guessable-ID access bypass.
- [ ] Validate identity/roles from trusted auth context, never a caller-supplied uid/admin flag.
  Deny mass assignment of owner/role/moderation/payment/server-controlled fields. Apply allowlisted
  fields, types, lengths, nesting and ranges, including patch/update shapes and unknown fields.
- [ ] Keep private media private through the actual delivery method. Review public bucket/object
  access, signed URLs and download-token links as bearer access; define expiry/revocation where
  supported. Do not leak them in logs, public summaries, notification payloads or shared exports.

### Application and backend coding

- [ ] Verify authorization in rules/handlers even when the router/UI hides actions. Admin SDK code
  bypasses Firestore rules and therefore needs its own ownership/role checks. App Check and API-key
  restrictions complement authorization; neither substitutes for it.
- [ ] Use supported auth/provider flows; never persist raw passwords or place server secrets in
  client binaries, local source, dart-defines or remote config. Obfuscation is not secret storage.
  Apply secure-storage/session lifecycle requirements appropriate to the selected target.
- [ ] Validate external input at the trust boundary. Parameterize queries where relevant; never
  interpolate untrusted input into shell commands, SQL, executable code or HTML. Sanitize rich text
  with the selected renderer's supported safe mechanism when such rendering exists.
- [ ] Allowlist navigation/callback origins and external fetch destinations where required; reject
  open redirects, path traversal and server requests into internal/private networks. Use HTTPS and
  platform-supported transport security; no release certificate-verification bypass/debug endpoints.
- [ ] Bound input sizes, file types/content checks, expensive queries, retries, concurrency and
  rate limits. Guard duplicate submissions, repeated events and trigger-write recursion.
<!-- if:firebase -->
- [ ] Apply [Firebase cost checks](FIREBASE_COST_DESIGN.md) without weakening access controls.
<!-- /if -->
- [ ] Ensure account switches/logout stop subscriptions and clear or isolate user-sensitive state,
  images, caches and pending work according to policy. Test stale async completions and failed cleanup.
- [ ] Keep user-visible errors generic and actionable; log safe diagnostic identifiers rather than
  request bodies, credentials, personal details or stack traces exposed to users. Review crash,
  analytics and support attachments for sensitive payloads before enabling collection.

### Delivery, privacy and recovery

- [ ] Verify deployed environment/project, deny-by-default rules, required indexes and service
  accounts. Review IAM separately from client rules. Confirm required App Check enforcement from
  actual service state; source activation calls do not prove enforcement.
- [ ] Check tracked files/build artifacts for unintended secrets using safe tooling/output; keep
  dependency locks and review known applicable vulnerabilities. Optional scanners are not mandatory
  services, and their output is evidence to verify rather than automatic approval.
- [ ] Request only needed permissions, handle refusal/revocation, and implement the selected
  consent/preferences. Restrict access to export/backup/debug artifacts; define temporary-file cleanup.
- [ ] Exercise account deletion and retention across all owned paths/services and external references.
  Document retryable cleanup failures and backups whose expiry differs from active data deletion.
- [ ] Define safe incident contacts/actions, credential revocation, secure rollback and evidence
  handling. Do not automatically perform destructive remediation or publish private findings.

For Firebase specifically, use the [official security checklist](https://firebase.google.com/support/guides/security-checklist)
alongside this project checklist; recheck provider guidance when implementing service controls.

## Review and incidents

Review changes to auth, roles, public endpoints, sensitive data, storage paths, permissions and account
deletion as major changes when their risk warrants it. Add abuse/denied-operation tests and verify
manual/native permission behavior. Optional scanner tools require selection/scope and do not replace
contract review or tests; no scan means no scan evidence.

If a real exposure is discovered, report it without reproducing secrets. Containment, credential
rotation, access revocation and data deletion require the appropriate scope/authorization. Removing a
tracked secret from the latest file does not remove history or revoke it. Record safe evidence and
next actions. Never put secret values in memory, issue comments, patches or release artifacts.
