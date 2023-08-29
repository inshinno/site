---
branch: strear 的主页
index_type: articles
lang: zh-Hans
title: strear 的主页
navigators:
  - label: ["2021–2023", "."]
  - sublayers
  - label: ["more"]
  - link: ["ascii player", "/ax/saam"]
  - link: ["daily blog", "https://strear.gitlab.io"]
articles:
  - as-texture-of-raindrops-or-stars
  - the-little-tree-gakuen
  - agnosticism-pedagogy
  - winter-boat
  - twenty-week-travels
---

<section class="poem" lang="en-US"></section>

来自西兴的问候~  

陇 ICP 备 2020004289 号  
[版权和隐私说明](/about/terms)

<style>
  .poem {
    font-size: .68rem;
    word-spacing: .12rem;
    margin-bottom: 2rem;
    margin-inline-end: max(-4rem, calc(1.6rem - var(--page-margin)));
  }

  .poem h6 {
    font-size: 1rem;
    font-weight: normal;
    margin-block: .5rem;
  }

  .poem p {
    margin-block: 0 .8rem;
    white-space: pre-wrap;
  }
</style>

<script>
  // @license http://www.jclark.com/xml/copying.txt Expat
  const base = location.origin + location.pathname + 'assets/index/poem';
  const ccConsolePrompt = window['ccConsolePrompt']
  
  console.group(...ccConsolePrompt(
    '直接执行 `newPoem()` 函数，可以切换侧边栏中的诗。',
  ));
  console.log(...ccConsolePrompt(
    '选自米沃什 (Czeslaw Milosz) 整理的诗集《明亮事物之书》(*A Book of Luminous Things*) 中的一部分。',
  ));
  console.log(...ccConsolePrompt(
    `所有诗的列表位于 \`${base}/list.txt\`，列表中的序号也可以作为以上函数的参数。`,
  ));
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
        const decoder = new TextDecoder("utf-8");
        const s = decoder.decode(r.value);
        const header = s.substr(0, s.indexOf('\n\n')).trim().split('\n');
        const content = s.substr(s.indexOf('\n\n')).trim().split('\n\n');

        const metadata = new Map([
          ['author', 'Author:'],
          ['yobd', 'Year of birth & death:'],
          ['title', 'Title:'],
          ['srclang', 'Source language:'],
          ['translator', 'Translator:']
        ]);

        for (const entry of header) {
          for (const field of metadata) {
            if (entry.startsWith(field[1])) {
              metadata.set(field[0], entry.substring(field[1].length).trim());
              break;
            }
          }
        }

        const poemField = document.querySelector('.poem');
        poemField.innerHTML =
          '<header><p>' + metadata.get('author') +
          ' (' + metadata.get('yobd') + ')</p>' +
          '<h6>' + metadata.get('title') + '</h6></header>';

        for (const paragraph of content) {
          const e = document.createElement('p');
          e.innerHTML = paragraph;
          poemField.appendChild(e);
        }

        if (metadata.get('translator') != 'Translator:') {
          poemField.innerHTML +=
            '<footer><p><i>Translated from the '
            + metadata.get('srclang') + ' by '
            + metadata.get('translator') + '</i></p></footer>';
        }
      });

    return `new poem: ${target}`
  }

  newPoem();
  // @license-end
</script>

<a rel="me" href="https://wxw.moe/@strear" style="display:none">Mastodon verification</a>