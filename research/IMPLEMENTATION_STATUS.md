# Review fixes and test execution — 2026-11-17

Scope: implement the six-step plan approved in this conversation. No source Git repository exists,
so edits are in place; no commits/worktree created. Disposable runtime destinations are outside the
kit. No cloud deployment, store publishing or global installation occurred.

1. Complete: consistent contract-document review requirements; Apple package-manager selection;
   Windows native toolchain versus shell distinction.
2. Complete as specification: release lock ownership/recovery, cross-machine release authority,
   unique number reservations and source revalidation. Generated implementation is still untested.
3. Complete: package validator and six negative/positive regression cases, observed failing before
   implementation and passing afterward. Python 3 + Ruby YAML; optional required Claude validation.
4. Complete: tests/ACCEPTANCE.md with fixed prompts, expected assertions and evidence format.
5. Blocked: Flutter cannot write its existing SDK cache; Claude not authenticated; nested Codex
   app-server initialization denied. No generated application or release script was produced.
6. Evidence updated; Firebase, adoption and generated-release execution remain NOT RUN.

Ruling: retain this as an instruction/template kit; do not add untested reusable release scripts
or a hand-built demo and describe them as agent-generated acceptance evidence.
Superseded 2026-11-18 (0.2.0): the first field test produced a generated, independently reviewed
`build.sh` with a stubbed scenario suite. It now ships as the template's reference implementation
(`scripts/`), and the kit's unit tests run its suite. See
[the field test record](FIELD_TEST_2026-11-18_BOOTSTRAP.md). deploy.sh remains contract-only.
Ruling: keep version 0.1.0 and describe changes as Unreleased until runtime acceptance is complete.
Ruling: no attempt to bypass filesystem/authentication restrictions or silently relocate SDK state.
Cost: runtime and generated-release assurance remains incomplete until prerequisites are resolved.

Final independent review: no important findings in the requested scope. Reviewer independently
reran all six validator tests successfully. This review does not certify unexecuted runtime or
release behavior. The revalidation contract explicitly permits the script's own version edit and
captures a new post-commit baseline before build checks.
