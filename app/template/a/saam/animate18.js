"use strict";

function prepAnimation18() {
  let amcanvas = document.getElementById("animation18");
  let am = amcanvas.getContext("2d");

  function animate18(t) {
    let amw = amcanvas.width = amcanvas.clientWidth;
    let amh = amcanvas.height = amcanvas.clientHeight;

    amw /= 19;
    t /= 512;

    am.fillStyle = "#a7ddff";
    am.clearRect(0, 0, amw, amh);

    for (let n = 1; n <= 18; n++) {
      let p1 = amh / 4 * (1 + (t + n) % 2 + Math.sin(n - t));
      let p2 = amh / 4 * (3 - 2 * (Math.floor((t + n) / 2) % 2) + Math.sin(n - t));

      if (p1 > p2)
        am.fillRect(n * amw, p2, 6, p1 - p2);
      else
        am.fillRect(n * amw, p1, 6, p2 - p1);
    }

    if (!amcanvas.disabled) {
      window.requestAnimationFrame(animate18);
    }
  }

  if (amcanvas.getAttribute("data-runnable")) {
    window.requestAnimationFrame(animate18);
  }

  let observer = new MutationObserver(function (mutations) {
    mutations.forEach((mutation) => {
      if (mutation.attributeName == 'data-runnable'
        && mutation.target.getAttribute("data-runnable")) {
        window.requestAnimationFrame(animate18);
      }
    });
  });

  observer.observe(amcanvas, { attributes: true });
};