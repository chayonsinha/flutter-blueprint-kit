# Flutter Blueprint

Bootstrap a new Flutter app, or adopt the blueprint into an existing one, with a setup interview
that scales the docs to the project; then plan, build and review changes against BLoC/Cubit layer
rules with a read-only architect.

## What you get

- **`flutter-project-bootstrap` skill:** setup interview, project docs and memory, tested reference
  code (Result, Failure, BaseRepository, provider setup, a layer-rules test), optional GitHub Actions
  CI and an Android/iOS release script, each written out and checked against its SHA-256.
- **`flutter-project-architecture` skill:** architecture plans and diff reviews for a blueprint project.
- **`flutter-blueprint-architect` agent:** read-only planning and review.
- **Commands:** `/flutter-blueprint:plan`, `:feature`, `:verify`, `:review` and `:upgrade`.

No MCP servers, hooks or background downloads. iOS and macOS targets use Swift Package Manager only.

## Use

In an empty folder, ask in plain words, for example "Start a new Flutter app here: a pantry tracker".
The bootstrap skill loads on its own and interviews you before generating anything.

Source, tests, changelog and field-test records:
[github.com/chayonsinha/flutter-blueprint-kit](https://github.com/chayonsinha/flutter-blueprint-kit).
License: [MIT](LICENSE).
