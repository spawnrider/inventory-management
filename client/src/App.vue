<template>
  <div class="app">
    <div
      class="app-shell"
      :class="{ 'is-rail': isRail, 'is-mobile': isMobile, 'is-drawer-open': drawerOpen }"
    >
      <aside id="app-sidebar" class="sidebar">
        <div class="sidebar-brand">
          <span class="brand-mark" aria-hidden="true">{{ brandInitial }}</span>
          <div class="brand-text">
            <h1>{{ t('nav.companyName') }}</h1>
            <span class="subtitle">{{ t('nav.subtitle') }}</span>
          </div>
          <button
            v-if="isMobile"
            ref="closeButton"
            type="button"
            class="icon-button drawer-close"
            :aria-label="t('nav.closeMenu')"
            @click="closeDrawer"
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M6 6l12 12M18 6L6 18" />
            </svg>
          </button>
        </div>

        <nav class="sidebar-nav" :aria-label="t('nav.primary')">
          <router-link
            v-for="item in navItems"
            :key="item.to"
            :to="item.to"
            class="nav-item"
            :title="isRail ? itemLabel(item) : null"
            :aria-label="isRail ? itemLabel(item) : null"
          >
            <svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true">
              <path v-for="d in item.icon" :key="d" :d="d" />
            </svg>
            <span class="nav-label">{{ itemLabel(item) }}</span>
          </router-link>
        </nav>

        <div class="sidebar-footer">
          <LanguageSwitcher />
          <ProfileMenu
            @show-profile-details="showProfileDetails = true"
            @show-tasks="showTasks = true"
          />
          <button
            type="button"
            class="footer-button"
            :title="isRail ? themeLabel : null"
            :aria-label="themeLabel"
            @click="toggleTheme"
          >
            <svg v-if="isDark" viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="12" cy="12" r="4" />
              <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
            </svg>
            <svg v-else viewBox="0 0 24 24" aria-hidden="true">
              <path d="M21 12.8A9 9 0 1111.2 3a7 7 0 009.8 9.8z" />
            </svg>
            <span class="footer-label">{{ themeLabel }}</span>
          </button>
          <button
            v-if="!isMobile && !isTablet"
            type="button"
            class="footer-button"
            :title="isRail ? collapseLabel : null"
            :aria-label="collapseLabel"
            :aria-expanded="!collapsed"
            aria-controls="app-sidebar"
            @click="toggleCollapsed"
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path v-if="collapsed" d="M9 6l6 6-6 6" />
              <path v-else d="M15 6l-6 6 6 6" />
            </svg>
            <span class="footer-label">{{ collapseLabel }}</span>
          </button>
        </div>
      </aside>

      <div
        v-if="isMobile && drawerOpen"
        class="backdrop"
        aria-hidden="true"
        @click="closeDrawer"
      ></div>

      <div class="main">
        <header v-if="isMobile" class="topbar">
          <button
            ref="menuButton"
            type="button"
            class="icon-button"
            :aria-label="t('nav.openMenu')"
            :aria-expanded="drawerOpen"
            aria-controls="app-sidebar"
            @click="openDrawer"
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>
          <span class="topbar-title">{{ t('nav.companyName') }}</span>
        </header>
        <FilterBar />
        <main class="content">
          <router-view />
        </main>
      </div>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, computed, watch, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import { useTheme } from './composables/useTheme'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'

const COLLAPSED_KEY = 'app-sidebar-collapsed'

const readCollapsed = () => {
  try {
    return localStorage.getItem(COLLAPSED_KEY) === '1'
  } catch (err) {
    return false
  }
}

