const isdarkthemed = () => window.sessionStorage['theme'] === 'dark'

const nightswitch = (dark = !isdarkthemed()) => {
  document.documentElement.dataset.theme = (dark ? 'dark' : 'light')
}

// save theme status to sessionStorage
(new MutationObserver(
  () => { window.sessionStorage['theme'] = document.documentElement.dataset.theme }
)).observe(
  document.documentElement,
  {
    attributes: true,
    attributeFilter: ['data-theme'],
    childList: false,
    subtree: false,
  }
)

const themePref = window.matchMedia('(prefers-color-scheme: dark)')
themePref.addEventListener('change', e => nightswitch(e.matches))

nightswitch(
  sessionStorage.getItem('theme') ? isdarkthemed() : themePref.matches
)

export { nightswitch }