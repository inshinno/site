#!/bin/bash

DIRNAME=$(dirname $(realpath ${BASH_SOURCE[0]}))

(
    cd $DIRNAME/../frontend/src/webstatic
    rm -rf ../../serve/html
    mkdir -p ../../serve/html
    pnpm build
)

(
    cd $DIRNAME/../frontend/src/assets/collect
    node ./librejs.js
)

(
    cd $DIRNAME/../frontend/src/template/i18n
    rm -rf ../../../serve/i18n
    mkdir -p ../../../serve/i18n
    ./build.sh ../../../serve/i18n
)
