#!/bin/bash

(
  cd app/template || exit
  find . \( -name "*.js" -or -name "*.css" \) -type f -print0 |
    parallel -0 esbuild {} --minify --outfile=../static/{}
)