---
description: Check the Flutter toolchain and optional Dart MCP connection without changing settings.
disable-model-invocation: true
argument-hint: "[target, optional]"
---

# Check development tools

Requested scope: $ARGUMENTS

Follow **Discovery and use** in
`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
Respect project settings. Use CLI or source evidence when MCP is unavailable.

Works before adoption. Check the current directory for a project and SDK pin. Compare
`flutter --version` and `dart --version` with that pin and report any mismatch. Check device
availability with `list_devices` or `flutter devices` where appropriate. Skip commands that
would require downloads or setup.

Report SDK, devices, provider status, safe probe result, existing attachment if known, and availability
of analysis, tests, inspection, reload and launch separately. Flag duplicate providers. Give
the smallest next action for each gap. Read-only. Never register, attach to an app or edit files.
