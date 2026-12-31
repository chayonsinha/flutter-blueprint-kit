# Field test 3 — adoption into an existing app (2026-12-30)

The owner adopted kit 0.8.1 into their own live event app with Claude Code. This record was written the
next day from that repository's setup record, ADR, handoff and Git history, not by observing the session,
so it covers what the adoption left behind rather than how the interview went.

## Scope

- Existing iOS and Android app, already on BLoC/Cubit, Equatable, GoRouter, typed results, Firebase and SPM.
- Product tier. Docs and workflow only: the owner froze app code until after dated events in January 2027.
- Dart MCP and CI declined. The app's own architect agent kept, with the kit's PLAN and REVIEW modes added.

## Result

The adoption commits changed no app or backend code. The app's identity, release script, skills and
feature tracker were kept. The project's architect returned APPROVE (`reviewMode: independent`) after its
findings were fixed. The full test suite passed before the work and was not rerun on the docs branch.

## Findings

| # | Finding | Fix in 0.9.0 |
| --- | --- | --- |
| 3.1 | While fixing its own `build.sh`, the project found that Bash 3.2 passes 0 to an EXIT trap after an unset variable. The kit's reference script has the same kind of trap; a new scenario confirmed that it exits 0. No unset variable is known in the script, so this was a hidden risk | The script fails unless it reached its last line; scenario 27 |
| 3.2 | The audit guide asked for dated exceptions to the layer rules, but the test had nowhere to put them and its header forbade exemptions. The app's ADR lists 39 file entries by hand | `_datedExceptions`: one violation per entry, with ADR and date; stale entries fail |
| 3.3 | The layer test missed Firebase imports in presentation and logic, `data/services` in presentation, and folders named `bloc/` and `cubit/` | Rules added, each with a mutation check |
| 3.4 | At product tier the kit wants every core guide as a file. The app already had equivalents, so the project invented a table that maps kit guides to them and recorded a deviation | Guide map in PROJECT_SETUP.md, honored by the commands, skills and architect |

## Check of the fix

On 2026-12-31 the 0.9.0 layer test ran against a scratch copy of the app's `lib/`. It reported the same
files the ADR lists (30 presentation to data, 3 presentation to Firebase, 6 logic to Firebase), as 57
imports. With those 57 listed as dated exceptions it passed. The app itself was not changed.

## Not exercised

- Adoption phases that change code, including adding the layer rule test to the app.
- The CocoaPods to SPM migration (the app was already on SPM).
- Dart MCP commands, and prototype-tier ceremony (open since field test 2).
- Loading the project's skills and architect in Codex.
