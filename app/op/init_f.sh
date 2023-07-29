#!/bin/bash

DIRNAME=$(dirname $(realpath ${BASH_SOURCE[0]}))

source $DIRNAME/init_mir.sh

install parallel
install gettext
install file

install npm

npm config set registry https://registry.npmmirror.com
npm install --global pnpm

(
    cd $DIRNAME/../frontend/src/webstatic
    pnpm i
)

(
    cd $DIRNAME/../frontend/src/assets/brew
    ./make.sh init
)