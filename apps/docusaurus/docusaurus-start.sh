#!/bin/sh
set -e
seed=/usr/share/docusaurus-seed
# a mounted folder that is empty gets the example; the two files go into /site/config
for p in docs website/blog website/core website/pages website/static; do
  if [ -z "$(ls -A "/app/$p" 2>/dev/null)" ]; then
    cp -a "$seed/$p/." "/app/$p/"
  fi
done
for f in sidebars.json siteConfig.js; do
  [ -e "/site/config/$f" ] || cp -a "$seed/website/$f" "/site/config/$f"
done
cd /app/website
exec yarn start --host 0.0.0.0
