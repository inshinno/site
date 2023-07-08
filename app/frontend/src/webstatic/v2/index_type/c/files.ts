const onDragStart = (e: DragEvent) => {
  const el = e.target as HTMLAnchorElement
  const name = el.textContent.replace(':', '')
  const download_url_data = 'application/octet-stream:' + name + ':' + el.href
  e.dataTransfer.setData('DownloadURL', download_url_data)
  e.dataTransfer.effectAllowed = 'copy'
}

const getRows = () => {
  const tbody = (
    document.querySelector('#file-list tbody') as HTMLTableSectionElement
  )
  return Array.from(tbody.rows)
}

const addDragListeners = () => {
  for (const row of getRows()) {
    if (row.classList.contains('file-item')) {
      const link = row.children[0].firstElementChild as HTMLAnchorElement
      link.draggable = true
      link.addEventListener('dragstart', onDragStart, false)
    }
  }
}

let sortedColumn = -1
let sortOrder = 1

const sort = (column: number) => {
  if (column == sortedColumn) {
    sortOrder = -sortOrder
  } else {
    const theads = document.querySelectorAll('#file-list th')

    if (sortedColumn != -1) {
      theads[sortedColumn].classList.remove('sorted')
    }

    sortedColumn = column
    theads[column].classList.add('sorted')

    sortOrder = 1
  }

  const tbody = (
    document.querySelector('#file-list tbody') as HTMLTableSectionElement
  )
  const rows = [].slice.apply(tbody.rows) as Array<HTMLTableRowElement>

  rows.sort((a, b) => {
    const [valA, valB] = (
      [a, b]
        .map(n => n.children[column] as HTMLElement)
        .map(cell => cell.title.toLowerCase())
        .map(n => parseInt(n) || n)
    )

    return valA > valB ? sortOrder : valA < valB ? -sortOrder : 0
  })
  rows.forEach(row => tbody.appendChild(row))
}

const filter = (query: string) => {
  query = query.trim().toLowerCase()

  for (const row of getRows()) {
    const firstCell = row.firstElementChild as HTMLElement
    const filename = firstCell.textContent.toLowerCase()
    const match = filename.indexOf(query) != -1
    row.style.display = match ? '' : 'none'
  }
}

const enableFilter = () => {
  const searchBox = document.getElementById('search-box') as HTMLInputElement
  searchBox.disabled = false
}

window.addEventListener('DOMContentLoaded', () => {
  sort(2)
  addDragListeners()
  enableFilter()

  window['sort'] = sort
  window['filter'] = filter
})
