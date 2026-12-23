# Auto-update

Nothing in this repository updates on its own. Every image is pinned — to a
version tag, or to a digest where upstream publishes no version (monica,
the Arch and Fedora toolboxes, mdrop, two of immich's) — and `check.py` refuses
a unit with `AutoUpdate=` or a floating tag (`latest`, `main`, a bare major like
`16` or `17-alpine`). Rule 9 of the [conventions](./conventions.md).

## Where the version lives

An app's own image that follows a GitHub release has **no tag in the repository**:

```
# apps/memos/memos.container
Image=docker.io/neosmemo/memos
# apps/memos/app.json, under "units"
"memos": { "image": "{version}" }              # or v{version}, {version}-alpine, {version:2} ...
```

`qh` fills the template with the latest release when it installs, and writes the result where
only that host sees it — a Quadlet drop-in, `memos.container.d/10-image.conf`, with an
`Image=repo:tag@sha256:...` and a `# was:` line for the one it replaced. The host still runs a pinned,
known version, and `systemctl cat memos` shows it; the repository never needs a bump for it. The digest is the one
of what was pulled (the multi-arch index): a tag can be rewritten in the registry, the digest cannot, so a restart
on another day runs the same bytes. A pin written before this has the tag only, until the next version change.

```bash
qh <app> --update --apply            # re-copies the unit; keeps the version pinned on the host
qh <app> --update --latest --apply   # also moves each image to its latest release
qh <app> --update --latest --major --apply   # ...including a jump to a new major
qh-updates --host                    # what runs here, against what upstream released
```

A major jump is held back unless you say so: the release notes are read first (see below). A
host installed before versions left the repository keeps running what it ran: the first
`--update` writes the tag it finds on the installed unit into the drop-in. To go back, put
the tag you want in `Image=` of the drop-in and restart.

What keeps its tag in the unit — and is moved by a commit — is an image that is NOT the app's
own release: a database or cache pinned to what the app's compose validates (`upstream`
`compose:` or `-`), a distro image tracked on the registry (`registry:`), and anything pinned
by digest.

```bash
qh-updates                     # what is behind, against each project's own release page
qh-updates --bump --apply      # for those: rewrites Image=
qh <app> --update --apply      # puts it on the host
```

## Why nothing updates on its own

- **The version on the host is the version in the repository.** With a pinned
  tag, the unit and the README say what is running. With `latest` the answer is
  whatever was pushed last, on a schedule nobody chose.
- **Upstream decides what a floating tag means.** gluetun's `latest` is built
  from its main branch, not from its releases: moving it to `v3.41.3` changed the
  build, not just the name. Postgres's `16` moves with every minor release.
- **Some updates have to be read first.** A schema migration with no way back, a
  renamed variable, a default that deletes data — Gitea 28 removes Actions runs
  older than 400 days unless told otherwise. The release notes are read before
  the bump, not after the container restarted into it.
- **Rollback was never a safety net.** `AutoUpdate=registry` only rolls back a
  container whose healthcheck fails; an app that starts and is quietly wrong
  stays on the new version.

## On one host only

The repository does not carry it. A host that wants it for one service edits
its own copy of the unit — a floating tag plus `AutoUpdate=registry`, and
`systemctl --user enable --now podman-auto-update.timer` once — and
`qh <app> --update` lists that edit before it would overwrite it.

## Held on purpose

Some images are not on the latest release, and not by accident:

- **karakeep-meilisearch** is pinned to the version karakeep's own `docker-compose` validates, not to Meilisearch's
  upstream. A newer Meilisearch can need a re-index the app does not know about.
- **any-sync-bundle-mongo44** stays on MongoDB 4.4 on purpose: it is the version for a CPU without AVX (5.0 and later need it), which the
  upstream compose keeps as a commented alternative. `upstream` is `-`: no newer release is the point.
- **zabbix-postgres** stays on the major the official compose validates, not the newest Postgres: a major of the
  database is its own migration.
- **paperless-ngx-postgres** (the PostgreSQL option) stays on the major the official `postgres-tika` compose validates
  (18), the Alpine variant, for the same reason as zabbix-postgres.
- **linkwarden-postgres** and **linkwarden-meilisearch** stay on what the official `docker-compose` validates (PostgreSQL 16, Alpine;
  Meilisearch v1.13.3), not on the newest of each: a major of the database is its own migration, and a newer Meilisearch can
  need a re-index the app does not know about.
- **docmost-postgres** and **docmost-redis** stay on the majors the official `docker-compose` validates (PostgreSQL 18, Redis 8): a major
  of the database is its own migration.
- **wikijs-postgres** stays on the major the project's own dev compose uses (PostgreSQL 18; the app needs 17 or later): a major of the
  database is its own migration.
- **firefly-iii-mariadb** and **firefly-iii-cron** stay on what the project's own `docker-compose` uses (MariaDB's LTS line, here `11.8`;
  the `alpine` cron): a major of the database is its own migration. **ghostfolio-postgres** stays on PostgreSQL 15, the major its compose validates.
