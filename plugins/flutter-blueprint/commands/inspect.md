---
description: Inspect a live Flutter widget tree without changing the app.
disable-model-invocation: true
argument-hint: "[screen or widget]"
---

# Inspect widgets

Requested scope: $ARGUMENTS

Follow **Discovery and use** in
`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
Respect project settings. Use CLI or source evidence when MCP is unavailable.

Read-only. Confirm the target Flutter project and match the running app. Use `widget_inspector`
to locate the requested subtree and map relevant widgets to source locations. Report the
observed hierarchy, constraints if exposed and relevant state boundaries. If a screen is absent,
report what is visible and ask the user to navigate if needed. With source alone label the
result static and live inspection NOT RUN. Never infer pixel accuracy from a tree.
