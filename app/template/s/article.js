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
  const firstTypeset = document.querySelector('article.typeset');
  if (firstTypeset.dataset.jsProcessed === 'true') return;
  firstTypeset.dataset.jsProcessed = true;

  putHeaderAnchors();
  prepLinks();
  prepIOs();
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

const ioStates = {}; // {ioName: inputN}

function prepIOs() {
  const ioElements = document.getElementsByClassName('io');
  const ioNames = {}; // {ioName: [inputsName]}

  const setState = (ioName, n) => {
    const oldN = ioStates[ioName];

    if (oldN != null) {
      const containers = document.getElementsByClassName(`io-${ioName}-${oldN}`);
      for (const c of containers) {
        c.classList.remove('show');
      }

      const buttons = document.getElementsByClassName(`io-${ioName}-i${oldN}`);
      for (const c of buttons) {
        c.classList.remove('active');
      }
    }

    const containers = document.getElementsByClassName(`io-${ioName}-${n}`);
    for (const c of containers) {
      c.classList.add('show');
    }

    const buttons = document.getElementsByClassName(`io-${ioName}-i${n}`);
    for (const c of buttons) {
      c.classList.add('active');
    }

    ioStates[ioName] = n;
  }

  for (const io of ioElements) {
    let ioName = io.getAttribute('name');
    if (ioName == null || ioName === '') ioName = 'iodefault';

    let inputs = ioName in ioNames ? ioNames[ioName] : [];
    let inputsHere = [];

    for (const c of io.children) {
      let containerName = c.getAttribute('name');
      if (containerName == null || containerName === '') continue;

      if (!inputs.includes(containerName)) inputs.push(containerName);

      const n = inputs.indexOf(containerName);
      c.classList.add(`io-${ioName}-${n}`);

      inputsHere.push([n, containerName]);
    }

    if (inputs.length > 0) ioNames[ioName] = inputs;

    const header = document.createElement('header');
    header.classList.add('inputs');

    for (const [n, containerName] of inputsHere) {
      const button = document.createElement('button');
      button.className = 'btn btn-sm ' + `io-${ioName}-i${n}`;
      button.textContent = containerName;
      button.type = 'button';
      button.onclick = () => setState(ioName, n);
      header.appendChild(button);
    }

    io.insertAdjacentElement('afterbegin', header);
  }

  for (const n in ioNames) {
    setState(n, 0);
  }
}

function prepKatex() {
  const equations = document.getElementsByClassName('math');

  for (const eq of equations) {
    katex.render(eq.textContent, eq, {
      throwOnError: false,
      displayMode: getComputedStyle(eq, false).display !== 'inline'
    });
  }
}