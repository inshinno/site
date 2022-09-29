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

function init() {
  putHeaderAnchors();
  prepLinks();
  prepKatex();
}

function putHeaderAnchors() {
  let headerSelectors = [
    'article.typeset>h1', 'article.typeset>h2',
    'article.typeset>h3', 'article.typeset>h4'
  ];
  let headers = document.querySelectorAll(headerSelectors);
  let hrefBase = location.href.split('#')[0];
  let tocList = '<li><a href="' + hrefBase + '#">(标题)</a>';
  let prevLayer = headers.length > 0 ? headers[0].tagName : undefined;

  headers.forEach(header => {
    if (header.tagName.charAt(1) < prevLayer.charAt(1)) {
      prevLayer = header.tagName;
    }
  });

  for (let header of headers) {
    let text = header.innerText;

    let anchor = document.createElement('a');
    anchor.className = 'header-anchor';
    anchor.id = text.replace(/\s/g, '-');
    anchor.href = hrefBase + '#' + anchor.id;
    anchor.style.opacity = 0;
    anchor.innerText = '# ';

    header.insertAdjacentElement('afterbegin', anchor);

    function placer(e) {
      anchor.style.opacity = e.type == 'mouseover' ? 100 : 0;
    }

    for (const type of ['mouseover', 'mouseleave']) {
      header.addEventListener(type, placer);
    }

    if (header.tagName <= prevLayer) {
      let layerDiff = prevLayer.charAt(1) - header.tagName.charAt(1);
      tocList += '</ol>'.repeat(layerDiff) + '</li>';
    } else {
      let layerDiff = header.tagName.charAt(1) - prevLayer.charAt(1);
      tocList += '<ol>'.repeat(layerDiff);
    }
    tocList += '<li><a href="' + anchor.href + '">' + text + '</a>';
    prevLayer = header.tagName;
  }

  document.querySelector('article.typeset>#toc ol').innerHTML = tocList + '</li>';
}

function prepLinks() {
  let origin = new URL(location.href).origin;
  let externalLinks = document.querySelectorAll(
    'article.typeset a[href^=http]:not([href^="' + origin + '"])'
  );

  for (let link of externalLinks) {
    link.target = '_blank';
    link.rel = 'noopener';
  }
}

function prepKatex() {
  let equations = document.getElementsByTagName('x-equation');

  while (equations.length != 0) {
    let eq = equations[0];
    eq.outerHTML = katex.renderToString(eq.innerText, {
      throwOnError: false,
      displayMode: eq.getAttribute('type') == 'display'
    });
  }
}