#!/bin/bash

sed -i 's@http://deb.debian.org@http://mirrors.ustc.edu.cn@g' /etc/apt/sources.list.d/debian.sources
sed -i 's@http://security.debian.org@http://mirrors.ustc.edu.cn@g' /etc/apt/sources.list.d/debian.sources
apt update -y

apt install -y apt-transport-https ca-certificates

sed -i 's@http:@https:@g' /etc/apt/sources.list.d/debian.sources
sed -i 's@http:@https:@g' /etc/apt/sources.list.d/debian.sources
apt update -y

install() {
  (dpkg -l $1 > /dev/null) || (apt install -y $1)
}

install npm

npm config set registry https://registry.npmmirror.com
npm install --global pnpm

install python3-pip

pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
pip config set global.break-system-packages true
