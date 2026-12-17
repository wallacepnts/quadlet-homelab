#!/bin/sh
# The image's storage folders and data files go to the volume; nothing that exists there is overwritten.
cp -rn /var/www/html/storage/. /storage/
