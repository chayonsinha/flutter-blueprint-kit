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

## Optional design principles

Use these six prompts with frontend-design when planning, building or reviewing UI. Start with
the screen's primary task and the app's approved identity. Reuse established choices. When a
proposal changes the design language, show where it helps and ask the user which changes to
adopt, adapt or skip. Keep the existing style while undecided. Record confirmed project-wide
choices here and express them through shared theme tokens. Skipping a principle is never a
review failure. Accessibility and performance requirements still apply.

| Principle | What to look for | Flutter approach when useful |
| --- | --- | --- |
| Visual hierarchy | Can users quickly find the main content and primary action? | Group related items with whitespace and give secondary actions less emphasis. Keep reading and focus order logical. |
| 8-point grid | Do gaps and insets follow a predictable rhythm? | Use shared spacing tokens such as 8, 16, 24 and 32 logical pixels. Allow 4 for tight pairs and preserve touch targets. |
| Type scale | Are titles, body text and labels distinct and consistent across screens? | Map roles to TextTheme styles and check wrapping at large text sizes. |
| Full-bleed hero | Would edge-to-edge imagery help introduce the content without pushing the main task out of reach? | Extend the image to the edges, keep controls in SafeArea and check cropping and text contrast at different widths. |
| Layered glass | Does seeing content behind an overlay help users keep their place? | Clip BackdropFilter to the panel, check contrast over changing backgrounds and use an opaque surface if readability or frame timing suffers. |
| Ambient light | Would subtle illumination reinforce a focal point? | Use a restrained theme-based radial gradient behind it. Check both light and dark themes and keep state cues independent of color. |

## Current app UI audit

When asked to audit existing UI, work read-only even with a clean Git tree. Follow
[UI_SKILL_SETUP.md](UI_SKILL_SETUP.md). Inspect the requested screens, shared theme and
components. For an app-wide request, sample representative journeys and state which screens,
states and sizes were covered. Distinguish rendered observations from code inferences and
identify unverified behavior when screenshots, devices or performance measurements are missing.

For each of the six principles, report **already works**, **opportunity**, **skip** or
**unverified** with a screen or component reference and a reason. For example, skip a
full-bleed hero on a transaction list if it would hide recent activity. Prioritize opportunities
by user benefit, suggest a concrete change and explain how to verify it. Separate optional
suggestions from confirmed accessibility or design contract violations. Leave implementation
to a follow-up request.
