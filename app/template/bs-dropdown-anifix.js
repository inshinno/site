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