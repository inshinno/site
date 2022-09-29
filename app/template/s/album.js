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

window.addEventListener('DOMContentLoaded', imgInit);

function imgInit() {
  for (let img of document.querySelectorAll('article.typeset>img')) {
    let date = img.dataset.date;

    if (date) {
      date = date.split(' ', 1)[0].replace(/:/g, '-');
      img.dataset.date = new Date(date).toLocaleDateString();
    }
  }

  refreshCaptions();
}

function refreshCaptions() {
  let insertionList = Array
    .from(document.querySelectorAll('article.typeset>img'))
    .reduce((acc, cur) => {
      if (acc.length == 0
        || acc[acc.length - 1].dataset.date != cur.dataset.date
        || acc[acc.length - 1].dataset.location != cur.dataset.location) {
        acc.push(cur);
      }
      return acc;
    }, []);

  document.querySelectorAll('article.typeset>figcaption')
    .forEach(c => c.remove());

  if (insertionList.length == 0) {
    document.querySelector('article.typeset>footer')
      .insertAdjacentHTML('beforebegin', `
        <figcaption class="title">😀 这里是空的</figcaption>
        <div class="placeholder">((.)$(.))</div>
      `);
    return;
  }

  for (const img of insertionList) {
    let caption = `<figcaption><date>${img.dataset.date}</date>`;

    if (img.dataset.location) {
      caption += `<address>${img.dataset.location}</address>`;
    }
    caption += '</figcaption>';

    img.insertAdjacentHTML('beforebegin', caption);
  }

  let titledImgs = document.querySelectorAll('article.typeset>img[title]:not(:empty)');
  for (let img of titledImgs) {
    img.insertAdjacentHTML('beforebegin',
      '<figcaption class="title">' + img.title + '</figcaption>'
    );
  }
}