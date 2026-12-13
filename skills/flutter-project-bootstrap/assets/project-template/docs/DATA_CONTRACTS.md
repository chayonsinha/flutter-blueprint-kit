# Data contracts

Create one section per real entity/integration. No application schema is implied by this template.

## Contract entry format

- Entity, owner, identifiers, local keys and remote paths.
- Fields: required/optional, types, bounds, null vs absent, server defaults and server-owned values.
- Read/query shapes, indexes, authorization and allowed writes; serialized date/time-zone semantics.
- Public/private field separation and exposure-check evidence from SECURITY_PRIVACY.md.
<!-- if:firebase -->
- For Firebase, the FIREBASE_COST_DESIGN.md per-workflow operation record: bounded queries,
  listener/cache lifecycle, expected reads/writes, summary/trigger amplification and cost assumptions.
<!-- /if -->
- Local/wire codecs, schema version, backward/forward compatibility and migration/recovery plan.
- Offline mode, durable acknowledgement boundary, queue/retry/idempotency and conflict/delete policy.
- File paths, MIME/size limits, content checking, access, export/retention/account deletion.
- Failure mapping, UI state and tests, including allowed/denied cases and cross-account isolation.

Status: no entities defined. Populate from the first approved vertical slice and extend with changes.

State durable acknowledgement in terms of the actual API being called. For example, a write is
reported as successful once `SharedPreferencesAsync.setString` completes without error (it returns
`Future<void>`, not a bool). Map thrown exceptions to typed failures. Re-check the API on every
dependency upgrade.

Never use local device time as a security boundary. Define server timestamps separately from display
ordering. Firestore rejects arrays directly nested inside arrays; choose named map entries where needed.
Do not reinterpret unknown values as authoritative empty/default values during merges unless the
contract explicitly says so. Schema changes must consider installed older clients, not just fresh data.
