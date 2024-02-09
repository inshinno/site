import { activateMermaid } from '../article-libs/mermaid/activate'
import { activatePrismjs } from '../article-libs/prism/activate'
import { activateKatex } from '../article-libs/katex/activate'

const putHeaderAnchors = () => {
  const headersSelector = 'article.typeset>:is(h1,h2,h3,h4)[id]'
  const headers = document.querySelectorAll(headersSelector)

  for (const header of Array.from(headers)) {
    header.insertAdjacentHTML(
      'afterbegin',
      `<a class='header-anchor' href='#${header.id}'># </a>`
    )
  }
}

const initScrollListener = () => {
  let tickTask = undefined
  let index = -1

  const h: Array<[HTMLAnchorElement, HTMLHeadingElement]> = (
    Array
      .from(document.querySelectorAll('main>#toc a:not([href="#"])'))
      .flatMap(ae => {
        const a = ae as HTMLAnchorElement

        const id = /#(.*)$/.exec(a.href)?.[1]
        if (id == null) return []

        const h = document.getElementById(id) as HTMLHeadingElement
        if (h == null) return []

        return [[a, h]]
      })
  )

  const tocFollowScroll = (li: HTMLAnchorElement) => {
    const ol = li.offsetParent
    const scrollTop = (
      li.offsetTop < ol.scrollTop ? li.offsetTop :
      li.offsetTop + li.offsetHeight > ol.scrollTop + ol.clientHeight ? li.offsetTop + li.offsetHeight - ol.clientHeight :
      undefined
    )

    if (scrollTop != null) {
      ol.scrollTo({ top: scrollTop, behavior: 'smooth' })
    }
  }

  const check = () => {
    const clientRectAbove = (i: number) => (
      h[i][1].getBoundingClientRect().top < window.innerHeight / 2
    )

    const binarySearch = () => {
      let low = 0
      let high = h.length - 1
      while (low <= high) {
        const mid = Math.floor((low + high) / 2)
        if (clientRectAbove(mid)) {
          low = mid + 1
        } else {
          high = mid - 1
        }
      }
      return high // -1 if not found
    }

    const newIndex = binarySearch()

    if (index !== newIndex) {
      if (index !== -1) {
        const li = h[index][0]
        li.classList.remove('active')

        if (li.getAttribute('class') === '') {
          li.removeAttribute('class')
        }
      }

      index = newIndex

      if (index !== -1) {
        const li = h[index][0]
        li.classList.add('active')

        tocFollowScroll(li)
      }
    }
  }

  const scrollListener: EventListener = () => {
    if (tickTask == null) {
      tickTask = window.requestAnimationFrame(() => {
        check()
        tickTask = undefined
      })
    }
  }

  if (h.length >= 0) {
    check()
    document.addEventListener('scroll', scrollListener)
  }
}

const prepIOs = () => {
  const ioElements = document.getElementsByClassName('io')
  const ioNames = {} as Record<string, string[]> // {ioName: [inputsName]}

  for (const io of Array.from(ioElements)) {
    let ioName = io.getAttribute('name')
    if (ioName == null || ioName === '') ioName = 'iodefault'

    const inputs = ioName in ioNames ? ioNames[ioName] : []
    const inputsHere = [] as Array<[number, string]>

    for (const c of Array.from(io.children)) {
      const containerName = c.getAttribute('name')
      if (containerName == null || containerName === '') continue

      let n = inputs.indexOf(containerName)
      if (n === -1) {
        n = inputs.length
        inputs.push(containerName)
      }

      c.classList.add('cco')
      c.setAttribute('data-ccio', ioName)
      c.setAttribute('data-cci', n.toString())

      inputsHere.push([n, containerName])
    }

    if (inputs.length > 0) ioNames[ioName] = inputs

    const header = document.createElement('header')
    header.classList.add('inputs')

    for (const [n, containerName] of inputsHere) {
      const button = document.createElement('button')
      button.className = 'cci'
      button.textContent = containerName
      button.type = 'button'
      button.dataset.ccio = ioName
      button.dataset.cci = n.toString()
      header.appendChild(button)
    }

    io.insertAdjacentElement('afterbegin', header)
  }

  for (const n in ioNames) {
    document
      .querySelectorAll(`.cci[data-ccio='${n}'][data-cci='0']`)
      .forEach(el => el.classList.add('show'))

    document
      .querySelectorAll(`.cco[data-ccio='${n}'][data-cci='0']`)
      .forEach(el => el.classList.add('show', 'unmask'))
  }
}

