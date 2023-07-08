#!/bin/bash

DIRNAME=$(dirname $(realpath ${BASH_SOURCE[0]}))

install() {
  (dpkg -l $1 > /dev/null) || (apt install -y $1)
}

install parallel
install gettext
install file

(
    cd $DIRNAME/../frontend/src/webstatic
    pnpm i
)

(
    cd $DIRNAME/../frontend/src/assets/brew
    ./make.sh init
)