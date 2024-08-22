import { createHighlighter } from 'shiki'
import type { BundledTheme, CodeToHastOptions } from 'shiki'

const activateShiki = async () => {
  const codeQuery = document.querySelectorAll('article.typeset code[class*="language-"]')
  const code = Array.from(codeQuery).filter((e: Element): e is HTMLElement => e instanceof HTMLElement)

  const lightTheme: BundledTheme = 'one-light'
  const darkTheme: BundledTheme = 'catppuccin-mocha'

  const languagesMap = {} as Record<string, HTMLElement[]>

  for (const c of code) {
    const [, language] = c.className.match(/\blang(?:uage)?-(.*?)(?=\s|$)/) ?? []
    if (language == null) {
      continue
    }

    languagesMap[language] ??= []
    languagesMap[language].push(c)
  }

  const languages = Object.keys(languagesMap)

  if (languages.length > 0) {
    // eslint-disable-next-line @typescript-eslint/ban-ts-comment
    // @ts-ignore
    const stylePromise = import('./theme.scss')

    const highlighter = await createHighlighter({
      themes: [lightTheme, darkTheme],
      langs: languages
    })

    await stylePromise

    window['shiki'] = highlighter

    for (const l of languages) {
      const basicOptions = {
        lang: l,
        themes: {
          light: lightTheme,
          dark: darkTheme
        },
        defaultColor: false
      } as CodeToHastOptions

      for (const c of languagesMap[l]) {
        const p = c.parentElement

        if (p.tagName.toLowerCase() === 'pre') {
          const options = {
            ...basicOptions,
            transformers: [
              {
                pre(node) {
                  node.properties ??= {}
                  node.properties.dataLanguage = l

                  if (p.dataset.filename != null) {
                    node.properties.dataFilename = p.dataset.filename
                  }
                }
              }
            ]
          } as CodeToHastOptions

          p.outerHTML = highlighter.codeToHtml(c.innerText, options)
        } else {
          const options = {
            ...basicOptions,
            structure: 'inline'
          } as CodeToHastOptions

          c.outerHTML = highlighter.codeToHtml(c.innerText, options)
        }
      }
    }
  }
}

export { activateShiki }