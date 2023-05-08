/*!
  @licstart  The following is the entire license notice for the
  JavaScript code in this page.

  Copyright (C) 2021

  The JavaScript code in this page is free software: you can
  redistribute it and/or modify it under the terms of the GNU
  General Public License as published by the Free Software
  Foundation, either version 3 of the License, or (at your option)
  any later version.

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
  const headerSelectors = [
    'article.typeset>h1', 'article.typeset>h2',
    'article.typeset>h3', 'article.typeset>h4'
  ];
  const headers = document.querySelectorAll(headerSelectors);
  const hrefBase = location.href.split('#')[0];
  let tocList = '<li><a href="' + hrefBase + '#">(标题)</a>';
  let prevLayer = headers.length > 0 ? headers[0].tagName : undefined;

  headers.forEach(header => {
    if (header.tagName.charAt(1) < prevLayer.charAt(1)) {
      prevLayer = header.tagName;
    }
  });

  for (const header of headers) {
    const textReducer = (str, n) => n.className === 'header-anchor' ? str : str + n.textContent;
    const text = Array.from(header.childNodes).reduce(textReducer, '');

    const anchor = header.getElementsByClassName('header-anchor')[0];
    
    if (!anchor) continue;

    for (const type of ['mouseover', 'mouseleave']) {
      header.addEventListener(type, e => {
        anchor.style.opacity = e.type == 'mouseover' ? 100 : 0;
      });
    }

    if (header.tagName <= prevLayer) {
      const layerDiff = prevLayer.charAt(1) - header.tagName.charAt(1);
      tocList += '</ol>'.repeat(layerDiff) + '</li>';
    } else {
      const layerDiff = header.tagName.charAt(1) - prevLayer.charAt(1);
      tocList += '<ol>'.repeat(layerDiff);
    }
    tocList += '<li><a href="' + anchor.href + '">' + text + '</a>';
    prevLayer = header.tagName;
  }

  document.querySelector('article.typeset>#toc ol').innerHTML = tocList + '</li>';
}

function prepLinks() {
  const origin = new URL(location.href).origin;
  const externalLinks = document.querySelectorAll(
    'article.typeset a[href^=http]:not([href^="' + origin + '"])'
  );

  for (const link of externalLinks) {
    link.target = '_blank';
    link.rel = 'noopener';
  }
}

function prepKatex() {
  const equations = document.getElementsByClassName('math');

  for (const eq of equations) {
    katex.render(eq.textContent, eq, {
      throwOnError: false,
      displayMode: eq.classList.contains('block')
    });
  }
}