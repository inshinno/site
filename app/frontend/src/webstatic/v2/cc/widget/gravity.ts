const docRoot = document.documentElement

const gravityUserWidgetClasses = [
  ['menu', 'cco', 'show'],
  ['menu', 'cco', 'unmask']
]

const motionListener = (e: DeviceMotionEvent) => {
  const { x: ax, y: ay, z: az } = e.accelerationIncludingGravity
  const sumForce = Math.sqrt(ax ** 2 + ay ** 2 + az ** 2) || Infinity;

  Object.entries({ x: ax, y: -ay })
    .map(([name, value]) => [name, (value / sumForce).toString()])
    .forEach(([name, value]) => docRoot.style.setProperty(`--gravity-${name}`, value))
}
let gravityAssignerStarted: boolean = false

const startOrStopGravityAssigner = (toStart: boolean) => {
  if (toStart === gravityAssignerStarted) {
    return
  }
  gravityAssignerStarted = toStart

  if (toStart) {
    window.addEventListener('devicemotion', motionListener)
  } else {
    window.removeEventListener('devicemotion', motionListener)
  
    for (const name of ['x', 'y']) {
      docRoot.style.removeProperty(`--gravity-${name}`)
    }
    if (docRoot.getAttribute('style') === '') {
      docRoot.removeAttribute('style')
    }
  }
}

// activate gravityAssigner only if the document contains gravityUserWidgets

const isUserWidgetClass = (className?: string) => {
  const classList = className?.split(' ') ?? []
  return gravityUserWidgetClasses.some(item => item.every(c => classList.includes(c)))
}
const isUserWidget = (e?: Node) => (
  e instanceof HTMLElement && isUserWidgetClass(e.className)
)
const userWidgetSelector = (
  gravityUserWidgetClasses.map(n => n.map(c => `.${c}`).join('')).join(',')
)

const gravityWidgetsWatcher = new MutationObserver((mutations) => {
  const mightChanged = mutations.some(m => (
    m.type === 'attributes' ? (
      isUserWidgetClass(m.oldValue) !== isUserWidget(m.target)
    ) : (
      Array.from(m.addedNodes).some(n => isUserWidget(n)) ||
      Array.from(m.removedNodes).some(n => isUserWidget(n))
    )
  ))

  if (mightChanged) {
    startOrStopGravityAssigner(document.querySelector(userWidgetSelector) != null)
  }
})

const ccinitGravityWidgetsWatcher = () => {
  startOrStopGravityAssigner(document.querySelector(userWidgetSelector) != null)

  gravityWidgetsWatcher.observe(docRoot, {
    attributes: true,
    attributeFilter: ['class'],
    childList: true,
    subtree: true,
    attributeOldValue: true
  })
}

export { ccinitGravityWidgetsWatcher }
