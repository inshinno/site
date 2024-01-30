const docRoot = document.documentElement

const gravityUserWidgetClasses = [
  ['menu', 'cco', 'show']
]

const motionListener = (e: DeviceMotionEvent) => {
  const { x: ax, y: ay, z: az } = e.accelerationIncludingGravity
  const sumForce = Math.sqrt(x ** 2 + y ** 2 + z ** 2)

  [['x', ax], ['y', ay]]
    .map(([name, value]) => [name, value / sumForce])
    .forEach(([name, value]) => docRoot.style.setProperty(`--gravity-${name}`, value))
}
let gravityAssignerStarted: boolean = false

const startOrStopGravityAssigner = (toStart: boolean) => {
  if (start === gravityAssignerStarted) {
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

const isUserWidget = (className?: string) => {
  const classList = className?.split(' ') ?? []
  return gravityUserWidgetClasses.some(item => item.every(c => classList.includes(c)))
}
const userWidgetSelector = gravityUserWidgetClasses.map(n => `.${n}`.join('')).join(',')

const docUserWidgetWatcher = new MutationObserver((mutations) => {
  const mightChanged = mutations.some(m => (
    n.type === 'attributes' ? (
      isUserWidget(m.oldValue) !== isUserWidget(m.target.className)
    ) : (
      Array.from(m.addedNodes).some(n => isUserWidget(n.className)) ||
      Array.from(m.removedNodes).some(n => isUserWidget(n.className))
    )
  ))

  if (mightChanged) {
    startOrStopGravityAssigner(document.querySelector(userWidgetSelector) != null)
  }
}))

docUserWidgetWatcher.observe(docRoot, {
  attributes: true,
  attributeFilter: ['class'],
  childList: true,
  subtree: true,
  attributeOldValue: true
})