- **nocodb-postgres** and **nocodb-redis** stay on the majors the project's production `docker-compose` validates (PostgreSQL 17, Redis 7): a major
  of the database is its own migration.
- **penpot-postgres**, **penpot-valkey** and **penpot-mailpit** stay on what the project's `docker-compose` ships (PostgreSQL 15, Valkey 8.1, Mailpit v1, here pinned to `15.20-alpine`, `8.1.12` and `v1.34.1`): the database does not take a major jump without a dump and restore, and Valkey and Mailpit follow the compose.
- **librechat-mongodb**, **librechat-meilisearch** and **librechat-vectordb** stay on what the project's `docker-compose.yml` ships (MongoDB 8.0.20, Meilisearch v1.35.1 and PostgreSQL 15 with pgvector 0.8.0): a major jump of the database needs a dump and restore, and the pgvector build has to match the Postgres major. **librechat-admin-panel** and **librechat-rag-api** are pinned by hand (`1.1.0`, `v0.9.1`) because the compose uses `latest` for both.
- **invoiceninja** (nginx), **invoiceninja-mysql** and **invoiceninja-redis** stay on what the project's `dockerfiles` compose ships (nginx, MySQL 8 and Redis; here pinned to `1.30.8-alpine-slim`, `8.4.13` and `8.12.0-alpine`): a MySQL major needs a dump and restore. The app's image follows the release.
- **kimai-mysql** stays on the MySQL line the project's compose uses (8.x; pinned to `8.4.13`, the LTS after the compose's `8.3`): a major needs a dump and restore. The app's image follows the release (the official one by default, the linuxserver.io one if chosen).
- **romm-mariadb** stays on the MariaDB line the other apps here use (`11.8`; the project's compose says `latest`): a major needs a dump and restore. The app's image follows the release.
- **listmonk** is pinned to v6.2.0, the last stable release: GitHub's "latest" points to a 7.0.0 beta that is not flagged as a prerelease. **listmonk-postgres** stays on the major the official compose validates (PostgreSQL 17, Alpine).
- **chatwoot-postgres** and **chatwoot-redis** follow the official compose (PostgreSQL 16 with pgvector, Redis); **twenty-postgres** and **twenty-redis** too (PostgreSQL 16, Redis 8). **twenty** carries its tag in the unit: GitHub's "latest" release there is often the SDK's (`sdk/v...`).
- **plane-postgres**, **plane-redis**, **plane-rabbitmq** and **plane-minio** stay on what Plane's `docker-compose` ships (PostgreSQL 15.7, Valkey 7.2.11, RabbitMQ 3.13.6 and `pgsty/silo` by digest): update them together with what that compose says.
- **seafile** stays on the **13.0** line (the project's documentation `latest`); 14.0 is out and has a slightly different compose, so it is a deliberate step, with the release notes and a backup. **seafile-mariadb** stays on the compose's `10.11`, and **seafile-redis** follows the Redis the other apps here use.
- **planka-postgres** stays on PostgreSQL 16 (the compose's), **umami-postgres** on 15 (the compose's), **mattermost-postgres** on 18 (the compose's `POSTGRES_IMAGE_TAG`), and **odoo-postgres** on 17, because Odoo 20 needs 16 or newer (the image's documentation still shows 15): a PostgreSQL major needs a dump and restore. **wordpress-mysql** stays on MySQL 8.4 (LTS). **odoo** and **wordpress** keep their tag in the unit (the registry's date-stamped Odoo build and the WordPress `-apache` tag), so they move with `qh-updates --bump`.
- **postiz-redis** follows Valkey, not the Redis 7.2 of Postiz's compose, so there is no compose to compare against;
  the registry is the reference, taking the newest Valkey on the same Alpine-suffixed tag.
- **anki** has no official image. The one used is built from the Dockerfile in Anki's repository by a third party, on
  its own schedule, so it lags Anki's releases; the registry's tag list is the reference.
- **toolbx-arch** has only `latest`, so it is pinned by digest and moved by hand; **toolbx-fedora** uses
  `registry:latest`, because Fedora numbers its prereleases too and publishes the stable release, the branched one
  and rawhide side by side, so the highest number is not the stable one.
- **diskover** is pinned to build `v2.3.5-ls253`, the last of the linuxserver.io image on Python 3.12: from `ls254` the crawler dies on Python 3.14
  (`pkgutil.get_loader` is gone). `upstream` is `-`; move it up only when the image works again. **diskover-elasticsearch** stays on 8.x, the
  only major Diskover supports.
- **baikal** is on the community image `ckulka/baikal` `0.10.1-nginx`: it stops at Baikal 0.10.1 while Baikal's own latest is 0.13.1, and there is no
  newer image to follow. `upstream` is `-`.
