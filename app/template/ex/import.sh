#!/bin/bash

get() {
  LICENSE=$1
  URL=$2$3
  FILENAME=$3

  wget -N $URL -O $FILENAME

  if [ $LICENSE != '_' ]; then

    if [ $LICENSE == 'MIT' ]; then
      LICENSE_TEXT='/*!\n  @licstart The following is the entire license notice for the JavaScript code in this page.\n  Copyright\n  MIT License\n  Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the \"Software\"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.\n  @licend The above is the entire license notice for the JavaScript code in this page.\n*/'
    fi

    if ! (diff <(head -n2 $FILENAME) <(echo -e '/*!\n  @licstart') >/dev/null); then
      sed -i "1i\\$LICENSE_TEXT" $FILENAME
    fi
  fi
}


get_s() {
  URL=$1$2
  FILENAME=$2

  wget -N $URL -O ../../static/ex/$FILENAME
}

mkdir -p ../../static/ex/fonts

get MIT https://unpkg.com/bootstrap@5.0.2/dist/js/ bootstrap.bundle.min.js &
get _ https://unpkg.com/bootstrap-material-design@4.1.3/dist/css/ bootstrap-material-design.min.css &

get _ https://unpkg.com/prismjs@1.29.0/themes/ prism-solarizedlight.css &
get MIT https://unpkg.com/prismjs@1.29.0/components/ prism-core.min.js &

(
  get MIT https://unpkg.com/prismjs@1.29.0/plugins/autoloader/ prism-autoloader.min.js

  PRISM_INJECT="Prism.plugins.autoloader.languages_path='https://unpkg.com/prismjs@1.29.0/components/';"
  grep -q $PRISM_INJECT prism-autoloader.min.js || sed -i "\$a\\$PRISM_INJECT" prism-autoloader.min.js
)&

get _ https://unpkg.com/katex@0.16.2/dist/ katex.min.css &
get MIT https://unpkg.com/katex@0.16.2/dist/ katex.min.js &

get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_AMS-Regular.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Caligraphic-Bold.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Caligraphic-Regular.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Fraktur-Bold.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Fraktur-Regular.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Main-Bold.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Main-BoldItalic.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Main-Italic.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Main-Regular.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Math-BoldItalic.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Math-Italic.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_SansSerif-Bold.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_SansSerif-Italic.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Script-Regular.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Size1-Regular.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Size2-Regular.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Size3-Regular.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Size4-Regular.woff2 &
get_s https://unpkg.com/katex@0.16.2/dist/ fonts/KaTeX_Typewriter-Regular.woff2 &

get MIT https://unpkg.com/ansi_up@5.1.0/ ansi_up.js &

get MIT https://unpkg.com/blueimp-md5@2.19.0/js/ md5.js &

wait
