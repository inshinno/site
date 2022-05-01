$(document).ready(function () {
  const term = new Terminal({
    disableStdin: true,
    cursorStyle: "bar",
    scrollback: 0,
    lineHeight: 1,
    theme: {
      foreground: "#dcdcdc",
      background: "#2c2c2c"
    }
  });

  const delay = 1600;

  let id = window.location.search
    .substring(1).split('&')
    .find(s => s.startsWith('id=')).split('=')[1];

  var socket;
  var audio = new Audio("base/" + id + "/wave.mp3");
  var audioAvailable = false;
  var fileno = -1;

  var beginTime;
  var frames;
  var freezeFrames;
  var readers = [];

  $("#sound-toggle").prop("disabled", true);

  audio.onloadedmetadata = function () { 
    audioAvailable = true;
    $("#sound-toggle").prop("disabled", false);
  };

  function getReader() {
    for (let i in readers) {
      if (readers[i].readyState != 1) return readers[i];
    }

    let reader = new FileReader();
    reader.onloadend = ee => frames.push(ee.target.result);
    readers.push(reader);
    return reader;
  }

  let decoder = new TextDecoder("utf-8");

  function putFrame() {
    let currentTime = new Date().getTime() - beginTime;
    let newFrames = [];
    let failFrameStamp = -1, failCount = 0;

    for (let i = 0; i < frames.length; i++) {
      let timestamp = new Uint32Array(frames[i], 0, 1)[0];
      if (timestamp > currentTime) {
        newFrames.push(frames[i]);
        continue;
      }

      if (timestamp > currentTime - 2 * delay) {
        t = decoder.decode(new Uint8Array(frames[i], 8));
        term.write(t);
      } else {
        failFrameStamp = Math.max(failFrameStamp, timestamp);
        failCount++;
      }
    }

    if (failCount > 10) {
      beginTime += currentTime - failFrameStamp + delay / 2;
    }

    if (!$("#sound-toggle").hasClass("active")
      && Math.abs(audio.currentTime * 1000 - currentTime) > delay / 2) {
      audio.currentTime = currentTime / 1000;
    }

    if (frames.length == 0 && freezeFrames < 15) {
      freezeFrames++;
    } else if (freezeFrames != 0) {
      freezeFrames = 0;
      if (!$("#sound-toggle").hasClass("active")) {
        audio.muted = false;
        audio.loop = false;
        audio.play();
      }
    }

    if (freezeFrames >= 15) {
      if (!$("#sound-toggle").hasClass("active")) {
        audio.muted = true;
        audio.loop = true;
      }

      if (fileno == -1) {
        socket = null;
        beginTime = -1;
      } else {
        term.write("[Bad network, reconnecting.]")
      }
    }

    frames = newFrames;
    if (beginTime != -1) {
      setTimeout(putFrame, 150 / (2 * frames.length + 1));
    }
  }

  $("#play").click(function () {
    $("#mono-toggle, #sound-toggle").prop("disabled", true);
    $("#play").fadeOut(200);
    term.write("\033[0m");
    fitScreen();

    socket = new WebSocket(
      (window.location.protocol == 'http:' ? 'ws://' : 'wss://')
      + window.location.host + '/a/saam/display/channel-s');

    socket.onopen = function () {
      term.write("[Preparing buffer...]");

      socket.send(JSON.stringify({
        id: id,
        mono: $("#mono-toggle").hasClass("active"),
        w: term.cols, h: term.rows
      }));
    };

    socket.onmessage = function (e) {
      let responceData = JSON.parse(e.data);
      fileno = responceData["fileno"];

      frames = [];

      socket.onmessage = (ev) => {
        getReader().readAsArrayBuffer(ev.data);
      };

      beginTime = new Date().getTime() + delay;
      freezeFrames = 1;
      setTimeout(putFrame, delay);
    };

    socket.onclose = function () {
      $("#mono-toggle").prop("disabled", false);
      $("#sound-toggle").prop("disabled", !audioAvailable);
      $("#play").fadeIn(200);

      fileno = -1;
    }

    if (!$("#sound-toggle").hasClass("active")) {
      audio.muted = true;
      audio.loop = true;
      audio.play();
    }
  });

  term.open(document.getElementById('screen'));

  const fitter = new FitAddon.FitAddon();
  term.loadAddon(fitter);

  term.write('\033[?25l');

  var maxSize = 3600, minSize = 500;

  function fitScreen(fontSize = term.getOption("fontSize")) {

    let screenSize = $("#screen").width() * $("#screen").height();
    let minCharSize = Math.sqrt(screenSize / maxSize);
    let maxCharSize = Math.sqrt(screenSize / minSize);
    fontSize = Math.floor(Math.min(maxCharSize, Math.max(minCharSize, fontSize)));

    term.setOption("fontSize", fontSize);
    fitter.fit();

    if (socket) {
      term.clear();
    }

    if (fileno != -1) {
      $.post("display/channeld", {
        fileno: fileno,
        w: term.cols, h: term.rows
      });
    }
  }

  $(window).resize(() => fitScreen());
  term.onResize(() => fitScreen());

  function zoom(dt) {
    let fontSize = term.getOption("fontSize") + dt;
    fitScreen(fontSize);
  }

  setTimeout(() => fitScreen(15), 500);

  $("#zoom-in").click(() => zoom(-1));
  $("#zoom-out").click(() => zoom(1));

  term.write(`\r
 o=======================o\r
\r
   After confirming that \r
   the           \r
  - 'Monochrome' and  \r
  - 'Audio'      \r
   switches are in their \r
   desired state,    \r
             \r
   Click the "Play"    \r
   button to start.    \r
\r
 o=======================o\r
   `);


  $("#mono-toggle").click(function () {
    maxSize = !$("#mono-toggle").hasClass("active") ? 6400 : 3600;
    fitScreen();
  });

  $("#crt-toggle").click(function () {
    if (!$("#crt-toggle").hasClass("active")) {
      $(".container").addClass("monitor-mode");
    } else {
      $(".container").removeClass("monitor-mode");
    }
    fitScreen();
  });
});
