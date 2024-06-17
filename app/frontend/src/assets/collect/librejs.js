/* eslint-disable no-undef */
/* eslint-disable @typescript-eslint/no-var-requires */

const path = require('path')
const fs = require('fs')

const dist = path.resolve(__dirname, '../../../assets/dist')

const findFiles = (dir, ext, fileList = []) => {
  const files = fs.readdirSync(dir);
  for (const file of files) {
    const filePath = path.join(dir, file);
    const stat = fs.lstatSync(filePath);
    if (stat.isDirectory()) {
      findFiles(filePath, ext, fileList);
    } else if (path.extname(file).toLowerCase() === ext) {
      fileList.push(filePath);
    }
  }
  return fileList;
}

const sources = (
  [
    ...findFiles(dist, '.css'),
    ...findFiles(dist, '.js')
  ]
    .map(
      d => {
        d = path.relative(dist, d)

        let sources
        try {
          sources = (
            JSON.parse(fs.readFileSync(`${dist}/${d}.map`))
              .sources
              .map(s => s.replace(/webpack:\/\/.*?\/webpack/, '[webpack] '))
              .map(s => s.replace(/webpack:\/\/.*?\/\.\/node_modules\/(?:\.pnpm\/)?(@.*?\/.*?|.*?)\/.*/, '&lt;$1&gt;'))
              .map(s => s.replace(/webpack:\/\/(.*?)\/\./, '[$1] '))
          )
          sources = [...new Set(sources)].sort().join('<br>')
        } catch {
          sources = ''
        }

        return [
          sources,
          encodeURI(`/dist/${d}`),
          d.replace(/([a-f0-9]{4})([a-f0-9]{16})/gi, '<code>$1...</code>'),
          'MIT'
        ]
      }
    )
)

const licenses = {
  'MIT': '<a href=http://www.jclark.com/xml/copying.txt>Expat</a>',
  'GPLv3': '<a href="http://www.gnu.org/licenses/gpl-3.0.html">GNU-GPL-3.0-or-later</a>'
}

fs.writeFileSync(`${dist}/boot.htm`, [
  '<html lang=en><head><style>',
  'tr:nth-child(odd){background:aliceblue}',
  'td{vertical-align:top;line-height:1.5}',
  'td:nth-child(1){padding-left:1.5em;',
  'background:url(data:image/gif;base64,',
  'R0lGODlhFAAWAMIAAP/////Mmcz//5lmMzMzMwAAAAAAAAAAACH+TlRoaXMgYXJ0IGlzIGluIHRo',
  'ZSBwdWJsaWMgZG9tYWluLiBLZXZpbiBIdWdoZXMsIGtldmluaEBlaXQuY29tLCBTZXB0ZW1iZXIg',
  'MTk5NQAh+QQBAAACACwAAAAAFAAWAAADVCi63P4wyklZufjOErrvRcR9ZKYpxUB6aokGQyzHKxyO',
  '9RoTV54PPJyPBewNSUXhcWc8soJOIjTaSVJhVphWxd3CeILUbDwmgMPmtHrNIyxM8Iw7AQA7',
  ')left top no-repeat}',
  '</style></head><body>',
  '<table id=jslicense-labels1>',
  ...
  sources.map(
    ([sources, location, name, license]) => (
      '<tr>' +
      `<td><a href="${encodeURI(location)}">${name}</a></td>` +
      `<td>${licenses[license]}</td>` +
      `<td>${sources}</td>` +
      '</tr>'
    )
  ),
  '</table>',
  '</body></html>'
].join(''))
