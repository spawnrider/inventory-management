---
name: vue-saas-sidebar-redesign
description: "Use when asked to redesign, restyle, modernize or polish a Vue 3 app's UI into a SaaS-style dashboard: move a top navigation bar to a vertical left sidebar, add consistent spacing, design tokens, dark mode and a professional look. Triggers: 'sidebar layout', 'left nav', 'replace the top nav', 'make it look like a modern SaaS app', 'redesign the UI', 'clean up spacing and styling' in a Vue 3 / Vite project with vue-router. Not for non-Vue frameworks or for adding features or changing data flow."
---

# Vue 3 SaaS sidebar redesign

Restyle an existing Vue 3 app into a modern SaaS interface: fixed left sidebar, slim top bar, token-driven spacing and color, light and dark themes. This is a presentation-only change. Do not alter routes, API calls, props, emitted events or business logic, because the redesign must be safe to review as pure UI.

Depth lives in `references/tokens-and-shell.md` (token values, shell markup, breakpoints). Read it before step 3.

## Workflow

1. **Audit first.** Read the root `App.vue`, the router file, the global stylesheet, and two or three representative views. Record: the nav items and their routes, where the header and filters live, existing colors and fonts, any existing i18n or theme toggle, and any project rules (e.g. a CLAUDE.md design system or a rule that .vue files go to a specific subagent). Follow those rules; they override this skill's defaults. If the project defines a palette, keep it and map it onto the tokens instead of inventing new colors.
2. **Plan in one short message.** List the files you will touch and what changes in each. Ask the user only about real forks (brand color, whether to keep a top bar for search/profile, icon library). Prefer inline SVG icons over a new dependency unless the user wants one.
3. **Introduce design tokens.** Put CSS custom properties on `:root` in the global stylesheet: spacing (4px base scale), radii, shadows, type scale, and semantic colors (surface, border, text, text-muted, accent, success, warning, danger). Add a dark set under `:root[data-theme="dark"]` and under `@media (prefers-color-scheme: dark)` guarded by `:root:not([data-theme="light"])`. Replace hard-coded values in touched files with tokens. Do not use raw hex in components once tokens exist.
4. **Build the layout shell** in `App.vue` (or a new `AppLayout.vue` / `AppSidebar.vue` if the project's rules allow): a CSS Grid with a fixed-width sidebar column and a scrolling main column. The sidebar holds the brand block, the nav list as `router-link`s with an icon and label, and a footer area for profile/language/theme controls. Keep the existing `router-link` targets and active-state logic; style the active item with an accent background. Use `aria-current` and visible focus rings.
5. **Normalize page content.** In each view: one page header (title, optional description, actions on the right), content inside a max-width container with `--space-6` page padding, cards with the same radius, border and shadow, tables with consistent row height. Fix spacing with the scale only; no one-off margins.
6. **Responsive behavior.** Desktop (>= 1024px): full sidebar. Tablet (768-1023px): collapsed icon-only rail. Mobile (< 768px): sidebar hidden behind a top-bar menu button and opens as an overlay drawer with a backdrop, closes on route change and on Escape. Persist collapsed state in `localStorage` inside try/catch and render correctly without it.
7. **Verify in a real browser.** Start the dev server if it is not running, load every route at 1440px, 900px and 390px wide in light and dark, and take screenshots. Check: no horizontal page scroll, no overlapping elements, active nav item matches the route, focus order is sensible, console has no new errors, and every original page still loads its data. Fix and re-check before reporting.
8. **Report.** Summarize files changed, tokens added, anything intentionally left alone, and what you could not verify. Present the design as a proposal for the user to review.

## Rules of thumb

- Spacing comes from the scale (4, 8, 12, 16, 24, 32, 48). Vary by token, not by pixel.
- One accent color, used sparingly for the active nav item, primary buttons and links. Status colors only for status.
- Typography: one family, a 12/14/16/20/24 scale, weights 400/500/600. Body text 14px, line-height 1.5.
- Contrast: text on surfaces must meet WCAG AA in both themes. Check muted text in dark mode specifically.
- Use unique keys in `v-for` (an id or sku, never the index).
- No emojis in the UI unless the project already uses them.
- Keep component logic untouched. If a template must change, change only wrappers, classes and layout markup.
- Avoid adding a UI framework. Plain scoped CSS with tokens keeps the diff reviewable.

## Done criteria

Sidebar replaces the top nav on every route, all views use the same spacing and card language, light and dark both look intentional, mobile drawer works, screenshots at three widths were checked, and no functional behavior changed.
