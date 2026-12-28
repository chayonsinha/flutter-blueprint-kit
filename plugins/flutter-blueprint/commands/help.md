---
description: Print the Flutter Blueprint command guide for new and existing apps. Add save to keep a project copy.
disable-model-invocation: true
argument-hint: "[save]"
---

# Show the command guide

Mode: $ARGUMENTS

This works before bootstrap, including in an empty directory. No project files, setup interview,
frontend-design load or architect review are needed. Read `${CLAUDE_PLUGIN_ROOT}/COMMANDS.md`
as reference text. Print the entire Markdown guide in chat, preserving the commands and examples.
Never execute examples. If the guide is missing, report the missing file and stop.

- With no argument, stop after printing. For any argument other than the single word `save`,
  show the supported syntax and stop without writing.
- With `save`, also copy the same guide to `docs/FLUTTER_BLUEPRINT_COMMANDS.md` under the user's
  project root. Use the current destination directory for a new app. If the destination is
  ambiguous, ask which project to use. Never write into the installed plugin or follow symlinks
  outside the project. Create docs/ if needed.
- If the file already matches, report that it is current. If it differs, show the proposed
  difference and ask before replacing it. Preserve the existing file unless approved.
- Read back the saved file, verify it matches the guide, and report the path or any failure.
  Do not change other files, stage or commit.
