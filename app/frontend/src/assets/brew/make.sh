#!/bin/bash

if [ "$1" == "init" ]; then
  pip install fonttools brotli
fi

python3 -c 'f="unifont.txt";t="".join(sorted(set(open(f,"r").read())));open(f,"w").write(t)'

pyftsubset unifont_jp-15.0.06.ttf --output-file="out/unifont_jp.min.woff2" \
  --flavor="woff2" --text-file=unifont.txt \
  --layout-features="*"
