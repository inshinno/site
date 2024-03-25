---
branch: 简介
index_type: about
lang: zh-Hans
title: hello
date: 2021-1-27
---

<img src="v1/112075918_p58.webp" id="reimu-sticker" alt="霊夢" title="pid=112075918" />

id: strear_ovo <span lang="ja">「せりあ」</span>

<!-- <div class="object-frame" id="programming-languages"></div> -->

<!-- 📬 -->

* email `fgerne@jro.qr`<small><nobr>（回转 13 位）</nobr></small>
* PGP 公钥 [`A70797ABF6FCDF60`](https://keys.openpgp.org/search?q=9A89B6E09226DC1C430A54A5A70797ABF6FCDF60)<small><nobr>（2024–2026）</nobr></small>

<!-- 📻 -->

* 电台呼号 `BH4GUC`

<!-- 🧸 -->

<div class="id-links">
  <a href="https://www.instagram.com/strear_ovo" type="button">
    <span>Instagram&ensp;<small>strear_ovo</small></span>
  </a>
  <a href="https://space.bilibili.com/38105178" type="button">
    <span>bilibili&ensp;<small>uid: 38105178</small></span>
  </a>
  <a href="https://github.com/strear" type="button">
    <span>GitHub&ensp;<small>strear</small></span>
  </a>
</div>

<!-- --- -->

<!-- <p> -->
<!-- <img src="/about/assets/index/v1/tongji.svg" alt="同济大学" style="height:1.5em"> -->
<!-- <img src="/about/assets/index/v1/bytedance.svg" alt="字节跳动" style="height:1.5em"> -->
<!-- <img src="/about/assets/index/v1/huawei.svg" alt="华为" style="height:1.5em"> -->
<!-- </p> -->

<style>
  #reimu-sticker {
    margin: auto;
    width: 16rem;
    max-width: 80%;
  }
  
  #ribbon-mark {
    height: calc(.5rem * (sin(3deg) * 6 + cos(3deg) * 1));
  }

  article.typeset blockquote p {
    text-indent: 0;
  }

  @media(min-width:769px) {
    #reimu-sticker {
      float: inline-end;
      max-width: 50%;
      margin-inline-end: -1.6rem;
      margin-bottom: 1rem;
    }
  }
</style>

<!-- <script>
  const ccConsolePrompt = window['ccConsolePrompt']

  console.group(...ccConsolePrompt(
    '执行 `helloNeko()` 函数，可以显示一只小猫。🐱',
  ));
  console.info(...ccConsolePrompt(
    '由 https://webneko.net/ 提供。',
  ));
  console.info(...ccConsolePrompt(
    '注意：WebNeko 插件来自 2004 年，使用了较旧的代码风格，可能导致高 GPU 占用。',
  ));
  console.groupEnd();

  function helloNeko() {
    if (window.Neko != null) {
      throw new Error('Neko 已存在，不能重复创建。')
    }

    const nest = document.createElement('span')

    nest.id = 'webneko-nest'
    nest.style.display = 'inline-block'
    nest.style.width = '32px'
    nest.style.height = '32px'

    document.querySelector('body>main>header>h1').appendChild(nest)

    window.nest = nest
    window.startNekoX = 'nest.offsetLeft'
    window.startNekoY = 'nest.offsetTop'
    window.NekoType = 'blue'

    const loadScript = (src) => new Promise((resolve, reject) => {
      const s = document.createElement('script')
      s.src = src
      s.onload = resolve
      s.onerror = reject
      document.head.appendChild(s)
    })

    const preservedWriteFunc = document.write
    document.write = (markup) => {
      // Work around the usage in the original script
      document.body.insertAdjacentHTML('beforeend', markup)
    }

    loadScript('https://webneko.net/n20171213.js').then(() => {
      document.write = preservedWriteFunc
      window.startANeko()
    })
  }
</script> -->

<!-- <script>
  const langView = document.getElementById('programming-languages')
  const langList = [
    ['Assembly', '054ada', 'ibm', 'white'],
    ['C', '3a4b5e', 'c', 'a8b9cc'],
    ['C++', '00599c', 'c++', 'white'],
    ['C#', '239120', 'c-sharp', 'white'],
    // ['Go', '00add8', 'go', 'white'],
    ['Haskell', '5d4f85', 'haskell', 'white'],
    ['Java', '007396', 'java', 'white'],
    ['JavaScript', '4a3200', 'javascript', 'f7df1e'],
    ['Kotlin', '0095d5', 'kotlin', 'white'],
    ['LaTeX', '008080', 'latex', 'white'],
    ['Python', '3776ab', 'python', 'white'],
    ['Rust', '000000', 'rust', 'white'],
    ['Scala', 'dc322f', 'scala', 'white'],
    ['Shell Script', '4eaa25', 'gnu-bash', 'white'],
    ['Verilog', 'e01f27', 'xilinx', 'white']
  ]

  for (const [lang, color, logo, logoColor] of langList) {
  	langView.insertAdjacentHTML('beforeend', 
  	  '<img src="https://img.shields.io/badge/'
  	  + window.encodeURIComponent(lang)
  	  + '-%23' + color + '.svg?&amp;style=flat&amp;logo='
  	  + window.encodeURIComponent(logo) + '&amp;logoColor=' + logoColor
  	  + '" alt="' + lang + '"> '
  	)
  }
</script> -->