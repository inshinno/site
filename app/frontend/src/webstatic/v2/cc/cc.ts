import { ccConsolePrompt } from './etc/consolePrompts'
import { closeCcOutputs, ccinitCcInputListeners, switchCcOutputs } from './widget/ccio'
import { nightswitch, ccinitNightswitch } from './widget/nightswitch'
import { ccinitGravityWidgetsWatcher } from './widget/gravity'
import { ccinitSearchKeyListener } from './widget/searchbox'

// set the light/dark theme as soon as possible, before the page renders
ccinitNightswitch()

window.addEventListener('DOMContentLoaded', () => {
  ccinitGravityWidgetsWatcher()
  ccinitCcInputListeners()
  ccinitSearchKeyListener()
})

// export functions to 'globalThis' for other usage
window['ccConsolePrompt'] = ccConsolePrompt
window['closeCcOutputs'] = closeCcOutputs
window['switchCcOutputs'] = switchCcOutputs
window['nightswitch'] = nightswitch