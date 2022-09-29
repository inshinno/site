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

var nameField, idTypeSelect, idField, msgField, charCounter;
var saveToggle, commitButton, fieldAvatar, cookieMsg, numField, footer;
var loadedIndex = 0;

const NULL_IMAGE = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7';

window.addEventListener('DOMContentLoaded', initIdField);

function initIdField() {
  for (let img of document.querySelectorAll('img')) {
    img.onerror = function () { this.src = ''; };
  }

  nameField = document.getElementById('name-field');
  idTypeSelect = document.getElementById('idtype-select');
  idField = document.getElementById('id-field');
  msgField = document.getElementById('msg-field');
  charCounter = document.getElementById('char-counter');
  saveToggle = document.getElementById('save-toggle');
  commitButton = document.getElementById('msg-commit');
  fieldAvatar = document.querySelector('article.typeset .id-field-wrapper .avatar');
  cookieMsg = document.querySelector('#save-toggle+label+small').innerText;
  numField = document.getElementById('num-field');
  footer = document.querySelector('article.typeset footer');

  loadMessages();
  initForm();
  idTypeChange();

  fieldAvatar.addEventListener('error', function (e) {
    e.target.src = NULL_IMAGE;
  })

  window.addEventListener('scroll', function (e) {
    if (!footer.innerText && (
      window.innerHeight * 1.2 + window.scrollY
      > document.body.scrollHeight
    )) {
      loadMessages();
    }
  });
}

function idTypeChange(typeno = idTypeSelect.selectedIndex) {
  idField.type = ['email', 'number', 'text'][typeno];
}

function formValid() {
  return idField.reportValidity() && nameField.reportValidity();
}

function getAvatarURL(idType, id) {
  switch (idType) {
    case 0:
      return 'https://gravatar.loli.net/avatar/' + md5(id.trim().toLowerCase());
    case 1:
      return 'https://q1.qlogo.cn/g?b=qq&nk=' + id + '&s=640';
    case 2:
      return 'https://avatars.githubusercontent.com/' + id + '?size=48';
  }
}

function updateFieldAvatar() {
  if (idField.checkValidity()) {
    fieldAvatar.src = getAvatarURL(idTypeSelect.selectedIndex, idField.value);
  } else {
    fieldAvatar.src = NULL_IMAGE;
  }
}

function idChange() {
  updateFieldAvatar();

  if (formValid()) {
    if (saveToggle.checked) {
      updateIdSaves();
    }
  }
}

function saveToggled() {
  if (saveToggle.checked) {
    if (!formValid()) {
      saveToggle.checked = false;
      return;
    }

    saveToggle.checked = window.confirm(cookieMsg);
  }

  if (saveToggle.checked) {
    updateIdSaves();
  } else {
    clearIdSaves();
  }
}

function getCookie(name) {
  return decodeURIComponent(document.cookie.replace(
    new RegExp('(?:(?:^|.*;\\s*)' + name + '\\s*\\=\\s*([^;]*).*$)|^.*$'), '$1'));
}

function initForm() {
  if (document.cookie) {
    saveToggle.checked = true;
    nameField.value = getCookie('name');
    idTypeSelect.selectedIndex = getCookie('idType');
    idField.value = getCookie('id');
  }
  updateFieldAvatar();
}

function updateIdSaves() {
  let pendEntries = [
    ['name', nameField.value],
    ['idType', idTypeSelect.selectedIndex],
    ['id', idField.value]
  ];

  for (let entry of pendEntries) {
    document.cookie = entry[0] + '=' + encodeURIComponent(entry[1]) + '; path=/';
  }
}

function clearIdSaves() {
  for (const entry of ['name', 'idType', 'id']) {
    document.cookie = entry + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT';
  }
}

function msgFieldChanged() {
  charCounter.innerText = msgField.value.length;
}

function messageSubmit() {
  if (!formValid() && msgField.reportValidity()) return false;

  let form = new FormData();
  form.append('name', nameField.value);
  form.append('id', idField.value);
  form.append('idType', idTypeSelect.selectedIndex);
  form.append('content', msgField.value);

  fetch('/m/submit', { method: 'POST', body: form }).then(r => {
    if (r.ok) {
      msgField.value = '';
      msgFieldChanged();

      clearMessages();
      loadMessages();
    }
  });

  return false;
}

function clearMessages() {
  document.querySelectorAll('article.typeset>.msg').forEach(s => s.remove());
  loadedIndex = 0;
}

function loadMessages() {
  footer.innerText = '正在加载...';

  fetch('/m/q?index=' + loadedIndex).then(r => r.json())
    .then(result => {
      numField.innerText = result.totalNum;
      loadedIndex += result.length;

      for (let r of result.messages) {
        let avatarsrc = getAvatarURL(r.idType, r.id);
        let date = new Date(r.timestamp).toLocaleDateString();

        footer.insertAdjacentHTML('beforebegin', `
          <section class="msg shadow-sm">
            <header>
              <img class="avatar" src="` + avatarsrc + `">
              <span class="author">` + r.name + `</span>
              <time>` + date + `</time>
            </header>
            <p>
              ` + r.content + `
            </p>
          </section>
        `);
      }

      footer.innerText = result.ended ?
        loadedIndex != 0 ? '到底啦' : '留言板是空的' : '';
    });
}