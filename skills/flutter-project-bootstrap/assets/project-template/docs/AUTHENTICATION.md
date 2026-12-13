# Authentication and session contract

Complete from PROJECT_SETUP.md; if no authentication is selected, record that and omit auth UI/SDKs.

| Decision | Selected behavior |
| --- | --- |
| Providers and platforms | UNRESOLVED |
| Verification/guest/account-linking requirements | UNRESOLVED |
| Session vs profile readiness gate | UNRESOLVED |
| Disabled/blocked/deleted users | UNRESOLVED |
| Role authority and admin access | UNRESOLVED |
| Recovery/deletion/export and retained data | UNRESOLVED |
| Logout local cache/unsynced-operation policy | UNRESOLVED |

AuthenticationRepository owns SDK/provider exchanges and returns typed failures. AuthenticationBloc
owns multi-event sign-in/out/session workflows and subscribes to auth changes. A profile state owner
can subscribe upstream when required. Widgets trigger events; route/session state controls entry.

Specify separate timeouts for network calls and interactive account pickers. Await SDK initialization,
guard overlapping provider/sign-in requests, handle cancellation without an alarming error, and reject
stale results after logout/account switches. A profile failure must produce the agreed limited/denied
state; Firebase currentUser alone must not accidentally bypass the policy. Backend handlers/rules
independently enforce blocked/role/owner restrictions where required by the security contract.

Web popup/redirect, native mobile SDKs and native desktop flows differ. Verify provider support per
target before package selection. Configure OAuth clients, SHA fingerprints, URL schemes, entitlements,
authorized domains, callback registration and Apple service IDs as needed. Use the provider's current
nonce/PKCE/state protections where applicable; never invent an ad-hoc desktop token bridge or ship
a client secret. Ask before choosing a materially different unsupported-platform auth solution.

Recovery must not reveal account existence; apply backend throttling if the app provides its own
public endpoint. Model account linking and provider-collision handling if multiple methods are selected.
Sanitize provider-supplied display names; keep app/backend/rules validation consistent in purpose.

Sign-out stops user subscriptions and sync, applies the agreed pending-data/cache policy, unlinks push
ownership, and signs out reliably even if local cleanup fails. Retain only explicitly permitted local
data. Account deletion requires complete path inventory, retry-safe backend orchestration and clear
required versus best-effort steps; include external references, files, queues and Auth. Do not promise
full deletion if best-effort cleanup failed; record/retry outstanding cleanup according to the contract.

Test success/failure/cancel/timeout, duplicate taps, auth restoration, profile failure, denied users,
deep-link return, account switches, logout cleanup failure, and deletion retry. Manual verification
must include real provider flows on supported targets before claiming production readiness.
