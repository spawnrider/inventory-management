import { ref, computed } from 'vue'

const STORAGE_KEY = 'app-theme'

const readStored = () => {
  try {
    const value = localStorage.getItem(STORAGE_KEY)
    return value === 'light' || value === 'dark' ? value : null
  } catch (err) {
    return null
  }
}

const systemQuery = (() => {
  try {
    return window.matchMedia('(prefers-color-scheme: dark)')
  } catch (err) {
    return null
  }
})()

// null means "follow the operating system"
const preference = ref(readStored())
const systemDark = ref(systemQuery ? systemQuery.matches : false)

if (systemQuery && systemQuery.addEventListener) {
  systemQuery.addEventListener('change', (event) => {
    systemDark.value = event.matches
  })
}

const theme = computed(() => preference.value || (systemDark.value ? 'dark' : 'light'))

const applyTheme = () => {
  const root = document.documentElement
  if (preference.value) {
    root.setAttribute('data-theme', preference.value)
  } else {
    root.removeAttribute('data-theme')
  }
}

applyTheme()

export function useTheme() {
  const isDark = computed(() => theme.value === 'dark')

  const toggleTheme = () => {
    preference.value = isDark.value ? 'light' : 'dark'
    applyTheme()
    try {
      localStorage.setItem(STORAGE_KEY, preference.value)
    } catch (err) {
      // Storage unavailable: the choice still applies for this session
    }
  }

  return { theme, isDark, toggleTheme }
}
