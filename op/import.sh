#!/bin/bash

set -e

get() {
  LICENSE=$1
  URL=$2$3
  FILENAME=$3

  wget $URL -O $FILENAME

  if [ $LICENSE != '_' ]; then
    if [ $LICENSE == 'MIT' ]; then
      LICENSE_TEXT='// @license magnet:?xt=urn:btih:d3d9a9a6595521f9666a5e94cc830dab83b65699&dn=expat.txt MIT'
    fi

    LICENSE_END='// @license-end // @preserve'

    if ! (diff <(head -n1 $FILENAME) <(echo $LICENSE_TEXT) >/dev/null); then
      sed -i -e "1i\\$LICENSE_TEXT" -e "\$a\\$LICENSE_END" $FILENAME
    fi
  fi
}

get_s() {
  URL=$1$2
  FILENAME=$2

  wget $URL -O ../../static/ex/$FILENAME
}

(
  cd app/template/ex || exit
  mkdir -p ../../static/ex/fonts components

  (
    get MIT https://unpkg.com/bootstrap@5.0.2/dist/js/ bootstrap.bundle.min.js &
    get _ https://unpkg.com/bootstrap-material-design@4.1.3/dist/css/ bootstrap-material-design.min.css && {
      sed -i 's/-webkit-text-size-adjust/text-size-adjust/g' bootstrap-material-design.min.css
    } &

    get _ https://unpkg.com/prismjs@1.29.0/themes/ prism-solarizedlight.min.css &
    get _ https://unpkg.com/prismjs@1.29.0/plugins/line-highlight/ prism-line-highlight.min.css &
    get MIT https://unpkg.com/prismjs@1.29.0/components/ prism-core.min.js &
    get MIT https://unpkg.com/prismjs@1.29.0/plugins/autoloader/ prism-autoloader.min.js &
    get MIT https://unpkg.com/prismjs@1.29.0/plugins/line-highlight/ prism-line-highlight.min.js &
    wait
  )

  (
    get MIT https://unpkg.com/prismjs@1.29.0/ components/prism-c.min.js &
    get MIT https://unpkg.com/prismjs@1.29.0/ components/prism-clike.min.js &
    get MIT https://unpkg.com/prismjs@1.29.0/ components/prism-cpp.min.js &
    get MIT https://unpkg.com/prismjs@1.29.0/ components/prism-haskell.min.js &
    get MIT https://unpkg.com/prismjs@1.29.0/ components/prism-yaml.min.js &

    get _ https://unpkg.com/katex@0.16.7/dist/ katex.min.css &
    get MIT https://unpkg.com/katex@0.16.7/dist/ katex.min.js &
    wait
  )

  (
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_AMS-Regular.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Caligraphic-Bold.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Caligraphic-Regular.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Fraktur-Bold.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Fraktur-Regular.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Main-Bold.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Main-BoldItalic.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Main-Italic.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Main-Regular.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Math-BoldItalic.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Math-Italic.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_SansSerif-Bold.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_SansSerif-Italic.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Script-Regular.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Size1-Regular.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Size2-Regular.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Size3-Regular.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Size4-Regular.woff2 &
    get_s https://unpkg.com/katex@0.16.7/dist/ fonts/KaTeX_Typewriter-Regular.woff2 &
    wait
  )

  (
    get MIT https://unpkg.com/ansi_up@5.1.0/ ansi_up.js &

    get MIT https://unpkg.com/blueimp-md5@2.19.0/js/ md5.js &
    wait
  )
)
