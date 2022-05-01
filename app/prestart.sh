#!/bin/sh
redis-server --port 1502&

export PYTHONPYCACHEPREFIX="/tmp/pycache"
export TIMEOUT=600