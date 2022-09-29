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

  const dropdownFollower = function (mutationsList, observer) {
  for (const mutation of mutationsList) {
    if (
      Math.sign(mutation.target.className.indexOf('show'))
      !== Math.sign(mutation.target.className.indexOf('unmask'))
    ) {
      if (mutation.target.className.indexOf('show') !== -1) {
        setTimeout(() => {
          mutation.target.className += ' unmask';
        }, 0);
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
  const observer = new MutationObserver(dropdownFollower);

  for (const d of dropdowns) {
    observer.observe(d, {
      attributes: true, attributeFilter: ['class'],
      childList: false, subtree: false
    });
  }
});