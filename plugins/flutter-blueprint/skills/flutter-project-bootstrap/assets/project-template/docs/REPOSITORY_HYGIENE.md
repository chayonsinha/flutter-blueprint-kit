# Repository hygiene

Apply at bootstrap/adoption, when adding tools/dependencies/assets, and before commits/releases.
Inspect before changing. Preserve the user's staged/unstaged/untracked work and existing ignore,
attributes, hooks and CI policies. Do not run broad git clean/reset, delete caches or rewrite history
as routine hygiene. No new Git hooks/remote services are installed without selection/authorization.

## Review checklist

- [ ] Inventory source, generated files, native projects, locks, design assets and local config.
  Ignore generated build output, emulator caches/logs and machine-local SDK paths when appropriate.
  Keep generated files intentionally required by the selected toolchain; don't ignore by extension.
- [ ] Ignore local environment files, signing material, service-account private keys, provider tokens
  and private fixture/export data before creating them. Verify sensitive paths are actually untracked;
  .gitignore does not untrack existing files or erase history. Report exposure safely and use the
  authorized security response, not an automatic history rewrite or credential deletion.
- [ ] Version safe .env.example/config documentation with dummy values and variable descriptions.
  Distinguish public Firebase client configuration from server credentials; don't blanket-delete
  required generated public options. Never log token/private-key contents during checks.
- [ ] Commit application dependency locks and intended native package locks; exclude machine caches.
  Verify reproducible setup on selected hosts using PLATFORMS.md, not absolute local paths. Keep
  generated/native configuration ownership clear so agents don't hand-edit tool-managed internals.
- [ ] Review file sizes/types before adding media, test captures or design exports. Define repo asset
  limits with the owner; use the selected artifact/LFS strategy only when needed, accounting for
  collaborator/CI access and retention. Never move sensitive artifacts into public storage to save space.
- [ ] Stage explicit paths and inspect the actual staged diff, including newly added files. Keep
  unrelated edits out of task/version commits; release scripts follow RELEASES.md isolation rules.
  Check accidental deletions, permissions, symlinks, line endings, conflict markers and noisy churn.
- [ ] Keep links, setup commands and memory current; no private workstation paths, personal data,
  raw debug dumps or historical test claims presented as current facts. Use project-relative docs.
- [ ] If hooks/CI/secret scanning are selected, document source, scope, safe output and bypass policy.
  Verify they run; don't claim a settings entry or ignored directory proves protection. Don't bypass
  required checks merely to commit faster. Existing stricter repository policies remain binding.

## Evidence and adoption

Use safe metadata such as Git status, staged diff summaries, tracked-path checks, ignore diagnostics
and file sizes. Read content only as needed for the task and redact sensitive findings. Record real
problems and affected files, not entire credential-bearing configuration. Hygiene findings that expose
data/credentials or contaminate commits must be fixed or explicitly blocked before completion.

For adoption, propose targeted changes to existing ignore/attributes/lock conventions. Removing a
tracked artifact or migrating it to LFS changes repository contents/history and may require approval;
don't destroy existing work. Template maintenance is not permission to publish/push private files.
Use SECURITY_PRIVACY.md for exposure.
<!-- if:adopt -->
Use ADOPTION_AUDIT.md for phased migration.
<!-- /if -->
