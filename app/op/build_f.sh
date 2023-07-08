#!/bin/bash

DIRNAME=$(dirname $(realpath ${BASH_SOURCE[0]}))

(
    cd $DIRNAME/../frontend/src/webstatic
    rm -rf ../../serve/*
    pnpm build
    node librejs.js
)

(
    cd $DIRNAME/../frontend/src/template/i18n
    ./build.sh
)
