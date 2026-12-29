---
description: Launch the requested Flutter debug target and check its connection.
disable-model-invocation: true
argument-hint: "[device, flavor and entry point]"
---

# Launch a debug app

Requested scope: $ARGUMENTS

Follow **Discovery and use** in
`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
Respect project settings. Use CLI or source evidence when MCP is unavailable.

Confirm a Flutter app root, pinned SDK, project launch instructions and safe debug environment.
List devices with `list_devices` or `flutter devices`. Resolve the requested device, flavor and
entry point from the project. Ask if ambiguous. Never guess production settings or echo secrets.
Reuse a matching running instance when appropriate. Avoid duplicate launches.

Use `launch_app` if it supports the exact arguments. Otherwise use the pinned
`flutter run --debug --print-dtd -d <device>` with applicable flavor and target flags in a
managed session. Keep service addresses private. Confirm startup from process output or
`get_app_logs` for a server-launched process. Check DTD and the matching app separately.
If MCP is disabled, launch via CLI without requesting a DTD URI and report attachment NOT RUN.
Report launch status, device, attachment, failures and how to stop the process. Leave a successful
app running for the user. Clean up only failed processes you started. No source edits.
