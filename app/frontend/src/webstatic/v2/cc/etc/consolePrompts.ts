const ccConsolePrompt = (text: string): string[] => {
  let ans = ''
  const styleArray: string[] = []

  const addPart = (text: string | null, style: string): void => {
    if (text != null) {
      ans += '%c' + text
      styleArray.push(style)
    }
  }

  const styles = {
    // normal
    'n': (
      'font-weight:400;' +
      'font-family:system-ui,-apple-system,BlinkMacSystemFont,' +
      'Segoe UI,Roboto,Oxygen,Ubuntu,Cantarell,Open Sans,Helvetica Neue,sans-serif'
    ),
    // italic
    'i': (
      'font-family:Cambria,Cochin,Georgia,Times,serif;' +
      'font-style:italic'
    ),
    // inline code
    'c': (
      'font-weight:400;' +
      'font-family:SFMono-Regular,Menlo,Monaco,Consolas,Liberation Mono,monospace;' +
      'font-size:8pt;' +
      'border:.125rem solid #79949413;' +
      'border-radius:2pt;' +
      'padding-inline:.125rem;' +
      'background:#acb6c118'
    )
  }

  const simpleParser = (str: string) => {
    const regex = /(\*|`)(.*?)\1/g
    const result = []
    let lastEnd = 0
    let match
    while ((match = regex.exec(str)) != null) {
      const [, symbol, content] = match
      const { index, 0: { length } } = match
      const end = index + length
      if (index > lastEnd) {
        result.push([str.slice(lastEnd, index), 'n'])
      }
      const style = symbol === '*' ? 'i' : 'c'
      result.push([content, style])
      lastEnd = end
    }
    if (lastEnd < str.length) {
      result.push([str.slice(lastEnd), 'n'])
    }
    return result
  }

  for (const [segment, type] of simpleParser(text)) {
    addPart(segment, styles[type])
  }

  return [ans, ...styleArray]
}

const showGlobalPrompts = () => {
  console.info(...ccConsolePrompt(
    'To match the text size on the page with the text size ' +
    'on your device, try `$(\'html\').style.fontSize = \'medium\'`.'
  ))
}

export { ccConsolePrompt, showGlobalPrompts }