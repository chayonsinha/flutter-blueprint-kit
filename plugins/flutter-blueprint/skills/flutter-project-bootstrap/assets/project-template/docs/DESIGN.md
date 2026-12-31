# Project design system

Everything that decides how the app looks and behaves on screen starts here:

| Question | Where |
| --- | --- |
| What does this app look like? | [Design decisions](#design-decisions) |
| What must every screen do well? | [Core UI rules](#core-ui-rules) |
| Which styling choices are open? | [Optional styling](#optional-styling) |
| How is a screen planned, built and reviewed? | [Screen brief](#screen-brief), [Review](#review) |
| How are existing screens assessed? | [Current app UI audit](#current-app-ui-audit) |
| How is accessibility tested? | [ACCESSIBILITY.md](ACCESSIBILITY.md) |
| Languages, RTL and long text | [LOCALIZATION.md](LOCALIZATION.md) |
| Frame timing and image budgets | [PERFORMANCE_COST.md](PERFORMANCE_COST.md) |
| Loading the frontend-design skill | [UI_SKILL_SETUP.md](UI_SKILL_SETUP.md) |

Order of authority: accessibility and safety, then the approved decisions below, the core rules,
frontend-design guidance and last optional styling. Translate web or CSS advice into Flutter widgets.

## Design decisions

Status: interview required. Choose this app's identity; no source application's theme is inherited.
Record each approved choice with its date. Keep the existing style while a choice is undecided.

| Decision | Choice |
| --- | --- |
| Visual references, brand, imagery and icon system | UNRESOLVED |
| Color roles; light, dark and high-contrast themes | UNRESOLVED |
| Typefaces, licenses and type scale | UNRESOLVED |
| Spacing scale, one radius system, elevation | UNRESOLVED |
| Breakpoints, content widths and navigation at each size | UNRESOLVED |
| Button, field, card, dialog and message styles | UNRESOLVED |
| Voice and wording for buttons, errors and empty states | UNRESOLVED |
| Motion durations, curves and reduced-motion behavior | UNRESOLVED |
| Optional styling adopted, adapted or skipped | UNRESOLVED |

`theme/app_theme.dart` and focused theme files are the source of UI tokens. Use `ColorScheme` and
`TextTheme` roles, and semantic `ThemeExtension`s for the rest. Shared styles belong in component themes
or reusable widgets, not repeated inline literals. Feature pages own local widgets; shared components
live in shared widgets.

## Core UI rules

Apply these to every new or changed screen. They say what a screen must achieve, not how it should be
styled, so they fit any visual identity. A rule that doesn't apply to a screen needs a short reason.

| # | Rule | Check | In Flutter |
| --- | --- | --- | --- |
| 1 | **Hierarchy** | What users care about most is seen first. Each screen or section has one primary action. Title, body and label are easy to tell apart. | Use `TextTheme` roles, spacing and one filled button; give secondary actions outlined or text buttons. |
| 2 | **Progressive disclosure** | Show what the current step needs and keep the rest one clear tap away. Never hide required information, costs or consequences. Multi-step flows show where the user is and what remains, and going back keeps entries. | Use steps with progress, expandable sections or a detail page. Keep the flow's draft in its BLoC/Cubit. |
| 3 | **Consistency** | The same thing looks, reads and behaves the same everywhere. A deviation has a reason. | Reuse theme tokens and shared widgets. Extend an existing component before adding a similar one. |
| 4 | **Contrast and emphasis** | Strong contrast is saved for what matters. Destructive actions use the error role and name the action, are easy to tell from the safe choice, and offer undo or confirmation. | Use `ColorScheme` role pairs such as `error`/`onError`. Pair color with text or an icon. |
| 5 | **Accessibility** | Text contrast is at least 4.5:1, or 3:1 for large text and meaningful controls or icons. Everything has a label, a logical focus order and works at large text sizes. | Targets are at least 48×48 dp on Android and 44×44 pt on iOS; WCAG 2.2's 24×24 CSS px is only the web minimum. Test per [ACCESSIBILITY.md](ACCESSIBILITY.md). |
| 6 | **Proximity** | Related items sit together and unrelated ones apart. A destructive or exit action isn't next to a frequent one. | Use smaller gaps inside a group than between groups. Prefer whitespace to extra dividers and boxes. |
| 7 | **Alignment and spacing** | Content shares the same edges, and gaps follow one scale. Nothing is cramped on one side and empty on the other. | Use spacing tokens and shared page insets, with directional padding for RTL. Let content set the size; avoid fixed heights around text. |
| 8 | **Every screen size** | The main task works on the smallest supported window. More space adds useful detail instead of stretching. | Decide from `LayoutBuilder` constraints and shared breakpoints, not device names. Limit reading width. Respect `SafeArea`, the keyboard and rotation. |
| 9 | **Feedback and states** | Every action responds at once, then shows progress and its result. Loading, empty, error and offline states are designed. Errors say what happened and what to do next, and keep the user's input. | Expose states from the BLoC/Cubit. Disable or guard repeat submissions. Announce important changes to screen readers. |
| 10 | **Familiar patterns** | Navigation, search, forms and gestures work as people expect on that platform. An unusual pattern earns its learning cost. | Start with Material or Cupertino components and the platform's back behavior. Give a hidden gesture a visible alternative. |
| 11 | **Clear copy** | Buttons start with a verb and name the result: "Create account", not "Submit". Labels are short. Hints appear before the mistake, not only after it. | Keep field labels visible while typing. Externalize text when localization is selected. |
| 12 | **Shortcuts** | Frequent tasks take few steps. Experts get a faster route without hiding the normal one. | Use sensible defaults, recent items and autofill; on desktop and web add `Shortcuts`/`Actions` for repeated commands. |

## Optional styling

These are style choices. Offer one only when it helps the screen's task, show the user where, and ask
whether to adopt, adapt or skip it. The work dashboard (`dart tool/work.dart board`) shows all five in use. Skipping is never a review finding. Record app-wide choices above.

| Option | When it helps | Flutter approach |
| --- | --- | --- |
| **8-point grid** | The app has no spacing scale yet. | Tokens such as 8, 16, 24 and 32 logical pixels, with 4 for tight pairs. |
| **60-30-10 color** | Screens lack a focal point or use too many strong colors. | About 60% surface, 30% secondary surfaces and 10% accent. A starting balance, not a measurement. |
| **Full-bleed hero** | Edge-to-edge imagery introduces the content without pushing the main task out of reach. | Extend the image to the edges, keep controls in `SafeArea`, and check cropping and text contrast at each width. |
| **Layered glass** | Seeing content behind an overlay helps users keep their place. | Clip `BackdropFilter` to the panel. Use an opaque surface if contrast or frame timing suffers. |
| **Ambient light** | Subtle illumination reinforces a focal point. | A restrained theme-based radial gradient, checked in light and dark themes. |

## Screen brief

Load frontend-design, then write this before code for each new screen or material UI change. A small
change needs only the lines it affects.

```text
Screen and user: <who is here and what they came to do>
Primary action: <the one thing to make easiest>
Order: <what is seen first, second, and what is disclosed later and how>
States: <loading, empty, error, offline, success, and what each says>
Sizes and input: <smallest window, larger layouts, keyboard/mouse if selected>
Reuse: <existing screens, tokens and widgets followed; any deviation and why>
Copy: <title, button labels, errors>
Rules at risk: <core rules that need care or don't apply, with a reason>
```

## Review

Review the rendered screen where possible, or say the check came from source only. For each core rule
that the change touches:

- **Blocking or Should fix:** users can't finish, misread something important, lose input or keyboard focus, trigger
  a destructive action by accident, or can't use the screen with selected accessibility needs; or the
  change breaks a recorded design decision or lacks a required state.
- **Nit:** the screen works but could be clearer. Taste alone is not a finding.

Existing screens outside the change belong in an audit, not in this review. Widget tests can check
states, overflow at the smallest size and large text, and accessibility guidelines. They can't show that
people understand the screen: suggest trying main flows with a few real users, ideally from an early
prototype, and record it as NOT RUN until it happens. Visual polish never waives accessibility or
[performance budgets](PERFORMANCE_COST.md).

## Current app UI audit

When asked to audit existing UI, work read-only even with a clean Git tree. Follow
[UI_SKILL_SETUP.md](UI_SKILL_SETUP.md). Inspect the requested screens, shared theme and
components. For an app-wide request, sample representative journeys and state which screens,
states and sizes were covered. Distinguish rendered observations from code inferences and
identify unverified behavior when screenshots, devices or performance measurements are missing.

For each core rule, report **already works**, **needs work**, **not applicable** or **unverified** with a
screen or component reference and a reason. Then list only the optional styling that would help this
app, as **opportunity**, and respect styles the user excluded. Order findings by user benefit, suggest a
concrete change and explain how to verify it. Separate accessibility and design-decision violations from
suggestions. Leave implementation to a follow-up request.
