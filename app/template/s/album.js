var locationNames = new Map();
var captionsValid = true;
var apiCallDelay = 0;

window.addEventListener('DOMContentLoaded', imgInit);

function imgInit() {
  for (let img of document.querySelectorAll('article.typeset>img')) {
    let date = img.dataset.date;
    let location = img.dataset.location;

    if (date) {
      date = date.split(' ', 1)[0].replace(/:/g, '-');
      img.dataset.date = new Date(date).toLocaleDateString();
    }

    if (location) {
      location = location.slice(1, -1);

      let segs = location.split('(');
      let lat = segs[1].split(')')[0].split(', ');
      let lng = segs[2].split(')')[0].split(', ');
      let north = segs[0][4] != 'S';
      let east = segs[1].split('3: \'')[1][0] != 'W';

      lat = (north ? 1 : -1)
        * (parseInt(lat[0]) + parseInt(lat[1]) / 60 + parseInt(lat[2]) / 3600);
      lng = (east ? 1 : -1)
        * (parseInt(lng[0]) + parseInt(lng[1]) / 60 + parseInt(lng[2]) / 3600);

      img.dataset.location = lat + ',' + lng;

      addMapApiCall(img.dataset.location);
    }
  }

  refreshCaptions();
}

function addMapApiCall(location) {
  apiCallDelay += 300;

  setTimeout(function () {
    let mapApiCall = document.createElement('script');
    mapApiCall.src = 'https://apis.map.qq.com/ws/geocoder/v1/?location=' +
      location + '&key=6KNBZ-UM6KW-NHSRB-OO5AW-S3YCS-VPB2Z&output=jsonp';
    mapApiCall.defer = true;

    document.head.appendChild(mapApiCall);

    apiCallDelay -= 300;
  }, apiCallDelay);
}

function QQmap(data) {
  let addr = Object.values(data.result.address_component);
  addr.pop();
  addr = addr.filter(n => n).join(',');

  let coord = data.result.location;
  coord = coord.lat.toFixed(6) + ',' + coord.lng.toFixed(6);

  locationNames.set(coord, addr);

  refreshCaptions();
}

function getLocationName(coord) {
  if (!coord) return coord;

  coord = coord.split(',', 2);

  let lat = parseFloat(coord[0]).toFixed(6);
  if (lat === 'NaN') return coord;

  let lng = parseFloat(coord[1]).toFixed(6);

  coord = lat + ',' + lng;
  return locationNames.has(coord) ? locationNames.get(coord) : coord;
}

function refreshCaptions() {
  if (captionsValid) {
    captionsValid = false;
    setTimeout(refreshCaptionsWorker, 100);
  }
}

function refreshCaptionsWorker() {
  let insertionList = Array
    .from(document.querySelectorAll('article.typeset>img'))
    .reduce((acc, cur) => {
      if (acc.length == 0
        || acc[acc.length - 1].dataset.date != cur.dataset.date
        || getLocationName(acc[acc.length - 1].dataset.location)
        != getLocationName(cur.dataset.location)) {
        acc.push(cur);
      }
      return acc;
    }, []);

  document.querySelectorAll('article.typeset>figcaption')
    .forEach(c => c.remove());

  if (insertionList.length == 0) {
    document.querySelector('article.typeset>footer')
      .insertAdjacentHTML('beforebegin', `
        <figcaption class="title">😀 这里是空的</figcaption>
        <div class="placeholder">((.)$(.))</div>
      `);
    return;
  }

  for (let img of insertionList) {
    let caption = '<figcaption><date>'
      + (img.dataset.date ? img.dataset.date : '加载中...')
      + '</date>';

    if (img.dataset.location) {
      caption += '<address>'
        + getLocationName(img.dataset.location)
        + '</address>';
    }
    caption += '</figcaption>';

    img.insertAdjacentHTML('beforebegin', caption);
  }

  let titledImgs = document.querySelectorAll('article.typeset>img[title]:not(:empty)');
  for (let img of titledImgs) {
    img.insertAdjacentHTML('beforebegin',
      '<figcaption class="title">' + img.title + '</figcaption>'
    );
  }

  captionsValid = true;
}