const navItems = [
  {
    to: '/',
    labelKey: 'nav.overview',
    icon: ['M4 4h6v6H4z', 'M14 4h6v6h-6z', 'M14 14h6v6h-6z', 'M4 14h6v6H4z']
  },
  {
    to: '/inventory',
    labelKey: 'nav.inventory',
    icon: ['M21 8l-9-5-9 5v8l9 5 9-5z', 'M3 8l9 5 9-5', 'M12 13v8']
  },
  {
    to: '/orders',
    labelKey: 'nav.orders',
    icon: ['M9 4h6a1 1 0 011 1v1H8V5a1 1 0 011-1z', 'M8 6H6a1 1 0 00-1 1v13a1 1 0 001 1h12a1 1 0 001-1V7a1 1 0 00-1-1h-2', 'M9 12h6', 'M9 16h4']
  },
  {
    to: '/spending',
    labelKey: 'nav.finance',
    icon: ['M3 7a2 2 0 012-2h13a1 1 0 011 1v2', 'M3 7v11a2 2 0 002 2h14a1 1 0 001-1V9a1 1 0 00-1-1H5a2 2 0 01-2-1z', 'M16 14h2']
  },
  {
    to: '/demand',
    labelKey: 'nav.demandForecast',
    icon: ['M3 17l6-6 4 4 8-8', 'M15 7h6v6']
  },
  {
    to: '/restocking',
    labelKey: 'nav.restocking',
    icon: ['M20 11a8 8 0 00-14.9-3', 'M4 4v4h4', 'M4 13a8 8 0 0014.9 3', 'M20 20v-4h-4']
  },
  {
    to: '/reports',
    label: 'Reports',
    icon: ['M6 3h8l4 4v14H6z', 'M14 3v4h4', 'M9 13h6', 'M9 17h6']
  }
]

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const { isDark, toggleTheme } = useTheme()
    const route = useRoute()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Shell state (presentation only)
    const collapsed = ref(readCollapsed())
    const drawerOpen = ref(false)
    const isMobile = ref(false)
    const isTablet = ref(false)
    const closeButton = ref(null)
    const menuButton = ref(null)

    const isRail = computed(() => !isMobile.value && (isTablet.value || collapsed.value))
    const brandInitial = computed(() => t('nav.companyName').charAt(0))
    const themeLabel = computed(() => (isDark.value ? t('nav.switchToLight') : t('nav.switchToDark')))
    const collapseLabel = computed(() => (collapsed.value ? t('nav.expandSidebar') : t('nav.collapseSidebar')))

    const itemLabel = (item) => (item.labelKey ? t(item.labelKey) : item.label)

    const toggleCollapsed = () => {
      collapsed.value = !collapsed.value
      try {
        localStorage.setItem(COLLAPSED_KEY, collapsed.value ? '1' : '0')
      } catch (err) {
        // Storage unavailable: state still applies for this session
      }
    }

    const openDrawer = () => {
      drawerOpen.value = true
      nextTick(() => closeButton.value && closeButton.value.focus())
    }

    const closeDrawer = (restoreFocus = true) => {
      if (!drawerOpen.value) return
      drawerOpen.value = false
      if (restoreFocus === true) {
        nextTick(() => menuButton.value && menuButton.value.focus())
      }
    }

    const onKeydown = (event) => {
      if (event.key === 'Escape' && drawerOpen.value) {
        closeDrawer()
      }
    }

    let mobileQuery = null
    let tabletQuery = null
    const onMobileChange = (event) => {
      isMobile.value = event.matches
      if (!event.matches) closeDrawer(false)
    }
    const onTabletChange = (event) => {
      isTablet.value = event.matches
    }

    watch(() => route.fullPath, () => closeDrawer(false))
    watch(drawerOpen, (open) => {
      document.body.style.overflow = open ? 'hidden' : ''
    })

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(() => {
      loadTasks()

      try {
        mobileQuery = window.matchMedia('(max-width: 767px)')
        tabletQuery = window.matchMedia('(min-width: 768px) and (max-width: 1023px)')
        isMobile.value = mobileQuery.matches
        isTablet.value = tabletQuery.matches
        mobileQuery.addEventListener('change', onMobileChange)
        tabletQuery.addEventListener('change', onTabletChange)
      } catch (err) {
        // matchMedia unavailable: render the desktop layout
      }
      window.addEventListener('keydown', onKeydown)
    })

    onBeforeUnmount(() => {
      if (mobileQuery) mobileQuery.removeEventListener('change', onMobileChange)
      if (tabletQuery) tabletQuery.removeEventListener('change', onTabletChange)
      window.removeEventListener('keydown', onKeydown)
      document.body.style.overflow = ''
    })

    return {
      t,
      navItems,
      itemLabel,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask,
      collapsed,
      drawerOpen,
      isMobile,
      isTablet,
      isRail,
      isDark,
      brandInitial,
      themeLabel,
      collapseLabel,
      closeButton,
      menuButton,
      toggleTheme,
      toggleCollapsed,
      openDrawer,
      closeDrawer
    }
  }
}
</script>

