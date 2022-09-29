/*!
  @licstart  The following is the entire license notice for the
  JavaScript code in this page.

  Copyright (C) 2021

  The JavaScript code in this page is free software: you can
  redistribute it and/or modify it under the terms of the GNU
  General Public License (GNU GPL) as published by the Free Software
  Foundation, either version 3 of the License, or (at your option)
  any later version.  The code is distributed WITHOUT ANY WARRANTY;
  without even the implied warranty of MERCHANTABILITY or FITNESS
  FOR A PARTICULAR PURPOSE.  See the GNU GPL for more details.

  As additional permission under GNU GPL version 3 section 7, you
  may distribute non-source (e.g., minimized or compacted) forms of
  that code without the copy of the GNU GPL normally required by
  section 4, provided you include this license notice and a URL
  through which recipients can access the Corresponding Source.   

  @licend  The above is the entire license notice for the
  JavaScript code in this page.
 */

window.addEventListener('DOMContentLoaded', init);

var folderEmpty = false;

function init() {
  let dirCount = 0, fileCount = 0;
  let rows = document.querySelector('.fileview tbody').rows;

  folderEmpty = rows[0].classList.contains('empty-prompt');

  if (folderEmpty) {
    document.getElementById('search-box').style.display = 'none';
  } else {
    for (let row of rows) {
      let sizeCell = row.children[1].dataset.value;
      row.children[1].innerText = humanFileSize(sizeCell);
      row.children[1].title = sizeCell;

      let typeCell = row.children[2].dataset.value;
      row.children[2].dataset.value = typeCell.toLowerCase();
      row.children[2].title = typeCell;
      if (typeCell == 'directory') {
        row.children[2].dataset.value = '';
      }

      typeCell = typeCell.split(',', 1)[0];
      if (typeCell.length > 30) {
        typeCell = typeCell.substr(0, 30 + typeCell.substr(30).indexOf(' ')) + ' ...';
      }
      row.children[2].innerText = typeCell;

      let dateCell = row.children[3].dataset.value;
      row.children[3].innerText = new Date(parseInt(dateCell)).toLocaleString();

      if (row.classList.contains('file-item')) {
        fileCount++;

        let link = row.children[0].firstElementChild;
        link.draggable = "true";
        link.addEventListener("dragstart", onDragStart, false);
      } else {
        dirCount++;
      }
    };

    document.getElementById('dircount').innerText = dirCount;
    document.getElementById('filecount').innerText = fileCount;

    sort(2);
  }

  let pathField = document.getElementById('path-field');
  let path = pathField.innerHTML;
  let segs = path.split('/').filter(s => s && s.trim());

  let pathDom = '';
  linkClass = '';

  if (segs.length == 0) {
    pathDom = `<a class="btn disabled">.</a>`;
  } else {
    pathDom = `<a class="btn disabled">` + segs[0] + `</a>`;
    path = '/' + segs[0] + '/';

    for (let i = 1; i < segs.length; i++) {
      path += segs[i] + '/';

      pathDom += `
        <a class="btn btn-primary" href="` + path + `">` + segs[i] + `</a>
      `;
    }
  }

  pathField.parentElement.innerHTML = pathDom;
}

var sortedColumn = -1;
var sortOrder = 1;

function sort(column) {
  if (column == sortedColumn) {
    sortOrder = -sortOrder;
  } else {
    let theads = document.querySelectorAll('.fileview th');

    if (sortedColumn != -1) {
      theads[sortedColumn].classList.remove('sorted');
    }

    sortedColumn = column;
    theads[column].classList.add('sorted');

    sortOrder = 1;
  }

  if (!folderEmpty) {
    let tbody = document.querySelector('.fileview tbody');
    let rows = [].slice.call(tbody.rows);

    rows.sort((a, b) => {
      let valA = a.children[column].dataset.value;
      let valB = b.children[column].dataset.value;

      return valA > valB ? sortOrder : valA < valB ? -sortOrder : 0;
    });

    rows.forEach(row => tbody.appendChild(row));
  }
}

function filter() {
  let query = document.getElementById('search-box').value;
  query = query.trim().toLowerCase();

  let rows = document.querySelector('.fileview tbody').rows;
  for (let row of rows) {
    let filename = row.firstElementChild.dataset.value.toLowerCase();
    let match = filename.indexOf(query) != -1;
    row.style.display = match ? '' : 'none';
  }
}

function onDragStart(e) {
  let el = e.srcElement;
  let name = el.innerText.replace(":", "");
  let download_url_data = "application/octet-stream:" + name + ":" + el.href;
  e.dataTransfer.setData("DownloadURL", download_url_data);
  e.dataTransfer.effectAllowed = "copy";
}

function humanFileSize(bytes) {
  if (bytes == '') return '';

  const thresh = 1024;

  if (Math.abs(bytes) < thresh) {
    return bytes + ' B';
  }

  const units = ['KiB', 'MiB', 'GiB', 'TiB', 'PiB', 'EiB', 'ZiB', 'YiB'];
  let u = -1;

  do {
    bytes /= thresh;
    ++u;
  } while (Math.abs(bytes) >= thresh && u < units.length - 1);

  return bytes.toFixed(1) + ' ' + units[u];
}