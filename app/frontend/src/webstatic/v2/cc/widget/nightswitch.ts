const docRoot = document.documentElement

const isDarkThemed = () => window.sessionStorage['theme'] === 'dark'

const nightswitch = (dark?: boolean) => (
  docRoot.dataset.theme = ((dark ?? !isDarkThemed()) ? 'dark' : 'light')
)

// save theme status to sessionStorage
const docRootThemeAttrWatcher = new MutationObserver(() => {
  window.sessionStorage['theme'] = docRoot.dataset.theme
})

const ccinitNightswitch = () => {
  docRootThemeAttrWatcher.observe(docRoot, {
    attributes: true,
    attributeFilter: ['data-theme'],
    childList: false,
    subtree: false,
  })
  
  const themePref = window.matchMedia('(prefers-color-scheme: dark)')
  themePref.addEventListener('change', e => nightswitch(e.matches))
  
  nightswitch(
    sessionStorage.getItem('theme') ? isDarkThemed() : themePref.matches
  )
}

export { nightswitch, ccinitNightswitch }
