const activateKatex = () => {
  const mathQuery = document.querySelectorAll('article.typeset .math')
  const math = Array.from(mathQuery).filter((e: Element): e is HTMLElement => e instanceof HTMLElement)

  if (math.length > 0) {
    // @ts-expect-error No type declaration
    import('katex/dist/katex.min.css')

    // eslint-disable-next-line @typescript-eslint/ban-ts-comment
    // @ts-ignore
    import('katex').then((module) => {
      const Katex = module.default
      window['katex'] = Katex

      for (const eq of Array.from(math)) {
        Katex.render(eq.textContent, eq, {
          throwOnError: false,
          displayMode: eq.classList.contains('block')
        })
      }
    })
  }
}

export { activateKatex }