# Hardening, as measured

**[🇧🇷 Leia em português](./pt-BR/endurecimento.md)**

What each image actually accepted, container by container. Rule 20 of the
[conventions](./conventions.md) says never to copy another service's hardening
block blindly — what an image tolerates is only found by testing it. This is
where those tests are kept, so the next person does not pay for them twice.

The first table is generated from the units, and [`check.py`](../check.py)
verifies it: a row that stops matching its `.container` fails the check. The
rest is knowledge no file can be asked for — an error message, a uid, a reason —
and is maintained by hand.

## Measured state

| Container | `ReadOnly` | Capabilities |
| --- | --- | --- |
| `ackee` | no | **none** |
| `ackee-mongodb` | yes | **none** + `User=999:999` |
| `activepieces` | no | 1 (`net_bind_service`) |
| `activepieces-postgres` | yes | **none** + `User=999` |
| `activepieces-redis` | yes | **none** + `User=999` |
| `activepieces-worker` | no | 1 (`net_bind_service`) |
| `actual` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `adguardhome` | yes | 1 (`net_bind_service`) |
| `adguardhome-sync` | yes | **none** |
| `adventurelog` | no | 5 (`chown`, `dac_override`, `net_bind_service`, `setgid`, `setuid`) |
| `adventurelog-db` | yes | **none** + `User=999` |
| `affine` | yes | **none** |
| `affine-postgres` | yes | **none** + `User=999` |
| `affine-redis` | yes | **none** + `User=999` |
| `agent-zero` | no | 3 (`net_bind_service`, `setgid`, `setuid`) |
| `airsonic-advanced` | no | 3 (`chown`, `setgid`, `setuid`) |
| `anchor` | yes | 6 (`chown`, `dac_override`, `fowner`, `kill`, `setgid`, `setuid`) |
| `anki` | yes | **none** + `UserNS=keep-id:uid=65532,gid=65532` |
| `any-sync-bundle` | yes | 2 (`dac_override`, `fowner`) |
| `any-sync-bundle-minio` | yes | **none** + `User=1000` |
| `any-sync-bundle-mongo` | yes | **none** + `User=999` |
| `any-sync-bundle-mongo44` | yes | **none** + `User=999` |
| `any-sync-bundle-redis` | yes | **none** + `User=999` |
| `apprise-api` | no | 4 (`chown`, `dac_override`, `setgid`, `setuid`) |
| `audiobookshelf` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `audiosilo` | no | 3 (`chown`, `setgid`, `setuid`) |
| `authentik` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `authentik-postgres` | yes | **none** + `User=70` |
| `authentik-worker` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) + `User=0` |
| `babybuddy` | no | 7 (`chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `baikal` | no | 5 (`chown`, `dac_override`, `net_bind_service`, `setgid`, `setuid`) |
| `beaverhabits` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `beets` | no | 3 (`chown`, `setgid`, `setuid`) |
| `bentopdf` | yes | **none** |
| `beszel` | yes | **none** |
| `beszel-agent` | yes | **none** |
| `beszel-agent-nvidia` | no | podman default |
| `bield` | yes | **none** + `UserNS=keep-id:uid=65532,gid=65532` |
| `bookorbit` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `bookorbit-kokoro` | no | **none** |
| `bookorbit-postgres` | yes | **none** + `User=999` |
| `calibre` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `calibre-web` | no | 3 (`chown`, `setgid`, `setuid`) |
| `calibre-web-automated` | yes | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `casa` | no | 6 (`chown`, `dac_override`, `fowner`, `kill`, `setgid`, `setuid`) |
| `catalogit` | yes | **none** + `User=101:101` |
| `blender` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `catalogit-api` | yes | **none** |
| `catalogit-mcp` | yes | **none** |
| `catalogit-postgres` | yes | **none** + `User=70` |
| `catalogit-silo` | yes | **none** + `User=1000:1000` |
| `changedetection` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `chaptarr` | no | 3 (`chown`, `setgid`, `setuid`) |
| `chaptarr-postgres` | yes | **none** + `User=70` |
| `checkmate` | yes | **none** |
| `checkmate-mongodb` | yes | **none** + `User=999:999` |
| `chibisafe` | no | 4 (`chown`, `kill`, `setgid`, `setuid`) |
| `collabora` | no | 1 (`sys_chroot`) |
| `convertx` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `cookcli` | yes | **none** + `UserNS=keep-id` |
| `cops` | no | 7 (`chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `copyparty` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `cups` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) |
| `dashbrr` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `dashbrr-postgres` | yes | **none** + `User=70` |
| `deck-lotus` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `diskover` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) + `User=0:0` |
| `diskover-elasticsearch` | no | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `docspace` | no | 6 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`, `sys_nice`) |
| `docspace-docs` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) |
| `docspace-mysql` | yes | **none** + `User=999:999` |
| `docspace-opensearch` | no | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `dokuwiki` | yes | **none** + `UserNS=keep-id:uid=33,gid=33` |
| `dossier` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `dossier-postgres` | yes | **none** + `User=70` |
| `draftila` | yes | **none** |
| `duckdns` | no | 3 (`chown`, `setgid`, `setuid`) |
| `ech0` | yes | **none** + `UserNS=keep-id:uid=10001,gid=10001` |
| `edentext` | yes | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `edentext-relay` | yes | **none** + `User=1000:1000` |
| `faster-whisper` | yes | **none** |
| `favicons` | yes | **none** + `UserNS=keep-id:uid=65534,gid=65534` |
| `favicons-renderer` | yes | **none** + `UserNS=keep-id:uid=65534,gid=65534` |
| `docuseal` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `doory` | yes | **none** |
| `doory-ai` | yes | **none** |
| `doory-api` | yes | **none** + `UserNS=keep-id:uid=10001,gid=10001` |
| `doory-mcp` | yes | **none** + `UserNS=keep-id:uid=10001,gid=10001` |
| `doory-postgres` | yes | **none** + `User=70` |
| `doory-redis` | yes | **none** + `User=999` |
| `doory-realtime` | yes | **none** + `UserNS=keep-id:uid=10001,gid=10001` |
| `donetick` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `dozzle` | yes | **none** + `User=1000` |
| `docker-android` | yes | **none** |
| `esphome` | yes | **none** + `UserNS=keep-id` |
| `excalidash` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `excalidash-backend` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `excalidash-backend-postgres` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `excalidash-postgres` | yes | **none** + `User=70` |
| `excaliself` | yes | **none** |
| `excaliself-postgres` | yes | **none** + `User=70` |
| `faved` | yes | 1 (`net_bind_service`) + `UserNS=keep-id:uid=33,gid=33` |
| `fcaptcha` | yes | **none** |
| `ferdium-server` | no | **none** |
| `filebrowser` | yes | **none** + `UserNS=keep-id` |
| `financial-dashboard` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `flexget` | no | 3 (`chown`, `setgid`, `setuid`) |
| `fmd-server` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `foldergram` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `folderhost` | yes | **none** |
| `forgejo` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `forgejo-postgres` | yes | **none** + `User=70` |
| `freshrss` | yes | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `freshrss-postgres` | yes | **none** + `User=70` |
| `frigate` | no | 5 (`chown`, `fowner`, `kill`, `setgid`, `setuid`) |
| `ghost` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `gitea` | no | 5 (`chown`, `dac_override`, `net_bind_service`, `setgid`, `setuid`) |
| `gitea-mysql` | yes | **none** + `User=999:999` |
| `gitea-postgres` | yes | **none** + `User=70` |
| `gitea-runner` | yes | **none** |
| `glances` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `glitchtip` | yes | **none** + `UserNS=keep-id:uid=5000,gid=5000` |
| `glitchtip-postgres` | yes | **none** + `User=70` |
| `glitchtip-valkey` | yes | **none** + `User=999` |
| `gotify` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `grafana` | yes | **none** + `UserNS=keep-id:uid=472,gid=472` |
| `grafana-postgres` | yes | **none** + `User=70` |
| `grav` | no | 7 (`chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `grimorio` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `hammer` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `headscale` | yes | **none** |
| `hermes-agent` | no | 6 (`chown`, `dac_override`, `fowner`, `kill`, `setgid`, `setuid`) |
| `heyform` | yes | **none** |
| `heyform-mongodb` | yes | **none** + `User=999:999` |
| `heyform-valkey` | yes | **none** + `User=999` |
| `hi-events` | no | 7 (`chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `hi-events-postgres` | yes | **none** + `User=70` |
| `hi-events-redis` | yes | **none** + `User=999` |
| `hishtory-server` | no | 3 (`chown`, `setgid`, `setuid`) |
| `holyarrs` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `home-assistant` | yes | **none** |
| `homebox` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `homebridge` | no | 5 (`chown`, `dac_override`, `kill`, `setgid`, `setuid`) |
| `homepage` | yes | **none** |
| `instagram-monitor` | yes | **none** + `UserNS=keep-id:uid=10001,gid=10001` |
| `immich` | yes | **none** + `UserNS=keep-id` |
| `immich-machine-learning` | yes | **none** + `UserNS=keep-id` |
| `immich-machine-learning-cuda` | yes | **none** + `User=0:0` |
| `immich-postgres` | no | **none** + `User=999` |
| `inkvoice` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `inkvoice-gotenberg` | yes | **none** |
| `immich-redis` | yes | **none** + `UserNS=keep-id` |
| `invio` | no | **none** |
| `invoiceninja` | yes | **none** + `UserNS=keep-id:uid=101,gid=101` |
| `invoiceninja-app` | yes | 6 (`chown`, `dac_override`, `fowner`, `kill`, `setgid`, `setuid`) |
| `freecad` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `invoiceninja-mysql` | yes | **none** + `User=999:999` |
| `invoiceninja-redis` | yes | **none** + `User=999` |
| `it-tools` | yes | 1 (`net_bind_service`) + `User=101` |
| `jellydash` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) |
| `jellydash-mariadb` | yes | **none** + `User=999` |
| `jitsi-meet` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `jitsi-meet-jicofo` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `jitsi-meet-jvb` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `jitsi-meet-prosody` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `karakeep` | yes | **none** |
| `karakeep-chrome` | yes | **none** |
| `gimp` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `karakeep-meilisearch` | yes | **none** |
| `karaoke-eternal` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `kavita` | yes | **none** |
| `keeper` | no | 7 (`chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `kept` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `kimai` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `kimai-mysql` | yes | **none** + `User=999:999` |
| `kiwix` | yes | **none** + `UserNS=keep-id:uid=1001,gid=1001` |
| `koffan` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `kometa` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `komga` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `lazylibrarian` | no | 3 (`chown`, `setgid`, `setuid`) |
| `ldap-auth` | yes | 3 (`chown`, `setgid`, `setuid`) |
| `librechat` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `librechat-admin-panel` | yes | **none** |
| `librechat-meilisearch` | yes | **none** + `User=1000:1000` |
| `librechat-mongodb` | yes | **none** + `User=999:999` |
| `handbrake` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `librechat-mongodb44` | yes | **none** + `User=999:999` |
| `librechat-rag-api` | yes | **none** + `User=1000:1000` |
| `librechat-vectordb` | yes | **none** + `User=999:999` |
| `librenms` | no | 7 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `net_raw`, `setgid`, `setuid`) |
| `librenms-db` | yes | **none** + `User=999` |
| `librenms-dispatcher` | no | 6 (`chown`, `dac_override`, `fowner`, `net_raw`, `setgid`, `setuid`) |
| `librenms-redis` | yes | **none** + `User=999` |
| `librenms-snmptrapd` | no | 7 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `net_raw`, `setgid`, `setuid`) |
| `librenms-syslogng` | no | 7 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `net_raw`, `setgid`, `setuid`) |
| `limesurvey` | no | **none** + `UserNS=keep-id:uid=33,gid=33` |
| `limesurvey-mariadb` | yes | **none** + `User=999` |
| `lubelogger` | no | **none** |
| `mailpit` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `manyfold` | no | 4 (`chown`, `kill`, `setgid`, `setuid`) |
| `mastodon` | yes | **none** + `UserNS=keep-id:uid=991,gid=991` |
| `mastodon-postgres` | yes | **none** + `User=70` |
| `mastodon-redis` | yes | **none** + `User=999` |
| `mastodon-sidekiq` | yes | **none** + `UserNS=keep-id:uid=991,gid=991` |
| `mastodon-streaming` | yes | **none** + `UserNS=keep-id:uid=991,gid=991` |
| `mattermost` | no | **none** + `UserNS=keep-id:uid=2000,gid=2000` |
| `mattermost-postgres` | yes | **none** + `User=70` |
| `may` | yes | 3 (`chown`, `setgid`, `setuid`) |
| `mdrop` | yes | **none** |
| `bazarr` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `deluge` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `dispatcharr` | no | 6 (`chown`, `dac_override`, `fowner`, `kill`, `setgid`, `setuid`) |
| `inkscape` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `downtify` | no | **none** |
| `gluetun` | no | 6 (`chown`, `net_admin`, `net_bind_service`, `net_raw`, `setgid`, `setuid`) |
| `jellyfin` | no | **none** + `UserNS=keep-id` |
| `jellyglance` | no | **none** |
| `jellyglance-postgres` | yes | **none** + `User=70` |
| `lidarr` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `linkbreeze` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `medusa` | no | 3 (`chown`, `setgid`, `setuid`) |
| `mstream` | no | 3 (`chown`, `setgid`, `setuid`) |
| `mylar3` | no | 3 (`chown`, `setgid`, `setuid`) |
| `navidrome` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `ngircd` | no | 5 (`chown`, `dac_override`, `kill`, `setgid`, `setuid`) |
| `nuvio` | yes | 1 (`net_bind_service`) |
| `nuvio-auth` | no | **none** |
| `nuvio-dashboard` | no | **none** |
| `joplin` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `nuvio-db` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `nuvio-functions` | no | **none** |
| `nuvio-imgproxy` | no | **none** |
| `nuvio-kong` | no | **none** |
| `nuvio-pgweb` | yes | **none** |
| `nuvio-rest` | no | **none** |
| `nuvio-setup` | yes | **none** |
| `keepassxc` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `nuvio-storage` | no | **none** |
| `nzbget` | no | 3 (`chown`, `setgid`, `setuid`) |
| `kicad` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `nzbhydra2` | no | 3 (`chown`, `setgid`, `setuid`) |
| `obsidian` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `libreoffice` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `linkwarden` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `linkwarden-meilisearch` | yes | **none** |
| `linkwarden-postgres` | yes | **none** + `User=70` |
| `krita` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `bookstack` | yes | 6 (`chown`, `dac_override`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `bookstack-mariadb` | yes | **none** + `User=999` |
| `docmost` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `docmost-postgres` | yes | **none** + `User=70` |
| `docmost-redis` | yes | **none** + `User=999` |
| `docusaurus` | no | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `octoprint` | no | 3 (`kill`, `setgid`, `setuid`) |
| `ododash` | yes | 3 (`chown`, `setgid`, `setuid`) |
| `odoo` | yes | **none** + `UserNS=keep-id:uid=100,gid=101` |
| `odoo-postgres` | yes | **none** + `User=70` |
| `ollama` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `ombi` | no | 3 (`chown`, `setgid`, `setuid`) |
| `onlyoffice` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) |
| `overtchat` | yes | **none** + `UserNS=keep-id:uid=1001,gid=1001` |
| `overtchat-redis` | yes | **none** + `User=999` |
| `oxicloud` | yes | **none** + `UserNS=keep-id:uid=1001,gid=1001` |
| `oxicloud-postgres` | yes | **none** + `User=70` |
| `oxynote` | yes | **none** + `UserNS=keep-id:uid=65532,gid=65532` |
| `penpot` | yes | **none** + `UserNS=keep-id:uid=1001,gid=1001` |
| `penpot-admin-console` | yes | **none** + `User=65532:65532` |
| `penpot-backend` | yes | **none** + `UserNS=keep-id:uid=1001,gid=1001` |
| `penpot-exporter` | yes | **none** + `User=1001:1001` |
| `penpot-mailpit` | yes | **none** + `User=1001:1001` |
| `penpot-mcp` | yes | **none** + `User=node` |
| `penpot-postgres` | yes | **none** + `User=70` |
| `penpot-valkey` | yes | **none** + `User=999` |
| `phpmyadmin` | no | 5 (`chown`, `dac_override`, `net_bind_service`, `setgid`, `setuid`) |
| `pikaraoke` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `piper` | yes | **none** |
| `pixelfed` | no | 1 (`net_bind_service`) + `UserNS=keep-id:uid=33,gid=33` |
| `pixelfed-horizon` | yes | **none** + `UserNS=keep-id:uid=33,gid=33` |
| `pixelfed-mariadb` | yes | **none** + `User=999` |
| `pixelfed-redis` | yes | **none** + `User=999` |
| `pixelfed-scheduler` | yes | **none** + `UserNS=keep-id:uid=33,gid=33` |
| `planka` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `planka-postgres` | yes | **none** + `User=70` |
| `pyload-ng` | no | 3 (`chown`, `setgid`, `setuid`) |
| `quackback` | yes | **none** |
| `quackback-postgres` | yes | **none** + `User=999` |
| `quackback-silo` | yes | **none** |
| `quackback-silo-init` | yes | **none** |
| `raneto` | no | 7 (`chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `reitti` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `reitti-postgis` | yes | **none** + `User=70` |
| `reitti-redis` | yes | **none** + `User=999` |
| `reitti-tile-cache` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `romm` | yes | **none** + `UserNS=keep-id` |
| `romm-mariadb` | yes | **none** + `User=999` |
| `rsnapshot` | no | 3 (`chown`, `setgid`, `setuid`) |
| `rsshub` | yes | **none** + `User=1000:1000` |
| `rsshub-browserless` | no | **none** |
| `rsshub-redis` | yes | **none** + `User=999` |
| `rsspub` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `seafile` | no | 4 (`chown`, `dac_override`, `setgid`, `setuid`) |
| `seafile-mariadb` | yes | **none** + `User=999` |
| `seafile-redis` | yes | **none** + `User=999` |
| `sharry` | yes | **none** |
| `sharry-postgres` | yes | **none** + `User=999` |
| `shlink` | yes | **none** + `UserNS=keep-id:uid=1001,gid=1001` |
| `shlink-web` | yes | **none** |
| `sickgear` | no | 3 (`chown`, `setgid`, `setuid`) |
| `slash` | yes | **none** |
| `smokeping` | no | 7 (`chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `speedtest-tracker` | no | 7 (`chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `stealthy-auto-browse` | no | 6 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`, `sys_chroot`) |
| `supertokens` | no | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `supertokens-postgres` | yes | **none** + `User=70` |
| `sure` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `sure-postgres` | yes | **none** + `User=70` |
| `sure-redis` | yes | **none** + `User=999` |
| `sure-worker` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `swag` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) |
| `tirreno` | no | 5 (`chown`, `dac_override`, `net_bind_service`, `setgid`, `setuid`) |
| `tirreno-postgres` | yes | **none** + `User=999` |
| `traceway` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `tvheadend` | no | 3 (`chown`, `setgid`, `setuid`) |
| `typesense` | yes | **none** |
| `ubooquity` | no | 3 (`chown`, `setgid`, `setuid`) |
| `umami` | yes | **none** |
| `umbrel` | no | podman default |
| `umami-postgres` | yes | **none** + `User=70` |
| `unpackerr` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `upsnap` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `whoami` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `jotty` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `thelounge` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `opengist` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `semaphore` | yes | **none** + `UserNS=keep-id:uid=1001,gid=1001` |
| `stash` | yes | **none** |
| `readeck` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `anything-llm` | no | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `lunalytics` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `papra` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `pingvin-share-x` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `bitmagnet` | yes | **none** |
| `bitmagnet-postgres` | yes | **none** + `User=999` |
| `jupyterlab` | yes | **none** + `UserNS=keep-id:uid=1000,gid=100` |
| `influxdb` | no | **none** + `UserNS=keep-id:uid=1500,gid=1500` |
| `healthchecks` | yes | **none** + `UserNS=keep-id:uid=999,gid=999` |
| `lychee` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) + `UserNS=keep-id:uid=1000,gid=1000` |
| `hedgedoc` | yes | **none** + `UserNS=keep-id:uid=10000,gid=10000` |
| `hedgedoc-postgres` | yes | **none** + `User=70` |
| `your-spotify` | no | **none** |
| `your-spotify-mongodb` | yes | **none** + `User=999:999` |
| `your-spotify-server` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `znc` | yes | **none** + `UserNS=keep-id:uid=100,gid=101` |
| `resilio-sync` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `openssh-server` | no | 4 (`chown`, `setgid`, `setuid`, `sys_chroot`) |
| `zerotier` | yes | 1 (`net_admin`) |
| `nginx-proxy-manager` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `zoraxy` | yes | 1 (`net_bind_service`) |
| `yggdrasil` | yes | 1 (`net_admin`) |
| `reticulum` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `cjdns` | yes | 1 (`net_admin`) |
| `drawio` | yes | **none** |
| `excalidraw` | yes | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `rembg` | yes | **none** |
| `vane` | yes | 2 (`setgid`, `setuid`) |
| `paraph-postgres` | yes | **none** + `User=70` |
| `paraph` | yes | **none** + `UserNS=keep-id:uid=10001,gid=10001` |
| `chatwoot-postgres` | yes | **none** + `User=999` |
| `chatwoot-redis` | yes | **none** + `User=999` |
| `chatwoot-worker` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `chatwoot` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `plane-admin` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `plane-api` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `plane-beat` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `plane-live` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `plane-minio` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `plane-postgres` | yes | **none** + `User=70` |
| `plane-rabbitmq` | yes | **none** + `UserNS=keep-id:uid=100,gid=101` |
| `plane-redis` | yes | **none** + `User=999` |
| `plane-space` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `plane-web` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `plane-worker` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `plane` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `twenty-postgres` | yes | **none** + `User=70` |
| `twenty-redis` | yes | **none** + `User=999` |
| `twenty-worker` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `twenty` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `listmonk-postgres` | yes | **none** + `User=70` |
| `listmonk` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `documenso-postgres` | yes | **none** + `User=70` |
| `documenso` | yes | **none** |
| `hoppscotch-postgres` | yes | **none** + `User=70` |
| `hoppscotch` | no | **none** + `UserNS=keep-id:uid=1000,gid=0` |
| `super-productivity` | yes | **none** + `User=101:101` |
| `linkstack` | no | 1 (`net_bind_service`) + `UserNS=keep-id:uid=100,gid=101` |
| `tautulli` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `thingport-postgres` | yes | **none** + `User=70` |
| `thingport` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `thingport-flaresolverr` | no | **none** |
| `scrob-postgres` | yes | **none** + `User=70` |
| `scrob` | yes | 3 (`chown`, `setgid`, `setuid`) |
| `lan-orangutan` | yes | **none** |
| `open-notebook-surrealdb` | yes | **none** + `User=65532` |
| `open-notebook` | yes | **none** |
| `ryot-postgres` | yes | **none** + `User=70` |
| `ryot` | yes | 1 (`net_bind_service`) |
| `filerun-mariadb` | yes | **none** + `User=999` |
| `filerun` | no | 1 (`net_bind_service`) + `UserNS=keep-id:uid=1001,gid=1001` |
| `snapotter-postgres` | yes | **none** + `User=70` |
| `snapotter-redis` | yes | **none** + `User=999` |
| `snapotter` | yes | 6 (`chown`, `dac_override`, `fowner`, `kill`, `setgid`, `setuid`) |
| `trek` | yes | 4 (`chown`, `kill`, `setgid`, `setuid`) |
| `infradeck` | yes | **none** |
| `infradeck-backend` | yes | **none** |
| `infradeck-worker` | yes | **none** |
| `infradeck-collector` | yes | **none** |
| `infradeck-docker-proxy` | yes | **none** |
| `infradeck-postgres` | yes | **none** + `User=70` |
| `infradeck-redis` | yes | **none** + `User=999` |
| `duplicati` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `plex` | no | 3 (`chown`, `setgid`, `setuid`) |
| `emby` | yes | 3 (`chown`, `setgid`, `setuid`) |
| `jackett` | no | 3 (`chown`, `setgid`, `setuid`) |
| `transmission` | no | 3 (`chown`, `setgid`, `setuid`) |
| `glance` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `dashy` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `homarr` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `heimdall` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) + `User=0:0` |
| `wikijs` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `wikijs-postgres` | yes | **none** + `User=70` |
| `outline` | yes | **none** + `UserNS=keep-id:uid=1001,gid=1001` |
| `outline-postgres` | yes | **none** + `User=70` |
| `outline-redis` | yes | **none** + `User=999` |
| `firefly-iii` | yes | **none** + `UserNS=keep-id:uid=33,gid=33` |
| `firefly-iii-cron` | yes | 2 (`setgid`, `setuid`) |
| `firefly-iii-mariadb` | yes | **none** + `User=999` |
| `ghostfolio` | yes | **none** + `User=1000:1000` |
| `ghostfolio-postgres` | yes | **none** + `User=70` |
| `ghostfolio-redis` | yes | **none** + `User=999` |
| `libretranslate` | yes | **none** + `UserNS=keep-id:uid=1032,gid=65534` |
| `nocodb` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `nocodb-postgres` | yes | **none** + `User=70` |
| `nocodb-redis` | yes | **none** + `User=999` |
| `nocodb-worker` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `manavault` | yes | **none** + `UserNS=keep-id:uid=999,gid=999` |
| `opentodo` | yes | **none** + `UserNS=keep-id:uid=65532,gid=65532` |
| `photoprism` | yes | **none** |
| `phylum` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `phylum-postgres` | yes | **none** + `User=70` |
| `phase-rs` | yes | **none** |
| `phase-rs-server` | yes | **none** + `UserNS=keep-id:uid=999,gid=999` |
| `pihole` | no | 6 (`chown`, `dac_override`, `kill`, `setfcap`, `setgid`, `setuid`) |
| `privatebin` | yes | **none** + `UserNS=keep-id:uid=65534,gid=65534` |
| `librespeed` | no | 3 (`chown`, `setgid`, `setuid`) |
| `comfyui` | no | **none** |
| `compdesk` | yes | **none** + `User=1001:1001` |
| `compdesk-init` | yes | 3 (`chown`, `dac_override`, `fowner`) + `User=0:0` |
| `compdesk-postgres` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `code-server` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `formbricks` | yes | **none** + `UserNS=keep-id:uid=1001,gid=101` |
| `formbricks-cube` | yes | **none** |
| `orcah-studio-redis` | yes | **none** + `User=999` |
| `orcah-studio-postgres` | yes | **none** + `User=70` |
| `orcah-studio-ml` | no | **none** |
| `orcah-studio-jobs` | no | **none** |
| `orcah-studio-chroma` | no | **none** |
| `orcah-studio` | no | **none** |
| `formbricks-valkey` | yes | **none** + `User=999` |
| `formbricks-spicedb` | yes | **none** |
| `formbricks-postgres` | yes | **none** + `User=999` |
| `formbricks-hub-worker` | yes | **none** |
| `formbricks-hub` | yes | **none** |
| `pairdrop` | yes | **none** + `User=65534` |
| `grocy` | no | 6 (`chown`, `dac_override`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `haproxy-manager` | no | 5 (`chown`, `dac_override`, `kill`, `setgid`, `setuid`) |
| `archivebox` | no | **none** + `UserNS=keep-id:uid=911,gid=911` |
| `attic` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `attic-postgres` | yes | **none** + `User=70` |
| `mealie` | yes | **none** + `UserNS=keep-id:uid=911,gid=911` |
| `mealie-postgres` | yes | **none** + `User=70` |
| `netbox` | yes | **none** + `User=999` |
| `netbox-worker` | yes | **none** + `User=999` |
| `netbox-valkey-cache` | yes | **none** + `User=999` |
| `netbox-valkey` | yes | **none** + `User=999` |
| `netbox-postgres` | yes | **none** + `User=70` |
| `pinchflat` | no | **none** |
| `wizarr` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `qbittorrent` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `flaresolverr` | no | **none** |
| `autobrr` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `libredesk` | yes | **none** |
| `libredesk-redis` | yes | **none** + `User=999` |
| `libredesk-postgres` | yes | **none** + `User=70` |
| `piwigo` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) + `User=0:0` |
| `pydio-cells-mysql` | yes | **none** + `User=999:999` |
| `pydio-cells` | yes | **none** |
| `projectsend-mariadb` | yes | **none** + `User=999` |
| `projectsend` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) + `User=0:0` |
| `piwigo-mariadb` | yes | **none** + `User=999` |
| `wallos` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) |
| `wealthfolio` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `trilium` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `flatnotes` | no | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `prowlarr` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `radarr` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `recyclarr` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `configarr` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `cleanuparr` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `tdarr` | no | 3 (`chown`, `setgid`, `setuid`) |
| `sabnzbd` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `savapage` | no | 8 (`audit_write`, `chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `seerr` | yes | **none** + `UserNS=keep-id` |
| `sonarr` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `staaash` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `staaash-postgres` | yes | **none** + `User=70` |
| `staaash-worker` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `memos` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `memos-postgres` | yes | **none** + `User=70` |
| `metube` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `monica` | no | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `monica-postgres` | yes | **none** + `User=70` |
| `n8n` | no | **none** + `UserNS=keep-id` |
| `n8n-postgres` | yes | **none** + `User=70` |
| `n8n-redis` | yes | **none** + `User=999` |
| `n8n-worker` | no | **none** + `UserNS=keep-id` |
| `neko` | no | 3 (`chown`, `setgid`, `setuid`) |
| `netbootxyz` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) |
| `netdata` | yes | **none** + `UserNS=keep-id:uid=201,gid=201` |
| `nextcloud` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) |
| `nextcloud-cron` | no | 2 (`setgid`, `setuid`) |
| `nextcloud-mariadb` | yes | **none** + `User=999` |
| `nextcloud-postgres` | yes | **none** + `User=70` |
| `nextcloud-redis` | yes | **none** + `User=999` |
| `nextcloud-web` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `nginx` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `node-red` | no | **none** + `UserNS=keep-id` |
| `rustdesk` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `ntfy` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `omni-tools` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `openwa` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `openwebui` | no | **none** |
| `openwebui-ollama` | no | **none** |
| `opnform` | yes | 5 (`chown`, `dac_override`, `net_bind_service`, `setgid`, `setuid`) |
| `opnform-api` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `opnform-api-country-worker` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `opnform-api-scheduler` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `opnform-api-worker` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `opnform-client` | yes | **none** |
| `opnform-postgres` | yes | **none** + `User=70` |
| `opnform-redis` | yes | **none** + `User=999` |
| `optistack` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `owncloud` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) |
| `owntracks-frontend` | no | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
| `owntracks-mosquitto` | yes | **none** + `User=1883` |
| `owntracks-recorder` | no | **none** |
| `opengym` | no | 3 (`net_bind_service`, `setgid`, `setuid`) |
| `opengym-api` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `openresto` | yes | **none** + `User=101:101` |
| `openresto-backend` | yes | 4 (`chown`, `fowner`, `setgid`, `setuid`) |
| `openresto-frontend` | yes | **none** + `User=1000:1000` |
| `paperless-ngx` | yes | **none** |
| `paperless-ngx-broker` | yes | **none** + `User=999` |
| `paperless-ngx-gotenberg` | yes | **none** |
| `paperless-ngx-postgres` | yes | **none** + `User=70` |
| `paperless-ngx-tika` | yes | **none** |
| `passbolt` | no | **none** + `UserNS=keep-id:uid=33,gid=33` |
| `passbolt-mariadb` | yes | **none** + `User=999` |
| `phase` | yes | **none** + `UserNS=keep-id:uid=101,gid=101` |
| `phase-backend` | yes | **none** |
| `phase-frontend` | yes | **none** |
| `phase-postgres` | yes | **none** + `User=70` |
| `phase-redis` | yes | **none** + `User=999` |
| `phase-worker` | yes | **none** |
| `pkvault` | yes | 4 (`chown`, `dac_override`, `setgid`, `setuid`) |
| `postfix` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) |
| `postiz` | yes | **none** + `UserNS=keep-id:uid=33,gid=33` |
| `postiz-postgres` | yes | **none** + `User=70` |
| `postiz-redis` | yes | **none** + `User=999` |
| `thunderbird` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `postiz-temporal` | no | **none** |
| `postiz-temporal-postgres` | yes | **none** + `User=999` |
| `prometheus` | yes | **none** + `UserNS=keep-id:uid=65534,gid=65534` |
| `proxmox` | no | podman default |
| `proxmox-backup` | no | 8 (`chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`, `sys_chroot`) |
| `proxmox-dm` | no | podman default |
| `radicale` | yes | 4 (`chown`, `kill`, `setgid`, `setuid`) |
| `rclone` | yes | **none** + `UserNS=keep-id` |
| `retrom` | no | 3 (`chown`, `setgid`, `setuid`) |
| `romarr` | yes | 3 (`chown`, `setgid`, `setuid`) |
| `searxng` | yes | **none** + `UserNS=keep-id:uid=977,gid=977` |
| `securo` | yes | **none** + `User=101:101` |
| `securo-backend` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `securo-beat` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `securo-mcp` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `securo-postgres` | yes | **none** + `User=999` |
| `securo-redis` | yes | **none** + `User=999` |
| `securo-worker` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `stirling-pdf` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `syncthing` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `tor` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `torqvoice` | yes | **none** + `UserNS=keep-id:uid=1001,gid=65533` |
| `torqvoice-postgres` | yes | **none** + `User=70` |
| `toolbx-arch` | no | 6 (`chown`, `dac_override`, `fowner`, `setfcap`, `setgid`, `setuid`) + `UserNS=keep-id` |
| `toolbx-fedora` | no | 6 (`chown`, `dac_override`, `fowner`, `setfcap`, `setgid`, `setuid`) + `UserNS=keep-id` |
| `toolbx-rhel` | no | 6 (`chown`, `dac_override`, `fowner`, `setfcap`, `setgid`, `setuid`) + `UserNS=keep-id` |
| `toolbx-ubuntu` | no | 6 (`chown`, `dac_override`, `fowner`, `setfcap`, `setgid`, `setuid`) + `UserNS=keep-id` |
| `traccar` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `tsdproxy` | no | **none** |
| `vscodium` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `uptime-kuma` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `uptime-kuma-mariadb` | yes | **none** + `User=999` |
| `webtop` | no | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `vaultwarden` | yes | 1 (`net_bind_service`) |
| `vaultwarden-mariadb` | yes | **none** + `User=999` |
| `vaultwarden-postgres` | yes | **none** + `User=70` |
| `vaultzap` | yes | **none** + `UserNS=keep-id:uid=65532,gid=65532` |
| `vikunja` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `vikunja-postgres` | yes | **none** + `User=70` |
| `chromeos` | no | podman default + 1 add |
| `macos` | no | podman default + 1 add |
| `qemu` | no | podman default + 1 add |
| `rackpad` | yes | **none** + `UserNS=keep-id:uid=10001,gid=999` |
| `windows` | no | podman default + 1 add |
| `windows-arm` | no | podman default + 1 add |
| `wordpress` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `wordpress-mysql` | yes | **none** + `User=999:999` |
| `xbackbone` | no | 7 (`chown`, `dac_override`, `fowner`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `zennotes` | yes | **none** + `UserNS=keep-id:uid=65532,gid=65532` |
| `zima` | no | podman default + 1 add |
| `zublo` | yes | 3 (`chown`, `setgid`, `setuid`) |
| `dsm` | no | podman default + 1 add |
| `wger` | yes | **none** |
| `wud` | yes | **none** |
| `zabbix` | no | **none** + `User=1997` |
| `zabbix-mysql` | yes | **none** + `User=999:999` |
| `zabbix-postgres` | yes | **none** + `User=70` |
| `zabbix-server` | yes | **none** + `User=1997` |
| `zabbix-server-mysql` | yes | **none** + `User=1997` |
| `zerobyte` | yes | 1 (`dac_read_search`) |
| `zigbee2mqtt` | yes | **none** |
| `zotero` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `zigbee2mqtt-mosquitto` | yes | **none** + `User=1883` |

## Zero capabilities: who accepted, who refused

`DropCapability=ALL` is the cheapest step and most images take it. These are the
ones that did not, and where the entrypoint insists on writing.

| Accepted (went to zero capabilities) | Refused, and where the entrypoint writes |
| --- | --- |
| memos, syncthing | nginx, omni-tools → `/etc/nginx/conf.d/default.conf` |
| | netbootxyz → `/var/lib/nginx/logs` |
| | owncloud → `/var/www/owncloud/custom` |
| | stirling-pdf → `/tmp/stirling-pdf` |
| | freshrss → `/etc/localtime` |
| | gitea, calibre-web-automated → the s6-overlay lock |
| | audiobookshelf → an exception at start |

## Which uid the files end up owned by

`UserNS=keep-id` is not hardening — it only decides who owns the files in a bind
mount. `User=` is, and it changes the answer:

| config | uid on the host |
| --- | --- |
| default | 1000 (you) |
| `UserNS=keep-id` | 1000 (you) |
| `User=1000` | **100999** |

### photoprism and stash on an NVIDIA GPU

`photoprism` offers `gpu=nvidia`: NVENC for video, measured on a GTX 1050 Ti with the hardening unchanged (`h264_nvenc: created clip.avi.avc`).
Its AI models (ONNX, not TensorFlow since 261029) stay on the CPU. The image's installer only fetches CUDA 13 libraries (about 2 GB),
which have no support for Pascal: every model failed with a `cublasStatus_t` error and fell back to the CPU. It was not tried on a newer card.

`stash` offers `gpu=nvidia` through a third-party image, `nerethos/stash-jellyfin-ffmpeg`: the official one's ffmpeg is built without NVENC
(`Unknown encoder 'h264_nvenc'`) and the project publishes no CUDA image. Measured on a GTX 1050 Ti: Stash found `h264_nvenc` and transcoded
1080p to 720p with decode and encode on the card. The drop-in turns `ReadOnly` off (`groupmod: cannot lock /etc/group` at start otherwise)
and probes health with `python3` (the image has neither `wget` nor `curl`); `DropCapability=ALL` and `NoNewPrivileges` stay. The official image's VAAPI
encoders (Intel, AMD) are not offered: not measured.

## Host devices (GPU, USB) in rootless Podman

`AddDevice=` hands a host device to the container (the panel's Customize → Devices). For a device a group owns
(`/dev/dri/renderD128` is `root:render`, `/dev/ttyUSB0` is `dialout`) the container also needs your user's groups:
`GroupAdd=keep-groups` (the panel's "Container groups"; **only crun honours it**: check `podman info --format '{{.Host.OCIRuntime.Name}}'`, because openSUSE can ship `runc`, which drops the groups, so a non-root container gets "permission denied" even with your user in `render` and `video` — measured on 2026-12-10 — while a container running as root still opens the node through the device's ACL). With crun the non-root container opens it (measured: `podman --runtime crun`); installing crun does not make it the default, so set `runtime = "crun"` under `[engine]` in a drop-in such as `~/.config/containers/containers.conf.d/60-crun.conf` (openSUSE ships `00-suse-containers.conf` pinning runc, and drop-ins win over `containers.conf`). The panel warns on the GPU button when the runtime is not crun. Pass the one node the app needs
(`renderD128`), not the whole `/dev/dri`. Without the groups the device shows up but the app gets "permission denied". The
"Use the video card (GPU)" button adds both lines. Your user has to be in the group on the host (`usermod -aG render,video`,
then a new login) when the service runs outside a graphical session.

## Refusals on record

The error that showed up, so the attempt is not repeated. This is the half that
cannot be generated: a container that starts and answers proves the hardening
works, and only the message proves why it cannot go further.

| Container | Adjustment | What happened |
| --- | --- | --- |
| `ferdium-server` | `ReadOnly=true` | the entrypoint `git clone`s the recipes and writes `/home/node/.gitconfig` |
| `ferdium-server` | `User=1000` | `EACCES: mkdir '/usr/local/lib/node_modules/pnpm'` — it installs pnpm globally on every start |
| `filebrowser` | without `UserNS=keep-id` | `could not open database: open /home/filebrowser/data/database.db: permission denied` |
| `filebrowser` | internal port 80 | `Server error: listen tcp 0.0.0.0:80: bind: permission denied` under keep-id |
| `filebrowser` | `ReadOnly=true` with the default `cacheDir` | `cacheDir failed to create cache directory: mkdir tmp: read-only file system` — solved by pointing `cacheDir` at the volume |
| `authentik-worker` | `DropCapability=ALL` with nothing added | `chown: /data`, then `chmod: /data`, then `setpriv: setresuid failed` — the entrypoint adjusts the volumes as root and drops to the authentik user, so it takes five. The **server** role of the same image needs none of them, because `User=1000` makes the entrypoint skip that path entirely; the worker is `User=0` because the podman socket it mounts belongs to the host user, which maps to 0 |
| `vaultzap` | `Secret=` with `type=mount` | `make mountpoint: read-only file system` — use `type=env`. Not a general rule: on the same Podman 6.0.2, `owntracks-mosquitto` mounts a `type=mount` secret under `ReadOnly=true`, with and without `UserNS=keep-id` |
| `tor` | `DropCapability=ALL` with only `chown`, `setuid` and `setgid` | `install: can't change permissions of /var/lib/tor: Operation not permitted` — `dac_override` and `fowner` are needed too |
| `proxmox` | without `--privileged` | `ERROR: Please start the container with the --privileged flag!` |
| `toolbx` | installing a package under `UserNS=keep-id` | denied; use `podman exec --user root` |
| `pkvault` | `DropCapability=ALL` alone | the container stays `Up` with the app dead: supervisord keeps running while nginx exits on `mkdir() "/var/lib/nginx/tmp/client_body" failed (13: Permission denied)` — nginx runs as root over a directory owned by `nginx`. Without `CHOWN`: `chown("/var/lib/nginx/tmp/client_body", 100) failed`; without `DAC_OVERRIDE`: the same `mkdir` |
| `pkvault` | `Tmpfs=/var/lib/nginx/tmp` without `mode=1777` | uploading a save answers 500: `open() "/var/lib/nginx/tmp/client_body/0000000001" failed (13: Permission denied)` — nginx spools any body over 16 KB there, and the tmpfs comes up owned by root. Podman's `--tmpfs` has no `uid=`; the subfolders nginx creates inside are still `0700 nginx` |
| `pkvault` | `User=100` | `Error: Can't drop privilege as nonroot user` — the image's `supervisord.conf` declares `user=root` |
| `postiz-temporal` | `ReadOnly=true` | `unable to create open /etc/temporal/config/docker.yaml: read-only file system` — the entrypoint renders its configuration there on every start |
| `postiz` | `DropCapability=ALL` while root | the container stays `Up` with the app dead: nginx exits on `mkdir() "/var/lib/nginx/body" failed (13: Permission denied)`. Root needs four to run nginx, and each one missing fails differently: no `CHOWN` → `chown("/var/lib/nginx/body", 100) failed (1)`; no `DAC_OVERRIDE` → the same `mkdir`; no `SETGID` or `SETUID` → `worker process exited with fatal code 2`. `UserNS=keep-id:uid=33,gid=33` needs none of them |
| `postiz` | `User=1000` | `open() "/var/log/nginx/access.log" failed (13: Permission denied)` — a tmpfs over `/var/log/nginx` is filled with a copy of the image's `access.log`, owned by `www-data` with mode 0640. Use `UserNS=keep-id:uid=33,gid=33` |
| `postiz` | `HOME=/root` as a non-root user | `EACCES: permission denied, mkdir '/root/.pm2/logs'` — `/root` is 0700, so no tmpfs under it is reachable. The unit points `HOME` at its own tmpfs |
| `postiz` | `ReadOnly=true` with `/root/.cache` as a volume | the backend sometimes never opens port 3000, with no error in any log: 2 of 9 starts, against 0 of 18 with the cache on a tmpfs in the lab — and 1 of 4 in the installed unit, which has the tmpfs, so it is not the whole cause. `pm2 restart backend` brings it up. The cache is 244 MB that `pnpm dlx prisma` downloads on every start |
| `postiz` | `PidsLimit=256` | the repository's default is too tight here: 197 at rest, peak 202. The unit uses 512 |
| `zabbix` | `ReadOnly=true` | `/usr/lib/docker-entrypoint/nginx.sh: line 11: /etc/nginx/includes/access-log.conf: Read-only file system` — the entrypoint renders the nginx config into `/etc/nginx` on every start, and a tmpfs over it would hide the image's own files there. Everything else (no capabilities, `User=1997`) is accepted |
| `zabbix-server` | no `RunInit=true` | `StopSignal SIGTERM failed to stop container in 10 seconds, resorting to SIGKILL` — the entrypoint runs as PID 1 and does not pass the signal on. With `--init` the stop takes 1–2 s; the unit also gives it `StopTimeout=30`, the official compose's grace period |
| `postfix` | `ReadOnly=true` | exits 1 — `run.sh` rewrites `/etc/postfix/main.cf` on every start |
| `postfix` | `User=1000` | `chmod: changing permissions of '/scripts/common.sh': Operation not permitted` |
| `postfix` | `DropCapability=ALL` alone | the container stays `Up` with the app dead: `chown: /var/spool/postfix/private: Operation not permitted` |
| `tsdproxy` | a gradient icon in `dash.icon` | tsdproxy injects `fill="currentColor"` at the SVG root; a path with no `fill` of its own becomes a solid block. Use a monochrome one (`si/`, `mdi/`, or selfh.st's `-light`/`-dark` variant) |
| immich (all three) | `--cap-drop=NET_RAW` | does nothing: rootless, `podman info` declares 11 default capabilities and `NET_RAW` is not one of them. Measured: `CapEff` is identical with and without the flag. Only immich's three units tried it, out of 110 |
| anything mounting `podman.sock` | `:z` alone | under SELinux the process ends up `container_t` and the API refuses: `permission denied while trying to connect to the docker API`. The service comes up **healthy** and sees no containers at all. Use `SecurityLabelType=container_runtime_t`, not `SecurityLabelDisable` — eight units: authentik-worker, beszel-agent, casa, dozzle, gitea-runner, homepage, tsdproxy, wud |
| `collabora` | `ReadOnly=true` | `Access to file denied: /opt/cool/child-roots/...` — the tmpfs is born owned by root and coolwsd runs as uid 1001 |
| `collabora` | `DropCapability=ALL` alone | `chroot(...) failed (EPERM)` — each document runs in a jail of its own |
| `retrom` | `ReadOnly=true` | panic at `packages/telemetry/src/lib.rs:48` — the entrypoint chowns all three volumes on every start |
| `excalidash-backend` | `User=1000` | `Can't write to /app/node_modules/prisma` — Prisma writes inside the image |
| `excalidash-backend` | `ReadOnly=true` | `EROFS: read-only file system, utime '/root/.cache/prisma/...'` |
| `excalidash` | `ReadOnly=true` | the entrypoint generates `/etc/nginx/nginx.conf` from the template on every start |
| `neko` | `ReadOnly=true` | comes up but does not serve: supervisord writes its socket in `/var/run` |
| a folder of several units (`toolbx`, `proxmox`) | one backup job per unit | the hook stops the units by prefix in a single call; stopping many takes longer than the default 60s, hence `WEBHOOK_TIMEOUT=180` (the old media-stack, twelve units, was the case that showed it; its apps are independent now) |
| `windows` | `DISK_TYPE=sata` on Windows XP | ignored — `writeState "type" "blk"` is hardcoded for `winxpx*`, and there is no virtio driver for XP |
| `casa` | `User=1000` | `Script must be executed with root privileges.` (exit 12) — the entrypoint refuses to run unprivileged, then drops to uid 1000 itself with `gosu` |
| `casa` | `ReadOnly=true` | `groupadd: cannot lock /etc/group` — the entrypoint creates the group and the user on every start, and also chowns `/var/lib/casaos`, where the UI lives, so a tmpfs over it would hide the UI |
| `casa` | `DropCapability=ALL` alone | exits 10 at `groupadd: failure while writing changes to /etc/gshadow`. All six are needed, each with its own error: `chown` (`groupadd`), `dac_override` and `fowner` (`install -d -o` on `/DATA/AppData`, exit 1), `setuid` and `setgid` (`gosu`: `failed switching to "1000:1000"`), and `kill` — without it the stop takes 11 s and ends in `SIGKILL` (exit 137), because the entrypoint's shutdown `pkill`s the uid-1000 processes |
| `casa` | no `--cgroupns=host` | `Failed to identify the current container!` — the entrypoint looks for its own id in `/proc/self/cgroup`, and a private cgroup namespace shows none. Its fallback, a `sed` over `mountinfo`, then returns `storage` (from `.../containers/storage/...`) instead of the id and never reaches the hostname lookup |
| `casa` | `SAMBA=N` | no effect measured: with the six capabilities `smbd` is not running either way, and its ports are not published |
| `zerobyte` | `SecurityLabelDisable` replaced by `level:s0:c0.c1023` | reads another container's `:Z` volume, but a folder labelled as the user's home (`cache_home_t`, the same case as `rclone` and `secrets`) is still `Permission denied`; the backup would need the user's folders relabelled, so `SecurityLabelDisable=true` stays |

## Per-app notes

The prose that used to live in each app's README: what an image refused, with the error.

### The units that were still on Podman's defaults

Measured by exercising each app with `DropCapability=ALL`, then taking each capability out of a working set, on empty host folders (a named volume copies the image's ownership and hides what `chown` needs).

- **None needed**: `monica` (registration), `jellyfin` (wizard, library scan, transcode), `downtify` (a song downloaded), `owntracks-recorder` (a location posted and listed), `nuvio-kong` (401 without the key, the same answers as with the defaults).
- **`owntracks-frontend`**: nginx dies with `chown(...client_temp) failed` without `CHOWN`, `setuid(101)`/`setgid(101) failed` without `SETUID`/`SETGID`, `bind() to 0.0.0.0:80 failed` without `NET_BIND_SERVICE`.
- **`dispatcharr`**: without `CHOWN` `groupmod: failure while writing changes to /etc/gshadow`; without `DAC_OVERRIDE` `pg_hba.conf: Permission denied`; without `FOWNER` it exits during the user setup; without `SETUID`/`SETGID` `su: cannot set user id`/`groups`; without `KILL` the stop ends in SIGKILL (exit 137).
- **`hermes-agent`**: without `CHOWN` `/opt/data/.env: Permission denied`; without `SETUID`/`SETGID` `s6-applyuidgid: fatal`; without `DAC_OVERRIDE` it does not start; without `KILL` the stop ends in SIGKILL; without `FOWNER` it starts but logs `chmod: /run/hermes-service: Operation not permitted`.
- **`frigate`** (one test camera, recording): without `CHOWN`/`FOWNER` the log folders in `/dev/shm` fail; without `SETUID`/`SETGID` `s6-applyuidgid: fatal`; without `KILL` the stop ends in SIGKILL. `DAC_OVERRIDE` is not needed. **`PidsLimit` went from 256 to 1024**: one camera already uses about 380, and at 256 it aborted (`Fatal Python error: Aborted`) even with Podman's default capabilities.
- **`proxmox-backup`** (login, backup, restore, garbage collection): `chpasswd` fails without `CHOWN`, the proxy exits without `KILL`, Postfix needs `DAC_OVERRIDE`, `FOWNER`, `SETUID`, `SETGID`, `NET_BIND_SERVICE` (port 25) and `SYS_CHROOT` (without it the server is up but mail fails).
- **`nuvio-db`**: without `CHOWN` `chown: /var/lib/postgresql/data: Operation not permitted`; without `DAC_OVERRIDE` the second start fails; without `SETUID`/`SETGID` `failed switching to "postgres"`; `FOWNER` is kept for the `chmod` of the data folder. `KILL` is not needed.
- **`toolbx-*`**: the shell itself needs none; the six are for installing packages with `podman exec --user root`. `apt`, `pacman` and `dnf` fail without `DAC_OVERRIDE` (and, on Ubuntu and Arch, without `CHOWN`, `SETUID`, `SETGID`), `httpd` without `SETFCAP` (file capabilities), `postgresql` without `FOWNER`.
- **`beszel-agent-nvidia`**, measured on a GTX 1050 Ti (2026-12-22): the agent reads the GPU (`GPU data` with name, temperature, 547 MiB of memory) with the unit's `SecurityLabelType=container_runtime_t` and `NoNewPrivileges`. Careful with the opposite: with `label=disable` the agent saw **no GPU** (`GPU data=map[]`), and a bare `podman run --entrypoint nvidia-smi` under `container_runtime_t` is refused (`Permission denied` on the exec of the CDI-injected binary) while the agent itself, which reaches it another way, works, so test with the agent, not with `nvidia-smi` by hand. The unit sets no `User=` nor `UserNS=`, so the root is the host user and the device files open.

### ackee

The default is the project's compose: Ackee plus MongoDB. `DropCapability=ALL` works; `ReadOnly=true` does not (`EROFS: read-only file system, open 'dist/index.html'`: it builds its pages on start).

### activepieces

Measured on `0.94.0` in the single-container mode (`AP_DB_TYPE=PGLITE`, `AP_REDIS_TYPE=MEMORY`): `DropCapability=ALL` plus
`NET_BIND_SERVICE` and `NoNewPrivileges`, with `PidsLimit=512` (38 processes at rest). Without `NET_BIND_SERVICE` the server
dies on start with `listen EACCES` (it listens on port 80 inside). Up and healthy in 15 s; a stop with no flow running takes 2 s.

Refused: `ReadOnly=true` (with `/tmp` as tmpfs) — the embedded Redis writes its binaries at start (`ENOENT … mkdir
'/usr/src/app/redis-binaries'`) and the piece cache lives under `/usr/src/app` too, so it would take several writable paths.
No `User=`: the image runs as root and keeps its data in `/root/.activepieces`.

The two secrets are required: without `AP_ENCRYPTION_KEY` and `AP_JWT_SECRET` the container exits at start. The flows run with
`AP_EXECUTION_MODE=UNSANDBOXED` (as in the official compose): the sandbox needs privileges that `DropCapability=ALL` takes away.
The `full` install mode (app + worker + PostgreSQL + Redis, from the official compose; run by hand in a scratch network): PostgreSQL (`pgvector:0.8.0-pg14`)
and Redis (`7.0.7`) accepted everything — read-only root with `/tmp` and `/var/run/postgresql` as tmpfs, no capabilities, `User=999`; the
`vector` extension is created. The worker needs `NET_BIND_SERVICE` too, like the app: once it has reached the app it opens port 80 itself, and without the capability it
dies with `Uncaught exception in worker: listen EACCES … 0.0.0.0:80` — which a test without an app to connect to never shows (a first note
here said the worker needed none, and was wrong). It retries its socket until the app is up and then logs `Connected to API server`; its health check is `pgrep -f "packages/server/[w]orker"` (the brackets keep the
probe's own shell from matching). One worker, not the compose's five replicas.
Memory, measured on a host (cgroup of each unit, 4 cores): the embedded install takes about 1.5 GB two minutes after the start and 2.3–2.4 GB
after thirteen runs of a webhook + code flow (peak 2.45 GB; one Deno process per run stays, 93 processes in all); capped at 3.2 GB it was
killed on the first run, so give it more. The `full` mode takes about 3.5 GB idle and 4.0 GB after the same runs: the app 2.7 GB (the API server
keeps its piece catalogue in memory), the worker 1 GB (67 processes), PostgreSQL 0.25 GB, Redis 20 MB. The embedded database is the project's "hobbyist" mode: it cannot scale out and moving to
PostgreSQL later starts over — this repository takes it as the default for now because the app leaves the choice (single container, one volume for
the backup), under the former SQLite-first rule; rule 22 as it now stands makes the project's `full` mode the default and this one an option, which is not applied here yet. Not tested: a real flow with a webhook through the tailnet.

### adguardhome-sync

The project's distroless image, configured by environment variables: `DropCapability=ALL` and `ReadOnly=true`. No health check, the image has no shell.

### adventurelog

Measured on `v0.14.0`, the all-in-one image (one container runs Node, Django/gunicorn, nginx, memcached and a job worker under supervisord)
beside `postgis/postgis:16-3.5`. The database took everything: read-only root with `/tmp` and `/var/run/postgresql` as tmpfs, no capabilities,
`User=999`. The app needs five capabilities, found one error at a time: `NET_BIND_SERVICE` (nginx on 80), then `SETUID` and `SETGID` (memcached
and nginx drop to `nobody`: `failed to drop supplementary groups`), `CHOWN` (`chown("/var/lib/nginx/body")`) and `DAC_OVERRIDE` (nginx opening
`access.log`: `Permission denied`); `FOWNER` was not needed. Refused: `ReadOnly=true` (not tried: supervisord, nginx and gunicorn write to
several paths) and a non-root `User=` (the image starts as root and drops users itself).

PostgreSQL with PostGIS is not a choice: the backend's settings fix `django.contrib.gis.db.backends.postgis`, and there is no SQLite or
SpatiaLite path. That is why this app has two containers. The database image is amd64 only, so the app is listed for amd64 only, although the
app image is also published for arm64.

First start takes about 90 s (migrations); a later one 15–20 s, so `HealthStartPeriod=120s`. Healthy takes ~420 MB for the app and ~165 MB
for the database. The sign-in checks the page's origin against `SITE_URL`: opened through another address (the local IP and port) it answers
403, so the unit's address is the tailnet one. Tested through the browser: the sign-in with the generated admin account lands on the
dashboard. Not tested: S3 storage, the integrations, a real trip.

**No install option** (rule 22): the project's `docker-compose.yml` of `v0.14.0` has exactly these two containers, the all-in-one app and `postgis/postgis:16-3.5`, and both are here with the same image and the same user, database and healthcheck. The database is not a choice: `settings.py` fixes `django.contrib.gis.db.backends.postgis` (GeoDjango), so there is no SQLite or MySQL mode, and the extension is mandatory. There is no optional piece either (no cache, search or worker container: memcached and the job worker run inside the app image).

### affine

Measured on `0.27.4` with `pgvector/pgvector:0.8.0-pg16` and `redis:7.4-alpine`, run by hand in a scratch network with the flags of the units.
PostgreSQL and Redis took everything: read-only root (`/tmp` and `/var/run/postgresql` as tmpfs), no capabilities, `User=999` (the volumes
are chowned to 999). The app takes `DropCapability=ALL` with nothing added (it listens on 3010, not on a privileged port) and
`ReadOnly=true` with two tmpfs: without `/app/src` it dies on start with `EROFS: read-only file system, mkdir '/app/src'`, and `/tmp` is
needed too. No `User=`: the image runs as root and keeps its data in `/root/.affine`.

PostgreSQL and Redis are not a choice: the server stores its data in PostgreSQL (Prisma, with the pgvector extension) and uses Redis for cache and
queues; the project offers no embedded or SQLite mode. The official compose also has a one-shot `affine_migration` container; here the same
script (`self-host-predeploy.js`) runs before the server in the app's own start command, which is what the compose does at every `up` anyway.
The database password is a generated secret put into the connection address at start, instead of the compose's `POSTGRES_HOST_AUTH_METHOD=trust`.

Up in 10–14 s, `/info` answers `AFFiNE 0.27.4 Server`; the health check is a `fetch` from Node, since the image has no curl or wget. At rest the app takes
about 300 MB, PostgreSQL 70 MB and Redis 10 MB. Tested: the first admin account created through `/api/setup/create-admin-user` and signed in through
`/api/auth/sign-in`, and the sign-in page of the web app loaded in a browser. Not tested: a workspace with docs and uploads, the desktop client, email, AI or the indexer.

**No install option** (rule 22), checked against the official `compose.yml` of `v0.27.4`: it has the server, the one-shot migration, Redis and PostgreSQL with pgvector, and all of them are here (the migration inside the app's start command, as said above). The only piece the project mentions beyond them is the full-text indexer (`AFFINE_INDEXER_ENABLED`, backed by Manticore Search or Elasticsearch): the compose sets it to `false`, which is also the application's own default (`indexer/config.ts`), and ships no container for it, so it is not offered here.

### agent-zero

Measured on `v2.16` (about 8.8 GB on disk: a Kali-based image that runs supervisord with the web app, SearXNG and an SSH server). The three
capabilities were found by taking each one out of a working set: `NET_BIND_SERVICE` (the web app listens on 80 inside), and `SETUID` and `SETGID`
(SearXNG starts as its own user: with `NET_BIND_SERVICE` alone it exits 127 in a loop). `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `KILL`, `SYS_CHROOT`
and `AUDIT_WRITE` were not needed: the page, the sign-in and SearXNG answer with all of them dropped. Refused: `ReadOnly=true` (the start script
copies the application into `/a0` and writes to `/root`: `cp: cannot create regular file '/root/.bashrc': Read-only file system`) and a non-root
`User=` (supervisord and the SSH server run as root, and the image starts as root).

Idle it holds 36 processes (peak 42) and about 1.2 GB, so `PidsLimit=1024` leaves room for what the agent starts (a browser, code of its own);
that was not measured under load. A start takes a couple of minutes, hence `HealthStartPeriod=180s`. Tested: the sign-in with `AUTH_LOGIN` and
`AUTH_PASSWORD` lands on the home page. Not tested: a model, a task, the SSH server or the browser tools.

### airsonic-advanced

The maintained fork's own image. `CHOWN`, `SETGID` and `SETUID` are needed (the entrypoint switches user). The port is published on loopback only, because the first account is `admin`/`admin`. `ReadOnly=true` was not tried. The linuxserver.io build of the same project is not offered: it lags behind and uses another folder layout.

### anchor

The image carries its own PostgreSQL 18 (uid 70) next to the app, under supervisord, and the project's compose runs that; an external database is possible by hand (`PG_HOST`) and is not offered as an install option. It needs `CHOWN`, `DAC_OVERRIDE`, `FOWNER` (preparing `/data/postgres`), `SETUID` and `SETGID` (switching to `postgres`) and `KILL`: without `KILL` it serves, but stopping takes 20 s and ends in SIGKILL (exit 137). `ReadOnly=true` works.

### anki

Everything, measured on `26.08-distroless`: read-only root with no `/tmp`
(a 3 MB media file synced without one), no capabilities, `UserNS=keep-id:uid=65532,gid=65532`. Tested
with a real client — login, a wrong password refused, a note and a media file
uploaded from one collection and downloaded into another.

`StopSignal=SIGINT` because the server has no handler for SIGTERM, podman's
default: every stop and restart waited the 10 seconds to SIGKILL. On SIGINT it
exits cleanly, with code 0.

### any-sync-bundle

`TimeoutStopSec` is long on purpose: upstream's compose gives it `stop_grace_period: 2m`, and the reason shows up as the
store grows. The embedded MongoDB flushes and checkpoints on shutdown, and systemd's default is 90 s and then `SIGKILL`,
which would kill Mongo mid-write, on the very stop the backup asked for.

The `external`, `external44` and `s3` modes (app.json `options.mode`) were written from upstream's `compose.external.yml` and `compose.s3.yml` and
**run on a host** (2026-11-24, the images by hand with the flags Quadlet generates, in a scratch network; the installed all-in-one instance was not touched):
MongoDB 8.0.4 and 4.4 both reach `PRIMARY` with the units' own probes; Redis Stack starts with the memory limit read from its `.env`
(`any-sync-bundle-redis.env`, through `/bin/sh -c`: the image's own `REDIS_ARGS` works but then loads every Stack module, not only RedisBloom as
upstream does, and failed here on the duplicate `--loadmodule`); the `-minimal` bundle runs against them (`filenode` up, external URIs from the `.env`); MinIO makes the bucket
`anytype-data` with the `mkdir` in its start command, answers `/minio/health/live` and the all-in-one bundle logs `using S3 storage backend`. Hardening (rule 20) was measured the same day, each image with the flags and then exercised, not only started:

| container | `DropCapability=ALL` | `ReadOnly` + `Tmpfs=/tmp` | `User=` | what was exercised |
| --- | --- | --- | --- | --- |
| Redis Stack | yes | yes | yes (999, volume chowned) | `PING`, `BF.ADD` (RedisBloom), `SET`, `BGREWRITEAOF`, `GET` |
| MinIO | yes | yes | yes (1000, volume chowned) | health 200, `mc cp` and `mc cat` of an object in `anytype-data` |
| MongoDB 8.0.4 and 4.4.30 | **only with `User=999`** | yes | yes (999, volume chowned) | `rs.initiate`, an insert, a restart of the container and the document still there |
| bundle `-minimal` | yes | yes | yes (1000, data chowned) | four services started against the hardened Mongo and Redis, files in `/data`, a restart |

Refused, with the error: MongoDB with `DropCapability=ALL` and no `User=` (`chown: changing ownership of '/data/db': Operation not permitted`: the image's
entrypoint runs as root and chowns its folders before dropping to `mongodb`, so it needs the `CHOWN` capability; with `User=999` it skips that step). Redis and
MinIO with `User=` and a volume nobody chowned (`Can't open or create append-only dir: Permission denied`, `mkdir: cannot create directory '/data/anytype-data'`):
the engine's own `podman unshare chown` of a unit's volumes (the same one `User=` always asks for) is what makes it work.
The bundle `-minimal` takes all of it, and so does the all-in-one image (see the run below). The helper units are separate and carry what was measured.

**Run through systemd (2026-12-10, Podman 6.2 with crun):** the units `qh` writes for each mode (`aio`, `external`, `external44`, `s3`), copied with other names, a
network of their own, data folders under `volumes/asbt-<mode>` and ports 43010/43020 (the installed instance was not touched), started with `systemctl --user start`
and waited on by `Notify=healthy`: the all-in-one in 16 s, `external` in 3 min 40 s (the first pull of Redis Stack and MongoDB), `external44` in 44 s, `s3` in 35 s;
MongoDB 8 and 4.4 `PRIMARY`, Redis `PONG`, MinIO healthy with the bucket `anytype-data`, the bundle `listeners open` and the port accepting.

Main unit, measured twice, because the answer depends on whose files they are. On **new, empty data** it takes `DropCapability=ALL` with nothing added, `ReadOnly=true` with no `Tmpfs`
(the first start only writes `bundle-config.yml` and `client-config.yml` into `/data`), and also `User=1000` when `/data` is owned by 1000: `CapEff` is `0` and the embedded `mongod`
and `redis-server` run as the same uid. On a **copy of an instance made by the older, privileged unit** it does not: the embedded MongoDB's files are owned by uid 999 with mode `0600`,
and the hardened unit aborts at start (`mongod`: `13: Permission denied`), so a unit with no capabilities would break every instance that already exists (and `qh` chowns a unit's volumes
on an install and a restore, **not on an update**, so `User=1000` cannot be adopted either). Taking the five capabilities one at a time on that copy: `CHOWN`, `SETUID` and `SETGID`
are **not needed**; `DAC_OVERRIDE` and `FOWNER` are, each alone is refused and the pair works (`CapEff` `0xa`). The unit now carries `DropCapability=ALL`, `AddCapability=DAC_OVERRIDE`,
`AddCapability=FOWNER` and `ReadOnly=true`, which starts on both the old data and an empty folder. Exercised on the hardened all-in-one: Redis `SET`/`GET` and the value after a restart, `mongod` waiting
for connections, no `permission denied` and no `read-only file system` in the log.

Two findings changed the units: the `-minimal` image is a single Go binary, with **no shell** (no `sh`, `bash`, `ls`), so the unit's `CMD-SHELL` probe
cannot run on it; the `external` modes turn it off in the drop-in (`HealthCmd=none`, `Notify=false`) and wait from the host instead
(`ExecStartPost`: the published port always accepts, because of the proxy, so it asks for a connection that stays open and not a refused one; tested
against a port with no backend, which fails). And the MongoDB 4.4 mode keeps its own data folder (`volumes/any-sync-bundle/mongo44`, `/data/db`) and the
old `mongo` shell in its probe: MongoDB 5.0 and later need AVX.

**The `external` and `external44` modes run the bundle with no capabilities and as 1000 (2026-12-10, through systemd, copies with other names, MongoDB 8.0.4 and 4.4.30).** The reason the all-in-one unit keeps
`DAC_OVERRIDE` and `FOWNER` is the embedded MongoDB's old `0600` files, and these modes have none: their drop-in (`options/mode-external*.container.conf`) sets `User=1000` and an empty `AddCapability=`, which clears the
list the main unit declares (the generated command has `--cap-drop all`, no `--cap-add`, `--user 1000`). `qh` chowns the `data` folder to 1000 on an **install** (the drop-in's `User=` is what it reads), so the first
start finds it ready. Result: `CapEff` empty, `ReadOnly=true`, `filenode` up against the hardened MongoDB and Redis, `listeners open`, the published port holding a connection open, the same after a `restart`, no
`permission denied` in the log. **Not for an instance that already exists in one of these modes:** an update does not chown, so a `/data` left by the older root unit would not be writable by 1000; reinstall it
(or `podman unshare chown -R 1000:1000` on its `data` folder first). The table above counts the main unit file, which is why it still says 2.

**Why there is no SQLite option (rule 22).** The bundle has no lighter database to choose: `start-bundle --help` (1.7.0-2026-10-12) lists a
MongoDB URI, a Redis URI, an S3 bucket for the files and a data directory, and nothing else for storage. Upstream's compose starts MongoDB as a replica set
(`--replSet rs0`) and Redis with the RedisBloom module. Rule 22 makes the default how the project distributes it, and the project's own all-in-one image, which carries both inside it, is that: so the
default mode is one container, one volume and a `tar` for a backup. The modes with MongoDB and Redis in their own containers exist for a large library, not
because a choice was skipped.

**MongoDB's data folder (found by running the whole install through systemd, 2026-11-24).** The `mongo` images declare `/data/db` and `/data/configdb` as
`VOLUME`s. Upstream's `compose.external.yml` mounts the host folder at `/data`, which does not cover them: Podman creates anonymous volumes for the two, and Quadlet
runs the container with `--rm`, which deletes anonymous volumes with it, so the database was **emptied at every restart** and the backup (6 KB) held none of it.
The units mount `/data/db` and `/data/configdb` themselves, one folder each under `volumes/<app>/mongo/` (`mongo44/` for 4.4); the test now writes a document, restarts the
unit, reads it back, and the backup of the same instance holds the files (420 KB) and restores a dropped collection.

**The three modes were installed and removed for real** (2026-11-24, as test instances of a scratch copy of the repository, `--local` so tsdproxy registers nothing, with the
real all-in-one instance running beside them): `external`, `external44` and `s3` came up through systemd with the helpers healthy, hardened as in the table above (the
engine's own `podman unshare chown` of the volumes made `User=` work), the bundle logged its external Mongo and Redis or `using S3 storage backend`, and `--remove --purge`
took each away. The host-side wait of the `-minimal` mode reads the published port from `podman port %p` (`%p` is the unit's name, which is the container's), so a second
instance with another host port waits on its own.

### apprise-api

The project's image. It switches to an unprivileged user on start, so it needs `CHOWN`, `SETGID`, `SETUID` and `DAC_OVERRIDE`.

### audiosilo

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### authentik

The worker's health check is the same `ak healthcheck` as the server's, and it reports healthy only once the worker is up:
measured at about 130 s on a fresh database, because the worker runs the migrations on its first start (and fails with exit
1 before that). Hence `HealthStartPeriod=120s` and `TimeoutStartSec=300`, which only matter on that first start; the server
does not wait for it (`Wants=`, no `After=`).

### babybuddy

The linuxserver.io image behind nginx. It runs with `PUID=1000` and needs `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` and `KILL` (without it, stopping ends in SIGKILL).

### beets

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### beszel

**The agent is an install option** (`agent`, rule 22): `plain` (the project's compose runs `henrygd/beszel-agent`, the default) or `nvidia` (the `-nvidia` image the project publishes for GPU readings, which has `nvidia-smi` in it). Intel (`-intel`) is not offered: this host has no Intel GPU to test it on. An install made before the option is read from the units on the host as `plain` (checked in a dry-run update). The agent unit is wanted by the hub (`Requires=beszel.service` in its own unit makes the install write it as a `Wants=`, as before), and the two agents share the data folder with `:z`. **The NVIDIA agent runs with `SecurityLabelType=container_runtime_t`, like the plain one** (2026-12-11; it was `SecurityLabelDisable=true`). The earlier reason was `exec container process /usr/bin/nvidia-smi: Permission denied`, but that only happens when `nvidia-smi` is the container's *entrypoint*: started by a process already running in the container, as the agent does, it works. Measured on a GTX 1050 Ti with the CDI device: with the default label the GPU is seen but the socket is refused (`connect: Permission denied`); with `label=disable` both work; with `container_runtime_t` the socket answers (`/_ping` → `OK`), the agent binary runs, and the exact query the agent uses (`nvidia-smi --query-gpu=index,name,temperature.gpu,memory.used,memory.total,utilization.gpu,power.draw`) returns the card's readings. Then exercised end to end in isolation (2026-12-11): a throwaway hub (`henrygd/beszel`) and the agent with `container_runtime_t`, `no-new-privileges` and `--cap-drop=ALL` on a private network, the system registered through the hub's API with the agent's key: status `up`, and the hub's stats carry the GPU (`GeForce GTX 1050 Ti`, memory used/total, utilisation) and the containers.

**The agent, measured** (0.21.2): `DropCapability=ALL`, `ReadOnly=true` and a 16M `/tmp` are on the `plain` unit. With Podman's defaults, with everything dropped and with a read-only root the agent answered the same over SSH (same stat keys, 17 containers read from the socket) and `/agent health` was ok. `Network=host` stays: the network figures are the host's. `nvidia` keeps the defaults (its GPU reading is measured below). **Measured through `qh --option agent=nvidia` (2026-12-22), with the real units:** the hub came up healthy, the key (`/api/beszel/getkey`) and a universal token went into the two secrets with `qh beszel --secret`, the agent connected by WebSocket and registered the host on its own (status `up`), and the hub's `system_stats` carried the `g` entry (`GeForce GTX 1050 Ti`, 551.76 MiB used of 4000, 6.42% in use) plus the card's temperature among the sensors, which is what the GPU panels of the hub draw. Order matters: the agent unit does not start (`no secret with name or id beszel-agent-key`) until both secrets exist, so after the second one a `systemctl --user reset-failed` and a start are needed if the restart that swapping the secret does came too early.

### calibre-web

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### chatwoot
Read-only root, no capabilities and uid 1000 through `UserNS=keep-id` were accepted by the app and the worker. `/app/tmp` needs `mode=1777`: without it the non-root Rails fails with `Permission denied @ dir_s_mkdir - /app/tmp/cache`. The unit skips the image's `rails.sh`, which runs `bundle install`, and runs `db:chatwoot_prepare` before the server. PostgreSQL with pgvector (16) and Redis with a password, as the official compose.

### checkmate

The default is the project's compose: the all-in-one image plus MongoDB 8.0. `DropCapability=ALL` and `ReadOnly=true` work (the image runs as `node`). The health check asks port 52346, as the project's compose does.

### chibisafe

One image with s6, SQLite and two Node processes running as `node`. `CHOWN`, `SETUID` and `SETGID` are needed to start, and `KILL` to stop (without it, SIGKILL after 20 s). `ReadOnly=true` was not tried.

### chromeos

`dockurr/chromeos` (ChromeOS Flex in a QEMU VM), the same family as the Windows and macOS VMs, so it keeps Podman's default capabilities plus `NET_ADMIN` and no `DropCapability` (see the table). Installed through `qh` (2026-12-22): the container downloaded the Flex recovery image (stable 16868.39.0, 1.3 GB), QEMU started with `accel=kvm` (`/dev/kvm` works), and a screenshot taken through QEMU's monitor socket showed ChromeOS Flex at its "Welcome" screen, so the VM boots. **The GPU is an install option** (`gpu`, rule 22): `auto` (the default, what the image detects: hardware rendering on an Intel or AMD render node, software otherwise) or `nvidia`. On this host the render node is the NVIDIA card's and the image falls back to software (`virtio-vga`), which was slow; the option's drop-in makes it use the card, and three things were needed, found one by one from the image's messages: the CDI device (`AddDevice=nvidia.com/gpu=all`), which brings the NVIDIA EGL and GBM libraries in; a readable `/sys/module/nvidia_drm/parameters/modeset` (the script refuses NVIDIA when it cannot read it, and on the host it is root-only), which the option gives as a podman secret holding `Y` mounted over that path (`Secret=chromeos-modeset,type=mount,target=...`, a bind mount of a file works too); and `GBM_BACKENDS_PATH=/usr/lib64/gbm` in the `.env`, because the toolkit puts the NVIDIA GBM backend there and the image looks elsewhere (without it QEMU died with `egl: gbm_create_device failed`). With them QEMU runs `virtio-vga-gl` and `egl-headless,rendernode=/dev/dri/renderD128`, the log says `Hardware rendering enabled`, and it ran well on a GTX 1050 Ti (4 cores and 6 GB). The `modeset` value is assumed to be `Y` (it cannot be read here; the desktop's Wayland session runs on the same card). Like the other NVIDIA options it `requires` `nvidia-gpu`. The password of the viewer is the `chromeos-password-stable` secret (user `admin`; `-stable` because the app installs as the `chromeos-stable` variant).

### collabora

One capability, `SYS_CHROOT`. Collabora runs each document in its own chroot
jail, and with everything dropped the kit dies at start:

```
FTL  chroot("/opt/cool/child-roots/...") failed (EPERM: Operation not permitted)
```

`ReadOnly=true` was tried and refused — `Access to file denied:
/opt/cool/child-roots/...`, because a tmpfs over that path belongs to root
while coolwsd runs as uid 1001, which the image already sets.

There is no `HealthCmd`, and therefore no `Notify=healthy`: the image carries
no shell and no `curl` or `wget` — `coolwsd`, `coolmount`, `coolforkit` and
`openssl` are the whole of `/usr/bin`, so there is nothing to run inside it.

The health check is the image's own probe, `coolwsd --probe --use-env-vars`, which asks `http://127.0.0.1:9980/livez`: the
image has no shell, curl or wget, so a `CMD-SHELL` probe could not run. Measured both ways: it exits 69 with no server and 0
with one (about 30 s after the start). Rule 14 still asks for it in the unit, even though the image ships it.

### cookcli

The image is Debian slim with `bash` and `perl` but no `curl`, `wget` or `nc`, so the probe opens the port with bash's
`/dev/tcp` and reads the status line of `GET /`: `exec 3<>/dev/tcp/127.0.0.1/9080 && { echo 'GET / HTTP/1.0'; echo; } >&3 &&
head -n1 <&3 | grep -q ' 200 '`, in exec form (no backslashes, so nothing for systemd or Quadlet to unquote). Send no `Host:`
header: the server answers `403` to a `Host` it does not expect and `200` to none. Measured with the unit's hardening
(`ReadOnly`, `DropCapability=ALL`, `keep-id`): healthy, and the same command fails against a closed port.

### cops

The linuxserver.io image (nginx and PHP). PHP refuses `PUID=0`, so it runs with `PUID=1000`; it needs `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` (port 80) and `KILL` (without it, stopping ends in SIGKILL).

### cups

Measured on `jacobalberty/cups:v2.4.20`, a community image that builds CUPS and cups-filters **from the project's own source** (OpenPrinting/cups
publishes no image; the Debian-package images were rejected for being a version or more behind, `anujdatar` and `ydkn`). Tags follow upstream's
(`v2.4.20`), so the release feed of OpenPrinting/cups is what the updates read. The scheduler runs as root and drops to `lp` for the filters.
Capabilities, found one at a time by taking each out of a working set: `NET_BIND_SERVICE` (631 inside; without it nothing answers),
`CHOWN` and `FOWNER` (the spool, certificate and cache folders), `SETUID` and `SETGID` (without them `/printers/` answers 500: the
backends cannot become `lp`) and `DAC_OVERRIDE` (the scheduler puts its certificate folder back to `lp` mode 511 at every start and then cannot write the root
certificate: the web pages answer 401 on "Add Printer", which asks for the password again). Refused: `ReadOnly=true` (not tried: the start script creates the administrator in
`/etc/passwd`) and a non-root `User=`.

The image expects a Docker volume, which is filled from the image the first time; a bind mount starts empty and hides the folders the image keeps
under `/config` (`state/run/cups/certs` and the spool: `Unable to create certificate file … No such file or directory`). `setup.sh` makes them at every
start with the modes the image gives them, and does what the stock `cupsd.conf` does not: `Listen 0.0.0.0:631`, `ServerAlias *`, `Allow all` where the
file has `Order allow,deny` (otherwise nobody off the machine is allowed), `DefaultEncryption Never` (TLS belongs to the reverse proxy: left to CUPS,
the admin pages answer `426 Upgrade Required` to a plain request) and the administrator, a system user in `lpadmin` with the secret as password.
The image starts the scheduler through its entrypoint script, which does not forward signals: running `cupsd` with `exec` makes a stop take
0.3 s instead of waiting the 10 s to SIGKILL.

Tested: the web interface and `/printers/` answer, the administrator is asked for a password (401) and the right one is accepted, a raw queue
was added and a job spooled to it, and the printer survived a restart. Not tested: a real printer, driver packages, USB, mDNS/AirPrint discovery
(a bridge network carries no multicast and the image has no Avahi), TLS directly on the port.

### documenso

`documenso/documenso` v2.23.1 plus PostgreSQL 15, as in the project's compose, measured (2026-12-23): the image runs as uid 1001 and takes
`ReadOnly=true` with `/tmp` and no capability. Migrations run in the image's `start.sh`. The signing certificate is made at install: a `shell`
recipe builds a self-signed PKCS#12 protected by the passphrase secret (which the unit lists first, so it exists by then) and stores it as base64,
read from `NEXT_PRIVATE_SIGNING_LOCAL_FILE_CONTENTS`; `start.sh` still prints "Certificate not found" because it only looks for a file.
Exercised: sign-up confirmed by e-mail, a PDF sent and signed, and `pdfsig` reports the signature valid with an untrusted issuer.

### docuseal

The whole ladder: `ReadOnly=true`, every capability dropped, `UserNS=keep-id:uid=1000,gid=1000`.
Measured with the application serving — Puma listening and the interface
answering — not just with the container up.

The mount goes one level deeper than it looks: `Volume=…/docuseal/data:/data/docuseal:Z`, not `:/data`. The app creates
`/data/docuseal/` itself on first start, and as a non-root user on a read-only filesystem it cannot
(`Permission denied @ rb_sysopen - /data/docuseal/docuseal.env`). Mounting the path it wants removes the creation step;
measured both ways before settling on it.

### dokuwiki

The official image as `www-data` (`UserNS=keep-id`), with `DropCapability=ALL` and `ReadOnly=true`.

### dozzle

The whole ladder: `ReadOnly=true`, every capability dropped, `User=1000`.
Measured with it connected — `Connected to Docker` in the log and the interface
answering — not just with the container up.

The health check is the binary's own subcommand, `/dozzle healthcheck`, in exec
form: the image ships no shell, so `CMD-SHELL` would fail.

### draftila

SQLite and local files, the project's defaults. `DropCapability=ALL` and `ReadOnly=true` work. `RunInit=true` because the process ignores SIGTERM and stopping took until SIGKILL. The image's `ADMIN_EMAIL`/`ADMIN_PASSWORD` variables failed at start in 0.8.0 (`Password must be at least 8 characters` with a longer one), so the account is created on the sign-up screen.

### drawio

`jgraph/drawio` 33.0.8, one container, measured (2026-12-23): the image is the project's own server on workerd (no more Java or Tomcat), runs as
uid 1001 and takes `ReadOnly=true` with `/tmp`, `DropCapability=ALL` and no capability; 27 MB of memory at rest. The export server is not an option:
`jgraph/export-server` reached end of life and the image no longer configures it (rule 22: one container, as the project ships it).

### duckdns

The linuxserver.io image: `CHOWN`, `SETGID`, `SETUID`. Pinned by digest, its tags are commit hashes.

### ech0

The whole ladder, measured: `ReadOnly=true` with `/tmp` as tmpfs, every capability dropped, `NoNewPrivileges`, and `UserNS=keep-id:uid=10001,gid=10001` (the `ech0` user of the image). Run as root, the entrypoint tries to `chown` the data folder and then to drop to that user with `su-exec`, and with no capabilities both fail (`chown: /app/data: Operation not permitted`, `su-exec: setgroups(10001): Operation not permitted`) — starting as the image user skips both, with no capability added. SQLite is the only database the project supports. The image tags carry a `v` (`v6.0.0`). `/healthz` answers 200; there is no `/health`.

### excalidash

**The database is an install option** (`database`, rule 22). The project's compose runs SQLite (`DATABASE_PROVIDER=sqlite`, in the backend's data folder), which is the default; PostgreSQL is the other database it supports (its guide: `DATABASE_PROVIDER=postgresql` and a `postgresql://` address, migrations run at start, both clients are in the backend image), so it is offered as `excalidash-backend-postgres` and `excalidash-postgres` (`postgres:16.14-alpine`, the guide's version, `User=70`, read-only, no capabilities). The backend of that variant answers to the same network alias (`excalidash-backend`), so the web interface needs no change, and its start command builds the address with the generated password (`excalidash-db-password`) before the image's own entrypoint runs. An install made before the option is read from the units on the host as `sqlite` (checked in a dry-run update); the data of one database is not moved to the other. Measured through systemd with PostgreSQL: the schema is created, the first-run choice (`/api/auth/onboarding-choice`) and a drawing made through the API are rows in the database, and the drawing is still there after a restart of the backend. The backend keeps `/app/prisma` (its secrets files) in the same folder in both, so the two backends mount it with `:z`. Not offered: the S3 storage for pasted images and the OIDC sign-in, which are settings of the backend's `.env`, not other containers.

### excaliself

**The default is what the project's compose runs**: the app and PostgreSQL 17 (`postgres:17-alpine`), the database the project documents (it applies its own migrations at start; the PGlite in-memory mode is only a preview and is not offered). The `DATABASE_URL` is built in the start command from the database password secret, as for ExcaliDash. Measured with a throwaway app and database (no tailnet node): the whole ladder is accepted — `ReadOnly=true` with `/tmp` as tmpfs, every capability dropped, `NoNewPrivileges`; the image already runs as `node`. `/api/health` answers 200 (it also proves the database is reachable) and the page redirects to the sign-in. The project asks for one replica only.

### faster-whisper

The project's image: `DropCapability=ALL` and `ReadOnly=true` work. The model is downloaded on the first start.

`gpu=nvidia` switches to the linuxserver.io `-gpu-legacy` image (the build for cards older than Turing; about 1.5 GB to
download), which needs the server to run as your own user (`UserNS=keep-id`, `PUID`/`PGID` 1000) to open the card,
`ReadOnly=false` and `CHOWN`, `SETUID` and `SETGID`. Pascal cards have no efficient float16, so the option sets
`WHISPER_COMPUTE_TYPE=int8`; without it the server never starts.

Measured on a GTX 1050 Ti with 36 s of synthetic Portuguese speech (CPU / GPU): `base-int8` 18 s / 4 s, `medium-int8`
77 s / 24 s, `turbo` 56 s / 9 s. `turbo` was as accurate as `medium-int8` and is the best choice for 4 GB. `large-v3`
loads but runs out of memory while transcribing.

A model is downloaded on the first start that uses it and an interrupted download starts over, so the unit allows 20
minutes to start: with the previous 5 minutes, a large model looped forever. The project moved to
`OHF-Voice/wyoming-faster-whisper`; releases are read from there.

### faved

The whole ladder, measured: `ReadOnly=true` with tmpfs on `/tmp`, `/var/run`
and `/var/log/apache2`, every capability dropped except `NET_BIND_SERVICE`, and
`UserNS=keep-id:uid=33,gid=33`.

The capability is there because Apache listens on port 80 **inside** the
container, which is privileged. The `UserNS=keep-id:uid=33,gid=33` is www-data, the user the image
itself drops to — without it the volume belongs to root and the app answers
with an empty page after silently failing to write: `touch: cannot touch
'/var/www/html/storage/...': Permission denied`. `qh` does the `podman unshare
chown` for you because the unit declares `User=`.

### fcaptcha

The whole ladder, measured: `ReadOnly=true` with `/tmp` as tmpfs, every capability dropped, `NoNewPrivileges`; the image already runs as `65532` and keeps nothing on disk (no database, no volume). `/health` answers 200. Redis (`REDIS_URL`) is only for several replicas sharing state and is not offered. The image tag has no `v` (`1.55.0`).

### ferdium-server

`DropCapability=ALL` as root. Two rungs above that were tried and refused:

- `ReadOnly=true` — the entrypoint clones the recipes with git and writes
  `/home/node/.gitconfig`: `could not create work tree dir 'recipes':
  Read-only file system`.
- `User=1000` — it installs pnpm globally on every start:
  `EACCES: permission denied, mkdir '/usr/local/lib/node_modules/pnpm'`.

### flexget

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### foldergram

The whole ladder, measured: `ReadOnly=true` with `/tmp` as tmpfs, every capability dropped, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the image has no `USER` and runs as root by default). It scans, builds thumbnails and previews (Sharp) and answers `/api/health` as an ordinary user with no capability. The image's `CMD` is `pnpm start`, and under `ReadOnly` Corepack tries to download pnpm from npm on every start (`HOME` is not writable by default, and with `HOME=/tmp` it downloads on each boot, so it needs the internet); `Exec=node scripts/run-workspace-script.mjs server start` is what `pnpm start` runs and starts offline, with `NODE_ENV=production` in the env file. `RunInit=true` because node as PID 1 ignores SIGTERM (the stop waited the full 10 s). The project has no healthcheck and no default login: the probe is `/api/health` through node (the image has no curl or wget), and the admin password is a secret (`INITIAL_ADMIN_PASSWORD`), without which the page is open to anyone who reaches it. SQLite is the only database; the Immich link is optional and read-only and is not set up here.

### folderhost

The project mounts a volume over `/app`, where the binary lives; here the binary stays in the image (`Entrypoint=/app/folderhost`) and only the data is mounted, at `/data`, which is the working directory. `DropCapability=ALL` and `ReadOnly=true` work. The port is published on loopback only, because the first account is `admin`/`123`.

### glitchtip

**The default is the project's compose** (`compose.sample.yml`): the all-in-one `web` (`SERVER_ROLE=all_in_one`, the worker inside), PostgreSQL and Valkey; there is no separate worker or migration container. Valkey is optional in the docs (an empty `VALKEY_URL` puts the queue and the cache in PostgreSQL) but the sample keeps it, so it stays. PostgreSQL runs with `max_locks_per_transaction=512`: without it anything that needs a lock fails with `out of shared memory`, event ingestion included. The sample uses `POSTGRES_HOST_AUTH_METHOD=trust` and a default password; here the database has a generated password. Measured: the whole ladder is accepted by the three — `ReadOnly=true`, every capability dropped, `NoNewPrivileges`, `UserNS=keep-id:uid=5000,gid=5000` for the app (the `app` user), `User=70` and `User=999` for the databases. The image has no `curl` or `wget`, so the probe is `python` fetching `/_health/` (200). The project releases on GitLab, so the tag (`7.0.1`) is fixed in the unit.

### gluetun

`--privileged` is gone (2026-12-11): the image needs a TUN device and `NET_ADMIN`, not the whole host. Measured with a throwaway WireGuard
configuration pointing at an address that answers nothing (so the tunnel never comes up, but everything gluetun sets up before it does): with
`--privileged` and with `--cap-add=NET_ADMIN` the log is the same, firewall and routing included, except `socket open not permitted ... try adding
NET_RAW`. `DropCapability=ALL` then asked, one error at a time, for `NET_RAW` (path MTU discovery), `NET_BIND_SERVICE` (`listen tcp :53: bind:
permission denied`, the DNS server) and `CHOWN` (`chown /tmp/gluetun/ip: operation not permitted, CAP_CHOWN is required`); with those four and
`NoNewPrivileges=true` the log has no warning left. `SETUID` and `SETGID` are not needed for WireGuard: they stay because gluetun runs OpenVPN as an
unprivileged user it creates, a path **not tested** here (no provider account); take them out if you only use WireGuard. Then exercised in isolation (2026-12-11, a throwaway WireGuard server in a container on a private network, the kernel module is available rootless): with the six capabilities, `no-new-privileges` and a PID limit the tunnel comes up (handshake on the server, traffic both ways), gluetun's DNS server runs on port 53, and a second container sharing its network namespace (the way Deluge uses it) reaches a service on the server's tunnel address; `CapEff` `0x34c1`, no `not permitted` in the log. The same run found the unit's `HealthCmd` was wrong: `wget --spider` sends a HEAD and gluetun's health server answers it with an error (exit 8, with `--privileged` too), so the check would never have passed; it is a GET now (`wget -q -O /dev/null`, exit 0). Still not tested: OpenVPN, and the internet through the tunnel (the throwaway server does not NAT).

### gitea

The default install is what the project's docs show first: the rootful image with SQLite (`GITEA__database__DB_TYPE=sqlite3` in the `.env`). The install option **database** adds the two other databases the same docs give compose examples for, PostgreSQL and MySQL:
`gitea-postgres` (`postgres:18.7-alpine`, the docs pin the major 18) and `gitea-mysql` (`mysql:8.4.13`, the docs pin only `8`), on a network of their own (`gitea-net`, alias `db`), the password a generated secret (`gitea-db-password`) that both sides read. What it gains:
a database that several Gitea instances or a backup tool can reach; what it loses: a container more, and a backup stops being the copy of one folder (the database has its own). Not offered: the `-rootless` image, which the docs say must not be mixed with the rootful one (a different data layout, not a mode).
Measured (2026-12-10, through systemd; the PostgreSQL one installed with `qh`, the MySQL one in a renamed copy): both databases run with `ReadOnly=true`, `DropCapability=ALL` and `User=70` / `User=999:999`; the install wizard
(`db_type` `postgres` / `mysql`, host `db:5432` / `db:3306`) creates its tables, a repository made through the API is a row in the database, and it is still there after a restart of Gitea and, for PostgreSQL, of the database (restarting the database also stops Gitea, rule 8: start it again).
Two traps found: the wizard wants `app_data_path=/data/gitea`, and the secret must have no trailing newline (the database user is created with the secret as it is, and the app sent it without the newline, which gave `Access denied`). Docker Hub's `gitea/gitea` still gets the releases (28.4.0 there as on `docker.gitea.com/gitea`).
The `.env` of a database option is turned on in the same file (`GITEA__database__*`); changing the database later moves the data, so `qh` refuses and asks to remove and install again. **The `GITEA__*` settings were silently ignored until `DAC_OVERRIDE` (found 2026-12-12 by opening the wizard):** the image's `setup` script writes `app.ini`, `chown`s it to `git` and then runs `environment-to-ini` as root, which applies every `GITEA__section__KEY` of the `.env` to that file; as root with no `DAC_OVERRIDE` it cannot open a file another uid now owns (`Command error: open /data/gitea/conf/app.ini: permission denied` in the log, nothing else complains), so the database, `ROOT_URL`, the secret key and the registration switch never reached `app.ini` and the wizard came up with the MySQL defaults (`localhost:3306`, user `root`, empty password). The unit now carries five capabilities; with it the wizard comes up with host `db:5432`, user `gitea`, the generated password already in the field and the tailnet address as the application URL. The `chmod … Operation not permitted` lines at the start that remain are the same script on folders already right (`FOWNER` is not added).

### gotify

The whole ladder, measured: `ReadOnly=true` with `/tmp` as tmpfs, every capability dropped, `NoNewPrivileges`, and `UserNS=keep-id:uid=1000,gid=1000`. The image has no `USER` and listens on port 80 by default; as a non-root user it needs `GOTIFY_SERVER_PORT=8080` (no capability). It writes only to `/app/data` (database, images, plugins). `/health` answers 200 (the image's own `HEALTHCHECK` uses `curl`). SQLite is the default and the only database offered (MySQL and PostgreSQL are supported by the project). The project turns on `/mcp` by default; it is off here. The image tags have no `v` (`3.2.0`).

### grav

The linuxserver.io image behind nginx. It runs with `PUID=1000` and needs `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` and `KILL` (without it, stopping ends in SIGKILL).

### hammer

The project's image, with its embedded PostgreSQL, runs as uid 1000 (`UserNS=keep-id`) with `DropCapability=ALL` and `ReadOnly=true`. The embedded database unpacks itself into `/tmp` (60 MB), hence a 256 MB tmpfs.

### heyform

The app, MongoDB 8.0 and Valkey (the queue). `DropCapability=ALL` and `ReadOnly=true` work. `RunInit=true` because Node ignores SIGTERM as the first process.

### hishtory-server

The linuxserver.io image (the project publishes none) with SQLite: `CHOWN`, `SETGID`, `SETUID`.

### hoppscotch

The all-in-one image (`hoppscotch/hoppscotch` 2026.11.1) plus PostgreSQL 15, as in the project's compose, measured (2026-12-23). The image
declares no user; it runs as uid 1000 with group 0 (the group the image leaves writable) and no capability. Refused: `ReadOnly=true`
(`EROFS: copyfile '/site/sh-admin-subpath-access/index.html' -> '...index.html.bak'`: it rewrites the front end with the `VITE_*` addresses at every
start). The migrations, a separate service in the compose, run in the unit's `Exec=` before the app. Subpath mode keeps it on one port. The
volume keeps the signing key of the desktop app's bundle server.

### immich

The project's compose has four containers: the server, the machine learning (faces, smart search, OCR), Valkey and PostgreSQL with VectorChord. All four are here, with the images the compose names; **PostgreSQL is not a choice** (the extension is mandatory). **The machine learning is the install option** (`ml`, rule 22): `local` (a container on the CPU, the default, what the compose starts), `cuda` (the `-cuda` image of the same release on an NVIDIA GPU) and `remote` (no container here: the server asks another machine, whose address is set in the admin settings, *Machine Learning*). The other acceleration images (`-rocm`, `-openvino`, `-armnn`, `-rknn`) are not offered: none could be tested here. The machine learning unit is on only for the value that names it, and it is **wanted by** the server (`Requires=immich.service` in its own unit makes the install write it as a `Wants=`), so a crash of the machine learning does not take the server down. An install made before the option is read from the units on the host as `local` (checked in a dry-run update). **Video conversion on the GPU is an install option** (`transcode`, rule 22): `cpu` (the default) or `nvidia` (`requires` `nvidia-gpu`), whose drop-in only adds the CDI device to the server; turn NVENC on afterwards in Administration > Video transcoding. Measured on a GTX 1050 Ti (2026-12-22), installed with `--option transcode=nvidia --option ml=remote`: with `accel=nvenc` set through the API, a 90 s 1080p H.265 upload was converted with `/usr/bin/ffmpeg` showing in `nvidia-smi` (206 MiB, encoder peak 65%), the hardening unchanged (`ReadOnly`, `DropCapability=ALL`, `UserNS=keep-id`). VAAPI was not tried (no Intel or AMD here).

**The CUDA unit runs as the container's root** (`User=0:0`, the host user itself in rootless, with `DropCapability=ALL` and a read-only root), not with `UserNS=keep-id`: with `keep-id` crun fails to start it with `mount_setattr /run/nvidia-persistenced/socket: Operation not permitted`, and the NVIDIA device files are `root:video 0660` anyway (see ollama). Measured through systemd on a GTX 1050 Ti with `v3.4.2-cuda`: `nvidia-smi` sees the GPU inside, ONNX Runtime lists `CUDAExecutionProvider`, the server reaches `http://immich-machine-learning:3003/ping`, and a photo uploaded through the API made the models load and show up in the GPU's memory. The log warns about the missing TensorRT-RTX libraries: harmless, the CUDA provider is the one used. The CPU and CUDA units share the three cache folders, so they mount them with `:z`, and both answer to the network alias `immich-machine-learning`. The `remote` mode was measured too: the server, Valkey and PostgreSQL start healthy and answer `/api/server/ping` with no machine learning container. **Measured on the GPU (2026-12-22), installed through `qh --option ml=cuda`:** the stack came up healthy, and the server reaches the CUDA unit through the same network alias as the CPU one (`immich-machine-learning`), so nothing is set in the admin settings. A prediction sent to it (a colour photo with a face; a grayscale JPEG fails with `PyCMSError: cannot build transform`, which is the image, not the GPU) loaded the CLIP visual model (`ViT-B-32__openai`) and the face detection and recognition (`buffalo_l`) with `CUDAExecutionProvider` on a GTX 1050 Ti (Pascal, sm_61), the process holding 608 MiB of VRAM (687 → 1362 MiB in total) and `nvidia-smi` working inside the container. The `TRT-RTX ... may fail with SIGSEGV or dlopen errors` lines in the log are the unused TensorRT provider, not a failure.

### instagram-monitor

Everything, measured on `v4.0.2`: read-only root with `/tmp`, no capabilities,
`UserNS=keep-id:uid=10001,gid=10001` (the image's built-in `instagram` user). `PodmanArgs=--init`
because the Python process spawns children (instaloader sessions) that need
proper zombie reaping — the upstream compose sets `init: true`.

### kavita

The project's image runs as root with `DropCapability=ALL` and `ReadOnly=true`. The linuxserver.io option needs `CHOWN`, `SETGID`, `SETUID` and a writable root, and keeps its own config folder.

### keeper

The standalone image (the project's recommended start) carries PostgreSQL, Redis and Caddy under s6; about 750 MB of memory and 140 processes, hence `PidsLimit=512`. All of `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETUID`, `SETGID`, `KILL` and `NET_BIND_SERVICE` are needed. The API ignores SIGTERM, and s6 then waited for it until Podman killed everything, PostgreSQL included (seen with the default capabilities too); the mounted `timeout-kill` file makes s6 kill the API after 5 s, and the database shuts down cleanly. `ReadOnly=true` was not tried.

### kept

The whole ladder, measured: `ReadOnly=true` with `/tmp` as tmpfs, every capability dropped, `NoNewPrivileges`, and `UserNS=keep-id:uid=1000,gid=1000` (the `node` user). The image starts as root only to fix the ownership of `/app/data` and drop to `PUID`/`PGID`; starting as the image user skips it, with no capability added. SQLite is the only database. `/health` answers 200. The project's compose sets `KEPT_CORS_ALLOW_ALL=1`, which its own comment says lets any website reach the unauthenticated sign-in and setup endpoints from a browser; it is left off here.

### kiwix

The whole ladder: `ReadOnly=true`, every capability dropped, `UserNS=keep-id:uid=1001,gid=1001` — the
`user` the image itself runs as. Measured with a real library downloaded and
served, not just with the container up.

`ReadOnly=true` does not stop the download: the volume is a bind mount, and
read-only applies to the container's own filesystem.

`Exec=*.zim` is not a shell trick that happens to work: the image's own `start.sh` builds `kiwix-serve --port=$PORT $@` and
runs it **unquoted**, from `/data`. The glob is expanded there, so every `.zim` in the volume is served and a new one only
needs a restart.

### komga

The whole ladder: `ReadOnly=true`, every capability dropped, `UserNS=keep-id:uid=1000,gid=1000`.
Measured with the application actually up — `Started ApplicationKt` in the log
and `/actuator/health` answering 200 — not just with the container running.

`HealthStartPeriod=90s` is not padding: a JVM takes about eleven seconds to
boot here before the first scan, and a cold library takes longer.

### lazylibrarian

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### librenms

Measured on `26.11.0` (the official `librenms/librenms` image, which runs the web app, cron and SNMP under s6-overlay) with `mariadb:12.3.4` and `redis:7.2-alpine`.
The database and Redis took everything: read-only root (`/tmp`, and `/run/mysqld` for MariaDB, as tmpfs), no capabilities, `User=999`. The app needs seven
capabilities, found by taking each out of a working set: `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETUID` and `SETGID` (the start fixes the owners of `/data` and drops to the
`librenms` user: without any of them the container does not come up) and `NET_BIND_SERVICE` (`snmpd` binds 161: without it the `snmpd` service exits with 1 in a loop);
`NET_RAW` is kept for the ICMP ping of the polling, which the upstream compose also lists, and was **not** tested against a device. `KILL` was not needed (the upstream
compose lists `NET_ADMIN` too, and it was not needed either). Refused: `ReadOnly=true` (not tried: the image writes in several places) and a non-root `User=` (s6-overlay
starts as root and drops users itself).

The dispatcher is the same image started as `SIDECAR_DISPATCHER=1`, and needs the same set without `NET_BIND_SERVICE`: without `FOWNER` or without `SETUID`/`SETGID` the
Python service (`librenms-service.py`) never starts while the container still turns `healthy` — its probe looks for that process, not for the s6 service, which would
always be found. The two optional receivers (`snmptrapd` and `syslogng`) are the same image with the dispatcher's set plus `NET_BIND_SERVICE` (162 and 514 inside), and were
not pruned. The host publishes them on 5162 and 5514, since a rootless Podman cannot publish below 1024.

Idle, the app takes ~155 MB (150 processes), the dispatcher ~71 MB (72), MariaDB ~207 MB and Redis ~9 MB. First start runs the migrations (a couple of minutes), hence
`HealthStartPeriod=120s`. Tested: the web installer answers on the local port (302 to the installer). Not tested: the installer to the end, a device, a poll, an alert, the receivers.

### limesurvey

The community image (the project publishes none) with MariaDB 11.4, the version its compose uses. It runs as `www-data` (`UserNS=keep-id:uid=33`) with `DropCapability=ALL`; `ReadOnly=true` was not tried, the entrypoint writes its configuration inside the image. The encryption keys come from secrets, so encrypted answers survive a new container.

### linkstack

`linkstackorg/linkstack` v4.8.8 (Apache and PHP, SQLite), measured (2026-12-23). The image keeps code and data together in `/htdocs`, which the
project mounts as one volume: `ExecStartPre` copies it from the image on the first start only, and from then on LinkStack's own updater moves the
version (the tag changes PHP and Apache). The tag appears twice in the unit, in `Image=` and in the `ExecStartPre`: bump both. Refused:
`ReadOnly=true` (`can't create /etc/php83/conf.d/40-custom.ini: Read-only file system`) and dropping `NET_BIND_SERVICE`
(`make_sock: could not bind to address 0.0.0.0:80`). `RunInit=true` because the entrypoint shell does not pass SIGTERM on. The proxy talks to
port 443, so the app builds `https` addresses.

### listmonk
Read-only root, no capabilities and uid 1000 through `UserNS=keep-id` were all accepted: the image's entrypoint only warns that it cannot `chown` `/listmonk`. `/tmp` takes CSV imports and large uploads.

### macos

`dockurr/macos` has the same GPU switch as the other VM images (`GPU=Y`, default `N`), measured on this host (2026-12-22) with the CDI device and the `modeset` secret of the ChromeOS option: QEMU started with `egl-headless,rendernode=/dev/dri/renderD128` and `virtio-vga-gl` and the log said `Hardware rendering enabled on NVIDIA render node`. Two catches. **`VGA` has to be `virtio` too**: macOS's default is `vmware`, and the GPU branch only knows `virtio` and `std`, so with `GPU=Y` alone QEMU dies at once with `-device vmware: 'vmware' is not a valid device model name` and the unit restarts in a loop. And **the guest cannot use it**: macOS has no VirtIO GPU driver, so the render node is configured on the host side only; the guest was not exercised (the full install is a 64 GB disk and a long download), and a black screen after the boot picker is the likely result. There is no option for it here for that reason; the unit passes `-/dev/dri` and leaves `GPU` off.

### manyfold

The `solo` image (one container, SQLite), the project's simple deployment. `CHOWN`, `SETGID`, `SETUID`, `KILL`.

### medusa

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### monica

The project's image moved: `ghcr.io/monicahq/monica-next` no longer answers (the registry denies it), and the repository's `main` is now the v6 preview, built as **`ghcr.io/monicahq/monica`** with only branch tags (`main-apache`, `main-fpm`, `main-fpm-alpine`) and `latest-apache`: no version tag exists for it (the releases, `v6.0.0-preview.2` among them, publish none), so the unit keeps the digest pin (rule 9) on `main-apache`, amd64 only. The pinned digest is the index's, taken from the registry (`Docker-Content-Digest`), not the one `podman inspect` shows (that is the amd64 manifest's). **The image now runs as `monica` (1000)** and Apache has to bind port 80: the unit says `UserNS=keep-id:uid=1000,gid=1000` (so `qh` gives the data folder to that uid; without it the entrypoint dies at `mkdir: cannot create directory 'storage/logs'`) and `Sysctl=net.ipv4.ip_unprivileged_port_start=0` (as seafile, wordpress and octoprint do). Measured through systemd: migrations and seeders run on the first start, `/login`, `/register` and `/up` answer 200, the SQLite file is written by uid 1000, healthy. Sign-up goes through the page's own script, so it was not exercised from the command line. `ReadOnly` and `DropCapability=ALL` were not tried on the preview.

**The database is the install option** (`database`): `sqlite` (the default, the project's own) or `postgres`, PostgreSQL 17 in its own container (`monica-postgres`, `User=70`) on a private network. The preview's `config/database.php` lists `sqlite`, `mysql`, `mariadb`, `pgsql` and `sqlsrv`; PostgreSQL is the one offered next to SQLite. The `DB_DATABASE` that used to sit in the unit moved to the option's `.env` lines (the unit's `Environment=` would have beaten the `.env`), with `DB_CONNECTION`. Measured through `qh` with PostgreSQL: the migrations created 126 tables in the `monica` database and `/register` answered 200; with SQLite the page answered as before. As with other options, the `.env` is kept when a service is removed, so switching databases on a machine that had the other means clearing the `DB_*` lines by hand.

### mstream

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### mylar3

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### n8n

The default is the project's own start: SQLite, one container. The install option **mode** adds what the docs describe for growing: **PostgreSQL 18** (`n8n-postgres`; the docs list 17 and 18 as supported, 16 for compatibility; `DB_TYPE=postgresdb` and `DB_POSTGRESDB_*` in the `.env`, the password the secret `n8n-db-password`
as `DB_POSTGRESDB_PASSWORD`, so no address has to be built), and the **queue mode** (`EXECUTIONS_MODE=queue`, `QUEUE_BULL_REDIS_HOST=redis`, a `redis:7.4-alpine` and an `n8n-worker` started as `n8nio/n8n worker`, sharing the encryption key and the database). The docs warn against queue mode on SQLite,
so it comes with PostgreSQL. Gains: executions run outside the editor's process, and the database is one a backup tool can dump; loses: three containers more and the one-folder backup. Not offered: the webhook processors (`n8nio/n8n webhook`) and multi-main (Enterprise).
Measured (2026-12-10, `qh` install in queue mode, through systemd): the owner set up through the REST API, a workflow with a webhook activated, `GET /webhook/qhqueue?x=1` answered `{"ok":"queue-1"}` and the worker's log says `Worker started execution 1 (job 1)` / `finished`, the execution a row in `execution_entity`
with mode `webhook`. The database and Redis run with `ReadOnly=true`, `DropCapability=ALL`, `User=70` / `User=999`; the worker has the main unit's hardening (`DropCapability=ALL`, `UserNS=keep-id`, its own `.n8n` folder, the `/healthz` its probe asks for turned on with `QUEUE_HEALTH_CHECK_ACTIVE`). **Not run on its own:** the PostgreSQL-only mode (it differs from the queue one by the three queue lines and the two extra units).
A thing `qh` showed: its post-install check ran before the worker had started (it waits for the main unit, `Requires=`) and reported the service as not working; the worker came up healthy half a minute later.

### nextcloud

Measured on `35.0.3` (the official `nextcloud` image) with `postgres:17.11-alpine`, `mariadb:11.8.9`, `redis:7.4-alpine` and `nginx:1.30.8-alpine-slim`. The databases and Redis took
everything: read-only root (`/tmp`, `/var/run/postgresql`, `/run/mysqld` as tmpfs), no capabilities, `User=70` (Alpine's PostgreSQL), `User=999` (MariaDB, Redis). Both databases were
tried with the real app: the installer ran and `status.php` answered `installed: true`. The app needs six capabilities, each one taken out of a working set and refused:
`CHOWN`, `DAC_OVERRIDE`, `FOWNER` and `SETUID`/`SETGID` (the start copies the application into `/var/www/html` and hands it to `www-data`: without any of them `rsync` ends with 23 and the
container restarts in a loop) and `NET_BIND_SERVICE` (Apache listens on 80). In the PHP-FPM mode the app listens on 9000 and needs only the first five (that was tested), but its unit
keeps the six, since a drop-in cannot take a capability away.

The cron unit runs `busybox crond`, which drops to `www-data` for every job: with no capabilities each run logged `crond: can't set groups: Operation not permitted` and `lastcron` stood still
while the container looked `healthy` (its probe only looks for the process); with `SETUID` and `SETGID` the jobs run and `lastcron` moves every five minutes. The nginx of the FPM mode needs
`CHOWN` (its temp folders), `SETUID`/`SETGID` (the worker user) and `NET_BIND_SERVICE` (80): each of the four taken out ended in an `[emerg]`. Tested end to end: nginx in front of the FPM app answers
`status.php` with `installed: true`. Refused: `ReadOnly=true` on the app (not tried: it writes the whole of `/var/www/html`) and a non-root `User=`.

The default database is SQLite (the repository's rule); the setup is only done by the image when `SQLITE_DATABASE` (or the variables of another database) is set, otherwise it opens the web installer.
The trusted domains and the proxy come from `NEXTCLOUD_TRUSTED_DOMAINS` and `TRUSTED_PROXIES`; `OVERWRITEPROTOCOL` is left out, so the local `http` address keeps working.

### ngircd

The linuxserver.io image: `CHOWN`, `SETGID`, `SETUID`, `DAC_OVERRIDE` and `KILL` (without it, stopping ends in SIGKILL).

### nzbget

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### nzbhydra2

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### ombi

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### opengym

Measured on `1.4.5`: two images, the API (`opengym-api`, Node on Alpine) and the web (`opengym-web`, nginx with the frontend, which proxies `/api` to the API). The API took the whole ladder:
read-only root with `/tmp` as tmpfs, every capability dropped, `User=1000` (the image's `node` user; the data folder is handed to it by the install). The web needs `NET_BIND_SERVICE` (nginx listens on 80) and nothing else:
`CHOWN`, `SETUID` and `SETGID` were each taken out and the page and `/api/health` still answered (the three listed are `NET_BIND_SERVICE`, plus `SETUID` and `SETGID` so that the workers drop to the `nginx` user; with only
`NET_BIND_SERVICE` they run as root with no capability left). Refused: `ReadOnly=true` on the web (`20-envsubst-on-templates.sh: /etc/nginx/conf.d is not writable`, with `/etc/nginx/conf.d`, `/var/cache/nginx` and `/var/run` as tmpfs).

The web renders its nginx config at start and asks a DNS server for the address of the API at every request. It defaults to Docker's `127.0.0.11`, which does not exist here: the network of the app has a **fixed subnet**
(`10.77.145.0/24`), so the DNS of Podman's network is always `10.77.145.1`, which is what `RESOLVER` carries. Passkeys are tied to the exact hostname and only work over https (or `localhost`): `RP_ID` and `ORIGIN` are the
tailnet address, and the app is marked `requires_https`. The first profile created becomes the administrator (`FIRST_USER_ADMIN=1`).

Healthy takes a few seconds and ~60 MB for the two. Tested through the tailnet address: the sign-in page renders. Not tested: creating a profile with a passkey, a workout, the import, the optional MCP container (not offered).

**No install option.** The project's compose (`SELF_HOSTING.md`: "two small containers (a web server and an API) plus a folder of your data") has exactly these two services and no optional piece: the web proxies `/api` to the API and the data is a folder (SQLite), so there is no database, broker or profile to leave out.

### deck-lotus

One Node container with SQLite. It took every flag, tested with the app running (sign-in through the API, the card data imported, the health check): `ReadOnly=true` with a 64 MB `/tmp` on tmpfs, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the image's own `node` user; the engine does the `podman unshare chown` of the data folder). The image runs as root if `User=` is left out. The first start imports the MTGJSON card data into `/app/data` (about 550 MB, three to four minutes), so the health check waits 300 s before it counts.

### docker-android

`halimqarroum/docker-android:api-33` (API 33, Google APIs, x86_64, the emulator headless with `-ranchu`), pinned by digest because the project publishes no release and the tags are variants (`api-33`, `api-33-playstore`, `-cuda`) that are rebuilt in place. The image is 2.7 GB compressed and **11.3 GB** on disk; the host needs `/dev/kvm`. **The `-cuda` tags (the GPU variant), measured on a GTX 1050 Ti (2026-12-22):** the `api-33-cuda` image (2.5 GB) with the CDI device (`AddDevice=nvidia.com/gpu=all`) and the same unit starts and boots (healthy, `GPU - host` in the log), and the emulator process shows up in `nvidia-smi` (112 MiB, through Vulkan, `Found physical GPU 'NVIDIA GeForce GTX 1050 Ti'`), but **the OpenGL ES the guest draws with is still software**: `dumpsys SurfaceFlinger` says `llvmpipe`, and the log has `Your GPU cannot be used for hardware rendering`, because the emulator's GL runs on the image's Xvfb, which has no NVIDIA GLX. Two attempts to force it failed the same way: `-gpu angle_indirect` (ANGLE chose the bundled `llvmpipe` Vulkan) and, on top of it, `VK_ICD_FILENAMES` pointing at the NVIDIA ICD (the emulator ignores it). So the GPU tags give no hardware drawing here without an X server on the NVIDIA driver, and the default tag stays; no option was added.

Measured on 2026-12-22: `ReadOnly=true` with `Tmpfs=/tmp` (48 KB used) and `Tmpfs=/root/.android` (3.5 MB), every capability dropped, `NoNewPrivileges=true`, `PidsLimit=1024` (187 at rest) — Android booted to the home screen in about a minute, `adb shell` answered and a screenshot came back. Still root in the container (the image keeps its SDK and keys under `/root`); the AVD lives in the `/data` volume and a setting changed in Android survived a restart.

Refused, with the error: **SELinux confinement.** With the default label, and with `container_kvm_t`, `qemu-system-x86_64-headless` dies with `SIGSEGV` (`SEGV_ACCERR`, the instruction pointer in a data page) about 25 s after `Emulator is performing a full startup`; with `SecurityLabelDisable=true` it boots every time. It is the one trade-off of this unit (rule 16): the label is off for this container only.

Things upstream does that do not fit: `SKIP_AUTH=true` is its default (any client may `adb connect`), so the port is published on `127.0.0.1` only; the start script forwards ADB from `eth0`, which the default rootless network (pasta) does not have, hence the unit's own network; and the emulator ignores SIGTERM, so a stop takes the full timeout and then kills it — the locks it leaves in the AVD (`multiinstance.lock`, `hardware-qemu.ini.lock`) make the next start fail with `Running multiple emulators with the same AVD`, which is why `ExecStartPre=` removes them. `-partition-size` takes a space, not `=` (`unknown option`). The image defaults to 8 GB of RAM and 4 cores; the unit asks for 4 GB and 2 (the emulator measured 5.4 GB at rest).

### doory

Measured on `0.3.1`: two images, `doory-backend` (Django on Python 3.14: the API under gunicorn, and the same image under uvicorn for the real-time server) and `doory-frontend` (nginx
with the built web app, user 101, port 8080). All three took the whole ladder: read-only root, every capability dropped, a non-root user (`User=10001` for the backend, the image's own 101 for the web).
Each needed its own tmpfs, found by running read-only: the API writes the static files at start (`/app/staticfiles`, 16 MB: without it `OSError: [Errno 30] Read-only file system: '/app/staticfiles/admin'`)
and a control socket (`/app/.gunicorn`: without it gunicorn logs `Control server error` and goes on); the web renders its nginx config at start (`20-envsubst-on-templates.sh: /etc/nginx/conf.d is not writable`, so
`/etc/nginx/conf.d` and `/var/cache/nginx` are tmpfs). Podman makes a tmpfs `0755`, which the non-root user cannot write: all of them carry `mode=1777`.

SQLite, which the project does not document for production (its Docker and manual installs both use PostgreSQL; SQLite is the default of `DATABASE_URL` for development), was tried first: the migrations apply, the API
and the real-time server answer, so it is the database (a single file in `/db`, shared by the two Python containers; the cache is a table of it). Its weak point is concurrent writes from the two processes under
many editors at once, which was not tested. The database folder must **not** be mounted over `/app/data`: that folder holds the presets and the starter templates that ship in the image (`FileNotFoundError: size_presets.json`).

The nginx finds the API and the real-time server by their network aliases (`doory-api`, `doory-realtime`) with the DNS of the container, so the network needs no fixed subnet; `doory-mcp` has no container (the optional MCP server
is not offered), and nginx logs `doory-mcp could not be resolved` only if someone calls `/mcp`. The first process in the API is `RunInit=true`, which reaps the Chromium of the PDF export; `ShmSize=512m` is for that browser too.
PostgreSQL is an install option (the default stays SQLite): it is what the project's own compose uses, and it is `postgres:17.11-alpine` with the same ladder as the other apps (read-only root, `/tmp` and `/var/run/postgresql` as tmpfs,
no capabilities, `User=70`). It was tried with the real image of the app: the API ran its 39 migrations on it and the API and the real-time server turned `healthy` against it. The password is a generated secret that both Python units
receive as `DOORY_POSTGRES_PASSWORD`; the connection address is built at start by a small `sh -c` around the image's entrypoint (`DOORY_DATABASE=postgres` switches it on, written by the option into `doory.env`), because a systemd
environment file cannot put a secret inside `DATABASE_URL`. The default SQLite address stays in the env file and is overridden only in that shell. Switching a site that already has data from SQLite to PostgreSQL starts an empty database:
the data is not carried over. Not tested: the unit set through the store (the plan was checked in a sandbox), many editors at once. The real-time server is an install option too (on by default): off, `REALTIME_ENABLED=false` goes into the API's environment and the unit is stopped and removed at the update; designs still created and read through the API (tested with the real-time container gone). The three optional pieces of the project's compose are install options. **Redis** (`redis:7.2-alpine`, started as the project does, `--save "" --appendonly no`: nothing is stored) has the whole ladder, with `/data` as tmpfs. The **MCP server** is the same backend image as the API, started with `uvicorn doory.mcp_asgi:application` on 8002 (the nginx of the web image already forwards `/mcp` to the alias `doory-mcp`), with the same ladder as the real-time server plus `ShmSize=512m` and a 1 GB limit like the compose; its probe answers `/mcp/health`. The **AI server** (background removal) has no published image: it is built here by a `.build` from `Containerfile.ai`, which carries the steps of the project's `deploy/ai-server/Dockerfile` (same pinned Python base) and fetches its `requirements.txt` and `app.py` by version from the project, since building from the repository's git address fails on this host; the models (`isnet-general-use` and `u2netp`, Apache-2.0) are baked at build time from rembg's release (909 MB image). It runs read-only, with no capabilities, as the image's user 10001, and answers `401` without the key. One difference from Docker: a read-only `/tmp` that Podman makes from the image copies `/tmp/numba` as root's, and every request failed with `RuntimeError: cannot cache function ... no locator available`; `NUMBA_CACHE_DIR=/tmp/nb` (a folder the image does not have) fixes it, and with it both models cut a test image. It was measured at ~1.9 GB after the heavy model, so the limit is 3 GB (the compose's 2 GB leaves no room). The key is a generated secret: the server reads it as `API_KEY` and the API unit sends it as `Authorization: Bearer` to the provider the option declares (`AI_PROVIDER_1_*`). Tested on the host with the three options on: all `healthy`, `/mcp/health` answers 200 through the tailnet address, Redis answers from the API container, and the API container reaches the AI server with the key. Not tested: an MCP client with a token, background removal through the editor, two real-time workers on Redis. The content options (fonts and templates, elements, audio, model) are the project's own start flags (`DOORY_SYNC_FONTS`, `DOORY_SEED_TEMPLATES`, `DOORY_SYNC_ELEMENTS`, `DOORY_SYNC_AUDIO`, `DOORY_SYNC_MODELS`), which the entrypoint of the API runs before it serves; they live in the app's own `doory.env`, which the API, the real-time server and the web all read, since the options write into the main unit's `.env`. The API therefore waits up to ten minutes to become healthy (`HealthStartPeriod=600s`, `TimeoutStartSec=660`), and the update that turns them on needs `--rollback-wait` above the default 120 s. The template categories (`seed_gallery`) come from a second `ExecStartPost`. The administrator is made by an `ExecStartPost` of the API unit (`manage.py createsuperuser --noinput`, with the address and the password of the container's environment, the password being a generated secret): it runs once the API is `healthy`, and an existing account makes it fail harmlessly (the `-` in front of it). It was tested: the account exists with `is_staff` and `is_superuser` and the secret authenticates it. The site is served over https only (secure cookies, `SITE_URL` is the tailnet address). Idle: ~13 MB the web, ~330 MB the API, ~110 MB the real-time server. Tested: the home page through the tailnet address and the
three `healthy`. Not tested: signing in, creating a design, an export (PDF, image, video: Chromium and ffmpeg), two people editing at once.

### overtchat

**The default is the project minimal compose** (`compose.minimal.yml`: the app and Redis). The full source stack also starts SearXNG, Kokoro (speech), and opt-in speech-to-text and code-sandbox containers; they are not offered yet (the sandbox needs `CHOWN`, `SETUID`, `SETGID`, `DAC_OVERRIDE`, `FOWNER` and `KILL`, and a network without internet). The project says the app no longer needs Redis, but keeps it in both compose files, so it stays. Measured: the whole ladder is accepted — `ReadOnly=true`, `/tmp` as tmpfs, every capability dropped, `NoNewPrivileges`, and `UserNS=keep-id:uid=1001,gid=1001` (the `nextjs` user of the image). The image has no `wget` or `curl`, so the probe is `node` fetching `/health` (200).

### oxicloud

The image's entrypoint starts as root to `chown` the storage and then runs the server without `exec`. Here it runs as uid 1001 (`UserNS=keep-id`) with the binary as the entrypoint: with the script, stopping took until SIGKILL. `DropCapability=ALL` and `ReadOnly=true` work. PostgreSQL 18.2 is the version the project's compose pins; the server listens on 127.0.0.1 unless `OXICLOUD_SERVER_HOST` says otherwise.

### oxynote

One container with its own PostgreSQL 18, a Caddy front door and the Node app (`launcher.mjs` starts them all); external PostgreSQL, Valkey, S3 and SMTP are optional and not offered. The whole ladder, measured: `ReadOnly=true` with `/tmp` as tmpfs (128M), every capability dropped, `NoNewPrivileges`, and `UserNS=keep-id:uid=65532,gid=65532` (the `oxynote` user). As root-less with no `UserNS` the data folder is not writable (`cannot persist the generated secret "auth-secret" under /oxynote/data/secrets`). The page has no health route of its own: every path answers 302 to `/login`, so the probe is `/login` (200). The sign-in page shows the default administrator and its password, hence the loopback-only host port. `--stop-timeout 60` in the project's examples becomes `TimeoutStopSec=90`.

### paperless-ngx

The Tika unit's image (Ubuntu minimal with Java) has `bash` and no `curl` or `wget`: the probe is the same `/dev/tcp` one as
cookcli's, on port 9998 and `GET /version`, which answers `200` (measured, with `ReadOnly` and every capability dropped).

### nuvio

The Nuvio backend is the project's Supabase stack, ten units. What each took, measured with the app running (sign-up through the gateway, an avatar read back from storage, the migrations and the avatar upload of `nuvio-setup`):

- `DropCapability=ALL` with nothing added: auth, REST, storage, imgproxy, edge functions, the dashboard and the setup unit.
- `nuvio` (Caddy) needs `NET_BIND_SERVICE`: the binary carries that file capability, and with every capability dropped `exec /usr/bin/caddy` fails with `operation not permitted`, even though it listens on 8080. It is also `ReadOnly=true` with `/data` and `/config` on tmpfs.
- `nuvio-kong` and `nuvio-db` keep the default capabilities and run as the image's own user: Kong's entrypoint writes its declarative config under `/usr/local/kong`, and the Supabase Postgres entrypoint initialises and `chown`s the data folder as root before dropping to `postgres`. Neither was taken further.
- The database's `/etc/postgresql-custom` is a **named** volume, not a bind: the image keeps its Postgres config there, and a bind mount hides it (`configuration file "/etc/postgresql/postgresql.conf" contains errors`); a named volume is filled from the image on first use.
- The PostgreSQL password reaches auth, REST and storage as `PGPASSWORD` from the podman secret, so no connection string carries it (PostgREST's image has no shell to build one in).
- The two API keys are not random: they are JWTs signed with the JWT secret, so the `nuvio-anon-key` and `nuvio-service-role-key` recipes read `nuvio-jwt-secret` back with `podman secret inspect --showsecret` and sign with `openssl`. That needs the JWT secret created first, which the manifest order guarantees.
- Not run: Studio, Realtime and the connection pooler of the project's compose (Studio is an admin UI reached by SSH tunnel; Realtime is behind a profile and the project's guides do not require it).
- `nuvio-pgweb` (the optional database admin, pgweb 0.17.0) took every flag with no change: the image already runs as its own `pgweb` user, so it needs no `User=`; `ReadOnly=true` with `/tmp` on tmpfs and `DropCapability=ALL`. Tested running: no password answers 401, the user and password answer 200, a `select` runs and a `create table` is refused (`--readonly`). The database password reaches it as an environment secret and the URL is built in the shell at start, since the image has no other way to take it.

### bentopdf

The self-hosted build (`bentopdf-simple`; the project's plain `bentopdf` image is the commercial build) is static files on `nginx-unprivileged`, so it already runs as `nginx` (uid 101) on port 8080. It took every flag, tested running (the home page answering 200 and the `/pt/` page redirecting): `ReadOnly=true` and `DropCapability=ALL`, with three tmpfs that nginx needs because the image has no writable path: `/tmp` (64 MB), `/etc/nginx/tmp` (the pid file, `mode=1777`) and `/var/cache/nginx` (the temp folders, `mode=1777`). Without the last one it exits on `mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system)`. The image has no `curl`, so the probe is `wget --spider`. The engine reads the version from the GitHub release `v2.8.12`; the registry carries it as `v2.8.12` and `2.8.12`.

### flatnotes

A Python (FastAPI/uvicorn) server with a Vue front end, the notes as plain `.md` files in `/data` and a search index beside them. Its start script runs `chown -R` and `gosu` only when it starts as root; with `--user` it `exec`s uvicorn as it is. It took `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000`, tested running with podman and installed through `qh` (the token login over the tailnet address with the generated password, a wrong one answering 401, the API answering 401 without the token, a note created through the API and found by the search, saved as `QH test.md`): the engine does the `podman unshare chown` of the data folder. `ReadOnly=true` was refused: at each start it rewrites `client/dist/index.html` inside the image (`OSError: [Errno 30] Read-only file system: 'client/dist/index.html'`), and a single file of the code folder cannot be a tmpfs. 4 processes at rest; it stops in under a second.

### paraph
Read-only root, no capabilities and the image's uid 10001 through `UserNS=keep-id` were accepted. SQLite is the default, as in the project's quick start; PostgreSQL 16 is the install option, from its second compose. With it the unit's entrypoint is replaced to build the database URL from the secret.

### phpmyadmin

The official image (Apache and PHP): `CHOWN`, `SETGID`, `SETUID`, `DAC_OVERRIDE` and `NET_BIND_SERVICE`.

### pikaraoke

The whole ladder, measured: `ReadOnly=true` with `/tmp` as tmpfs, every capability dropped, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the `pikaraoke` user of the image, so the songs and data folders stay yours on the host). The web UI, `/splash` and `/queue` answered 200 and the database and settings were written. The one thing `ReadOnly` costs: on start the app tries to upgrade yt-dlp with pip into its virtualenv and fails (`Failed to upgrade yt-dlp`, harmless, the shipped version runs); that self-update is exactly the unpinned code rule 9 keeps out, so it stays refused and the fix for a broken downloader is a newer image. `RunInit=true` because the app as PID 1 ignored SIGTERM (the stop waited the full 10 s). The image runs headless: the player is the `/splash` web page, opened in a browser on the TV, so no display or audio device is passed. `-u https://pikaraoke.${TAILNET}.ts.net` only sets the address shown in the QR code. The admin password is not a secret here: the project only takes it as a command-line argument (it would show in the process list) or from its Information page, which saves it in the data folder. The image carries its own `HEALTHCHECK` on `/`; the unit's probe is the same with curl.

### piper

The project's image: `DropCapability=ALL` and `ReadOnly=true` work. The model is downloaded on the first start.

### plane
The default is the project's own compose (12 containers), not the all-in-one image. The migrator is not a unit of its own: `plane-api` runs the migrations before it starts. All containers took a read-only root and no capabilities; the proxy listens on 8080 (`SITE_ADDRESS`) so it needs no `NET_BIND_SERVICE`. PostgreSQL 15, Valkey 7.2, RabbitMQ 3.13 and the `pgsty/silo` object storage are the ones the compose ships.

### pyload-ng

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### quackback

**The default is the project's production compose** (`docker-compose.prod.yml`): the app, PostgreSQL 18 with `pg_cron` and `pgvector`, and Silo (the community fork of MinIO that the project moved to) with a private bucket the app serves at `/api/storage`. The project publishes no image for its database, so `quackback-postgres.build` builds the steps of its `docker/postgres/Dockerfile` on `postgres:18.7` (the `Containerfile` is a managed file). `quackback-silo-init` makes the bucket once and stays idle (a one-shot container would break `Restart=always`); it is healthy only while the bucket exists. The browser sidecar of "Import your brand" (profile `browser`, 1.3 GB, custom seccomp) is not offered. Measured with throwaway containers (no tailnet node): the whole ladder is accepted everywhere — `ReadOnly=true`, every capability dropped, `NoNewPrivileges` (the database runs as `User=999`, `mc` needs `--config-dir /tmp/mc` because its home is read-only). `/api/health/ready` answers 200 and the migrations run on the first start. Without an email provider the invites and magic links are only written to the log: fill one in `quackback.env`. **The database image is built on the host** (`quackback-postgres.build`, the project has no published one) and the build forces IPv4 for `apt` (`-o Acquire::ForceIPv4=true`): on 2026-12-12 the first build on this host failed with `Network is unreachable` toward the IPv6 address of `apt.postgresql.org` (the rootless network has no IPv6 route) and the second one, minutes later, went through. Run through systemd on the real host the whole chain (`.build` → PostgreSQL → Silo → bucket init → app) came up healthy, `/api/health/ready` answers 200, the extensions `pg_cron` and `vector` are there and the bucket exists.

### qemu

`qemux/qemu` (any OS in a QEMU VM, installed as the variant `qemu-alpine` here), the same family as the ChromeOS VM, so it keeps Podman's default capabilities plus `NET_ADMIN` (see the table). Measured with Alpine (2026-12-22): KVM on (`accel=kvm`), and the **GPU is an install option** (`gpu`, rule 22) built the way the ChromeOS one is (see `### chromeos` for why each piece is there): `nvidia` adds the CDI device, a podman secret holding `Y` mounted over `/sys/module/nvidia_drm/parameters/modeset`, and `GPU=Y` plus `GBM_BACKENDS_PATH=/usr/lib64/gbm` in the `.env`, since this image leaves the GPU support off by default (the unit's `-/dev/dri` alone does nothing). With it QEMU ran `virtio-vga-gl` and `egl-headless,rendernode=/dev/dri/renderD128` (without it, `virtio-vga`), the log said `Hardware rendering enabled`, and `nvidia-smi` listed both VMs' `qemu-system-x86_64` as graphics processes (68 MiB the ChromeOS one, 20 MiB this one, an idle Alpine). **Only a guest with a VirtIO GPU driver uses it** (a Linux desktop); the guest's own 3D was not exercised, since the QEMU monitor's `screendump` fails with the GL display and Alpine here is a text console. The Windows and macOS images have their own GPU switch, measured below (`### windows`, `### macos`).

### raneto

The linuxserver.io image behind nginx. It runs with `PUID=1000` and needs `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` and `KILL` (without it, stopping ends in SIGKILL).

### rembg
Read-only root and no capabilities were accepted. The process stays root (the user's own uid in rootless): the image keeps its model under `/root`, mode 700, and the unit copies it to the data folder before the server starts. `bria-rmbg`, the default model, was killed for lack of memory with 6 GB free. No GPU option: the project publishes only the CPU image.

### sharry

The default is the project's compose: the server plus PostgreSQL, with the files in the database. `DropCapability=ALL` and `ReadOnly=true` work (the image runs as uid 10001). The server secret is generated: the image's own default is a fixed value.

### shlink

The image keeps SQLite in `/etc/shlink/data`, its default; the project suggests an external database for large installs, not offered here. It runs as uid 1001 (`UserNS=keep-id`), with `DropCapability=ALL` and `ReadOnly=true`. The web client is optional: it is a separate project and only talks to the server from the browser.

### sickgear

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### slash

A single Go binary with SQLite: `DropCapability=ALL` with nothing added and `ReadOnly=true` work.

### smokeping

The linuxserver.io image behind nginx. It runs with `PUID=1000` and needs `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` and `KILL` (without it, stopping ends in SIGKILL).

### speedtest-tracker

The linuxserver.io image behind nginx. It runs with `PUID=1000` and needs `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` and `KILL` (without it, stopping ends in SIGKILL).

### stealthy-auto-browse

Measured with the image run by hand (the entrypoint starts as root, repairs the ownership of `/userdata` and `/recordings`, then drops to `PUID`/`PGID` with `gosu`; `--user` is not supported by the project). Dropping every capability and adding back `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID` and `SETUID` is not enough: the browser never comes up (the API never listens, with no error in the log) until `SYS_CHROOT` is added too — Firefox's sandbox. `KILL`, `SETPCAP` and `FSETID` are not needed. `NoNewPrivileges=true` is accepted. `ReadOnly=true` is refused: the desktop writes under `/home/browser` (`Unable to make directory '/home/browser/.cache/openbox': Read-only file system`, then `OSError: [Errno 30] ... .Xauthority`), and with a tmpfs on `/home/browser` the container exits. `ShmSize=1g` is for the browser; `PidsLimit=1024` because Firefox starts many processes. The noVNC viewer has no password (`AUTH_TOKEN` covers the API and MCP only), so its port is published on `127.0.0.1` only. The image is about 4 GB; only amd64 was checked.

### super-productivity

`johannesjo/super-productivity` v20.4.0 (nginx serving the web app; data stays in the browser), measured (2026-12-23): uid 101 (`nginx`),
`ReadOnly=true` and no capability, listening on 8080 (`APP_PORT`). `/etc/nginx/conf.d` is an empty tmpfs (`notmpcopyup`): the entrypoint writes
`default.conf` there and could not overwrite the root-owned copy. As root it needs `CHOWN`, `SETGID`, `SETUID` and `NET_BIND_SERVICE`
(`chown("/var/cache/nginx/client_temp", 101) failed`). Left out: the `WEBDAV_*`/`SYNC_INTERVAL` presets, which the entrypoint writes inside the web
root (`cannot create ./assets/sync-config-default-override.json: Read-only file system`); sync is set up in the app. The sync server in the
project's compose is a test build without a published image (rule 22: one container, the published one).

### supertokens

Only the core (`supertokens-postgresql`) with PostgreSQL 17; the core is Apache-2.0 and has no screen. Measured: every capability dropped, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the `supertokens` user) are accepted. `ReadOnly=true` is refused: the entrypoint writes its settings into `/usr/lib/supertokens/config.yaml` and the core stops with `What caused the crash: Read-only file system` (the project's note about a tmpfs on `/lib/supertokens/temp` is not enough). The core takes up to a minute to answer after the container starts (the first probes get a 404 from Tomcat); `/hello` then answers 200 and the API answers 401 without the `api-key` header. It is published on `127.0.0.1` only. The image tags have no `v` (`12.5.2`).

### sure

The default is the project's own compose: a web process (`sure`), a Sidekiq worker (`sure-worker`, the same image with `bundle exec sidekiq`), PostgreSQL and a Redis-compatible store. The database is PostgreSQL 18 (the compose's `postgres:18`, here the alpine build like the other apps), and Rails needs PostgreSQL, so there is no SQLite option. Redis is Valkey 9, pinned (the compose floats `redis:latest`), with nothing kept. The project's optional `backup` sidecars are not included: the panel's own backup covers the data folders. The whole ladder, measured: `ReadOnly=true`, every capability dropped, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the `rails` user of the image), for both web and worker. Under `ReadOnly` Rails needs `/rails/tmp` writable, and the image ships a ~190 MB bootsnap cache there that Podman copies into the tmpfs, so a 64M tmpfs fails to mount (`crun: write: No space left on device`); `Tmpfs=/rails/tmp:size=512M,mode=1777` works (without the `mode` Rails gets `EACCES` on `/rails/tmp/sockets`, and Podman has no `uid=` option for tmpfs). The web process runs `db:prepare` at start, so the first boot migrates the database and takes about a minute; the worker waits for the web unit. `storage` is shared by both and so uses `:z`. The probe is `/up` (curl is in the image); the worker's is its process. `RAILS_ASSUME_SSL=true` because the tailnet address is HTTPS. There is no default login: the first account registered becomes the administrator, and the onboarding mode (open, invite only, closed) is under Settings.

### tirreno

The project's compose: tirreno plus PostgreSQL 15. `CHOWN` and `DAC_OVERRIDE` (the entrypoint takes ownership of its own tree), `SETUID`, `SETGID` and `NET_BIND_SERVICE` are needed. `Exec=` makes Apache replace the shell, otherwise stopping took until SIGKILL. `ReadOnly=true` was not tried.

### traceway

**The default is the edition the project recommends and its quick start uses: the single container with DuckDB** (`:duckdb`). The official compose (the `:minimal` image with ClickHouse and PostgreSQL) and the all-in-one image are not offered. Measured: the whole ladder is accepted — `ReadOnly=true` with `/tmp` as tmpfs, every capability dropped, `NoNewPrivileges` — once two things are set: `UserNS=keep-id:uid=1000,gid=1000` (the image runs as root and writes `/data`), and `PORTS=8080` in the environment, because the backend listens on `:80` by default and without `NET_BIND_SERVICE` it says `bind: permission denied` and nothing answers. `/health` answers 200. The image tag carries the component and the edition (`v2.1.19-duckdb`), while the releases are tagged `cli/v2.1.19` and `backend/v2.1.19`, so the updater has nothing to follow (`upstream` is `-`) and the version is changed by hand.

### trilium

Node (Express) with a bundled front end, SQLite in `/home/node/trilium-data`. Its start script runs `usermod`/`groupmod`/`chown -R /home/node` and `su`s to `node` only when it starts as root; started with `--user 1000` it `exec`s node as it is. It took every flag, tested running with podman and installed through `qh` (the first-run `new-document` and `set-password` steps, the password login over the tailnet address with the session then authenticating `/api/options` and a note created through the ETAPI with its token): `ReadOnly=true` with a 128 MB `/tmp`, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the engine does the `podman unshare chown` of the data folder). 4 processes at rest; it stops in under a second. The probe is its `/api/health-check`.

### tvheadend

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### twenty
Read-only root, no capabilities and uid 1000 through `UserNS=keep-id` were accepted by the app and the worker. The `Entrypoint=` is replaced only to build the database address from the secret before the image's own entrypoint runs the migrations. The first start takes a few minutes. PostgreSQL 16 and Redis 8, as the official compose.

### typesense

`DropCapability=ALL` with nothing added and `ReadOnly=true` work. The image has no curl or wget, so the health check only opens the port.

### ubooquity

The linuxserver.io image (s6-overlay with `PUID`/`PGID`; the project publishes no image of its own). `CHOWN`, `SETGID` and `SETUID` with `PUID=0` work; `SETGID` is the one it cannot start without.

### vane
The full image (with SearXNG inside) is the project's default. Read-only root was accepted; `SETUID` and `SETGID` are kept because the entrypoint starts SearXNG with `sudo`. The downloaded embedding models get their own volume. `HOSTNAME=0.0.0.0` is needed: without it Next.js listens only on the container's address and the health check fails. The `slim` tag is not offered: it needs a SearXNG of your own with JSON output and Wolfram Alpha turned on.

### vaultwarden

The default is the project's own: SQLite in `/data`. The install option **database** adds the two other backends the wiki documents, PostgreSQL (`vaultwarden-postgres`, `postgres:18.7-alpine`) and MariaDB as MySQL (`vaultwarden-mariadb`, `mariadb:11.8.9`; the wiki's compose example leaves the image unpinned),
selected by `DATABASE_URL`. The address carries the password, and an environment file cannot put a secret inside a value, so the option's drop-in starts the image with `Exec=/bin/sh -c 'export DATABASE_URL=… $$DB_PASSWORD … && exec /start.sh'` (the image's own command is `/start.sh`, which it keeps). The units are on a network of their own
(`vaultwarden-net`, alias `db`), the password a generated secret both sides read. It gains a database the backup tool can dump while the vault runs; it loses a container and the one-folder backup. The hardening of the main unit is the same on all three.
Measured (2026-12-10, through systemd, in renamed copies: **the real vault of this host was not touched**): both databases run with `ReadOnly=true`, `DropCapability=ALL`, `User=70` / `User=999`; the app reaches them, an account made through the registration API of 1.37.5
(`/identity/accounts/register/send-verification-email`, then `/register/finish`: the old `/accounts/register` is gone) is a row in `users`, and after a restart of the app the same e-mail is refused as already registered. An existing SQLite instance is not converted: changing the database later moves the data, so `qh` refuses and asks to remove and install again.
`DOMAIN` in the example `.env` gives "invalid international domain name" in the log while it holds the `<your-tailnet>` placeholder; it is harmless there and goes away with the real name.

### wealthfolio

One Rust server (Axum) with a React front end, SQLite in `/data`. The image already runs as its own user (`wealthfolio`, 1000) and ships only busybox, with no `curl`. It took every flag, tested running with podman and installed through `qh` (the password login over the tailnet address: the right password answers `authenticated: true`, a wrong one 401, and the API answers 401 without the session cookie): `ReadOnly=true` with a 64 MB `/tmp`, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the engine does the `podman unshare chown` of the data folder; without `User=` in the unit it did not, and the server stopped with `PROFILE_UNAVAILABLE: Permission denied`). Three things come from the server itself. It refuses to start on a non-loopback address with no authentication (`WF_AUTH_PASSWORD_HASH`, an Argon2id PHC string, with no `_FILE` variant, so it has to be an environment secret), and refuses `WF_CORS_ALLOW_ORIGINS=*` once there is a password, so the tailnet origin is set in the `.env`. The hash is made by the secret recipe from the generated password with the host's OpenSSL (`openssl kdf … ARGON2ID`, 3.2 or newer), and the password itself is mounted as a root-only `0400` file in `/tmp` that the app (uid 1000) cannot read: a mount in `/run/secrets` fails on a read-only root (`make mountpoint "/run/secrets/password": read-only file system`). The password reaches `openssl` on its command line for a moment, as it has no way to read it from stdin. As PID 1 the server ignores SIGTERM and SIGINT (`podman stop` waited out the whole timeout and killed it, 137, at any point after the start), so the unit runs it under `RunInit=true`, where it stops in under half a second by the signal (143); `SuccessExitStatus=143` makes that a clean stop. The probe is the image's own `busybox wget` against `/api/v1/healthz`.

### wallos

PHP-FPM behind nginx on Alpine, SQLite in `db/`, with crond for the reminders. Its start script runs as root (`usermod`, `chown -R` of the web root and of `/tmp`, nginx on port 80), so it took `DropCapability=ALL` with six back, each found by taking it out of a working set and tested running (the registration of the first user, the login landing on `subscriptions.php`, the database written): `CHOWN` (`chown: /var/www/html/images/Thumbs.db: Operation not permitted`), `DAC_OVERRIDE` (`chmod: /tmp: Permission denied`), `FOWNER` (`chmod: /tmp: Operation not permitted`), `NET_BIND_SERVICE` (`nginx: [emerg] bind() to [::]:80 failed (13: Permission denied)`), `SETGID` (`initgroups failed: root Operation not permitted`) and `SETUID` (the start never finishes). `KILL` is not needed: it stops in a third of a second either way. The image stops with `SIGQUIT` and its script then exits 131 (128 + the signal, SIGTERM gives 143 the same way), which systemd took as a failure: after each stop the unit read `failed`. `SuccessExitStatus=131` makes that stop a clean one.

### autobrr

One Go binary, SQLite in `/config`. It took every flag, tested running (the onboarding of the first account through `/api/auth/onboard`, the login, the settings answering and a filter written to the database through the API): `ReadOnly=true` with a 32 MB `/tmp`, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the engine does the `podman unshare chown` of the config folder). The probe is its `/api/healthz/liveness`. It stops in under half a second.

### flaresolverr

Python driving a real headless Chrome through undetected-chromedriver. The image already runs as its own user (`flaresolverr`, 1000), so `User=` adds nothing. It took `DropCapability=ALL` and `NoNewPrivileges`, tested running (the start-up self-test, `Test successful!`, and requests through `/v1` solved with status 200, a large page included, with the default 64 MB `/dev/shm`; Chrome runs with `--disable-dev-shm-usage`, so the compose sets no `shm_size` and neither does the unit). `ReadOnly=true` was refused: Chrome's profile goes to `/app/.local`, which a tmpfs covers, but then undetected-chromedriver copies and patches its driver inside the code folder (`Read-only file system: '/app/chromedriver'`), and `/app` cannot be a tmpfs. It publishes no port: it is an open proxy for anyone who reaches it, and only Prowlarr, on the same network, needs it (`http://flaresolverr:8191`). The probe is its `/health`. It stops in under half a second.

### qbittorrent

**The default image is the project's own** (`qbittorrentofficial/qbittorrent-nox`, which the project documents and maintains; its tags are `5.3.1-1`, so the shape is `{version}-1`). It was exercised running: the WebUI, the login with the temporary password (204), a magnet added through the API (the default save path `/downloads`, which is why the unit also mounts it), the probe (the image's `curl`) and the stop (3 s, exit 0, under its `tini`). It runs with `ReadOnly=true`, `DropCapability=ALL` and `UserNS=keep-id:uid=1000,gid=1000` (the image starts as root and drops to `qbtUser` with `doas`; started as 1000 it skips that): `podman diff` showed only the volumes, so no tmpfs besides `/tmp` was needed and **no capability**, unlike the linuxserver image. The project asks for `--stop-timeout 1800` so qBittorrent has time to save its state, and the unit has `TimeoutStopSec=1800`. The profile is at `/config/qBittorrent/config/qBittorrent.conf` (in the linuxserver image it is `/config/qBittorrent/qBittorrent.conf`), so **changing the image later means starting another configuration**: the choice is made at the custom install and kept. The variables are `QBT_LEGAL_NOTICE=confirm`, `QBT_WEBUI_PORT` and `QBT_TORRENTING_PORT`; the linuxserver option turns on `WEBUI_PORT` and `TORRENTING_PORT` and a drop-in (`options/image-linuxserver.container.conf`) gives back what that image needs: `ReadOnly=false`, `User=0:0` and the five capabilities below. The pinned version follows the chosen image's repository (`5.3.1` in the linuxserver one).

**The linuxserver.io image (the `image=linuxserver` install option).** It is the s6-overlay `qbittorrent-nox`. It runs as root at the start, so it took `DropCapability=ALL` with five back, each found by taking it out of a working set and tested running (the WebUI, the login with the temporary password, a magnet added through the API into `/data`): `CHOWN` (`chown: changing ownership of '/app': Operation not permitted`), `DAC_OVERRIDE` (without it the WebUI still answers but the settings are never saved: `mkdir: cannot create directory '/config/qBittorrent': Permission denied`), `SETUID` and `SETGID` (`s6-applyuidgid: fatal: unable to setuid` / `unable to set supplementary group list`) and `KILL` (the stop: 30 s without it, 7 s with it, as with grocy). The WebUI port is 8169 on both sides of `PublishPort`, with `WEBUI_PORT=8169`: qBittorrent compares the port of a request with its own and answers 401 to everything when they differ (a host port of 18169 in front of 8080 refused even `GET /`); through tsdproxy, the login answered 204 at the tailnet address. Torrents use 6882, since 6881 is Deluge's.

### windows

`dockurr/windows` (also `windows-arm`, which is ARM and has no GPU path) has a GPU switch (`GPU=Y`, default `N`), and its Windows guest does use a virtual GPU (QEMU `virtio-vga-gl` with `venus=true`, over Vulkan), unlike macOS. The unit does not pass `/dev/dri` at all. Measured on this host (2026-12-22) with Windows 11 LTSC installed through `qh`, plus by hand the CDI device (`AddDevice=nvidia.com/gpu=all`, and `-/dev/dri`), the `modeset` secret of the ChromeOS option, `GPU=Y` and `GBM_BACKENDS_PATH=/usr/lib64/gbm`: with only those the start died with `ERROR: Windows GPU acceleration requires Vulkan via Venus, but Vulkan device enumeration failed` (here the failure is fatal, not a fallback as in the ChromeOS image). Cause, found with `vulkaninfo` inside the image: the NVIDIA Vulkan driver the CDI injects needs `libXext.so.6`, which the image does not have (`Failed loading library associated with ICD JSON /usr/lib64/libGLX_nvidia.so.0`). Mounting the host's library over `/usr/lib/x86_64-linux-gnu/libXext.so.6` (read-only, **without** `:z`: a relabel of a system file is refused) made `vulkaninfo` list the GTX 1050 Ti and the VM start with `Hardware rendering enabled`, `Device: NVIDIA GP107 [GeForce GTX 1050 Ti]`, `Driver: nvidia`, and `nvidia-smi` listed its `qemu-system-x86_64` as a graphics process. The Windows desktop and its 3D were not looked at. There is no option for it: it depends on a host library at a distro-specific path (`/usr/lib64` here), which a manifest cannot name.

### wizarr

Flask under gunicorn, run through `uv`, SQLite in `/data/database`. Its start script adds a user, `chown`s and `su-exec`s only when it starts as root; started as 1000 it just applies the migrations and runs. It took every flag, tested running (the redirect to the first-run setup, the admin account created through that form with its CSRF token, the login and the admin pages answering, the database written): `ReadOnly=true`, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the engine does the `podman unshare chown` of the data folder), with three tmpfs. Each was found by an error: `/tmp`; `/app/.cache` (`uv run` makes its cache there: `failed to create directory '/app/.cache/uv': Read-only file system (os error 30)`, and the container exits); and `/app/.gunicorn` (gunicorn's control socket: without it the app runs but logs `Control server error: [Errno 30] Read-only file system: '/app/.gunicorn'`). It stops in under a second.

### pinchflat

An Elixir release with yt-dlp, FFmpeg and Deno, SQLite in `/config`, the videos in `${MEDIA_DATA_DIR}/youtube`. It took `DropCapability=ALL` and `NoNewPrivileges` as root, tested running (the pages answering, the HTTP login refusing without the password and passing with it, and a YouTube video downloaded into the media folder, owned by the host user). `User=` is left out: the downloads folder is shared with the person and with Jellyfin, so the container's root, which is the host user, writes it. `ReadOnly=true` is left out on purpose: at each start Pinchflat replaces the yt-dlp inside the image with the newest one, and the copy the image ships no longer reads YouTube (`ERROR: [youtube] … The page needs to be reloaded`, YouTube forcing SABR); the one it fetched (2026.11.23, with the image's Deno as the JavaScript runtime) does. The project's last release (`v2025.9.26`) was published only as `latest`, with no version tag on GHCR or Docker Hub, so the image is pinned by digest. It has no accounts: `BASIC_AUTH_USERNAME` and `BASIC_AUTH_PASSWORD` (a secret) lock it, and `/healthcheck`, outside that login, is the probe.

### mealie

FastAPI with a Nuxt front end, SQLite in `/app/data`. Its start script switches user with `gosu` only when it starts as root; started as the `PUID` it expects (911), it runs as it is. It took every flag, tested running with podman and installed through `qh` (the migrations on the first start, the default login over the tailnet address with the `mealie.access_token` cookie then authenticating `/api/users/self`, a recipe created through the API, and a recipe imported from a URL, which makes the server fetch an outside page): `ReadOnly=true` with a 64 MB `/tmp`, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=911,gid=911` (the engine does the `podman unshare chown` of the data folder). 4 processes at rest; it stops in under 2 s. The probe is the image's own `healthcheck.sh`. Right after the start, an `Exception in ASGI application … RuntimeError: No response returned.` can show up once or twice: Starlette's middleware when a client hangs up mid-request (the first probes), not a failure.

The default is the project's own: SQLite (`DB_ENGINE` defaults to `sqlite`, and its install page shows it first). The install option **database** adds **PostgreSQL 17**, the project's second page (`DB_ENGINE=postgres`, `POSTGRES_SERVER=db`, `POSTGRES_PORT`,
`POSTGRES_DB`, `POSTGRES_USER`, and the password from the secret `mealie-db-password`), in `mealie-postgres` (`postgres:17.11-alpine`, `ReadOnly`, `DropCapability=ALL`, `User=70`) on a network of its own. It gains what the project itself says it is for (data on network storage, where SQLite is
warned against); it loses a container and the one-folder backup. Measured (2026-12-10, installed with `qh`, through systemd): the first sign-in with the default account, a recipe created through the API is a row in the database and is still listed after a restart of Mealie.
Not offered: workers (`UVICORN_WORKERS`, the docs warn it may leak memory), OIDC/SMTP/LDAP (settings of the `.env`, not modes).

### archivebox

Django with a headless Chromium (Playwright) and some twenty extractors, SQLite in `/data`. Its start script supports running without root: as `User=911` it skips the `usermod`, `chown` and `setpriv` it does as root and only checks that the folders are writable (the engine does the `podman unshare chown` of the data folder). It took `DropCapability=ALL`, `NoNewPrivileges` and `User=911`, tested running both with podman and installed through `qh` (the migrations on the first start, the admin login through the tailnet address, and pages archived with `archivebox add`: 129 extractor runs succeeded and 6 skipped, the Chromium ones included — screenshot, PDF, SingleFile, MHTML). `ReadOnly=true` was refused: the start script needs `/opt/archivebox` writable (`[X] Error: archivebox user (uid=911 gid=911) cannot write to /opt/archivebox`), and that folder holds 1.7 GB of browsers and packages, so a tmpfs cannot stand in for it. `PidsLimit=2048` and `ShmSize=1g` come from the project's compose (Chromium and the extractors in parallel). Two settings the compose leaves to a first-run wizard are set: version 0.9 in `auto` mode, listening on 0.0.0.0, routes the admin and the snapshots to subdomains (`admin.<host>`, `web.<host>`) that a tsdproxy name does not have, so `SERVER_SECURITY_MODE=safe-onedomain-nojsreplay` and a `BASE_URL` on the tailnet address keep it on one name. That `BASE_URL` makes the login cookie *Secure*, so the plain local address cannot sign in (403); the tailnet one does. PID 1 is `dumb-init`: it stops in about a second.

### grocy

The linuxserver image (s6-overlay, nginx and PHP-FPM, SQLite in `/config`); the project publishes no image of its own. It runs as root at the start, as linuxserver images do, so it took `DropCapability=ALL` with six back, each found by taking it out of a working set, and tested running with a fresh `/config` (the first visit to `/` creating the database, 588 KB, the `admin` login, and a product written through `/api/objects/products`): `CHOWN` (`chown: changing ownership of '/app': Operation not permitted`), `DAC_OVERRIDE` (the init hands `/config` to `abc` and then creates folders in it as root: `mkdir: cannot create directory '/config/keys': Permission denied`), `NET_BIND_SERVICE` (`nginx: [emerg] bind() to 0.0.0.0:80 failed (13: Permission denied)`), `SETUID` and `SETGID` (without either, s6 never brings the services up), and `KILL`: without it the start works, but at the stop s6, as root, cannot signal the processes running as `abc`, and podman waits out the whole timeout (30 s against 3 s with it). `ReadOnly=true` was refused even with `/run` and `/tmp` on tmpfs: the init writes into the image (`mkdir: cannot create directory '/app/www/data/viewcache': Read-only file system`). Only the first page builds the database: a test that goes straight to `/login` gets `no such table: migrations` and reads as a broken app. The settings come from `GROCY_<SETTING>` variables; the locale one is `GROCY_DEFAULT_LOCALE`.

### pairdrop

Node on Alpine, with nothing stored: the server only introduces the devices (the WebSocket signalling) and, with `WS_FALLBACK=true`, relays a transfer that cannot go peer to peer. It took every flag, tested running (the page answering 200, `/config` answering, and a WebSocket opened on `/server` getting `101 Switching Protocols` and the device's `display-name`): `ReadOnly=true`, `DropCapability=ALL`, `NoNewPrivileges` and `User=65534`, with no tmpfs at all (the image's own `npm start` writes nothing either; it stops in half a second, so npm as PID 1 passes SIGTERM on). The official image is used rather than the linuxserver one the project's compose shows: it is plain `node server/index.js`, with no s6 to need root at the start. The probe uses `wget`: the image has no `curl`. `WS_FALLBACK` is on here (off upstream), so a phone on mobile data reaching it through the tailnet still gets the file.

### pihole

The official image (Alpine, `pihole-FTL` with a Lighttpd-free web server built in, SQLite for the gravity and query databases in `/etc/pihole`). Its `start.sh` runs as root, drops to the `pihole` user with `capsh`, and `setcap`s the FTL binary. It took `DropCapability=ALL` with six back, each found by taking it out of a working set and tested running (the web and API login, a lookup through the published port over UDP and TCP, a domain from the 80 thousand of the gravity list answered as `0.0.0.0`, and a custom deny entry added through the API, kept across restarts): `CHOWN` (`chown: changing ownership of '/etc/pihole': Operation not permitted`, and DNS never starts), `SETUID` and `SETGID` (`setpriv: setresuid failed: Operation not permitted`, the container exits), `SETFCAP` (the start script's `setcap` fails and it exits), `DAC_OVERRIDE` (without it the web and DNS work, but it warns `pihole.toml exists but cannot be read` and `sed: can't create temp file`, which breaks config edits on later starts) and `KILL` (at the stop `start.sh`, as root, cannot signal FTL, which runs as `pihole`: the whole timeout and a 137 without it, 3.5 s and 0 with it). `NET_BIND_SERVICE`, `NET_RAW`, `SYS_NICE`, `FOWNER` and `SETPCAP` were not needed; FTL warns it lacks `CAP_SYS_NICE` and `CAP_CHOWN`, which only means it does not raise its priority. `NoNewPrivileges=true` only works with the ports raised: with the default 53 and 80 the web server does not open (`Error: (error code 0.0)`), because the file capability that lets the `pihole` user bind them does not apply under no-new-privileges. So it listens on 5353 and 8080 (`FTLCONF_dns_port`, `FTLCONF_webserver_port`) and needs no `NET_BIND_SERVICE`, and its own NTP server and clock sync, which bind 123, are off. `ReadOnly=true` was refused: the start script writes into the root directory itself (`chown: changing ownership of '/macvendor.db': Read-only file system`, `sed: can't create temp file '/crontab.txtXXXXXX'`), which cannot be a tmpfs. `FTLCONF_dns_listeningMode=ALL` is required in a container: the default only answers its own network. The host publishes the DNS on 5336, as adguardhome does on 5335. The web root answers 404; the interface is at `/admin/`.

### photoprism

A Go server with TensorFlow and darktable/ffmpeg for the conversions, SQLite in `/photoprism/storage`. It runs under s6-overlay as root. It took every flag, tested running with podman and installed through `qh` (the admin login over the tailnet address with a wrong password answering 401, a photo indexed and listed by the API with its thumbnail served as a JPEG, the AI labels and face models loading on the CPU, an MP4 made inside the container and converted by ffmpeg, a file sent by WebDAV, and the import folder moving a picture into `originals/2026/12/` and indexing it): `ReadOnly=true` with `/tmp` (256 MB) and `/run` (16 MB) on tmpfs, `DropCapability=ALL` and `NoNewPrivileges`, all as the container's root, which in rootless podman is the host user, so the photos in `originals/` and the import folder belong to the person: that is why there is no `User=`. It does take `User=1000:1000`, with `PHOTOPRISM_DISABLE_CHOWN=true` and a `/run` made with `--mount type=tmpfs,…,U=true` (without it, s6 stops with `/run belongs to uid 0 instead of 1000`, and `--tmpfs` has no `uid=`), but that would hand the photo folder to a subuid the person cannot read, so it is left out. The official compose asks for `seccomp:unconfined` and `apparmor:unconfined`; the default Podman profile was enough for ffmpeg here, so the unit does not set them. The compose's MariaDB is not used: SQLite is the project's default driver and it is one container. `PHOTOPRISM_INIT=` is empty so the start-up installers (https, update, gpu) do not try to write into the read-only image. The image's tag is the build date (`261029`), which `check.py` reads as a floating tag, so it is pinned with the digest too; `qh-updates` follows the six-digit tags in the registry. `ShmSize=256m` and `PidsLimit=512` (13 processes at rest) leave room for the converters. It stops in under 4 s.

### karakeep

Three units that **follow the project's compose** (`docker/docker-compose.yml`, read at the release the unit runs, v0.36.0): the app, the headless Chrome of the crawler and Meilisearch. Every container runs with `DropCapability=ALL`, `NoNewPrivileges` and `ReadOnly=true`. **Meilisearch is `v1.55.0`**, what that compose pins (it was `v1.41.0`, the compose of an older release): Meilisearch refuses data of an older version (`Your database version (1.41.0) is incompatible with your current engine version (1.55.0)`), so the unit sets `MEILI_UPGRADE_DB=true`, which upgrades the data in place on the first start (measured: the 1.41.0 data opened by 1.55.0). The search index is only a copy of the database, so if it ever misbehaves, stop the app, empty `volumes/karakeep/meilisearch` and reindex from the admin page.

**The install mode is an option** (rule 22): the full one (the default, the project's compose) and a lean one that leaves Meilisearch and Chrome out. What the lean mode loses: without `MEILI_ADDR` the search is off, and without `BROWSER_WEB_URL` the crawler runs "browserless" (plain HTTP: no screenshots, and no pages that need JavaScript). It gains two containers fewer (about the memory of a Chromium). Measured through systemd: the full mode starts with the three healthy and the crawler connected to `chrome:9222`; the lean mode starts with the one container and logs `Running in browserless mode`; neither has capabilities. An install made before the option is read from the units on the host as the full mode (checked in a dry-run update).

### linkwarden

Next.js with a worker (tsx) that archives each page in a headless Chromium (Playwright), run together by `concurrently`, plus PostgreSQL and Meilisearch on a private network. **PostgreSQL is not a choice here**: `packages/prisma/schema.prisma` fixes `provider = "postgresql"` (Prisma), so there is no SQLite mode to prefer. It took every flag on the app, tested running with podman and installed through `qh` (the account registered, the credentials login, a collection and a link saved, and the worker producing the screenshot, the PDF, the single-file HTML and the readability JSON in `archives/`, found afterwards by the search; on the tailnet address NextAuth builds its URLs on the https name, issues its `__Host-` and `__Secure-` cookies and refuses a wrong password with 401): `ReadOnly=true` with a 256 MB `/tmp` (the browser's scratch space, 1 MB used after an archive), `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the engine does the `podman unshare chown` of the data folder), 15 processes at rest. The image's command runs `prisma migrate deploy` before the server, and Prisma needs the connection address in the environment while the password is a secret, so `Entrypoint=/bin/sh` rebuilds the original command with `DATABASE_URL` made from the secret, as AFFiNE does. The Chromium is the app's own (no separate `chrome` container as in Karakeep). When stopped, `concurrently -k` exits 1 and Meilisearch exits 143 (SIGTERM), which systemd read as `failed`: `SuccessExitStatus=1` and `SuccessExitStatus=143` make those stops clean. PostgreSQL (`postgres:16-alpine`, `User=70`, read-only with `/tmp` and `/var/run/postgresql` on tmpfs) and Meilisearch (`v1.13.3`) stay on the versions the project's compose validates. **Search is the install option** (`search`): `meilisearch` (the default, what the project's compose runs) or `database`, which leaves out the Meilisearch container and its key. The app builds its Meilisearch client only when `MEILI_MASTER_KEY` is set and otherwise searches through Prisma, so the lean mode was measured to register, log in, save a link and find it by name, and to survive a restart; the full mode found the same link again over the same data, and an install made before the option reads as `meilisearch`.

### bookstack

The linuxserver image (s6-overlay, nginx and PHP-FPM, Laravel), with MariaDB on a private network. **MariaDB is not a choice**: the app's `app/Config/database.php` declares only the `mysql` connection (MySQL or MariaDB), with no SQLite or PostgreSQL. It runs as root at the start, so it took `DropCapability=ALL` with six back, each found by taking it out of a working set and tested running (the first-run login, a book created through the web form, a page draft and an image uploaded to it, with the thumbnails written; and, installed through `qh`, the login over the tailnet address, a wrong one sent back to the login and the pages needing a session): `CHOWN`, `DAC_OVERRIDE`, `NET_BIND_SERVICE` (nginx on port 80; without any of these three the page never answers), `SETGID` (`failed to drop supplementary groups: Operation not permitted`), `SETUID` and `KILL` (the stop: 20 s and a 137 without it, 4.5 s and 0 with it). `ReadOnly=true` works with three tmpfs: `/tmp`, `/run` and `/app/www/bootstrap/cache`, where Laravel writes its package manifest (without it every page answers 500, `In PackageManifest.php line 179`). Read-only, the image skips its user switch (it says so: `the PUID/PGID environment variables will have no effect`), so nginx and PHP-FPM run as `abc` (uid 911) and the config folder belongs to a subuid; nothing else needs to read it. The key is a secret made by the recipe (`base64:` and 32 random bytes, the form Laravel wants); the database password is the one secret both containers share. The probe is `/status`, which answers `{"database":true,"cache":true,"session":true}`. MariaDB follows the Nextcloud unit (`mariadb:11.8`, `User=999`, read-only with `/run/mysqld` on tmpfs).

### docmost

NestJS with a React front end (the image has `node` but no shell, `curl` or `wget`), PostgreSQL 18 and Redis 8 on a private network, as the project's compose. It took every flag on the app, tested running with podman and installed through `qh` (the first-run `setup` of a workspace and its owner, the login, a space and a page created through the API, a file uploaded to the page and written to the storage folder, the search finding it, the front end served with its 1 MB script; and, over the tailnet address, the page, the assets and the health route answering): `ReadOnly=true` with `/tmp`, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the image's own; the engine does the `podman unshare chown` of the storage folder), 2 processes at rest. Three things are particular. At each start the server rewrites `index.html` and makes an `index-template.html` inside `/app/apps/client/dist` (`podman diff` shows them), so that folder cannot stay in the read-only image and a plain tmpfs would hide the 518 files of the client: `Mount=type=tmpfs,…,tmpcopyup,U=true` copies the original content into the tmpfs and hands it to the container's user (18.5 MB; 64 MB is set). Without `ReadOnly` it starts as it is, and with a plain tmpfs there it dies with only `Application failed to start` and no reason in the log. The database password is not in `DATABASE_URL`: with the image having no shell to build the address from the secret, the Node `pg` driver reads it from `PGPASSWORD` when the address has none (the same start worked with the password in the address, as the control), so the secret goes in `PGPASSWORD` and the address stays in the `.env`. And the probe is `HealthCmd=CMD node -e fetch(...)`: with no shell, the `CMD` form; the script has no spaces, so it is written without quotes (written with them, Quadlet kept them as part of the argument, `node -e` then evaluated a bare string and the check passed whatever the app did: it was caught by reading `podman inspect`, and by running it against a wrong port, which now fails with exit 1). PostgreSQL (`postgres:18-alpine`, `User=70`, the volume mounted at `/var/lib/postgresql` as PostgreSQL 18 expects) and Redis (`redis:8-alpine`, `--appendonly yes --maxmemory-policy noeviction`, `User=999`) stay on the majors the compose validates. All three stop in under a second, exit 0.

### owntracks

Three units on a private network: the Mosquitto broker (the phones publish to it, with a password), the Recorder (subscribes, stores the locations, serves its own simple pages on 8083) and the web map (the OwnTracks frontend, nginx, which reads the recorder's API). **The web map is the install option** (`frontend`): the project ships it as a separate image, the recorder works without it, so `with` (the default, what the stack always had) or `without`. Measured through `qh` both ways: without it the recorder and the broker came up healthy and the recorder answered on its port; with it the map answered 200 as well. The broker is not offered as a choice: the phones' account and the recorder's both live in it (the `owntracks-mosquitto-passwd` secret is manual, made with `mosquitto_passwd` from the generated password), so an external broker would also mean moving those accounts. The stack has no unit named `owntracks`, so the engine starts nothing and says to start the one you want (`owntracks-recorder` brings the broker with it; `owntracks-frontend` brings both). Changing the option later is refused by the engine like any other (remove the service and install again).

### xbackbone

The linuxserver.io image behind nginx. It runs with `PUID=1000` and needs `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` and `KILL` (without it, stopping ends in SIGKILL).

### zennotes

The hardening of the project's own compose: uid 65532 (`UserNS=keep-id`, so the notes belong to your user), `DropCapability=ALL` and `ReadOnly=true`. There is no health check: the image has no shell and the server has no subcommand for it.

### zigbee2mqtt

The bridge and a Mosquitto on a private network (alias `mqtt`), as most guides run it; the project's own compose has only the bridge and says it needs *a* broker. **The broker is the install option** (`broker`): `bundled` (the default: the Mosquitto of this stack, already wired in `configuration.yaml`) or `external`, which leaves the container out for whoever already runs one (Home Assistant's, for example): the address then goes in the app's Settings → MQTT, or in `mqtt.server` of `configuration.yaml`. The install was dry-run both ways and installed in a sandbox with `external` (no Mosquitto unit, no `Requires=` left in the bridge); it could not be started for real here, since the bridge exits without a Zigbee coordinator, which this host does not have.

### openwebui

The interface and, by default, an Ollama on the same private network (`openwebui-ollama`, which calls itself `ollama`). **The Ollama is the install option** (`ollama`): `bundled` (the default) or `external`, only the interface, for whoever already runs an Ollama or uses an OpenAI-compatible API: the connection is then set in Settings → Connections (the app starts with no Ollama and answers `/health` all the same). Measured through `qh` with `external`: the interface came up healthy with no Ollama container and no `OLLAMA_BASE_URL` from this repository. **The GPU is an install option** (`gpu`): `nvidia` gives the card to the stack's Ollama; `cuda` also runs the interface's own models (embeddings, reranking, speech) on it, in the project's `-cuda126` image (9.8 GB unpacked). The plain `:cuda` image is built for CUDA 12.8, whose PyTorch no longer supports Pascal cards. Neither needs anything besides the CDI device. Measured on a GTX 1050 Ti with `cuda`: `qwen2.5:0.5b` 100% on the GPU (108 tokens/s), and the embedding model on `cuda:0` (about 150 MB of the card's memory). The project's `:ollama` image (an Ollama inside the same container, which would run both as one process tree and lose the read-only and dropped-capability setup) is not offered.

### memos

One Go binary with its web app, `UserNS=keep-id:uid=1000,gid=1000`, read-only with `/tmp`, every capability dropped. **The database is the install option** (`database`): `sqlite` (the default, the project's own: a file in the data folder) or `postgres`, PostgreSQL 17 in its own container (`memos-postgres`, `User=70`, the unit modelled on Mealie's) on a private network. The project also documents MySQL; it is not offered, since PostgreSQL covers the same need. The app takes the connection as `MEMOS_DRIVER` and `MEMOS_DSN`, and the DSN carries the password: the option's drop-in sets `Entrypoint=/bin/sh` and builds it from the secret (`DB_PASSWORD`) when it starts, then runs the image's own entrypoint. Measured through `qh` with PostgreSQL: the schema was created in the database (`attachment`, `idp`, `inbox`, ...), an admin was created and signed in and a memo saved (the API is now Connect/REST, `/memos.api.<Service>/<Method>`, the old `/api/v1` answers 410), and the memo was still in the `memo` table after a restart; with SQLite the app answered `/healthz` as before. An install made before the option moves to the folder layout (the private network is new) and is read as `sqlite`. The engine appends the option's variables to the app's `.env` and keeps that file when the service is removed, so going from one database to the other on a machine that had the first means removing the `MEMOS_DRIVER` line by hand.

### uptime-kuma

**The database is the install option** (`database`): `sqlite` (the default: the app's own setup screen, where SQLite is the first choice) or `mariadb`, MariaDB 11 in its own container (`uptime-kuma-mariadb`, `User=999`) on a private network, which the 2.x line of the project offers for many monitors. The app reads `UPTIME_KUMA_DB_*` variables at start (`server/setup-database.js`) and, when the type is set, skips the setup screen and writes `data/db-config.json` itself: the option's `.env` lines carry host, database and user and the password is the secret `uptime-kuma-db-password`. Measured through `qh` with MariaDB: the app answered `entryPage` instead of the `setup-database` screen, the schema (`api_key`, `docker_host`, `domain_expiry`, ...) was in the `kuma` database, and it came back after a restart; with SQLite the setup screen came up as before. **`db-config.json` outlives the choice**: it is in the data folder and the `.env` is kept when a service is removed, so going from one database to the other on a machine that had the first means clearing the `UPTIME_KUMA_DB_*` lines and that file by hand (the first test of SQLite after MariaDB failed with `getaddrinfo ENOTFOUND mariadb` for exactly this). The project's embedded MariaDB (`UPTIME_KUMA_ENABLE_EMBEDDED_MARIADB`) is not offered: it runs a database inside the app's container.

### freshrss

**The database is the install option** (`database`): `sqlite` (the default: the project's own setup screen, where you make the account) or `postgres`, PostgreSQL 17 in its own container (`freshrss-postgres`, `User=70`) on a private network. MySQL/MariaDB, which the project's composes also have, is not offered: PostgreSQL covers the same need. With PostgreSQL the account is made for you: the image's entrypoint runs the project's `do-install` with `FRESHRSS_INSTALL` and creates the user with `FRESHRSS_USER`, and it `eval`s both values, so `$DB_PASSWORD` and `$ADMIN_PASSWORD` in the `.env` are expanded inside the container from the generated secrets and no password is written anywhere; the admin password is the secret `freshrss-admin-password`, which the install prints (the choice's drop-in is what declares it, since only the PostgreSQL install has it). Measured through `qh`: the user `admin` exists, the Google-Reader API (`/api/greader.php`) signs in with that password and the feed list loaded, and the schema is in the `freshrss` database; with SQLite the setup screen (`step 1`) came up as before. As with other options, the `.env` and the data folder outlive the service, so going from one database to the other on a machine that had the first means clearing `FRESHRSS_INSTALL`/`FRESHRSS_USER` and the folder by hand.

### grafana

**The database is the install option** (`database`): `sqlite` (the default, Grafana's own: `grafana.db` in the data folder) or `postgres`, PostgreSQL 17 in its own container (`grafana-postgres`, `User=70`) on a private network, the one Grafana's docs recommend for more than one user or a heavy load. MySQL is not offered: PostgreSQL covers the same need. Grafana reads its `[database]` section from `GF_DATABASE_*` variables, so the option's `.env` lines carry type, host, database and user, and the password is the generated secret `grafana-db-password` handed in as `GF_DATABASE_PASSWORD`. Measured through `qh` with PostgreSQL (Grafana 13): `/api/health` said `database: ok`, the admin user is in the database's `user` table, and a folder made through the API was still listed after a restart; with SQLite `grafana.db` is in the data folder as before. As with other options, the `.env` is kept when a service is removed, so switching databases on a machine that had the other means clearing the `GF_DATABASE_*` lines by hand.

### umbrel

**Experimental, and the exception to the rest of this table.** umbrelOS starts the apps of its store through a container engine, and it needs `--privileged --pid=host --cgroupns=host` (the project's own run command; it exits with `Host PID mode is required` without them, and without `privileged` it cannot read the host's LAN address). That is no hardening at all, so nothing in the ladder was tried: the unit has `SecurityLabelDisable=true` (a privileged container is not confined by SELinux anyway) and `PidsLimit=2048`. What was done instead is to keep it away from everything else: the **engine socket it receives is not this user's**, it is the one of `umbrel-engine.service`, a `podman system service` with its own `--root`/`--runroot`, and **the unit itself runs in that engine** (`GlobalArgs=--root=...` on the Quadlet), because umbrelOS inspects its own container through the engine it is given (with the user's engine as the socket and itself in another: `Failed to identify the current container`). Measured: umbrelOS starts healthy there (`--network bridge` is required, the rootless default `pasta` is refused with `invalid network mode`); an account is made and the owner logs in through the API (tRPC, with the `Authorization: Bearer` token **and** the browser-session cookie it also sets); an app (Excalidraw) installs from its store and answers 200 on its own port (4422), its containers (`excalidraw_app_1`, `umbrel_ingress_excalidraw`, `umbrel_tor_proxy`) appear in the engine of its own and **not** in this user's `podman ps`; the stack survives a restart of umbrelOS and of the engine; the panel's backup stops the service, packs the data folder and brings it back; removing the app stops the engine (`StopWhenUnneeded`) and deletes its service file. Engine and storage are in `~/.local/share/umbrel-engine` (about 2.6 GB with umbrelOS's image). The engine and the status code of `qh` needed three changes for this: a unit with `GlobalArgs=` is looked up in its own engine (`podman_engines()`), the panel's resource sampling reads every engine, and `--remove` deletes a `.service` an app brought through `managed`.

### casa

The six capabilities and the refusals in the tables above are measured on the image; what changed later is **where it runs**. The unit used to mount this user's `podman.sock`, which gives the dashboard (and anyone logged in to it) control of every container; it now runs in the Podman engine of `casa-engine.service` (`GlobalArgs=--root=...`, as umbrel), with that engine's socket as `/var/run/docker.sock`, so the apps it installs are in an engine of their own. Four things were found by testing it that way: **(1)** the entrypoint looks up its own container through the engine it is given, so the unit has to run in that engine (the same `Failed to identify the current container!` as umbrel). **(2)** The socket is `0600` of the user, which inside the container is root, but the app drops to uid 1000: `permission denied while trying to connect to the Docker daemon socket`; the engine service sets the socket to `0666` (`ExecStartPost`), safe because its folder in `/run/user/<uid>` is `0700` and the socket is only reachable through the mount. **(3)** A `Secret=` belongs to the engine that made it, so `casa-user` is created in the engine of its own (`secret_podman()` in `install.py`) and not in the user's. **(4)** The data folder with a private label (`:Z`) kept the apps out: `stat .: permission denied` in Memos, as the old `mkdir /DATA: permission denied`; with the shared label (`:z`) the apps write to it. Measured: a compose app (Whoami) and an app of the store (Memos) installed through the API and ran in the engine of their own (nothing of them in the user's `podman ps`), both survived a restart of CasaOS, backup and removal work and the removal stops the engine with the apps. The store's Excalidraw does not start (its compose says `user: 1000:1000` on an image that wants root).

### edentext

A static app (the editor runs in the browser) on `nginx:alpine`, plus an optional relay for shared sessions. It took `ReadOnly=true` with `/tmp`, `/var/cache/nginx` and `/var/run` on tmpfs, `NoNewPrivileges` and `DropCapability=ALL` with four back, each found by taking it out of a working set: `CHOWN` (without it nginx exits at the cache folders), `SETUID` and `SETGID` (the workers drop to `nginx`) and `NET_BIND_SERVICE` (port 80); with none of them the page never answers (exit with 2 errors). `User=` stays the image's root: nginx needs it to bind port 80 and drops by itself. Tested running with podman and then through `qh`: the page answering 200 and healthy, the image's `wget --spider` as the probe. **The relay is the install option** (`collaboration`: `without` by default, the project's own image alone, or `relay`): `EDENTEXT_RELAY_UPSTREAM` makes the image's entrypoint write an nginx include and edit `default.conf` at start, so `/etc/nginx` is a tmpfs with `tmpcopyup` (the first try with a plain read-only root failed to start, with no message in the journal: the container was gone before it could say). Measured with it: a WebSocket handshake on `/relay` answered `101 Switching Protocols` with the origin the relay allows (`ALLOWED_ORIGINS`) and `403` with another one. The relay (`edentext-relay`, Node) runs as `User=1000:1000` with every capability dropped and a read-only root. The `EDENTEXT_*` presets for AI, dictation and templates need the root to be writable (the entrypoint writes `edentext.config.json` into the web root), which is why they are not set here and the notes say how to turn `ReadOnly` off.

### favicons

The project's own compose runs two containers: the API and a renderer with no network that decodes images over a socket in a shared folder; that is the default here (`renderer=separate`). `renderer=inline` is the project's documented single-container form, where each image is decoded in a seccomp child process. Both run read-only with every capability dropped and as `nobody` (65534); the image is one static binary with no shell, so there is no `HealthCmd` and the unit asks `/healthz` from the host in `ExecStartPost`. Measured: both modes answer `/color/<domain>` with `image/svg+xml`. The socket folder uses `:z` because two units mount it.

### bield

### bield

Embedded mode of the project's compose: Bield joins the tailnet as its own node (the image is distroless, one binary, user 65532). Read-only root, `Tmpfs=/tmp`, every capability dropped, no Docker socket (the project itself warns it is root on the host). The image has no shell, so the health probe is its own `bield healthcheck` as `HealthCmd=CMD …` (the plain form becomes `CMD-SHELL` and fails). The setup page is published on the host's loopback only (`BIELD_SETUP_LISTEN=0.0.0.0:4700` inside), since until Bield is logged in anyone who reaches it can add it to their own tailnet. Measured: healthy, setup page 200, restart keeps the data; the Tailscale login itself was not exercised (it would add a node to a real tailnet). Host mode (`network_mode: host` and tailscaled's socket) is not offered.

### inkvoice

### inkvoice

The project's compose is the app plus an optional Gotenberg (profile `pdf`). The default install is the app alone; `pdf=gotenberg` adds the printer for e-mail attachments, with the project's flags (no scripts, no requests to any address: `--chromium-allow-list=^file:///tmp/`, both IP denies, `--chromium-disable-javascript`) on the same `gotenberg:8.37` as paperless-ngx. The app runs as the image's `bun` user (`User=1000:1000`, so its root-only entrypoint chown is skipped), read-only root, every capability dropped. `COOKIE_SECURE=true`: sign in at the tailnet address. Measured: `/health` 200, `POST /api/v1/auth/login` with the generated password 200, the app reaches `gotenberg:3000`, restart keeps the data.

### may

### may

The image's entrypoint starts as root and drops to the `may` user with `gosu`, so `User=` does not work (`failed switching to "may": operation not permitted`, measured). The most it takes: `ReadOnly`, `DropCapability=ALL` plus `CHOWN` (fixes the data folder's owner), `SETUID` and `SETGID` (gosu). `Tmpfs=/home/may` is for gunicorn's control socket, which otherwise logs a read-only error on every start. Measured: `/health` 200 and the generated admin password logs in (302 to the dashboard); restart keeps the data. A fixed `ADMIN_PASSWORD` comes from a secret, so there is nothing to fish out of the logs.

### ododash

### ododash

The image's entrypoint starts as root and drops to the `may` user with `gosu`, so `User=` does not work (`failed switching to "may": operation not permitted`, measured). The most it takes: `ReadOnly`, `DropCapability=ALL` plus `CHOWN` (fixes the data folder's owner), `SETUID` and `SETGID` (gosu). `Tmpfs=/home/may` is for gunicorn's control socket, which otherwise logs a read-only error on every start. Measured: `/health` 200 and the generated admin password logs in (302 to the dashboard); restart keeps the data. A fixed `ADMIN_PASSWORD` comes from a secret, so there is nothing to fish out of the logs.

### romarr

### romarr

The entrypoint starts as root and drops to `PUID:PGID` with `su-exec`, so `User=` is not used. Measured: read-only root, `DropCapability=ALL` plus `CHOWN`, `SETUID` and `SETGID` is enough (the only warning is that the read-only `/etc/passwd` cannot name uid 1000, which matters only for cloud-folder mounts). The library is the plain-folder kind (`LIBRARY_KIND=folder`, `LIBRARY_PATH=/data/roms`) so that nothing else is required; RomM, Gaseous and the download client are set in the app, with the same `/data` mount as the other *arr apps so the paths agree. The password comes from a secret (`ROMARR_PASSWORD`), which closes the window in which the first visitor claims the install. Measured: `/api/health` 200 and `POST /api/v1/login` with the generated password 200; restart keeps the data.

### chaptarr

### chaptarr

The entrypoint creates the `abc` user and chowns, so `ReadOnly=true` fails at once (`useradd: cannot lock /etc/passwd`, measured); the root stays writable. `DropCapability=ALL` plus `CHOWN`, `SETUID` and `SETGID` is enough. The default is SQLite, as the project's compose has it; `database=postgres` adds a PostgreSQL 17 with the three databases the app wants (`chaptarr-main`, `-log`, `-cache`; the first is `POSTGRES_DB`, the other two come from `initdb.sql`, a managed file) and the `Chaptarr__Postgres__*` variables, with the password from a secret. The image has no `curl`: the probe is `wget --spider /ping`. Measured in both modes: healthy, `/ping` 200; with PostgreSQL the app created 67 tables in `chaptarr-main`. Switching the database after an install means remove and reinstall (the `.env` and the `config` folder stay).

### holyarrs

### holyarrs

One static Go binary on `scratch`, with no shell: it accepts the full set at once (`ReadOnly`, `DropCapability=ALL`, `User=1000:1000`, no-new-privileges) and starts as the user it is given, ignoring `PUID`. The probe is the binary's own `/holyarrs -healthcheck` (`HealthCmd=CMD …`, not `CMD-SHELL`). The owner is created on the first start from `HOLYARRS_OWNER_NAME` and the secret `HOLYARRS__AUTH__INITIALPASSWORD`, so the first visitor cannot claim the install; `HOLYARRS_ALLOWED_HOSTS` has to carry the tailnet name. The app refuses a `/config` on a tmpfs (`config folder is in memory`), which matters when testing on `/tmp`. The media folder is one `/data` mount, as in the other *arr apps. Measured: healthy, `POST /api/v1/auth/login` with `{name, password}` 200, restart keeps the data.

### dashbrr

### dashbrr

The project's compose runs the app with PostgreSQL 15 (SQLite is the commented alternative), so that is the default here (`postgres:15.20-alpine`); `database=sqlite` drops the container. The app takes the full set, including `User=1000:1000` (the image's own `USER` is not set in the published tag, which runs as root; measured): `ReadOnly`, `DropCapability=ALL`, with `/config` as the only writable folder (`DASHBRR__CONFIG_PATH` there stops a read-only warning). The probe is `wget --spider /health`. The password reaches the app as `DASHBRR__DB_PASSWORD` from a secret. Measured in both modes: healthy, `/health` 200, PostgreSQL connected and its tables created. Switching the database after an install means remove and reinstall (the `.env` stays).

### staaash

### staaash

The project's compose is the server, a worker and PostgreSQL 18 (no SQLite, so no database option). The database URL carries the password, so both app units build it at start from the secret with a `/bin/sh -c` wrapper (`Entrypoint=/bin/sh`) and the server keeps the image's own command (`prisma migrate deploy` then the server). The compose runs them as root unless `STAAASH_USER` is set; here they take the full set: `User=1000:1000`, `ReadOnly`, `DropCapability=ALL`, `Tmpfs=/tmp`. The library folder is shared by the two units, so `:z`. The worker has no port and no probe (`# check: ignore health`); the server's `/api/health/live` is the probe, and `/api/health/ready` answers 503 until the first-run setup is done. PostgreSQL 18 mounts `/var/lib/postgresql` (not `…/data`). Measured: server healthy, 31 tables created by the migrations, restart keeps the data.

### attic

### attic

The project's compose is the app, PostgreSQL 16 and a Keycloak for single sign-on. The app also has local password sign-in (`ATTIC_ADMIN_EMAIL`/`ATTIC_ADMIN_PASSWORD`, whose default is `admin`/`admin`, so the password comes from a secret), which is what is installed; Keycloak is left out because it needs its own public hostname and a realm set up by hand, and a provider already in the catalog (Authentik, Pocket ID) can be pointed at with the commented `ATTIC_OIDC_*` lines of the `.env`. The compose starts the image as root and the entrypoint drops privileges; the image's own `USER` is already 1000, so here it takes the full set: `User=1000:1000`, `ReadOnly`, `DropCapability=ALL`. The database URL carries the password, so a `/bin/sh -c` wrapper builds it from the secret and then runs the image's entrypoint. S3 is not configured, so uploads go to `/data/uploads`. Measured: healthy, `/health` 200, `POST /auth/login` with the generated password 200, restart keeps the data.

### compdesk

### compdesk

A public beta whose compose is three services: a one-shot `config-init` (root, fixes the owner of the folders to uid 1001 and writes the database secret into `/config`), PostgreSQL 16 reading that secret as a file, and the app. Quadlet has no clean one-shot under rule 24 (`Restart=always`), so the init runs the same script and then `sleep infinity`, with `test -s /config/secrets/postgres_password` as the probe, which is what makes the other two wait for it. The config folder is `0700`, so PostgreSQL cannot run as `User=70`: it stays root with `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETUID`, `SETGID` (the compose says it breaks with `cap_drop: ALL`). The app takes `User=1001:1001`, `ReadOnly`, `DropCapability=ALL`, with `/app/.next/cache` as a tmpfs (podman's `--tmpfs` has no `uid=` option: `unknown mount option`). The folders shared by two or three units use `:z`. Measured: all three healthy, `/api/health/live` and `/setup` 200, the database answers, the one-time token appears in the log, restart keeps the data; the wizard itself was not completed.

### hi-events

### hi-events

The project documents two shapes: the page and the API as separate images (its recommendation for production) or the all-in-one image (page, API, queue worker and scheduler under supervisord in one container); this is the all-in-one one, with PostgreSQL 17 and Redis 7, the services of the project's own all-in-one compose. The image starts as root, runs migrations and `chown`s `/app/backend`, then supervisord runs nginx, php-fpm, the Node frontend and the workers, so `ReadOnly=true` and `User=` are out; `DropCapability=ALL` plus the seven above is what it runs with (not trimmed further). Only `storage/app` (uploads) is a volume: mounting the whole `storage` hides the `framework/` folders the image made and `cache:clear` fails (`Failed to clear cache`, measured). The database URL carries the password, so a `/bin/sh -c` wrapper builds `DATABASE_URL` from the secret and runs the image's `/startup.sh`. `APP_KEY` and `JWT_SECRET` are secrets. The addresses (`VITE_*`, `APP_*_URL`) are the tailnet ones. Measured: all three healthy, `/` 200, `POST /api/auth/register` and `/api/auth/login` work, restart keeps the data.

### opnform

### opnform

The project's compose is eight containers; all are here. The nginx in front keeps the project's `nginx.conf` as a managed file (it names `opnform-client` and `opnform-api`, so those units carry exactly those names) and runs read-only with tmpfs for `conf.d`, its cache and `/var/run`. The API image (php-fpm, and the same image for the three workers) runs its entrypoint as root: it writes the PHP config, creates and `chown`s the storage folders and generates the OAuth keys, so `ReadOnly=true` and `User=` are out and it keeps five capabilities; the storage folder is shared by the four units (`:z`). The web client (Node) takes `ReadOnly` and no capabilities. Passwords and keys are secrets (`APP_KEY`, `JWT_SECRET`, the front secret shared by the API and the client, the database password). Measured: all eight healthy, `POST /api/register` and `/api/login` through nginx work, restart keeps the data.

### bookorbit

### bookorbit

The project's compose is the app and PostgreSQL with pgvector (`pgvector/pgvector:1.0.0-pg18`, run as 999), plus two optional profiles. The app is already hardened in that compose (read-only, all capabilities dropped except the five above, no-new-privileges) and its entrypoint drops to `PUID:PGID` with `su-exec`, so it is copied as is; the password, the JWT secret and the first-run token are secrets, and the database address needs no wrapper because the app builds it from `POSTGRES_*`. The `tts` profile is the `tts` install option (`kokoro`: `ghcr.io/remsky/kokoro-fastapi-cpu:v0.10.0`, 3.3 GB, reached at `http://kokoro:8880`; capabilities dropped, root filesystem writable because it writes its model cache). The `read-aloud` profile (a worker with a speech-alignment model) is not offered. Measured: healthy, `/api/v1/health` 200, `POST /api/v1/auth/setup` with the token and a login work, the app reaches Kokoro's `/v1/audio/voices`.

### jellyfin

Hardening in the table above (`DropCapability=ALL`, `UserNS=keep-id`, `NoNewPrivileges`, `PidsLimit=256`). **The GPU is an install option** (`gpu`, rule 22): `cpu` (the default, what the project's image does out of the box) or `nvidia` (`requires` `nvidia-gpu`), whose drop-in only adds the CDI device (`AddDevice=nvidia.com/gpu=all`); the hardening stays. Hardware conversion is still off inside Jellyfin until it is turned on in Dashboard > Playback (NVENC). Measured on a GTX 1050 Ti (2026-12-22), installed with `--option gpu=nvidia`: `nvidia-smi` works inside as uid 1000 and `jellyfin-ffmpeg` lists `h264_nvenc`; a 1080p H.264 test clip asked as 1280 wide H.264 over HLS was converted with `h264_nvenc` (about 40 fps at the start, the first segment in 4.4 s), `ffmpeg` showed up in `nvidia-smi` (204 MiB, encoder 46%, decoder 99%) and the session's `TranscodingInfo` said `HardwareAccelerationType: nvenc`. VAAPI on `/dev/dri` (Intel or AMD) was not tried: the only render node here is the NVIDIA card's, and there is no option for it.

### jellydash

### jellydash

The project's compose is the app plus MariaDB 11 (default here) and a SQLite variant (`database=sqlite`, one container less). The image is PHP-Apache: its entrypoint, as root, creates and `chown`s the cache, session and upload folders, starts the workers beside Apache and drops to `www-data`, so `ReadOnly=true` and `User=` are out; it keeps six capabilities (the six above are what it runs with, not trimmed further). The six folders of the compose's named volumes are host folders here. `TRUSTED_PROXIES` must hold addresses or ranges or stay empty: `*` makes every request answer 503 `Jellydash request configuration is invalid` (measured). Measured in both modes: healthy, `/` answers 302 to the first-run setup, the MariaDB database got its tables (the SQLite file is created under `var/data`), restart keeps the data.

### securo

### securo

The production compose is the page (nginx), the API, a Celery worker, a Celery beat, PostgreSQL with pgvector (`pgvector/pgvector:1.0.0-pg16`) and Redis 8, with a one-shot `migrate`. Everything takes the full set: read-only root, `DropCapability=ALL`, a non-root user (`1000` for the Python images, `101` for nginx). The one-shot is folded into the API start (`alembic upgrade head && uvicorn …`, the 150-odd migrations take about a minute on the first start, so the probe's start period is 90 s). The database URL carries the password, so a `/bin/sh -c` wrapper builds it from the secret. The nginx page needs `/etc/nginx/conf.d` writable to render its template: a `Mount=type=tmpfs` there with mode 1777 and no copy-up (`Tmpfs=` copies the stock `default.conf` in as root-owned and the template never replaces it, so `/api` answers 404 — measured). The probes: the API's own `/api/health`; the worker's `celery inspect ping`; the scheduler has none (no `ps`/`pgrep` in the image: `# check: ignore health`). `HealthCmd=CMD python -c "…"` is split on its quotes by Quadlet and fails with a syntax error: `CMD-SHELL` is used. The install option `assistant=agents` is the project's `agents` profile (the MCP server); its `AGENTS_ENABLED=true` goes into `securo.env`, which the Python units read after their own file. The `plugins` profile is not offered. Measured: all units healthy, register and login through nginx 200, the worker answers a ping, the MCP server is healthy.

### haproxy-manager

One image runs supervisord with the manager, HAProxy, Keepalived and acme.sh, as root, and its entrypoint writes into `/etc/haproxy`, `/etc/keepalived` and the acme home, so `ReadOnly=true` and `User=` are out. The project's compose adds `NET_ADMIN`, `NET_BROADCAST` and `NET_RAW` for Keepalived; rootless they would have no effect on the host's network, so they are dropped and the image runs with five capabilities, each of the other six taken out one at a time (2.6.2): without `SETUID` HAProxy dies with `Cannot set uid 997`, without `SETGID` with `Cannot set gid 997`, without `DAC_OVERRIDE` with `cannot bind UNIX socket (Permission denied) [/run/haproxy/admin.sock]`; without `KILL` a reload leaves the old worker running and the stop takes 24 s instead of 4; without `CHOWN` `haproxy.cfg` stays `0600 root:root` (not `0640 root:haproxy`) and the CrowdSec bouncer could not be given its configuration. `FOWNER` is not needed (start, apply, reload, restart and an uploaded certificate). Not exercised: ACME issuance, Cloudflare Tunnel, CrowdSec and the runtime package install of AD CS. It uses `Network=host` like the project's compose (the same as homebridge here), so there is no tsdproxy name; HAProxy cannot bind ports below 1024 unless the host's `ip_unprivileged_port_start` allows it, and Keepalived's virtual IP does not work rootless (the log shows `PermissionError … 'arping'` from the watchdog, harmless without Keepalived). The administrator is seeded from the secret (`HAM_ADMIN_PASSWORD`), so the first visitor cannot claim the UI. Measured: healthy, `POST /api/login` with the generated password 200 and a wrong one 401, HAProxy started.

### linkbreeze

Accepted everything: `ReadOnly=true` with a 64M `/tmp`, `DropCapability=ALL` and `UserNS=keep-id:uid=1000,gid=1000` (the image already runs as `node`, and only `/app/data` is written, which the store hands to that uid). Measured: healthy, `/api/health` reports the secret key as set, the first visit redirects to `/setup` and the SQLite file is created, and the app comes back after a restart.

### financial-dashboard

Accepted everything: `ReadOnly=true` with a 64M `/tmp`, `DropCapability=ALL` and `UserNS=keep-id:uid=1000,gid=1000` (the image runs as its own `nextjs` user; only `/app/data` is written, which holds the dashboard password). Measured: healthy, `/` redirects to `/login` showing the create-password form, the data folder is writable, and it survives a restart. The only error in the log is the fetch to Firefly III, which is expected until the address is set in the UI; the Firefly III side was not exercised.

### jellyglance

The app: `DropCapability=ALL`, `NoNewPrivileges` and `PidsLimit`, but it runs as the container's root with a writable root filesystem. On start it writes `/app/apps/web/dist/env.js` (the browser's runtime settings, in a root-owned folder), so `ReadOnly=true` fails with `EROFS` and `User=1000:1000` could not write it either; no capability is needed (root owns the files). Its upload folders (`backup-data`) are created inside the image and are lost on recreation, which only matters for importing Tautulli/Jellystat files. PostgreSQL 19.0 (the project's compose runs `postgres:19-alpine`) takes the usual hardening: `ReadOnly`, `User=70`, and `/var/lib/postgresql` as the data mount. Measured: both healthy, migrations applied, `/auth/isConfigured` answers (`state: 0`, not configured), the page loads, and it survives a restart. The Jellyfin side was not exercised.

### openresto

Three project images (API, booking page, nginx), all at the same release. The API's entrypoint creates the data folders, `chown`s them to its `app` user and drops to it with `runuser`, so it stays root with `CHOWN`, `FOWNER`, `SETGID` and `SETUID` (nothing else was needed, `ReadOnly=true` works because only `/data` and the media folder are written). The booking page (`serve`) runs as `User=1000:1000` read-only. The nginx renders its config at start into `/etc/nginx/conf.d`, so it runs as `User=101:101` on port 8080 (the project's compose uses 80) with `Tmpfs=` at `mode=1777` for `conf.d`, `/var/run` and `/var/cache/nginx` (a tmpfs is root-owned by default, and `Tmpfs=` copies up the stock `security-headers.conf`). The media folder is mounted `:z` because the API writes it and the nginx reads it. Measured: all three healthy, `/api/health` 200 through the nginx, admin login with the generated password 200 and a wrong one 401, the SQLite file created, and it survives a restart. E-mail, push and wallet passes were not exercised.

### catalogit

Five units from the project's server compose (PostgreSQL 16, Silo for attachments, API, MCP server, the UI's nginx); the small `cron` container that calls the renewal endpoint is left out (see the notes). The API runs as the image's `appuser` with `ReadOnly=true` and no capabilities; its `DATABASE_URL` is built at start from the secret (`Entrypoint=/bin/sh`). The MCP image keeps its code in a root-only folder (mode 750), so `User=1000:1000` fails with `No module named 'catalogit_mcp.server'`: it runs as root, which needs no capability to read its own files. Silo (a MinIO-compatible store, pinned by the project's digest) accepts `User=1000:1000` and `ReadOnly=true`. The UI's nginx has `resolver 127.0.0.11` (Docker's DNS) hard-coded, which Podman does not offer, so the app ships its own `default.conf` (managed file) with plain `proxy_pass` to the container names and port 8080, run as `User=101:101` with `Tmpfs=` at `mode=1777` for `/var/run` and `/var/cache/nginx`. Measured: five healthy, `/health` through the nginx, admin login with the generated password 200 and a wrong one 401, `/mcp` reaches the server (406 without the event-stream header), and the stack comes back after a restart. Restarting the API or the MCP stops the nginx (`Requires=`), so start the main unit after.

### rackpad

Accepted everything: `ReadOnly=true` with a 64M `/tmp`, `DropCapability=ALL` and `UserNS=keep-id:uid=10001,gid=999` (the image's own `rackpad` user; only `/data` is written). The image's health check is a `node -e` one-liner, repeated here as `CMD-SHELL` because the quotes would be split by Quadlet's `CMD` form. In production the app only answers to the hosts and origins it is told (`TRUSTED_HOSTS`, `TRUSTED_ORIGINS`), so those carry the tailnet name and the local port. Measured: healthy, `/api/auth/status` says `needsBootstrap`, creating the first admin through `/api/auth/bootstrap` and logging in 200 (wrong password 401), the SQLite file written, and it survives a restart. Discovery, Proxmox/Hyper-V import and OIDC were not exercised.

### zublo

A PocketBase image whose entrypoint runs as root, `chown`s `/pb/pb_data` and drops to the `zublo` user with `su-exec`, so `User=` is out (`su-exec` needs root) but `ReadOnly=true` with `DropCapability=ALL` and only `CHOWN`, `SETGID` and `SETUID` works (`DAC_OVERRIDE` was tested and is not needed, also on a restart over a folder already owned by the app user). `PB_ENCRYPTION_KEY` is the secret `zublo-encryption-key`. Measured: healthy, `/api/health` 200, the page loads, the collections API answers and the data files are created, and it survives a restart. The first-run setup in the page was not exercised.

### torqvoice

The app takes `ReadOnly=true`, `DropCapability=ALL` and the image's own user (`1001:65533`). Its entrypoint (`init-db.sh`) builds the connection from `POSTGRES_*` when `DATABASE_URL` is not set, so no shell wrapper is needed, then runs the Prisma migrations; the writable folders are the uploads, the backups and the restic cache (a folder each, since a tmpfs would be root-owned). PostgreSQL 16 follows the project's compose (`postgres:16-alpine`) with the usual hardening. The app refuses sign-in from any origin other than `NEXT_PUBLIC_APP_URL` (`INVALID_ORIGIN`). Measured: both healthy, `/api/v1/health` reports database, storage and jobs ok, migrations applied, registering and signing in through `/api/public/auth` work, and it survives a restart. E-mail, backups to restic and the calendar integrations were not exercised.

### optistack

Accepted everything: `ReadOnly=true` with a 64M `/tmp`, `DropCapability=ALL` and `UserNS=keep-id:uid=1000,gid=1000` (the `node` user of the base image, which has no `wget` or `curl`, so the health check is a `node -e` fetch repeated as `CMD-SHELL`). The image runs as root by default and creates `/app/uploads` at start, so `ReadOnly=true` first failed with `EROFS ... mkdir '/app/uploads'` until that folder became a volume. Measured: healthy, the default admin is seeded from the secret (`POST /api/login` 200, a wrong password 401), `supplements.db` is created, and it survives a restart. The AI analysis (OpenRouter or Ollama) and OIDC were not exercised.

### rsspub

Accepted everything: `ReadOnly=true` with a 128M `/tmp`, `DropCapability=ALL` and `UserNS=keep-id:uid=1000,gid=1000` (the image is a Rust binary on Debian slim, root by default; only `/app/db` is written). The image has no curl, wget or interpreter, so there is no health check: `ExecStartPost` asks the published port from the host. Authentication is HTTP Basic from `RPUB_USERNAME` and the secret `RPUB_PASSWORD`; the single page at `/` is served without it, the rest (the OPDS feed with `SECURE_OPDS=true`) asks for it. Measured: the service starts and answers, `/opds` 200 with the generated password and 401 without it or with a wrong one, `rpub.db` created, and it survives a restart. Fetching feeds and building an EPUB were not exercised.

### rsshub

The app takes `ReadOnly=true` with a 128M `/tmp`, `DropCapability=ALL` and `User=1000:1000` (the `node` user of the image), with the cache in Redis. The image is rebuilt every day from `master` and has no version number (the release tags look like `v2026.12.11-8834.ga137766` but the registry tags are dates and commits), so it is pinned by the multi-arch index digest instead of a tag; the store does not move it, bump the digest by hand. The project's compose has the browser (`browserless/chromium`) next to it, marked as optional: it is the install option `browser` (default off, about 1.5 GB), which adds `PLAYWRIGHT_CDP_ENDPOINT` to the app's env file and the container `rsshub-browserless`, kept on the private network with the project's default token. The browser runs as its own uid 999 with all capabilities dropped but a writable root and no `ReadOnly=true` (Chromium writes profiles and caches). Measured: three healthy, `/healthz` 200, the `/github/issue/DIYgod/RSSHub` route returns a feed and Redis holds the cache keys; with the option, the app reaches the browser's `/pressure` endpoint. No browser-only route was exercised.

### phylum

The app takes `ReadOnly=true` with a 128M `/tmp`, `DropCapability=ALL` and `UserNS=keep-id:uid=1000,gid=1000` (the image is Alpine and root by default; only `/var/lib/phylum` is written). The database password reaches it as `PHYLUM_DB__PASSWORD` from a secret, with the other connection fields in the env file. PostgreSQL 17 follows the project's compose (`postgres:17`, here the alpine variant) with the usual hardening. The project publishes on Codeberg, which the store's release check does not read, so the tag is fixed in the unit and moved by hand. Measured: both healthy, `/api/v1/info` answers with the instance-setup state and the page loads, and it survives a restart. The setup itself (it creates the first user) and the native clients were not exercised.

### obsidian

The linuxserver.io build (the project publishes none), a Selkies desktop streamed to the browser: s6 as root, then the session as the `abc` user. `DropCapability=ALL` leaves `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID` and `SETUID`; without `DAC_OVERRIDE` and `FOWNER` the session cannot touch its own `/config` (`Permission denied`, `chmod: Operation not permitted`) and Obsidian never starts, although the container is healthy. `ReadOnly=true` and `User=` are out (s6 and the desktop write all over the root and need root to start). `ShmSize=1g` is the image's own requirement for Chromium; `seccomp=unconfined` was not needed, because the wrapper starts Obsidian with `--no-sandbox`. The page asks for HTTP Basic (`CUSTOM_USER` and the secret `PASSWORD`): without it 401, a wrong one 401. A harmless `mknod /dev/input/js0` error appears in the log. Measured: healthy, the generated password gets 200, the `/opt/obsidian/obsidian` process runs as `abc` after the first request, and it survives a restart. Actually opening the desktop in a browser (the websocket stream) was not exercised.

### calibre

The linuxserver.io build (the project publishes none), the same Selkies desktop as obsidian and libreoffice, with Calibre's own GUI started by the session's autostart; the page is on **8080**, not 3000 (`CUSTOM_PORT=8080` in the image), and the unit publishes, checks and proxies that one. The release comes from `kovidgoyal/calibre` (`9.21.0`, the tag the image uses) and the books folder is the same `${MEDIA_DATA_DIR}/books` Calibre-Web reads (`:z`, two units on one folder). Measured on 9.21.0: `DropCapability=ALL` alone fails (`chown: changing ownership of '/config': Operation not permitted`, no Calibre process); the five capabilities of obsidian start it. **`ReadOnly=true` with `Tmpfs=/tmp:size=256M` works here**, unlike obsidian and libreoffice: the image prints its read-only banner (custom services and `PUID` disabled), logs `ln: failed to create symbolic link '/usr/bin/steam': Read-only file system` and `chmod ... /usr/bin/xdg-open`, all harmless, the session starts, the page answers 200, the GUI runs and `ebook-convert` writes through `/tmp` (the `/config` folder has to be a real volume, as in the unit; without one the root being read-only breaks everything). The default SELinux label is enough: Qt has no `bwrap` icon loader like libreoffice's (`container_runtime_t` was measured too and made no difference). Exercised: 200 to the password and 401 to a wrong one, `ebook-convert` of a text file to EPUB and EPUB to MOBI, and a library created in `/config/lib` with a book imported through Calibre's Python API (`calibredb` refuses while the GUI is open: one instance per user). The GUI window itself was not seen from a browser (Calibre runs on Wayland here, which `xdotool` cannot drive).

### libreoffice

The linuxserver.io build (the project publishes none), a Selkies desktop (labwc on Wayland, Xwayland) streamed to the browser: s6 as root, then the session as the `abc` user, the same shape as obsidian, and the install follows it (`ShmSize=1g`, HTTP Basic with the secret `PASSWORD`). Measured on 25.8.7: `DropCapability=ALL` alone fails (`chown: changing ownership of '/config': Operation not permitted`); `CHOWN`, `SETGID` and `SETUID` start the page (200) but the session cannot create `/config/.config` (`Permission denied`), so `DAC_OVERRIDE` and `FOWNER` come back: five capabilities. `ReadOnly=true` is out (`selkies-session: cannot make a runtime directory: Permission denied`), and `User=` too (s6). **`SecurityLabelType=container_runtime_t` is the one that is not obvious**: with the default SELinux label Writer opens and dies at once (`Gtk:ERROR ... Failed to load .../image-missing.svg: Loader process exited early`), because the icon loader (glycin) runs inside `bwrap --dev /dev`, which cannot mount `devpts` (`bwrap: Can't mount devpts on /dev/pts: Permission denied`). Measured with a throwaway container: it fails with the default label, with `seccomp=unconfined`, with `unmask` and as root, works with `label=disable`, `container_runtime_t` and `container_engine_t`, and fails with `container_kvm_t`; the unit takes `container_runtime_t`, as the beszel agent does, not `label=disable`. Exercised: the page answers 200 to the password and 401 to a wrong one; `soffice --headless` turned a text file into a PDF and a CSV into an XLSX; Writer opened on the session's display (forcing X11 only so `xdotool` could drive it), took typed text and saved `/tmp/doc1.odt` with it. Streaming the desktop to a real browser (the websocket) was not exercised.

### joplin

The linuxserver.io build (`3.7.27`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` with `Tmpfs=/tmp:size=256M` works (the `/config` folder has to be a real volume, as in the unit). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and the Joplin desktop process runs as `abc` and wrote its profile (`database.sqlite`) under the read-only root. Streaming the desktop to a real browser (the websocket) was not exercised.

### zotero

The linuxserver.io build (`10.0.11`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` with `Tmpfs=/tmp:size=256M` works (the `/config` folder has to be a real volume, as in the unit). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and the Zotero process runs and its profile folder was created in `/config` under the read-only root. Streaming the desktop to a real browser (the websocket) was not exercised.

### gimp

The linuxserver.io build (`version-7129680d (and its digest)`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` with `Tmpfs=/tmp:size=256M` works (the `/config` folder has to be a real volume, as in the unit). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and the GIMP GUI process runs under the read-only root (a batch run from outside the session fails only for lack of a display). Streaming the desktop to a real browser (the websocket) was not exercised.

### krita

The linuxserver.io build (`5.3.5`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` with `Tmpfs=/tmp:size=256M` works (the `/config` folder has to be a real volume, as in the unit). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and the Krita GUI process runs under the read-only root. Streaming the desktop to a real browser (the websocket) was not exercised.

### freecad

The linuxserver.io build (`version-26.3`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` with `Tmpfs=/tmp:size=256M` works (the `/config` folder has to be a real volume, as in the unit). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and the FreeCAD GUI process runs under the read-only root (the image has no `freecadcmd`). Streaming the desktop to a real browser (the websocket) was not exercised.

### frigate

The image the project publishes (its release tag pinned on the host), with the table's hardening. **The GPU is an install option** (`gpu`, rule 22): `cpu` (the default image) or `nvidia` (`requires` `nvidia-gpu`), which runs the `-tensorrt` build (about 5 GB to download) with the CDI device; `ffmpeg.hwaccel_args: preset-nvidia` then goes in Frigate's config. Measured on a GTX 1050 Ti (2026-12-22) with a looped 720p H.264 file as a camera: ffmpeg ran with `-hwaccel cuda` and `scale_cuda` and showed in `nvidia-smi` (78 MiB, decoder 2%), the container healthy. **The detector stayed on the CPU** (the config's OpenVINO model): an ONNX detector on the GPU needs a model file of your own and was not measured.

### handbrake

The linuxserver.io build (`1.12.0`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` with `Tmpfs=/tmp:size=256M` works (the `/config` folder has to be a real volume, as in the unit). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and `HandBrakeCLI --version` runs (it only reports that NVENC could not load, since no GPU is passed) and the `ghb` GUI process runs under the read-only root. Streaming the desktop to a real browser (the websocket) was not exercised. **NVENC in HandBrake itself does not work on this host** (tried 2026-12-22, HandBrake 1.12, GTX 1050 Ti, driver 580): with the CDI device and the same settings as the other Selkies desktops the stream was encoded on NVENC and the log said `nvenc: version 13.0 is available`, but `HandBrakeCLI` listed no `nvenc_*` encoder and refused it (`Invalid video encoder (nvenc_h264)`), while CUDA and the NVENC API answered for the same user. The likely cause (not confirmed) is that the image's build asks for a newer NVENC API than driver 580, the last branch for Pascal, offers; a newer card may work. No option was added.

### vscodium

The linuxserver.io build (`1.143.17232`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` with `Tmpfs=/tmp:size=256M` works (the `/config` folder has to be a real volume, as in the unit). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and `codium --version` answers `1.143.17232` and the editor process runs under the read-only root. Streaming the desktop to a real browser (the websocket) was not exercised.

### rustdesk

The linuxserver.io build (`1.5.5`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` with `Tmpfs=/tmp:size=256M` works (the `/config` folder has to be a real volume, as in the unit). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and `rustdesk --version` answers `1.5.5` and the client process runs under the read-only root. Streaming the desktop to a real browser (the websocket) was not exercised.

### keepassxc

The linuxserver.io build (`version-2.8.0-r1`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` is out (`mkdir: cannot create directory ‘/etc/xdg/openbox’: Read-only file system`). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and `keepassxc-cli` created a database, added an entry and listed it, and the GUI process runs. Streaming the desktop to a real browser (the websocket) was not exercised.

### thunderbird

The linuxserver.io build (`version-1153.9.0build1-0ubuntu0.24.04.1mt1`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` is out (`mkdir: Read-only file system`). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and the Thunderbird process runs and created its profile (`installs.ini`, crash and pings folders) in `/config`. Streaming the desktop to a real browser (the websocket) was not exercised.

### inkscape

The linuxserver.io build (`version-1.4.2-r8`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` is out (`mkdir: cannot create directory ‘/etc/xdg/openbox’: Read-only file system`). **`SecurityLabelType=container_runtime_t` is needed**: with the default SELinux label the page answers 200 but Inkscape exits at once (`Failed to load image .../remove-color.png: Loader process exited early`), because the icon loader (glycin) runs inside `bwrap --dev /dev`, which cannot mount `devpts` (the same cause as libreoffice). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and Inkscape exported an SVG to a PNG from the command line and the GUI process stays up. Streaming the desktop to a real browser (the websocket) was not exercised.

### kicad

The linuxserver.io build (`version-10.0.8-r0`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` is out (`mkdir: cannot create directory ‘/etc/xdg/openbox’: Read-only file system`). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and `kicad-cli version` answers `10.0.8` and the KiCad process runs. Streaming the desktop to a real browser (the websocket) was not exercised.

### blender

The linuxserver.io build (`5.3.1`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` is out (`mkdir: Read-only file system`). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and Blender `5.3.1` ran a background render script (`blender -b`) to completion and the GUI process runs. Streaming the desktop to a real browser (the websocket) was not exercised. **The GPU is an install option** (`gpu`, rule 22) on `blender`, `gimp`, `krita` and `freecad`: `cpu` (the default) or `nvidia`. Measured on a GTX 1050 Ti (driver 580, 2026-12-22): with the option, the log says `GPU: NVIDIA GeForce GTX 1050 Ti on /dev/dri/renderD128`, GLX is on the NVIDIA library and `Render node 0 encodes H264, H265 on nvenc` (blender's own process on `nvidia-smi` too, 287 MiB). Three things were needed: the CDI device; **`UserNS=keep-id` mapping the session's user to the host user**, because the NVIDIA device files answer only to that user and as a sub-uid the session got `Failed to open render device: Permission denied` (`User=0:0` keeps s6 as root; the uid is `1000` on blender and `911` on gimp, krita and freecad, whose read-only root stops the image from applying `PUID`, so `abc` stays 911); and `GBM_BACKENDS_PATH=/usr/lib64/gbm` (without it, `DRM_IOCTL_MODE_CREATE_DUMB failed`). **`kicad` and `inkscape` get no option**: their images are Alpine (musl) and the NVIDIA driver does not load there (`dlopen failed` for `libnvidia-encode.so.1`), which linuxserver.io also documents. Zero-copy and how fluid the viewport feels were not measured. **Is GPU encoding worth it on the other desktops (obsidian, libreoffice, vscodium, webtop, rustdesk, joplin, zotero, thunderbird, keepassxc, calibre)?** Measured once on the gimp image (same base), one headless browser connected, 1280x632 H.264 at 60 fps, a window repainting at 30 fps: the container used 43.8% of one core with the software encoder and 26.1% with the option (NVENC at 5%). The gain is about a fifth of a core while something is moving, less on a still document, for `keep-id`, a different owner for the volume and a GPU tied to the app, so no option was added to those.

### webtop

The linuxserver.io build (`version-dce0b051 (and its digest)`), a Selkies desktop like obsidian, libreoffice and calibre: s6 as root, the session as `abc`, `ShmSize=1g`, HTTP Basic with the secret `PASSWORD`. Measured: `DropCapability=ALL` alone fails (`chown: changing ownership of '/app': Operation not permitted`) and the five capabilities of obsidian start it. `ReadOnly=true` is out (`chmod: changing permissions of '/usr/bin/xdg-open': Read-only file system`). The default SELinux label is enough (the GUI process stays up with it; the page's 200 alone proves nothing, as libreoffice and inkscape show). Exercised through `qh` on the real host: 200 to the password and 401 to a wrong one, healthy through systemd and on the tailnet, and the Ubuntu desktop session (Ubuntu 26.04) comes up and answers the page. Streaming the desktop to a real browser (the websocket) was not exercised.

### docusaurus

The current Docusaurus (3.10.2), run the way the version 1 Docker page lays it out (the project has no Docker page for version 3): a `Containerfile` on the pinned `node:20.20.2-bookworm-slim` runs `create-docusaurus` (the classic template in JavaScript) and the container runs `npm start -- --host 0.0.0.0`, the development server with hot reload. `docs`, `blog`, `src`, `static` and `i18n` are mounted from the host and filled from the example on the first start, and `docusaurus.config.js` and `sidebars.js` go in a `config` folder linked into place, with `/site/node_modules` linked to the app's, because the config imports `prism-react-renderer` and failed with `MODULE_NOT_FOUND` from the real path `/site/config`. Folders and not links for `src/`, because the JSX is compiled only under the project's path (a link failed with `SyntaxError: Unexpected token '<'`). It runs with `UserNS=keep-id:uid=1000,gid=1000` (the host user is the `node` user inside, so the person edits the site folders with a normal file manager instead of `podman unshare`) and `DropCapability=ALL`; `ReadOnly=true` was not tried (the dev server writes caches under the project and `/tmp`). The base image has no curl, so the health check is a `node -e` fetch. Measured: healthy, the page and `/docs/intro` answer, editing a document from the host recompiles the site (Rspack logs `compiled successfully` again), and it survives a restart. The edit showing in a browser (the dev page is rendered by the client) and `npm run build` were not exercised.

### wikijs

Version 3 of Wiki.js, a rewrite (Fastify on Node 26, Drizzle on PostgreSQL), with PostgreSQL 18 on a private network. **PostgreSQL is not a choice, and not the SQLite the plan had assumed**: the 2.x line took SQLite, but 3.x documents "Node.js 26+ and PostgreSQL 17+" and declares only `pg` as a driver. It took every flag, tested running with podman and installed through `qh` (the default administrator created on the first start, its login answering `changePassword` with a continuation token, the new password set and the session valid, a wrong password refused with 400, a page created through the API and found by the search, an image uploaded as an asset (stored in the database, so the data folder only holds empty `cache`, `content` and `repo` folders), the `/_live` and `/_ready` routes; and, over the tailnet address, the readiness and a refused login): `ReadOnly=true` with a 128 MB `/tmp` (2.7 MB used), `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the image's own `node`; the engine does the `podman unshare chown` of the data folder), 3 processes at rest. `podman diff` showed nothing written to the image but `/etc/localtime`, so no tmpfs besides `/tmp` was needed. The database settings come from `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASS`, `DB_NAME`, `DB_SCHEMA` and `DB_SSL` (the image's `config.yml` interpolates them), so the password goes straight in as a secret with no wrapper. The route for the probe is `/_live`, the one the project's own Helm chart uses; every other unknown path (`/healthz`, `/api/health`) answers 200 with the application's page, so a probe on one of those would pass whatever the app did. The image's `tini` forwards the stop signal and the app dies on it with exit 15, which systemd read as `failed`: `SuccessExitStatus=15` makes the stop clean. The installed instance starts with the default administrator `admin@example.com` / `12345678`, which the app forces to be changed at the first login.

### outline

Node (Koa) with a React front end, PostgreSQL 18 and Redis 8 on a private network. It took every flag on the app, tested running with podman, with the Dex OIDC provider standing in for a real one, and installed through `qh`: the OIDC sign-in end to end (the redirect to the provider, its login with a static account, the return to the app, which created the workspace and made that user its administrator and landed on the welcome collection), then a document created and found by the search, and an attachment uploaded and written under `uploads/` in the data folder, all with `ReadOnly=true`, a 128 MB `/tmp` (nothing used: `podman diff` shows only `/etc/localtime`), `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1001,gid=1001` (the image's own `nodejs`; the engine does the `podman unshare chown` of the data folder), 6 processes at rest. The app migrates its own database at the start. **It cannot be used without an external sign-in, and that decided how it is tested.** On a new install the e-mail provider does not even appear (`providers: []`, and `auth.email` answers 404): only a sign-in through a provider can create the first workspace. So the sign-in is OIDC, set in the `.env` (`OIDC_CLIENT_ID` and the three addresses), with the client secret as a manual secret, `outline-oidc-client-secret`: the install asks for it and takes a placeholder (`later`) for someone who has no provider yet, to be replaced with `qh outline --secret outline-oidc-client-secret --apply`. Writes made with the session cookie need the `csrfToken` cookie's value in an `x-csrf-token` header (without it `csrf_error`, 403), which a script has to do and a browser does by itself. The image has a shell but no `curl`, and the entrypoint only `exec`s, so `Entrypoint=/bin/sh` rebuilds the command with `DATABASE_URL` made from the password secret, as AFFiNE does. The probe is `/_health` through `node` in the `CMD` form, written with no quotes (the script has no spaces; with quotes Quadlet keeps them as part of the argument and the check passes whatever the app does), and run against a wrong port it fails with exit 1. The licence is the Business Source License 1.1. PostgreSQL and Redis follow the majors of Docmost's compose (18 and 8): Outline's own compose is for development and pins no versions.

### firefly-iii

PHP (Laravel) on nginx and PHP-FPM under s6-overlay (the serversideup base), run as `www-data` (33), with MariaDB and a cron container on a private network, as the project's compose. **By the rule that the default is how the project distributes it, the database is MariaDB** (`mariadb:lts`, here the `11.8` the repository already uses), and **SQLite is an install option**: the app supports `DB_CONNECTION=sqlite`, which keeps one file, `database.sqlite`, in `storage/database`, and drops one container. Both were tested the same way, running with podman and the MariaDB one installed through `qh`: the first registration, a personal access token, an account, a transaction (the balance 100.00 − 12.34 = 87.66), the search finding it, and the cron route; on the tailnet address the forms and links come out on the https name, the session cookies are set and a wrong login goes back to the login with 0 users made. `ReadOnly=true` with `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=33,gid=33` (the image's own; the engine does the `podman unshare chown` of the upload and database folders) needs tmpfs for what the app writes at each start, found with `podman diff`: `/tmp`, `/run` (s6 and `nginx.pid`, with `U=true` so it belongs to the user), `/etc/nginx` (the configuration the entrypoint generates), `/var/cache/nginx`, `/var/log/nginx`, `bootstrap/cache` and `storage`, the last six with `tmpcopyup` to keep the image's own files. The upload and database folders are volumes mounted inside the `storage` tmpfs, which Podman accepts. The OAuth keys are written into `storage` at the start and the app restores them from its database after a recreate, so nothing is lost. The image's stop signal is `SIGQUIT`, which makes `podman stop` wait out the whole timeout and kill it (30 s, 137); the compose's `SIGINT` stops it in 4 s but with exit 111, which systemd reads as `failed`; `StopSignal=SIGTERM` stops it in 3.6 s with exit 0. The `.env` takes `APP_KEY` and `STATIC_CRON_TOKEN` as secrets, both of exactly 32 characters (`rand-alnum 32`: a key of 29 made every page answer 500, `Unsupported cipher or incorrect key length`). The first personal access token needs a Passport client that the app does not create (`Personal access client not found`); `php artisan passport:client --personal` makes it. The probe is `/health`. The cron container runs busybox `crond` (the compose installs `tzdata` at each start; the host's time zone is already set for every container, so that step is dropped) read-only with `/etc/crontabs` on tmpfs and two capabilities, `SETGID` and `SETUID`: without them every job fails with `crond: can't set groups: Operation not permitted`. It was tested firing against the app (a `* * * * *` schedule, the app's log showing the call and the answer), and the unit keeps the project's `0 3 * * *`. It exits 143 on the stop, so `SuccessExitStatus=143`. 19 processes at rest.

### ghostfolio

NestJS with an Angular front end, PostgreSQL 15 and Redis 8 (with a password) on a private network, as the project's compose, which also runs it with `cap_drop: ALL`, `no-new-privileges` and `init: true`. **PostgreSQL is not a choice**: `prisma/schema.prisma` fixes `provider = "postgresql"`, and Redis is part of the stack. The image runs as `node` (1000) and took every flag on the app untouched, tested running with podman and installed through `qh`: the sign-up that returns the security token and makes the first user `ADMIN`, the sign-in with that token, an API refused without one (401) and with a wrong token (403), the default account, a manual activity (10 shares at 25, the investment counted as 250) and the portfolio listing it; on the tailnet address the health route and the sign-up settings answer, and Redis refuses a connection with no password (`NOAUTH`). `ReadOnly=true` with a 128 MB `/tmp` (2.6 MB used), `DropCapability=ALL`, `NoNewPrivileges` and `User=1000:1000` (the image's own; the app has no writable volume, everything is in the database), 5 processes at rest. The image's command runs `prisma migrate deploy`, the seed and then the server, and the connection address needs the password: with a shell in the image, `Entrypoint=/bin/sh` makes `DATABASE_URL` from the password secret and `exec`s the original script, as AFFiNE does. Redis takes its password the same way (`--requirepass "$REDIS_PASSWORD"` from a secret), and its health check passes it through `REDISCLI_AUTH`, so it is not on the command line. The API in this version has changed from the project's older docs: activities are `/api/v1/activities` (not `/order`), a new account is made at sign-up, and `POST /api/v1/account` wants a `platformId`. The stop takes 2 s with exit 0 with or without `init`, so `RunInit=true` only follows the compose. PostgreSQL stays on the major the compose validates (15, `15.20-alpine`), not the newest.

Rechecked against the `docker/docker-compose.yml` of `3.104.0`: the same three containers (the app, `postgres:15-alpine`, `redis:8-alpine`), with the same capabilities dropped; no piece of it is optional, so there is no install option.

### libretranslate

Python (Flask under gunicorn) with the Argos Translate models. The image already runs as its own user (`libretranslate`, uid 1032, gid 65534) and has no `curl`. It took every flag, tested running with podman and installed through `qh`: the models downloaded on the first start (English, Portuguese and Spanish, 693 MB: the packages are 71 to 302 MB each), translations English to Portuguese, Portuguese to English and Spanish to Portuguese, the language detection, the `auto` source, the web page, and a restart that is ready in 4 s with the models on the volume: `ReadOnly=true` with a 64 MB `/tmp` (the boot flag and the workers' scratch space, 4 KB used), `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1032,gid=65534` (the engine does the `podman unshare chown` of the volumes), 10 processes at rest. Two writable places are needed besides `/tmp`: the user's whole home folder (`/home/libretranslate`, where the models go under `.local` and where the app also makes `.config`: mounting only `.local` fails with `Read-only file system: '/home/libretranslate/.config'`) and `/app/db` (the Prometheus metrics files and the API keys database). **The default is how the project distributes it, which is loading every language** (about fifty, around 10 GB), and loading only a few is an install option (`LT_LOAD_ONLY`); the full set was not downloaded here for lack of room, only the mechanism tested with three. The probe is the project's own `scripts/healthcheck.py` in the `CMD` form: it succeeds while `/tmp/booting.flag` exists, so the container reads healthy during the model download, and it fails with exit 1 when the server does not answer (run against a wrong port). The entrypoint is a `bash` script that ends in gunicorn, and as PID 1 it ignores `SIGTERM`: `podman stop` waited out the whole timeout and killed it (30 s, 137, twice). `RunInit=true` makes it stop in 0.4 s, by the signal (exit 143), which systemd reads as `failed`: `SuccessExitStatus=143` makes the stop clean.

### nocodb

A Node server (one 63 MB bundle) with its Vue front end, under `dumb-init`. **By the rule that the default is how the project distributes it**, and since its README shows "Docker with SQLite" first, the default is **SQLite in one container**, with two install modes for the rest of what the project ships: **PostgreSQL** (the README's second way) and **PostgreSQL, Redis and a worker** (the production compose of its auto-upstall, which also runs Traefik and MinIO, left out). All three were tested running with podman, with the same flow: the first sign-up (a `super` user), a base, a table with two columns, two records, a filter (`Age > 29`), 401 without a token; in PostgreSQL mode the app made 195 tables, and in production mode Redis held 111 keys. The default was also installed through `qh` and exercised over the tailnet address (health, the interface, an API refusing without a token and a wrong sign-in answering 400, with no account made). `ReadOnly=true` with a 128 MB `/tmp` (nothing used), `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000`: `podman diff` showed the image writes only `/usr/app/data`, the volume, so nothing else needed a tmpfs; the image's own user is root (which in rootless Podman is the host user), and as 1000 it runs just the same (the engine does the `podman unshare chown` of the data folder). 7 processes at rest, and the data survives restarts (`noco.db`, 4.4 MB). It exits 143 on the stop, by the signal: `SuccessExitStatus=143`. The probe is `/api/v1/health`. **The connection address needs the password**, and the image has a shell, so in the PostgreSQL modes a drop-in sets `Exec=` to make `NC_DB` from the password secret (`pg://db:5432?u=nocodb&p=$NC_DB_PASSWORD&d=nocodb`) and `exec` the image's start script, which keeps the image's own `dumb-init` entry. The worker is the same image with `NC_WORKER_CONTAINER=true` and also answers `/api/v1/health`. **The worker must start after the app**: started together, both tried to create the same tables and the worker died on an insert into `nc_plugins_v2` (exit 1); the project's compose starts it only when the app is healthy, and here `Requires=`/`After=` on the app (which waits for `Notify=healthy`) does the same. That made a dependency the engine did not handle: it makes the main unit `Require` every unit an option switches on, and the worker requires the app, so the two would wait for each other. The engine now puts a unit that requires the app in `Wants=` of it instead (the way the nextcloud cron is tied), checked with the Quadlet generator and `systemd-analyze verify` on the production install: no ordering cycle. The app and the worker share one data folder, so both mount it with `:z`, as rule 16 asks. The variables are the ones the project's compose uses (`NC_SITE_URL`, `NC_REDIS_URL`, `NC_DISABLE_MUX`, `NC_WORKER_CONTAINER`, `NC_AUTH_JWT_SECRET`, here a secret so the tokens survive a recreate); the bundle is obfuscated, so no other name could be confirmed in the code and none is set. PostgreSQL (17, `17.11-alpine`) and Redis (7, `7.4-alpine`) stay on the majors that compose validates.

### penpot

The design tool, as a stack of eight units that **follows the project's own compose** (`docker/images/docker-compose.yaml`, read at the version it ships): the front end (`penpot`, nginx and the web app), the back end (a JVM), the exporter (Node with a headless Chromium that renders PNG, SVG and PDF), the admin console, the MCP server, PostgreSQL 15, Valkey 8.1 and Mailpit. Nothing was added and nothing was left out; the differences are small and deliberate: usage statistics are off (the compose turns them on), `disable-secure-session-cookies` is dropped because the tailnet gives HTTPS, and PostgreSQL is the `alpine` image, as the other apps here. The names are fixed by the project: the front end's nginx reaches `penpot-backend`, `penpot-exporter`, `penpot-admin-console` and `penpot-mcp` by those names, so the containers carry them. The whole stack was tested running with podman before any unit was written: sign-up (two steps, `prepare-register-profile` and then `register-profile`), sign-in, a file, an uploaded PNG that the back end wrote to the assets folder and the front end then served (`/assets/by-id/...`, 200 and the same bytes), a red board added with `update-file` and **exported to PNG by the exporter (200 x 100, the size drawn)**, the admin console and the MCP server answering through the front end (`/admin/`, `/mcp/stream`). Everything ran with `DropCapability=ALL`, `NoNewPrivileges` and `ReadOnly=true`, with no capability added: Chromium starts without its own sandbox the way Playwright launches it, and PostgreSQL initializes a new database as `User=70` with no capability. **What each image writes** (`podman diff`): the front end's entrypoint rewrites `/etc/nginx` and `/var/www/app/js/config.js` and **reads its templates from `/tmp`**, so those three folders are tmpfs with `tmpcopyup` (an empty `/tmp` would hide the templates and the container would not start); `/var/www/app/js` is the whole 118 MB web app, so its tmpfs is 160 MB and is copied into memory at each start (8 MB failed with `tmpcopyup: failed to copy`), the price of `ReadOnly=true` for one file that gets rewritten; the back end needs `/tmp` with `exec` (the JVM unpacks a native library there); the exporter needs `/tmp` and the three folders of its home (`.cache`, `.config`, `.local`) for Chromium; the admin console and the MCP server write nothing; Valkey only needs `/data` as a tmpfs, because it is a cache and a message bus and keeps nothing on disk (and the image has to run as `User=999`, since as root it drops privileges with `setpriv`, which needs `SETUID`); Mailpit keeps its messages in `/tmp`. The assets folder is shared by the front end and the back end, so both mount it with `:z` (rule 16). **Stops**: the back end exits 143 (`SuccessExitStatus=143`); the admin console is a Node process as PID 1 that ignores SIGTERM and was killed after the timeout (137), so it has `RunInit=true` and then exits 143 at once (`SuccessExitStatus=143`); PostgreSQL stops with SIGINT, as the compose says. **Probes**: the back end and the exporter have `curl` and answer `/readyz`; the front end has only `bash`, so it opens a TCP connection to its port with `/dev/tcp`; the admin console and the MCP server have no shell, so the probe is a `node -e` written without quotes (the address is `process.argv[2]`); for the MCP server it is a `fetch`, but **in the admin console `fetch` fails with `ENOTFOUND` even for `127.0.0.1`** (the app replaces it), so there the probe uses `http.get` on `/admin-console/`, the path it must be served under. **The admin console refuses the app's variable file**: `PENPOT_ADMIN_CONSOLE_URI` (which the front end needs, and the compose gives only to it and to the back end) makes it exit with `Admin Console must be served under "/admin-console/"`, so it has its own file, with its own copy of `PENPOT_PUBLIC_URI`; Mailpit's is its own `readyz` command. About 1.7 GB of memory in use for the back end and 1 GB for the exporter, 59 processes each at rest, so those two have `PidsLimit=512`. **Why there are no install options**: the project ships one variant, and its pieces are all required except Mailpit, which only catches the e-mail the app sends and is what the compose points the SMTP at; it stays in because without it password recovery goes nowhere, and a real SMTP server is one variable away.

**Install options.** The project's compose has no profiles, so all eight pieces are the default; two of them are optional by what they do, and the install offers to leave them out. `mail` (`mailpit` by default, or `smtp`): without Mailpit the back end has nowhere to send until the `PENPOT_SMTP_*` variables of its `.env` point at a real server (the back end no longer waits for Mailpit to start). `admin` (`with` by default, or `without`): the front end's entrypoint adds the admin console's route to nginx unless `PENPOT_FLAGS` has `disable-admin-console`, and **nginx refuses to start if that route's host does not exist** (`host not found in upstream "penpot-admin-console"`, found when the first lean install left the front end failing), so leaving the container out sets the flag, which the option's `.env` lines do (`PENPOT_FLAGS` moved from the base `.env` to the two `admin-*` files). Measured through `qh` with both left out: the six remaining containers healthy, the front end answering 200 and the back end's API through it; the MCP server stays, because the flag `enable-mcp` and its route are how the project's compose runs it. As with other options, the `.env` is kept when a service is removed, so switching `admin` on a machine that had the other means editing `PENPOT_FLAGS` by hand.

### librechat

A chat interface in front of many AI providers, as a stack of six units that **follows the project's compose** (`docker-compose.yml`, read at the release it ships): the app (Node), MongoDB 8.0, Meilisearch, a PostgreSQL with pgvector, the RAG API (the `-dev-lite` image, which embeds through a provider instead of on this machine) and the new admin panel (Bun). One difference, forced by rule 9: **the compose runs `librechat-dev:latest`, `librechat-admin-panel:latest` and `librechat-rag-api-dev-lite:latest`, which float**, so the units pin the release image (`ghcr.io/librechat-ai/librechat:v0.8.9`, the same one the registry's `librechat` repository publishes) and the tags of the other two (`1.1.0` and `v0.9.1`). The project moved to the `LibreChat-AI` organization (the old address redirects), and its `releases/latest` redirects to the list instead of to a tag, so the latest release is found from the tags of the package. Not bound to the compose's choices: the database and user of the vector database are `librechat`, not `mydatabase`/`myuser`, and the passwords and keys are secrets instead of `.env` values. The whole stack was tested running with podman: sign-up (the first account is `ADMIN`), sign-in, the conversation list, the search switch (`/api/search/enable` true, Meilisearch indexing the collections), an upload that the app sent to the RAG API (`POST /text` answered 200) and came back as a processed file, and the admin API (`/api/admin/verify` and `/users` answering for the administrator; the panel itself signs in through `admin/login/local`). Embedding was not exercised: it needs a provider key, and **the RAG API refuses to start with no key at all** (`openai.OpenAIError: Missing credentials`), so its variables ship `RAG_OPENAI_API_KEY=user_provided`, the placeholder the project's `.env` gives it, which starts it without being able to embed. **Every container runs with `DropCapability=ALL`, `NoNewPrivileges` and `ReadOnly=true`, with no capability added**, MongoDB, PostgreSQL and Meilisearch as non-root users on their own folders. **What each image writes** (`podman diff`): the app only the volumes the compose mounts (images, uploads, logs, skill, data) plus `~/.npm/_logs` (a tmpfs); the RAG API wrote Python bytecode (`PYTHONDONTWRITEBYTECODE=1` in its variables) and needs `./uploads` to exist and be writable, so it is a tmpfs of 512 MB (without it the container died with `Read-only file system: './uploads/'`), and it runs as `UserNS=keep-id:uid=1000,gid=1000` although the image is root; the admin panel writes nothing; MongoDB a socket in `/tmp`; PostgreSQL its socket in `/run/postgresql`. **A message in the log is not a failure**: the app says `Config file YAML format is invalid: ENOENT ... librechat.yaml` (the file is optional and the compose does not mount one). **`SCHEDULES_SINGLE_PROCESS=true` is needed**: without it the scheduler says it cannot prove it is the only replica and its write routes stay unavailable until a restart; the variables set it. **Stops**: the admin panel and Meilisearch exit 143 (`SuccessExitStatus=143`); the others exit 0. **Probes**: the app and the admin panel have `wget`; Meilisearch has `curl`; the RAG API has only Python (`urllib`); MongoDB has `mongosh` (its ping); PostgreSQL `pg_isready`. **The app rejects a client without a browser User-Agent** (`middleware/uaParser.js`, "Illegal request"), which is why `curl` against its API needs one. About 640 MB for the app, 480 MB for MongoDB (114 processes, so `PidsLimit=512`). The three secrets that must not change after the first start are `librechat-creds-key` and `librechat-creds-iv` (they encrypt the keys people save in the chat) and the JWT pair. **The only install option is the MongoDB** (rule 22): 8.0 is the compose's and the default; 4.4 (`mongo:4.4.30`, unit `librechat-mongodb44`, the same container alias, its own data folder) is for a CPU without AVX, which MongoDB 5 and later refuse. An install made before the option is read from the units on the host as 8.0 (checked in a dry-run update). Measured through systemd on 4.4: sign-up and sign-in through the API, and sign-in again after a restart of the database; no capabilities, read-only. The app logs two `Index build failed ... already exists with different options` errors on 4.4 (two indexes that share a key and differ in their partial filter, which MongoDB 4.4 refuses and later versions accept): sign-in and the conversation list are unaffected, but search on those collections may be. The data of 8.0 and 4.4 are not interchangeable, so the choice is kept after the first install. **No option turns the other pieces off**: the project's compose has no way to run without Meilisearch, the vector database or the RAG API, so they stay.

### invoiceninja

Four units that **follow the project's own compose** (`dockerfiles/debian/docker-compose.yml`, read at the release it ships, the Debian image being the one the project documents): the app (`invoiceninja-debian`: PHP-FPM, two queue workers and the scheduler under supervisord), **nginx** in front of it (the compose uses `nginx:alpine` with the project's vhost; here `1.30.8-alpine-slim`, the one nextcloud uses, with the vhost as the app's `default.conf`, listening on 8080 so it needs no capability), MySQL 8 (`8.4.13`; the compose says `mysql:8`) and Redis. There is no install option: the project ships one variant, and MySQL is its only database. The differences from the project's `.env`: `APP_DEBUG=false` (its file has it on, and with it on an error page shows code and variables) and the passwords and the key are secrets; `TRUSTED_PROXIES=*` and the `debian_docker` filesystem are kept. Tested running with podman and then through `qh` and the tailnet address: the first start migrates the database and seeds the first account from `IN_USER_EMAIL` and `IN_PASSWORD`; the API sign-in (`/api/v1/login`, which needs the `X-Requested-With: XMLHttpRequest` header) returns a token; a client and an invoice were created and **the invoice PDF (made by the image's headless Chrome as `www-data`) came out as a valid one-page PDF**; `/health` answers through nginx; a cold start of the whole stack takes about 45 s. **The app starts as root** (its `init.sh` chowns the volumes and runs `artisan` through `runuser`), so it took `DropCapability=ALL` with six back, each found by taking it out of a working set: `DAC_OVERRIDE` (without it the init cannot replace `public/` and the container dies: `rm: cannot remove '/var/www/html/public/.htaccess': Permission denied`), `CHOWN` (dies the same way on `chown`), `SETUID` and `SETGID` (`runuser`), `FOWNER` (without it the container comes up but the init logs `chmod: changing permissions ... Operation not permitted` for every file in `public/`) and `KILL` (supervisord stops its children, which run as `www-data`: the stop takes 11 s and ends in SIGKILL, exit 137, against 2 s and exit 0 with it). **`ReadOnly=true` costs a copy in memory**: the image carries the whole front end in `/tmp/public` (374 MB) and the init copies it into the `public/` volume and then deletes it, so `/tmp` is a tmpfs with `tmpcopyup` (512 MB, freed when the init removes the copy); `bootstrap/cache` (Laravel's compiled config) and `/var/www/.config` (Chrome's and PsySH's profile) are tmpfs with mode 1777 because `www-data` writes there, and `/run` holds supervisord's pid file. `public/` and `storage/` are shared with nginx (read-only there), so both mount them with `:z` (rule 16). nginx runs as `User=101` with `/var/cache/nginx` and `/run` as tmpfs; it **resolves `invoiceninja-app` when it starts and exits if the name is not there**, which the ordering (`Requires=`/`After=` the healthy app) takes care of, and an app restart restarts it. **Probes**: the app's is the project's own (`cgi-fcgi` against FPM on 9000, `/health`, with `grep -q healthy`, which avoids quoting the JSON in the unit); MySQL's is `mysqladmin ping` with the secret passwords read from its environment (`$$` for systemd); Redis `ping`; nginx `wget` on `/health`, which goes through to the app. About 660 MB for the app and 560 MB for MySQL in use; `PidsLimit=512` for the app (supervisord, FPM children, workers and Chrome).

**No install option** (rule 22), checked against the project's `dockerfiles` compose (`debian/docker-compose.yml`): the same four containers (the app on `invoiceninja-debian`, nginx, MySQL 8 and Redis), with MySQL as the database it starts, so MySQL is the default and the only variant here. Redis is part of the stack (cache, queue and sessions are set to it in the app's `.env`), and the compose offers no piece to leave out.

### kimai

Two units that **follow the project's documentation** (`docker.html` and `docker-compose.html` on kimai.org, read at 2.74.0): the app (`kimai/kimai2`, Apache and PHP in one container, the image the project calls `stable`, here pinned by the release) and MySQL. The compose uses `mysql:8.3`; the unit runs `8.4.13`, the same line's LTS, with `serverVersion=8.4.0` in the connection address (the project's own quick start uses the latest MySQL), and Kimai supports no database but MySQL/MariaDB, so there is no database option. **The install option is the image**: the project's own is the default, and the linuxserver.io build (`image=linuxserver`, its own tag shape `{version}`) can be chosen in the custom install; the choice is kept, since the linuxserver image keeps its files in `/config` and a different layout. Tested running with podman, for both images and then through `qh` and the tailnet address: the first start installs the database and creates the administrator from `ADMINMAIL` and `ADMINPASS`; the web sign-in (form with its CSRF token) lands on the first-run wizard, the dashboard and `/api/version` answer, a second user made with `bin/console kimai:user:create` signs in, and over the tailnet the redirects come out with `https` (`TRUSTED_PROXIES=REMOTE_ADDR` trusts the proxy that is in front) and a request for another host name is refused with 400 (`TRUSTED_HOSTS` is a regular expression, which is why the LAN address has to be added to it). **The official image starts as root** and drops Apache to `www-data`, so it took `DropCapability=ALL` with five back, each found by taking it out of a working set: `SETUID` and `SETGID` (`AH02162: setuid: unable to change to uid: 33`: the container is `Up` and answers nothing), `CHOWN` (`chown: changing ownership of '/opt/kimai/var/cache/...': Operation not permitted`), `DAC_OVERRIDE` (`cp: cannot create regular file '/opt/kimai/config/packages/monolog.yaml': Permission denied` and `/opt/kimai/var/installed: Permission denied`) and `FOWNER` (`sed: preserving permissions for '/usr/local/etc/php/sed...': Operation not permitted`); `KILL` is not needed (Apache stops in 1 s, exit 0) and neither is `NET_BIND_SERVICE` (it listens on 8001). **`ReadOnly=true` needs a tmpfs for what the entrypoint rewrites** (`podman diff`): `/usr/local/etc/php` (it `sed -i`s `memory_limit` into `php.ini`), `/opt/kimai/config/packages` (it copies `monolog.yaml` there) and `/opt/kimai/vendor/symfony/cache/Adapter` (a file it patches), all with `tmpcopyup`, plus `/run` for Apache's pid and `var/cache` and `var/log` (the image declares `/opt/kimai/var` a volume, so without these two the cache and logs would go into an anonymous volume); `var/data` and `var/plugins` are the real volumes. A tmpfs on `/var/log/apache2` is a mistake: Apache then cannot open its error log (the image symlinks it to stderr). **The linuxserver image** (the option) needs what every s6 image does and one more thing: root, `ReadOnly=false`, the capabilities above plus `KILL`, and **`Sysctl=net.ipv4.ip_unprivileged_port_start=0`** because it listens on port 80 (the option's drop-in resets `PublishPort`, the labels, the volumes and the mounts with an empty assignment, which Quadlet accepts, and mounts `/config` instead); its `FOWNER` was found the same way (`chmod: changing permissions of '/config/nginx': Operation not permitted`), and it was tested running with a second administrator made by `console kimai:user:create` (that image does not read `ADMINMAIL`/`ADMINPASS`). The connection address needs the password, so the unit runs the image's `/entrypoint.sh` (`/init` in the linuxserver build) after exporting `DATABASE_URL` from the password secret. Probes: `curl` on `/en/login` (both images have it); MySQL's is `mysqladmin ping` with the secret passwords read from its environment. About 120 MB for the app, 520 MB for MySQL.

### ollama

One unit, the image the project publishes (`ollama/ollama`, the plain run on the CPU being the one it documents first, so **the default is CPU** and **`gpu=nvidia` is the install option**; the ROCm image (AMD) is not offered because it could not be tested here). `ReadOnly=true`, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000`: the image is root and keeps everything in `$HOME/.ollama`, which `HOME=/data` (in its variables) points at the data folder, so `podman diff` showed only `/data` written and no tmpfs besides `/tmp` was needed. Tested running with podman and then through `qh`: a model was pulled (`qwen2.5:0.5b`), answered `/api/chat` and the OpenAI-compatible `/v1/models`, and was deleted afterwards. **The GPU needs the container to be root**: the NVIDIA device files are `root:video 0660` with an ACL for the logged-in user, which only the container's root (the same host user) has, so as uid 1000 the CUDA initialization fails with `no CUDA-capable device is detected` (and `nvidia-smi` with `Insufficient Permissions`) while the container looks healthy and quietly answers on the CPU. The option's drop-in sets `UserNS=` (empty: it drops the base unit's `keep-id`, so the container's root is the host user again), `User=0:0` and `AddDevice=nvidia.com/gpu=all` (CDI, as comfyui does): with it, a GTX 1050 Ti (compute 6.1) loaded the 0.5B model 100% on the GPU, 10 tokens in 0.1 s against 8 in 0.3 s on the CPU, still with `DropCapability=ALL` and a read-only root. **Re-measured on 2026-12-22 with 0.40.25, and the first version of the option was wrong**: with `User=0:0` but `UserNS=keep-id` still in force, the container's root is a sub-uid (the devices show up as `65534`), so CUDA fails the same way (`Failed to initialize NVML: Insufficient Permissions`, `inference compute id=cpu`, `ollama ps` says `100% CPU`, 41.6 tokens/s) and nothing in the health check notices. With the user namespace cleared: `library=CUDA compute=6.1`, `100% GPU`, 116.8 tokens/s for `qwen2.5:0.5b` (2.8× the CPU), VRAM 538 → 1052 MiB (`llama-server` 512 MiB) and 593 MB of RAM; installed through `qh` with `--option gpu=nvidia` the same. That also made the engine learn that an option's drop-in can change the user: the volume is `chown`ed to the user the option sets (here root, so not at all), and the data folder of a first attempt, which the engine had made for 1000, had to be given back to root by hand. **Probe**: the image has no `curl`, so it is `ollama list`, which asks the server. It stops in under a second, exit 0. About 1.4 GB in use with a model loaded. **It clashes with Open WebUI's bundled Ollama** (`openwebui-ollama`, which also calls itself `ollama` on the network and in the tailnet): this one maps host port 11435 so the two do not fight over the port, but only one of them can run at a time under the name `ollama`.

### romm

Two units that **follow the project's compose** (`examples/docker-compose.example.yml`, read at 5.4.1): the app (`rommapp/romm`) and MariaDB (`11.8.9`; the compose says `latest`). Redis is not a unit: the image runs its own Valkey inside (`REDIS_HOST` unset), with `/redis-data` as its volume, as the compose does. The compose's database is MariaDB, so that is the default and there are no install options. Tested running with podman and then through `qh`: the first user is made through `POST /api/users` (the API wants a JSON body and the CSRF cookie `romm_csrftoken` echoed in the `x-csrftoken` header, and the cookie rotates after the login), the sign-in works, a scan (`POST /api/tasks/scan`) found the ROMs in the library, and a ROM downloaded back byte for byte. **It runs with no capability and no root**: everything the image starts (nginx, gunicorn, the `rq` workers, Valkey) ran as an unprivileged user, so `DropCapability=ALL`, `NoNewPrivileges` and `ReadOnly=true` are all it needed, with `/tmp` and `/etc/nginx/conf.d` as tmpfs (the entrypoint writes the nginx site from a template there; `podman diff` showed nothing else). **The tmpfs of `conf.d` has to be writable by that user**: with `tmpfs-mode=0755` (root's) the entrypoint cannot write the file, nginx falls back to the image's own site and fails with `bind() to 0.0.0.0:80 failed (13: Permission denied)`; the default mode `1777` is right. **`UserNS=keep-id` is how the library is readable and writable**: the folder of games is the person's, owned by their uid, and inside the default user namespace the container's uid 1000 is not the host's; with `keep-id` the container runs as the host user, so scans read it, uploads write to it, and the data folders need no `chown` (the unit has no `User=`, so the engine does none). The library is `${ROMM_LIBRARY_DIR}` with `:z` (it may also be shared with ROMarr-style apps), and it must hold a `roms` folder with one folder per platform. The secrets are the session key (`ROMM_AUTH_SECRET_KEY`) and the database password, both read from the environment (the image also reads `*_FILE` variables). The metadata providers (ScreenScraper, RetroAchievements, SteamGridDB, IGDB) need keys of the person's own and are commented in the variables; Hasheous, which needs none, is on as in the compose. **It stops in about 10 s** (exit 0). About 670 MB for the app and 140 MB for MariaDB in use.

### seafile

Three units that **follow the project's CE compose** (`seafile-server.yml` and its `.env` on manual.seafile.com, read at 13.0): the app (`seafile-mc`), MariaDB (`10.11`, the compose's, pinned to `10.11.20`) and Redis (the compose's `redis` with a password and no persistence). The compose also ships Caddy (the TLS proxy, which the tailnet proxy replaces) and SeaDoc (collaborative documents), which is on by default in the project's `.env`; **SeaDoc is left off** (`ENABLE_SEADOC=false`) because its server is reached through `/sdoc-server` and `/socket.io` on the same address, a routing the compose does with Caddy and a single tailnet node cannot do. **The release held is the 13.0 line**, the one the project's documentation (`latest`) points at; 14.0 exists (`14.0-latest`, `14.0.11`) with a slightly different compose (WebDAV and metadata variables) and is not taken until its documentation becomes the default. There is no GitHub release to follow (`haiwen/seafile-server` has the old `v7.1.1-server` as latest), so the tag stays in the unit and the version comes from the registry (`registry:^13.0.N$`). **Tested running with podman, then through `qh` and the tailnet address**: the first start creates the three databases and the administrator (`INIT_SEAFILE_ADMIN_EMAIL`/`PASSWORD`); the token sign-in (`/api2/auth-token/`), a library, an upload through the Go file server and the download back, over `https` with the links of the upload server built from `SEAFILE_SERVER_HOSTNAME`/`PROTOCOL`, and the library deleted afterwards. **The compose supplies defaults the image does not**: without `SEAFILE_MYSQL_DB_CCNET_DB_NAME`, `SEAFILE_MYSQL_DB_SEAFILE_DB_NAME` and `SEAFILE_MYSQL_DB_SEAHUB_DB_NAME` the setup stops at `Incomplete mysql configuration parameters, missing ccnet db name parameter`, so they are in the variables. **`ReadOnly` is not possible**: the image (phusion `my_init` and runit, as root) rewrites about two thousand files under `/opt/seafile` (it links the server directory into `/shared`), `/etc/runit` and `/etc/container_environment` at every start, so the unit keeps a writable root and instead has `DropCapability=ALL` with four back, each found by taking it out of a working set: `CHOWN` (`nginx: [emerg] chown("/var/cache/nginx/client_temp", 33) failed (1: Operation not permitted)`), `DAC_OVERRIDE` (`open() "/var/log/nginx/error.log" failed (13: Permission denied)`), and `SETUID` and `SETGID` (nginx then runs only its master process, the container stays `Up` with no health and answers nothing). `FOWNER`, `KILL`, `DAC_READ_SEARCH` and `SYS_CHROOT` are not needed. **Port 80 inside the container** needs `Sysctl=net.ipv4.ip_unprivileged_port_start=0` and not `NET_BIND_SERVICE`. **It stops in 1 to 2 s with exit 2** (`my_init` ends that way on SIGTERM), so `SuccessExitStatus=2`. The project's own `NON_ROOT=true` mode (a `seafile` user with uid 8000 after a first run as root, needing the data folder to be `a+rwx`) is not used. **The probe** is `/api2/ping/` with `curl` on `127.0.0.1` (the compose's own uses `localhost`). About 500 MB for the app, 150 MB for MariaDB.

### mattermost

Two units that **follow the project's compose** (`mattermost/docker`: `docker-compose.yml` and `env.example`): the app and PostgreSQL 18 (`18.7-alpine`, with the data one level down at `/var/lib/postgresql` as that compose has it). **The image is the one the project's compose uses, `mattermost-enterprise-edition`** (it runs with the open-source features and no license), and **`edition=team` in the custom install runs `mattermost-team-edition` instead** (the pin follows that repository). The version is the last release (12.1.1; the compose's own `env.example` is behind at 11.7.0). The compose publishes a Calls port (8443) that is not used here. **The connection address carries the password and the image has no shell**, so it cannot be built in the unit: `mattermost-db-dsn` is a secret whose recipe composes it from the generated `mattermost-db-password` (the recipe reads that secret with `podman secret inspect`, so the password secret must be made first, and a password changed later has to be changed in the address too). Tested running with podman and then through `qh` and the tailnet: the first user (made through `POST /api/v4/users`), sign-in (token in the header), a team, a post and a file upload all worked; over the tailnet, `ping`, the client config (with `SiteURL` in https) and a wrong sign-in answering 401 (the first account was not made on the real instance, since it would become its administrator). **No root and no capability** (the image runs as uid 2000), but **`ReadOnly` is not used**, as in the compose (`MATTERMOST_CONTAINER_READONLY=false`): with it the server cannot rewrite `client/root.html` (a 400 MB folder, so a tmpfs would copy that much at every start). **`/tmp` has to be large** (1 GB; a tmpfs only uses what it holds): the server unpacks its prepackaged plugins there, and with 256 MB each of them failed with `no space left on device`. **The probe**: the image has no `curl` or shell, so it is `mmctl --local system status`, which needs `MM_SERVICESETTINGS_ENABLELOCALMODE=true` (a socket inside the container). Stops at once, exit 0. About 430 MB.

### odoo

Two units from **the official `odoo` image's documentation** (Docker Hub): the app (`20.0-20261203`, the image's date-stamped build of the 20.0 line, kept in the unit) and PostgreSQL. **The documentation's PostgreSQL 15 does not work with Odoo 20**: the base module fails to load with `function any_value(integer) does not exist` and the log warns `Postgres version is 150020, lower than minimum required 160000`, so the unit runs `17.11-alpine`. **The master password** (the one the database manager asks for) **can only be set in the config file** (`admin_passwd` is a file-only option in Odoo; the image's default is `admin`), so the unit mounts a **secret as `/etc/odoo/odoo.conf`**, composed from the generated `odoo-master-password` by a recipe that reads it with `podman secret inspect` (the image's own settings are kept: `addons_path`, `data_dir`, `http_interface`, plus `proxy_mode = True` for the proxy in front). Checked over the tailnet: a backup request with a wrong master password answers 403 and with the right one gets past the check. Tested running with podman: the base module installed with `odoo -i base` (0 errors), `/web/session/authenticate` signed in, and a contact was created and read back through `call_kw`; creating the database from the web form needs a page token that a script does not have, and was not exercised. **No root, no capability and a read-only root**: the image runs as `odoo` (100) and `podman diff` showed writes only in `/var/lib/odoo`, so only `/tmp` is a tmpfs. The connection is `PGHOST`/`PGUSER`/`PGPASSWORD` (the entrypoint then does not pass the password on the command line). The probe is `/web/health` with the image's `curl`. Stops in 1 s, exit 0. About 100 MB at rest.

### pixelfed

The project's image (`ghcr.io/pixelfed/pixelfed`, FrankenPHP), run as `www-data` in five units as in the official compose: web, Horizon, scheduler, database and Redis. The web one needs `NET_BIND_SERVICE` (the `frankenphp` binary carries the file capability, and without it the exec fails with "Operation not permitted") and refuses `ReadOnly` (`symlink(): Read-only file system` on `storage:link`); Horizon and the scheduler take it. The image has no `healthcheck-frankenphp`, which the compose uses, and answers only to its own domain (404 for any other `Host`), so the probe sends it.

**The database is MariaDB 12.3, not the compose's `mysql:9`:** MySQL 9.7 refuses the `md5` in a generated column of the pulse tables; the project tests MariaDB 12.3 in CI. The connection is still `mysql`: with `mariadb`, the migration that adds `draft` to `statuses.visibility` is skipped and every post fails with "Data truncated for column 'visibility'".

`storage` lives at `/storage` (`LARAVEL_STORAGE_PATH`), seeded from the image at the first start; a second script runs the setup guide's commands once. Measured: a post with a photo, processed by Horizon, and restarts. A personal access token of the user whose id equals the OAuth client's id is refused by the framework (both are 1 on a new install); the panel and the mobile apps do not use it.

### planka

Two units that **follow the project's compose** (`docker-compose.yml`): the app and PostgreSQL 16 (`16.16-alpine`). The one difference is the database password: the compose runs PostgreSQL with `POSTGRES_HOST_AUTH_METHOD=trust` and a `postgres` user with no password, here the user is `planka` with a secret password, and since the image has a shell the unit builds `DATABASE_URL` from it (`Entrypoint=/bin/bash` and `exec ./start.sh`). Tested running with podman and then through `qh` and the tailnet: the first start creates the administrator from `DEFAULT_ADMIN_*`; **the first sign-in answers `E_FORBIDDEN` with a `pendingToken` and `step: accept-terms`** (the API needs the terms signature from `GET /api/terms?type=general&language=en` and `POST /api/access-tokens/accept-terms`; the web interface asks), after which a project, board, list and card were made and a file attached (it landed in `data/private/attachments`). **No root and no capability**: the image runs as `node` (1000), so `DropCapability=ALL` and `ReadOnly=true` were enough, with three tmpfs the app insists on: `/tmp` (it starts a Squid there), `/app/logs` and **`/app/.tmp`** (without it the container exits at once with `PLANKA cannot write to /app/.tmp as uid 1000, gid 1000`). The probe is the image's own `node healthcheck.js` (it has no `curl`). Stops at once, exit 0. About 190 MB.

### umami

Two units that **follow the project's compose** (`docker-compose.yml`): the app (`umami`, which is PostgreSQL-only since v3) and PostgreSQL 15 (`15.20-alpine`). The compose has the database password `umami` in plain text and `TWO_FACTOR_ENCRYPTION_KEY: replace-me...`; here the password, `APP_SECRET` and the two-factor key are secrets, and the unit builds `DATABASE_URL` from the password. The compose's `init: true` is `RunInit=true`. Tested running with podman and then through `qh` and the tailnet: the migrations run at the first start, `admin`/`umami` signs in (`/api/auth/login`), a website was created, a tracking event sent to `/api/send` (it counted 1 page view, 1 visitor) and the website deleted. **No root, no capability and a read-only root**: the image runs as `nextjs` and `podman diff` showed only `/etc/localtime`, so only `/tmp` is a tmpfs. **The default account is `admin` with password `umami`** (fixed by the project, so it cannot be a secret): it has to be changed at the first sign-in. The probe is `/api/heartbeat` with the image's `curl`. It stops in 1 s with exit 143 (Node as PID 1 under the init), so `SuccessExitStatus=143`. About 300 MB for the app.

### wordpress

Two units from **the official `wordpress` image's documentation** (Docker Hub): the Apache variant (`7.1.5-apache`; there is no GitHub release to follow, so the tag is in the unit and the version comes from the registry) and MySQL (`8.4.13`). Tested running with podman and then through `qh` and the tailnet: the installer (language, title, administrator), sign-in, a published post and a media upload through the REST API (cookie and nonce), the front page; over the tailnet the redirect to the installer comes out in `https` (see below) and the installer page is served. **`ReadOnly=true` works**: `podman diff` showed everything is written under `/var/www/html` (the volume), and Apache's pid and lock go to `/run`, a tmpfs. **The image starts as root**, so `DropCapability=ALL` with five back: `SETUID` (without it Apache runs only its master process and the container stays `Up` answering nothing: `AH02162: setuid: unable to change to uid: 33`), `SETGID` (`AH02156`), and, **on a first start with an empty volume**, `CHOWN`, `DAC_OVERRIDE` and `FOWNER` (the entrypoint chowns the folder to `www-data` and unpacks WordPress into it with `tar`: with `SETUID,SETGID` alone `chown: changing ownership of '.'`, with `CHOWN` added `tar: ./index.php: Cannot open: Permission denied`, and with `DAC_OVERRIDE` too `tar: Cannot change mode ... Operation not permitted`); on an already installed volume those three are not needed. **Port 80** is allowed by `Sysctl=net.ipv4.ip_unprivileged_port_start=0`. **Behind the tailnet's HTTPS** WordPress sees plain HTTP and would write `http://` links, so `WORDPRESS_CONFIG_EXTRA` (written into `wp-config.php` at the first start) makes it trust `X-Forwarded-Proto`. It stops in under a second with exit 2, so `SuccessExitStatus=2`. About 80 MB for the app and 490 MB for MySQL. **Why there are no install options**: the documentation's stack is this one; MariaDB would also work, but it is not what it describes.

### esphome

One unit, the image the project publishes (`ghcr.io/esphome/esphome`, the dashboard on 6052), as its Docker guide runs it, with two differences. **No host network**: the project's `docker run` uses `--net=host` so the dashboard can see the devices through mDNS, which cannot be had behind the tailnet proxy (it needs the container's own address on the proxy's network), so devices are checked by **ping** (`ESPHOME_DASHBOARD_USE_PING=true`) and must be reachable by IP (`use_address`). **No sign-in by default**, as the project ships it; the dashboard's own `USERNAME` and `PASSWORD` variables are in the app's variables, commented (tested: with them the dashboard answers 401 to everything but `/`, which is why the probe, a plain `curl` of `/`, still passes). **No root, no capability and a read-only root**: the image supports a non-root user (its entrypoint says so), and `UserNS=keep-id` runs it as the host user, so the YAML files in the `config` folder are the person's own and can be edited from the host; `podman diff` showed writes only in `/config` and `/cache`, and `/tmp` is a tmpfs. **A real build was run under all that**: an ESP8266 (`d1_mini`) configuration compiled to `firmware.bin` (30% of the flash, about 160 objects), first through `podman exec` and again on the installed unit, with the dashboard listing the device; a build peaked at about 33 processes and a few hundred MB, so `PidsLimit=512`. Saving a file through the dashboard's HTTP `/edit` answered 405 (the editor uses its WebSocket), so the test configuration was placed in the folder directly. PlatformIO's packages go to `/cache` (the entrypoint uses it when it exists), so a rebuild does not download the toolchains again. **Flashing by USB from the server** (the `--device` of the project's guide) is not offered: the dashboard's browser installer writes through the person's own USB port, which needs the page served over HTTPS, as the tailnet does. Stops at once, exit 0. About 100 MB at rest.

### homebridge

One unit, the image the project publishes (`homebridge/homebridge`, as the `docker-homebridge` guide runs it), **on the host's network** (`Network=host`), which the guide marks as required for HomeKit: an iPhone finds the bridge by mDNS and then connects to its HAP port, neither of which crosses a bridge network. Two consequences. **It has no address for the tailnet proxy to find**: with the usual labels tsdproxy tried five times to auto-detect a target, registered a node anyway and every request hung until it timed out (60 s measured), so the unit carries no `tsdproxy.*` labels, and the interface is at `http://<host>:8581` on the LAN, or on the tailnet through an entry in tsdproxy's `lists.yaml` pointing at the host's tailscale address (the repository's own `lists.yaml` has it, commented, as it has Cockpit). **The firewall has to let HomeKit in**: the interface is 8581, mDNS is 5353/udp and the HAP bridge listens on a random port (it was 51132 and 51979 in two starts; set `bridge.port` in the configuration to fix it); a host with firewalld that closes them needs them opened. The tag is the image's date (`2026-12-03`, the `docker-homebridge` release), which `qh` pins from the release as it does a version. **The image runs as root with s6-overlay**, so `DropCapability=ALL` with five back, found by taking each out of a working set: `CHOWN` and `DAC_OVERRIDE` (without any capability `chown: changing ownership of '/var/run/dbus': Operation not permitted`, then `npm install` fails and the interface never answers), `SETUID` and `SETGID` (the services drop to their own users), and `KILL`: **without it the stop takes 11 s and ends in SIGKILL (exit 137)**, with it 3 s and exit 0. `FOWNER`, `NET_RAW`, `NET_BIND_SERVICE` and `SYS_CHROOT` are not needed (with all nine the container also worked). **`ReadOnly` is not possible**: `podman diff` showed npm's cache (`/home/homebridge/.npm`, 1700 files), Node's compile cache, s6's `/run` and `/var/lib/homebridge` written, since plugins are installed with `npm` at run time (`hb-service add homebridge-dummy` installed 147 packages in 8 s). Tested running with podman and then through `qh`: the interface (`/api/setup-wizard/create-first-user` makes the first administrator, then `/api/auth/login` returns a token and `/api/status/homebridge` answers `ok`), the bridge starting (`is running on port`) and a plugin installed. **What was not tested is the HomeKit side**: no iPhone was paired, and a multicast query from the host did not show the bridge's mDNS records (this host's Wi-Fi interface may filter them, so it proves nothing either way). **mDNS has a caveat**: by default the image runs its own Avahi (`ENABLE_AVAHI=1`) and this host already has one, so it logs `Detected another IPv4 mDNS stack running on this host. This makes mDNS unreliable`; the guide's alternative, `ENABLE_AVAHI=0` with the host's D-Bus and Avahi sockets mounted, failed here (`Access denied`, then `An unexpected D-Bus error occurred` with SELinux labeling off), so the default is kept and the variable is documented. About 250 MB.

### octoprint

One unit, the image the project publishes (`octoprint/octoprint`, with its `docker-compose.yml`: the image alone, port 80 and the `/octoprint` volume; the printer and the camera are `devices` that the compose has commented out). The tags are the OctoPrint version (`2.0.2`), which `qh` pins from the release. **The image runs as root with s6-overlay and haproxy in front**, so `DropCapability=ALL` with three back, each found by taking it out of a working set: `SETUID` and `SETGID` (haproxy drops to its own user: `[haproxy.main()] Cannot set uid 102` / `Cannot set gid 102`, the container stays `Up` and answers nothing) and `KILL` (without it the stop takes 10 s and ends in SIGKILL, exit 137; with it 4 s and exit 0). `CHOWN`, `DAC_OVERRIDE` and `FOWNER` are not needed, because the data folder belongs to the same host user that the container's root maps to. **`ReadOnly` is not possible**: s6-overlay copies its init scripts into `/var/run/s6` and `chown`s them, and with `/run` and `/var/run` as tmpfs (with or without `tmpcopyup`) it still fails with `s6-chown: fatal: unable to chown /var/run/s6/etc/cont-init.d/...: Read-only file system`; `podman diff` also shows about 160 writes in `/usr/local/lib` (the Python packages). **Port 80** inside the container is allowed by `Sysctl=net.ipv4.ip_unprivileged_port_start=0`. Tested running with podman and then through `qh` and the tailnet: the interface answers 200 and the API 403 without a key (OctoPrint 2.0 always requires access control; a user made with `octoprint user add` still needs the setup wizard, whose access-control step is protected by a CSRF token that a script does not have), and with the global API key (`api.key` in `config.yaml`) the API gave the version, the connection state (`Offline`, no printer), the printer profiles and took a G-code upload and listed it. **No printer and no working camera were available**: this host has no serial device, and its only `/dev/video0` opened fine inside the container (the host user has an ACL on it) but mjpg-streamer answered `video capture not supported`, so the stream was not exercised; both devices stay as the compose has them, to be added by the person (`AddDevice=` in the app's own Quadlet lines, plus `ENABLE_MJPG_STREAMER=true`). A printer on `/dev/ttyACM0` or `/dev/ttyUSB0` also needs the container to belong to the device's group (`dialout`), which the person's own user usually already does. **The health probe** is the interface's `/`, not `/api/version`, since the API answers 403 without a key. About 160 MB at rest.

### code-server

VS Code's server (Node) with its web front end, the whole home folder (`/home/coder`: settings, extensions, projects) as the volume. It took every flag, tested running with podman and installed through `qh` (the password login over the tailnet address, a wrong password answering the login page again and the right one a 302 into the workbench, which then loads at `/?folder=/home/coder`, and the home folder written): `ReadOnly=true` with a 256 MB `/tmp` (the extension host and the IPC sockets), `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the image's own `coder`; the engine does the `podman unshare chown` of the home folder). The entrypoint starts with `fixuid`, which wants to be setuid root and, under `NoNewPrivileges` and no capabilities, prints `fixuid is not running as root` and does nothing: harmless, since the uid is already the one it would set. `PidsLimit=512` rather than 256: the editor runs an extension host, file watchers and one process per terminal and language server (6 at rest). It stops in under a second. The image ships `git` but no Node, Python, compiler or `sudo`; with a read-only root and no capabilities, nothing outside the home folder can be installed.

### comfyui

The `lecode-official/comfyui-docker` image (ComfyUI with PyTorch in a conda environment, on CUDA 12.6), run as its own root, which rootless podman maps to the host user: the start script only creates a user and `sudo`s to it when `USER_ID` is set, and that is left unset, so the files in the volumes are the person's without a `chown`. It took `DropCapability=ALL`, `NoNewPrivileges` and `PidsLimit=256` (10 processes at rest), tested running on the CPU (the start in 15 s, `/system_stats` answering, a workflow sent to `/prompt` that made an image and saved it to `output/`, the database written to `user/`, the ComfyUI Manager answering `/v2/manager/version`). `ReadOnly=true` was refused: the Manager installs custom nodes with `uv` and `pip` into the image's conda environment (`failed to create directory '/root/.cache/uv': Read-only file system (os error 30)`), and that is the point of it. Three things differ from the project's instructions. The image's tag is the one built on CUDA 12.6, not `latest`: `latest` is CUDA 12.8, whose PyTorch 2.9 no longer runs on Pascal (GTX 10xx), and 12.6 covers Pascal to Ada (an RTX 50 needs the 12.8 build). The Manager 4.x is no longer a custom node but a package ComfyUI turns on with `--enable-manager`, and the image ships it as a folder without installing it, so its symlink fails to import (`No such file or directory: '/opt/comfyui/custom_nodes/ComfyUI-Manager/__init__.py'`); `PYTHONPATH=/opt/comfyui-manager` in the `.env` plus `--enable-manager` load it. And ComfyUI, as PID 1, ignores SIGTERM (`podman stop` waited out its timeout and killed it), so the unit stops it with `StopSignal=SIGINT` (stopped in 2 s, exit 0). The probe uses the image's Python: it has no `curl` nor `wget`. The GPU comes through CDI (`AddDevice=nvidia.com/gpu=all`), which needs the NVIDIA Container Toolkit and `nvidia-ctk cdi generate` on the host, and, under SELinux, the `container_use_devices` boolean on: without it the device is in the container but refused (`ls: /dev/nvidia0: Permission denied`). With it the `:Z` volumes and the confinement stay, so no `SecurityLabelDisable`. Tested on a GTX 1050 Ti (Pascal, sm_61): the unit up and healthy with the same hardening, `/system_stats` reporting `cuda:0`, and an fp16 matmul run on it (the cu126 build carries `sm_60`, which sm_61 runs). **Measured through `qh --option gpu=nvidia` (2026-12-22):** `/system_stats` lists `cuda:0 NVIDIA GeForce GTX 1050 Ti`, and a minimal text-to-image workflow (SD 1.5 fp16 checkpoint, 512x512, 10 steps, Euler) ran in 20 s on it, the GPU at 100% and VRAM from 732 to 3202 MiB of 4 GB, with the hardening intact. Nothing in the panel or the engine detects the GPU on the host: with the option on and no toolkit, the unit fails to start.

### convertx

A Bun server on Debian that runs many converters (FFmpeg, ImageMagick, Pandoc with XeLaTeX, LibreOffice, Calibre, Inkscape). It took every flag, tested running with real conversions (an account made and signed in, an upload written to `/app/data/uploads`, then PNG to JPG with ImageMagick, Markdown to PDF with Pandoc and XeLaTeX, text to PDF and to DOCX with LibreOffice): `ReadOnly=true`, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the image's own `convertx`; with `PUID` unset the entrypoint just `exec`s the server, and the engine does the `podman unshare chown` of the data folder). Two tmpfs are needed besides the data volume: `/tmp` (512 MB, where the converters work) and `/home/convertx` (256 MB, `mode=1777`): without the second, LibreOffice stops with `dconf-CRITICAL ... unable to create directory '/home/convertx/.cache/dconf': Read-only file system` and `Fatal Error: The application cannot be started`. The first LibreOffice conversion after a start can still fail once while it makes its profile in that tmpfs; the next one works. Pandoc's refusal of `.txt` (`Unknown input format 'txt'`) is the project's, also in an unhardened container.

### it-tools

Static files served by `nginx:stable-alpine`. It took every flag, tested running (the home page and a deep link, `/base64-string-converter`, answering 200, since the nginx config falls back to `index.html`): `ReadOnly=true` with `/tmp`, `/run` and `/var/cache/nginx` on tmpfs (`mode=1777` on the last two, as the tmpfs comes up owned by root), `DropCapability=ALL` and `User=101` (nginx's own user). It listens on port 80, so `NET_BIND_SERVICE` is the one capability kept; the other three omni-tools needs (`chown`, `setuid`, `setgid`) are only for nginx's start as root. With no capability at all it exits on `bind() to 0.0.0.0:80 failed (13: Permission denied)`. The `user` directive in the image's `nginx.conf` logs a warning, which is harmless once it is not root.

### phase-rs

Two images of the same release. The web client (`phase-web`) is `nginx-unprivileged` serving static files, so it already runs as `nginx` (uid 101) on port 8080: it took `ReadOnly=true` with a 64 MB `/tmp` on tmpfs (nginx's pid and temp paths and the `config.js` its start script renders from `PHASE_MULTIPLAYER_SERVER_URL` all live there) and `DropCapability=ALL`, tested running (the page and the rendered `/config.js` answering). The server (`phase-server`, a static Rust binary on Debian) took the same flags plus `User=999`, tested running (the card data downloaded into the data folder on the first boot, 36,406 cards loaded, `/health` answering `ok`). Its image starts as root and its entrypoint does a `chown` and `gosu` to the `phase` user (uid 999); with `User=999` that `chown` would fail, so the unit sets `Entrypoint=phase-server` to start the binary directly, and the engine does the `podman unshare chown` of the data folder instead. The project's `latest` GitHub release is the desktop shell (`shell-v…`), not the engine, so the version comes from the registry's `v0.N.N` tags, not from a release.

**Install option `multiplayer`**: `with` (the default) runs the multiplayer server next to the web client; `without` runs only the web client, which plays solo and needs the server only for multiplayer. Measured through `qh` both ways: the client alone answered 200 and healthy; with the server the card data was downloaded and both were healthy.

### librespeed

PHP on Apache (Debian), with the results, when kept, in SQLite. It took `DropCapability=ALL` with three capabilities back, tested running (the page, a 1 MB chunk of `backend/garbage.php` and `backend/getIP.php` answering 200): `CHOWN` (the entrypoint does a `chown -R www-data` of the web root and of `/database`), and `SETUID` and `SETGID` (Apache starts as root and drops to `www-data`; without them it logs `setgid: unable to set group id to Group 33` and serves nothing). `ReadOnly=true` was refused: at each start the entrypoint empties `/var/www/html`, copies the app into it and edits `/etc/apache2` with `sed -i` (`cp: cannot create regular file '/var/www/html/speedtest.js': Read-only file system`), and a tmpfs over `/etc/apache2` would hide its config. `User=` is ruled out by the same `chown`, `rm` and `sed` as root. The version comes from the GitHub release (`v6.3.1`); the image's tag drops the `v`.

### privatebin

PHP-FPM behind nginx on Alpine, with the pastes as plain files (the `Filesystem` store, no database). The image documents read-only support, and it took every flag, tested running with a real paste (the home page answering 200, a paste created through the API with status 0 and the salt and traffic-limiter files written to `/srv/data`): `ReadOnly=true`, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=65534,gid=65534` (`nobody`, the owner the data folder must have; the engine does the `podman unshare chown`), with `/tmp` and `/run` on tmpfs at `mode=1777`. The image's own docs run `/tmp` with `noexec`; the unit leaves that out, as the tmpfs mode is all the image needs here. The probe is `wget --spider`: the image has no `curl`. The version comes from the GitHub release (`2.1.1`), which is also the image's tag.

### manavault

One Rust binary on Debian slim, with SQLite. It took every flag, tested running (the catalog sync writing to `/data`, the image's own `manavault-healthcheck` answering, the login redirect and an anonymous GraphQL call refused with 401, `manavault backup` writing its zip): `ReadOnly=true` with a 64 MB `/tmp` on tmpfs, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=999,gid=999` (the image's own `app`; its entrypoint only changes ownership when started as root, and the engine does the `podman unshare chown` of the data folder). The entrypoint is replaced by a shell that makes the password hash from the `manavault-password` secret at each start and then `exec`s the server, so there is no second secret to keep in step; `unset` drops the plain password from the server's environment.

### opentodo

One Go binary in a distroless image, with SQLite. It took every flag, tested running (the server up, `/healthz` and the image's own `/opentodo healthcheck` answering, the database files written to `/data`): `ReadOnly=true` with a 32 MB `/tmp` on tmpfs, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=65532,gid=65532` (the image's own `nonroot`; the engine does the `podman unshare chown` of the data folder). The image has no shell, so the health check is the `CMD` form of its own `healthcheck` subcommand.

### phase

Seven pieces, tested together on one network with the hardening applied (the web app up and answering `/login`, `/service/health/` answering through the proxy, the worker pool started, the migrations applied by the API on its first start, all with `ReadOnly=true`, a 64 MB `/tmp` and `DropCapability=ALL`). `User=` is left to the images where they already drop root (`phase-backend` and `phase-frontend` run as their own `app`); the proxy (`nginx:alpine-slim`, `UserNS=keep-id:uid=101,gid=101` listening on 8080, with `/run` and `/var/cache/nginx` on tmpfs `mode=1777`), PostgreSQL (`User=70`) and Redis (`User=999`) take a fixed uid. Two differences from the project's compose: its nginx terminates TLS with a self-signed certificate, here it is plain HTTP behind tsdproxy; and the `migrations` one-shot is dropped, because the API applies them itself when `EXTERNAL_MIGRATION` is not set, which keeps one unit fewer (the worker waits for the API to be healthy). The worker runs `python manage.py rqworker default`, which in this image starts the default, scheduled-jobs, maintenance and log-streams queues by itself; naming more queues is refused (`unrecognized arguments`). The proxy's health probe uses `wget`: the image has no `curl`. Redis keeps nothing on disk (`--save "" --appendonly no`): it holds only the job queues.

**No install option.** The project's compose (`phasehq/console`: `nginx`, `frontend`, a one-shot `migrations`, `backend`, `worker`, `postgres`, `redis`) has these same pieces and none behind a profile; the migration runs in the back end's start here, so nothing is left to leave out.

### pkvault

Read-only root, four capabilities (`chown`, `dac_override`, `setgid`, `setuid`),
no `User=`. Tested by exercising the app — a save uploaded, a backup taken, a
Pokémon moved from a save into storage and the save written back.

The image runs supervisord as root, with nginx on 3000 in front of the .NET
backend on 5000. That is what bounds it: nginx, as root, writes into a folder
owned by the `nginx` user, which takes those four capabilities, and
`supervisord.conf` declares `user=root`, which refuses any other user. The
details are in [the refusals](./hardening.md#refusals-on-record).

Two things in the unit follow from that:

- `Tmpfs=/var/lib/nginx/tmp` carries `mode=1777`: nginx spools every upload
  over 16 KB there, and without it uploading a save answered 500.
- `HealthCmd` asks the API, not just the page: with nginx dead, supervisord
  kept the container `Up`, and `/api/settings` only answers when nginx and the
  backend both do.

### postiz

Everything but the Temporal container is read-only, with no capabilities, and every
one runs as a user other than root. Tested by exercising the app: sign-up, login,
a 9 MB image upload through the nginx buffer, a post scheduled on a channel and
run by the Temporal worker, on a fresh database and on one already in use.

- **Postiz runs as `www-data` (`UserNS=keep-id:uid=33,gid=33`)**, which needs no capability at all.
  As root it needs four (`CHOWN`, `DAC_OVERRIDE`, `SETGID`, `SETUID`) just for
  nginx to start.
- **`HOME` points at a tmpfs**, `/home/postiz`, which holds pm2's files and the
  pnpm cache. The image's own `/root` is `0700`.
- **`PidsLimit=512`.** 197 at rest, a peak of 202: the repository's 256 is too
  tight for this one.
- **Temporal is not read-only.** It renders its configuration into
  `/etc/temporal/config` on every start.

**Sometimes the page does not load after a start.** The backend can come up without ever opening
port 3000, with nothing in any log: the nginx answers `502`, the container stays
`starting`, and `pm2 list` shows `backend online`. Measured in the installed unit: 1 start
in 4 (and 2 in 9 in the lab with the cache on a volume). Without help, systemd gives up
at `TimeoutStartSec` (7 minutes) and starts it again; to skip the wait:

```bash
podman exec postiz pm2 restart backend      # opens :3000 in about 13 seconds
```

The cause is not found: the process is idle, with its Redis and Temporal connections open.

Every refusal, with its error, is in
[the refusals](./hardening.md#refusals-on-record). One of them is easy to
undo by accident: the pnpm cache must stay a tmpfs. Measured with it as a volume,
the backend never opened port 3000 in 2 of 9 starts, with nothing in any log.

**No install option.** The project's compose runs the app, PostgreSQL, Valkey and a Temporal with its own PostgreSQL (plus Elasticsearch, its admin tools and UI, and Spotlight for development); the app needs the Temporal for its workflows (`TEMPORAL_ADDRESS`), so it is not optional. The pieces this repository leaves out of the compose are the ones that are only for operating Temporal or developing.

### proxmox

`PodmanArgs=--privileged` stays (`# check: ignore hardening` in the unit): upstream's entrypoint refuses to start without it,
by design, because Proxmox runs systemd as PID 1 and manages bridges, storage and KVM from inside; and
`NoNewPrivileges` contradicts what `--privileged` exists to grant. The health check uses `curl -k`: Proxmox serves its own
self-signed certificate, and plain `http` answers `301`, which does not prove the interface is up.

### recyclarr

A .NET server (v9, `ghcr.io/recyclarr/recyclarr`, exact tags such as `9.0.0` exist; there is no `latest`) that syncs the TRaSH Guides profiles to Sonarr and Radarr on its own schedule (daily at midnight, `settings.yml` can change it). Measured
(2026-12-10, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M`, `UserNS=keep-id:uid=1000,gid=1000` (the image's own default) and `NoNewPrivileges` all accepted; the server starts, `/livez` on 7983 answers
`Healthy` from inside (the unit's probe, with the image's `wget`), and `/config` receives `logs`, `state` and `resources`. It refuses to start without `RECYCLARR_API_KEY` of at least 32 characters, which is a secret of its own (`rand-hex 32`), not a Sonarr or Radarr key.
**Exercised against the real apps (2026-12-10, Sonarr and Radarr installed here):** `recyclarr sync` ended `Succeeded` for both with `quality_definition` (14 changes each) under the hardened unit; instance names must be unique across `radarr:` and `sonarr:` (`Duplicate instance: main` otherwise, and the old config stays in use), which the notes now say. The config is re-read after about a minute. The v9 image runs a server, not the cron job of older ones (`CRON_SCHEDULE` and `RECYCLARR_CREATE_CONFIG` are gone), and creates no config: the user writes `recyclarr.yml`, which the notes show.
No port is published (the API on 7982 is for scripts); it joins the network of the arr apps to reach them by name.

### configarr

A Node 26 CLI (`ghcr.io/raydak-labs/configarr`, exact tags such as `1.42.0`; release `v1.42.0`) that applies the TRaSH Guides profiles to the arr apps and **exits when it finishes**: it has no scheduler. A unit that exits would break `Restart=always` and the health block, so the unit runs `dumb-init sh -c 'while :; do ... node index.js; sleep 86400; done'` (the image's own `CMD` is `dumb-init node index.js`): a run at start, then one a day, and while `config.yml` does not exist it looks again every minute. The probe is a heartbeat file in `/tmp` (touched before and after each run, healthy while younger than 25 h), so a run that hangs for a day is killed and restarted. Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` all work: it cloned the TRaSH Guides and the Recyclarr templates into `/app/repos` (a volume, so a restart does not clone again), read `config.yml` and `secrets.yml`, and ended with the expected failure for an address that did not answer. Not exercised against a live Sonarr or Radarr here (Recyclarr was). No port is published; it joins the network of the arr apps.

### cleanuparr

A .NET app (`ghcr.io/cleanuparr/cleanuparr`, exact tags such as `2.11.3`; port 11011, `/health`; SQLite in `/config`, PostgreSQL is optional upstream and not offered here). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` all work (the `PUID`/`PGID` of the image are not needed), the databases, keys and logs land in `/config`, `/health` answers 200 from inside with the image's `curl`, ~170 MB at rest. Its own account is created in the page on first access. The media folder is mounted at `/data` (`:z`, shared with the arr apps) for the "unlinked downloads" rules.

### tdarr

`ghcr.io/haveagitgat/tdarr` (server and one built-in node; 3.1 GB; the repository is `HaveAGitGat/Tdarr`, release tags like `3.13.00` are the image tags). Measured (2026-12-18, the image by hand with the flags the unit has): under s6-overlay as root (which is the host user in rootless) it needs `CHOWN`, `SETUID` and `SETGID`; without `SETUID`/`SETGID` the supervisor fails with `s6-applyuidgid: unable to set supplementary group list`, without `CHOWN` with `s6-chown: unable to chown /run`. `ReadOnly=true` is refused: the server ends with `Tdarr_Server_Rust failed: Permission denied (os error 13)` at the config path. The non-root mode the project documents (`user: 1000:1000`) needs `/run` owned by that uid through a `tmpfs` with `uid=`, which Podman refuses (`unknown mount option "uid=1000"`); so `PUID=0`/`PGID=0` (the host user, as in the arr apps). The web UI answered 200, the built-in node passed its scanner tests, `ffmpeg` encoded a 1080p test pattern with x264. Peak 81 processes with the encoder running, so `PidsLimit=1024` (workers multiply it); ~460 MB at rest. Authentication is on by default and the first account is created in the page. CPU only: hardware transcoding needs `/dev/dri` or an NVIDIA device and is not set up. The server port 8266 (for external nodes) is not published. **The GPU is an install option** (`gpu`, rule 22): `cpu` (the default) or `nvidia` (`requires` `nvidia-gpu`), whose drop-in only adds the CDI device; the hardening stays, and you choose an NVENC plugin in your flow. Measured on a GTX 1050 Ti (2026-12-22), installed with `--option gpu=nvidia`: the node's own startup tests reported `h264_nvenc` and `hevc_nvenc` working (`av1_nvenc` enabled but not working: Pascal has no AV1 encoder), and `ffmpeg -c:v h264_nvenc` inside the container ran with the encoder at 100%. A library scan and a flow were not run.

### whoami

A static Go binary (`docker.io/traefik/whoami`, exact tags `v1.12.0`). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` and `UserNS=keep-id:uid=1000,gid=1000` all work. It listens on port 80 by default, which needs `NET_BIND_SERVICE`; `WHOAMI_PORT_NUMBER=8080` avoids the capability. The image has no shell and `--healthcheck` is not a flag (`flag provided but not defined`), so the unit has no `HealthCmd` (`# check: ignore health`) and `ExecStartPost` asks the published port from the host, as unpackerr does.

### jotty

A Next.js app (`ghcr.io/fccview/jotty`, exact tags such as `1.32.0`; port 3000, `/api/health`). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` all work with `/app/data`, `/app/config` and `/app/.next/cache` as volumes; ~210 MB at rest. The first account is created at `/auth/setup`.

### thelounge

A Node IRC client (`ghcr.io/thelounge/thelounge`, exact tags such as `4.5.2`; port 9000, home `/var/opt/thelounge`). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` (the image's own `node` user is 1000) all work, and `thelounge add <name>` works under them, which is what the panel button runs. It starts with no users (private mode).

### opengist

A Go app (`ghcr.io/thomiceli/opengist`, exact tags such as `1.16.0`; port 6157, `/healthcheck`; SQLite in `/opengist`; PostgreSQL and MySQL are optional upstream and not offered here). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` work (`User=` is not needed: with the keep-id the entrypoint already runs as 1000); ~30 MB at rest. With an IP address in `OG_EXTERNAL_URL` the passkey (WebAuthn) setup logs `field 'RPID' is not a valid domain`; with the tailnet name it is valid. The SSH server inside listens on 2222 without privileges; the port is not published.

### semaphore

A Go app (`docker.io/semaphoreui/semaphore`, exact tags `v2.20.26`, the `-ansible` and `-powershell` variants are not used; port 3000, `/api/ping`). The project's own `docker run` uses SQLite, which is the default here (MySQL and PostgreSQL exist upstream, not offered). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=256M` (the runs are checked out and executed there) and `UserNS=keep-id:uid=1001,gid=1001` work. `SEMAPHORE_DB_DIALECT=bolt`, which older docs show, is gone: `Unknown database dialect: bolt`. The admin password and the key that encrypts stored keys go in as files (`SEMAPHORE_ADMIN_PASSWORD_FILE`, `SEMAPHORE_ACCESS_KEY_ENCRYPTION_FILE`), which the image reads, so they are `Secret=` mounts and not environment. `PidsLimit=512`: runs start child processes.

### stash

A Go app (`docker.io/stashapp/stash`, exact tags such as `v0.32.1`; port 9999, `/healthz`). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL` and `ReadOnly=true` with `Tmpfs=/tmp:size=256M` work running as the image's root (the host user in rootless; the config lives in `/root/.stash`), so there is no `User=`/`UserNS`. The data folders (`metadata`, `cache`, `generated`, `blobs`) are separate volumes under `volumes/stash`; the media folder is `:z` at `/data`. It asks GitHub for the latest version on start (`already the latest released` in the log). `PidsLimit=512`: scanning and preview generation run many ffmpeg processes. Not exercised: scraping and the scan of a real library.

### readeck

A Go app (`codeberg.org/readeck/readeck`, exact tags such as `0.23.6`; the project publishes on Codeberg, which the update check does not read: the version is pinned in `Image=`; port 8000, `/api/info`; SQLite in `/readeck`, PostgreSQL optional upstream and not offered). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` all work; the image carries `wget` for the probe.

### anything-llm

A Node app (`docker.io/mintplexlabs/anythingllm`, exact tags such as `1.21.0`; 3.6 GB; port 3001, `/api/ping`; the repository is `Mintplex-Labs/anything-llm`, so the unit declares the upstream). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL` and `UserNS=keep-id:uid=1000,gid=1000` work, with a fresh storage folder (no `.env` file needed). `ReadOnly=true` is refused: `EROFS: read-only file system, open '/app/server/.env'`. The project's command adds `--cap-add SYS_ADMIN` for the headless browser that collects web pages; it is not granted here and the collector for web pages was not exercised (documents, chat and the built-in LanceDB were). ~220 MB at rest, 25 processes.

### lunalytics

A Node app (`docker.io/ksjaay/lunalytics`, exact tags such as `0.10.24`; the Docker Hub number can run ahead of the GitHub release; port 2308, `/`). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` work once `/app/logs` is a volume (without it: `EROFS: read-only file system, mkdir '/app/logs/'`); the settings file and the SQLite database live in `/app/data`. The first account is created at `/setup`. ~95 MB at rest.

### papra

A Node app (`ghcr.io/papra-hq/papra`, the `-rootless` build: tags `26.7.1-rootless`; the GitHub releases are named `@papra/app@26.7.1`, which the update check cannot read, so the version is pinned in `Image=`; port 1221, `/api/ping`; SQLite and the documents in `/app/app-data`). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` (the image's own user is 1000) work. The image has neither `curl` nor `wget`, so the probe is a `node -e fetch(...)` one-liner. `AUTH_SECRET` is a `Secret=` (a 32-byte hex value).

### pingvin-share-x

A Next.js and Nest app, the maintained fork of Pingvin Share (`ghcr.io/smp46/pingvin-share-x`, exact tags `v2.3.0`; port 3000, `/api/health`; SQLite and the uploads in `/opt/app/backend/data`). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` work; the entrypoint seeds the empty `images` volume with the logos and icons on the first start. The embedded Caddy logs `mkdir /opt/app/.local: read-only file system` (it only skips its certificate housekeeping, which this setup does not use). ~280 MB at rest.

### bitmagnet

A Go app (`ghcr.io/bitmagnet-io/bitmagnet`, exact tags `v0.10.0`; port 3333 for the web and the Torznab API, `/status`; the DHT port 3334 TCP and UDP is published). The default install is the project's compose: bitmagnet and PostgreSQL 16 (`bitmagnet-postgres`), run with the crawler (`--keys=http_server --keys=queue_server --keys=dht_crawler`); the project's example for a VPN (gluetun with `network_mode`) is not the default. Measured (2026-12-18, the images by hand with the flags the units have): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M`, running as the image's root (the host user in rootless; the config is in `/root/.config/bitmagnet`), applied the 19 migrations and started the three workers; `/status` reports `dht`, `postgres` and `tmdb` up. ~90 MB at rest. Without a `TMDB_API_KEY` it uses the project's shared key (one request per second).

### bitmagnet-postgres

PostgreSQL 16 (`postgres:16.16-alpine`, the project's compose uses 16). Measured (2026-12-18): `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `/var/run/postgresql`, `DropCapability=ALL`, `User=999`, with `ShmSize=1g` as the project's compose asks (the crawler writes in bursts); ~110 MB at rest before any crawling.

### jupyterlab

`quay.io/jupyter/minimal-notebook` (1.8 GB; the project publishes no GitHub releases, so the tag `lab-4.6.7` is pinned in `Image=`; port 8888, the token in `JUPYTER_TOKEN`). Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=256M` and `UserNS=keep-id:uid=1000,gid=100` (the image's user is `jovyan` 1000, group `users` 100) work when `/home/jovyan` is a volume (kernels and settings are written there); a kernel started through the API. `/api/status` answers 403 without the token, so the probe accepts 200 or 403 (the server is up). ~130 MB at rest.

### influxdb

InfluxDB 3 Core (`docker.io/library/influxdb`, tags `3.12.3-core`; the release is `v3.12.3`, so the unit declares the upstream and the tag format `{version}-core`; port 8181). No web interface. Measured (2026-12-18, the image by hand with the flags the unit has): `DropCapability=ALL` and `UserNS=keep-id:uid=1500,gid=1500` work; `ReadOnly=true` is refused: `Serve command failed: Python environment initialization failed: Package manager not available: pip package manager is not available` (the processing engine builds a Python environment in the home). The admin token is given as an offline file (`INFLUXDB3_ADMIN_TOKEN_FILE`, JSON with `token` and `name`), generated by the install from a random `apiv3_` value and mounted as a `Secret=`; the server accepted a token it did not generate. `INFLUXDB3_DISABLE_AUTHZ=health,ping` lets the probe call `/health` (it answers 401 otherwise). A write in line protocol and an SQL query through the API worked. ~90 MB at rest.

### healthchecks

A Django app (`docker.io/healthchecks/healthchecks`, release tags `v5.1`, so `image` is `v{version}`; port 8000). Measured (2026-12-19, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=999,gid=999` all work with `/data` as the only volume (the SQLite database, `DB=sqlite`); the web answered 200. Without the keep-id (a volume made by the host user) the database cannot be opened: `unable to open database file`. The project's compose has PostgreSQL as an option, not the default of the image; SQLite is what its Docker documentation shows for a single instance. Sign-up is closed (`REGISTRATION_OPEN=False`); the first account is made with `manage.py createsuperuser`, which the panel runs from a button.

### lychee

A Laravel app on FrankenPHP (`docker.io/lycheeorg/lychee`, tags `v7.13.2`; port 8000). The project's default is MariaDB or PostgreSQL; this install uses the SQLite the image also supports, one file, because the project's own compose lists it for a small install. Measured (2026-12-19, the image by hand with the flags the unit has): `DropCapability=ALL` needs `CHOWN`, `SETUID`, `SETGID` (the entrypoint makes `www-data` the user the keep-id maps and drops to it), `DAC_OVERRIDE` and `FOWNER` (without them `usermod: cannot lock /etc/passwd`) and `NET_BIND_SERVICE` (without it the FrankenPHP binary, which carries a file capability, fails with `exec: /usr/local/bin/frankenphp: Operation not permitted`). `ReadOnly=true` is refused: with `/app/storage` as a volume the image's skeleton (`framework/`, `debugbar/`) is hidden and the entrypoint's `chown` fails with `No such file or directory`, and with tmpfs for those paths it still fails with `Read-only file system` on `/app/storage/bootstrap`. SQLite has to exist before the app starts (`Database file at path [...] does not exist`), so the unit runs `touch` on it before each start. The first access runs the installer; the first start applies the migrations and takes about a minute and a half.

### hedgedoc

A Node app (`quay.io/hedgedoc/hedgedoc`, tags `1.12.3`; the release is on GitHub, the registry is Quay, so `upstream` is declared; port 3000, `/status`). The default install is the project's compose: HedgeDoc and PostgreSQL 18; SQLite is the option (one container fewer, the database a single file; the project keeps it for tests and small setups), set by `CMD_DB_URL`. Measured (2026-12-19, the images by hand with the flags the units have): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=10000,gid=10000` work with both databases (volumes `/data` for SQLite and `/hedgedoc/public/uploads`); a user registered, logged in and made a note. The password comes from the generated secret, as `CMD_DB_PASSWORD`, not inside a connection URL.

### hedgedoc-postgres

PostgreSQL 18 (`postgres:18.6-alpine`, what the project's compose uses). Measured (2026-12-19): `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `Tmpfs=/var/run/postgresql:size=16M`, `DropCapability=ALL` and `User=70` (the alpine image's postgres) work. PostgreSQL 18 changed where the data lives: the volume goes at `/var/lib/postgresql`, not `/var/lib/postgresql/data`, and the image makes the `18/docker` folder inside it. `--data-checksums` is set at the first start only.

### znc

An IRC bouncer (`docker.io/library/znc`, the official image, tag `1.10.3` pinned in `Image=` since ZNC publishes only tags on GitHub; web admin and IRC on the one port 6501). Measured (2026-12-19, through the Quadlet generator's command line with a real secret): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=100,gid=101` (the image's `znc` user) work with `/znc-data` as the only volume. The image makes no config by itself (`znc --foreground` without one does not start), so the unit's `Exec` runs `znc --makeconf` once, with the answers fed in (port, no TLS, the `admin` user, the password from the secret `znc-admin-password` mounted at its default path, no network), and then starts ZNC; the web login with that password gave the settings page. The volume has to belong to the host user (with `keep-id` a `podman unshare chown` makes the app fail to write). The listening port is plain: ZNC could do TLS itself, but the tailnet is the encryption.

### resilio-sync

Resilio Sync (`docker.io/resilio/sync`, official image, closed-source, tag `2.8.1` pinned in `Image=`, no GitHub release to follow; web UI 8888, sync port 55555 TCP and UDP). Measured (2026-12-19): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` work with `/mnt/sync` (config) and `/mnt/mounted_folders` as volumes; the web UI answered 200 and the config file the image writes is `/mnt/sync/sync.conf`. The image has no `curl`, `wget` or `nc`, so the health check reads `/proc/net/tcp` for a listener on 8888 (hex `22B8`). The program phones home with anonymous usage events at start; the generated config has no switch for it.

### openssh-server

The linuxserver.io build (`lscr.io/linuxserver/openssh-server`, release tags `10.3_p1-r2-ls247`; the project publishes no image). Measured (2026-12-19, ssh from the host with a key): `DropCapability=ALL` needs `CHOWN`, `SETUID`, `SETGID` (s6-overlay) and `SYS_CHROOT` (sshd's privilege separation; without it every connection ends in `chroot("/var/empty"): Operation not permitted [preauth]` and `Connection reset by peer`). `PUID=0`/`PGID=0` is the host user in rootless, as in the other linuxserver apps. `ReadOnly=true` is refused: `usermod: /etc/passwd.87: Read-only file system`. Password sign-in and `sudo` are off by default; the public key comes from `PUBLIC_KEY`. The image's own sshd listens on 2222, published on the host as 2222 (the host's own SSH keeps 22).

### zerotier

A ZeroTier node (`docker.io/zyclonite/zerotier`, tags `1.16.2`; the official `zerotier/zerotier` image stopped at 1.14.2 in November 2024, the project's release is 1.16.2). Measured (2026-12-19, the image by hand and then through the Quadlet generator's command line): `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `Tmpfs=/run:size=16M`, `DropCapability=ALL` with only `NET_ADMIN` and `/dev/net/tun` work as root (the host user in rootless); the node came `ONLINE`, joined a network from the empty `networks.d/<id>.conf` file the unit's `Exec` makes for each ID in `ZT_NETWORKS`, and created its `zt…` interface. The interface exists only in the container's network namespace: peers reach the container, not the host or the other apps (nothing routes into the host in rootless). Health is `zerotier-cli info` reporting `ONLINE`. The identity (`identity.secret`) and the node's token are in the volume. Port 9993/udp is published for direct peer connections; without it the node still works through ZeroTier's relays.

### nginx-proxy-manager

nginx with a Node admin API and certbot (`docker.io/jc21/nginx-proxy-manager`, tags `2.17.1`; the repository is `NginxProxyManager/nginx-proxy-manager`, so `upstream` is declared; admin on 81, `/api/`). Measured (2026-12-19, the image by hand and through the Quadlet generator's command line): `DropCapability=ALL` needs `CHOWN`, `SETUID`, `SETGID` (s6-overlay and the nginx workers) and `NET_BIND_SERVICE` (without it `nginx: [emerg] bind() to 0.0.0.0:80 failed (13: Permission denied)`, even though the container's own port 80 is free); `DAC_OVERRIDE` and `FOWNER` are not needed. `ReadOnly=true` is refused: `cannot create /etc/s6-overlay/s6-rc.d/user/type: Read-only file system`. Runs as root (`PUID=0`, the host user in rootless). SQLite, the project's default. The admin answered 200 and the proxy port served its default page. The host cannot bind 80/443 as a user (the lowest is 1024), so the unit publishes 8316 and 8317; those two are for forwarding from the router.

### zoraxy

A Go reverse proxy (`docker.io/zoraxydocker/zoraxy`, tag `v3.3.5` pinned in `Image=`: the newest GitHub release is `v3.3.6-rc1`, a candidate). Measured (2026-12-19, the image by hand and through the Quadlet generator's command line): `DropCapability=ALL` with only `NET_BIND_SERVICE`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `Tmpfs=/etc/ssl/certs:size=16M` work. The entrypoint runs `update-ca-certificates` as root, which writes `/etc/ssl/certs` (without the tmpfs: `Failed to open temporary file /etc/ssl/certs/bundleXXXXXX`); it regenerates the bundle at each start. The admin port defaults to 8000 in the image (`PORT`), not the 8564 of the project's binary. `DOCKER=false` (there is no socket) and `MDNS=false`. The admin page answered with the redirect to its first-account page. Same 80/443 limit as the other proxy: the unit publishes 8319 and 8320.

### yggdrasil

A Go mesh-network node (`yggdrasil-network/yggdrasil-go`, tag `0.5.15`). The project publishes no current image (`yggdrasilnetwork/yggdrasil-go` on Docker Hub is from 2021, and its own `contrib/docker/Dockerfile` notes that running unprivileged does not work), so the unit builds one (`yggdrasil.build`, `Containerfile`: `go install` of the tagged version in `golang:1.26-alpine`, then Alpine with `jq`; about a minute and a half). Measured (2026-12-19, the built image by hand and through the Quadlet generator's command line): `ReadOnly=true` with `Tmpfs=/tmp:size=16M`, `DropCapability=ALL` with only `NET_ADMIN` and `/dev/net/tun` work as root (the host user in rootless); it connected to two public peers and got its `200::/7` address and `300::/64` subnet. The start script makes the config once (`yggdrasil -genconf -json`, `Peers` from `YGG_PEERS`, the admin socket in the data folder) and the health check asks that socket (`yggdrasilctl getSelf`). No port is published: the node connects outward; the interface exists only in the container's network namespace.

### reticulum

The Reticulum Network Stack daemon (`rnsd`, PyPI package `rns` 1.6.2; the project publishes no image, so `reticulum.build` builds one on `python:3.13-slim` with a `rns` user of uid 1000). Measured (2026-12-19, the built image by hand and through the Quadlet generator's command line): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=16M` and `UserNS=keep-id:uid=1000,gid=1000` all work, with `/home/rns/.reticulum` (config, keys, storage) as the only volume: Reticulum is a user-space stack and needs no `/dev/net/tun` and no capability. The start script writes the config once: a TCP server on 4242, a TCP client to `RNS_CONNECT` if set, transport (relaying for others) off. A connection to a public community node came `Up` and carried traffic; the status command reported the shared instance and the interfaces, and it is the health check (`rnstatus`). The shared instance (37428, 37429) listens on loopback in the container and is not published.

### cjdns

The cjdns node (`cjdelisle/cjdns`, tag `cjdns-v22.4`; the project has tags but no GitHub release page, and no image: `cjdns.build` builds one). The build is two stages: `rust:1.99-trixie` (cjdns 22 needs `rustc` 1.88 or newer for its Rust parts; Debian trixie's 1.85 fails with `cjdnstool@0.1.0 requires rustc 1.88`) with `nodejs` and `python3`, running the project's `./do`, then `debian:trixie-slim` with the `cjdroute` binary, `iproute2` and `jq`; about ten minutes the first time. Measured (2026-12-19, the built image by hand and through the Quadlet generator's command line): `ReadOnly=true` with `Tmpfs=/tmp:size=16M`, `DropCapability=ALL` with only `NET_ADMIN` and `/dev/net/tun` work as root (the host user in rootless); `tun0` came up with the node's `fc…/8` address and UDP bound on 51821. The start script makes the config once (`cjdroute --genconf`, cleaned and with the UDP ports set to 51821); the admin interface keeps the generated default, loopback inside the container. The node has no peers until the person adds some (each needs a password and a public key from the peer's owner). Health is the presence of the `fc` address on `tun0`. The log is verbose (the Rust UDP code logs at debug level).

### excalidraw

A static editor served by nginx (`docker.io/excalidraw/excalidraw`; the project publishes only `latest` for it, built 2026-05-06, so the unit pins its digest). Measured (2026-12-19, the image by hand and through the Quadlet generator's command line): `ReadOnly=true` with `Tmpfs=/tmp:size=16M`, `/var/cache/nginx:size=32M` and `/var/run:size=4M`, `DropCapability=ALL` with `CHOWN`, `SETUID`, `SETGID` and `NET_BIND_SERVICE` work (nginx runs as root and drops to `nginx`; without `CHOWN`: `chown("/var/cache/nginx/client_temp", 101) failed`). It is the editor alone: no server-side save and no collaboration room.

### tautulli

A Python app (`ghcr.io/tautulli/tautulli`, tags `v2.19.2`; port 8181, `/status`). The image's `start.sh` runs `groupmod`/`usermod` and `gosu` as root (`groupmod: cannot lock /etc/group` and `failed switching to "tautulli": operation not permitted` with all capabilities dropped), so the unit sets `Entrypoint=python` and `Exec=Tautulli.py --datadir /config`. Measured (2026-12-19, by hand and through the Quadlet generator's command line): that way `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=32M` and `UserNS=keep-id:uid=1000,gid=1000` all work with `/config` as the only volume. A `config.ini` with `http_proxy = 1` is seeded: without it the app behind tsdproxy redirects to `http://`, which nothing answers (measured 2026-12-23).

### infradeck

Seven containers from the project's published images, all with `ReadOnly=true` and no capability, PostgreSQL as uid 70 and Redis as uid 999. The collector mounts `/` and `/proc` read only, as the project does: in rootless Podman it reads what your user reads, secrets included. It and the socket proxy run with `SecurityLabelType=container_runtime_t` (SELinux would otherwise block the socket). Only the proxy touches the Podman socket, with no network, and it answers a short list of read requests. The collector's image has no health command. `COLLECTOR_ACCESS=open`, as the project's single-machine compose: the separate collector gate of its server stack, the system helper and the port-owners helper are not set up.

### lan-orangutan

On the host's network (`Network=host`), which is what lets it see the LAN. No capability at all: rootless Podman gives no raw sockets in the host's network namespace, with or without `NET_RAW`/`NET_ADMIN` (nmap fails with `Couldn't open a raw socket`), so `NMAP_UNPRIVILEGED=1` makes it scan by connecting, and MAC and vendor come from the neighbour table. `ReadOnly=true` with `Tmpfs=/tmp` works, with the password as a variable: as a file under `/run/secrets`, `crun` could not create the mount point. Measured with a scan of a home /24. The port is 8291 because the project's default, 291, is privileged.

### open-notebook

Both containers run with `ReadOnly=true` and no capability. The app (API, worker and web page under supervisord) stays root inside, with `Tmpfs` on `/tmp` and `/var/log/supervisor`; SurrealDB runs as uid 65532, the image's own, and has no shell, so its health check is `surreal is-ready`. Measured with the migrations, a login, a notebook with a text source and a restart. The official compose ships `root:root` and the floating tags `v2` and `v1-latest`; here the passwords are generated and the versions pinned. The opt-in Docling and local Crawl4AI runtimes install packages into the image at start, so they do not work with the read-only root.

### jitsi-meet

The four containers of the official compose, all with a read-only root and no capabilities, as the images' uid 1000 through `UserNS=keep-id`, with `/run` (exec, for s6) and `/tmp` on tmpfs. The web page goes through the tailnet proxy; the video bridge publishes UDP 10000 on the host, and before each start the unit writes this machine's tailscale and LAN addresses to `JVB_ADVERTISE_IPS`. Jicofo's health check asks `/about/version`: `/about/health` answers 404 unless health checks are turned on. The login to open rooms is an install option, off as in the project's env file. Jibri (recording), Jigasi (phone) and Etherpad are separate compose files upstream and are not included.

### reitti

The default is the project's compose: PostGIS 17 (the alpine image it uses, published for amd64 only), Redis 7 and the map tile cache, which an install option turns off. The app runs as uid 1000 with a read-only root and no capabilities, and a 1 GB tmpfs on `/tmp` for uploads; PostGIS and Redis run as their image users. The tile cache is an nginx that needs `CHOWN`, `NET_BIND_SERVICE`, `SETGID` and `SETUID` (each refused start without it: `chown("/var/cache/nginx/custom", 101) failed`, `bind() to 0.0.0.0:80 failed`, `setgid(101) failed`, `setuid(101) failed`) and a writable root: with `ReadOnly=true` the entrypoint cannot write `/etc/nginx/nginx.conf` and every tile answers 404.

### upsnap

Read-only root and no capabilities, on the host network (the wake packets have to reach the LAN), as the image's uid 1000 through `UserNS=keep-id`. The project's compose adds `NET_RAW` for the nmap scan, IP tracking and raw ping: rootless gives no raw sockets on the host network, so the capability would not make them work (the scan asks nmap for a privileged ARP scan and only keeps hosts with a MAC). Ping uses `UPSNAP_PING_PRIVILEGED=false`, which needs `net.ipv4.ping_group_range` to cover the user's group.

### dossier

Both containers run with a read-only root and no capabilities. The app runs as the image's `node` user (`UserNS=keep-id:uid=1000,gid=1000`), with tmpfs on `/tmp` (Chromium prints the PDFs there), `/app/.next/cache` and `/home/node`. The default is the project's compose, PostgreSQL 18; SQLite is an option because the app supports it. Ollama, an opt-in profile of that compose, is this store's own app and is not repeated here. The app only takes an argon2id hash in a format of its own, derived from the generated password.

### ryot

The image already runs as its own user (`ryot`, uid 1001) and keeps no files outside the database. `ReadOnly=true` with `Tmpfs` on `/tmp` and `/home/ryot/tmp` (where the backend writes its log, imports and exports), and `XDG_CONFIG_HOME`/`XDG_DATA_HOME` pointed at `/tmp` for Caddy. `NET_BIND_SERVICE` is needed although the port is 8000: the Caddy binary carries that file capability, and without it in the set it fails with `caddy: Operation not permitted`. Measured with the migrations, the first account and a restart. The project has no SQLite support; PostgreSQL 18 is what its compose runs.

### filerun

Proprietary: measured only up to the installer's license screen. The app runs as the image's own user (`filerun`, uid 1001) through `UserNS=keep-id`, so `user-files` stays yours. `NET_BIND_SERVICE` is needed: the `httpd` binary carries that file capability and fails with `Operation not permitted` without it. No `ReadOnly=true`: the entrypoint writes PHP settings under `/etc/php/conf.d` at every start. The image is pinned by digest (only `latest` is published), but FileRun itself is downloaded on the first start, at whatever version is current. MariaDB is 12.3.4, the long-term release after the 12.2 in the official compose. Elasticsearch and Tika, which the guide adds for full-text search, are left out.

### snapotter

`ReadOnly=true` works, with `Tmpfs` on `/tmp` and the data and work folders mounted. The app starts as root and drops to its own user, so it keeps the capabilities of the official compose: `CHOWN`, `SETUID`, `SETGID`, `DAC_OVERRIDE`, `FOWNER` and `KILL`. PostgreSQL runs as uid 70 and Redis as uid 999, with none. The database has two roles, as in the official compose: the owner runs the migrations and creates `snapotter_app`, which the app uses; here all passwords are generated. PostgreSQL 17 and Redis 8 follow that compose.

### trek

The official compose already hardens it, and that is what runs here: `ReadOnly=true`, `DropCapability=ALL` plus `CHOWN`, `SETUID`, `SETGID` and `KILL`, the four the entrypoint needs to start as root and drop to `node`. SQLite, the project's default; PostgreSQL is an option of the project that is not offered here. Measured with the migrations, the administrator's login and a trip created.

### scrob

The container starts as root to own the data folder and then drops the backend and the frontend to uid 1000, so it takes `CHOWN`, `SETUID` and `SETGID` over `DropCapability=ALL` and no `User=`. `ReadOnly=true` with `Tmpfs=/tmp` works. Measured with the database migrations, the first account and a restart. PostgreSQL 16 is what the official compose runs; the project has no SQLite support (`asyncpg` is its only driver), and the omnibus image with the database inside is not used.

### thingport

A Node backend with nginx in one image (`ghcr.io/thingport/thingport`, pinned by tag: the GitHub "latest release" of the project is its browser bridge, not the app, so updates are not detected; port 8080, `/api/health`). The default follows the project's compose: PostgreSQL 16 and FlareSolverr; FlareSolverr is the `flaresolverr` option. PostgreSQL only (`provider = "postgresql"` in `schema.prisma`), so there is no SQLite choice; the image can also run its own PostgreSQL 18, which is not offered. Measured (2026-12-24, by hand): the entrypoint runs `adduser` and `su-exec`, so as root it needs `CHOWN`, `SETUID` and `SETGID`, and with `ReadOnly=true` it does not start. Run with `UserNS=keep-id:uid=1000,gid=1000`, `Entrypoint=/sbin/tini` and `thingport-run.sh` directly, it takes `DropCapability=ALL` and `ReadOnly=true`; the cost is that `UPLOAD_MAX_MB` cannot be changed (nginx keeps the 512 MB written in the image). FlareSolverr as in its own app.

### duplicati

A .NET backup client (`docker.io/duplicati/duplicati`, stable tag `2.4.1.2-stable`; the project also publishes `beta` and `canary` tags, which are not used; port 8200). Measured (2026-12-19, by hand and through the Quadlet generator's command line): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` work, with `/data` (settings database and logs) and the source folder at `/source` mounted read-only. `SETTINGS_ENCRYPTION_KEY` (a secret) encrypts the saved settings, and `DUPLICATI__WEBSERVICE_PASSWORD` (a secret) is the web password. The start logs that the data-protection keys are kept in memory, so web sessions end at a restart.

### plex

The Plex Media Server (`docker.io/plexinc/pms-docker`, the project's image, tag `1.43.6.11212-fa660d0cd`; the repository's GitHub releases are Helm charts, so the version comes from the registry). Measured (2026-12-19, by hand and through the Quadlet generator's command line): under s6-overlay as root (the host user in rootless, `PUID=0`/`PGID=0`) it needs `SETUID` and `SETGID` (`s6-applyuidgid: unable to set supplementary group list: Operation not permitted` without them) and `CHOWN`; with them `/identity` answered 200. `ReadOnly=true` is refused: `s6-chown: fatal: unable to chown /var/run/s6/etc/cont-init.d/40-plex-first-run: Read-only file system`. `touch: cannot touch '/.firstRunComplete'` is logged and does not matter. `PidsLimit=1024` because the transcoder multiplies processes. CPU only: hardware transcoding needs `/dev/dri` and a Plex Pass. The media folder is read-only at `/data`.

### emby

The Emby server (`docker.io/emby/embyserver`, tags `4.10.3.0`; the stable line, the `beta` tag is newer; the GitHub repository is `MediaBrowser/Emby.Releases`). Measured (2026-12-19, by hand and through the Quadlet generator's command line): the non-root route of s6-overlay (`--user 1000`) is refused: `/run belongs to uid 0 instead of 1000, has insecure and/or unworkable permissions, and we're lacking the privileges to fix it` (a tmpfs with `uid=` is refused by Podman). As root (the host user in rootless, `PUID=0`/`PGID=0`) `DropCapability=ALL` with `CHOWN`, `SETUID`, `SETGID` and `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `Tmpfs=/run:size=16M,exec` work; `/System/Info/Public` answered 200. The host port is 8321 because Jellyfin has 8096. CPU only.

### jackett

The linuxserver.io build (`lscr.io/linuxserver/jackett`, release tags `0.25.221` from `Jackett/Jackett`; the project publishes no image; port 9117, `/UI/Dashboard`). Measured (2026-12-19, by hand and through the Quadlet generator's command line): under s6-overlay as root (the host user in rootless, `PUID=0`/`PGID=0`) `DropCapability=ALL` with `CHOWN`, `SETUID` and `SETGID` works; the dashboard answered (the root path redirects). `ReadOnly=true` was not tried: every linuxserver.io image writes into its root filesystem at start (s6-overlay), as the arr apps here already record. The dashboard starts without an admin password; the first thing to do is set one.

### transmission

The linuxserver.io build (`lscr.io/linuxserver/transmission`, release tags `4.1.5` from `transmission/transmission`; the project publishes no image; web and RPC on 9091, peers on 51413 TCP and UDP). Measured (2026-12-19, by hand and through the Quadlet generator's command line): as root under s6-overlay (`PUID=0`/`PGID=0`) `DropCapability=ALL` with `CHOWN`, `SETUID` and `SETGID` works (Deluge's unit also adds `NET_BIND_SERVICE`, which is not needed); the web UI answered 401 without the login and the RPC 409 (the CSRF handshake) with it, using `USER=admin` and the generated secret as `PASS`. The log has `mkdir: cannot create directory '/transmissionic'` (and `/combustion-release`): the image's optional alternative web UIs, which it cannot install into the root path; the built-in UI is unaffected. `ReadOnly=true` was not tried for the same reason as the other linuxserver.io images. The health check accepts 200 or 401 on the web path, so it works with the login on.

### glance

A Go binary (`docker.io/glanceapp/glance`, tags `v0.8.8`; port 8080, config `/app/config/glance.yml`). Measured (2026-12-19, the image by hand and through the Quadlet generator's command line): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=16M` and `UserNS=keep-id:uid=1000,gid=1000` work, with the config folder mounted read-only; the page answered 200. The image does not start without the config file, so the app ships a small starter `glance.yml` that `qh` copies once. Glance rereads the file on its own.

### dashy

A Vue app served by Node (`docker.io/lissy93/dashy`, the GitHub release `4.10.0`; Docker Hub also has patch tags such as `4.10.4` that are not releases). Measured (2026-12-19, by hand and through the Quadlet generator's command line): the image's own user is 1000, and `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp:size=64M` and `UserNS=keep-id:uid=1000,gid=1000` work with `/app/user-data` as the only volume (writable: the in-page config editor saves `conf.yml` there). A starter `conf.yml` is copied once.

### homarr

A Next.js app behind nginx (`ghcr.io/homarr-labs/homarr`, tags `v2.16.0`; port 7575; SQLite in `/appdata`). Measured (2026-12-19, by hand and through the Quadlet generator's command line): `ReadOnly=true` is refused because `run.sh` writes `/etc/nginx/nginx.conf` (`cannot create /etc/nginx/nginx.conf: Read-only file system`); a non-root user fails on nginx's logs (`open() "/var/log/nginx/error.log" failed (13: Permission denied)`). As root (the host user in rootless) `DropCapability=ALL` needs `CHOWN` (`chown("/var/cache/nginx/proxy_temp", 33) failed`), `DAC_OVERRIDE` and `FOWNER` (the nginx log files), `SETUID` and `SETGID`; with those the page answered with the onboarding redirect. `SECRET_ENCRYPTION_KEY` is a generated secret. No Docker socket is mounted.

### heimdall

The linuxserver.io's own project (`lscr.io/linuxserver/heimdall`, release tags `2.8.6` from `linuxserver/Heimdall`; PHP and nginx under s6-overlay; port 80). Measured (2026-12-19, by hand and through the Quadlet generator's command line): as root (`PUID=0`) php-fpm refuses to start (`[pool www] please specify user and group other than root`) and the page is a 502; `UserNS=keep-id:uid=1000,gid=1000` alone makes s6-overlay run as 1000 and fail (`/run belongs to uid 0 instead of 1000`), so the unit also sets `User=0:0` with `PUID=1000`/`PGID=1000`: root in the container is a subuid, the app's user is your own. With `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETUID`, `SETGID` and `NET_BIND_SERVICE` (nginx on port 80) the page answered 200 and the config folder belongs to the host user. `ReadOnly=true` was not tried: s6-overlay writes into the root filesystem.

### unpackerr

A static Go binary in a `FROM scratch` image (no shell), `ghcr.io/unpackerr/unpackerr` (tags `1.1.0` and `v1.1.0`, the same image). Measured (2026-12-10, the image by hand with the flags the unit has): `DropCapability=ALL`, `ReadOnly=true`, `UserNS=keep-id:uid=1000,gid=1000` and `NoNewPrivileges`
all accepted, although the project's docs say `no-new-privileges` breaks it (it did not here). Exercised, not only started: with its folder watcher (`UN_FOLDER_0_PATH`, `UN_FOLDER_0_INTERVAL=1s`) a `.zip` dropped in the folder was extracted
(`Extraction Finished ... files extracted`) by the hardened container, and the web page on 5656 answered 200. The image has no shell, so there is no `HEALTHCHECK` to write: the unit says so with `# check: ignore health` and `ExecStartPost` waits for the published port to answer.
**Against the real apps (2026-12-10, Sonarr, Radarr and Lidarr installed here):** with their keys in the `.env` it connected to all three and read their queues (`Updated: 0 Items Queued`, no error); an import of a real download was not exercised (it needs an indexer and a download). It runs as 1000 like qbittorrent, so the media folder (`${MEDIA_DATA_DIR}`, mounted `:z` at `/data`) belongs to the same user for both.

### rclone

Measured on `1.75.2`: read-only root with a 64 MB `/tmp`, no capabilities, no
extra privileges. The process runs as your own uid through `UserNS=keep-id`,
which is not hardening — it is what lets it read and rewrite a `rclone.conf`
that is mode 600 and yours. Without it the file would belong to the container's
root and be unreadable to a non-root process.

Tested in a lab with the same flags: login (401 without it, 200 with it), the
GUI served from the cache after a restart, the health check, and creating a
remote through the API, which wrote `rclone.conf` as 600 and owned by the host
user. Not tested: a real cloud remote, or a browser session through tsdproxy.

Re-measured on `1.76.0`, which dropped `--rc-web-gui` for the `rclone gui` command (GUI on 5572, API on 5573): the same hardening holds; the
GUI answers 200, the API 401 without the login and 200 with it, and the new health check (`wget` on the GUI port) turns healthy.

### savapage

Measured on `1.7.0-final`, built here from the project's own installer (`savapage.build` + the `Containerfile` of the folder: Debian bookworm with CUPS, Java and
the print tools; the project publishes no container image, and the two community ones are a 1.6.0 release candidate). The container runs `supervisord`, which
starts `cupsd` as root, the CUPS notifier as root and the Java server as `savapage`. The capabilities were found by taking each one out of a working set:
`CHOWN`, `FOWNER`, `KILL`, `NET_BIND_SERVICE` (CUPS on 631), `AUDIT_WRITE`, `SETUID` and `SETGID` cannot go (each one removed ends in the supervisor or the
web app not coming up); `SYS_CHROOT` was not needed. `DAC_OVERRIDE` is on only for the start script, which fills the empty bind-mounted folders from the copy kept in
the image and hands them to `savapage`; the server itself ran without it. Refused: `ReadOnly=true` (not tried: the server, CUPS and the supervisor write in
several places) and a non-root `User=` (the supervisor and CUPS run as root and drop users themselves).

`app-server start` forks and exits with 0, which `supervisord` takes for a crash (the program goes FATAL while the Java process lives on): the program is
a loop that waits for the Java process. The notifier's `roottasks` installs the CUPS notifier and exits, so it runs once (`autorestart = false`). The
administrator's password is not a secret of the app but the line `admin.password=` of `data/admin.properties`, which the start script writes from the generated
secret; SavaPage turns it into a hash when it starts. Tested through the browser: the sign-in at `/admin` with that password lands on the dashboard, which says that
the currency, the mail and the organization still need to be set. Healthy takes ~420 MB and 89 processes (threads of the JVM included). The first start builds the image (about
6 minutes, 1.5 GB). Not tested: a printer, a print, the PostgreSQL option (there is none yet: the embedded Derby is in use).

### vikunja

The whole ladder: `ReadOnly=true`, every capability dropped, `UserNS=keep-id:uid=1000,gid=1000` — the
uid the image itself declares. Measured with the migrations run and the API
answering, not just with the container up.

The health check is the binary's own subcommand, in exec form:

```ini
HealthCmd=["CMD", "/app/vikunja/vikunja", "healthcheck"]
```

The image is distroless — `/app/vikunja/vikunja` and a CA bundle are the whole
of it — so `CMD-SHELL` would have no shell to run in.

One Go binary with the web app, `UserNS=keep-id:uid=1000,gid=1000`, read-only with `/tmp`, every capability dropped. **The database is the install option** (`database`): `sqlite` (the default, the project's own) or `postgres`, PostgreSQL 17 in its own container (`vikunja-postgres`, `User=70`) on a private network. MySQL, which the project also supports, is not offered: PostgreSQL covers the same need. The app reads the whole connection from `VIKUNJA_DATABASE_*` variables, so the option's `.env` lines carry the host, database and user and the password is the secret `vikunja-db-password`, handed in as `VIKUNJA_DATABASE_PASSWORD`; the `sqlite` lines (type and path) moved from the base `.env` to the option so the two never both sit in the file. Measured through `qh` with PostgreSQL: an account registered, signed in and a project created through the API, both found in the `projects` table after a restart; with SQLite the API answered `/api/v1/info` as before. An install made before the option moves to the folder layout and is read as `sqlite`. As with Memos, the `.env` is kept when a service is removed, so switching databases on a machine that had the other means clearing the `VIKUNJA_DATABASE_*` lines by hand.

### zabbix

Measured on `alpine-7.4.16` with the same flags as the units: no capabilities
anywhere, `NoNewPrivileges`, and the server and Postgres read-only (the server
needs only a 64 MB `/tmp`). The web interface is **not** read-only: its
entrypoint writes the nginx configuration into `/etc/nginx` on every start.
Both Zabbix images already run as uid 1997.

**The database is an install option** (rule 22). The project's own `compose.yaml` (8.0) starts MySQL and keeps PostgreSQL in `compose_pgsql.yaml`, so MySQL is the default: `zabbix-mysql` (`mysql:8.4.13`, started with the compose's flags `--skip-mysqlx --character-set-server=utf8mb4 --collation-server=utf8mb4_bin --log_bin_trust_function_creators=1`), `zabbix-server-mysql` and the web image `zabbix-web-nginx-mysql`. PostgreSQL 17 (`zabbix-postgres`, `zabbix-server`, `zabbix-web-nginx-pgsql`) is the other value, and the one an install made before the option has: the store reads it from the units on the host, so nothing moves. Measured on `alpine-8.0.0` through systemd, each variant on its own: the web interface answers the API (`user.login`), a host group created through it survives a restart, no capabilities, the server and the database read-only. MySQL runs as `User=999:999` with `/var/run/mysqld` as a tmpfs owned by that user, like `gitea-mysql`; its root password is random and kept by nobody. The compose's PostgreSQL is 18; this repository stays on 17 because a major of the data directory is not a bump, and a new install can still ask for it later.

`RunInit=true` on the server is required, not cosmetic: without it a stop waits
the 10 s and ends in SIGKILL. With it, 1–2 s.

Tested in a lab: schema created by the server, Postgres reachable from both, web
login (the default account redirects), dashboard served, and the port 10051
open. Not tested: a real agent, or the browser through tsdproxy.

### grimorio

One container with Python, Java and the Forge rules engine. It took every flag, tested with the app running and a real Forge game played in it (a 1 against 1 with the "Laboratório" run, which finished without a crash): `ReadOnly=true` with `/tmp` at 256 MB on tmpfs, `DropCapability=ALL`, `NoNewPrivileges` and `UserNS=keep-id:uid=1000,gid=1000` (the image's own `ubuntu` user, which owns `/data`). `RunInit=true` because the server is PID 1 and ignores SIGTERM: without an init, stopping the container waited the ten seconds and killed it. `Memory=4g`: a Forge game reached 937 MB at its peak here, and the project's own compose limits the container to 4 GB. The image is 471 MB.

### forgejo

The rootless image (`codeberg.org/forgejo/forgejo`, tag `17.0.4-rootless`, releases on Codeberg, no GitHub release to follow so the tag is pinned in the unit; port 3000, data in `/var/lib/gitea`). Measured (2026-12-19, by hand and through the Quadlet generator): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp` and `UserNS=keep-id:uid=1000,gid=1000` all accepted, nothing added; the `FORGEJO__section__KEY` variables of the `.env` are honored at start. The default is SQLite, as the gitea app; the option `postgres` adds `forgejo-postgres` (`postgres:18.7-alpine`, `User=70`, volume at `/var/lib/postgresql`; Forgejo's docs still show 14, which is end of life) on a network of its own (`forgejo-net`, alias `db`) with the password a generated secret (`forgejo-db-password`); the install page then comes up on `db:5432`. The built-in SSH server is off: clone over HTTPS.

### glances

The web mode of Glances (`docker.io/nicolargo/glances`, tag `5.0.0.1`, which is not the GitHub release `v5.0.0`, so the version is followed on the registry; port 61208, `GLANCES_OPT=-w`). Measured (2026-12-19, by hand): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp` and `User=1000:1000` all accepted, nothing added. It sees the host's CPU, memory and network but only the container's own processes (no `Pid=host`: that would hand the process list of the user's whole session to a REST API with no password, which Glances itself warns about at start). Reachable only through the tailnet address.

### netdata

The agent image (`docker.io/netdata/netdata`, tags `v2.13.1`; port 19999; config `/etc/netdata`, data `/var/lib/netdata` and `/var/cache/netdata`). Measured (2026-12-19, by hand and through the Quadlet generator): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp` and `Tmpfs=/run` and `UserNS=keep-id:uid=201,gid=201` (the `netdata` user of the image) all accepted, nothing added; the start takes about 25 s. Rootless it collects the system charts and the services it finds on its own network, but not what needs root or the host's pid namespace (per-process, `cgroups` of other users, disks' SMART): the full-host install of the project's docs asks for `--pid=host`, `SYS_PTRACE`, `SYS_ADMIN` and mounts of `/proc`, `/sys` and the Docker socket, which this repo does not give. `DO_NOT_TRACK=1` is in the `.env`; no Netdata Cloud claim is made.

### kometa

A Python app (`docker.io/kometateam/kometa`, tags `v2.5.5`; no port, it runs on a schedule; config and logs in `/config`). Measured (2026-12-19, by hand and through the Quadlet generator): `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp` and `UserNS=keep-id:uid=1000,gid=1000` all accepted, nothing added. Without a config the image downloads a template `config.yml` into `/config` at start and stays up waiting for the time in `KOMETA_TIMES`; the unit ships that template as the starter, so it needs the network at install only for the image. The health check looks at pid 1 (`tini … kometa.py`) because the image has no `pgrep` and no port.

### swag

`lscr.io/linuxserver/swag` (tags `5.12.1-ls510`; nginx 80 and 443 inside, published on 8332 and 8333). Measured (2026-12-19, by hand and through the Quadlet generator): needs `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `NET_BIND_SERVICE`, `SETGID` and `SETUID` with `PUID=0`. With no `VALIDATION` it serves a self-signed certificate and answers 200 on 443; with `VALIDATION=http` and a made-up domain Certbot fails (`Cert does not exist!`) and nginx never starts, which is the expected behavior until a real domain is set. **`ReadOnly=true` refused on purpose:** the image does start read-only (200 on 443), but then ignores `PUID`/`PGID` (its banner says so) and the config folder ends up owned by the image's `abc` user, id 911 in the user namespace (100910 on the host), which the host user cannot edit without `podman unshare`; the whole point of the app is editing `proxy-confs`. Fail2ban is not set up (rootless has no access to the host's firewall).

### ldap-auth

`lscr.io/linuxserver/ldap-auth` (tags `3.4.8-ls19`; daemon on 9000, login form on 8888, published on 8334). Measured (2026-12-19, by hand and through the Quadlet generator): `ReadOnly=true` with `Tmpfs=/run` and `Tmpfs=/tmp` and `PUID=0` accepted; with no capability s6 fails (`s6-applyuidgid: fatal: unable to set supplementary group list: Operation not permitted`), so `CHOWN`, `SETGID` and `SETUID` stay. The daemon answers 200 on port 9000 and the form answers 401 until nginx sends the LDAP headers.

### rsnapshot

`lscr.io/linuxserver/rsnapshot` (tags `1.4.5-r0-ls172`; no port; busybox cron under s6). Measured (2026-12-19, by hand and through the Quadlet generator): needs `CHOWN`, `SETGID`, `SETUID` and `PUID=0`; an `rsnapshot alpha` through `podman exec` copied the source into `alpha.0` and the config files belong to the host user. **`ReadOnly=true` refused on purpose:** it starts, but then `PUID` is ignored, the config belongs to the image's `abc` user (id 911 in the namespace) and the `rsnapshot.log` cannot be opened for writing (`Could not open logfile /config/rsnapshot.log for writing`). The default `crontabs/root` has no rsnapshot line: the schedule is yours to add. The health check is `pgrep -f "busybox crond"`.

### baikal

The community image (`docker.io/ckulka/baikal`, tag `0.10.1-nginx`; the project publishes none, and this one stops at 0.10.1 while Baikal's own latest is 0.13.1; port 80, data in `/var/www/baikal/Specific` and `config`). **No install option** (rule 22): the image is the only distribution and SQLite is Baikal's default (MySQL is the other, chosen in the install page). Measured (2026-12-19, by hand and through the Quadlet generator): needs `CHOWN`, `DAC_OVERRIDE`, `NET_BIND_SERVICE`, `SETGID` and `SETUID`, running as root in the user namespace. Refused: `ReadOnly=true` (the start script runs `chown -R nginx:nginx /var/www/baikal`: `Read-only file system` for every file); `BAIKAL_SKIP_CHOWN=1` with `UserNS=keep-id:uid=101,gid=101` and tmpfs on `/run`, `/var/log`, `/var/lib/nginx` and `/var/cache/nginx` (mode 1777) gets nginx up with `Sysctl=net.ipv4.ip_unprivileged_port_start`, but the PHP-FPM init script cannot run as `nginx` (the pool dir `/run/php` is created owned by `www-data` and the pid file cannot be written), so every page is a 502; with `DropCapability=ALL` plus the first four caps it is the same 502 until `DAC_OVERRIDE` is added (`Unable to create the PID file (/run/php/php8.1-fpm.pid)`). The data folders end up owned by the image's `nginx` user (id 101 in the namespace).

### your-spotify

Three containers from the project's compose: `your-spotify` (the client, `docker.io/yooooomi/your_spotify_client`, tags `1.20.0`; port 3000), `your-spotify-server` (`docker.io/yooooomi/your_spotify_server`, port 8080) and `your-spotify-mongodb` (`mongo:8.0.20`, `User=999:999`, volume `/data/db`, no authentication, on a network of its own with the alias `mongo`; the compose uses `mongo:8`). **No install option** (rule 22): the compose has exactly these three; the linuxserver.io build (one container, the API under `/api`) is not offered. Measured (2026-12-19, by hand and through the Quadlet generator): the server takes `DropCapability=ALL`, `ReadOnly=true` with `Tmpfs=/tmp` and `UserNS=keep-id:uid=1000,gid=1000`. The client takes `DropCapability=ALL` and nothing else: **`ReadOnly=true` refused**, its start script rewrites `variables.js`, `index.html` and `serve.json` inside the image (`sed: can't create temp file '/app/apps/client/scripts/run/serve.jsonXXXXXX': Read-only file system`), and a tmpfs over the build folder would hide the app. It runs as root in the user namespace, with no capabilities. The client takes `API_ENDPOINT` at start, so the two public addresses (`your-spotify` and `your-spotify-api`) are set in the `.env`; the Spotify app's redirect URI is the API address plus `/oauth/spotify/callback`.

### diskover

`lscr.io/linuxserver/diskover` (the build the project's install guide points to; tag `v2.3.5-ls253`; web on 80) plus `diskover-elasticsearch` (`docker.elastic.co/elasticsearch/elasticsearch:8.19.26`; the project requires Elasticsearch 8.x, and the image's compose still shows 7.17). **No install option** (rule 22): Elasticsearch is the only store Diskover has. Measured (2026-12-19, by hand and through the Quadlet generator): **diskover** needs `User=0:0` + `UserNS=keep-id:uid=1000,gid=1000` + `PUID=1000`/`PGID=1000` and the six capabilities `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `NET_BIND_SERVICE`, `SETGID`, `SETUID`: `PUID=0` makes php-fpm refuse (`please specify user and group other than root`), and nginx cannot bind port 80 without `NET_BIND_SERVICE`. `ReadOnly=true` not tried (s6-overlay). **The tag is held on purpose:** from `v2.3.5-ls254` on the image is built with Python 3.14 and the crawler dies on `import confuse` (`AttributeError: module 'pkgutil' has no attribute 'get_loader'`; `ls253` is Python 3.12 and indexes). **diskover-elasticsearch** takes `DropCapability=ALL` and `UserNS=keep-id:uid=1000,gid=1000` with a data folder owned by the host user (chowning it to the container id failed with `failed to obtain node locks`), single node, no security, heap 512 MB; **`ReadOnly=true` refused**: `java.nio.file.FileSystemException: /usr/share/elasticsearch/config/elasticsearch.keystore.tmp: Read-only file system`. The host's `vm.max_map_count` was already high enough; on a host where it is not, Elasticsearch will need it raised.

### mastodon

The five pieces of the project's `docker-compose.yml` (`v5.0.4`): `mastodon` (web, puma, port 3000; it runs `rails db:prepare` before puma, which the compose leaves to a manual step), `mastodon-streaming` (`ghcr.io/mastodon/mastodon-streaming`, port 4000), `mastodon-sidekiq`, `mastodon-postgres` and `mastodon-redis`, on a network of their own (`mastodon-net`, aliases `db` and `redis`). Versions: the compose has `postgres:14-alpine` and `redis:7-alpine`; this repository uses `postgres:18.7-alpine` (14 is end of life; Mastodon needs 14 or later) and `redis:7.4-alpine`; the database ran the migrations on 18. **No install option** (rule 22): Elasticsearch is the only optional piece and the compose has it commented out (`ES_ENABLED=false` here), so there is nothing to switch. Measured (2026-12-19, by hand and through the Quadlet generator): the three Mastodon containers take `DropCapability=ALL`, `ReadOnly=true` and `UserNS=keep-id:uid=991,gid=991` (the image's `mastodon` user), the web and Sidekiq with `Tmpfs=/tmp` and `Tmpfs=/mastodon/tmp:size=256M,mode=1777`: the folder holds 106 MB of precompiled cache that the tmpfs copies up (a `size=64M` tmpfs fails with `crun: write: No space left on device`), and without `mode=1777` the folder is root's and puma cannot write its pid. `public/system` (uploads) is shared by the web and Sidekiq, so it is `:z`. The health checks use `/health` (web) and `/api/v1/streaming/health`; Sidekiq's is `ps aux | grep '[s]idekiq 8'`. The web's `HostAuthorization` logs `Blocked hosts` for the container IP of the proxy's probes: harmless. **Needs a real mail domain for sign-up:** `tootctl accounts create` rejected `owner@example.invalid` (`email unreachable`, the MX check). The five secrets are generated; the VAPID pair for browser push is made on demand by a button, because Mastodon (5.0.4) does not generate it.

### onlyoffice

The Document Server (`docker.io/onlyoffice/documentserver`, tag `10.0.0.1`, which is not the GitHub release `v10.0.0`, so the version is followed on the registry; port 80). **No install option** (rule 22): the project's compose is this one container (PostgreSQL, Redis and RabbitMQ run inside it under supervisord); the image can use external ones (`DB_HOST`, `AMQP_URI`) but that is a different deployment and is not offered. Its volumes follow the compose: `Data` (the WOPI keys and certificates), the logs and the file cache; the compose's fonts and example-files folders are left out. Measured (2026-12-19, by hand and through the Quadlet generator): runs as root in the user namespace with `DropCapability=ALL` plus `CHOWN`, `DAC_OVERRIDE`, `SETGID`, `SETUID` and `NET_BIND_SERVICE` (supervisord starts nginx, PostgreSQL, RabbitMQ and the Node services under their own users); without `FOWNER` it still comes up but the start script's `sed` on the welcome page fails (`preserving permissions … Operation not permitted`), so it is kept, six in all. `KILL` is not needed. `ReadOnly=true` was not tried: the start script writes into the image (config, fonts, the generated `AllFonts.js`). With `JWT_ENABLED=true` an unsigned call to `/command` answers `{"error":6}`, which is the check that the secret is in force. The first start builds the font list (30 s here, up to 3 minutes on a slower disk), hence the long start period. `ALLOW_PRIVATE_IP_ADDRESS=true` is set because the callers are on the tailnet and in other containers.

### docspace

ONLYOFFICE DocSpace (the "Rooms", "Files" and "Forms" of ONLYOFFICE are all this one product), from the project's `install/docker/standalone` compose (DocSpace 4.0.2): `docspace` (`docker.io/onlyoffice/apps`, tag `4.0.2.1`, the whole backend and web in one container under supervisord), `docspace-mysql` (`mysql:8.3.0`, as the compose), `docspace-opensearch` (`docker.io/onlyoffice/opensearch:3.5.0`) and `docspace-docs` (Document Server `10.0.0.1`), on a network of their own (`docspace-net`). The microservices compose (about 25 containers, with Redis and RabbitMQ apart) is not used: the standalone one is the project's default for a single node. **No install option** (rule 22): MySQL, OpenSearch and the Document Server are each replaceable by an external instance in the compose, which is a different deployment and is not offered. Measured (2026-12-19, by hand and through the Quadlet generator): **docspace** runs as root in the user namespace with `DropCapability=ALL` plus `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID` and `SYS_NICE` (the compose adds only `SYS_NICE`; with none the plugin step dies on `cp: failed to preserve ownership … Operation not permitted`), and `Sysctl=net.ipv4.ip_unprivileged_port_start=0` for nginx on port 80, as the compose's own `sysctls`. Three traps: (1) the image's nginx resolver is `DNS_NAMESERVER=127.0.0.11`, Docker's, so `/ds-vpath/` (the editors) answers 502 (`send() failed (111: Connection refused) while resolving, resolver: 127.0.0.11:53`) on Podman; the unit starts through `/bin/sh -c` that sets `DNS_NAMESERVER` from `/etc/resolv.conf` and then runs the image's `/docker-entrypoint.sh`; (2) `DOCUMENT_SERVER_URL_EXTERNAL` must be defined, even empty, or nginx dies on `unknown "document_server_url_external" variable` (the image's envsubst only fills defined variables); (3) the Identity service (Java) exits with no message unless `SPRING_PROFILES_ACTIVE=minified,stage` and the `JDBC_*` variables are set, which the compose puts in the service's environment. The whole `.env` of the compose is not loaded: only what the services read is in the app's `.env`. `ReadOnly=true` was not tried (supervisord, .NET, Node and Java writing into the image and into `/app/onlyoffice/data`). **docspace-docs** is the Document Server as in the onlyoffice app (six capabilities, root in the namespace), with `JWT_HEADER=AuthorizationJwt` and `JWT_IN_BODY=true` as the compose asks; it has its own secret, not the onlyoffice app's. **docspace-mysql** takes `ReadOnly=true` with `Tmpfs=/tmp` and `/var/run/mysqld`, `User=999:999` and no capability. **docspace-opensearch** takes `DropCapability=ALL` and `UserNS=keep-id:uid=1000,gid=1000` with a host-owned data folder; the compose's 4 GB heap and `memlock` are not used (a rootless user cannot raise the lock limit): the heap is 1 GB. `ReadOnly=true` not tried (the Elasticsearch it resembles refuses it, see diskover). Verified end to end (2026-12-19): the first-run wizard through the API (`PUT /api/2.0/settings/wizard/complete`, with the password hashed by PBKDF2-SHA256 as the settings say), sign-in, a new `.docx`, the editor config with a JWT that verifies against the shared secret, and a docx→pdf conversion by the Document Server that fetched the file from the app. About 4.4 GB of RAM in use (MySQL 0.7, OpenSearch 1.5 with a 1 GB heap, Document Server 0.6, app 1.5). The portal was not opened in a browser, and not behind the tailnet's HTTPS: its nginx passes `X-Forwarded-Proto` through.

### passbolt

Passbolt Community Edition from the project's `docker-compose-ce.yaml` (`5.19.0-1-ce`): the app and MariaDB (`mariadb:10.11.20`, as the compose), on a network of their own (`passbolt-net`, alias `db`). The `-non-root` image variant is used (nginx on 8080, no capability). **No install option** (rule 22): the compose is these two pieces and the project supports only MariaDB/MySQL and PostgreSQL through the same settings; nothing optional to switch. Measured (2026-12-19, by hand and through the Quadlet generator): **passbolt** takes `DropCapability=ALL` and `UserNS=keep-id:uid=33,gid=33` (`www-data`), with `Tmpfs=/tmp` and `/run`; `ReadOnly=true` is refused: the entrypoint writes `/etc/environment`, the GPG home, `/etc/passbolt/certs` and `/var/log/passbolt`. The GPG keys and JWT keys (`/etc/passbolt/gpg`, `/etc/passbolt/jwt`) are generated on the first start into host-owned folders: they must be backed up with the database, or the users' encrypted data cannot be read. **passbolt-mariadb** takes `ReadOnly=true` with `Tmpfs=/tmp` and `/run/mysqld`, `User=999` and no capability. Passbolt only works over HTTPS (`APP_FULL_BASE_URL` is the tailnet address); the health check sends `X-Forwarded-Proto: https` for that reason. The first administrator is created by a button (`cake passbolt register_user`), which prints the setup link; invitations need SMTP (`EMAIL_*`). The version tag (`5.19.0-1-ce`) is not the GitHub release (`v5.19.0`), so it is followed on the registry.

### formbricks

Formbricks from the project's `docker/docker-compose.yml` (`6.3.1`): the app, PostgreSQL (`pgvector/pgvector`, tag `1.0.0-pg18`: the compose's `pg18`, pinned), Valkey, SpiceDB (`authzed/spicedb:v1.57.1`), the Hub (`ghcr.io/formbricks/hub`) with its worker, and Cube (`ghcr.io/formbricks/cube:1.8.40-2`), on a network of their own (`formbricks-net`, aliases `postgres`, `redis`, `spicedb`, `hub`, `cube`). **No install option** (rule 22): Formbricks v6 refuses to start without SpiceDB (`AUTHZED_ENABLED=true`, `AUTHZED_CONSISTENCY=fully_consistent`), the Hub and Cube (`validate-env` lists their variables as required), so nothing can be left out; the compose's optional profiles (taxonomy, local LLM, `authzed-ops`) are not offered. The compose's one-shot services are folded in: `formbricks-migrate` is the app's own start script (it migrates before it starts; the compose's `SKIP_STARTUP_MIGRATION` is for several replicas), `hub-migrate` is a `goose ... up && river migrate-up` before `hub-api` in the Hub's command, `spicedb-migrate` is an `ExecStartPre` of the SpiceDB unit (`datastore migrate head`), and `authzed-db-bootstrap` is a script in PostgreSQL's `docker-entrypoint-initdb.d` that creates the `spicedb` role and database on the first start. Measured (2026-12-19, by hand and through the Quadlet generator): everything takes `DropCapability=ALL` and `ReadOnly=true`. **Order matters:** the app must migrate before the Hub, because Prisma refuses a database that already has the Hub's tables (`P3005`, "the database schema is not empty"), so the Hub is `After=formbricks.service` and the app only `Wants=` it. The app's migration runner writes `packages/database/.prisma-migrations` inside the image: without a `Tmpfs=` there (`mode=1777`) it fails under `ReadOnly=true` with only `Schema migration batch failed` in the log (Prisma's stderr is not shown); it is the app's `UserNS=keep-id:uid=1001,gid=101` (`nextjs`). PostgreSQL (`User=999`) wants its data folder owned by 999 (`podman unshare chown`), and the pgvector 18 image keeps the data in `/var/lib/postgresql/18/docker`, so the volume is the parent. Cube's image is distroless (no shell): its health check is a `CMD` with no spaces in the JavaScript, because Podman splits `CMD` on spaces and ignores the quotes (`Unterminated string constant`). SpiceDB gets the database password through `PGPASSWORD`, not in the URI, since its image has no shell either. The Hub's worker is checked with `pgrep`. Verified: all seven healthy, `/health` answers 200 and `/` redirects to `/setup/intro`; a survey was not created in a browser. File uploads go to a local folder (`uploads`); S3 is configured with `S3_*`.

### orcah-studio

Orcah Studio (formerly Edit Mind) from the project's `docker-compose.yml` (CPU variant; the `cuda` one is not offered): `orcah-studio` (the web app, `edit-mind-web`, port 3745), `orcah-studio-jobs` (`edit-mind-background-jobs`, the BullMQ queue, port 4000), `orcah-studio-ml` (`edit-mind-ml`, a WebSocket server on 8765 with Whisper, YOLO, DeepFace and BLIP), `orcah-studio-chroma` (`chromadb/chroma:1.3.5`), PostgreSQL (`16.16-alpine`, as the compose's 16) and Redis (`7.4.8-alpine`; the compose's `redis:7`), on a network of their own (`orcah-studio-net`, aliases `web`, `background-jobs`, `ml`, `chroma`, `postgres`, `redis`). **No install option** (rule 22): all six are needed; the language model (Ollama or Gemini) is a setting in the `.env`, not a container. **Pinned by digest**: the project publishes only `latest` (and `main-<sha>`) for its three images although it has GitHub releases (0.40.1), so the digest is the pin. Measured (2026-12-20, by hand and through the Quadlet generator): the three project images run as root in the user namespace with `DropCapability=ALL` and no capability added, on a writable root (`ReadOnly=true` and a non-root `User=` were not tried: the images have no declared user and the ML service writes models and caches, so they stay at drop-all); PostgreSQL and Redis take `ReadOnly=true`, `User=70` and `User=999`; Chroma takes drop-all, root. The database password is not in the `.env`: the app and the jobs build `DATABASE_URL` in their command from a secret. The ML service has no `curl`: its health check opens a TCP connection with Python, because any HTTP request gets `426 Upgrade Required` (it is a WebSocket server). **First start is slow:** the ML service downloads about 4.3 GB of models (Whisper `medium`, BLIP, YOLO, DeepFace) before it listens, 6 minutes here, so its start period is 900 s; the jobs container also downloads the embedding models, and mounts the models folder at `/ml-models` as well as `/app/ml-models` because it writes `/ml-models/embedding-models`. The data folder and the media folder are `:z` (shared by the three containers). Verified: all six healthy, the web answers 200; no video was indexed.

**GPU not offered** (2026-12-23, GTX 1050 Ti): `edit-mind-ml:latest-gpu` (7.4 GB to download, 14 GB on disk) ships PyTorch 2.9.1+cu128, built
for `sm_70` and newer. On Pascal (`sm_61`) `torch.cuda.is_available()` is still true, so the service picks the card and every kernel fails
(`cudaErrorNoKernelImageForDevice`); Whisper would ask for `int8_float16`, which CTranslate2 does not list for this card. Not tried on a
Volta or newer card, so indexing with and without the GPU and `GPU_FRAME_DECODE` were not measured.

### netbox

NetBox from `netbox-community/netbox-docker` (image `netboxcommunity/netbox:v4.7-5.1.2`, the NetBox version and the docker-project version in one tag, so the version is followed on the registry): `netbox` (granian on 8080), `netbox-worker` (`rqworker`, same image), `netbox-postgres` (`postgres:18.4-alpine`, the compose's `18-alpine`) and two Valkey (`9.1.1-alpine`; the compose's `9.1-alpine`): `netbox-valkey` for the queue (`--appendonly yes`) and `netbox-valkey-cache` for the cache (nothing kept), on a network of their own (`netbox-net`, aliases `postgres`, `redis`, `redis-cache`). **No install option** (rule 22): the compose is these five containers and NetBox needs PostgreSQL; nothing to switch. Measured (2026-12-20, by hand and through the Quadlet generator): everything takes `DropCapability=ALL` and `ReadOnly=true` with `Tmpfs=/tmp`; the NetBox containers run as the image's `netbox` user (`User=999`; the compose's `netbox:root` is the same uid) with the media, reports and scripts folders owned by it and `:z` (shared by the app and the worker). The passwords are not in the `.env`: the project's `configuration.py` reads `/run/secrets/<name>` (`db_password`, `redis_password`, `redis_cache_password`, `secret_key`, `api_token_pepper_1`, `superuser_password`), so they are file secrets with a **relative** `target=`; an absolute `target=/run/secrets/...` fails on a read-only root (`crun: open ... /run/secrets/...: No such file or directory`), because Podman creates the `/run/secrets` folder only for a relative target. PostgreSQL reads `POSTGRES_PASSWORD_FILE`, and the Valkey units take `--requirepass` from the file through `sh -c` (the images are Alpine). **The first start is long:** the migrations (about 250 of them) and the search index take 4 minutes of CPU here, and a start timeout of 240 s killed it in the middle (it resumes on the next try), so the start period is 420 s and `TimeoutStartSec` is 600. The superuser is created at the first start from `SUPERUSER_NAME`/`SUPERUSER_PASSWORD` (the generated secret is the login the install prints). Verified: all five healthy, the login form accepts the generated password (302 to `/`) and `/api/status/` answers; no device was created.

### piwigo

Piwigo as the linuxserver.io build (`lscr.io/linuxserver/piwigo`, the only maintained container image of the project; the version follows the `docker-piwigo` release, e.g. `16.5.0-ls373`) with MariaDB (`mariadb:10.11.20`, alias `db`), on a network of their own (`piwigo-net`). **No install option** (rule 22): Piwigo supports MySQL/MariaDB only, and the build asks for a separate database server. Measured (2026-12-20, by hand and through the Quadlet generator): `User=0:0` with `UserNS=keep-id:uid=1000,gid=1000` and `PUID=1000`/`PGID=1000` (the folders stay the user's, no `podman unshare`); `PUID=0` (root in the namespace, as the other linuxserver apps here) makes php-fpm refuse to start (`[pool www] please specify user and group other than root`), the same as diskover. `DropCapability=ALL` plus `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `NET_BIND_SERVICE`, `SETGID` and `SETUID` (s6 and nginx on port 80). `ReadOnly=true` was not tried (linuxserver builds write into the image). MariaDB takes `ReadOnly=true`, `Tmpfs=/tmp` and `/run/mysqld`, `User=999` and no capability. The database password is the generated secret, shown at install: it is typed once into Piwigo's installer (host `db`, user `piwigo`, database `piwigo`), which also asks for the administrator. Verified: both healthy, the installer accepted the database and created the 35 tables, and the gallery page answers; no photo was uploaded.

### projectsend

ProjectSend as the linuxserver.io build (`lscr.io/linuxserver/projectsend`, the project's container image; the version follows the `docker-projectsend` release, e.g. `r2098-ls13`) with MariaDB (`mariadb:10.11.20`, alias `db`), on a network of their own (`projectsend-net`). **No install option** (rule 22): ProjectSend supports MySQL/MariaDB only. Measured (2026-12-20, by hand and through the Quadlet generator): the same as piwigo: `User=0:0` with `UserNS=keep-id:uid=1000,gid=1000` and `PUID=1000`/`PGID=1000` (php-fpm refuses `PUID=0`), `DropCapability=ALL` plus six capabilities, `ReadOnly=true` not tried; MariaDB takes `ReadOnly=true`, `User=999`. The installer has three steps and the first one needs two clicks: the database form with **Check** (nothing is written), then **Start** (writes `sys.config.php`, which the image links into `/config/projectsend`, so it survives a recreate), then the site and administrator form. The database password is the generated secret shown at install. Verified: both healthy, the installer ran to `install-success` through HTTP (30 tables) and the front page answers 200; no file was shared.

### pydio-cells

Pydio Cells from the project's `tools/docker/compose/basic` (and `multibind`) compose: `pydio-cells` (`docker.io/pydio/cells:5.1.2`) and `pydio-cells-mysql` (`mysql:8.4.13`, the version the other apps here use; the compose has `mysql:8`) on a network of their own (`pydio-cells-net`, alias `mysql`). **Version line:** GitHub's "latest" release is `v4.4.19` (the maintenance line) but the Docker `latest` tag is `5.1.2`, as is the compose's `latest`; this uses 5 and follows the `5.x` tags on the registry (`upstream = registry:`). **No install option** (rule 22): the compose is these two containers (the project's other variants add MongoDB, etcd, a proxy or HA, which are different deployments). The unattended install is the project's `CELLS_INSTALL_YAML`: `install.yml.tpl` (kept in the app's folder, copied once to the host, mounted read-only) has the sites, the admin and the database, with `@PYDIO_URL@`, `@ADMIN_PASSWORD@` and `@DB_PASSWORD@` placeholders that the container's command fills with `sed` into `/tmp/install.yml` from the `.env` and the secrets, so no password is in a file at rest. **Two addresses (two sites):** Cells builds its links from each site's `reverseproxyurl`, so the tailnet name is the site on 8080 and `http://localhost:8350` the site on 8081 (published as 8350, for recovery on the machine); another name needs another site. Measured (2026-12-20, by hand and through the Quadlet generator): both containers take `DropCapability=ALL` and `ReadOnly=true` (Cells with `Tmpfs=/tmp` and the data in `/var/cells`, as root in the user namespace; the image runs as root and has no declared user); MySQL with `Tmpfs=/tmp` and `/var/run/mysqld`, `User=999:999`. The image's `wget` is BusyBox: `--max-redirect` does not exist, so the health check is a plain `wget -q -O /dev/null`. **The first start installs Cells** (database, indexes, services): about 90 seconds here, so the start period is 240 s. Verified: both healthy, the two sites answer 200, and the admin's generated password gets a session token from the frontend API; no file was uploaded and the install was not opened in a browser.

### libredesk

Libredesk from the project's `docker-compose.yml` (`v2.10.0`): `libredesk` (`docker.io/libredesk/libredesk`, the single Go binary, port 9000), `libredesk-postgres` (`postgres:17.12-alpine`, the compose's `17-alpine`) and `libredesk-redis` (`redis:7.4.8-alpine`, the compose's `7-alpine`), on a network of their own (`libredesk-net`, aliases `db` and `redis`). **No install option** (rule 22): the compose is these three and Libredesk needs both PostgreSQL and Redis. The project's command (`--install --idempotent-install`, `--upgrade`, then the server) is the container's `sh -c`, so the schema is created and upgraded at every start. **No `config.toml`:** the settings come from `LIBREDESK_*` environment variables (a double underscore is a dot: `LIBREDESK_DB__HOST`), which the binary reads over the image's own `config.toml`; the three secrets (database password, the 32-character encryption key, the system user's password) are `type=env` secrets, so none is in a file at rest. Measured (2026-12-20, by hand and through the Quadlet generator): all three take `DropCapability=ALL` and `ReadOnly=true` with `Tmpfs=/tmp` (Libredesk as root in the user namespace, with the uploads folder as its only volume; PostgreSQL `User=70`, Redis `User=999`). **The system user's password must be strong** (10 to 72 characters with an upper case letter, a lower case one, a digit and a special character), or the binary stops at start with `system user password is not strong`: the generated secret is `Ld1!` plus 20 hex digits. The login is the user `System` (its e-mail is the string `System`). Verified: all three healthy, the front page answers 200 and the API login with the generated password returns the user; no inbox was configured.
