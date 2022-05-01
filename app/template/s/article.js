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
  let tocList = '<li><a href="' + hrefBase + '#">(顶部)</a>';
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