const activateMermaid = () => {
  const chart = document.querySelectorAll('article.typeset pre[class="mermaid"]')

  if (chart.length > 0) {
    // eslint-disable-next-line @typescript-eslint/ban-ts-comment
    // @ts-ignore
    import('mermaid').then((module) => {
      const mermaid = module.default
      mermaid.initialize({
        startOnLoad: false
      })

      // mermaid adds itself to the window object automatically

      mermaid.run({
        nodes: chart as NodeListOf<HTMLElement>
      })
    })
  }
}

export { activateMermaid }