#!/bin/sh

find . -type f -name '*.po' | \
parallel -j 8 --plus "mkdir -p \"$1/{+/}\" && msgfmt -o \"$1/{.}.mo\" \"{}\""

wait