<style>
/* ------------------------------------------------------------------
   Design tokens
   Light values map the existing slate/blue palette. Dark values are
   declared twice: once for an explicit choice, once for the OS setting
   when no explicit light choice was made.
------------------------------------------------------------------- */
:root {
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-6: 24px;
  --space-8: 32px;
  --space-12: 48px;

  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 14px;

  --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  --text-xs: 12px;
  --text-sm: 14px;
  --text-md: 16px;
  --text-lg: 20px;
  --text-xl: 24px;
  --text-2xl: 32px;

  --sidebar-width: 248px;
  --sidebar-width-collapsed: 72px;
  --topbar-height: 56px;
  --content-max-width: 1440px;

  color-scheme: light;

  --bg: #f8fafc;
  --surface: #ffffff;
  --surface-muted: #f8fafc;
  --surface-hover: #f1f5f9;
  --border: #e2e8f0;
  --border-subtle: #f1f5f9;
  --border-strong: #cbd5e1;
  --text: #0f172a;
  --text-secondary: #334155;
  --text-muted: #64748b;
  --accent: #2563eb;
  --accent-strong: #1e40af;
  --accent-soft: #eff6ff;
  --accent-contrast: #ffffff;

  --success: #059669;
  --success-soft: #d1fae5;
  --success-text: #065f46;
  --warning: #ea580c;
  --warning-soft: #fed7aa;
  --warning-text: #92400e;
  --danger: #dc2626;
  --danger-soft: #fecaca;
  --danger-text: #991b1b;
  --danger-bg: #fef2f2;
  --info: #2563eb;
  --info-soft: #dbeafe;
  --info-text: #1e40af;
  --neutral-soft: #e0e7ff;
  --neutral-text: #3730a3;

  --overlay: rgb(15 23 42 / 0.5);
  --shadow-sm: 0 1px 2px rgb(15 23 42 / 0.06);
  --shadow-md: 0 4px 12px rgb(15 23 42 / 0.08);
  --shadow-lg: 0 10px 25px rgb(15 23 42 / 0.12);
}

:root[data-theme='dark'] {
  color-scheme: dark;

  --bg: #0b1220;
  --surface: #111a2e;
  --surface-muted: #0f1829;
  --surface-hover: #18233d;
  --border: #26324d;
  --border-subtle: #1c2740;
  --border-strong: #3b4a69;
  --text: #f1f5f9;
  --text-secondary: #cbd5e1;
  --text-muted: #94a3b8;
  --accent: #60a5fa;
  --accent-strong: #3b82f6;
  --accent-soft: #172a4d;
  --accent-contrast: #0b1220;

  --success: #34d399;
  --success-soft: rgb(16 185 129 / 0.18);
  --success-text: #6ee7b7;
  --warning: #fb923c;
  --warning-soft: rgb(249 115 22 / 0.18);
  --warning-text: #fdba74;
  --danger: #f87171;
  --danger-soft: rgb(239 68 68 / 0.18);
  --danger-text: #fca5a5;
  --danger-bg: rgb(239 68 68 / 0.12);
  --info: #60a5fa;
  --info-soft: rgb(59 130 246 / 0.2);
  --info-text: #93c5fd;
  --neutral-soft: rgb(99 102 241 / 0.2);
  --neutral-text: #a5b4fc;

  --overlay: rgb(0 0 0 / 0.6);
  --shadow-sm: 0 1px 2px rgb(0 0 0 / 0.4);
  --shadow-md: 0 4px 12px rgb(0 0 0 / 0.4);
  --shadow-lg: 0 10px 25px rgb(0 0 0 / 0.5);
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme='light']) {
    color-scheme: dark;

    --bg: #0b1220;
    --surface: #111a2e;
    --surface-muted: #0f1829;
    --surface-hover: #18233d;
    --border: #26324d;
    --border-subtle: #1c2740;
    --border-strong: #3b4a69;
    --text: #f1f5f9;
    --text-secondary: #cbd5e1;
    --text-muted: #94a3b8;
    --accent: #60a5fa;
    --accent-strong: #3b82f6;
    --accent-soft: #172a4d;
    --accent-contrast: #0b1220;

    --success: #34d399;
    --success-soft: rgb(16 185 129 / 0.18);
    --success-text: #6ee7b7;
    --warning: #fb923c;
    --warning-soft: rgb(249 115 22 / 0.18);
    --warning-text: #fdba74;
    --danger: #f87171;
    --danger-soft: rgb(239 68 68 / 0.18);
    --danger-text: #fca5a5;
    --danger-bg: rgb(239 68 68 / 0.12);
    --info: #60a5fa;
    --info-soft: rgb(59 130 246 / 0.2);
    --info-text: #93c5fd;
    --neutral-soft: rgb(99 102 241 / 0.2);
    --neutral-text: #a5b4fc;

    --overlay: rgb(0 0 0 / 0.6);
    --shadow-sm: 0 1px 2px rgb(0 0 0 / 0.4);
    --shadow-md: 0 4px 12px rgb(0 0 0 / 0.4);
    --shadow-lg: 0 10px 25px rgb(0 0 0 / 0.5);
  }
}

