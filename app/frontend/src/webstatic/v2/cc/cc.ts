import { ccConsolePrompt, showGlobalPrompts } from './etc/consolePrompts'
import { closeCcOutputs, initCcInputListeners, switchCcOutputs } from './widget/ccio'
import { nightswitch } from './widget/nightswitch'
import { initSearchKeyListener } from './widget/searchbox'

window.addEventListener('DOMContentLoaded', () => {
  initCcInputListeners()
  initSearchKeyListener()
  showGlobalPrompts()
})

// export functions to 'globalThis' for other usage
window['ccConsolePrompt'] = ccConsolePrompt
window['closeCcOutputs'] = closeCcOutputs
window['switchCcOutputs'] = switchCcOutputs
window['nightswitch'] = nightswitch