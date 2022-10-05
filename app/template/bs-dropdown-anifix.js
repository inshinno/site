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

if (!window.bsDropdownFollower) {

  const dropdownFollower = function (mutationsList, observer) {
    for (const mutation of mutationsList) {
      if (
        Math.sign(mutation.target.className.indexOf('show'))
        !== Math.sign(mutation.target.className.indexOf('unmask'))
      ) {
        if (mutation.target.className.indexOf('show') !== -1) {
          requestAnimationFrame(() => {
            requestAnimationFrame(() => {
              mutation.target.className += ' unmask';
            });
          });
        } else {
          setTimeout(() => {
            mutation.target.className =
              mutation.target.className.replace(/\s+unmask/g, '');
          }, 300);
        }
      }
    }
  };

  window.addEventListener('DOMContentLoaded', (e) => {
    const dropdowns = document.getElementsByClassName('dropdown-menu');
    window.bsDropdownFollower = new MutationObserver(dropdownFollower);

    for (const d of dropdowns) {
      window.bsDropdownFollower.observe(d, {
        attributes: true, attributeFilter: ['class'],
        childList: false, subtree: false
      });
    }
  });
}