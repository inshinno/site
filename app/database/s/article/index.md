<section class="poem" lang="en-US"></section>

来自黄渡的问候~  
[萌 ICP 备 20210397 号](https://icp.gov.moe/?keyword=20210397) ![萌备图标](moeicp.svg)

陇 ICP 备 2020004289 号  
[版权和隐私说明](/s/about/terms)

<style>
  .poem {
    font-size: .52rem;
    word-spacing: .12rem;
    max-width: 192pt;
    margin-bottom: 2rem;
  }

  .poem p {
    margin: 0 0 .8rem 0;
  }
</style>

<script>
  const travellingButton = `
    <!-- <a class="btn btn-sm" href="https://travellings.link">🚇 开往</a> -->
  `;
  document.getElementById('cc-nightswitch')
    .insertAdjacentHTML('afterend', travellingButton);
</script>

<script>
  const base = '/s/res/article/index';
  const styleInlineCode = (
    'font-weight:400;font-family:SFMono-Regular,Menlo,' +
    'Monaco,Consolas,Liberation Mono,monospace;font-size:8pt;' +
    'border:.125rem solid #79949413;border-radius:2pt;' +
    'padding-inline:.125rem;background:#acb6c118'
  );

  console.group(
    '直接执行 %cnewPoem()%c 函数，可以切换侧边栏中的诗。',
    styleInlineCode, ''
  );
  console.log(
    '选自米沃什 (Czeslaw Milosz) 整理的诗集《明亮事物之书》(%cA Book of Luminous Things%c) 中的一部分。',
    'font-style:italic', ''
  );
  console.log(
    `所有诗的列表位于 %c${base}/list.txt%c 路径，列表中的序号也可以作为以上函数的参数。`,
    styleInlineCode, ''
  );
  console.groupEnd();

  function newPoem(
    target = Math.floor(Math.random() * 66) + 1
  ) {
    if (isNaN(target)) {
      document.querySelector('.poem').innerHTML = '';
      return;
    }

    fetch(`${base}/${target}.txt`)
      .then(r => {
        if (!r.ok) throw new Error('Failed to fetch poem');
        return r.body;
      })
      .then(r => r.getReader().read())
      .then(r => {
        let decoder = new TextDecoder("utf-8");
        let s = decoder.decode(r.value);
        let header = s.substr(0, s.indexOf('\n\n')).trim().split('\n');
        let content = s.substr(s.indexOf('\n\n')).trim().split('\n\n');

        let metadata = new Map([
          ['author', 'Author:'],
          ['yobd', 'Year of birth & death:'],
          ['title', 'Title:'],
          ['srclang', 'Source language:'],
          ['translator', 'Translator:']
        ]);

        for (const entry of header) {
          for (const field of metadata) {
            if (entry.startsWith(field[1])) {
              metadata.set(field[0],
                entry.substring(field[1].length).trim());
              break;
            }
          }
        }

        let poemField = document.querySelector('.poem');
        poemField.innerHTML =
          '<header><p>' + metadata.get('author')
          + ' (' + metadata.get('yobd') + ')</p>'
          + '<h6>' + metadata.get('title') + '</h6></header>';

        for (const paragraph of content) {
          let e = document.createElement('p');
          e.innerHTML = paragraph;
          e.style.whiteSpace = 'pre-wrap';
          poemField.appendChild(e);
        }

        if (metadata.get('translator') != 'Translator:') {
          poemField.innerHTML +=
            '<footer><p><i>Translated from the '
            + metadata.get('srclang') + ' by '
            + metadata.get('translator') + '</i></p></footer>';
        }
      });
  }

  newPoem();
</script>