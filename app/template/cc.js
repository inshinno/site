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

// Light / dark theme switch handler

function isdarkthemed() {
  return sessionStorage['theme'] === 'dark';
}

function nightswitch(dark = !isdarkthemed()) {
  document.documentElement.dataset.theme = (dark ? 'dark' : 'light');
}

(new MutationObserver(
  () => {
    sessionStorage['theme'] = document.documentElement.dataset.theme;
  }
)).observe(
  document.documentElement,
  {
    attributes: true,
    attributeFilter: ['data-theme'],
    childList: false,
    subtree: false
  }
);

const themePref = window.matchMedia('(prefers-color-scheme: dark)');
themePref.addEventListener('change', e => nightswitch(e.matches));

nightswitch(
  sessionStorage.getItem('theme') ? isdarkthemed() : themePref.matches
);

// Bootstrap dropdown animation fix

window.addEventListener('DOMContentLoaded', () => {
  document.addEventListener('show.bs.dropdown', (e) => {
    const menu = e.target.parentElement.getElementsByClassName('dropdown-menu')[0]
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        menu.className += ' unmask';
      });
    });
  });
  document.addEventListener('hide.bs.dropdown', (e) => {
    const menu = e.target.parentElement.getElementsByClassName('dropdown-menu')[0];
    setTimeout(() => {
      menu.className =
        menu.className.replace(/\s+unmask/g, '');
    }, 300);
  });
});
