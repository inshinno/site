const ccinitSearchKeyListener = () => {
  const searchBox = document.getElementById('search-box') as HTMLInputElement

  if (searchBox != null) {
    const blurListener = (e: KeyboardEvent) => {
      if (e.key === '/') {
        searchBox.scrollTo()
        searchBox.focus()
      }
    }

    const focusListener = (e: KeyboardEvent) => {
      if (e.key === 'Enter') {
        searchBox.form.submit()
      }
    }

    const onSearchBoxFocus = () => {
      document.removeEventListener('keyup', blurListener)
      if (searchBox.form.hasAttribute('action')) {
        document.addEventListener('keyup', focusListener)
      }
    }

    const onSearchBoxBlur = () => {
      document.addEventListener('keyup', blurListener)
      document.removeEventListener('keyup', focusListener)
    }

    document.addEventListener('keyup', blurListener)

    searchBox.addEventListener('focus', onSearchBoxFocus)
    searchBox.addEventListener('blur', onSearchBoxBlur)
  }
}

export { ccinitSearchKeyListener }