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