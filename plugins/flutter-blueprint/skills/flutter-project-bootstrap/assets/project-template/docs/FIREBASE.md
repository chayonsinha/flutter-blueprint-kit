# Firebase integration contract

Use only if selected in PROJECT_SETUP.md. Otherwise omit Firebase-specific directories, packages,
initialization, rules and deployment targets. These steps are a setup procedure, not permission
to create resources or deploy.

## Project linkage and layout

1. Verify the signed-in CLI account and exact existing project ID for each selected environment.
   For a new project, obtain the requested creation/billing authorization first. Confirm regions
   before provisioning databases/buckets; some location choices cannot be changed in place.
2. Use Firebase CLI initialization only for selected services, merging existing configuration.
   Use FlutterFire CLI for the selected platforms/app IDs. Verify generated native registrations
   and Dart options point to the intended environment. Never copy another project's options.
3. Keep root firebase.json and .firebaserc mappings explicit. Document the chosen environment
   strategy: generated option sets/flavors/config, app identifiers, hosting targets and deploy scopes.
   Single-environment projects still need an explicit emulator/test isolation strategy.
4. Keep implementation paths below consistent with firebase.json. Only create selected components.

```text
firebase/
  firestore.rules
  firestore.indexes.json
  storage.rules
  functions/
    package.json                 # pinned supported runtime, scripts and dependencies
    package-lock.json
    tsconfig.json
    src/index.ts
    src/<feature>.ts             # thin SDK trigger/adapter
    src/<feature>Logic.ts        # pure logic, no Firebase imports
    test/
  rules-tests/
    package.json
    package-lock.json
    firestore.rules.test.mjs
    storage.rules.test.mjs       # when Storage is selected
  emails/                        # only if app email templates are selected
```

Document console prerequisites: providers/authorized domains, OAuth fingerprints and callback URLs,
Apple capabilities and redirect registrations, App Check registrations/debug devices, APNs/VAPID,
Secret Manager, IAM, budget alerts and required indexes/TTL. Configuration is not proof these exist.

## Rules and data contracts

Complete DATA_CONTRACTS.md before implementing writes.
Follow [SECURITY_PRIVACY.md](SECURITY_PRIVACY.md) for the exposure/secure-coding checklist and
[FIREBASE_COST_DESIGN.md](FIREBASE_COST_DESIGN.md) before choosing paths, queries and listeners.
Document access patterns, bounds, indexes, cache/freshness, expected reads/writes and trigger fan-out
together with ownership. Cost optimization never relaxes data access or pending-write guarantees.

Use rules_version 2 and a final catch-all deny for Firestore and Storage. Every client-writable path
defines owner/role, allowed create/update/
delete fields, types, lengths, ranges, timestamps and server-owned fields. For updates validate the
resulting resource and changed keys; partial writes must not bypass invariants. Queries must satisfy
rules (for example published-only filters); rules are not post-query filters.

Client/admin UI visibility never grants backend access. Choose one documented authority for roles;
keep claims/rule/handler semantics aligned and validate privileged callables themselves because
Admin SDK bypasses rules. Never ship broad test-mode rules. Server queues/derived summaries are
client-write denied. Use batches/transactions and getAfter where paired client writes are required.

Storage paths are owner-scoped and checked for MIME/size/action. Treat MIME as metadata, not content
inspection. Privileged cleanup must validate that every stored path is within its user's allowed
prefix before deleting it. Cover every prefix (avatars, exports, uploads) in deletion/retention policy.
Do not infer account cleanup from a recursive Firestore delete; it does not cover Storage/Auth.

Add composite indexes with new queries and TTL policies with retention contracts. Test anonymous,
owner, other-user, admin, malformed and unknown-field cases, including denied writes to server-only
fields. Test Storage permissions/limits separately, not just Firestore. Emulator tests do not prove IAM,
production enforcement, deployed index readiness or OAuth registrations.

## Functions

Use supported Functions v2 and TypeScript with the chosen supported Node runtime, lockfile and
lint/build/test scripts. Pin runtime/tool versions in PLATFORMS.md after checking current official
compatibility. Set explicit region/resource/timeout/instance/retry options for exported functions,
or use shared options imported before trigger creation. Do not rely on index.ts initialization
ordering across re-exported modules. Match client callable regions and Hosting rewrites exactly.

Triggers are delivered at least once. Use event/operation deduplication, deterministic document IDs,
create-only writes, transactions and bounded retries appropriate to the side effect. Counter increments
need deduplication too. External delivery needs provider idempotency where available, recoverable
claim leases, attempt limits, terminal failure tracking and an authorized replay procedure. A swallowed
exception or disabled retry does not provide exactly-once behavior.

Validate auth/roles/App Check and all inputs inside callable/HTTP handlers; rate-limit public costly
endpoints. Use generic password-recovery responses and avoid PII in throttle keys/logs. Keep pure
business logic in separately tested modules. Do not deploy unneeded provider integrations.

## App Check, push and email — selected capabilities only

Record activation providers per platform separately from service enforcement. Debug providers are
development-only. Check release providers and Apple fallback support against chosen SDKs; stage
enforcement after real supported-device tests. Never weaken live enforcement automatically to make
a failing build work. Inspect actual enforcement state through an authorized read-only check.

For push: keep tokens associated with the current account/device under restricted writes, handle
rotation/sign-out/account switch, prune invalid tokens, batch within provider limits, deduplicate
dispatch and allowlist navigation payloads. Configure web worker/cache and native permissions/channel/
APNs prerequisites. Native desktop push requires explicit platform support evidence.

For app email: producers enqueue template name/data; one worker renders/sends using server secrets.
Templates and a safe sample payload are versioned. Honor notification preferences with explicit
security-message exceptions. Specify queue leases/recovery, delivery limits, retention and failure replay.
No scheduled whole-user scan unless the actual feature deliberately requires and budgets one.

## Emulators and deployment

Declare selected emulator services and ports in firebase.json. Connect the Flutter SDKs explicitly in
an opt-in local environment before first SDK use; document Android emulator host versus simulator/
desktop/browser host and device LAN access. Ensure local mode fails if emulator configuration is
missing rather than falling through to production. Use isolated test projects/data and no real mail/push.

Deployment uses Firebase CLI with explicit project ID and selected targets; root deploy.sh must
distinguish hosting, functions, firestore rules/indexes and storage rules. Run relevant tests and
lint/build first. Record deployed version/targets and verify the live result separately. A successful
command does not prove a user's OAuth flow, rule behavior or notification delivery works end to end.

Never store server API keys, service-account JSON, signing passwords or tokens in client assets,
dart-defines or Git. Client Firebase configuration, site keys and public push keys are not server
secrets but still require API restrictions where applicable. Ignore .env before it is created; verify
it is untracked. Use .env.example with variable names and dummy values only. Prefer ADC/workload
identity and Secret Manager over portable service-account files.
