#!/bin/sh
set -eu

psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" --set=pw="$AUTHZED_DATABASE_PASSWORD" <<'SQL'
CREATE ROLE spicedb LOGIN PASSWORD :'pw';
CREATE DATABASE spicedb OWNER spicedb;
SQL
