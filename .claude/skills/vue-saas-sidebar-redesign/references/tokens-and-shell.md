# Tokens and shell reference

## Token starter (adapt colors to the project palette)

```css
:root {
  --space-1: 4px;  --space-2: 8px;  --space-3: 12px; --space-4: 16px;
  --space-6: 24px; --space-8: 32px; --space-12: 48px;

  --radius-sm: 6px; --radius-md: 10px; --radius-lg: 14px;
  --shadow-sm: 0 1px 2px rgb(15 23 42 / 0.06);
  --shadow-md: 0 4px 12px rgb(15 23 42 / 0.08);

  --font-sans: Inter, system-ui, -apple-system, 'Segoe UI', sans-serif;
  --text-xs: 12px; --text-sm: 14px; --text-md: 16px; --text-lg: 20px; --text-xl: 24px;

  --sidebar-width: 248px;
  --sidebar-width-collapsed: 72px;
  --topbar-height: 56px;

  --bg: #f8fafc;
  --surface: #ffffff;
  --border: #e2e8f0;
  --text: #0f172a;
  --text-muted: #64748b;
  --accent: #2563eb;
  --accent-soft: #eff6ff;
  --success: #16a34a; --warning: #d97706; --danger: #dc2626;
}

:root[data-theme='dark'] {
  --bg: #0b1220; --surface: #111a2e; --border: #1f2a44;
  --text: #e5e7eb; --text-muted: #94a3b8;
  --accent: #60a5fa; --accent-soft: #14213d;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme='light']) {
    --bg: #0b1220; --surface: #111a2e; --border: #1f2a44;
    --text: #e5e7eb; --text-muted: #94a3b8;
    --accent: #60a5fa; --accent-soft: #14213d;
  }
}

body { background: var(--bg); color: var(--text); font-family: var(--font-sans); font-size: var(--text-sm); }
```

If the project already defines a palette (for example slate grays with green/blue/yellow/red status colors), map those values into these token names instead of the starter colors.

## Shell markup

```vue
<template>
  <div class="app-shell" :class="{ 'is-collapsed': collapsed, 'is-drawer-open': drawerOpen }">
    <aside class="sidebar" aria-label="Primary">
      <div class="sidebar-brand">...</div>
      <nav class="sidebar-nav">
        <router-link v-for="item in navItems" :key="item.to" :to="item.to" class="nav-item">
          <span class="nav-icon" aria-hidden="true"><!-- inline svg --></span>
          <span class="nav-label">{{ item.label }}</span>
        </router-link>
      </nav>
      <div class="sidebar-footer"><!-- profile, language, theme --></div>
    </aside>
    <div class="backdrop" @click="drawerOpen = false"></div>
    <div class="main">
      <header class="topbar"><!-- menu button (mobile), page actions --></header>
      <main class="content"><router-view /></main>
    </div>
  </div>
</template>
```

```css
.app-shell { display: grid; grid-template-columns: var(--sidebar-width) 1fr; min-height: 100vh; }
.app-shell.is-collapsed { grid-template-columns: var(--sidebar-width-collapsed) 1fr; }
.sidebar { position: sticky; top: 0; height: 100vh; background: var(--surface); border-right: 1px solid var(--border); display: flex; flex-direction: column; padding: var(--space-4) var(--space-3); }
.nav-item { display: flex; align-items: center; gap: var(--space-3); padding: var(--space-2) var(--space-3); border-radius: var(--radius-md); color: var(--text-muted); text-decoration: none; }
.nav-item:hover { background: var(--accent-soft); color: var(--text); }
.nav-item.router-link-exact-active { background: var(--accent-soft); color: var(--accent); font-weight: 600; }
.nav-item:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.main { min-width: 0; display: flex; flex-direction: column; }
.content { padding: var(--space-6); max-width: 1280px; width: 100%; margin: 0 auto; }

@media (max-width: 1023px) { .app-shell { grid-template-columns: var(--sidebar-width-collapsed) 1fr; } .nav-label { display: none; } }
@media (max-width: 767px) {
  .app-shell { grid-template-columns: 1fr; }
  .sidebar { position: fixed; inset: 0 auto 0 0; width: var(--sidebar-width); transform: translateX(-100%); transition: transform 0.2s ease; z-index: 40; }
  .nav-label { display: inline; }
  .is-drawer-open .sidebar { transform: none; }
}
```

Close the drawer in a `router.afterEach` hook and on the Escape key. Use `router-link-exact-active` for the root route and `router-link-active` for sections with child routes.

## Card and table conventions

- Card: `background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-lg); box-shadow: var(--shadow-sm); padding: var(--space-6);`
- Page header: title `--text-xl` weight 600, description `--text-sm` muted, `margin-bottom: var(--space-6)`.
- Table: header row `--text-xs` uppercase muted, cell padding `var(--space-3) var(--space-4)`, row separator `1px solid var(--border)`.
