const docRoot = document.documentElement

const themeFromCc = () => docRoot.dataset.theme === 'dark' ? 'dark' : 'default'

const activateMermaid = () => {
  const chartQuery = document.querySelectorAll('article.typeset pre[class="mermaid"]')
  const charts = Array.from(chartQuery).filter((e: Element): e is HTMLPreElement => e instanceof HTMLPreElement)

  if (charts.length > 0) {
    // eslint-disable-next-line @typescript-eslint/ban-ts-comment
    // @ts-ignore
    import('mermaid').then((module) => {
      const mermaid = module.default
      mermaid.startOnLoad = false

      window['mermaid'] = mermaid

      for (const c of charts) {
        if (c.dataset.graph == null) {
          c.dataset.graph = encodeURIComponent(c.innerText)
        }
      }

      const render = async (theme: string) => {
        const config = { theme }

        mermaid.initialize(config)

        for (const c of charts) {
          const graphDef = decodeURIComponent(c.dataset.graph)

          const r = mermaid.render('graphDiv', graphDef)
          r.then(({ svg }: { svg: string }) => c.innerHTML = svg)
        }
      }

      render(themeFromCc())

      const ccThemeWatcher = new MutationObserver(() => render(themeFromCc()))

      ccThemeWatcher.observe(docRoot, {
        attributes: true,
        attributeFilter: ['data-theme'],
        childList: false,
        subtree: false,
      })
    })
  }
}

export { activateMermaid }