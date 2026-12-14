# Project design system

Status: interview required. Choose this app's identity; no source application's theme is inherited.

Record approved visual references, typography/assets/licenses, ColorScheme, light/dark/high-contrast
requirements, semantic ThemeExtensions, spacing/radius/type scale, breakpoints, content widths,
component styles, icon system, motion durations/curves and reduced-motion behavior.

Use theme/app_theme.dart and focused theme files as the source of UI tokens. Pick one radius and
spacing system. Local fonts/assets are optional project decisions, not copied brand requirements.
Shared widget styles belong in component themes or reusable widgets, not repeated inline literals.

Layout decisions use available constraints through LayoutBuilder and centralized responsive helpers.
Test compact, medium and expanded layouts for selected platforms; include text scaling, keyboard
focus, accessible labels, non-color state indicators and reduced motion. Support touch/mouse/keyboard
as appropriate. Feature pages own local widgets; genuinely shared components live in shared widgets.

Frontend-design is required before UI planning, coding and review. Follow
[UI_SKILL_SETUP.md](UI_SKILL_SETUP.md) to check and load it for the active runtime, asking the user before any install.
This document and theme tokens govern approved identity; translate skill guidance into Flutter.
If installation is blocked, continue non-UI work and report the exact installation action needed.
Use [ACCESSIBILITY.md](ACCESSIBILITY.md) for UI acceptance and [LOCALIZATION.md](LOCALIZATION.md)
for selected regional/RTL behavior. Validate material UI changes against agreed
[performance budgets](PERFORMANCE_COST.md); visual polish does not waive these requirements.
