---
description: Diagnose a Flutter failure and propose a regression test without edits.
disable-model-invocation: true
argument-hint: "[symptom or reproduction steps]"
---

# Diagnose a failure

Requested scope: $ARGUMENTS

Follow **Discovery and use** in
`${CLAUDE_PLUGIN_ROOT}/skills/flutter-project-bootstrap/assets/project-template/docs/DART_MCP.md`.
Respect project settings. Use CLI or source evidence when MCP is unavailable.

Read-only. Identify the expected result, actual behavior and failing screen. Inspect relevant
source and available stack traces. On a matched app read `get_runtime_errors` without clearing
history. Correlate the first relevant application frame with `lsp`, `analyze_files` and widget
evidence where available. Separate stale errors and hypotheses from confirmed causes.

Report reproduction evidence, file and line, likely cause, proposed fix and a regression test.
If live evidence is missing, say what would confirm the diagnosis. Use the feature workflow
for an approved fix in a Blueprint project.
