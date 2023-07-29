#!/bin/bash

DIRNAME=$(dirname $(realpath ${BASH_SOURCE[0]}))

source $DIRNAME/init_mir.sh

install silversearcher-ag
install redis-server

(
    cd $DIRNAME/../server
    pip install -r ./requirements.txt
)

pip install uvicorn gunicorn