#!/bin/sh

nginx -t || (
  sed -i 's/dl-cdn.alpinelinux.org/mirrors.ustc.edu.cn/g' /etc/apk/repositories
  apk del nginx nginx-mod\*
  apk add nginx nginx-mod-http-headers-more nginx-mod-http-brotli
  mkdir -p /tmp/nginx/cache
  rm -rf /etc/nginx/http.d/default.conf
  # manually check out what's new in the configuration before removing
  # rm -rf /etc/nginx/**/*.apk-new
)

nginx -g 'daemon off;'