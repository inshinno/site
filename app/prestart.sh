#!/bin/bash

mkdir -p /app-objects/certs/srv
mkdir -p /app-objects/database/c/pub
mkdir -p /app-objects/database/c/priv
mkdir -p /app-objects/database/c/we
mkdir -p /app-objects/database/m/234bot
mkdir -p /app-objects/database/m/msgboard

if [ ! -s /app-objects/database/m/msgboard/index.json ]; then
  echo '{"0": 0}' > /app-objects/database/m/msgboard/index.json
fi

APT_READY=0
apt_update() {
  if [ -n $APT_READY ]; then
    sed -i 's@http://deb.debian.org@https://mirrors.ustc.edu.cn@g' /etc/apt/sources.list
    sed -i 's@http://security.debian.org@https://mirrors.ustc.edu.cn@g' /etc/apt/sources.list
    apt update
  fi
  APT_READY=1
}
install() {
  (dpkg -l $1 > /dev/null) || (apt_update; apt install -y $1)
}

install silversearcher-ag
install imagemagick
install redis

pip install -i https://mirrors.ustc.edu.cn/pypi/web/simple -r srv/requirements.txt

redis-server --port 1502&

export PYTHONPYCACHEPREFIX="/tmp/pycache"
export FORWARDED_ALLOW_IPS=`getent hosts outside | awk '{ print $1 }'`
export TIMEOUT=600