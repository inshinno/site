#!/bin/sh

rm -rf ../../../serve/i18n

find . -type f -name '*.po' | \
parallel -j 8 'mkdir -p $(dirname ../../../serve/i18n/{.}.mo) && msgfmt -o ../../../serve/i18n/{.}.mo {}'

wait