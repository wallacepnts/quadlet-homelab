#!/bin/sh
# What the project's setup guide runs by hand, once, after 50-laravel-automations.sh has made the tables.
cd /var/www/html || exit 1
done_mark=/storage/.qh-first-run
[ -f "$done_mark" ] && exit 0
php artisan instance:actor &&
{ [ -f /storage/oauth-private.key ] || php artisan passport:keys; } &&
php artisan import:cities > /dev/null &&
php artisan passport:client --personal --name=Pixelfed --no-interaction > /dev/null &&
touch "$done_mark"
