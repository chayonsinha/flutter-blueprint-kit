# Accessibility verification

Accessibility is part of UI correctness. Ask about audience-specific needs and selected platform/input
targets; don't require the user to opt in to basic semantics, readable text and operable controls.
Use frontend-design inside these requirements, never instead of them. A plugin scan alone proves
neither accessibility nor compliance with a named standard. The core UI rules in [DESIGN.md](DESIGN.md)
set the contrast and target sizes to design for; this guide verifies them.

## UI acceptance checks

- Meaningful labels/roles/states for controls and images; decorative art excluded from redundant
  announcements. Loading/error/success feedback must be perceivable without depending on color.
- Logical reading/focus order; keyboard operation and visible focus on selected desktop/web targets.
  Dialog focus/return behavior, escape/back handling and no keyboard traps.
- Text scaling and long content without clipped primary actions or disabled scaling. Contrast in
  supported themes and target sizes appropriate to the chosen platform guidance.
- Touch, mouse and keyboard alternatives for gesture-only actions. Destructive actions and validation
  errors are understandable and associated with relevant controls.
- Reduced-motion behavior, pause/stop alternatives for auto-advancing or animated content, and no
  critical state communicated only through animation. Respect screen-reader navigation needs.
- Selected-platform screen-reader tests for main workflows, including forms, errors, overlays and
  changed routes. Include RTL when selected and offline/loading states where relevant.

Use Flutter semantics/widget accessibility tests where applicable, such as `meetsGuideline` with
`textContrastGuideline`, `labeledTapTargetGuideline`, `androidTapTargetGuideline` and
`iOSTapTargetGuideline`, plus manual assistive-technology
checks on actual selected targets. Record tested devices, settings, flows and failures; a web test
does not prove native VoiceOver/TalkBack behavior. Ask about standards/targets if formal conformance
is required and verify their current criteria before claiming it.

Store findings with feature/session evidence, fix user-blocking issues, and leave untested platforms
visibly unverified. Add regression tests for behavior that can be meaningfully automated.
