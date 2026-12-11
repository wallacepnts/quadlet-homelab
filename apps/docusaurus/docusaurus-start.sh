#!/bin/sh
set -e
seed=/usr/share/docusaurus-seed
# a mounted folder that is empty gets the example; the two files go into /site/config
for p in docs blog src static; do
  if [ -z "$(ls -A "/app/$p" 2>/dev/null)" ]; then
    cp -a "$seed/$p/." "/app/$p/"
  fi
done
for f in docusaurus.config.js sidebars.js; do
  [ -e "/site/config/$f" ] || cp -a "$seed/$f" "/site/config/$f"
done
cd /app
exec npm start -- --host 0.0.0.0 --port 3000 --no-open