/* ------------------------------------------------------------------
   Base
------------------------------------------------------------------- */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-sans);
  background: var(--bg);
  color: var(--text-secondary);
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

input:not([type='checkbox']):not([type='radio']):not([type='range']),
select,
textarea {
  background-color: var(--surface);
  color: var(--text);
  font-family: inherit;
}

input::placeholder,
textarea::placeholder {
  color: var(--text-muted);
}

/* ------------------------------------------------------------------
   Shell
------------------------------------------------------------------- */
.app {
  min-height: 100vh;
}

.app-shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr);
  min-height: 100vh;
}

.app-shell.is-rail {
  grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr);
}

.app-shell.is-mobile {
  grid-template-columns: minmax(0, 1fr);
}

.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  z-index: 40;
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  padding: var(--space-4) var(--space-3);
  background: var(--surface);
  border-right: 1px solid var(--border);
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-1) var(--space-2);
  min-height: 40px;
}

.brand-mark {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-md);
  background: var(--accent);
  color: var(--accent-contrast);
  font-size: var(--text-md);
  font-weight: 600;
}

.brand-text {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.brand-text h1 {
  font-size: var(--text-md);
  font-weight: 600;
  color: var(--text);
  letter-spacing: -0.01em;
  line-height: 1.25;
}

.subtitle {
  font-size: var(--text-xs);
  color: var(--text-muted);
  line-height: 1.3;
}

.sidebar-nav {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  overflow-y: auto;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-2) var(--space-3);
  min-height: 40px;
  border-radius: var(--radius-md);
  color: var(--text-muted);
  font-size: var(--text-sm);
  font-weight: 500;
  text-decoration: none;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.nav-item:hover {
  background: var(--surface-hover);
  color: var(--text);
}

.nav-item.router-link-exact-active {
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 600;
}

.nav-icon,
.footer-button svg,
.icon-button svg {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.75;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding-top: var(--space-3);
  border-top: 1px solid var(--border);
}

.footer-button,
.icon-button {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  font-family: inherit;
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text-muted);
  background: transparent;
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.footer-button {
  width: 100%;
  min-height: 36px;
  padding: var(--space-2) var(--space-3);
}

.icon-button {
  justify-content: center;
  width: 40px;
  height: 40px;
  flex-shrink: 0;
}

.footer-button:hover,
.icon-button:hover {
  background: var(--surface-hover);
  color: var(--text);
}

.drawer-close {
  margin-left: auto;
}

/* Footer controls supplied by LanguageSwitcher and ProfileMenu */
.app-shell .sidebar .language-switcher,
.app-shell .sidebar .profile-menu {
  width: 100%;
}

.app-shell .sidebar .language-button,
.app-shell .sidebar .profile-button {
  width: 100%;
}

.app-shell .sidebar .profile-button .chevron,
.app-shell .sidebar .language-button .chevron {
  margin-left: auto;
}

/* Icon rail */
.app-shell.is-rail .sidebar {
  padding-left: var(--space-2);
  padding-right: var(--space-2);
}

.app-shell.is-rail .brand-text,
.app-shell.is-rail .nav-label,
.app-shell.is-rail .footer-label,
.app-shell.is-rail .sidebar .language-label,
.app-shell.is-rail .sidebar .profile-name,
.app-shell.is-rail .sidebar .chevron {
  display: none;
}

.app-shell.is-rail .sidebar-brand {
  justify-content: center;
  padding: var(--space-1) 0;
}

.app-shell.is-rail .nav-item,
.app-shell.is-rail .footer-button,
.app-shell.is-rail .sidebar .language-button,
.app-shell.is-rail .sidebar .profile-button {
  justify-content: center;
  padding-left: 0;
  padding-right: 0;
}

.main {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 30;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-height);
  padding: 0 var(--space-3);
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}

