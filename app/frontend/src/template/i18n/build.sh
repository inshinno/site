#!/bin/sh

find . -type f -name '*.po' | \
parallel -j 8 "msgfmt -o \"$1/{.}.mo\" \"{}\""

wait
