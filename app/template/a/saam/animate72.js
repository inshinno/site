"use strict";

function prepAnimation72() {
  let amcanvas = document.getElementById("animation72");
  let am = amcanvas.getContext("2d");

  let center = [.5, .5];
  let duration = 300;

  let frame = duration;
  let beginPos, endPos;

  function shuffleSort(a, b) {
    return Math.random() > .5 ? -1 : 1;
  }

  endPos = ampatterns[Math.trunc(Math.random() * ampatterns.length)];
  endPos.sort(shuffleSort);

  function animate72() {
    if (frame >= duration) {
      frame = 0;

      beginPos = endPos;
      endPos = JSON.parse(JSON.stringify(
        ampatterns[Math.trunc(Math.random() * ampatterns.length)]
      ));
      endPos.sort(shuffleSort);
    } else {
      frame++;

      let amw = amcanvas.width = amcanvas.clientWidth;
      let amh = amcanvas.height = amcanvas.clientHeight;

      am.fillStyle = "#a7ddff";
      am.clearRect(0, 0, amw, amh);

      let p = frame / duration;
      p = p > 0.5 ?
        (7 - 2 / (3 * p - 1)) / 6 :
        (2 / (2 - 3 * p) - 1) / 6;

      for (let i = 0; i < ampatterns[0].length; i++) {
        let offseta = [beginPos[i][0] - center[0], beginPos[i][1] - center[1]];
        let offsetb = [endPos[i][0] - center[0], endPos[i][1] - center[1]];
        let da = Math.sqrt(offseta[0] * offseta[0] + offseta[1] * offseta[1]);
        let db = Math.sqrt(offsetb[0] * offsetb[0] + offsetb[1] * offsetb[1]);
        let aa = Math.atan2(offseta[1], offseta[0]);
        let ab = Math.atan2(offsetb[1], offsetb[0]);

        if (aa > ab) {
          ab += 2 * Math.PI;
        }

        let distance = p * (db - da) + da;
        let angle = p * (ab - aa) + aa;
        let currentPos = [distance * Math.cos(angle), distance * Math.sin(angle)];

        am.fillRect((currentPos[0] + center[0]) * amw,
          (currentPos[1] + center[1]) * amh, .02 * amw, .02 * amh);
      }
    }

    if (amcanvas.getAttribute("data-runnable")) {
      window.requestAnimationFrame(animate72);
    }
  }

  let observer = new MutationObserver(function (mutations) {
    mutations.forEach((mutation) => {
      if (mutation.attributeName == 'data-runnable'
        && mutation.target.getAttribute("data-runnable")) {
        window.requestAnimationFrame(animate72);
      }
    });
  });

  observer.observe(amcanvas, { attributes: true });
};