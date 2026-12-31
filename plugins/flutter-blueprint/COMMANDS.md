# Flutter Blueprint command guide

Run these examples in your app folder with the full plugin loaded. Pick the column for your
assistant. Replace the example app name, screen or bug with your own.

## Start a new app or assess an existing one

| Goal | Claude Code | Codex |
| --- | --- | --- |
| Build from scratch | `/flutter-blueprint:flutter-project-bootstrap Create a Flutter task app for Android and iOS. Start with adding and completing tasks.` | `$flutter-blueprint:flutter-project-bootstrap Create a Flutter task app for Android and iOS. Start with adding and completing tasks.` |
| Assess an existing app | `/flutter-blueprint:flutter-project-bootstrap Audit this app for blueprint adoption. Report gaps and propose a phased plan. No edits.` | `$flutter-blueprint:flutter-project-bootstrap Audit this app for blueprint adoption. Report gaps and propose a phased plan. No edits.` |

For a new app, answer the setup interview. For an existing app, review the adoption plan and
approve the parts you want to merge. Use the workflows below once the project has adopted the
blueprint. You can open or save this guide at any time.

## Plan, build and fix

| Goal | Claude Code | Codex |
| --- | --- | --- |
| Plan without edits | `/flutter-blueprint:plan Add task search` | `$flutter-blueprint:flutter-project-architecture plan Add task search` |
| Build a feature | `/flutter-blueprint:feature Add task search` | `$flutter-blueprint:flutter-project-architecture feature Add task search` |
| Fix a bug | `/flutter-blueprint:feature Fix duplicate tasks after a double tap. Add a regression test.` | `$flutter-blueprint:flutter-project-architecture feature Fix duplicate tasks after a double tap. Add a regression test.` |

The feature workflow waits for plan approval, implements the change, runs checks, reviews the
diff and updates project records. For a fix, describe what happened and what you expected.

## Check development tools and a running app

Start with doctor. Dart MCP is optional. Run launches a debug app. The other four commands
are read-only and report gaps when live evidence is unavailable.

| Goal | Claude Code | Codex |
| --- | --- | --- |
| Check development tools | `/flutter-blueprint:doctor` | `$flutter-blueprint:flutter-project-architecture doctor` |
| Launch a debug app | `/flutter-blueprint:run on the Android emulator` | `$flutter-blueprint:flutter-project-architecture run on the Android emulator` |
| Inspect widgets | `/flutter-blueprint:inspect TaskList` | `$flutter-blueprint:flutter-project-architecture inspect TaskList` |
| Diagnose a failure | `/flutter-blueprint:debug Task list overflows in landscape` | `$flutter-blueprint:flutter-project-architecture debug Task list overflows in landscape` |
| Check a screen | `/flutter-blueprint:ui-check Task list at large text size` | `$flutter-blueprint:flutter-project-architecture ui-check Task list at large text size` |

## Audit, verify and maintain

| Goal | Claude Code | Codex |
| --- | --- | --- |
| Audit existing screens | `/flutter-blueprint:review Audit current app UI against the core UI rules. Recommendations only.` | `$flutter-blueprint:flutter-project-architecture review Audit current app UI against the core UI rules. Recommendations only.` |
| Review uncommitted changes | `/flutter-blueprint:review` | `$flutter-blueprint:flutter-project-architecture review` |
| Run checks and record results | `/flutter-blueprint:verify` | `$flutter-blueprint:flutter-project-architecture verify` |
| Plan a blueprint upgrade | `/flutter-blueprint:upgrade` | `$flutter-blueprint:flutter-project-architecture upgrade` |

A UI audit works with a clean working tree. It checks the twelve core UI rules in docs/DESIGN.md, from
hierarchy and consistency to screen sizes, feedback and copy, then suggests optional styling that
would help. Recommendations never change the app.
To act on a finding, name the specific change in a feature request, for example
`/flutter-blueprint:feature Fix task titles clipping at large text sizes` in Claude Code or
`$flutter-blueprint:flutter-project-architecture feature Fix task titles clipping at large text sizes` in Codex.

## Get this guide again

| Goal | Claude Code | Codex |
| --- | --- | --- |
| Print in chat | `/flutter-blueprint:help` | `$flutter-blueprint:flutter-project-architecture help` |
| Print and save | `/flutter-blueprint:help save` | `$flutter-blueprint:flutter-project-architecture help save` |

The saved copy lives at `docs/FLUTTER_BLUEPRINT_COMMANDS.md`. Run the save command again after
updating the plugin. It asks before replacing a different copy.
