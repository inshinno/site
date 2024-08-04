import { lang_aliases, lang_dependencies } from './languageData'

const activatePrismjs = async () => {
  const codeQuery = document.querySelectorAll('article.typeset code[class*="language-"]')
  const code = Array.from(codeQuery).filter((e: Element): e is HTMLElement => e instanceof HTMLElement)

  const languages = [] as Array<string[]>

  let loadLineHighlight = false

  const addLanguage = (language: string, depLayerNum: number) => {
    if (language.startsWith('diff-')) {
      language = language.substring('diff-'.length)
      addLanguage('diff', 0)
    }

    const realLanguage = lang_aliases[language] ?? language

    const dep = lang_dependencies[realLanguage]
    if (dep != null) {
      if (typeof dep === 'string') addLanguage(dep, depLayerNum + 1)
      else for (const d of dep) addLanguage(d, depLayerNum + 1)
    }

    if (languages[depLayerNum] == null) {
      languages[depLayerNum] = [realLanguage]
    } else {
      languages[depLayerNum].push(realLanguage)
    }
  }

  for (const c of code) {
    const [, language] = c.className.match(/\blang(?:uage)?-(.*?)(?=\s|$)/) ?? []
    if (language == null) {
      continue
    }

    addLanguage(language, 0)

    loadLineHighlight = loadLineHighlight || (
      c.parentElement.tagName.toLowerCase() === 'pre' &&
      c.parentElement.dataset.line != null
    )
  }

  if (languages.length > 0) {
    // to let the most depended come first
    languages.reverse()

    window['Prism'] = { ...window['Prism'], manual: true }

    // @ts-expect-error No type declaration
    import('./theme.scss')

    const loadedLibrary = (
      import('prismjs/components/prism-core').then(
        () => Promise.all([
          import('prismjs/plugins/keep-markup/prism-keep-markup'),
          ...(loadLineHighlight ? [
            import('prismjs/plugins/line-highlight/prism-line-highlight'),
            // @ts-expect-error No type declaration
            import('prismjs/plugins/line-highlight/prism-line-highlight.css')
          ] : [])
        ])
      )
    )

    const languages_unique = new Set()

    await loadedLibrary

    for (const depLayer of languages) {
      const pending = [] as string[]

      for (const l of depLayer) {
        if (languages_unique.has(l)) continue
        languages_unique.add(l)
        pending.push(l)
      }

      await Promise.all(
        pending.map(l => import(
          // Set languages to include HERE
          /* webpackInclude: /-(c|clike|cpp|haskell|javascript|yaml)\.min.js$/ */
          `prismjs/components/prism-${l}.min.js`
        ))
      )
    }

    window['Prism'].highlightAllUnder(document.querySelector('article.typeset'))
  }
}

export { activatePrismjs }