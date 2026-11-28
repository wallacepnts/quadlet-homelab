#!/bin/sh
set -eu

export PGPASSWORD="$POSTGRES_PASSWORD"
psql_admin() { psql -h db -U supabase_admin -d postgres -v ON_ERROR_STOP=1 "$@"; }

echo "waiting for the storage schema"
n=0
until [ "$(psql_admin -Atc "select to_regclass('storage.buckets') is not null" 2>/dev/null || true)" = t ]; do
  n=$((n + 1)); [ "$n" -lt 90 ] || { echo "storage schema never appeared" >&2; exit 1; }
  sleep 2
done

for migration in /migrations/*.sql; do
  version=$(basename "$migration"); version=${version%%_*}
  done_already=$(psql_admin -Atc "select exists(select 1 from nuvio_migrations.schema_migrations where version = '$version')")
  [ "$done_already" = t ] && continue
  echo "applying $(basename "$migration")"
  psql_admin -f "$migration"
done

psql_admin -v "catalog_url=$DEFAULT_CATALOG_URL" <<'SQL'
INSERT INTO nuvio_private.instance_settings (key, value, updated_at)
VALUES ('default_catalog_url', :'catalog_url', now())
ON CONFLICT (key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at;
SQL

echo "waiting for the gateway"
n=0
until curl -fsS -o /dev/null "http://kong:8000/storage/v1/status" -H "apikey: $SERVICE_ROLE_KEY" 2>/dev/null; do
  n=$((n + 1)); [ "$n" -lt 60 ] || { echo "the gateway never answered" >&2; exit 1; }
  sleep 2
done

total=0; sent=0
for asset in /avatars/*.png; do
  [ -f "$asset" ] || continue
  name=$(basename "$asset"); total=$((total + 1))
  curl -fsSI -o /dev/null "http://kong:8000/storage/v1/object/public/avatars/$name" 2>/dev/null && continue
  curl -fsS -o /dev/null -X POST \
    -H "apikey: $SERVICE_ROLE_KEY" -H "Authorization: Bearer $SERVICE_ROLE_KEY" \
    -H "Content-Type: image/png" -H "Cache-Control: public, max-age=31536000, immutable" -H "x-upsert: true" \
    --data-binary "@$asset" "http://kong:8000/storage/v1/object/avatars/$name"
  sent=$((sent + 1))
done
echo "avatars: $total present, $sent uploaded"
touch /tmp/ready
exec sleep infinity
