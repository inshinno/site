#!/bin/bash

DIRNAME=$(dirname $(realpath ${BASH_SOURCE[0]}))

install() {
  (dpkg -l $1 > /dev/null) || (apt install -y $1)
}

install silversearcher-ag
install redis-server

(
    cd $DIRNAME/../server
    pip install -r ./requirements.txt
)

pip install uvicorn gunicorn