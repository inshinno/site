#!/bin/bash

DIRNAME=$(dirname $(realpath ${BASH_SOURCE[0]}))

(
    cd $DIRNAME/../frontend/src/webstatic
    rm -rf ../../serve/html/*
    pnpm build
    node librejs.js
)

(
    cd $DIRNAME/../frontend/src/template/i18n
    rm -rf ../../serve/i18n/*
    ./build.sh
)