// const chineseCompressPunctuations = () => {
//   const elem = document.querySelector('article.typeset')

//   const spanTag = '<span class=cp></span>'
//   const punctuation = [
//     '“‘『「（［〔【《〈',
//     '”’』」）、］〕】。，、；：？！》〉'
//   ]

//   let html = elem.innerHTML
//   let oldHtml: string
//   let touched = false

//   for (const idx of [[0, 0], [1, 1], [1, 0]]) {
//     const regex = new RegExp(`([${punctuation[idx[0]]}])([${punctuation[idx[1]]}])`, 'g')

//     oldHtml = html
//     html = html.replace(regex, `$1${spanTag}$2`)
//     html = html.replace(regex, `$1${spanTag}$2`)
//     if (oldHtml != html) touched = true
//   }

//   if (touched) {
//     html += '<style>.cp{margin-inline-start:-.5rem}</style>'
//     elem.innerHTML = html
//   }
// }

const bubbleWindow = (separateNode: Node, followingNodesNum = 0) => {
  const oldDocument = separateNode.ownerDocument
  if (!oldDocument.body.contains(separateNode)) {
    // WebComponents can only be copied in such a way that how the
    // original developer's js framework generated the tags, they
    // have to be generated again in the new window.
    throw new ReferenceError('bubbling a node out of document body')
  }

  const newWindow = window.open(
    'about:blank', '_blank',
    'popup,left=50,top=50,width=640,height=400'
  )
  if (newWindow == null) {
    throw new Error('failed to open a new window for bubbling')
  }

  const afterWindowOpened = window.requestIdleCallback || window.requestAnimationFrame

  afterWindowOpened(() => {
    const newDocument = newWindow.document
    const pureHtmlNode = oldDocument.documentElement.cloneNode(false) as HTMLElement
    newDocument.write(pureHtmlNode.outerHTML)

    const newHtmlNode = newDocument.documentElement

    const newHeadNode = newDocument.importNode(oldDocument.head, false)
    newHtmlNode.removeChild(newDocument.head)
    newHtmlNode.appendChild(newHeadNode)

    const oldHeadNodes = oldDocument.head.querySelectorAll(
      'meta, link[rel="icon"], link[rel="stylesheet"], style'
    )
    for (const n of Array.from(oldHeadNodes)) {
      const ni = newDocument.importNode(n, true)
      newHeadNode.appendChild(ni)
    }
    newDocument.title = 'Page snippet'

    const newSeparateNode = newDocument.importNode(separateNode, true)

    let currentOldNode = separateNode
    let upmostNewNode = newSeparateNode // will be the body node finally
    while (currentOldNode != oldDocument.body) {
      const parentOldNode = currentOldNode.parentNode
      const parentNewNode = newDocument.importNode(parentOldNode, false)
      parentNewNode.appendChild(upmostNewNode)
      currentOldNode = parentOldNode
      upmostNewNode = parentNewNode
    }

    currentOldNode = separateNode
    for (let i = 0; i < followingNodesNum; i++) {
      currentOldNode = currentOldNode.nextSibling
      if (currentOldNode == null) break
      const currentNewElement = newDocument.importNode(currentOldNode, true)
      newSeparateNode.parentElement.appendChild(currentNewElement)
    }

    newHtmlNode.removeChild(newDocument.body)
    newHtmlNode.appendChild(upmostNewNode)
  })

  return newWindow
}

window['bubbleWindow'] = bubbleWindow

window.addEventListener('DOMContentLoaded', () => {
  const firstTypeset = document.querySelector('article.typeset') as HTMLElement
  if (firstTypeset == null) return

  if (firstTypeset.dataset.jsProcessed !== 'true') {
    firstTypeset.dataset.jsProcessed = 'true'

    // chineseCompressPunctuations()
    putHeaderAnchors()
    prepIOs()
    activateMermaid()
    activatePrismjs()
    activateKatex()
  }

  initScrollListener()
})