.topbar-title {
  font-size: var(--text-md);
  font-weight: 600;
  color: var(--text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.content {
  flex: 1;
  width: 100%;
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: var(--space-6);
}

.backdrop {
  position: fixed;
  inset: 0;
  z-index: 35;
  background: var(--overlay);
}

/* Mobile drawer */
.app-shell.is-mobile .sidebar {
  position: fixed;
  inset: 0 auto 0 0;
  width: min(var(--sidebar-width), 85vw);
  transform: translateX(-100%);
  visibility: hidden;
  box-shadow: var(--shadow-lg);
  transition: transform 0.2s ease, visibility 0s linear 0.2s;
}

.app-shell.is-mobile.is-drawer-open .sidebar {
  transform: none;
  visibility: visible;
  transition: transform 0.2s ease, visibility 0s;
}

.app-shell.is-mobile .content {
  padding: var(--space-4);
}

@media (prefers-reduced-motion: reduce) {
  .app-shell.is-mobile .sidebar,
  .app-shell.is-mobile.is-drawer-open .sidebar {
    transition: none;
  }
}

/* ------------------------------------------------------------------
   Shared page styles
------------------------------------------------------------------- */
.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: var(--text-xl);
  font-weight: 600;
  color: var(--text);
  margin-bottom: var(--space-1);
  letter-spacing: -0.02em;
}

.page-header p {
  color: var(--text-muted);
  font-size: var(--text-sm);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-4);
  margin-bottom: var(--space-6);
}

.stat-card {
  background: var(--surface);
  padding: var(--space-6);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.stat-card:hover {
  border-color: var(--border-strong);
  box-shadow: var(--shadow-md);
}

.stat-label {
  color: var(--text-muted);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: var(--space-2);
}

.stat-value {
  font-size: var(--text-2xl);
  font-weight: 600;
  color: var(--text);
  letter-spacing: -0.02em;
  line-height: 1.2;
}

.stat-card.warning .stat-value {
  color: var(--warning);
}

.stat-card.success .stat-value {
  color: var(--success);
}

.stat-card.danger .stat-value {
  color: var(--danger);
}

.stat-card.info .stat-value {
  color: var(--info);
}

.card {
  background: var(--surface);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
  margin-bottom: var(--space-6);
}

.card-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-3);
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-3);
  border-bottom: 1px solid var(--border);
}

.card-title {
  font-size: var(--text-md);
  font-weight: 600;
  color: var(--text);
  letter-spacing: -0.01em;
}

.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: var(--surface-muted);
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}

th {
  text-align: left;
  padding: var(--space-3) var(--space-4);
  font-weight: 600;
  color: var(--text-muted);
  font-size: var(--text-xs);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

td {
  padding: var(--space-3) var(--space-4);
  border-top: 1px solid var(--border-subtle);
  color: var(--text-secondary);
  font-size: var(--text-sm);
}

tbody tr {
  transition: background-color 0.15s ease;
}

tbody tr:hover {
  background: var(--surface-hover);
}

.badge {
  display: inline-block;
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.badge.success,
.badge.increasing {
  background: var(--success-soft);
  color: var(--success-text);
}

.badge.warning,
.badge.medium {
  background: var(--warning-soft);
  color: var(--warning-text);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--danger-soft);
  color: var(--danger-text);
}

.badge.info,
.badge.low {
  background: var(--info-soft);
  color: var(--info-text);
}

.badge.stable {
  background: var(--neutral-soft);
  color: var(--neutral-text);
}

.loading {
  text-align: center;
  padding: var(--space-12);
  color: var(--text-muted);
  font-size: var(--text-sm);
}

.error {
  background: var(--danger-bg);
  border: 1px solid var(--danger-soft);
  color: var(--danger-text);
  padding: var(--space-4);
  border-radius: var(--radius-md);
  margin: var(--space-4) 0;
  font-size: var(--text-sm);
}
</style>
