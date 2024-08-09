// change the showing output on click

const filterHTMLElements = (i: ArrayLike<Element>) => (
  Array.from(i).flatMap(n => n instanceof HTMLElement ? [n] : [])
)

const afterTransition = (e: HTMLElement, callback: () => void) => {
  let transitionExists = false

  const [
    transitionStart,
    transitionEnd,
  ] = [
    () => {
      transitionExists = true
      e.removeEventListener('transitionstart', transitionStart)
    },
    () => {
      callback()
      e.removeEventListener('transitionend', transitionEnd)
      e.removeEventListener('transitioncancel', transitionEnd)
    }
  ]

  e.addEventListener('transitionstart', transitionStart)
  e.addEventListener('transitionend', transitionEnd)
  e.addEventListener('transitioncancel', transitionEnd)

  setTimeout(() => {
    if (!transitionExists) {
      e.removeEventListener('transitionstart', transitionStart)
      transitionEnd()
    }
  }, 200)
}

// fixme:
// The current implementation utilizes class and style to control visibility;
// future versions may require ccoutputs to be only elements that have a
// native visibility api, such as details, popover, or menu.

const showWithUnmask = (e: HTMLElement) => {
  if (!e.classList.contains('show')) {
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        e.classList.add('unmask')
      })
    })

    afterTransition(e, () => {
      e.classList.remove('gravity-transition')
    })

    e.classList.add('gravity-transition')
    e.classList.add('show')
  }
}

const hideWithMask = (e: HTMLElement) => {
  if (e.classList.contains('show')) {
    afterTransition(e, () => {
      e.classList.remove('unmask')
    })

    e.classList.remove('show')
  }
}

const switchCcOutputs = (ioName: string, inputName: string[]) => {
  // update inputs
  const cci = document.getElementsByClassName('cci')
  for (const e of filterHTMLElements(cci)) {
    if (e.dataset.ccio === ioName) {
      const eInputName = e.dataset.cci?.split(' ')

      if (eInputName?.some(n => inputName.includes(n))) {
        if (!e.classList.contains('show')) {
          e.classList.add('show')
        }
      } else {
        if (e.classList.contains('show')) {
          e.classList.remove('show')
        }
      }
    }
  }

  // update outputs
  const cco = document.getElementsByClassName('cco')
  for (const e of filterHTMLElements(cco)) {
    if (e.dataset.ccio === ioName) {
      const eInputName = e.dataset.cci?.split(' ')

      if (eInputName?.some(n => inputName.includes(n))) {
        showWithUnmask(e)
      } else {
        hideWithMask(e)
      }
    }
  }
}

const closeCcOutputs = (ignoredInputs?: string[]) => {
  const processed = ignoredInputs?.slice() ?? []

  const cci = document.getElementsByClassName('cci show close')
  for (const ce of filterHTMLElements(cci)) {
    const ioName = ce.dataset.ccio
    const inputName = ce.dataset.cci?.split(' ')

    if (ioName != null && inputName != null) {
      if (!processed.includes(ioName)) {
        switchCcOutputs(ioName, ['closed'])
        processed.push(ioName)
      }
    }
  }
}

const userSwitchOutputs = (e: MouseEvent) => {
  if (!(e.target instanceof HTMLElement)) {
    return
  }
  const t = e.target

  let processedIOName: string | undefined

  // show outputs for clicked input

  const isInput = t.classList.contains('cci')

  if (isInput) {
    const close = t.classList.contains('show') && t.classList.contains('close')

    if (!close) {
      const ioName = t.dataset.ccio
      const inputName = t.dataset.cci?.split(' ')

      if (ioName != null && inputName != null) {
        switchCcOutputs(ioName, inputName)
        processedIOName = ioName
      }
    }
  }

  // Finds all output elements corresponding to the position
  // where the click was made and ignores them.
  // Comment this out since the output elements don't need to be ignored either.

  // const clickingOutputs = (a: HTMLElement | null) => {
  //   if (a == null) return []

  //   if (a.classList.contains('cco') && a.dataset.ccio != null) {
  //     return [...clickingOutputs(a.parentElement), a.dataset.ccio]
  //   }

  //   return clickingOutputs(a.parentElement)
  // }

  // close outputs for inputs with 'close' class
  closeCcOutputs([processedIOName])
}

const escapeKeyListener = (e: KeyboardEvent) => {
  if (e.key === 'Escape') closeCcOutputs()
}

// const mouseoverListener = (e: MouseEvent) => {
//   if (!(e.target instanceof HTMLElement)) {
//     return
//   }
//   const t = e.target

//   const isInput = t.classList.contains('cci')
//   if (!isInput) return

//   const show = t.classList.contains('show')
//   if (show) return

//   const ioName = t.dataset.ccio
//   const inputName = t.dataset.cci?.split(' ')
//   if (ioName == null || inputName == null) return

//   const close = document.querySelector(`.cci.close.show[data-ccio="${ioName}"]`)
//   if (close == null) return

//   switchCcOutputs(ioName, inputName)
// }

const ccinitCcInputListeners = () => {
  document.addEventListener('click', userSwitchOutputs)
  document.addEventListener('keyup', escapeKeyListener)
  // document.addEventListener('mouseover', mouseoverListener)
}

export { switchCcOutputs, closeCcOutputs, ccinitCcInputListeners }
