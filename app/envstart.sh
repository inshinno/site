#!/bin/bash

redis-server --port 1502&

export PYTHONPYCACHEPREFIX="/tmp/pycache"
export FORWARDED_ALLOW_IPS=`getent hosts outside | awk '{ print $1 }'`
export TIMEOUT=600

cd server
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:80