---
description: Check a Flutter screen against its acceptance criteria and report evidence.
disable-model-invocation: true
argument-hint: "[screen and expected behavior]"
---

# Check a screen

Requested scope: $ARGUMENTS

Follow **Discovery and use** in
`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
Respect project settings. Use CLI or source evidence when MCP is unavailable.

Read-only. Confirm screen, viewport and acceptance criteria. If none were given, use the core UI rules
in `docs/DESIGN.md`, or the bundled template copy next to DART_MCP.md in an unadopted app. Follow the architecture skill's
Current app UI audit rules for adopted projects, including UI skill requirements. Inspect
the current subtree and runtime errors. Compare against available screenshots or rendered
evidence for spacing, overflow and clipping. Check semantics and loading, empty and error
states only where observable. Never drive the UI or change the viewport in this workflow.

Report each criterion as passed, failed or NOT RUN with evidence and source references.
A widget tree alone cannot verify visual appearance. Label source-only risks separately.
Suggest a focused widget or integration test for unverified behavior.
