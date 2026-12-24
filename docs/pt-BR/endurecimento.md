# Endurecimento, o que foi medido

**[🇬🇧 Read in English](../hardening.md)**

O que cada imagem de fato aceitou, container por container. A regra 20 das
[convenções](./convencoes.md) manda nunca copiar o bloco de hardening de outro
serviço às cegas — o que uma imagem tolera só se descobre testando. É aqui que
esses testes ficam guardados, para a próxima pessoa não pagar por eles de novo.

A primeira tabela é gerada a partir das units, e o [`check.py`](../../check.py)
a confere: linha que deixa de bater com seu `.container` reprova. O resto é
conhecimento que nenhum arquivo responde — uma mensagem de erro, um uid, um
motivo — e se mantém na mão.

## Estado medido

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
| `paperless-ngx-postgres` | yes | **none** + `User=70` |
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
| `pixelfed` | não | 1 (`net_bind_service`) + `UserNS=keep-id:uid=33,gid=33` |
| `pixelfed-horizon` | sim | **none** + `UserNS=keep-id:uid=33,gid=33` |
| `pixelfed-mariadb` | sim | **none** + `User=999` |
| `pixelfed-redis` | sim | **none** + `User=999` |
| `pixelfed-scheduler` | sim | **none** + `UserNS=keep-id:uid=33,gid=33` |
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
| `reitti-tile-cache` | não | 4 (`chown`, `net_bind_service`, `setgid`, `setuid`) |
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
| `linkstack` | no | 1 (`net_bind_service`) |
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
| `formbricks-cube` | yes | **none** |
| `pairdrop` | yes | **none** + `User=65534` |
| `grocy` | no | 6 (`chown`, `dac_override`, `kill`, `net_bind_service`, `setgid`, `setuid`) |
| `haproxy-manager` | no | 5 (`chown`, `dac_override`, `kill`, `setgid`, `setuid`) |
| `archivebox` | no | **none** + `UserNS=keep-id:uid=911,gid=911` |
| `attic` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `attic-postgres` | yes | **none** + `User=70` |
| `mealie` | yes | **none** + `UserNS=keep-id:uid=911,gid=911` |
| `mealie-postgres` | yes | **none** + `User=70` |
| `netbox-worker` | yes | **none** + `User=999` |
| `netbox-valkey-cache` | yes | **none** + `User=999` |
| `netbox-valkey` | yes | **none** + `User=999` |
| `netbox-postgres` | yes | **none** + `User=70` |
| `netbox` | yes | **none** + `User=999` |
| `pinchflat` | no | **none** |
| `wizarr` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `qbittorrent` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `flaresolverr` | no | **none** |
| `autobrr` | yes | **none** + `UserNS=keep-id:uid=1000,gid=1000` |
| `libredesk-redis` | yes | **none** + `User=999` |
| `libredesk-postgres` | yes | **none** + `User=70` |
| `libredesk` | yes | **none** |
| `pydio-cells-mysql` | yes | **none** + `User=999:999` |
| `pydio-cells` | yes | **none** |
| `projectsend-mariadb` | yes | **none** + `User=999` |
| `projectsend` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) + `User=0:0` |
| `piwigo-mariadb` | yes | **none** + `User=999` |
| `piwigo` | no | 6 (`chown`, `dac_override`, `fowner`, `net_bind_service`, `setgid`, `setuid`) + `User=0:0` |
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
| `rustdesk` | yes | 5 (`chown`, `dac_override`, `fowner`, `setgid`, `setuid`) |
| `node-red` | no | **none** + `UserNS=keep-id` |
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

## Zero capabilities: quem aceitou, quem recusou

O `DropCapability=ALL` é o passo mais barato e a maioria das imagens aceita.
Estas são as que não aceitaram, e onde o entrypoint insiste em escrever.

| Aceitou (foi a zero capabilities) | Recusou, e onde o entrypoint escreve |
| --- | --- |
| memos, syncthing | nginx, omni-tools → `/etc/nginx/conf.d/default.conf` |
| | netbootxyz → `/var/lib/nginx/logs` |
| | owncloud → `/var/www/owncloud/custom` |
| | stirling-pdf → `/tmp/stirling-pdf` |
| | freshrss → `/etc/localtime` |
| | gitea, calibre-web-automated → o lock do s6-overlay |
| | audiobookshelf → uma exceção no start |

## De quem os arquivos ficam no host

`UserNS=keep-id` não é hardening — só decide quem é dono dos arquivos num bind
mount. `User=` é, e muda a resposta:

| config | uid no host |
| --- | --- |
| default | 1000 (você) |
| `UserNS=keep-id` | 1000 (você) |
| `User=1000` | **100999** |

### photoprism e stash numa GPU NVIDIA

O `photoprism` oferece `gpu=nvidia`: NVENC para vídeo, medido numa GTX 1050 Ti com o endurecimento inalterado (`h264_nvenc: created clip.avi.avc`).
Os modelos de IA dele (ONNX, não TensorFlow desde a 261029) ficam na CPU. O instalador da imagem só baixa bibliotecas CUDA 13 (uns 2 GB),
que não suportam Pascal: todo modelo falhou com erro `cublasStatus_t` e caiu para a CPU. Não foi testado numa placa mais nova.

O `stash` oferece `gpu=nvidia` por uma imagem de terceiros, `nerethos/stash-jellyfin-ffmpeg`: o ffmpeg da oficial vem sem NVENC
(`Unknown encoder 'h264_nvenc'`) e o projeto não publica imagem CUDA. Medido numa GTX 1050 Ti: o Stash achou o `h264_nvenc` e transcodificou
1080p para 720p decodificando e codificando na placa. O drop-in desliga o `ReadOnly` (senão a partida cai em `groupmod: cannot lock /etc/group`)
e testa a saúde com `python3` (a imagem não tem `wget` nem `curl`); `DropCapability=ALL` e `NoNewPrivileges` continuam. Os codificadores VAAPI (Intel, AMD)
da imagem oficial não são oferecidos: não medidos.

## Dispositivos do host (GPU, USB) no Podman rootless

`AddDevice=` entrega um dispositivo do host ao container (no painel, Personalizar → Dispositivos). Para um dispositivo de um grupo
(`/dev/dri/renderD128` é `root:render`, `/dev/ttyUSB0` é `dialout`) o container também precisa dos grupos do seu usuário:
`GroupAdd=keep-groups` (no painel, "Grupos do container"; **só o crun o respeita**: confira com `podman info --format '{{.Host.OCIRuntime.Name}}'`, porque o openSUSE pode trazer o `runc`, que descarta os grupos, e um container que não é root leva "permission denied" mesmo com o seu usuário em `render` e `video` — medido em 10/12/2026 — enquanto um container que roda como root ainda abre o nó pela ACL do dispositivo). Com o crun o container que não é root o abre (medido: `podman --runtime crun`); instalar o crun não o torna o padrão: ponha `runtime = "crun"` em `[engine]` de um drop-in como `~/.config/containers/containers.conf.d/60-crun.conf` (o openSUSE traz o `00-suse-containers.conf` fixando o runc, e os drop-ins vencem o `containers.conf`). O painel avisa no botão da GPU quando o runtime não é o crun. Passe só o nó de que o app precisa
(`renderD128`), não o `/dev/dri` inteiro. Sem os grupos o dispositivo aparece, mas o app recebe "permission denied". O botão
"Usar a placa de vídeo (GPU)" adiciona as duas linhas. O seu usuário precisa estar no grupo no host (`usermod -aG render,video`, com
novo login) quando o serviço roda fora de uma sessão gráfica.

## Recusas registradas

O erro que apareceu, para não se repetir a tentativa. Esta é a metade que não se
gera: container que sobe e responde prova que o hardening funciona, e só a
mensagem prova por que ele não vai além.

| Container | Ajuste | O que aconteceu |
| --- | --- | --- |
| `ferdium-server` | `ReadOnly=true` | o entrypoint faz `git clone` das receitas e escreve `/home/node/.gitconfig` |
| `ferdium-server` | `User=1000` | `EACCES: mkdir '/usr/local/lib/node_modules/pnpm'` — instala o pnpm global a cada start |
| `filebrowser` | sem `UserNS=keep-id` | `could not open database: open /home/filebrowser/data/database.db: permission denied` |
| `filebrowser` | porta interna 80 | `Server error: listen tcp 0.0.0.0:80: bind: permission denied` sob keep-id |
| `filebrowser` | `ReadOnly=true` com o `cacheDir` padrão | `cacheDir failed to create cache directory: mkdir tmp: read-only file system` — resolvido apontando o `cacheDir` pro volume |
| `authentik-worker` | `DropCapability=ALL` sem nada adicionado | `chown: /data`, depois `chmod: /data`, depois `setpriv: setresuid failed` — o entrypoint ajusta os volumes como root e desce para o usuário do authentik, então precisa de cinco. O papel de **servidor** da mesma imagem não precisa de nenhuma, porque o `User=1000` faz o entrypoint pular esse trecho; o worker é `User=0` porque o socket do podman que ele monta pertence ao usuário do host, que mapeia para 0 |
| `vaultzap` | `Secret=` com `type=mount` | `make mountpoint: read-only file system` — usar `type=env`. Não é regra geral: no mesmo Podman 6.0.2, o `owntracks-mosquitto` monta um secret `type=mount` sob `ReadOnly=true`, com e sem `UserNS=keep-id` |
| `tor` | `DropCapability=ALL` só com `chown`, `setuid` e `setgid` | `install: can't change permissions of /var/lib/tor: Operation not permitted` — também são necessárias `dac_override` e `fowner` |
| `proxmox` | sem `--privileged` | `ERROR: Please start the container with the --privileged flag!` |
| `toolbx` | instalar pacote com `UserNS=keep-id` | negado; usar `podman exec --user root` |
| `pkvault` | `DropCapability=ALL` sozinho | o container fica `Up` com o app morto: o supervisord segue rodando enquanto o nginx sai com `mkdir() "/var/lib/nginx/tmp/client_body" failed (13: Permission denied)` — o nginx roda como root sobre uma pasta do usuário `nginx`. Sem `CHOWN`: `chown("/var/lib/nginx/tmp/client_body", 100) failed`; sem `DAC_OVERRIDE`: o mesmo `mkdir` |
| `pkvault` | `Tmpfs=/var/lib/nginx/tmp` sem `mode=1777` | enviar um save responde 500: `open() "/var/lib/nginx/tmp/client_body/0000000001" failed (13: Permission denied)` — o nginx guarda ali todo corpo acima de 16 KB, e o tmpfs nasce com dono root. O `--tmpfs` do podman não tem `uid=`; as subpastas que o nginx cria dentro continuam `0700 nginx` |
| `pkvault` | `User=100` | `Error: Can't drop privilege as nonroot user` — o `supervisord.conf` da imagem declara `user=root` |
| `postiz-temporal` | `ReadOnly=true` | `unable to create open /etc/temporal/config/docker.yaml: read-only file system` — o entrypoint renderiza a configuração ali a cada start |
| `postiz` | `DropCapability=ALL` sendo root | o container fica `Up` com o app morto: o nginx sai com `mkdir() "/var/lib/nginx/body" failed (13: Permission denied)`. Como root precisa de quatro para rodar o nginx, e cada falta falha de um jeito: sem `CHOWN` → `chown("/var/lib/nginx/body", 100) failed (1)`; sem `DAC_OVERRIDE` → o mesmo `mkdir`; sem `SETGID` ou `SETUID` → `worker process exited with fatal code 2`. O `UserNS=keep-id:uid=33,gid=33` não precisa de nenhuma |
| `postiz` | `User=1000` | `open() "/var/log/nginx/access.log" failed (13: Permission denied)` — um tmpfs sobre `/var/log/nginx` recebe uma cópia do `access.log` da imagem, do `www-data` com modo 0640. Use `UserNS=keep-id:uid=33,gid=33` |
| `postiz` | `HOME=/root` sem ser root | `EACCES: permission denied, mkdir '/root/.pm2/logs'` — `/root` é 0700, então nenhum tmpfs dentro dele é alcançável. A unit aponta o `HOME` para um tmpfs próprio |
| `postiz` | `ReadOnly=true` com `/root/.cache` em volume | o backend às vezes nunca abre a porta 3000, sem erro em log nenhum: 2 de 9 partidas, contra 0 de 18 com o cache em tmpfs no laboratório — e 1 de 4 na unit instalada, que tem o tmpfs, então não é a causa inteira. `pm2 restart backend` o levanta. O cache tem 244 MB, que o `pnpm dlx prisma` baixa a cada start |
| `postiz` | `PidsLimit=256` | o padrão do repositório é apertado demais aqui: 197 em repouso, pico de 202. A unit usa 512 |
| `zabbix` | `ReadOnly=true` | `/usr/lib/docker-entrypoint/nginx.sh: line 11: /etc/nginx/includes/access-log.conf: Read-only file system` — o entrypoint renderiza a configuração do nginx em `/etc/nginx` a cada start, e um tmpfs por cima esconderia os arquivos da própria imagem ali. O resto (sem capabilities, `User=1997`) é aceito |
| `zabbix-server` | sem `RunInit=true` | `StopSignal SIGTERM failed to stop container in 10 seconds, resorting to SIGKILL` — o entrypoint roda como PID 1 e não repassa o sinal. Com `--init` o stop leva 1–2 s; a unit ainda dá `StopTimeout=30`, a tolerância do compose oficial |
| `postfix` | `ReadOnly=true` | sai com 1 — o `run.sh` reescreve `/etc/postfix/main.cf` a cada start |
| `postfix` | `User=1000` | `chmod: changing permissions of '/scripts/common.sh': Operation not permitted` |
| `postfix` | `DropCapability=ALL` sozinho | container fica `Up` com o app morto: `chown: /var/spool/postfix/private: Operation not permitted` |
| `tsdproxy` | ícone com gradiente no `dash.icon` | o tsdproxy injeta `fill="currentColor"` na raiz do SVG; path sem `fill` próprio vira bloco sólido. Usar monocromático (`si/`, `mdi/`, ou a variante `-light`/`-dark` do selfh.st) |
| immich (os três) | `--cap-drop=NET_RAW` | não faz nada: rootless, o `podman info` declara 11 capabilities padrão e `NET_RAW` não é uma delas. Medido: o `CapEff` fica idêntico com e sem a flag. Só as três units do immich tentavam isso, em 110 |
| quem monta `podman.sock` | só `:z` | sob SELinux o processo fica `container_t` e a API recusa: `permission denied while trying to connect to the docker API`. O serviço sobe **healthy** e não enxerga container nenhum. Usar `SecurityLabelType=container_runtime_t`, não `SecurityLabelDisable` — são oito units: authentik-worker, beszel-agent, casa, dozzle, gitea-runner, homepage, tsdproxy, wud |
| `collabora` | `ReadOnly=true` | `Access to file denied: /opt/cool/child-roots/...` — o tmpfs nasce do root e o coolwsd roda como uid 1001 |
| `collabora` | `DropCapability=ALL` sozinho | `chroot(...) failed (EPERM)` — cada documento roda numa jaula própria |
| `retrom` | `ReadOnly=true` | panic em `packages/telemetry/src/lib.rs:48` — o entrypoint chowna os três volumes a cada start |
| `excalidash-backend` | `User=1000` | `Can't write to /app/node_modules/prisma` — o Prisma escreve dentro da imagem |
| `excalidash-backend` | `ReadOnly=true` | `EROFS: read-only file system, utime '/root/.cache/prisma/...'` |
| `excalidash` | `ReadOnly=true` | o entrypoint gera o `/etc/nginx/nginx.conf` a partir do template a cada start |
| `neko` | `ReadOnly=true` | sobe mas não serve: o supervisord escreve o socket em `/var/run` |
| uma pasta de várias units (`toolbx`, `proxmox`) | um job de backup por unit | o gancho para as units pelo prefixo, numa chamada só; parar muitas leva mais que os 60s padrão, daí o `WEBHOOK_TIMEOUT=180` |
| `windows` | `DISK_TYPE=sata` no Windows XP | ignorado — `writeState "type" "blk"` é fixo para `winxpx*`, e não existe driver virtio para XP |
| `casa` | `User=1000` | `Script must be executed with root privileges.` (saída 12) — o entrypoint se recusa a rodar sem privilégio e baixa para o uid 1000 sozinho, com `gosu` |
| `casa` | `ReadOnly=true` | `groupadd: cannot lock /etc/group` — o entrypoint cria o grupo e o usuário a cada start e ainda faz chown em `/var/lib/casaos`, onde mora a UI, então um tmpfs por cima esconderia a UI |
| `casa` | `DropCapability=ALL` sozinho | sai com 10 em `groupadd: failure while writing changes to /etc/gshadow`. As seis são necessárias, cada uma com seu erro: `chown` (`groupadd`), `dac_override` e `fowner` (`install -d -o` em `/DATA/AppData`, saída 1), `setuid` e `setgid` (`gosu`: `failed switching to "1000:1000"`) e `kill` — sem ela a parada leva 11 s e termina em `SIGKILL` (saída 137), porque o shutdown do entrypoint dá `pkill` nos processos do uid 1000 |
| `casa` | sem `--cgroupns=host` | `Failed to identify the current container!` — o entrypoint procura o próprio id em `/proc/self/cgroup`, e um cgroup namespace privado não mostra nenhum. O plano B dele, um `sed` sobre o `mountinfo`, devolve `storage` (de `.../containers/storage/...`) no lugar do id e nunca chega à busca por hostname |
| `casa` | `SAMBA=N` | nenhum efeito medido: com as seis capabilities o `smbd` não fica de pé de qualquer jeito, e as portas dele não são publicadas |
| `zerobyte` | `SecurityLabelDisable` trocado por `level:s0:c0.c1023` | lê o volume `:Z` de outro container, mas uma pasta rotulada como as do usuário (`cache_home_t`, o mesmo caso de `rclone` e `secrets`) segue com `Permission denied`; o backup exigiria rerrotular as pastas do usuário, então `SecurityLabelDisable=true` fica |

## Notas por app

A prosa que ficava no README de cada app: o que uma imagem recusou, com o erro.

### As units que ainda estavam no padrão do Podman

Medidas exercitando cada app com `DropCapability=ALL` e depois tirando cada capability de um conjunto que funcionava, em pastas vazias do host (volume nomeado copia o dono da imagem e esconde o que o `chown` precisa).

- **Nenhuma precisa**: `monica` (cadastro), `jellyfin` (assistente, varredura da biblioteca, transcodificação), `downtify` (uma música baixada), `owntracks-recorder` (uma posição enviada e listada), `nuvio-kong` (401 sem a chave, mesmas respostas do padrão).
- **`owntracks-frontend`**: o nginx morre com `chown(...client_temp) failed` sem `CHOWN`, `setuid(101)`/`setgid(101) failed` sem `SETUID`/`SETGID`, `bind() to 0.0.0.0:80 failed` sem `NET_BIND_SERVICE`.
- **`dispatcharr`**: sem `CHOWN` `groupmod: failure while writing changes to /etc/gshadow`; sem `DAC_OVERRIDE` `pg_hba.conf: Permission denied`; sem `FOWNER` sai durante a criação do usuário; sem `SETUID`/`SETGID` `su: cannot set user id`/`groups`; sem `KILL` a parada termina em SIGKILL (saída 137).
- **`hermes-agent`**: sem `CHOWN` `/opt/data/.env: Permission denied`; sem `SETUID`/`SETGID` `s6-applyuidgid: fatal`; sem `DAC_OVERRIDE` não sobe; sem `KILL` a parada termina em SIGKILL; sem `FOWNER` sobe, mas registra `chmod: /run/hermes-service: Operation not permitted`.
- **`frigate`** (uma câmera de teste, gravando): sem `CHOWN`/`FOWNER` as pastas de log em `/dev/shm` falham; sem `SETUID`/`SETGID` `s6-applyuidgid: fatal`; sem `KILL` a parada termina em SIGKILL. `DAC_OVERRIDE` não é preciso. **O `PidsLimit` passou de 256 para 1024**: uma câmera já usa cerca de 380, e com 256 ele abortava (`Fatal Python error: Aborted`) mesmo com as capabilities padrão do Podman.
- **`proxmox-backup`** (login, backup, restauração, coleta de lixo): o `chpasswd` falha sem `CHOWN`, o proxy sai sem `KILL`, o Postfix precisa de `DAC_OVERRIDE`, `FOWNER`, `SETUID`, `SETGID`, `NET_BIND_SERVICE` (porta 25) e `SYS_CHROOT` (sem ela o servidor sobe, mas o e-mail falha).
- **`nuvio-db`**: sem `CHOWN` `chown: /var/lib/postgresql/data: Operation not permitted`; sem `DAC_OVERRIDE` o segundo início falha; sem `SETUID`/`SETGID` `failed switching to "postgres"`; `FOWNER` fica pelo `chmod` da pasta de dados. `KILL` não é preciso.
- **`toolbx-*`**: o shell em si não precisa de nenhuma; as seis são para instalar pacotes com `podman exec --user root`. `apt`, `pacman` e `dnf` falham sem `DAC_OVERRIDE` (e, no Ubuntu e no Arch, sem `CHOWN`, `SETUID`, `SETGID`), o `httpd` sem `SETFCAP` (capabilities de arquivo), o `postgresql` sem `FOWNER`.
- **`beszel-agent-nvidia`**, medido numa GTX 1050 Ti (2026-12-22): o agente lê a GPU (`GPU data` com nome, temperatura, 547 MiB de memória) com o `SecurityLabelType=container_runtime_t` da unit e `NoNewPrivileges`. Cuidado com o contrário: com `label=disable` o agente **não viu GPU** (`GPU data=map[]`), e um `podman run --entrypoint nvidia-smi` solto sob `container_runtime_t` é recusado (`Permission denied` no exec do binário injetado pelo CDI) enquanto o agente, que chega a ele de outro jeito, funciona; então teste com o agente, não com o `nvidia-smi` à mão. A unit não define `User=` nem `UserNS=`, então o root é o usuário do host e os devices abrem.

### ackee

O padrão é o compose do projeto: o Ackee mais o MongoDB. `DropCapability=ALL` funciona; `ReadOnly=true` não (`EROFS: read-only file system, open 'dist/index.html'`: ele monta as páginas ao iniciar).

### activepieces

Medido na `0.94.0` no modo de container único (`AP_DB_TYPE=PGLITE`, `AP_REDIS_TYPE=MEMORY`): `DropCapability=ALL` mais
`NET_BIND_SERVICE` e `NoNewPrivileges`, com `PidsLimit=512` (38 processos em repouso). Sem `NET_BIND_SERVICE` o servidor
morre ao iniciar com `listen EACCES` (ele escuta na porta 80 por dentro). Sobe e fica saudável em 15 s; uma parada sem fluxo
rodando leva 2 s.

Recusado: `ReadOnly=true` (com `/tmp` em tmpfs) — o Redis embutido grava os binários dele ao iniciar (`ENOENT … mkdir
'/usr/src/app/redis-binaries'`) e o cache das peças também fica em `/usr/src/app`, então exigiria vários caminhos graváveis.
Sem `User=`: a imagem roda como root e guarda os dados em `/root/.activepieces`.

Os dois secrets são obrigatórios: sem `AP_ENCRYPTION_KEY` e `AP_JWT_SECRET` o container sai ao iniciar. Os fluxos rodam com
`AP_EXECUTION_MODE=UNSANDBOXED` (como no compose oficial): o sandbox precisa de privilégios que o `DropCapability=ALL` tira.
O modo de instalação `full` (app + worker + PostgreSQL + Redis, do compose oficial; rodado à mão numa rede de teste): o PostgreSQL (`pgvector:0.8.0-pg14`)
e o Redis (`7.0.7`) aceitaram tudo — raiz somente leitura com `/tmp` e `/var/run/postgresql` em tmpfs, nenhuma capability, `User=999`; a
extensão `vector` é criada. O worker também precisa de `NET_BIND_SERVICE`, como o app: depois de alcançar o app ele mesmo abre a porta 80, e sem a capability morre
com `Uncaught exception in worker: listen EACCES … 0.0.0.0:80` — o que um teste sem app para conectar nunca mostra (uma primeira nota
aqui dizia que o worker não precisava de nenhuma, e estava errada). Ele tenta o socket de novo até o app subir e então registra `Connected to API server`; o health dele é `pgrep -f "packages/server/[w]orker"` (os colchetes impedem que o shell da
própria sonda case). Um worker, não as cinco réplicas do compose.
Memória, medida num host (cgroup de cada unit, 4 núcleos): a instalação embutida usa uns 1,5 GB dois minutos depois de subir e 2,3–2,4 GB
depois de treze execuções de um fluxo com webhook + código (pico de 2,45 GB; um processo Deno por execução fica, 93 processos no total); com
teto de 3,2 GB ela foi morta na primeira execução, então dê mais. O modo `full` usa uns 3,5 GB em repouso e 4,0 GB depois das mesmas execuções: o app
2,7 GB (o servidor de API guarda o catálogo de peças na memória), o worker 1 GB (67 processos), o PostgreSQL 0,25 GB, o Redis 20 MB. O banco embutido é o modo "hobbyist" do projeto: não escala para vários nós e passar
para o PostgreSQL depois recomeça do zero — este repositório o adota como padrão por enquanto porque o app deixa a escolha (um container só, um volume
para o backup), pela antiga regra de SQLite primeiro; a regra 22 como está agora faz do modo `full` do projeto o padrão e deste uma opção, o que ainda não foi aplicado aqui. Não testado: um fluxo de verdade com webhook pela tailnet.

### adguardhome-sync

A imagem distroless do projeto, configurada por variáveis de ambiente: `DropCapability=ALL` e `ReadOnly=true`. Sem checagem de saúde, a imagem não tem shell.

### adventurelog

Medido na `v0.14.0`, a imagem tudo-em-um (um container roda Node, Django/gunicorn, nginx, memcached e um worker de tarefas sob o supervisord)
ao lado de `postgis/postgis:16-3.5`. O banco aceitou tudo: raiz somente leitura com `/tmp` e `/var/run/postgresql` em tmpfs, nenhuma capability,
`User=999`. O app precisa de cinco capabilities, achadas uma por erro: `NET_BIND_SERVICE` (o nginx na 80), depois `SETUID` e `SETGID` (o memcached
e o nginx viram `nobody`: `failed to drop supplementary groups`), `CHOWN` (`chown("/var/lib/nginx/body")`) e `DAC_OVERRIDE` (o nginx abrindo o
`access.log`: `Permission denied`); o `FOWNER` não foi preciso. Recusado: `ReadOnly=true` (não tentado: o supervisord, o nginx e o gunicorn gravam em
vários caminhos) e um `User=` que não seja root (a imagem começa como root e troca de usuário sozinha).

O PostgreSQL com PostGIS não é escolha: as configurações do backend fixam `django.contrib.gis.db.backends.postgis`, e não há caminho com SQLite ou
SpatiaLite. Por isso este app tem dois containers. A imagem do banco é só amd64, então o app é listado só para amd64, embora a imagem do app
também seja publicada para arm64.

O primeiro início leva uns 90 s (migrações); um seguinte, 15–20 s, daí `HealthStartPeriod=120s`. Saudável, o app usa uns 420 MB e o banco uns 165 MB.
O login confere a origem da página com o `SITE_URL`: aberto por outro endereço (o IP local e a porta) responde 403, então o endereço da unit é o da
tailnet. Testado pelo navegador: o login com a conta de administrador gerada chega ao painel. Não testado: armazenamento S3, as integrações, uma viagem de verdade.

**Sem opção de instalação** (regra 22): o `docker-compose.yml` do projeto na `v0.14.0` tem exatamente estes dois containers, o app tudo-em-um e o `postgis/postgis:16-3.5`, e os dois estão aqui com a mesma imagem e o mesmo usuário, banco e healthcheck. O banco não é uma escolha: o `settings.py` fixa `django.contrib.gis.db.backends.postgis` (GeoDjango), então não há modo SQLite nem MySQL, e a extensão é obrigatória. Também não há peça opcional (nenhum container de cache, busca ou worker: o memcached e o worker de jobs rodam dentro da imagem do app).

### affine

Medido na `0.27.4` com `pgvector/pgvector:0.8.0-pg16` e `redis:7.4-alpine`, rodados à mão numa rede de teste com as flags das units.
O PostgreSQL e o Redis aceitaram tudo: raiz somente leitura (`/tmp` e `/var/run/postgresql` em tmpfs), nenhuma capability, `User=999` (os volumes
recebem o dono 999). O app aceita `DropCapability=ALL` sem acrescentar nada (ele escuta na 3010, não numa porta privilegiada) e
`ReadOnly=true` com dois tmpfs: sem `/app/src` ele morre ao iniciar com `EROFS: read-only file system, mkdir '/app/src'`, e o `/tmp` também é
preciso. Sem `User=`: a imagem roda como root e guarda os dados em `/root/.affine`.

O PostgreSQL e o Redis não são escolha: o servidor guarda os dados no PostgreSQL (Prisma, com a extensão pgvector) e usa o Redis para cache e
filas; o projeto não oferece modo embutido nem SQLite. O compose oficial também tem um container de uso único, `affine_migration`; aqui o mesmo
script (`self-host-predeploy.js`) roda antes do servidor no próprio comando de início do app, que é o que o compose faz a cada `up` de qualquer jeito.
A senha do banco é um secret gerado, posto no endereço de conexão ao iniciar, no lugar do `POSTGRES_HOST_AUTH_METHOD=trust` do compose.

Sobe em 10–14 s, o `/info` responde `AFFiNE 0.27.4 Server`; o health é um `fetch` do Node, já que a imagem não tem curl nem wget. Em repouso o app usa
uns 300 MB, o PostgreSQL 70 MB e o Redis 10 MB. Testado: a primeira conta de administrador criada por `/api/setup/create-admin-user` e o login por
`/api/auth/sign-in`, e a página de login do app web carregada num navegador. Não testado: um espaço de trabalho com documentos e anexos, o cliente de desktop, e-mail, IA ou o indexador.

**Sem opção de instalação** (regra 22), conferido no `compose.yml` oficial da `v0.27.4`: ele tem o servidor, a migração de uma vez só, o Redis e o PostgreSQL com pgvector, e todos estão aqui (a migração dentro do comando de início do app, como dito acima). A única peça que o projeto cita além deles é o indexador de texto completo (`AFFINE_INDEXER_ENABLED`, apoiado em Manticore Search ou Elasticsearch): o compose o deixa em `false`, que também é o padrão da própria aplicação (`indexer/config.ts`), e não traz container para ele, então não é oferecido aqui.

### agent-zero

Medido na `v2.16` (cerca de 8,8 GB em disco: uma imagem baseada no Kali que roda o supervisord com o app web, o SearXNG e um servidor SSH). As três
capabilities saíram de tirar uma de cada vez de um conjunto que funciona: `NET_BIND_SERVICE` (o app web escuta na 80 por dentro), e `SETUID` e `SETGID`
(o SearXNG inicia como usuário próprio: só com `NET_BIND_SERVICE` ele sai com 127 em loop). `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `KILL`, `SYS_CHROOT`
e `AUDIT_WRITE` não foram precisas: a página, o login e o SearXNG respondem com todas tiradas. Recusados: `ReadOnly=true` (o script de início
copia a aplicação para `/a0` e grava em `/root`: `cp: cannot create regular file '/root/.bashrc': Read-only file system`) e um `User=` que não seja
root (o supervisord e o servidor SSH rodam como root, e a imagem começa como root).

Em repouso ele mantém 36 processos (pico de 42) e cerca de 1,2 GB, então `PidsLimit=1024` deixa folga para o que o agente abre (um navegador,
código próprio); isso não foi medido sob carga. Um início leva alguns minutos, daí `HealthStartPeriod=180s`. Testado: o login com `AUTH_LOGIN` e
`AUTH_PASSWORD` chega à página inicial. Não testado: um modelo, uma tarefa, o servidor SSH nem as ferramentas de navegador.

### airsonic-advanced

A imagem do próprio fork mantido. São necessárias `CHOWN`, `SETGID` e `SETUID` (o entrypoint troca de usuário). A porta é publicada só no loopback, porque a primeira conta é `admin`/`admin`. `ReadOnly=true` não foi testado. A versão da linuxserver.io do mesmo projeto não é oferecida: ela vem atrasada e usa outra estrutura de pastas.

### anchor

A imagem leva o próprio PostgreSQL 18 (uid 70) junto do app, sob o supervisord, e é isso que o compose do projeto sobe; um banco externo é possível à mão (`PG_HOST`) e não é oferecido como opção. Precisa de `CHOWN`, `DAC_OVERRIDE`, `FOWNER` (preparar `/data/postgres`), `SETUID` e `SETGID` (trocar para `postgres`) e `KILL`: sem `KILL` ele atende, mas parar leva 20 s e termina em SIGKILL (saída 137). `ReadOnly=true` funciona.

### anki

Tudo, medido na `26.08-distroless`: raiz somente leitura sem `/tmp` (um arquivo
de mídia de 3 MB sincronizou sem ele), nenhuma capability, `UserNS=keep-id:uid=65532,gid=65532`. Testado
com um cliente de verdade — login, senha errada recusada, uma nota e um arquivo
de mídia enviados de uma coleção e baixados em outra.

`StopSignal=SIGINT` porque o servidor não trata SIGTERM, o sinal padrão do
podman: todo stop e restart esperava os 10 segundos até o SIGKILL. Com SIGINT ele
sai limpo, com código 0.

### any-sync-bundle

O `TimeoutStopSec` é longo de propósito: o compose do upstream dá `stop_grace_period: 2m`, e o motivo aparece conforme a loja
cresce. O MongoDB embutido descarrega e faz checkpoint ao desligar, e o padrão do systemd é 90 s e depois `SIGKILL`, que
mataria o Mongo no meio de uma escrita, justo no stop que o backup pediu.

Os modos `external`, `external44` e `s3` (`options.mode` do app.json) foram escritos a partir do `compose.external.yml` e do `compose.s3.yml` do projeto e
**rodados num host** (2026-11-24, as imagens à mão, com as flags que o Quadlet gera, numa rede de teste; a instância tudo-em-um instalada não foi tocada): o MongoDB
8.0.4 e o 4.4 chegam a `PRIMARY` com as sondas das próprias units; o Redis Stack sobe com o limite de memória lido do seu `.env` (`any-sync-bundle-redis.env`, por
`/bin/sh -c`: o `REDIS_ARGS` da imagem funciona, mas carrega todos os módulos do Stack, não só o RedisBloom como o projeto faz, e aqui falhou por `--loadmodule` duplicado); o
bundle `-minimal` roda contra eles (`filenode` no ar, URIs externas vindas do `.env`); o MinIO cria o bucket `anytype-data` com o `mkdir` do comando de início, responde em
`/minio/health/live` e o bundle tudo-em-um registra `using S3 storage backend`. O hardening (regra 20) foi medido no mesmo dia, cada imagem com as flags e depois exercitada, não só iniciada:

| container | `DropCapability=ALL` | `ReadOnly` + `Tmpfs=/tmp` | `User=` | o que foi exercitado |
| --- | --- | --- | --- | --- |
| Redis Stack | sim | sim | sim (999, volume com chown) | `PING`, `BF.ADD` (RedisBloom), `SET`, `BGREWRITEAOF`, `GET` |
| MinIO | sim | sim | sim (1000, volume com chown) | saúde 200, `mc cp` e `mc cat` de um objeto em `anytype-data` |
| MongoDB 8.0.4 e 4.4.30 | **só com `User=999`** | sim | sim (999, volume com chown) | `rs.initiate`, uma inserção, reinício do container e o documento ainda lá |
| bundle `-minimal` | sim | sim | sim (1000, dados com chown) | quatro serviços de pé contra o Mongo e o Redis endurecidos, arquivos em `/data`, um reinício |

Recusado, com o erro: o MongoDB com `DropCapability=ALL` e sem `User=` (`chown: changing ownership of '/data/db': Operation not permitted`: o entrypoint da
imagem roda como root e dá chown nas pastas antes de cair para o `mongodb`, então precisa da capability `CHOWN`; com `User=999` ele pula esse passo). Redis e MinIO
com `User=` e um volume que ninguém deu chown (`Can't open or create append-only dir: Permission denied`, `mkdir: cannot create directory '/data/anytype-data'`): o
`podman unshare chown` que o motor faz nos volumes de uma unit com `User=` é o que resolve.
O bundle `-minimal` aceita tudo, e a imagem tudo-em-um também (veja a execução abaixo). As units auxiliares são separadas e levam o que foi medido.

**Rodado pelo systemd (10/12/2026, Podman 6.2 com crun):** as units que o `qh` escreve para cada modo (`aio`, `external`, `external44`, `s3`), copiadas com outros nomes, uma
rede própria, pastas de dados em `volumes/asbt-<modo>` e as portas 43010/43020 (a instância instalada não foi tocada), iniciadas com `systemctl --user start` e esperadas por
`Notify=healthy`: o tudo-em-um em 16 s, o `external` em 3 min 40 s (o primeiro pull do Redis Stack e do MongoDB), o `external44` em 44 s, o `s3` em 35 s; MongoDB 8 e 4.4 em
`PRIMARY`, Redis `PONG`, MinIO saudável com o bucket `anytype-data`, o bundle com `listeners open` e a porta aceitando.

A unit principal, medida duas vezes, porque a resposta depende de quem é dono dos arquivos. Com **dados novos e vazios** ela aceita `DropCapability=ALL` sem nada acrescentado, `ReadOnly=true` sem
`Tmpfs` (o primeiro início só grava `bundle-config.yml` e `client-config.yml` em `/data`) e também `User=1000` com `/data` do 1000: a `CapEff` é `0` e o `mongod` e o `redis-server` embutidos rodam
com o mesmo uid. Numa **cópia de uma instância feita pela unit antiga, com privilégios**, não aceita: os arquivos do MongoDB embutido são do uid 999 com modo `0600` e a unit endurecida aborta
no início (`mongod`: `13: Permission denied`), então uma unit sem capabilities quebraria toda instância que já existe (e o `qh` faz o `chown` dos volumes de uma unit na instalação e na
restauração, **não na atualização**, então o `User=1000` também não pode ser adotado). Tirando as cinco capabilities uma de cada vez nessa cópia: `CHOWN`, `SETUID` e `SETGID` **não fazem falta**;
`DAC_OVERRIDE` e `FOWNER` fazem, cada uma sozinha é recusada e o par funciona (`CapEff` `0xa`). A unit agora leva `DropCapability=ALL`, `AddCapability=DAC_OVERRIDE`, `AddCapability=FOWNER` e `ReadOnly=true`,
que sobe tanto com os dados antigos quanto com a pasta vazia. Exercitado no tudo-em-um endurecido: `SET`/`GET` do Redis e o valor depois de reiniciar, o `mongod` esperando conexões, nenhum
`permission denied` nem `read-only file system` no log.

Dois achados mudaram as units: a imagem `-minimal` é um único binário Go, **sem shell** (sem `sh`, `bash`, `ls`), então a sonda `CMD-SHELL` da unit não roda nela; os
modos `external` a desligam no drop-in (`HealthCmd=none`, `Notify=false`) e esperam de fora (`ExecStartPost`: a porta publicada sempre aceita, por causa do proxy, então a
espera pede uma conexão que fica aberta, não uma recusada; testado contra uma porta sem backend, que falha). E o modo MongoDB 4.4 mantém a pasta de dados própria
(`volumes/any-sync-bundle/mongo44`, `/data/db`) e o shell antigo `mongo` na sonda: o MongoDB 5.0 em diante exige AVX.

**Os modos `external` e `external44` rodam o bundle sem capabilities e como 1000 (2026-12-10, pelo systemd, cópias com outros nomes, MongoDB 8.0.4 e 4.4.30).** A unit do tudo em um guarda
`DAC_OVERRIDE` e `FOWNER` por causa dos arquivos `0600` antigos do MongoDB embutido, e esses modos não os têm: o drop-in (`options/mode-external*.container.conf`) põe `User=1000` e um `AddCapability=` vazio, que zera a
lista da unit principal (o comando gerado tem `--cap-drop all`, nenhum `--cap-add` e `--user 1000`). O `qh` faz o `chown` da pasta `data` para o 1000 numa **instalação** (ele lê o `User=` do drop-in), então a primeira
subida já a encontra pronta. Resultado: `CapEff` vazio, `ReadOnly=true`, o `filenode` no ar contra o MongoDB e o Redis endurecidos, `listeners open`, a porta publicada segurando uma conexão aberta, o mesmo depois de um
`restart`, nenhum `permission denied` no log. **Não vale para uma instância que já existe num desses modos:** a atualização não faz `chown`, então um `/data` deixado pela unit antiga (root) não seria gravável pelo 1000;
reinstale (ou rode `podman unshare chown -R 1000:1000` na pasta `data` antes). A tabela acima conta o arquivo da unit principal, por isso continua dizendo 2.

**Por que não há opção SQLite (regra 22).** O bundle não tem banco mais leve para escolher: o `start-bundle --help` (1.7.0-2026-10-12) lista uma URI de
MongoDB, uma URI de Redis, um bucket S3 para os arquivos e um diretório de dados, e mais nada de armazenamento. O compose do projeto sobe o MongoDB como
conjunto de réplicas (`--replSet rs0`) e o Redis com o módulo RedisBloom. A regra 22 faz do padrão o jeito como o projeto distribui, e a imagem tudo-em-um do próprio projeto, que traz os
dois dentro, é isso: então o padrão é um container, um volume e um `tar` de backup. Os modos com MongoDB e Redis em containers próprios existem para uma biblioteca
grande, não porque uma escolha foi pulada.

**A pasta de dados do MongoDB (achada ao rodar a instalação inteira pelo systemd, 2026-11-24).** As imagens `mongo` declaram `/data/db` e `/data/configdb` como
`VOLUME`. O `compose.external.yml` do projeto monta a pasta do host em `/data`, o que não cobre as duas: o Podman cria volumes anônimos para elas, e o Quadlet roda o container
com `--rm`, que apaga os volumes anônimos junto, então o banco era **esvaziado a cada reinício** e o backup (6 KB) não levava nada dele. As units montam `/data/db` e
`/data/configdb` elas mesmas, uma pasta para cada em `volumes/<app>/mongo/` (`mongo44/` na 4.4); o teste agora grava um documento, reinicia a unit, lê de volta, e o backup
da mesma instância leva os arquivos (420 KB) e restaura uma coleção apagada.

**Os três modos foram instalados e removidos de verdade** (2026-11-24, como instâncias de teste numa cópia descartável do repositório, com `--local` para o tsdproxy não registrar
nada, e com a instância tudo-em-um real rodando ao lado): `external`, `external44` e `s3` subiram pelo systemd com os auxiliares saudáveis, endurecidos como na tabela acima (o
`podman unshare chown` do próprio motor nos volumes fez o `User=` funcionar), o bundle registrou o Mongo e o Redis externos ou `using S3 storage backend`, e o `--remove --purge` tirou
cada um. A espera do modo `-minimal` lê a porta publicada de `podman port %p` (`%p` é o nome da unit, que é o do container), então uma segunda instância, com outra porta no host, espera
pela dela.

### apprise-api

A imagem do projeto. Troca para um usuário sem privilégio ao iniciar, então precisa de `CHOWN`, `SETGID`, `SETUID` e `DAC_OVERRIDE`.

### audiosilo

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### authentik

O health check do worker é o mesmo `ak healthcheck` do servidor, e só dá saudável quando o worker já subiu: medido em cerca
de 130 s num banco novo, porque o worker roda as migrações no primeiro início (e sai com 1 antes disso). Por isso
`HealthStartPeriod=120s` e `TimeoutStartSec=300`, que só contam nesse primeiro início; o servidor não espera por ele
(`Wants=`, sem `After=`).

### babybuddy

A imagem da linuxserver.io atrás do nginx. Roda com `PUID=1000` e precisa de `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` e `KILL` (sem ela, a parada termina em SIGKILL).

### beets

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### beszel

**O agente é uma opção de instalação** (`agent`, regra 22): `plain` (o compose do projeto roda `henrygd/beszel-agent`, o padrão) ou `nvidia` (a imagem `-nvidia` que o projeto publica para leituras de GPU, com o `nvidia-smi` dentro). A Intel (`-intel`) não é oferecida: este host não tem GPU Intel para testar. Uma instalação anterior à opção é lida das units no host como `plain` (conferido num update em seco). A unit do agente é desejada pelo hub (o `Requires=beszel.service` na própria unit faz a instalação escrevê-la como `Wants=`, como antes), e os dois agentes dividem a pasta de dados com `:z`. **O agente NVIDIA roda com `SecurityLabelType=container_runtime_t`, como o comum** (2026-12-11; era `SecurityLabelDisable=true`). O motivo antigo era `exec container process /usr/bin/nvidia-smi: Permission denied`, mas isso só acontece quando o `nvidia-smi` é o *entrypoint* do container: iniciado por um processo que já roda dentro, como o agente faz, funciona. Medido numa GTX 1050 Ti com o dispositivo CDI: com o rótulo padrão a GPU aparece mas o socket é recusado (`connect: Permission denied`); com `label=disable` os dois funcionam; com `container_runtime_t` o socket responde (`/_ping` → `OK`), o binário do agente roda e a consulta exata que o agente usa (`nvidia-smi --query-gpu=index,name,temperature.gpu,memory.used,memory.total,utilization.gpu,power.draw`) devolve as leituras da placa. Depois exercitado de ponta a ponta, isolado (2026-12-11): um hub descartável (`henrygd/beszel`) e o agente com `container_runtime_t`, `no-new-privileges` e `--cap-drop=ALL` numa rede privada, o sistema registrado pela API do hub com a chave do agente: status `up`, e as estatísticas do hub trazem a GPU (`GeForce GTX 1050 Ti`, memória usada/total, utilização) e os containers.

**O agente, medido** (0.21.2): `DropCapability=ALL`, `ReadOnly=true` e um `/tmp` de 16M estão na unit `plain`. Com o padrão do Podman, com tudo dropado e com a raiz somente leitura o agente respondeu igual por SSH (mesmas chaves de estatística, 17 containers lidos pelo socket) e o `/agent health` deu ok. O `Network=host` fica: os números de rede são os do host. O `nvidia` segue no padrão: não há GPU aqui para testar. **Medido por `qh --option agent=nvidia` (2026-12-22), com as units de verdade:** o hub subiu saudável, a chave (`/api/beszel/getkey`) e um token universal entraram nos dois secrets com `qh beszel --secret`, o agente conectou por WebSocket e registrou o host sozinho (status `up`), e o `system_stats` do hub trouxe a entrada `g` (`GeForce GTX 1050 Ti`, 551,76 MiB usados de 4000, 6,42% em uso) e a temperatura da placa entre os sensores, que é o que os painéis de GPU do hub desenham. A ordem importa: a unit do agente não sobe (`no secret with name or id beszel-agent-key`) até os dois secrets existirem, então depois do segundo é preciso `systemctl --user reset-failed` e um start, se o restart que a troca do secret faz veio cedo demais.

### calibre-web

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### chatwoot
Raiz somente leitura, nenhuma capability e uid 1000 pelo `UserNS=keep-id` foram aceitos pelo app e pelo worker. O `/app/tmp` precisa de `mode=1777`: sem isso o Rails sem root falha com `Permission denied @ dir_s_mkdir - /app/tmp/cache`. A unit não usa o `rails.sh` da imagem, que roda `bundle install`, e roda o `db:chatwoot_prepare` antes do servidor. PostgreSQL com pgvector (16) e Redis com senha, como no compose oficial.

### checkmate

O padrão é o compose do projeto: a imagem completa mais o MongoDB 8.0. `DropCapability=ALL` e `ReadOnly=true` funcionam (a imagem roda como `node`). A checagem de saúde consulta a porta 52346, como o compose do projeto.

### chibisafe

Uma imagem com s6, SQLite e dois processos Node rodando como `node`. `CHOWN`, `SETUID` e `SETGID` são necessárias para iniciar, e `KILL` para parar (sem ela, SIGKILL após 20 s). `ReadOnly=true` não foi testado.

### chromeos

`dockurr/chromeos` (ChromeOS Flex numa VM QEMU), da mesma família das VMs de Windows e macOS, então fica com as capabilities padrão do Podman mais `NET_ADMIN` e sem `DropCapability` (veja a tabela). Instalado por `qh` (2026-12-22): o container baixou a imagem de recuperação do Flex (stable 16868.39.0, 1,3 GB), o QEMU subiu com `accel=kvm` (o `/dev/kvm` funciona), e uma captura de tela pelo socket de monitor do QEMU mostrou o ChromeOS Flex na tela de "Welcome", então a VM inicia. **A GPU é uma opção de instalação** (`gpu`, regra 22): `auto` (o padrão, o que a imagem detecta: renderização por hardware num render node Intel ou AMD, por software nos demais) ou `nvidia`. Neste host o render node é o da placa NVIDIA e a imagem cai para software (`virtio-vga`), o que ficou lento; o drop-in da opção faz a VM usar a placa, e foram precisas três coisas, achadas uma a uma pelas mensagens da imagem: o dispositivo CDI (`AddDevice=nvidia.com/gpu=all`), que traz as bibliotecas EGL e GBM da NVIDIA; um `/sys/module/nvidia_drm/parameters/modeset` legível (o script recusa a NVIDIA quando não consegue lê-lo, e no host ele é só do root), que a opção dá como um secret do podman com `Y` montado sobre esse caminho (`Secret=chromeos-modeset,type=mount,target=...`; um bind mount de arquivo também serve); e `GBM_BACKENDS_PATH=/usr/lib64/gbm` no `.env`, porque o toolkit põe o backend GBM da NVIDIA ali e a imagem procura em outro lugar (sem isso o QEMU morria com `egl: gbm_create_device failed`). Com elas o QEMU roda `virtio-vga-gl` e `egl-headless,rendernode=/dev/dri/renderD128`, o log diz `Hardware rendering enabled`, e rodou bem numa GTX 1050 Ti (4 núcleos e 6 GB). O valor do `modeset` é presumido `Y` (não dá para lê-lo aqui; a sessão Wayland da área de trabalho roda na mesma placa). Como as outras opções NVIDIA, ela `requires` `nvidia-gpu`. A senha do visualizador é o secret `chromeos-password-stable` (usuário `admin`; `-stable` porque o app se instala como a variante `chromeos-stable`).

### collabora

Uma capacidade, a `SYS_CHROOT`. O Collabora roda cada documento numa jaula
chroot própria, e com tudo descartado o processo morre no start:

```
FTL  chroot("/opt/cool/child-roots/...") failed (EPERM: Operation not permitted)
```

O `ReadOnly=true` foi tentado e recusado — `Access to file denied:
/opt/cool/child-roots/...`, porque um tmpfs naquele caminho nasce do root
enquanto o coolwsd roda como uid 1001, que a própria imagem já define.

Não há `HealthCmd`, e por isso não há `Notify=healthy`: a imagem não tem shell
nem `curl` ou `wget` — `coolwsd`, `coolmount`, `coolforkit` e `openssl` são
todo o `/usr/bin`, então não há o que rodar dentro dela.

O health check é a sonda da própria imagem, `coolwsd --probe --use-env-vars`, que consulta `http://127.0.0.1:9980/livez`: a
imagem não tem shell, curl nem wget, então uma sonda `CMD-SHELL` não rodaria. Medido dos dois jeitos: sai com 69 sem servidor
e com 0 com ele (uns 30 s depois do início). A regra 14 ainda a pede na unit, mesmo a imagem trazendo uma.

### cookcli

A imagem é Debian slim com `bash` e `perl` mas sem `curl`, `wget` nem `nc`, então a sonda abre a porta com o `/dev/tcp` do
bash e lê a linha de status de `GET /`: `exec 3<>/dev/tcp/127.0.0.1/9080 && { echo 'GET / HTTP/1.0'; echo; } >&3 && head -n1
<&3 | grep -q ' 200 '`, em forma exec (sem barras invertidas, então nada para o systemd ou o Quadlet desfazer). Não mande
cabeçalho `Host:`: o servidor responde `403` a um `Host` que não espera e `200` a nenhum. Medido com o endurecimento da unit
(`ReadOnly`, `DropCapability=ALL`, `keep-id`): saudável, e o mesmo comando falha contra uma porta fechada.

### cops

A imagem da linuxserver.io (nginx e PHP). O PHP recusa `PUID=0`, então roda com `PUID=1000`; precisa de `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` (porta 80) e `KILL` (sem ela, a parada termina em SIGKILL).

### cups

Medido na `jacobalberty/cups:v2.4.20`, uma imagem da comunidade que compila o CUPS e o cups-filters **a partir do código do próprio projeto** (o
OpenPrinting/cups não publica imagem; as imagens com pacotes do Debian foram recusadas por estarem uma versão ou mais atrás, `anujdatar` e `ydkn`).
As tags seguem as do projeto (`v2.4.20`), então o feed de releases do OpenPrinting/cups é o que as atualizações leem. O escalonador roda como root
e vira `lp` para os filtros. Capabilities, achadas uma a uma tirando cada uma de um conjunto que funciona: `NET_BIND_SERVICE` (631 por dentro; sem ela
nada responde), `CHOWN` e `FOWNER` (as pastas de fila, certificado e cache), `SETUID` e `SETGID` (sem elas `/printers/` responde 500: os backends
não conseguem virar `lp`) e `DAC_OVERRIDE` (o escalonador devolve a pasta de certificados a `lp` modo 511 a cada início e aí não consegue gravar o certificado do
root: as páginas web respondem 401 em "Adicionar impressora", que pede a senha de novo). Recusados: `ReadOnly=true` (não tentado: o script de início cria o administrador no
`/etc/passwd`) e um `User=` que não seja root.

A imagem espera um volume do Docker, preenchido a partir dela na primeira vez; um bind mount começa vazio e esconde as pastas que a imagem guarda
em `/config` (`state/run/cups/certs` e a fila: `Unable to create certificate file … No such file or directory`). O `setup.sh` as cria a cada
início com os modos que a imagem dá, e faz o que o `cupsd.conf` de fábrica não faz: `Listen 0.0.0.0:631`, `ServerAlias *`, `Allow all` onde o arquivo
tem `Order allow,deny` (senão ninguém fora da máquina é permitido), `DefaultEncryption Never` (o TLS é do proxy reverso: deixado ao CUPS, as páginas de
administração respondem `426 Upgrade Required` a um pedido simples) e o administrador, um usuário do sistema em `lpadmin` com o secret de senha.
A imagem inicia o escalonador por um script de entrada que não repassa sinais: rodar o `cupsd` com `exec` faz a parada levar 0,3 s em vez de esperar os
10 s até o SIGKILL.

Testado: a interface web e `/printers/` respondem, o administrador recebe o pedido de senha (401) e a certa é aceita, uma fila raw foi criada e um
trabalho foi enfileirado nela, e a impressora sobreviveu a um reinício. Não testado: uma impressora de verdade, pacotes de drivers, USB, descoberta
por mDNS/AirPrint (uma rede bridge não leva multicast e a imagem não tem Avahi), TLS direto na porta.

### documenso

`documenso/documenso` v2.23.1 mais o PostgreSQL 15, como no compose do projeto, medido (2026-12-23): a imagem roda como uid 1001 e aceita
`ReadOnly=true` com `/tmp` e nenhuma capability. As migrações rodam no `start.sh` da imagem. O certificado de assinatura é feito na instalação: uma
receita `shell` monta um PKCS#12 autoassinado protegido pelo secret da senha (que a unit lista antes, para já existir) e o guarda em base64, lido por
`NEXT_PRIVATE_SIGNING_LOCAL_FILE_CONTENTS`; o `start.sh` ainda imprime "Certificate not found" porque só procura um arquivo. Exercitado: cadastro
confirmado por e-mail, um PDF enviado e assinado, e o `pdfsig` acusa a assinatura válida com emissor não confiável.

### docuseal

O ladder inteiro: `ReadOnly=true`, todas as capacidades descartadas,
`UserNS=keep-id:uid=1000,gid=1000`. Medido com a aplicação servindo — Puma escutando e a interface
respondendo —, não só com o container de pé.

O mount vai um nível mais fundo do que parece: `Volume=…/docuseal/data:/data/docuseal:Z`, não `:/data`. O app cria
`/data/docuseal/` sozinho no primeiro início e, como usuário sem root num sistema de arquivos somente leitura, não consegue
(`Permission denied @ rb_sysopen - /data/docuseal/docuseal.env`). Montar o caminho que ele quer elimina a criação; medido
das duas formas antes de decidir.

### dokuwiki

A imagem oficial como `www-data` (`UserNS=keep-id`), com `DropCapability=ALL` e `ReadOnly=true`.

### dozzle

O ladder inteiro: `ReadOnly=true`, todas as capacidades descartadas,
`User=1000`. Medido com ele conectado — `Connected to Docker` no log e a
interface respondendo —, não só com o container de pé.

O healthcheck é o subcomando do próprio binário, `/dozzle healthcheck`, em
forma exec: a imagem não traz shell, então o `CMD-SHELL` falharia.

### draftila

SQLite e arquivos locais, os padrões do projeto. `DropCapability=ALL` e `ReadOnly=true` funcionam. `RunInit=true` porque o processo ignora o SIGTERM e parar ia até o SIGKILL. As variáveis `ADMIN_EMAIL`/`ADMIN_PASSWORD` da imagem falharam no início na 0.8.0 (`Password must be at least 8 characters` com uma maior), então a conta é criada na tela de cadastro.

### drawio

`jgraph/drawio` 33.0.8, um container, medido (2026-12-23): a imagem é o servidor do próprio projeto sobre o workerd (sem Java nem Tomcat), roda como
uid 1001 e aceita `ReadOnly=true` com `/tmp`, `DropCapability=ALL` e nenhuma capability; 27 MB de memória em repouso. O servidor de exportação não é
opção: o `jgraph/export-server` chegou ao fim da vida e a imagem não o configura mais (regra 22: um container, como o projeto distribui).

### duckdns

A imagem da linuxserver.io: `CHOWN`, `SETGID`, `SETUID`. Fixada por digest, as tags são hashes de commit.

### ech0

A escada inteira, medida: `ReadOnly=true` com `/tmp` em tmpfs, todas as capabilities removidas, `NoNewPrivileges` e `UserNS=keep-id:uid=10001,gid=10001` (o usuário `ech0` da imagem). Rodando como root, o entrypoint tenta dar `chown` na pasta de dados e depois trocar para esse usuário com `su-exec`, e sem capabilities as duas coisas falham (`chown: /app/data: Operation not permitted`, `su-exec: setgroups(10001): Operation not permitted`) — iniciar já como o usuário da imagem pula as duas, sem acrescentar capability. O SQLite é o único banco que o projeto suporta. As tags da imagem levam um `v` (`v6.0.0`). O `/healthz` responde 200; não existe `/health`.

### excalidash

**O banco é uma opção de instalação** (`database`, regra 22). O compose do projeto roda SQLite (`DATABASE_PROVIDER=sqlite`, na pasta de dados do backend), que é o padrão; o PostgreSQL é o outro banco que ele suporta (o guia dele: `DATABASE_PROVIDER=postgresql` e um endereço `postgresql://`, as migrações rodam no início, os dois clientes vêm na imagem do backend), então é oferecido como `excalidash-backend-postgres` e `excalidash-postgres` (`postgres:16.14-alpine`, a versão do guia, `User=70`, somente leitura, sem capabilities). O backend dessa variante responde ao mesmo alias de rede (`excalidash-backend`), então a interface web não muda, e o comando de início dele monta o endereço com a senha gerada (`excalidash-db-password`) antes de rodar o entrypoint da imagem. Uma instalação anterior à opção é lida das units no host como `sqlite` (conferido num update em seco); os dados de um banco não passam para o outro. Medido pelo systemd com PostgreSQL: o esquema é criado, a escolha da primeira execução (`/api/auth/onboarding-choice`) e um desenho feito pela API viram linhas no banco, e o desenho continua lá depois de reiniciar o backend. O backend guarda `/app/prisma` (os arquivos de segredos dele) na mesma pasta nos dois, por isso os dois backends a montam com `:z`. Não oferecidos: o armazenamento S3 das imagens coladas e o login por OIDC, que são ajustes do `.env` do backend, não outros containers.

### excaliself

**O padrão é o que o compose do projeto roda**: o app e o PostgreSQL 17 (`postgres:17-alpine`), o banco que o projeto documenta (ele aplica as próprias migrações ao iniciar; o modo PGlite em memória é só uma prévia e não é oferecido). O `DATABASE_URL` é montado no comando de início a partir do segredo da senha do banco, como no ExcaliDash. Medido com um app e um banco descartáveis (sem nó na tailnet): a escada inteira é aceita — `ReadOnly=true` com `/tmp` em tmpfs, todas as capabilities removidas, `NoNewPrivileges`; a imagem já roda como `node`. O `/api/health` responde 200 (e prova que o banco é alcançável) e a página redireciona para o login. O projeto pede uma réplica só.

### faster-whisper

A imagem do projeto: `DropCapability=ALL` e `ReadOnly=true` funcionam. O modelo é baixado no primeiro início.

`gpu=nvidia` troca para a imagem `-gpu-legacy` da linuxserver.io (a build para placas anteriores à Turing; cerca de
1,5 GB para baixar), que precisa do servidor rodando como o seu usuário (`UserNS=keep-id`, `PUID`/`PGID` 1000) para
abrir a placa, `ReadOnly=false` e `CHOWN`, `SETUID` e `SETGID`. Placas Pascal não têm float16 eficiente, então a opção
define `WHISPER_COMPUTE_TYPE=int8`; sem isso o servidor não sobe.

Medido numa GTX 1050 Ti com 36 s de fala sintética em português (CPU / GPU): `base-int8` 18 s / 4 s, `medium-int8`
77 s / 24 s, `turbo` 56 s / 9 s. O `turbo` foi tão preciso quanto o `medium-int8` e é a melhor escolha para 4 GB. O
`large-v3` carrega, mas fica sem memória ao transcrever.

O modelo é baixado no primeiro início que o usa e um download interrompido recomeça do zero, por isso a unit dá 20
minutos para subir: com os 5 minutos anteriores, um modelo grande entrava em loop. O projeto mudou para
`OHF-Voice/wyoming-faster-whisper`; as releases são lidas de lá.

### faved

O ladder inteiro, medido: `ReadOnly=true` com tmpfs em `/tmp`, `/var/run` e
`/var/log/apache2`, todas as capacidades descartadas menos a
`NET_BIND_SERVICE`, e `UserNS=keep-id:uid=33,gid=33`.

A capacidade existe porque o Apache escuta na porta 80 **dentro** do container,
que é privilegiada. O `UserNS=keep-id:uid=33,gid=33` é o www-data, o usuário para o qual a própria
imagem desce — sem ele o volume pertence ao root e o app devolve página vazia
depois de falhar em silêncio ao gravar: `touch: cannot touch
'/var/www/html/storage/...': Permission denied`. O `qh` faz o `podman unshare
chown` por você porque a unit declara `User=`.

### fcaptcha

A escada inteira, medida: `ReadOnly=true` com `/tmp` em tmpfs, todas as capabilities removidas, `NoNewPrivileges`; a imagem já roda como `65532` e não guarda nada em disco (sem banco, sem volume). O `/health` responde 200. O Redis (`REDIS_URL`) serve só para várias réplicas dividirem o estado e não é oferecido. A tag da imagem não tem `v` (`1.55.0`).

### ferdium-server

`DropCapability=ALL` como root. Dois degraus acima foram tentados e recusados:

- `ReadOnly=true` — o entrypoint clona as receitas com git e escreve o
  `/home/node/.gitconfig`: `could not create work tree dir 'recipes':
  Read-only file system`.
- `User=1000` — ele instala o pnpm global a cada start:
  `EACCES: permission denied, mkdir '/usr/local/lib/node_modules/pnpm'`.

### flexget

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### foldergram

A escada inteira, medida: `ReadOnly=true` com `/tmp` em tmpfs, todas as capabilities removidas, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (a imagem não tem `USER` e roda como root por padrão). Ela varre, gera miniaturas e prévias (Sharp) e responde `/api/health` como usuário comum e sem capability. O `CMD` da imagem é `pnpm start`, e com `ReadOnly` o Corepack tenta baixar o pnpm do npm a cada subida (o `HOME` não é gravável por padrão, e com `HOME=/tmp` baixa a cada boot, então exige internet); `Exec=node scripts/run-workspace-script.mjs server start` é o que o `pnpm start` roda e sobe offline, com `NODE_ENV=production` no arquivo de ambiente. `RunInit=true` porque o node como PID 1 ignora o SIGTERM (a parada esperou os 10 s inteiros). O projeto não tem healthcheck nem login padrão: a sonda é o `/api/health` via node (a imagem não tem curl nem wget), e a senha de administrador é um secret (`INITIAL_ADMIN_PASSWORD`), sem o qual a página fica aberta a quem a alcançar. O SQLite é o único banco; a ligação com o Immich é opcional, só de leitura, e não é configurada aqui.

### folderhost

O projeto monta um volume sobre `/app`, onde está o binário; aqui o binário fica na imagem (`Entrypoint=/app/folderhost`) e só os dados são montados, em `/data`, que é o diretório de trabalho. `DropCapability=ALL` e `ReadOnly=true` funcionam. A porta é publicada só no loopback, porque a primeira conta é `admin`/`123`.

### glitchtip

**O padrão é o compose do projeto** (`compose.sample.yml`): o `web` tudo-em-um (`SERVER_ROLE=all_in_one`, o worker dentro), o PostgreSQL e o Valkey; não há worker nem container de migração separados. O Valkey é opcional na documentação (um `VALKEY_URL` vazio põe a fila e o cache no PostgreSQL), mas o exemplo o mantém, então ele fica. O PostgreSQL roda com `max_locks_per_transaction=512`: sem isso tudo que precisa de um lock falha com `out of shared memory`, inclusive a ingestão de eventos. O exemplo usa `POSTGRES_HOST_AUTH_METHOD=trust` e uma senha padrão; aqui o banco tem uma senha gerada. Medido: a escada inteira é aceita pelos três — `ReadOnly=true`, todas as capabilities removidas, `NoNewPrivileges`, `UserNS=keep-id:uid=5000,gid=5000` no app (o usuário `app`), `User=70` e `User=999` nos bancos. A imagem não tem `curl` nem `wget`, então a sonda é o `python` buscando `/_health/` (200). O projeto publica no GitLab, então a tag (`7.0.1`) fica fixa na unit.

### gluetun

O `--privileged` saiu (2026-12-11): a imagem precisa do dispositivo TUN e de `NET_ADMIN`, não do host inteiro. Medido com uma configuração WireGuard
descartável apontando para um endereço que não responde (o túnel não sobe, mas tudo o que o gluetun prepara antes sobe): com `--privileged` e com
`--cap-add=NET_ADMIN` o log é o mesmo, firewall e rotas incluídos, menos `socket open not permitted ... try adding NET_RAW`. Com `DropCapability=ALL`
ele pediu, um erro por vez, `NET_RAW` (descoberta de MTU), `NET_BIND_SERVICE` (`listen tcp :53: bind: permission denied`, o servidor de DNS) e
`CHOWN` (`chown /tmp/gluetun/ip: operation not permitted, CAP_CHOWN is required`); com essas quatro e `NoNewPrivileges=true` o log não tem mais aviso.
`SETUID` e `SETGID` não fazem falta no WireGuard: ficam porque o gluetun roda o OpenVPN com um usuário sem privilégios que ele cria, caminho **não
testado** aqui (sem conta de provedor); tire se só usa WireGuard. Depois exercitado isolado (2026-12-11, um servidor WireGuard descartável num container numa rede privada; o módulo do kernel está disponível sem root): com as seis capabilities, `no-new-privileges` e limite de PIDs o túnel sobe (handshake no servidor, tráfego nos dois sentidos), o servidor de DNS do gluetun roda na porta 53, e um segundo container no mesmo namespace de rede (como o Deluge usa) alcança um serviço no endereço do túnel do servidor; `CapEff` `0x34c1`, nenhum `not permitted` no log. A mesma rodada achou o `HealthCmd` da unit errado: `wget --spider` manda um HEAD e o servidor de saúde do gluetun responde com erro (saída 8, também com `--privileged`), então a checagem nunca passaria; agora é um GET (`wget -q -O /dev/null`, saída 0). Ainda não testado: OpenVPN e a internet pelo túnel (o servidor descartável não faz NAT).

### gitea

A instalação padrão é o que a documentação do projeto mostra primeiro: a imagem com root e SQLite (`GITEA__database__DB_TYPE=sqlite3` no `.env`). A opção de instalação **banco de dados** acrescenta os outros dois bancos para os quais a mesma documentação dá exemplos de compose, PostgreSQL e MySQL:
`gitea-postgres` (`postgres:18.7-alpine`, a documentação fixa a major 18) e `gitea-mysql` (`mysql:8.4.13`, a documentação fixa só `8`), numa rede própria (`gitea-net`, alias `db`), com a senha num secret gerado (`gitea-db-password`) que os dois lados leem. O que se ganha:
um banco que várias instâncias do Gitea ou uma ferramenta de backup alcançam; o que se perde: um container a mais, e o backup deixa de ser a cópia de uma pasta (o banco tem o dele). Não oferecida: a imagem `-rootless`, que a documentação diz para não misturar com a de root (outro layout de dados, não um modo).
Medido (2026-12-10, pelo systemd; o PostgreSQL instalado pelo `qh`, o MySQL numa cópia com outro nome): os dois bancos rodam com `ReadOnly=true`, `DropCapability=ALL` e `User=70` / `User=999:999`; o assistente de instalação
(`db_type` `postgres` / `mysql`, host `db:5432` / `db:3306`) cria as tabelas, um repositório criado pela API é uma linha no banco e continua lá depois de reiniciar o Gitea e, no PostgreSQL, o banco (reiniciar o banco também para o Gitea, regra 8: suba-o de novo).
Duas armadilhas achadas: o assistente quer `app_data_path=/data/gitea`, e o secret não pode ter quebra de linha no fim (o usuário do banco é criado com o secret como está, e o app o mandou sem a quebra, o que deu `Access denied`). O `gitea/gitea` do Docker Hub continua recebendo as versões (a 28.4.0 lá como em `docker.gitea.com/gitea`).
O `.env` de uma opção de banco é ligado no mesmo arquivo (`GITEA__database__*`); mudar o banco depois move os dados, então o `qh` recusa e pede para remover e instalar de novo. **As configurações `GITEA__*` eram ignoradas em silêncio até o `DAC_OVERRIDE` (achado em 2026-12-12 ao abrir o assistente):** o script `setup` da imagem escreve o `app.ini`, faz `chown` para o `git` e roda o `environment-to-ini` como root, que aplica nesse arquivo cada `GITEA__seção__CHAVE` do `.env`; como root sem `DAC_OVERRIDE` ele não consegue abrir um arquivo que agora é de outro uid (`Command error: open /data/gitea/conf/app.ini: permission denied` no log, e mais nada reclama), então o banco, o `ROOT_URL`, a chave secreta e o interruptor de cadastro nunca chegavam ao `app.ini` e o assistente abria com os padrões do MySQL (`localhost:3306`, usuário `root`, senha vazia). A unit agora leva cinco capabilities; com ela o assistente abre com host `db:5432`, usuário `gitea`, a senha gerada já no campo e o endereço da tailnet como URL da aplicação. As linhas `chmod … Operation not permitted` do início que sobram são o mesmo script em pastas que já estão certas (o `FOWNER` não entra).

### gotify

A escada inteira, medida: `ReadOnly=true` com `/tmp` em tmpfs, todas as capabilities removidas, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000`. A imagem não tem `USER` e escuta na porta 80 por padrão; como usuário comum ela precisa de `GOTIFY_SERVER_PORT=8080` (sem capability). Ela escreve só em `/app/data` (banco, imagens, plugins). O `/health` responde 200 (o `HEALTHCHECK` da própria imagem usa `curl`). O SQLite é o padrão e o único banco oferecido (o projeto também suporta MySQL e PostgreSQL). O projeto liga o `/mcp` por padrão; aqui fica desligado. As tags da imagem não têm `v` (`3.2.0`).

### grav

A imagem da linuxserver.io atrás do nginx. Roda com `PUID=1000` e precisa de `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` e `KILL` (sem ela, a parada termina em SIGKILL).

### hammer

A imagem do projeto, com o PostgreSQL embutido, roda como uid 1000 (`UserNS=keep-id`) com `DropCapability=ALL` e `ReadOnly=true`. O banco embutido se descompacta no `/tmp` (60 MB), daí o tmpfs de 256 MB.

### heyform

O app, o MongoDB 8.0 e o Valkey (a fila). `DropCapability=ALL` e `ReadOnly=true` funcionam. `RunInit=true` porque o Node ignora o SIGTERM como primeiro processo.

### hishtory-server

A imagem da linuxserver.io (o projeto não publica nenhuma) com SQLite: `CHOWN`, `SETGID`, `SETUID`.

### hoppscotch

A imagem all-in-one (`hoppscotch/hoppscotch` 2026.11.1) mais o PostgreSQL 15, como no compose do projeto, medido (2026-12-23). A imagem não declara
usuário; roda como uid 1000 com grupo 0 (o grupo que a imagem deixa gravável) e nenhuma capability. Recusado: `ReadOnly=true`
(`EROFS: copyfile '/site/sh-admin-subpath-access/index.html' -> '...index.html.bak'`: ela reescreve o front com os endereços `VITE_*` a cada
partida). As migrações, um serviço à parte no compose, rodam no `Exec=` da unit antes do app. O modo por subcaminho o mantém numa porta só. O volume
guarda a chave de assinatura do servidor de bundles do app de desktop.

### immich

O compose do projeto tem quatro containers: o servidor, o aprendizado de máquina (rostos, busca inteligente, OCR), o Valkey e o PostgreSQL com VectorChord. Os quatro estão aqui, com as imagens que o compose nomeia; **o PostgreSQL não é uma escolha** (a extensão é obrigatória). **O aprendizado de máquina é a opção de instalação** (`ml`, regra 22): `local` (um container na CPU, o padrão, o que o compose sobe), `cuda` (a imagem `-cuda` da mesma release numa GPU NVIDIA) e `remote` (sem container aqui: o servidor consulta outra máquina, cujo endereço se informa nas configurações de administração, *Aprendizado de Máquina*). As outras imagens de aceleração (`-rocm`, `-openvino`, `-armnn`, `-rknn`) não são oferecidas: nenhuma pôde ser testada aqui. A unit do aprendizado de máquina só liga no valor que a nomeia e é **desejada** pelo servidor (o `Requires=immich.service` na própria unit faz a instalação escrevê-la como `Wants=`), então uma queda dela não derruba o servidor. Uma instalação anterior à opção é lida das units no host como `local` (conferido num update em seco). **Converter vídeo na GPU é uma opção de instalação** (`transcode`, regra 22): `cpu` (o padrão) ou `nvidia` (`requires` `nvidia-gpu`), cujo drop-in só acrescenta o dispositivo CDI ao servidor; depois ligue o NVENC em Administração > Transcodificação de vídeo. Medido numa GTX 1050 Ti (2026-12-22), instalado com `--option transcode=nvidia --option ml=remote`: com `accel=nvenc` definido pela API, o envio de um H.265 1080p de 90 s foi convertido com o `/usr/bin/ffmpeg` aparecendo no `nvidia-smi` (206 MiB, pico do codificador 65%), com o hardening inalterado (`ReadOnly`, `DropCapability=ALL`, `UserNS=keep-id`). VAAPI não foi testado (não há Intel nem AMD aqui).

**A unit CUDA roda como o root do container** (`User=0:0`, o próprio usuário do host no rootless, com `DropCapability=ALL` e raiz somente leitura), não com `UserNS=keep-id`: com o `keep-id` o crun falha ao iniciá-la com `mount_setattr /run/nvidia-persistenced/socket: Operation not permitted`, e os arquivos de dispositivo da NVIDIA são `root:video 0660` de qualquer forma (veja o ollama). Medido pelo systemd numa GTX 1050 Ti com `v3.4.2-cuda`: o `nvidia-smi` enxerga a GPU lá dentro, o ONNX Runtime lista `CUDAExecutionProvider`, o servidor alcança `http://immich-machine-learning:3003/ping`, e uma foto enviada pela API fez os modelos carregarem e aparecerem na memória da GPU. O log avisa das bibliotecas TensorRT-RTX ausentes: inofensivo, o provedor usado é o CUDA. As units de CPU e CUDA dividem as três pastas de cache, por isso as montam com `:z`, e as duas respondem ao alias de rede `immich-machine-learning`. O modo `remote` também foi medido: o servidor, o Valkey e o PostgreSQL sobem saudáveis e respondem `/api/server/ping` sem container de aprendizado de máquina. **Medido na GPU (2026-12-22), instalado por `qh --option ml=cuda`:** a pilha subiu saudável, e o servidor chega na unit CUDA pelo mesmo alias de rede da de CPU (`immich-machine-learning`), então nada se configura nos ajustes do admin. Uma predição enviada a ela (foto colorida com um rosto; um JPEG em tons de cinza falha com `PyCMSError: cannot build transform`, que é a imagem, não a GPU) carregou o modelo visual do CLIP (`ViT-B-32__openai`) e a detecção e o reconhecimento de rostos (`buffalo_l`) com `CUDAExecutionProvider` numa GTX 1050 Ti (Pascal, sm_61), o processo com 608 MiB de VRAM (687 → 1362 MiB no total) e o `nvidia-smi` funcionando dentro do container. As linhas `TRT-RTX ... may fail with SIGSEGV or dlopen errors` no log são do provedor TensorRT, que não é usado, não uma falha.

### instagram-monitor

Tudo, medido em `v4.0.2`: root read-only com `/tmp`, zero capabilities,
`UserNS=keep-id:uid=10001,gid=10001` (o usuário `instagram` da imagem). `PodmanArgs=--init` porque o
processo Python cria filhos (sessões do instaloader) que precisam de reaping de
zumbis — o compose upstream usa `init: true`.

### kavita

A imagem do projeto roda como root com `DropCapability=ALL` e `ReadOnly=true`. A opção linuxserver.io precisa de `CHOWN`, `SETGID`, `SETUID` e raiz gravável, e usa uma pasta de configuração própria.

### keeper

A imagem standalone (o começo que o projeto recomenda) leva PostgreSQL, Redis e Caddy sob o s6; cerca de 750 MB de memória e 140 processos, daí o `PidsLimit=512`. São necessárias todas: `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETUID`, `SETGID`, `KILL` e `NET_BIND_SERVICE`. A API ignora o SIGTERM, e o s6 esperava por ela até o Podman matar tudo, o PostgreSQL junto (visto também com as capabilities padrão); o arquivo `timeout-kill` montado faz o s6 matar a API após 5 s, e o banco desliga direito. `ReadOnly=true` não foi testado.

### kept

A escada inteira, medida: `ReadOnly=true` com `/tmp` em tmpfs, todas as capabilities removidas, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o usuário `node`). A imagem começa como root só para acertar o dono de `/app/data` e trocar para `PUID`/`PGID`; iniciar já como o usuário da imagem pula isso, sem acrescentar capability. O SQLite é o único banco. O `/health` responde 200. O compose do projeto liga o `KEPT_CORS_ALLOW_ALL=1`, que o próprio comentário dele diz deixar qualquer site alcançar o login e o cadastro sem autenticação a partir de um navegador; aqui fica desligado.

### kiwix

O ladder inteiro: `ReadOnly=true`, todas as capacidades descartadas,
`UserNS=keep-id:uid=1001,gid=1001` — o usuário `user` com que a própria imagem roda. Medido com uma
biblioteca de verdade baixada e servida, não só com o container de pé.

O `ReadOnly=true` não impede o download: o volume é bind mount, e o
somente-leitura vale para o sistema de arquivos do container.

`Exec=*.zim` não é um truque de shell que por acaso funciona: o `start.sh` da própria imagem monta
`kiwix-serve --port=$PORT $@` e o roda **sem aspas**, a partir de `/data`. O glob é expandido ali, então todo `.zim` do volume
é servido e um novo só precisa de reinício.

### komga

O ladder inteiro: `ReadOnly=true`, todas as capacidades descartadas,
`UserNS=keep-id:uid=1000,gid=1000`. Medido com a aplicação de fato no ar — `Started ApplicationKt` no
log e `/actuator/health` respondendo 200 —, não só com o container rodando.

O `HealthStartPeriod=90s` não é folga: a JVM leva uns onze segundos para subir
aqui antes da primeira varredura, e biblioteca fria demora mais.

### lazylibrarian

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### librenms

Medido na `26.11.0` (a imagem oficial `librenms/librenms`, que roda o app web, o cron e o SNMP sob o s6-overlay) com `mariadb:12.3.4` e `redis:7.2-alpine`.
O banco e o Redis aceitaram tudo: raiz somente leitura (`/tmp`, e `/run/mysqld` no MariaDB, como tmpfs), nenhuma capability, `User=999`. O app precisa de sete
capabilities, achadas tirando cada uma de um conjunto que funciona: `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETUID` e `SETGID` (o início acerta os donos de `/data` e troca para o
usuário `librenms`: sem qualquer uma delas o container não sobe) e `NET_BIND_SERVICE` (o `snmpd` escuta na 161: sem ela o serviço `snmpd` sai com 1 em loop);
a `NET_RAW` fica para o ping ICMP das consultas, que o compose do projeto também lista, e **não** foi testada contra um aparelho. A `KILL` não foi preciso (o compose do projeto
lista também a `NET_ADMIN`, e ela também não foi preciso). Recusados: `ReadOnly=true` (não tentado: a imagem grava em vários lugares) e um `User=` que não seja root (o s6-overlay
começa como root e troca de usuário sozinho).

O dispatcher é a mesma imagem iniciada com `SIDECAR_DISPATCHER=1`, e precisa do mesmo conjunto sem a `NET_BIND_SERVICE`: sem a `FOWNER` ou sem a `SETUID`/`SETGID` o
serviço em Python (`librenms-service.py`) nunca inicia, enquanto o container ainda fica `healthy` — o teste de saúde procura esse processo, e não o serviço do s6, que
seria sempre encontrado. Os dois receptores opcionais (`snmptrapd` e `syslogng`) são a mesma imagem com o conjunto do dispatcher mais a `NET_BIND_SERVICE` (162 e 514 por dentro) e
não foram reduzidos. O host os publica na 5162 e na 5514, pois o Podman sem root não publica abaixo da 1024.

Em repouso, o app ocupa ~155 MB (150 processos), o dispatcher ~71 MB (72), o MariaDB ~207 MB e o Redis ~9 MB. O primeiro início roda as migrações (uns dois minutos), daí o
`HealthStartPeriod=120s`. Testado: o instalador web responde na porta local (302 para o instalador). Não testado: o instalador até o fim, um aparelho, uma consulta, um alerta, os receptores.

### limesurvey

A imagem da comunidade (o projeto não publica nenhuma) com o MariaDB 11.4, a versão do compose dela. Roda como `www-data` (`UserNS=keep-id:uid=33`) com `DropCapability=ALL`; `ReadOnly=true` não foi testado, o entrypoint escreve a configuração dentro da imagem. As chaves de cifragem vêm de segredos, então as respostas cifradas sobrevivem a um container novo.

### linkstack

`linkstackorg/linkstack` v4.8.8 (Apache e PHP, SQLite), medido (2026-12-23). A imagem guarda código e dados juntos em `/htdocs`, que o projeto monta
como um volume só: o `ExecStartPre` copia da imagem apenas no primeiro início, e daí em diante quem muda a versão é o atualizador do próprio LinkStack
(a tag muda o PHP e o Apache). A tag aparece duas vezes na unit, em `Image=` e no `ExecStartPre`: suba as duas. Recusados: `ReadOnly=true`
(`can't create /etc/php83/conf.d/40-custom.ini: Read-only file system`) e tirar `NET_BIND_SERVICE` (`make_sock: could not bind to address
0.0.0.0:80`). `RunInit=true` porque o shell do entrypoint não repassa o SIGTERM. O proxy fala com a porta 443, e assim o app monta endereços `https`.

### listmonk
Raiz somente leitura, nenhuma capability e uid 1000 pelo `UserNS=keep-id` foram aceitos: o entrypoint da imagem só avisa que não consegue fazer `chown` em `/listmonk`. O `/tmp` recebe as importações de CSV e os envios grandes.

### macos

`dockurr/macos` tem o mesmo interruptor de GPU das outras imagens de VM (`GPU=Y`, padrão `N`), medido neste host (2026-12-22) com o dispositivo CDI e o secret de `modeset` da opção do ChromeOS: o QEMU subiu com `egl-headless,rendernode=/dev/dri/renderD128` e `virtio-vga-gl` e o log disse `Hardware rendering enabled on NVIDIA render node`. Dois senões. **O `VGA` também precisa ser `virtio`**: o padrão do macOS é `vmware`, e o ramo da GPU só conhece `virtio` e `std`, então com `GPU=Y` sozinho o QEMU morre na hora com `-device vmware: 'vmware' is not a valid device model name` e a unit reinicia em laço. E **o guest não consegue usar**: o macOS não tem driver VirtIO GPU, então o render node fica configurado só do lado do host; o guest não foi exercitado (a instalação inteira é um disco de 64 GB e um download longo), e uma tela preta depois do seletor de boot é o resultado provável. Não há opção para isso aqui por esse motivo; a unit repassa `-/dev/dri` e deixa o `GPU` desligado.

### manyfold

A imagem `solo` (um container, SQLite), a implantação simples do projeto. `CHOWN`, `SETGID`, `SETUID`, `KILL`.

### medusa

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### monica

A imagem do projeto mudou: `ghcr.io/monicahq/monica-next` não responde mais (o registry nega), e a `main` do repositório agora é a prévia da v6, publicada como **`ghcr.io/monicahq/monica`** só com tags de branch (`main-apache`, `main-fpm`, `main-fpm-alpine`) e `latest-apache`: não há tag de versão (as releases, `v6.0.0-preview.2` entre elas, não publicam nenhuma), então a unit mantém o digest fixado (regra 9) na `main-apache`, só amd64. O digest fixado é o do índice, tirado do registry (`Docker-Content-Digest`), não o que o `podman inspect` mostra (esse é o do manifesto amd64). **A imagem agora roda como `monica` (1000)** e o Apache precisa abrir a porta 80: a unit diz `UserNS=keep-id:uid=1000,gid=1000` (assim o `qh` entrega a pasta de dados a esse uid; sem isso o entrypoint morre em `mkdir: cannot create directory 'storage/logs'`) e `Sysctl=net.ipv4.ip_unprivileged_port_start=0` (como fazem seafile, wordpress e octoprint). Medido pelo systemd: as migrações e os seeders rodam no primeiro start, `/login`, `/register` e `/up` respondem 200, o arquivo SQLite é gravado pelo uid 1000, saudável. O cadastro passa pelo script da própria página, então não foi exercitado pela linha de comando. `ReadOnly` e `DropCapability=ALL` não foram tentados na prévia.

**O banco é a opção de instalação** (`database`): `sqlite` (o padrão, o do projeto) ou `postgres`, PostgreSQL 17 num container próprio (`monica-postgres`, `User=70`) numa rede privada. O `config/database.php` da prévia lista `sqlite`, `mysql`, `mariadb`, `pgsql` e `sqlsrv`; o PostgreSQL é o oferecido ao lado do SQLite. O `DB_DATABASE` que ficava na unit passou para as linhas do `.env` da opção (o `Environment=` da unit venceria o `.env`), junto com `DB_CONNECTION`. Medido pelo `qh` com PostgreSQL: as migrações criaram 126 tabelas no banco `monica` e `/register` respondeu 200; com SQLite a página respondeu como antes. Como nas outras opções, o `.env` é mantido quando o serviço é removido, então trocar de banco numa máquina que teve o outro pede limpar as linhas `DB_*` à mão.

### mstream

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### mylar3

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### n8n

O padrão é o começo do próprio projeto: SQLite, um container. A opção de instalação **modo** acrescenta o que a documentação descreve para crescer: **PostgreSQL 18** (`n8n-postgres`; a documentação lista 17 e 18 como suportados, 16 por compatibilidade; `DB_TYPE=postgresdb` e `DB_POSTGRESDB_*` no `.env`, a senha no secret `n8n-db-password`
como `DB_POSTGRESDB_PASSWORD`, então nenhum endereço precisa ser montado), e o **modo fila** (`EXECUTIONS_MODE=queue`, `QUEUE_BULL_REDIS_HOST=redis`, um `redis:7.4-alpine` e um `n8n-worker` iniciado como `n8nio/n8n worker`, com a mesma chave de criptografia e o mesmo banco). A documentação desaconselha o modo fila no SQLite,
então ele vem com o PostgreSQL. Ganha: as execuções rodam fora do processo do editor, e o banco é um que a ferramenta de backup pode despejar; perde: três containers a mais e o backup de uma pasta só. Não oferecidos: os processadores de webhook (`n8nio/n8n webhook`) e o multi-main (Enterprise).
Medido (2026-12-10, instalação pelo `qh` em modo fila, pelo systemd): o dono criado pela API REST, um fluxo com webhook ativado, `GET /webhook/qhqueue?x=1` respondeu `{"ok":"queue-1"}` e o log do worker diz `Worker started execution 1 (job 1)` / `finished`, a execução uma linha em `execution_entity`
com modo `webhook`. O banco e o Redis rodam com `ReadOnly=true`, `DropCapability=ALL`, `User=70` / `User=999`; o worker tem o endurecimento da unit principal (`DropCapability=ALL`, `UserNS=keep-id`, pasta `.n8n` própria, o `/healthz` que a sonda dele consulta ligado com `QUEUE_HEALTH_CHECK_ACTIVE`). **Não rodado sozinho:** o modo só com PostgreSQL (ele difere do modo fila pelas três linhas da fila e pelas duas units a mais).
Uma coisa que o `qh` mostrou: a verificação depois da instalação rodou antes de o worker ter subido (ele espera a unit principal, `Requires=`) e declarou o serviço sem funcionar; o worker ficou saudável meio minuto depois.

### nextcloud

Medido na `35.0.3` (a imagem oficial `nextcloud`) com `postgres:17.11-alpine`, `mariadb:11.8.9`, `redis:7.4-alpine` e `nginx:1.30.8-alpine-slim`. Os bancos e o Redis aceitaram
tudo: raiz somente leitura (`/tmp`, `/var/run/postgresql`, `/run/mysqld` como tmpfs), nenhuma capability, `User=70` (o PostgreSQL Alpine), `User=999` (MariaDB, Redis). Os dois
bancos foram testados com o app de verdade: o instalador rodou e o `status.php` respondeu `installed: true`. O app precisa de seis capabilities, cada uma tirada de um conjunto que funciona
e recusada: `CHOWN`, `DAC_OVERRIDE`, `FOWNER` e `SETUID`/`SETGID` (o início copia a aplicação para `/var/www/html` e a entrega ao `www-data`: sem qualquer uma delas o `rsync` termina com 23 e o
container reinicia em loop) e `NET_BIND_SERVICE` (o Apache escuta na 80). No modo PHP-FPM o app escuta na 9000 e só precisa das cinco primeiras (testado), mas a unit
mantém as seis, pois um drop-in não consegue tirar uma capability.

A unit do cron roda o `busybox crond`, que troca para o `www-data` a cada tarefa: sem capabilities, cada execução registrava `crond: can't set groups: Operation not permitted` e o `lastcron` ficava parado
enquanto o container parecia `healthy` (o teste dele só procura o processo); com `SETUID` e `SETGID` as tarefas rodam e o `lastcron` anda a cada cinco minutos. O nginx do modo FPM precisa de
`CHOWN` (as pastas temporárias), `SETUID`/`SETGID` (o usuário do worker) e `NET_BIND_SERVICE` (80): cada uma das quatro, tirada, terminou num `[emerg]`. Testado de ponta a ponta: o nginx na frente do app FPM responde
`status.php` com `installed: true`. Recusados: `ReadOnly=true` no app (não tentado: ele grava em todo o `/var/www/html`) e um `User=` que não seja root.

O banco padrão é o SQLite (a regra do repositório); a instalação só é feita pela imagem quando `SQLITE_DATABASE` (ou as variáveis de outro banco) está definida; senão abre o instalador web.
Os domínios confiáveis e o proxy vêm de `NEXTCLOUD_TRUSTED_DOMAINS` e `TRUSTED_PROXIES`; o `OVERWRITEPROTOCOL` fica de fora, para o endereço `http` local continuar funcionando.

### ngircd

A imagem da linuxserver.io: `CHOWN`, `SETGID`, `SETUID`, `DAC_OVERRIDE` e `KILL` (sem ela, a parada termina em SIGKILL).

### nzbget

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### nzbhydra2

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### ombi

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### opengym

Medido na `1.4.5`: duas imagens, a API (`opengym-api`, Node sobre Alpine) e a web (`opengym-web`, nginx com o frontend, que repassa o `/api` para a API). A API aceitou a escada toda:
raiz somente leitura com `/tmp` como tmpfs, todas as capabilities tiradas, `User=1000` (o usuário `node` da imagem; a pasta de dados é entregue a ele pela instalação). A web precisa da `NET_BIND_SERVICE` (o nginx escuta na 80) e de mais nada:
`CHOWN`, `SETUID` e `SETGID` foram tiradas uma a uma e a página e o `/api/health` continuaram respondendo (as três listadas são a `NET_BIND_SERVICE`, mais `SETUID` e `SETGID`, para os workers trocarem para o usuário `nginx`; só com a
`NET_BIND_SERVICE` eles rodam como root sem nenhuma capability). Recusado: `ReadOnly=true` na web (`20-envsubst-on-templates.sh: /etc/nginx/conf.d is not writable`, com `/etc/nginx/conf.d`, `/var/cache/nginx` e `/var/run` como tmpfs).

A web gera a configuração do nginx ao iniciar e pergunta a um servidor DNS o endereço da API a cada requisição. O padrão é o `127.0.0.11` do Docker, que aqui não existe: a rede do app tem uma **sub-rede fixa**
(`10.77.145.0/24`), então o DNS da rede do Podman é sempre `10.77.145.1`, que é o que o `RESOLVER` carrega. As passkeys ficam presas ao nome exato e só funcionam em https (ou `localhost`): `RP_ID` e `ORIGIN` são o
endereço da tailnet, e o app é marcado `requires_https`. O primeiro perfil criado vira o administrador (`FIRST_USER_ADMIN=1`).

Saudável leva alguns segundos e ~60 MB para os dois. Testado pelo endereço da tailnet: a tela de login aparece. Não testado: criar um perfil com passkey, um treino, a importação, o container MCP opcional (não é oferecido).

**Sem opção de instalação.** O compose do projeto (`SELF_HOSTING.md`: "dois containers pequenos (um servidor web e uma API) e uma pasta de dados") tem exatamente estes dois serviços e nenhuma peça opcional: a web repassa `/api` para a API e os dados são uma pasta (SQLite), então não há banco, broker nem perfil a deixar de fora.

### deck-lotus

Um container Node com SQLite. Aceitou todas as flags, testadas com o app rodando (entrar pela API, os dados das cartas importados, o health check): `ReadOnly=true` com `/tmp` de 64 MB em tmpfs, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o usuário `node` da própria imagem; o motor faz o `podman unshare chown` da pasta de dados). A imagem roda como root se o `User=` ficar de fora. O primeiro início importa os dados das cartas do MTGJSON para `/app/data` (uns 550 MB, de três a quatro minutos), então o health check espera 300 s antes de valer.

### docker-android

`halimqarroum/docker-android:api-33` (API 33, Google APIs, x86_64, o emulador sem tela com `-ranchu`), fixada por digest porque o projeto não publica release e as tags são variantes (`api-33`, `api-33-playstore`, `-cuda`) refeitas no lugar. A imagem tem 2,7 GB comprimida e **11,3 GB** em disco; o host precisa de `/dev/kvm`. **As tags `-cuda` (a variante com GPU), medidas numa GTX 1050 Ti (2026-12-22):** a imagem `api-33-cuda` (2,5 GB) com o dispositivo CDI (`AddDevice=nvidia.com/gpu=all`) e a mesma unit sobe e inicia (saudável, `GPU - host` no log), e o processo do emulador aparece no `nvidia-smi` (112 MiB, por Vulkan, `Found physical GPU 'NVIDIA GeForce GTX 1050 Ti'`), mas **o OpenGL ES com que o guest desenha continua por software**: o `dumpsys SurfaceFlinger` diz `llvmpipe`, e o log tem `Your GPU cannot be used for hardware rendering`, porque o GL do emulador roda no Xvfb da imagem, que não tem GLX da NVIDIA. Duas tentativas de forçar falharam do mesmo jeito: `-gpu angle_indirect` (o ANGLE escolheu o Vulkan `llvmpipe` embutido) e, por cima, `VK_ICD_FILENAMES` apontando para o ICD da NVIDIA (o emulador ignora). Então as tags de GPU não dão desenho por hardware aqui sem um servidor X no driver da NVIDIA, e a tag padrão fica; nenhuma opção foi adicionada.

Medido em 2026-12-22: `ReadOnly=true` com `Tmpfs=/tmp` (48 KB usados) e `Tmpfs=/root/.android` (3,5 MB), todas as capabilities removidas, `NoNewPrivileges=true`, `PidsLimit=1024` (187 em repouso) — o Android chegou à tela inicial em cerca de um minuto, o `adb shell` respondeu e uma captura de tela voltou. Continua root no container (a imagem guarda o SDK e as chaves em `/root`); o AVD fica no volume `/data` e uma configuração mudada no Android sobreviveu a um reinício.

Recusado, com o erro: **o confinamento do SELinux.** Com o rótulo padrão, e com `container_kvm_t`, o `qemu-system-x86_64-headless` morre com `SIGSEGV` (`SEGV_ACCERR`, o ponteiro de instrução numa página de dados) uns 25 s depois de `Emulator is performing a full startup`; com `SecurityLabelDisable=true` ele sobe sempre. É o único trade-off desta unit (regra 16): o rótulo fica desligado só neste container.

O que o projeto faz e não cabe: `SKIP_AUTH=true` é o padrão (qualquer cliente pode dar `adb connect`), então a porta é publicada só em `127.0.0.1`; o script de início encaminha o ADB a partir de `eth0`, que a rede rootless padrão (pasta) não tem, daí a rede própria da unit; e o emulador ignora o SIGTERM, então parar leva o tempo todo e depois mata — os travamentos que ele deixa no AVD (`multiinstance.lock`, `hardware-qemu.ini.lock`) fazem o próximo início falhar com `Running multiple emulators with the same AVD`, e por isso o `ExecStartPre=` os remove. `-partition-size` leva espaço, não `=` (`unknown option`). A imagem pede 8 GB de RAM e 4 núcleos por padrão; a unit pede 4 GB e 2 (o emulador mediu 5,4 GB em repouso).

### doory

Medido na `0.3.1`: duas imagens, `doory-backend` (Django em Python 3.14: a API sob o gunicorn e a mesma imagem sob o uvicorn para o servidor em tempo real) e `doory-frontend` (nginx
com o app web compilado, usuário 101, porta 8080). Os três aceitaram a escada toda: raiz somente leitura, todas as capabilities tiradas, usuário que não é root (`User=10001` no backend, o 101 da própria imagem na web).
Cada um precisou do próprio tmpfs, achado rodando somente leitura: a API grava os arquivos estáticos ao iniciar (`/app/staticfiles`, 16 MB: sem ele `OSError: [Errno 30] Read-only file system: '/app/staticfiles/admin'`)
e um socket de controle (`/app/.gunicorn`: sem ele o gunicorn registra `Control server error` e segue); a web gera a configuração do nginx ao iniciar (`20-envsubst-on-templates.sh: /etc/nginx/conf.d is not writable`, então
`/etc/nginx/conf.d` e `/var/cache/nginx` são tmpfs). O Podman cria um tmpfs `0755`, que o usuário comum não consegue gravar: todos levam `mode=1777`.

O SQLite, que o projeto não documenta para produção (as instalações dele com Docker e manual usam PostgreSQL; o SQLite é o padrão do `DATABASE_URL` no desenvolvimento), foi tentado primeiro: as migrações aplicam, a API
e o servidor em tempo real respondem, então ele é o banco (um arquivo só em `/db`, compartilhado pelos dois containers Python; o cache é uma tabela dele). O ponto fraco são as gravações concorrentes dos dois processos com
muitos editores ao mesmo tempo, o que não foi testado. A pasta do banco **não** pode ser montada sobre `/app/data`: ali ficam os presets e os modelos iniciais que vêm na imagem (`FileNotFoundError: size_presets.json`).

O nginx acha a API e o servidor em tempo real pelos apelidos de rede (`doory-api`, `doory-realtime`), com o DNS do container, então a rede não precisa de sub-rede fixa; o `doory-mcp` não tem container (o servidor MCP opcional
não é oferecido), e o nginx só registra `doory-mcp could not be resolved` se alguém chamar `/mcp`. O primeiro processo da API é o `RunInit=true`, que recolhe o Chromium da exportação em PDF; o `ShmSize=512m` também é para esse navegador.
O PostgreSQL é uma opção de instalação (o padrão continua SQLite): é o que o compose do próprio projeto usa, e é o `postgres:17.11-alpine` com a mesma escada dos outros apps (raiz somente leitura, `/tmp` e `/var/run/postgresql` como tmpfs,
nenhuma capability, `User=70`). Foi testado com a imagem real do app: a API rodou nele as 39 migrações e a API e o servidor em tempo real ficaram `healthy` contra ele. A senha é um secret gerado que as duas units Python
recebem como `DOORY_POSTGRES_PASSWORD`; o endereço de conexão é montado ao iniciar por um pequeno `sh -c` em volta do entrypoint da imagem (`DOORY_DATABASE=postgres` o liga, escrito pela opção no `doory.env`), porque um arquivo de
ambiente do systemd não consegue pôr um secret dentro do `DATABASE_URL`. O endereço SQLite padrão fica no arquivo de ambiente e só é sobrescrito nesse shell. Trocar um site que já tem dados do SQLite para o PostgreSQL começa um banco vazio:
os dados não são levados. Não testado: o conjunto de units instalado pela loja (o plano foi conferido numa sandbox), muita gente editando ao mesmo tempo. O servidor de tempo real também é uma opção de instalação (ligada por padrão): desligada, o `REALTIME_ENABLED=false` entra no ambiente da API e a unit é parada e removida na atualização; os designs continuam sendo criados e lidos pela API (testado sem o container de tempo real). As três peças opcionais do compose do projeto são opções de instalação. O **Redis** (`redis:7.2-alpine`, iniciado como o projeto faz, `--save "" --appendonly no`: nada é guardado) tem a escada toda, com `/data` como tmpfs. O **servidor MCP** é a mesma imagem de backend da API, iniciada com `uvicorn doory.mcp_asgi:application` na 8002 (o nginx da imagem web já encaminha `/mcp` ao apelido `doory-mcp`), com a mesma escada do servidor em tempo real mais `ShmSize=512m` e limite de 1 GB como o compose; o teste dele responde `/mcp/health`. O **servidor de IA** (remoção de fundo) não tem imagem publicada: é construído aqui por um `.build` a partir do `Containerfile.ai`, que traz os passos do `deploy/ai-server/Dockerfile` do projeto (a mesma base Python fixada) e busca o `requirements.txt` e o `app.py` por versão no projeto, já que construir pelo endereço git do repositório falha neste host; os modelos (`isnet-general-use` e `u2netp`, Apache-2.0) são embutidos no build, a partir da release do rembg (imagem de 909 MB). Roda somente leitura, sem capabilities, como o usuário 10001 da imagem, e responde `401` sem a chave. Uma diferença para o Docker: um `/tmp` somente leitura que o Podman faz a partir da imagem copia o `/tmp/numba` como do root, e toda requisição falhava com `RuntimeError: cannot cache function ... no locator available`; o `NUMBA_CACHE_DIR=/tmp/nb` (uma pasta que a imagem não tem) resolve, e com ele os dois modelos recortaram uma imagem de teste. Mediu-se ~1,9 GB depois do modelo pesado, então o limite é 3 GB (os 2 GB do compose não deixam folga). A chave é um secret gerado: o servidor a lê como `API_KEY` e a unit da API a envia como `Authorization: Bearer` ao provedor que a opção declara (`AI_PROVIDER_1_*`). Testado no host com as três opções ligadas: todos `healthy`, `/mcp/health` responde 200 pelo endereço da tailnet, o Redis responde a partir do container da API, e o container da API alcança o servidor de IA com a chave. Não testado: um cliente MCP com token, a remoção de fundo pelo editor, dois workers em tempo real sobre o Redis. As opções de conteúdo (fontes e modelos, elementos, áudio, modelo) são as flags de início do próprio projeto (`DOORY_SYNC_FONTS`, `DOORY_SEED_TEMPLATES`, `DOORY_SYNC_ELEMENTS`, `DOORY_SYNC_AUDIO`, `DOORY_SYNC_MODELS`), que o entrypoint da API roda antes de servir; ficam no `doory.env` do app, que a API, o servidor em tempo real e a web leem, já que as opções escrevem no `.env` da unit principal. A API então espera até dez minutos para ficar saudável (`HealthStartPeriod=600s`, `TimeoutStartSec=660`), e a atualização que as liga precisa de `--rollback-wait` acima dos 120 s padrão. As categorias de modelos (`seed_gallery`) vêm de um segundo `ExecStartPost`. O administrador é criado por um `ExecStartPost` da unit da API (`manage.py createsuperuser --noinput`, com o endereço e a senha do ambiente do container, a senha sendo um secret gerado): roda quando a API fica `healthy`, e uma conta que já existe o faz falhar sem dano (o `-` na frente). Foi testado: a conta existe com `is_staff` e `is_superuser` e o secret a autentica. O site é servido só por https (cookies seguros, `SITE_URL` é o endereço da tailnet). Em repouso: ~13 MB a web, ~330 MB a API, ~110 MB o servidor em tempo real. Testado: a página inicial pelo endereço da tailnet e os
três `healthy`. Não testado: entrar, criar um design, uma exportação (PDF, imagem, vídeo: Chromium e ffmpeg), duas pessoas editando ao mesmo tempo.

### overtchat

**O padrão é o compose mínimo do projeto** (`compose.minimal.yml`: o app e o Redis). A pilha completa também sobe SearXNG, Kokoro (fala) e, opcionais, a transcrição de voz e o sandbox de código; ainda não são oferecidos (o sandbox precisa de `CHOWN`, `SETUID`, `SETGID`, `DAC_OVERRIDE`, `FOWNER` e `KILL`, e de uma rede sem internet). O projeto diz que o app não usa mais o Redis, mas o mantém nos dois composes, então ele fica. Medido: a escada inteira é aceita — `ReadOnly=true`, `/tmp` em tmpfs, todas as capabilities removidas, `NoNewPrivileges` e `UserNS=keep-id:uid=1001,gid=1001` (o usuário `nextjs` da imagem). A imagem não tem `wget` nem `curl`, então a sonda é o `node` buscando `/health` (200).

### oxicloud

O entrypoint da imagem começa como root para dar `chown` no armazenamento e depois roda o servidor sem `exec`. Aqui roda como uid 1001 (`UserNS=keep-id`) com o binário como entrypoint: com o script, parar ia até o SIGKILL. `DropCapability=ALL` e `ReadOnly=true` funcionam. O PostgreSQL 18.2 é a versão que o compose do projeto fixa; o servidor escuta em 127.0.0.1 se `OXICLOUD_SERVER_HOST` não disser outra coisa.

### oxynote

Um container com o próprio PostgreSQL 18, uma porta de entrada Caddy e o app Node (o `launcher.mjs` sobe tudo); PostgreSQL externo, Valkey, S3 e SMTP são opcionais e não são oferecidos. A escada inteira, medida: `ReadOnly=true` com `/tmp` em tmpfs (128M), todas as capabilities removidas, `NoNewPrivileges` e `UserNS=keep-id:uid=65532,gid=65532` (o usuário `oxynote`). Sem `UserNS` a pasta de dados não é gravável (`cannot persist the generated secret "auth-secret" under /oxynote/data/secrets`). A página não tem rota de saúde própria: todo caminho responde 302 para `/login`, então a sonda é o `/login` (200). A página de login mostra o administrador padrão e a senha dele, por isso a porta do host é só em loopback. O `--stop-timeout 60` dos exemplos do projeto vira `TimeoutStopSec=90`.

### paperless-ngx

A imagem da unit do Tika (Ubuntu minimal com Java) tem `bash` e não tem `curl` nem `wget`: a sonda é a mesma `/dev/tcp` do
cookcli, na porta 9998 e `GET /version`, que responde `200` (medido, com `ReadOnly` e todas as capacidades descartadas).

### nuvio

O servidor do Nuvio é a stack Supabase do projeto, em dez units. O que cada uma aceitou, medido com o app rodando (cadastro pelo gateway, um avatar lido de volta do armazenamento, as migrações e o envio dos avatares do `nuvio-setup`):

- `DropCapability=ALL` sem nada de volta: auth, REST, armazenamento, imgproxy, funções de borda, o painel e a unit de setup.
- `nuvio` (Caddy) precisa de `NET_BIND_SERVICE`: o binário traz essa capability no arquivo, e com todas removidas o `exec /usr/bin/caddy` falha com `operation not permitted`, mesmo escutando na 8080. Também é `ReadOnly=true`, com `/data` e `/config` em tmpfs.
- `nuvio-kong` e `nuvio-db` ficam com as capabilities padrão e rodam como o usuário da própria imagem: o entrypoint do Kong grava a configuração declarativa em `/usr/local/kong`, e o do Postgres da Supabase inicializa e dá `chown` na pasta de dados como root antes de passar para o `postgres`. Nenhum foi levado além.
- O `/etc/postgresql-custom` do banco é um volume **nomeado**, não um bind: a imagem guarda ali a configuração do Postgres, e o bind a esconde (`configuration file "/etc/postgresql/postgresql.conf" contains errors`); o volume nomeado é preenchido pela imagem no primeiro uso.
- A senha do PostgreSQL chega ao auth, ao REST e ao armazenamento como `PGPASSWORD`, do secret do podman, então nenhuma string de conexão a carrega (a imagem do PostgREST não tem shell para montar uma).
- As duas chaves da API não são aleatórias: são JWTs assinados com o segredo JWT, então as receitas `nuvio-anon-key` e `nuvio-service-role-key` leem o `nuvio-jwt-secret` de volta com `podman secret inspect --showsecret` e assinam com `openssl`. Isso exige o segredo JWT criado antes, o que a ordem do manifesto garante.
- Fora: Studio, Realtime e o pooler de conexões do compose do projeto (o Studio é uma interface de administração acessada por túnel SSH; o Realtime fica atrás de um perfil e os guias do projeto não o exigem).
- `nuvio-pgweb` (o painel opcional do banco, pgweb 0.17.0) aceitou todas as flags sem mudar nada: a imagem já roda como o usuário `pgweb`, então não precisa de `User=`; `ReadOnly=true` com `/tmp` em tmpfs e `DropCapability=ALL`. Testado rodando: sem senha responde 401, com usuário e senha responde 200, um `select` roda e um `create table` é recusado (`--readonly`). A senha do banco chega como secret de ambiente e a URL é montada no shell ao iniciar, porque a imagem não tem outro jeito de recebê-la.

### bentopdf

A versão para hospedar (`bentopdf-simple`; a imagem `bentopdf` do projeto é a comercial) é arquivo estático no `nginx-unprivileged`, então já roda como `nginx` (uid 101) na porta 8080. Aceitou todas as flags, testadas rodando (a página inicial respondendo 200 e a `/pt/` redirecionando): `ReadOnly=true` e `DropCapability=ALL`, com três tmpfs de que o nginx precisa porque a imagem não tem caminho gravável: `/tmp` (64 MB), `/etc/nginx/tmp` (o arquivo de pid, `mode=1777`) e `/var/cache/nginx` (as pastas temporárias, `mode=1777`). Sem o último ele sai com `mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system)`. A imagem não tem `curl`, então a sonda é `wget --spider`. O motor lê a versão da release `v2.8.12` do GitHub; o registro a traz como `v2.8.12` e `2.8.12`.

### flatnotes

Um servidor Python (FastAPI/uvicorn) com front-end em Vue, as notas em arquivos `.md` simples em `/data` e um índice de busca ao lado. O script de início só faz `chown -R` e `gosu` quando começa como root; com `--user` ele dá `exec` no uvicorn como está. Aceitou `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000`, testado rodando pelo podman e instalado pelo `qh` (o login por token pelo endereço da tailnet com a senha gerada, uma errada respondendo 401, a API respondendo 401 sem o token, uma nota criada pela API e achada pela busca, salva como `QH test.md`): o motor faz o `podman unshare chown` da pasta de dados. `ReadOnly=true` foi recusado: a cada início ele reescreve o `client/dist/index.html` dentro da imagem (`OSError: [Errno 30] Read-only file system: 'client/dist/index.html'`), e um único arquivo da pasta do código não pode ser tmpfs. 4 processos em repouso; para em menos de um segundo.

### paraph
Raiz somente leitura, nenhuma capability e o uid 10001 da imagem pelo `UserNS=keep-id` foram aceitos. SQLite é o padrão, como no início rápido do projeto; PostgreSQL 16 é a opção de instalação, do segundo compose dele. Com ela o entrypoint da unit é trocado para montar a URL do banco a partir do segredo.

### phpmyadmin

A imagem oficial (Apache e PHP): `CHOWN`, `SETGID`, `SETUID`, `DAC_OVERRIDE` e `NET_BIND_SERVICE`.

### pikaraoke

A escada inteira, medida: `ReadOnly=true` com `/tmp` em tmpfs, todas as capabilities removidas, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o usuário `pikaraoke` da imagem, então as pastas de músicas e de dados continuam suas no host). A interface web, o `/splash` e o `/queue` responderam 200 e o banco e as configurações foram gravados. O único custo do `ReadOnly`: na subida o app tenta atualizar o yt-dlp com pip dentro do virtualenv e falha (`Failed to upgrade yt-dlp`, inofensivo, roda a versão que veio na imagem); essa auto-atualização é justamente o código sem versão fixa que a regra 9 não admite, então segue recusada e o conserto para um baixador quebrado é uma imagem mais nova. `RunInit=true` porque o app como PID 1 ignorou o SIGTERM (a parada esperou os 10 s inteiros). A imagem roda sem tela: o player é a página web `/splash`, aberta num navegador na TV, então nenhum dispositivo de vídeo ou áudio é repassado. O `-u https://pikaraoke.${TAILNET}.ts.net` só define o endereço mostrado no QR code. A senha de administrador não é secret aqui: o projeto só a aceita como argumento de linha de comando (apareceria na lista de processos) ou pela página Informações, que a grava na pasta de dados. A imagem traz seu próprio `HEALTHCHECK` em `/`; a sonda da unit é a mesma com curl.

### piper

A imagem do projeto: `DropCapability=ALL` e `ReadOnly=true` funcionam. O modelo é baixado no primeiro início.

### plane
O padrão é o compose do próprio projeto (12 containers), não a imagem tudo-em-um. O migrator não é uma unit: o `plane-api` roda as migrações antes de subir. Todos os containers aceitaram raiz somente leitura e nenhuma capability; o proxy escuta na 8080 (`SITE_ADDRESS`), então não precisa de `NET_BIND_SERVICE`. PostgreSQL 15, Valkey 7.2, RabbitMQ 3.13 e o armazenamento de objetos `pgsty/silo` são os que o compose distribui.

### pyload-ng

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### quackback

**O padrão é o compose de produção do projeto** (`docker-compose.prod.yml`): o app, o PostgreSQL 18 com `pg_cron` e `pgvector`, e o Silo (o fork da comunidade do MinIO para o qual o projeto migrou) com um bucket privado que o app serve em `/api/storage`. O projeto não publica imagem do banco, então o `quackback-postgres.build` monta os passos do `docker/postgres/Dockerfile` dele sobre o `postgres:18.7` (o `Containerfile` é um arquivo gerenciado). O `quackback-silo-init` cria o bucket uma vez e fica parado (um container de execução única quebraria o `Restart=always`); ele só fica saudável enquanto o bucket existe. O navegador auxiliar do "Import your brand" (perfil `browser`, 1,3 GB, seccomp próprio) não é oferecido. Medido com containers descartáveis (sem nó na tailnet): a escada inteira é aceita em todos — `ReadOnly=true`, todas as capabilities removidas, `NoNewPrivileges` (o banco roda como `User=999`; o `mc` precisa de `--config-dir /tmp/mc` porque a home dele é somente leitura). O `/api/health/ready` responde 200 e as migrações rodam na primeira subida. Sem um provedor de e-mail, convites e links mágicos só vão para o log: preencha um no `quackback.env`. **A imagem do banco é construída no host** (`quackback-postgres.build`, o projeto não publica uma) e o build força IPv4 no `apt` (`-o Acquire::ForceIPv4=true`): em 2026-12-12 o primeiro build neste host falhou com `Network is unreachable` para o endereço IPv6 do `apt.postgresql.org` (a rede rootless não tem rota IPv6) e o segundo, minutos depois, passou. Rodando pelo systemd no host de verdade, a cadeia inteira (`.build` → PostgreSQL → Silo → criação do bucket → app) subiu saudável, o `/api/health/ready` responde 200, as extensões `pg_cron` e `vector` estão lá e o bucket existe.

### qemu

`qemux/qemu` (qualquer SO numa VM QEMU, instalado aqui como a variante `qemu-alpine`), da mesma família da VM do ChromeOS, então fica com as capabilities padrão do Podman mais `NET_ADMIN` (veja a tabela). Medido com o Alpine (2026-12-22): KVM ligado (`accel=kvm`), e a **GPU é uma opção de instalação** (`gpu`, regra 22) feita como a do ChromeOS (veja `### chromeos` para saber por que cada peça está lá): `nvidia` acrescenta o dispositivo CDI, um secret do podman com `Y` montado sobre `/sys/module/nvidia_drm/parameters/modeset`, e `GPU=Y` mais `GBM_BACKENDS_PATH=/usr/lib64/gbm` no `.env`, já que esta imagem vem com o suporte a GPU desligado (o `-/dev/dri` da unit sozinho não faz nada). Com ela o QEMU rodou `virtio-vga-gl` e `egl-headless,rendernode=/dev/dri/renderD128` (sem ela, `virtio-vga`), o log disse `Hardware rendering enabled`, e o `nvidia-smi` listou os `qemu-system-x86_64` das duas VMs como processos gráficos (68 MiB o do ChromeOS, 20 MiB este, um Alpine parado). **Só um guest com driver VirtIO GPU usa** (um desktop Linux); o 3D do guest em si não foi exercitado, porque o `screendump` do monitor do QEMU falha com a tela GL e o Alpine aqui é um console de texto. As imagens de Windows e macOS têm o seu próprio interruptor de GPU, medido abaixo (`### windows`, `### macos`).

### raneto

A imagem da linuxserver.io atrás do nginx. Roda com `PUID=1000` e precisa de `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` e `KILL` (sem ela, a parada termina em SIGKILL).

### rembg
Raiz somente leitura e nenhuma capability foram aceitos. O processo fica como root (o seu próprio uid no rootless): a imagem guarda o modelo em `/root`, modo 700, e a unit o copia para a pasta de dados antes de o servidor subir. O `bria-rmbg`, o modelo padrão, foi morto por falta de memória com 6 GB livres. Sem opção de GPU: o projeto só publica a imagem de CPU.

### sharry

O padrão é o compose do projeto: o servidor mais o PostgreSQL, com os arquivos no banco. `DropCapability=ALL` e `ReadOnly=true` funcionam (a imagem roda como uid 10001). O segredo do servidor é gerado: o padrão da imagem é um valor fixo.

### shlink

A imagem guarda o SQLite em `/etc/shlink/data`, o padrão dela; o projeto sugere um banco externo para instalações grandes, não oferecido aqui. Roda como uid 1001 (`UserNS=keep-id`), com `DropCapability=ALL` e `ReadOnly=true`. O cliente web é opcional: é um projeto separado e só fala com o servidor a partir do navegador.

### sickgear

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### slash

Um binário Go com SQLite: `DropCapability=ALL` sem acrescentar nada e `ReadOnly=true` funcionam.

### smokeping

A imagem da linuxserver.io atrás do nginx. Roda com `PUID=1000` e precisa de `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` e `KILL` (sem ela, a parada termina em SIGKILL).

### speedtest-tracker

A imagem da linuxserver.io atrás do nginx. Roda com `PUID=1000` e precisa de `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` e `KILL` (sem ela, a parada termina em SIGKILL).

### stealthy-auto-browse

Medido com a imagem rodada à mão (o entrypoint começa como root, acerta o dono de `/userdata` e `/recordings` e então troca para `PUID`/`PGID` com `gosu`; o `--user` não é suportado pelo projeto). Remover todas as capabilities e devolver `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID` e `SETUID` não basta: o navegador nunca sobe (a API nunca escuta, sem erro no log) até acrescentar também o `SYS_CHROOT` — o sandbox do Firefox. `KILL`, `SETPCAP` e `FSETID` não fazem falta. O `NoNewPrivileges=true` é aceito. O `ReadOnly=true` é recusado: a área de trabalho escreve em `/home/browser` (`Unable to make directory '/home/browser/.cache/openbox': Read-only file system`, depois `OSError: [Errno 30] ... .Xauthority`), e com um tmpfs em `/home/browser` o container sai. O `ShmSize=1g` é do navegador; o `PidsLimit=1024` porque o Firefox abre muitos processos. O visualizador noVNC não tem senha (o `AUTH_TOKEN` cobre só a API e o MCP), então a porta dele é publicada só em `127.0.0.1`. A imagem tem uns 4 GB; só a amd64 foi conferida.

### super-productivity

`johannesjo/super-productivity` v20.4.0 (nginx servindo o app web; os dados ficam no navegador), medido (2026-12-23): uid 101 (`nginx`),
`ReadOnly=true` e nenhuma capability, escutando na 8080 (`APP_PORT`). O `/etc/nginx/conf.d` é um tmpfs vazio (`notmpcopyup`): o entrypoint grava o
`default.conf` ali e não conseguia sobrescrever a cópia do root. Como root ele precisa de `CHOWN`, `SETGID`, `SETUID` e `NET_BIND_SERVICE`
(`chown("/var/cache/nginx/client_temp", 101) failed`). Fora: os presets `WEBDAV_*`/`SYNC_INTERVAL`, que o entrypoint grava dentro da raiz web
(`cannot create ./assets/sync-config-default-override.json: Read-only file system`); a sincronização se configura no app. O servidor de sincronização
do compose do projeto é uma build de teste sem imagem publicada (regra 22: um container, o publicado).

### supertokens

Só o núcleo (`supertokens-postgresql`) com PostgreSQL 17; o núcleo é Apache-2.0 e não tem tela. Medido: todas as capabilities removidas, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o usuário `supertokens`) são aceitos. O `ReadOnly=true` é recusado: o entrypoint grava as configurações em `/usr/lib/supertokens/config.yaml` e o núcleo para com `What caused the crash: Read-only file system` (a nota do projeto sobre um tmpfs em `/lib/supertokens/temp` não basta). O núcleo leva até um minuto para responder depois que o container sobe (as primeiras sondas recebem um 404 do Tomcat); então o `/hello` responde 200 e a API responde 401 sem o cabeçalho `api-key`. Ele é publicado só em `127.0.0.1`. As tags da imagem não têm `v` (`12.5.2`).

### sure

O padrão é o compose do próprio projeto: um processo web (`sure`), um worker Sidekiq (`sure-worker`, a mesma imagem com `bundle exec sidekiq`), PostgreSQL e um armazenamento compatível com Redis. O banco é o PostgreSQL 18 (o `postgres:18` do compose, aqui a build alpine como nos outros apps), e o Rails exige PostgreSQL, então não há opção de SQLite. O Redis é o Valkey 9, fixado (o compose usa `redis:latest`, que flutua), sem guardar nada. Os sidecars opcionais de `backup` do projeto não entram: o backup do painel cobre as pastas de dados. A escada inteira, medida: `ReadOnly=true`, todas as capabilities removidas, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o usuário `rails` da imagem), no web e no worker. Com `ReadOnly` o Rails precisa de `/rails/tmp` gravável, e a imagem traz ali um cache do bootsnap de ~190 MB que o Podman copia para o tmpfs, então um tmpfs de 64M não monta (`crun: write: No space left on device`); `Tmpfs=/rails/tmp:size=512M,mode=1777` funciona (sem o `mode` o Rails leva `EACCES` em `/rails/tmp/sockets`, e o Podman não tem a opção `uid=` para tmpfs). O web roda `db:prepare` ao subir, então a primeira subida migra o banco e leva cerca de um minuto; o worker espera a unit web. O `storage` é compartilhado pelos dois e por isso usa `:z`. A sonda é o `/up` (a imagem tem curl); a do worker é o processo dele. `RAILS_ASSUME_SSL=true` porque o endereço da tailnet é HTTPS. Não há login padrão: a primeira conta cadastrada vira administradora, e o modo de cadastro (aberto, só por convite, fechado) fica em Configurações.

### tirreno

O compose do projeto: o tirreno mais o PostgreSQL 15. São necessárias `CHOWN` e `DAC_OVERRIDE` (o entrypoint toma posse da própria árvore), `SETUID`, `SETGID` e `NET_BIND_SERVICE`. O `Exec=` faz o Apache substituir o shell, senão parar ia até o SIGKILL. `ReadOnly=true` não foi testado.

### traceway

**O padrão é a edição que o projeto recomenda e que o início rápido usa: o container único com DuckDB** (`:duckdb`). O compose oficial (a imagem `:minimal` com ClickHouse e PostgreSQL) e a imagem tudo-em-um não são oferecidos. Medido: a escada inteira é aceita — `ReadOnly=true` com `/tmp` em tmpfs, todas as capabilities removidas, `NoNewPrivileges` — desde que duas coisas estejam definidas: `UserNS=keep-id:uid=1000,gid=1000` (a imagem roda como root e escreve em `/data`) e `PORTS=8080` no ambiente, porque o backend escuta em `:80` por padrão e sem `NET_BIND_SERVICE` ele diz `bind: permission denied` e nada responde. O `/health` responde 200. A tag da imagem leva o componente e a edição (`v2.1.19-duckdb`), enquanto as releases são marcadas `cli/v2.1.19` e `backend/v2.1.19`, então o atualizador não tem o que seguir (`upstream` é `-`) e a versão se muda à mão.

### trilium

Node (Express) com o front-end embutido, SQLite em `/home/node/trilium-data`. O script de início faz `usermod`/`groupmod`/`chown -R /home/node` e `su` para o `node` só quando começa como root; iniciado com `--user 1000`, ele dá `exec` no node como está. Aceitou todas as flags, testado rodando pelo podman e instalado pelo `qh` (os passos de primeiro uso `new-document` e `set-password`, o login por senha pelo endereço da tailnet com a sessão depois autenticando o `/api/options` e uma nota criada pela ETAPI com o token dela): `ReadOnly=true` com um `/tmp` de 128 MB, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o motor faz o `podman unshare chown` da pasta de dados). 4 processos em repouso; para em menos de um segundo. A sonda é o `/api/health-check` dele.

### tvheadend

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### twenty
Raiz somente leitura, nenhuma capability e uid 1000 pelo `UserNS=keep-id` foram aceitos pelo app e pelo worker. O `Entrypoint=` só é trocado para montar o endereço do banco a partir do segredo antes de o entrypoint da imagem rodar as migrações. O primeiro início leva alguns minutos. PostgreSQL 16 e Redis 8, como no compose oficial.

### typesense

`DropCapability=ALL` sem acrescentar nada e `ReadOnly=true` funcionam. A imagem não tem curl nem wget, então a checagem de saúde só abre a porta.

### ubooquity

A imagem da linuxserver.io (s6-overlay com `PUID`/`PGID`; o projeto não publica imagem própria). `CHOWN`, `SETGID` e `SETUID` com `PUID=0` funcionam; sem `SETGID` ela não inicia.

### vane
A imagem completa (com o SearXNG dentro) é o padrão do projeto. A raiz somente leitura foi aceita; `SETUID` e `SETGID` ficam porque o entrypoint sobe o SearXNG com `sudo`. Os modelos de embedding baixados têm um volume próprio. O `HOSTNAME=0.0.0.0` é necessário: sem ele o Next.js só escuta no endereço do container e o healthcheck falha. A tag `slim` não é oferecida: ela precisa de um SearXNG seu com saída JSON e Wolfram Alpha ligados.

### vaultwarden

O padrão é o do próprio projeto: SQLite em `/data`. A opção de instalação **banco de dados** acrescenta os outros dois backends que a wiki documenta, PostgreSQL (`vaultwarden-postgres`, `postgres:18.7-alpine`) e MariaDB como MySQL (`vaultwarden-mariadb`, `mariadb:11.8.9`; o exemplo de compose da wiki deixa a imagem sem versão),
escolhidos por `DATABASE_URL`. O endereço leva a senha, e um arquivo de ambiente não consegue pôr um secret dentro de um valor, então o drop-in da opção inicia a imagem com `Exec=/bin/sh -c 'export DATABASE_URL=… $$DB_PASSWORD … && exec /start.sh'` (o comando da própria imagem é `/start.sh`, que ele mantém). As units ficam numa rede própria
(`vaultwarden-net`, alias `db`), com a senha num secret gerado que os dois lados leem. Ganha um banco que a ferramenta de backup pode despejar com o cofre rodando; perde um container e o backup de uma pasta só. O endurecimento da unit principal é o mesmo nas três.
Medido (2026-12-10, pelo systemd, em cópias com outro nome: **o cofre de verdade deste host não foi tocado**): os dois bancos rodam com `ReadOnly=true`, `DropCapability=ALL`, `User=70` / `User=999`; o app os alcança, uma conta criada pela API de cadastro da 1.37.5
(`/identity/accounts/register/send-verification-email` e depois `/register/finish`: o antigo `/accounts/register` não existe mais) é uma linha em `users`, e depois de reiniciar o app o mesmo e-mail é recusado como já cadastrado. Uma instância SQLite existente não é convertida: mudar o banco depois move os dados, então o `qh` recusa e pede para remover e instalar de novo.
O `DOMAIN` do `.env` de exemplo dá "invalid international domain name" no log enquanto tem o marcador `<your-tailnet>`; é inofensivo ali e some com o nome de verdade.

### wealthfolio

Um servidor Rust (Axum) com front-end em React, SQLite em `/data`. A imagem já roda com usuário próprio (`wealthfolio`, 1000) e traz só o busybox, sem `curl`. Aceitou todas as flags, testado rodando pelo podman e instalado pelo `qh` (o login por senha pelo endereço da tailnet: a senha certa responde `authenticated: true`, uma errada 401, e a API responde 401 sem o cookie de sessão): `ReadOnly=true` com um `/tmp` de 64 MB, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o motor faz o `podman unshare chown` da pasta de dados; sem `User=` na unit ele não fez, e o servidor parou com `PROFILE_UNAVAILABLE: Permission denied`). Três coisas vêm do próprio servidor. Ele se recusa a subir num endereço que não é de loopback sem autenticação (`WF_AUTH_PASSWORD_HASH`, uma string PHC Argon2id, sem variante `_FILE`, então tem de ser um secret de ambiente) e recusa `WF_CORS_ALLOW_ORIGINS=*` quando há senha, então a origem da tailnet vai no `.env`. O hash é feito pela receita do secret a partir da senha gerada, com o OpenSSL do host (`openssl kdf … ARGON2ID`, 3.2 ou mais novo), e a própria senha é montada como um arquivo `0400` de root em `/tmp` que o app (uid 1000) não consegue ler: uma montagem em `/run/secrets` falha numa raiz somente leitura (`make mountpoint "/run/secrets/password": read-only file system`). A senha chega ao `openssl` na linha de comando por um instante, já que ele não tem como lê-la do stdin. Como PID 1, o servidor ignora SIGTERM e SIGINT (o `podman stop` esperou o prazo inteiro e o matou, 137, em qualquer momento depois do início), então a unit o roda com `RunInit=true`, onde ele para em menos de meio segundo pelo sinal (143); `SuccessExitStatus=143` torna isso uma parada limpa. A sonda é o `busybox wget` da própria imagem contra `/api/v1/healthz`.

### wallos

PHP-FPM atrás do nginx em Alpine, SQLite em `db/`, com o crond para os lembretes. O script de início roda como root (`usermod`, `chown -R` da raiz web e do `/tmp`, nginx na porta 80), então aceitou `DropCapability=ALL` com seis de volta, cada uma achada tirando-a de um conjunto que funcionava e testada rodando (o cadastro do primeiro usuário, o login chegando a `subscriptions.php`, o banco gravado): `CHOWN` (`chown: /var/www/html/images/Thumbs.db: Operation not permitted`), `DAC_OVERRIDE` (`chmod: /tmp: Permission denied`), `FOWNER` (`chmod: /tmp: Operation not permitted`), `NET_BIND_SERVICE` (`nginx: [emerg] bind() to [::]:80 failed (13: Permission denied)`), `SETGID` (`initgroups failed: root Operation not permitted`) e `SETUID` (o início nunca termina). `KILL` não é preciso: ele para em um terço de segundo com ou sem ela. A imagem para com `SIGQUIT` e o script dela então sai com 131 (128 + o sinal; com SIGTERM dá 143 do mesmo jeito), o que o systemd tomou como falha: depois de cada parada a unit ficava `failed`. `SuccessExitStatus=131` torna essa parada limpa.

### autobrr

Um binário Go, SQLite em `/config`. Aceitou todas as flags, testado rodando (o onboarding da primeira conta pelo `/api/auth/onboard`, o login, as configurações respondendo e um filtro gravado no banco pela API): `ReadOnly=true` com um `/tmp` de 32 MB, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o motor faz o `podman unshare chown` da pasta de configuração). A sonda é o `/api/healthz/liveness` dele. Para em menos de meio segundo.

### flaresolverr

Python comandando um Chrome real sem tela pelo undetected-chromedriver. A imagem já roda com usuário próprio (`flaresolverr`, 1000), então `User=` não acrescenta nada. Aceitou `DropCapability=ALL` e `NoNewPrivileges`, testado rodando (o autoteste de início, `Test successful!`, e requisições pelo `/v1` resolvidas com status 200, inclusive uma página grande, com o `/dev/shm` padrão de 64 MB; o Chrome roda com `--disable-dev-shm-usage`, então o compose não define `shm_size` e a unit também não). `ReadOnly=true` foi recusado: o perfil do Chrome vai para `/app/.local`, que um tmpfs cobre, mas depois o undetected-chromedriver copia e altera o driver dentro da pasta do código (`Read-only file system: '/app/chromedriver'`), e `/app` não pode ser tmpfs. Não publica porta: é um proxy aberto para quem chegar nele, e só o Prowlarr, na mesma rede, precisa dele (`http://flaresolverr:8191`). A sonda é o `/health` dele. Para em menos de meio segundo.

### qbittorrent

**A imagem padrão é a do próprio projeto** (`qbittorrentofficial/qbittorrent-nox`, que o projeto documenta e mantém; as tags são `5.3.1-1`, então a forma é `{version}-1`). Foi exercitada rodando: o WebUI, o login com a senha temporária (204), um magnet adicionado pela API (o caminho de salvamento padrão `/downloads`, que por isso a unit também monta), a sonda (o `curl` da imagem) e a parada (3 s, saída 0, sob o `tini` dela). Roda com `ReadOnly=true`, `DropCapability=ALL` e `UserNS=keep-id:uid=1000,gid=1000` (a imagem sobe como root e baixa para o `qbtUser` com `doas`; começando já como 1000 ela pula essa parte): `podman diff` só mostrou os volumes, então nenhum tmpfs além do `/tmp` foi necessário e **nenhuma capability**, ao contrário da imagem da linuxserver. O projeto pede `--stop-timeout 1800` para o qBittorrent ter tempo de salvar o estado, e a unit tem `TimeoutStopSec=1800`. O perfil fica em `/config/qBittorrent/config/qBittorrent.conf` (na da linuxserver é `/config/qBittorrent/qBittorrent.conf`), então **trocar de imagem depois é começar outra configuração**: a escolha é feita na instalação personalizada e mantida. As variáveis são `QBT_LEGAL_NOTICE=confirm`, `QBT_WEBUI_PORT` e `QBT_TORRENTING_PORT`; a opção da linuxserver liga `WEBUI_PORT` e `TORRENTING_PORT` e um drop-in (`options/image-linuxserver.container.conf`) devolve o que aquela imagem precisa: `ReadOnly=false`, `User=0:0` e as cinco capabilities abaixo. A versão fixada segue o repositório da imagem escolhida (`5.3.1` na da linuxserver).

**A imagem da linuxserver.io (a opção de instalação `image=linuxserver`).** É o `qbittorrent-nox` com s6-overlay. Roda como root no início, então aceitou `DropCapability=ALL` com cinco de volta, cada uma achada tirando-a de um conjunto que funcionava e testada rodando (a WebUI, o login com a senha temporária, um magnet adicionado pela API em `/data`): `CHOWN` (`chown: changing ownership of '/app': Operation not permitted`), `DAC_OVERRIDE` (sem ela a WebUI ainda responde, mas as configurações nunca são gravadas: `mkdir: cannot create directory '/config/qBittorrent': Permission denied`), `SETUID` e `SETGID` (`s6-applyuidgid: fatal: unable to setuid` / `unable to set supplementary group list`) e `KILL` (a parada: 30 s sem ela, 7 s com ela, como no grocy). A porta da WebUI é 8169 dos dois lados do `PublishPort`, com `WEBUI_PORT=8169`: o qBittorrent compara a porta da requisição com a dele e responde 401 a tudo quando diferem (uma porta 18169 no host na frente da 8080 recusou até o `GET /`); pelo tsdproxy, o login respondeu 204 no endereço da tailnet. Os torrents usam a 6882, já que a 6881 é do Deluge.

### windows

`dockurr/windows` (e também o `windows-arm`, que é ARM e não tem caminho de GPU) tem um interruptor de GPU (`GPU=Y`, padrão `N`), e o guest Windows usa mesmo uma GPU virtual (QEMU `virtio-vga-gl` com `venus=true`, sobre Vulkan), ao contrário do macOS. A unit não repassa `/dev/dri`. Medido neste host (2026-12-22) com o Windows 11 LTSC instalado por `qh`, mais à mão o dispositivo CDI (`AddDevice=nvidia.com/gpu=all`, e `-/dev/dri`), o secret de `modeset` da opção do ChromeOS, `GPU=Y` e `GBM_BACKENDS_PATH=/usr/lib64/gbm`: só com isso o início morria com `ERROR: Windows GPU acceleration requires Vulkan via Venus, but Vulkan device enumeration failed` (aqui a falha é fatal, não uma queda para software como na imagem do ChromeOS). A causa, achada com `vulkaninfo` dentro da imagem: o driver Vulkan da NVIDIA que o CDI injeta precisa da `libXext.so.6`, que a imagem não tem (`Failed loading library associated with ICD JSON /usr/lib64/libGLX_nvidia.so.0`). Montar a biblioteca do host sobre `/usr/lib/x86_64-linux-gnu/libXext.so.6` (somente leitura, **sem** `:z`: reetiquetar um arquivo do sistema é recusado) fez o `vulkaninfo` listar a GTX 1050 Ti e a VM subir com `Hardware rendering enabled`, `Device: NVIDIA GP107 [GeForce GTX 1050 Ti]`, `Driver: nvidia`, e o `nvidia-smi` listou seu `qemu-system-x86_64` como processo gráfico. A área de trabalho do Windows e o 3D dela não foram vistos. Não há opção para isso: depende de uma biblioteca do host num caminho que muda por distro (`/usr/lib64` aqui), que um manifesto não consegue nomear.

### wizarr

Flask sob gunicorn, rodando pelo `uv`, SQLite em `/data/database`. O script de início só cria usuário, faz `chown` e `su-exec` quando começa como root; iniciado como 1000, só aplica as migrações e roda. Aceitou todas as flags, testado rodando (o redirecionamento para a configuração de primeiro uso, a conta de admin criada por esse formulário com o token CSRF, o login e as páginas do admin respondendo, o banco gravado): `ReadOnly=true`, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o motor faz o `podman unshare chown` da pasta de dados), com três tmpfs. Cada um foi achado por um erro: `/tmp`; `/app/.cache` (o `uv run` cria o cache dele ali: `failed to create directory '/app/.cache/uv': Read-only file system (os error 30)`, e o container sai); e `/app/.gunicorn` (o socket de controle do gunicorn: sem ele o app roda, mas registra `Control server error: [Errno 30] Read-only file system: '/app/.gunicorn'`). Para em menos de um segundo.

### pinchflat

Uma release do Elixir com yt-dlp, FFmpeg e Deno, SQLite em `/config`, os vídeos em `${MEDIA_DATA_DIR}/youtube`. Aceitou `DropCapability=ALL` e `NoNewPrivileges` como root, testado rodando (as páginas respondendo, o login HTTP recusando sem a senha e passando com ela, e um vídeo do YouTube baixado na pasta de mídia, com o usuário do host como dono). `User=` fica de fora: a pasta de downloads é compartilhada com a pessoa e com o Jellyfin, então quem grava é o root do container, que é o usuário do host. `ReadOnly=true` fica de fora de propósito: a cada início o Pinchflat troca o yt-dlp de dentro da imagem pelo mais novo, e a cópia que a imagem traz não lê mais o YouTube (`ERROR: [youtube] … The page needs to be reloaded`, o YouTube forçando o SABR); a que ele baixou (2026.11.23, com o Deno da imagem como runtime de JavaScript) lê. A última release do projeto (`v2025.9.26`) só saiu como `latest`, sem tag de versão no GHCR nem no Docker Hub, então a imagem é fixada por digest. Ele não tem contas: `BASIC_AUTH_USERNAME` e `BASIC_AUTH_PASSWORD` (um secret) o trancam, e o `/healthcheck`, fora desse login, é a sonda.

### mealie

FastAPI com um front-end em Nuxt, SQLite em `/app/data`. O script de início só troca de usuário com `gosu` quando começa como root; iniciado como o `PUID` que espera (911), roda como está. Aceitou todas as flags, testado rodando pelo podman e instalado pelo `qh` (as migrações no primeiro início, o login padrão pelo endereço da tailnet com o cookie `mealie.access_token` depois autenticando o `/api/users/self`, uma receita criada pela API e uma receita importada de URL, que faz o servidor buscar uma página de fora): `ReadOnly=true` com um `/tmp` de 64 MB, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=911,gid=911` (o motor faz o `podman unshare chown` da pasta de dados). 4 processos em repouso; para em menos de 2 s. A sonda é o `healthcheck.sh` da própria imagem. Logo depois do início, um `Exception in ASGI application … RuntimeError: No response returned.` pode aparecer uma ou duas vezes: é o middleware do Starlette quando um cliente desliga no meio da requisição (as primeiras sondas), não uma falha.

O padrão é o do próprio projeto: SQLite (`DB_ENGINE` vale `sqlite` e a página de instalação dele o mostra primeiro). A opção de instalação **banco de dados** acrescenta o **PostgreSQL 17**, a segunda página do projeto (`DB_ENGINE=postgres`, `POSTGRES_SERVER=db`, `POSTGRES_PORT`,
`POSTGRES_DB`, `POSTGRES_USER` e a senha vinda do secret `mealie-db-password`), em `mealie-postgres` (`postgres:17.11-alpine`, `ReadOnly`, `DropCapability=ALL`, `User=70`) numa rede própria. Ganha o que o próprio projeto diz ser a razão (dados em armazenamento de rede, onde ele desaconselha o SQLite);
perde um container e o backup de uma pasta só. Medido (2026-12-10, instalado pelo `qh`, pelo systemd): o primeiro login com a conta padrão, uma receita criada pela API é uma linha no banco e continua listada depois de reiniciar o Mealie.
Não oferecidos: workers (`UVICORN_WORKERS`, a documentação avisa que pode vazar memória), OIDC/SMTP/LDAP (ajustes do `.env`, não modos).

### archivebox

Django com um Chromium sem tela (Playwright) e uns vinte extratores, SQLite em `/data`. O script de início suporta rodar sem root: como `User=911` ele pula o `usermod`, o `chown` e o `setpriv` que faz como root e só confere se as pastas são graváveis (o motor faz o `podman unshare chown` da pasta de dados). Aceitou `DropCapability=ALL`, `NoNewPrivileges` e `User=911`, testado rodando tanto pelo podman quanto instalado pelo `qh` (as migrações no primeiro início, o login do admin pelo endereço da tailnet e páginas arquivadas com `archivebox add`: 129 extrações com sucesso e 6 puladas, inclusive as do Chromium — captura de tela, PDF, SingleFile, MHTML). `ReadOnly=true` foi recusado: o script de início precisa do `/opt/archivebox` gravável (`[X] Error: archivebox user (uid=911 gid=911) cannot write to /opt/archivebox`), e essa pasta guarda 1,7 GB de navegadores e pacotes, então um tmpfs não a substitui. `PidsLimit=2048` e `ShmSize=1g` vêm do compose do projeto (o Chromium e os extratores em paralelo). Duas configurações que o compose deixa para um assistente de primeiro uso ficam definidas: a versão 0.9 no modo `auto`, escutando em 0.0.0.0, manda o admin e os snapshots para subdomínios (`admin.<host>`, `web.<host>`) que um nome do tsdproxy não tem, então `SERVER_SECURITY_MODE=safe-onedomain-nojsreplay` e um `BASE_URL` no endereço da tailnet o mantêm num nome só. Esse `BASE_URL` deixa o cookie de login *Secure*, então o endereço local simples não consegue entrar (403); o da tailnet consegue. O PID 1 é o `dumb-init`: para em cerca de um segundo.

### grocy

A imagem da linuxserver (s6-overlay, nginx e PHP-FPM, SQLite em `/config`); o projeto não publica imagem própria. Ela roda como root no início, como as imagens da linuxserver, então aceitou `DropCapability=ALL` com seis de volta, cada uma achada tirando-a de um conjunto que funcionava, e testada rodando com um `/config` novo (a primeira visita a `/` criando o banco, 588 KB, o login `admin` e um produto gravado pelo `/api/objects/products`): `CHOWN` (`chown: changing ownership of '/app': Operation not permitted`), `DAC_OVERRIDE` (o init passa o `/config` para o `abc` e depois cria pastas nele como root: `mkdir: cannot create directory '/config/keys': Permission denied`), `NET_BIND_SERVICE` (`nginx: [emerg] bind() to 0.0.0.0:80 failed (13: Permission denied)`), `SETUID` e `SETGID` (sem qualquer uma, o s6 nunca sobe os serviços) e `KILL`: sem ela o início funciona, mas na parada o s6, como root, não consegue sinalizar os processos que rodam como `abc`, e o podman espera o prazo inteiro (30 s contra 3 s com ela). `ReadOnly=true` foi recusado mesmo com `/run` e `/tmp` em tmpfs: o init escreve dentro da imagem (`mkdir: cannot create directory '/app/www/data/viewcache': Read-only file system`). Só a primeira página cria o banco: um teste que vai direto ao `/login` recebe `no such table: migrations` e parece app quebrado. As configurações vêm de variáveis `GROCY_<CONFIGURAÇÃO>`; a do idioma é `GROCY_DEFAULT_LOCALE`.

### pairdrop

Node no Alpine, sem nada guardado: o servidor só apresenta os aparelhos um ao outro (a sinalização por WebSocket) e, com `WS_FALLBACK=true`, repassa uma transferência que não consegue ir de ponto a ponto. Aceitou todas as flags, testado rodando (a página respondendo 200, o `/config` respondendo e um WebSocket aberto em `/server` recebendo `101 Switching Protocols` e o `display-name` do aparelho): `ReadOnly=true`, `DropCapability=ALL`, `NoNewPrivileges` e `User=65534`, sem tmpfs nenhum (o `npm start` da própria imagem também não grava nada; para em meio segundo, então o npm como PID 1 repassa o SIGTERM). A imagem usada é a oficial, e não a da linuxserver que o compose do projeto mostra: é um `node server/index.js` puro, sem s6 que precise de root no início. A sonda usa `wget`: a imagem não tem `curl`. O `WS_FALLBACK` vem ligado aqui (desligado no projeto), para que um celular nos dados móveis chegando pela tailnet ainda receba o arquivo.

### pihole

A imagem oficial (Alpine, o `pihole-FTL` com o servidor web embutido, sem Lighttpd, SQLite para o gravity e para o histórico de consultas em `/etc/pihole`). O `start.sh` dela roda como root, passa para o usuário `pihole` com o `capsh` e faz `setcap` no binário do FTL. Aceitou `DropCapability=ALL` com seis de volta, cada uma achada tirando-a de um conjunto que funcionava e testada rodando (o login da web e da API, uma consulta pela porta publicada por UDP e por TCP, um domínio dos 80 mil da lista do gravity respondido como `0.0.0.0`, e uma entrada de negação criada pela API e mantida entre reinícios): `CHOWN` (`chown: changing ownership of '/etc/pihole': Operation not permitted`, e o DNS nunca sobe), `SETUID` e `SETGID` (`setpriv: setresuid failed: Operation not permitted`, o container sai), `SETFCAP` (o `setcap` do script de início falha e ele sai), `DAC_OVERRIDE` (sem ela a web e o DNS funcionam, mas ele avisa `pihole.toml exists but cannot be read` e `sed: can't create temp file`, o que quebra a edição da configuração em inícios seguintes) e `KILL` (na parada o `start.sh`, como root, não consegue sinalizar o FTL, que roda como `pihole`: o prazo inteiro e um 137 sem ela, 3,5 s e 0 com ela). `NET_BIND_SERVICE`, `NET_RAW`, `SYS_NICE`, `FOWNER` e `SETPCAP` não foram necessárias; o FTL avisa que lhe faltam `CAP_SYS_NICE` e `CAP_CHOWN`, o que só significa que ele não eleva a própria prioridade. O `NoNewPrivileges=true` só funciona com as portas elevadas: com as padrão 53 e 80 o servidor web não abre (`Error: (error code 0.0)`), porque a capability de arquivo que deixa o usuário `pihole` abri-las não vale sob no-new-privileges. Por isso ele escuta em 5353 e 8080 (`FTLCONF_dns_port`, `FTLCONF_webserver_port`) e não precisa de `NET_BIND_SERVICE`, e o servidor NTP próprio e o ajuste do relógio dele, que abrem a 123, ficam desligados. `ReadOnly=true` foi recusado: o script de início grava na própria raiz (`chown: changing ownership of '/macvendor.db': Read-only file system`, `sed: can't create temp file '/crontab.txtXXXXXX'`), que não pode ser tmpfs. O `FTLCONF_dns_listeningMode=ALL` é obrigatório num container: o padrão só responde à própria rede. O host publica o DNS na 5336, como o adguardhome na 5335. A raiz da web responde 404; a interface fica em `/admin/`.

### photoprism

Um servidor Go com TensorFlow e darktable/ffmpeg para as conversões, SQLite em `/photoprism/storage`. Roda sob o s6-overlay como root. Aceitou todas as flags, testado rodando pelo podman e instalado pelo `qh` (o login do admin pelo endereço da tailnet com uma senha errada respondendo 401, uma foto indexada e listada pela API com a miniatura servida como JPEG, os modelos de etiquetas e de rostos carregando na CPU, um MP4 feito dentro do container e convertido pelo ffmpeg, um arquivo enviado por WebDAV e a pasta de importação movendo uma foto para `originals/2026/12/` e a indexando): `ReadOnly=true` com `/tmp` (256 MB) e `/run` (16 MB) em tmpfs, `DropCapability=ALL` e `NoNewPrivileges`, tudo como o root do container, que no podman rootless é o usuário do host, então as fotos de `originals/` e a pasta de importação são da pessoa: por isso não há `User=`. Ele aceita `User=1000:1000`, com `PHOTOPRISM_DISABLE_CHOWN=true` e um `/run` feito com `--mount type=tmpfs,…,U=true` (sem isso o s6 para com `/run belongs to uid 0 instead of 1000`, e o `--tmpfs` não tem `uid=`), mas isso entregaria a pasta das fotos a um subuid que a pessoa não consegue ler, então fica de fora. O compose oficial pede `seccomp:unconfined` e `apparmor:unconfined`; o perfil padrão do Podman bastou para o ffmpeg aqui, então a unit não os define. O MariaDB do compose não é usado: o SQLite é o driver padrão do projeto e fica um container só. O `PHOTOPRISM_INIT=` fica vazio para que os instaladores de início (https, update, gpu) não tentem gravar na imagem somente leitura. A tag da imagem é a data da build (`261029`), que o `check.py` lê como tag flutuante, então ela é fixada também pelo digest; o `qh-updates` acompanha as tags de seis dígitos no registro. `ShmSize=256m` e `PidsLimit=512` (13 processos em repouso) deixam folga para os conversores. Para em menos de 4 s.

### karakeep

Três units que **seguem o compose do projeto** (`docker/docker-compose.yml`, lido na release que a unit roda, v0.36.0): o app, o Chrome sem tela do rastreador e o Meilisearch. Todos rodam com `DropCapability=ALL`, `NoNewPrivileges` e `ReadOnly=true`. **O Meilisearch é o `v1.55.0`**, o que esse compose fixa (era o `v1.41.0`, o compose de uma release mais antiga): o Meilisearch recusa dados de uma versão anterior (`Your database version (1.41.0) is incompatible with your current engine version (1.55.0)`), então a unit liga `MEILI_UPGRADE_DB=true`, que atualiza os dados no lugar no primeiro start (medido: os dados da 1.41.0 abertos pela 1.55.0). O índice de busca é só uma cópia do banco: se algum dia se comportar mal, pare o app, esvazie `volumes/karakeep/meilisearch` e reindexe pela página de administração.

**O modo de instalação é uma opção** (regra 22): o completo (o padrão, o compose do projeto) e um enxuto que deixa de fora o Meilisearch e o Chrome. O que o enxuto perde: sem `MEILI_ADDR` a busca fica desligada, e sem `BROWSER_WEB_URL` o rastreador roda "browserless" (HTTP puro: sem captura de tela e sem páginas que precisam de JavaScript). O que ganha: dois containers a menos (a memória de um Chromium). Medido pelo systemd: o completo sobe com os três saudáveis e o rastreador conectado a `chrome:9222`; o enxuto sobe com um container e registra `Running in browserless mode`; nenhum tem capabilities. Uma instalação anterior à opção é lida das units no host como o modo completo (conferido num update em seco).

### linkwarden

Next.js com um worker (tsx) que arquiva cada página num Chromium sem tela (Playwright), rodando juntos pelo `concurrently`, mais PostgreSQL e Meilisearch numa rede privada. **O PostgreSQL não é escolha aqui**: o `packages/prisma/schema.prisma` fixa `provider = "postgresql"` (Prisma), então não há modo SQLite para preferir. Aceitou todas as flags no app, testado rodando pelo podman e instalado pelo `qh` (a conta cadastrada, o login por credenciais, uma coleção e um link salvos, e o worker gerando a captura de tela, o PDF, o HTML de arquivo único e o JSON de legibilidade em `archives/`, achados depois pela busca; no endereço da tailnet o NextAuth monta as URLs com o nome https, emite os cookies `__Host-` e `__Secure-` e recusa uma senha errada com 401): `ReadOnly=true` com um `/tmp` de 256 MB (o espaço de trabalho do navegador, 1 MB usado depois de um arquivamento), `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o motor faz o `podman unshare chown` da pasta de dados), 15 processos em repouso. O comando da imagem roda o `prisma migrate deploy` antes do servidor, e o Prisma quer o endereço de conexão no ambiente enquanto a senha é um secret, então o `Entrypoint=/bin/sh` refaz o comando original com o `DATABASE_URL` montado a partir do secret, como o AFFiNE faz. O Chromium é o do próprio app (sem um container `chrome` à parte, como no Karakeep). Ao parar, o `concurrently -k` sai com 1 e o Meilisearch com 143 (SIGTERM), o que o systemd lia como `failed`: `SuccessExitStatus=1` e `SuccessExitStatus=143` tornam essas paradas limpas. O PostgreSQL (`postgres:16-alpine`, `User=70`, somente leitura com `/tmp` e `/var/run/postgresql` em tmpfs) e o Meilisearch (`v1.13.3`) ficam nas versões que o compose do projeto valida. **A busca é a opção de instalação** (`search`): `meilisearch` (o padrão, o que o compose do projeto sobe) ou `database`, que deixa de fora o container do Meilisearch e a chave dele. O app só monta o cliente do Meilisearch quando `MEILI_MASTER_KEY` existe e, sem ela, busca pelo Prisma; o modo enxuto foi medido cadastrando, entrando, salvando um link e achando-o pelo nome, e sobreviveu a um restart; o modo completo achou o mesmo link sobre os mesmos dados, e uma instalação anterior à opção é lida como `meilisearch`.

### bookstack

A imagem da linuxserver (s6-overlay, nginx e PHP-FPM, Laravel), com o MariaDB numa rede privada. **O MariaDB não é escolha**: o `app/Config/database.php` do app declara só a conexão `mysql` (MySQL ou MariaDB), sem SQLite nem PostgreSQL. Roda como root no início, então aceitou `DropCapability=ALL` com seis de volta, cada uma achada tirando-a de um conjunto que funcionava e testada rodando (o login de primeiro uso, um livro criado pelo formulário web, um rascunho de página e uma imagem enviada para ele, com as miniaturas gravadas; e, instalado pelo `qh`, o login pelo endereço da tailnet, um errado mandado de volta ao login e as páginas exigindo sessão): `CHOWN`, `DAC_OVERRIDE`, `NET_BIND_SERVICE` (o nginx na porta 80; sem qualquer uma das três a página nunca responde), `SETGID` (`failed to drop supplementary groups: Operation not permitted`), `SETUID` e `KILL` (a parada: 20 s e um 137 sem ela, 4,5 s e 0 com ela). `ReadOnly=true` funciona com três tmpfs: `/tmp`, `/run` e `/app/www/bootstrap/cache`, onde o Laravel grava o manifesto de pacotes (sem ele toda página responde 500, `In PackageManifest.php line 179`). Somente leitura, a imagem pula a troca de usuário (ela avisa: `the PUID/PGID environment variables will have no effect`), então o nginx e o PHP-FPM rodam como `abc` (uid 911) e a pasta de configuração fica de um subuid; nada mais precisa lê-la. A chave é um secret feito pela receita (`base64:` e 32 bytes aleatórios, a forma que o Laravel quer); a senha do banco é o único secret que os dois containers compartilham. A sonda é o `/status`, que responde `{"database":true,"cache":true,"session":true}`. O MariaDB segue a unit do Nextcloud (`mariadb:11.8`, `User=999`, somente leitura com `/run/mysqld` em tmpfs).

### docmost

NestJS com um front-end em React (a imagem tem o `node`, mas não shell, `curl` nem `wget`), PostgreSQL 18 e Redis 8 numa rede privada, como o compose do projeto. Aceitou todas as flags no app, testado rodando pelo podman e instalado pelo `qh` (o `setup` de primeiro uso de um workspace e do dono dele, o login, um espaço e uma página criados pela API, um arquivo enviado para a página e gravado na pasta de armazenamento, a busca achando-o, o front-end servido com o script de 1 MB; e, pelo endereço da tailnet, a página, os assets e a rota de saúde respondendo): `ReadOnly=true` com `/tmp`, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o da própria imagem; o motor faz o `podman unshare chown` da pasta de armazenamento), 2 processos em repouso. Três coisas são particulares. A cada início o servidor reescreve o `index.html` e cria um `index-template.html` dentro de `/app/apps/client/dist` (o `podman diff` mostra), então essa pasta não pode ficar na imagem somente leitura e um tmpfs simples esconderia os 518 arquivos do cliente: `Mount=type=tmpfs,…,tmpcopyup,U=true` copia o conteúdo original para o tmpfs e o entrega ao usuário do container (18,5 MB; o limite é 64 MB). Sem `ReadOnly` ele sobe como está, e com um tmpfs simples ali ele morre só com `Application failed to start`, sem motivo no log. A senha do banco não está no `DATABASE_URL`: como a imagem não tem shell para montar o endereço a partir do secret, o driver `pg` do Node a lê do `PGPASSWORD` quando o endereço não traz uma (o mesmo início funcionou com a senha no endereço, como controle), então o secret vai no `PGPASSWORD` e o endereço fica no `.env`. E a sonda é `HealthCmd=CMD node -e fetch(...)`: sem shell, a forma `CMD`; o script não tem espaços, então é escrito sem aspas (escrito com elas, o Quadlet as manteve como parte do argumento, o `node -e` avaliava então uma string solta e a checagem passava o que quer que o app fizesse: foi pego lendo o `podman inspect` e rodando contra uma porta errada, que agora falha com saída 1). O PostgreSQL (`postgres:18-alpine`, `User=70`, o volume montado em `/var/lib/postgresql`, como o PostgreSQL 18 espera) e o Redis (`redis:8-alpine`, `--appendonly yes --maxmemory-policy noeviction`, `User=999`) ficam nas majors que o compose valida. Os três param em menos de um segundo, com saída 0.

### owntracks

Três unidades numa rede privada: o broker Mosquitto (os celulares publicam nele, com senha), o Recorder (assina, guarda as localizações e serve as próprias páginas simples na 8083) e o mapa na web (o frontend do OwnTracks, nginx, que lê a API do recorder). **O mapa na web é a opção de instalação** (`frontend`): o projeto o publica como imagem à parte e o recorder funciona sem ele, então `with` (o padrão, o que a pilha sempre teve) ou `without`. Medido pelo `qh` dos dois jeitos: sem ele o recorder e o broker subiram saudáveis e o recorder respondeu na porta; com ele o mapa respondeu 200 também. O broker não é oferecido como escolha: a conta dos celulares e a do recorder moram nele (o segredo `owntracks-mosquitto-passwd` é manual, feito com `mosquitto_passwd` a partir da senha gerada), então um broker externo também pediria mover essas contas. A pilha não tem unidade chamada `owntracks`, então o motor não sobe nada e diz para subir a que você quiser (`owntracks-recorder` traz o broker junto; `owntracks-frontend` traz os dois). Trocar a opção depois é recusado pelo motor como qualquer outra (remova o serviço e instale de novo).

### xbackbone

A imagem da linuxserver.io atrás do nginx. Roda com `PUID=1000` e precisa de `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`, `NET_BIND_SERVICE` e `KILL` (sem ela, a parada termina em SIGKILL).

### zennotes

O endurecimento do compose do próprio projeto: uid 65532 (`UserNS=keep-id`, então as notas são do seu usuário), `DropCapability=ALL` e `ReadOnly=true`. Não há checagem de saúde: a imagem não tem shell e o servidor não tem um subcomando para isso.

### zigbee2mqtt

A ponte e um Mosquitto numa rede privada (alias `mqtt`), como a maioria dos guias a roda; o compose do próprio projeto tem só a ponte e diz que ela precisa de *um* broker. **O broker é a opção de instalação** (`broker`): `bundled` (o padrão: o Mosquitto desta instalação, já ligado no `configuration.yaml`) ou `external`, que deixa o container de fora para quem já roda um (o do Home Assistant, por exemplo): o endereço vai então em Configurações → MQTT do app, ou em `mqtt.server` do `configuration.yaml`. A instalação foi simulada dos dois jeitos e instalada num sandbox com `external` (sem unidade do Mosquitto, sem `Requires=` na ponte); não deu para subir de verdade aqui, pois a ponte sai sem um coordenador Zigbee, que este host não tem.

### openwebui

A interface e, por padrão, um Ollama na mesma rede privada (`openwebui-ollama`, que se chama `ollama`). **O Ollama é a opção de instalação** (`ollama`): `bundled` (o padrão) ou `external`, só a interface, para quem já roda um Ollama ou usa uma API compatível com a da OpenAI: a conexão se faz então em Configurações → Conexões (o app sobe sem Ollama e responde `/health` do mesmo jeito). Medido pelo `qh` com `external`: a interface subiu saudável sem container de Ollama e sem `OLLAMA_BASE_URL` deste repositório. **A GPU é uma opção de instalação** (`gpu`): `nvidia` dá a placa ao Ollama do stack; `cuda` também roda nela os modelos da própria interface (embeddings, reranking, voz), na imagem `-cuda126` do projeto (9,8 GB descompactada). A imagem `:cuda` simples é compilada para CUDA 12.8, cujo PyTorch não suporta mais placas Pascal. Nenhuma precisa de nada além do dispositivo CDI. Medido numa GTX 1050 Ti com `cuda`: `qwen2.5:0.5b` 100% na GPU (108 tokens/s), e o modelo de embeddings em `cuda:0` (cerca de 150 MB da memória da placa). A imagem `:ollama` do projeto (um Ollama dentro do mesmo container, que rodaria os dois numa só árvore de processos e perderia o setup de somente leitura e capabilities descartadas) não é oferecida.

### memos

Um binário Go com o app web, `UserNS=keep-id:uid=1000,gid=1000`, somente leitura com `/tmp`, todas as capabilities tiradas. **O banco é a opção de instalação** (`database`): `sqlite` (o padrão, o do projeto: um arquivo na pasta de dados) ou `postgres`, PostgreSQL 17 num container próprio (`memos-postgres`, `User=70`, a unit feita a partir da do Mealie) numa rede privada. O projeto documenta também MySQL; não é oferecido, já que o PostgreSQL cobre a mesma necessidade. O app recebe a conexão em `MEMOS_DRIVER` e `MEMOS_DSN`, e o DSN leva a senha: o drop-in da opção põe `Entrypoint=/bin/sh` e o monta a partir do secret (`DB_PASSWORD`) quando sobe, e então roda o entrypoint da própria imagem. Medido pelo `qh` com PostgreSQL: o esquema foi criado no banco (`attachment`, `idp`, `inbox`, ...), um admin foi criado e entrou, uma nota foi salva (a API agora é Connect/REST, `/memos.api.<Service>/<Method>`, o antigo `/api/v1` responde 410) e a nota continuava na tabela `memo` depois de um restart; com SQLite o app respondeu `/healthz` como antes. Uma instalação anterior à opção passa para o layout em pasta (a rede privada é nova) e é lida como `sqlite`. O motor acrescenta as variáveis da opção ao `.env` do app e guarda esse arquivo quando o serviço é removido, então trocar de um banco para o outro numa máquina que já teve o primeiro pede tirar a linha `MEMOS_DRIVER` à mão.

### uptime-kuma

**O banco é a opção de instalação** (`database`): `sqlite` (o padrão: a tela de configuração do próprio app, onde o SQLite é a primeira escolha) ou `mariadb`, MariaDB 11 num container próprio (`uptime-kuma-mariadb`, `User=999`) numa rede privada, que a linha 2.x do projeto oferece para muitos monitores. O app lê variáveis `UPTIME_KUMA_DB_*` na subida (`server/setup-database.js`) e, com o tipo definido, pula a tela de configuração e escreve `data/db-config.json` sozinho: as linhas da opção no `.env` levam host, banco e usuário e a senha é o secret `uptime-kuma-db-password`. Medido pelo `qh` com MariaDB: o app respondeu `entryPage` em vez da tela `setup-database`, o esquema (`api_key`, `docker_host`, `domain_expiry`, ...) estava no banco `kuma` e voltou depois de um restart; com SQLite a tela de configuração subiu como antes. **O `db-config.json` sobrevive à escolha**: fica na pasta de dados e o `.env` é mantido quando o serviço é removido, então trocar de um banco para o outro numa máquina que teve o primeiro pede limpar as linhas `UPTIME_KUMA_DB_*` e esse arquivo à mão (o primeiro teste de SQLite depois do MariaDB falhou com `getaddrinfo ENOTFOUND mariadb` por isso). O MariaDB embutido do projeto (`UPTIME_KUMA_ENABLE_EMBEDDED_MARIADB`) não é oferecido: roda um banco dentro do container do app.

### freshrss

**O banco é a opção de instalação** (`database`): `sqlite` (o padrão: a tela de configuração do próprio projeto, onde você cria a conta) ou `postgres`, PostgreSQL 17 num container próprio (`freshrss-postgres`, `User=70`) numa rede privada. MySQL/MariaDB, que os composes do projeto também têm, não é oferecido: o PostgreSQL cobre a mesma necessidade. Com PostgreSQL a conta é criada para você: o entrypoint da imagem roda o `do-install` do projeto com `FRESHRSS_INSTALL` e cria o usuário com `FRESHRSS_USER`, e faz `eval` dos dois valores, então `$DB_PASSWORD` e `$ADMIN_PASSWORD` no `.env` são expandidos dentro do container a partir dos secrets gerados e nenhuma senha fica escrita em lugar nenhum; a senha do admin é o secret `freshrss-admin-password`, que a instalação mostra (quem o declara é o drop-in da escolha, já que só a instalação com PostgreSQL o tem). Medido pelo `qh`: o usuário `admin` existe, a API Google Reader (`/api/greader.php`) entra com essa senha e a lista de feeds carregou, e o esquema está no banco `freshrss`; com SQLite a tela de configuração (`step 1`) subiu como antes. Como nas outras opções, o `.env` e a pasta de dados sobrevivem ao serviço, então trocar de um banco para o outro numa máquina que teve o primeiro pede limpar `FRESHRSS_INSTALL`/`FRESHRSS_USER` e a pasta à mão.

### grafana

**O banco é a opção de instalação** (`database`): `sqlite` (o padrão, o do próprio Grafana: `grafana.db` na pasta de dados) ou `postgres`, PostgreSQL 17 num container próprio (`grafana-postgres`, `User=70`) numa rede privada, o que a documentação do Grafana recomenda para mais de um usuário ou carga pesada. MySQL não é oferecido: o PostgreSQL cobre a mesma necessidade. O Grafana lê a seção `[database]` das variáveis `GF_DATABASE_*`, então as linhas da opção no `.env` levam tipo, host, banco e usuário, e a senha é o secret gerado `grafana-db-password` entregue como `GF_DATABASE_PASSWORD`. Medido pelo `qh` com PostgreSQL (Grafana 13): `/api/health` disse `database: ok`, o usuário admin está na tabela `user` do banco e uma pasta criada pela API continuou listada depois de um restart; com SQLite o `grafana.db` fica na pasta de dados como antes. Como nas outras opções, o `.env` é mantido quando o serviço é removido, então trocar de banco numa máquina que teve o outro pede limpar as linhas `GF_DATABASE_*` à mão.

### umbrel

**Experimental, e a exceção do resto desta tabela.** O umbrelOS sobe os apps da loja dele por um motor de containers, e precisa de `--privileged --pid=host --cgroupns=host` (o comando do próprio projeto; sem eles ele sai com `Host PID mode is required`, e sem `privileged` não lê o endereço da LAN do host). Isso não é endurecimento nenhum, então nada da escada foi tentado: a unit tem `SecurityLabelDisable=true` (um container privilegiado não fica confinado pelo SELinux de qualquer jeito) e `PidsLimit=2048`. O que se fez foi mantê-lo longe do resto: o **socket do motor que ele recebe não é o deste usuário**, é o do `umbrel-engine.service`, um `podman system service` com `--root`/`--runroot` próprios, e **a própria unit roda nesse motor** (`GlobalArgs=--root=...` no Quadlet), porque o umbrelOS inspeciona o próprio container pelo motor que recebe (com o motor do usuário como socket e ele em outro: `Failed to identify the current container`). Medido: o umbrelOS sobe saudável ali (`--network bridge` é obrigatório, o `pasta` padrão do rootless é recusado com `invalid network mode`); uma conta é criada e a dona entra pela API (tRPC, com o token `Authorization: Bearer` **e** o cookie de sessão do navegador que ela também define); um app (Excalidraw) se instala pela loja e responde 200 na porta dele (4422), os containers dele (`excalidraw_app_1`, `umbrel_ingress_excalidraw`, `umbrel_tor_proxy`) aparecem no motor próprio e **não** no `podman ps` deste usuário; o conjunto sobrevive a um restart do umbrelOS e do motor; o backup do painel para o serviço, empacota a pasta de dados e o religa; remover o app para o motor (`StopWhenUnneeded`) e apaga o arquivo do serviço. Motor e armazenamento ficam em `~/.local/share/umbrel-engine` (cerca de 2,6 GB com a imagem do umbrelOS). O motor e o código de status do `qh` precisaram de três mudanças para isso: uma unit com `GlobalArgs=` é procurada no motor dela (`podman_engines()`), a amostragem de recursos do painel lê todos os motores, e o `--remove` apaga um `.service` que o app trouxe por `managed`.

### casa

As seis capabilities e as recusas das tabelas acima foram medidas na imagem; o que mudou depois foi **onde ela roda**. A unit montava o `podman.sock` deste usuário, o que dá ao painel (e a quem entra nele) o controle de todos os containers; agora ela roda no motor Podman do `casa-engine.service` (`GlobalArgs=--root=...`, como o umbrel), com o socket desse motor como `/var/run/docker.sock`, então os apps que ele instala ficam num motor próprio. Quatro coisas apareceram testando assim: **(1)** o entrypoint procura o próprio container pelo motor que recebe, então a unit tem de rodar nesse motor (o mesmo `Failed to identify the current container!` do umbrel). **(2)** O socket é `0600` do usuário, que dentro do container é root, mas o app baixa para o uid 1000: `permission denied while trying to connect to the Docker daemon socket`; o serviço do motor põe o socket em `0666` (`ExecStartPost`), seguro porque a pasta dele em `/run/user/<uid>` é `0700` e o socket só é alcançável pelo mount. **(3)** Um `Secret=` pertence ao motor que o criou, então `casa-user` é criado no motor próprio (`secret_podman()` no `install.py`) e não no do usuário. **(4)** A pasta de dados com rótulo privado (`:Z`) deixava os apps de fora: `stat .: permission denied` no Memos, como o antigo `mkdir /DATA: permission denied`; com o rótulo compartilhado (`:z`) os apps escrevem nela. Medido: um app por compose (Whoami) e um da loja (Memos) instalados pela API rodaram no motor próprio (nada deles no `podman ps` do usuário), os dois sobreviveram a um restart do CasaOS, backup e remoção funcionam e a remoção para o motor com os apps. O Excalidraw da loja não sobe (o compose dele diz `user: 1000:1000` numa imagem que quer root).

### edentext

Um app estático (o editor roda no navegador) em `nginx:alpine`, mais um relay opcional para sessões compartilhadas. Aceitou `ReadOnly=true` com `/tmp`, `/var/cache/nginx` e `/var/run` em tmpfs, `NoNewPrivileges` e `DropCapability=ALL` com quatro de volta, cada uma achada tirando-a de um conjunto que funcionava: `CHOWN` (sem ela o nginx sai nas pastas de cache), `SETUID` e `SETGID` (os workers baixam para `nginx`) e `NET_BIND_SERVICE` (porta 80); sem nenhuma delas a página nunca responde (sai com 2 erros). O `User=` continua o root da imagem: o nginx precisa dele para abrir a porta 80 e baixa sozinho. Testado rodando com podman e depois pelo `qh`: a página respondendo 200 e saudável, com o `wget --spider` da imagem como sonda. **O relay é a opção de instalação** (`collaboration`: `without` por padrão, a imagem do próprio projeto sozinha, ou `relay`): `EDENTEXT_RELAY_UPSTREAM` faz o entrypoint da imagem escrever um include do nginx e editar o `default.conf` na subida, então `/etc/nginx` é um tmpfs com `tmpcopyup` (a primeira tentativa com a raiz somente leitura simples não subiu, sem mensagem no journal: o container sumiu antes de poder dizer). Medido com ele: um handshake WebSocket em `/relay` respondeu `101 Switching Protocols` com a origem que o relay permite (`ALLOWED_ORIGINS`) e `403` com outra. O relay (`edentext-relay`, Node) roda como `User=1000:1000` com todas as capabilities tiradas e raiz somente leitura. Os presets `EDENTEXT_*` de IA, ditado e modelos precisam da raiz gravável (o entrypoint escreve `edentext.config.json` na raiz web), por isso não estão ligados aqui e as notas dizem como desligar o `ReadOnly`.

### favicons

O compose do próprio projeto sobe dois containers: a API e um renderer sem rede que decodifica as imagens por um socket numa pasta compartilhada; esse é o padrão aqui (`renderer=separate`). `renderer=inline` é a forma de container único que o projeto documenta, em que cada imagem é decodificada num processo filho com seccomp. Os dois rodam somente leitura, sem nenhuma capability e como `nobody` (65534); a imagem é um binário estático sem shell, então não há `HealthCmd` e a unit pergunta `/healthz` pelo host no `ExecStartPost`. Medido: os dois modos respondem `/color/<domínio>` com `image/svg+xml`. A pasta do socket usa `:z` porque duas units a montam.

### bield

### bield

Modo embutido do compose do projeto: o Bield entra na tailnet como um nó próprio (imagem distroless, um binário, usuário 65532). Raiz somente leitura, `Tmpfs=/tmp`, todas as capabilities removidas, sem o socket do Docker (o próprio projeto avisa que equivale a root no host). A imagem não tem shell, então a sonda é o próprio `bield healthcheck` em `HealthCmd=CMD …` (a forma simples vira `CMD-SHELL` e falha). A página de setup é publicada só no loopback do host (`BIELD_SETUP_LISTEN=0.0.0.0:4700` por dentro), porque, até o Bield logar, quem a alcança pode adicioná-lo à própria tailnet. Medido: healthy, página de setup 200, o restart mantém os dados; o login no Tailscale em si não foi exercitado (adicionaria um nó numa tailnet real). O modo host (`network_mode: host` e o socket do tailscaled) não é oferecido.

### inkvoice

### inkvoice

O compose do projeto é o app mais um Gotenberg opcional (perfil `pdf`). A instalação padrão é só o app; `pdf=gotenberg` acrescenta o impressor de anexos de e-mail, com as flags do projeto (sem scripts, sem requisição a endereço nenhum: `--chromium-allow-list=^file:///tmp/`, os dois bloqueios de IP, `--chromium-disable-javascript`) no mesmo `gotenberg:8.37` do paperless-ngx. O app roda como o usuário `bun` da imagem (`User=1000:1000`, então o chown do entrypoint, que só roda como root, é dispensado), raiz somente leitura, todas as capabilities removidas. `COOKIE_SECURE=true`: entre pelo endereço da tailnet. Medido: `/health` 200, `POST /api/v1/auth/login` com a senha gerada 200, o app alcança `gotenberg:3000`, o restart mantém os dados.

### may

### may

O entrypoint da imagem começa como root e passa para o usuário `may` com `gosu`, então `User=` não funciona (`failed switching to "may": operation not permitted`, medido). O máximo que ela aceita: `ReadOnly`, `DropCapability=ALL` mais `CHOWN` (acerta o dono da pasta de dados), `SETUID` e `SETGID` (gosu). `Tmpfs=/home/may` é para o socket de controle do gunicorn, que senão registra um erro de somente leitura a cada início. Medido: `/health` 200 e a senha de administrador gerada entra (302 para o painel); o restart mantém os dados. O `ADMIN_PASSWORD` fixo vem de um secret, então não há o que pescar nos logs.

### ododash

### ododash

O entrypoint da imagem começa como root e passa para o usuário `may` com `gosu`, então `User=` não funciona (`failed switching to "may": operation not permitted`, medido). O máximo que ela aceita: `ReadOnly`, `DropCapability=ALL` mais `CHOWN` (acerta o dono da pasta de dados), `SETUID` e `SETGID` (gosu). `Tmpfs=/home/may` é para o socket de controle do gunicorn, que senão registra um erro de somente leitura a cada início. Medido: `/health` 200 e a senha de administrador gerada entra (302 para o painel); o restart mantém os dados. O `ADMIN_PASSWORD` fixo vem de um secret, então não há o que pescar nos logs.

### romarr

### romarr

O entrypoint começa como root e passa para `PUID:PGID` com `su-exec`, então `User=` não é usado. Medido: raiz somente leitura, `DropCapability=ALL` mais `CHOWN`, `SETUID` e `SETGID` bastam (o único aviso é que o `/etc/passwd` somente leitura não consegue nomear o uid 1000, o que só importa para montagens de pastas na nuvem). A biblioteca é do tipo pasta simples (`LIBRARY_KIND=folder`, `LIBRARY_PATH=/data/roms`) para não exigir mais nada; RomM, Gaseous e o cliente de download se definem no app, com a mesma montagem `/data` dos outros apps *arr para os caminhos concordarem. A senha vem de um secret (`ROMARR_PASSWORD`), o que fecha a janela em que o primeiro visitante toma posse da instalação. Medido: `/api/health` 200 e `POST /api/v1/login` com a senha gerada 200; o restart mantém os dados.

### chaptarr

### chaptarr

O entrypoint cria o usuário `abc` e faz chown, então `ReadOnly=true` falha de imediato (`useradd: cannot lock /etc/passwd`, medido); a raiz fica gravável. `DropCapability=ALL` mais `CHOWN`, `SETUID` e `SETGID` bastam. O padrão é SQLite, como no compose do projeto; `database=postgres` acrescenta um PostgreSQL 17 com os três bancos que o app quer (`chaptarr-main`, `-log`, `-cache`; o primeiro é o `POSTGRES_DB`, os outros dois vêm do `initdb.sql`, um arquivo gerenciado) e as variáveis `Chaptarr__Postgres__*`, com a senha vinda de um secret. A imagem não tem `curl`: a sonda é `wget --spider /ping`. Medido nos dois modos: healthy, `/ping` 200; com PostgreSQL o app criou 67 tabelas em `chaptarr-main`. Trocar o banco depois de instalar é remover e reinstalar (o `.env` e a pasta `config` ficam).

### holyarrs

### holyarrs

Um binário Go estático em `scratch`, sem shell: aceita o conjunto completo de uma vez (`ReadOnly`, `DropCapability=ALL`, `User=1000:1000`, no-new-privileges) e começa como o usuário que recebe, ignorando `PUID`. A sonda é o próprio `/holyarrs -healthcheck` do binário (`HealthCmd=CMD …`, não `CMD-SHELL`). O dono é criado no primeiro início a partir de `HOLYARRS_OWNER_NAME` e do secret `HOLYARRS__AUTH__INITIALPASSWORD`, então o primeiro visitante não toma posse da instalação; o `HOLYARRS_ALLOWED_HOSTS` precisa levar o nome da tailnet. O app recusa um `/config` em tmpfs (`config folder is in memory`), o que importa ao testar em `/tmp`. A pasta de mídia é uma montagem `/data`, como nos outros apps *arr. Medido: healthy, `POST /api/v1/auth/login` com `{name, password}` 200, o restart mantém os dados.

### dashbrr

### dashbrr

O compose do projeto roda o app com PostgreSQL 15 (o SQLite é a alternativa comentada), então esse é o padrão aqui (`postgres:15.20-alpine`); `database=sqlite` tira o container. O app aceita o conjunto completo, inclusive `User=1000:1000` (a tag publicada não define `USER` e roda como root; medido): `ReadOnly`, `DropCapability=ALL`, com `/config` como única pasta gravável (`DASHBRR__CONFIG_PATH` ali evita um aviso de somente leitura). A sonda é `wget --spider /health`. A senha chega ao app como `DASHBRR__DB_PASSWORD`, de um secret. Medido nos dois modos: healthy, `/health` 200, PostgreSQL conectado e tabelas criadas. Trocar o banco depois de instalar é remover e reinstalar (o `.env` fica).

### staaash

### staaash

O compose do projeto é o servidor, um worker e o PostgreSQL 18 (sem SQLite, então sem opção de banco). A URL do banco leva a senha, então as duas units do app a montam no início a partir do secret com um wrapper `/bin/sh -c` (`Entrypoint=/bin/sh`) e o servidor mantém o comando da própria imagem (`prisma migrate deploy` e depois o servidor). O compose os roda como root a menos que `STAAASH_USER` esteja definido; aqui aceitam o conjunto completo: `User=1000:1000`, `ReadOnly`, `DropCapability=ALL`, `Tmpfs=/tmp`. A pasta da biblioteca é compartilhada pelas duas units, então `:z`. O worker não tem porta nem sonda (`# check: ignore health`); a do servidor é `/api/health/live`, e `/api/health/ready` responde 503 até a configuração do primeiro uso. O PostgreSQL 18 monta `/var/lib/postgresql` (não `…/data`). Medido: servidor healthy, 31 tabelas criadas pelas migrações, o restart mantém os dados.

### attic

### attic

O compose do projeto é o app, o PostgreSQL 16 e um Keycloak para login único. O app também tem login local por senha (`ATTIC_ADMIN_EMAIL`/`ATTIC_ADMIN_PASSWORD`, cujo padrão é `admin`/`admin`, então a senha vem de um secret), que é o que se instala; o Keycloak fica de fora porque exige um hostname público próprio e um realm montado à mão, e um provedor que já está no catálogo (Authentik, Pocket ID) pode ser usado pelas linhas `ATTIC_OIDC_*` comentadas do `.env`. O compose sobe a imagem como root e o entrypoint rebaixa os privilégios; o `USER` da própria imagem já é 1000, então aqui aceita o conjunto completo: `User=1000:1000`, `ReadOnly`, `DropCapability=ALL`. A URL do banco leva a senha, então um wrapper `/bin/sh -c` a monta a partir do secret e depois roda o entrypoint da imagem. O S3 não é configurado, então os envios vão para `/data/uploads`. Medido: healthy, `/health` 200, `POST /auth/login` com a senha gerada 200, o restart mantém os dados.

### compdesk

### compdesk

Um beta público cujo compose tem três serviços: um `config-init` de uma vez só (root, acerta o dono das pastas para o uid 1001 e grava o secret do banco em `/config`), o PostgreSQL 16 lendo esse secret como arquivo, e o app. O Quadlet não tem um one-shot limpo pela regra 24 (`Restart=always`), então o init roda o mesmo script e depois `sleep infinity`, com `test -s /config/secrets/postgres_password` como sonda, o que faz as outras duas esperarem por ele. A pasta de configuração é `0700`, então o PostgreSQL não roda como `User=70`: fica como root com `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETUID`, `SETGID` (o compose diz que quebra com `cap_drop: ALL`). O app aceita `User=1001:1001`, `ReadOnly`, `DropCapability=ALL`, com `/app/.next/cache` em tmpfs (o `--tmpfs` do podman não tem a opção `uid=`: `unknown mount option`). As pastas compartilhadas por duas ou três units usam `:z`. Medido: as três healthy, `/api/health/live` e `/setup` 200, o banco responde, o token de uso único aparece no log, o restart mantém os dados; o assistente em si não foi concluído.

### hi-events

### hi-events

O projeto documenta duas formas: a página e a API em imagens separadas (a recomendação dele para produção) ou a imagem all-in-one (página, API, worker de filas e agendador sob o supervisord num container); esta é a all-in-one, com PostgreSQL 17 e Redis 7, os serviços do compose all-in-one do próprio projeto. A imagem começa como root, roda as migrações e faz `chown` de `/app/backend`, depois o supervisord roda nginx, php-fpm, o frontend Node e os workers, então `ReadOnly=true` e `User=` estão fora; `DropCapability=ALL` mais as sete acima é com o que ela roda (não reduzido mais). Só `storage/app` (envios) é volume: montar o `storage` inteiro esconde as pastas `framework/` que a imagem criou e o `cache:clear` falha (`Failed to clear cache`, medido). A URL do banco leva a senha, então um wrapper `/bin/sh -c` monta o `DATABASE_URL` a partir do secret e roda o `/startup.sh` da imagem. `APP_KEY` e `JWT_SECRET` são secrets. Os endereços (`VITE_*`, `APP_*_URL`) são os da tailnet. Medido: as três healthy, `/` 200, `POST /api/auth/register` e `/api/auth/login` funcionam, o restart mantém os dados.

### opnform

### opnform

O compose do projeto são oito containers; todos estão aqui. O nginx da frente mantém o `nginx.conf` do projeto como arquivo gerenciado (ele cita `opnform-client` e `opnform-api`, por isso essas units têm exatamente esses nomes) e roda somente leitura com tmpfs para o `conf.d`, o cache e o `/var/run`. A imagem da API (php-fpm, e a mesma imagem nos três workers) roda o entrypoint como root: grava a configuração do PHP, cria e faz `chown` das pastas de storage e gera as chaves OAuth, então `ReadOnly=true` e `User=` estão fora e ela mantém cinco capabilities; a pasta de storage é compartilhada pelas quatro units (`:z`). O cliente web (Node) aceita `ReadOnly` e nenhuma capability. Senhas e chaves são secrets (`APP_KEY`, `JWT_SECRET`, o secret de frente compartilhado pela API e pelo cliente, a senha do banco). Medido: as oito healthy, `POST /api/register` e `/api/login` pelo nginx funcionam, o restart mantém os dados.

### bookorbit

### bookorbit

O compose do projeto é o app e o PostgreSQL com pgvector (`pgvector/pgvector:1.0.0-pg18`, rodando como 999), mais dois perfis opcionais. O app já vem endurecido nesse compose (somente leitura, todas as capabilities removidas menos as cinco acima, no-new-privileges) e o entrypoint dele passa para `PUID:PGID` com `su-exec`, então é copiado como está; a senha, o segredo do JWT e o token do primeiro uso são secrets, e o endereço do banco dispensa wrapper porque o app o monta a partir de `POSTGRES_*`. O perfil `tts` é a opção de instalação `tts` (`kokoro`: `ghcr.io/remsky/kokoro-fastapi-cpu:v0.10.0`, 3,3 GB, alcançado em `http://kokoro:8880`; capabilities removidas, raiz gravável porque grava o cache do modelo). O perfil `read-aloud` (um worker com modelo de alinhamento de fala) não é oferecido. Medido: healthy, `/api/v1/health` 200, `POST /api/v1/auth/setup` com o token e um login funcionam, o app alcança o `/v1/audio/voices` do Kokoro.

### jellyfin

Hardening na tabela acima (`DropCapability=ALL`, `UserNS=keep-id`, `NoNewPrivileges`, `PidsLimit=256`). **A GPU é uma opção de instalação** (`gpu`, regra 22): `cpu` (o padrão, o que a imagem do projeto faz de fábrica) ou `nvidia` (`requires` `nvidia-gpu`), cujo drop-in só acrescenta o dispositivo CDI (`AddDevice=nvidia.com/gpu=all`); o hardening fica. A conversão por hardware continua desligada no Jellyfin até ser ligada em Painel > Reprodução (NVENC). Medido numa GTX 1050 Ti (2026-12-22), instalado com `--option gpu=nvidia`: o `nvidia-smi` funciona dentro como uid 1000 e o `jellyfin-ffmpeg` lista `h264_nvenc`; um vídeo de teste H.264 1080p pedido em H.264 de 1280 de largura por HLS foi convertido com `h264_nvenc` (cerca de 40 fps no começo, o primeiro segmento em 4,4 s), o `ffmpeg` apareceu no `nvidia-smi` (204 MiB, codificador 46%, decodificador 99%) e o `TranscodingInfo` da sessão disse `HardwareAccelerationType: nvenc`. VAAPI em `/dev/dri` (Intel ou AMD) não foi testado: o único render node aqui é o da NVIDIA, e não há opção para isso.

### jellydash

### jellydash

O compose do projeto é o app mais o MariaDB 11 (o padrão aqui) e uma variante com SQLite (`database=sqlite`, um container a menos). A imagem é PHP-Apache: o entrypoint, como root, cria e faz `chown` das pastas de cache, sessões e envios, sobe os workers ao lado do Apache e passa para `www-data`, então `ReadOnly=true` e `User=` estão fora; ela mantém seis capabilities (as seis acima são com o que roda, não reduzido mais). As seis pastas dos volumes nomeados do compose são pastas do host aqui. `TRUSTED_PROXIES` precisa levar endereços ou faixas ou ficar vazio: `*` faz toda requisição responder 503 `Jellydash request configuration is invalid` (medido). Medido nos dois modos: healthy, `/` responde 302 para a configuração do primeiro uso, o banco MariaDB ganhou as tabelas (o arquivo SQLite é criado em `var/data`), o restart mantém os dados.

### securo

### securo

O compose de produção é a página (nginx), a API, um worker Celery, um beat Celery, o PostgreSQL com pgvector (`pgvector/pgvector:1.0.0-pg16`) e o Redis 8, com um `migrate` de uma vez só. Tudo aceita o conjunto completo: raiz somente leitura, `DropCapability=ALL`, usuário não-root (`1000` nas imagens Python, `101` no nginx). O one-shot foi incorporado ao início da API (`alembic upgrade head && uvicorn …`; as cerca de 150 migrações levam cerca de um minuto no primeiro início, por isso a sonda tem 90 s de período de início). A URL do banco leva a senha, então um wrapper `/bin/sh -c` a monta a partir do secret. O nginx da página precisa de `/etc/nginx/conf.d` gravável para renderizar o template: um `Mount=type=tmpfs` ali com modo 1777 e sem copy-up (o `Tmpfs=` copia o `default.conf` original como root e o template nunca o substitui, então `/api` responde 404 — medido). As sondas: o `/api/health` da própria API; o `celery inspect ping` do worker; o agendador não tem (a imagem não traz `ps`/`pgrep`: `# check: ignore health`). `HealthCmd=CMD python -c "…"` é cortado nas aspas pelo Quadlet e falha com erro de sintaxe: usa-se `CMD-SHELL`. A opção de instalação `assistant=agents` é o perfil `agents` do projeto (o servidor MCP); o `AGENTS_ENABLED=true` dela vai para o `securo.env`, que as units Python leem depois do próprio arquivo. O perfil `plugins` não é oferecido. Medido: todas as units healthy, cadastro e login pelo nginx 200, o worker responde ao ping, o servidor MCP está healthy.

### haproxy-manager

Uma imagem roda o supervisord com o gerenciador, o HAProxy, o Keepalived e o acme.sh, como root, e o entrypoint grava em `/etc/haproxy`, `/etc/keepalived` e na pasta do acme, então `ReadOnly=true` e `User=` estão fora. O compose do projeto acrescenta `NET_ADMIN`, `NET_BROADCAST` e `NET_RAW` para o Keepalived; rootless não teriam efeito na rede do host, então saem, e a imagem roda com cinco capabilities, cada uma das seis anteriores tirada sozinha (2.6.2): sem `SETUID` o HAProxy morre com `Cannot set uid 997`, sem `SETGID` com `Cannot set gid 997`, sem `DAC_OVERRIDE` com `cannot bind UNIX socket (Permission denied) [/run/haproxy/admin.sock]`; sem `KILL` o reload deixa o worker antigo rodando e a parada leva 24 s em vez de 4; sem `CHOWN` o `haproxy.cfg` fica `0600 root:root` (e não `0640 root:haproxy`) e o bouncer do CrowdSec não receberia a configuração dele. `FOWNER` não é preciso (início, apply, reload, restart e um certificado enviado). Não exercitados: emissão ACME, Cloudflare Tunnel, CrowdSec e a instalação de pacote em tempo de execução do AD CS. Usa `Network=host` como o compose do projeto (igual ao homebridge aqui), então não há nome no tsdproxy; o HAProxy não consegue abrir portas abaixo de 1024 a menos que o `ip_unprivileged_port_start` do host permita, e o IP virtual do Keepalived não funciona rootless (o log mostra `PermissionError … 'arping'` do watchdog, inofensivo sem Keepalived). O administrador vem do secret (`HAM_ADMIN_PASSWORD`), então o primeiro visitante não toma a interface. Medido: healthy, `POST /api/login` com a senha gerada 200 e com uma errada 401, o HAProxy subiu.

### linkbreeze

Aceitou tudo: `ReadOnly=true` com `/tmp` de 64M, `DropCapability=ALL` e `UserNS=keep-id:uid=1000,gid=1000` (a imagem já roda como `node`, e só `/app/data` é gravado, que a loja entrega a esse uid). Medido: healthy, `/api/health` informa a chave secreta como definida, a primeira visita redireciona para `/setup`, o arquivo SQLite é criado e o app volta depois de um restart.

### financial-dashboard

Aceitou tudo: `ReadOnly=true` com `/tmp` de 64M, `DropCapability=ALL` e `UserNS=keep-id:uid=1000,gid=1000` (a imagem roda com o usuário `nextjs`; só `/app/data` é gravado, onde fica a senha do painel). Medido: healthy, `/` redireciona para `/login` com o formulário de criar senha, a pasta de dados é gravável e sobrevive a um restart. O único erro no log é a busca ao Firefly III, esperado até o endereço ser informado na interface; o lado do Firefly III não foi exercitado.

### jellyglance

O app: `DropCapability=ALL`, `NoNewPrivileges` e `PidsLimit`, mas roda como root do container e com o sistema de arquivos gravável. Ao iniciar ele grava `/app/apps/web/dist/env.js` (as configurações do navegador, numa pasta de dono root), então `ReadOnly=true` falha com `EROFS` e `User=1000:1000` também não conseguiria gravar; nenhuma capability é necessária (o root é dono dos arquivos). As pastas de upload (`backup-data`) são criadas dentro da imagem e se perdem ao recriar, o que só importa para importar arquivos do Tautulli/Jellystat. O PostgreSQL 19.0 (o compose do projeto roda `postgres:19-alpine`) aceita o endurecimento de sempre: `ReadOnly`, `User=70` e `/var/lib/postgresql` como volume. Medido: os dois healthy, migrações aplicadas, `/auth/isConfigured` responde (`state: 0`, sem configurar), a página carrega e sobrevive a um restart. O lado do Jellyfin não foi exercitado.

### openresto

Três imagens do projeto (API, página de reservas e nginx), todas na mesma release. O entrypoint da API cria as pastas de dados, faz `chown` para o usuário `app` e cai para ele com `runuser`, então ela fica como root com `CHOWN`, `FOWNER`, `SETGID` e `SETUID` (nada mais foi preciso; `ReadOnly=true` funciona porque só `/data` e a pasta de mídia são gravadas). A página de reservas (`serve`) roda como `User=1000:1000` somente leitura. O nginx gera a configuração na subida em `/etc/nginx/conf.d`, então roda como `User=101:101` na porta 8080 (o compose do projeto usa 80) com `Tmpfs=` em `mode=1777` para `conf.d`, `/var/run` e `/var/cache/nginx` (um tmpfs é de root por padrão, e o `Tmpfs=` copia o `security-headers.conf` original). A pasta de mídia é montada `:z` porque a API grava e o nginx lê. Medido: os três healthy, `/api/health` 200 pelo nginx, login do admin com a senha gerada 200 e com uma errada 401, o arquivo SQLite criado e sobrevive a um restart. E-mail, push e passes de carteira não foram exercitados.

### catalogit

Cinco units do compose de servidor do projeto (PostgreSQL 16, Silo para os anexos, API, servidor MCP e o nginx da interface); o container `cron` pequeno que chama o endpoint de renovação ficou de fora (veja as notas). A API roda como o `appuser` da imagem com `ReadOnly=true` e sem capabilities; o `DATABASE_URL` é montado na subida a partir do secret (`Entrypoint=/bin/sh`). A imagem do MCP guarda o código numa pasta só de root (modo 750), então `User=1000:1000` falha com `No module named 'catalogit_mcp.server'`: ele roda como root, que não precisa de capability para ler os próprios arquivos. O Silo (armazenamento compatível com MinIO, fixado pelo digest do projeto) aceita `User=1000:1000` e `ReadOnly=true`. O nginx da interface traz `resolver 127.0.0.11` (o DNS do Docker) fixo, que o Podman não oferece, então o app leva o próprio `default.conf` (arquivo gerenciado) com `proxy_pass` simples para os nomes dos containers e porta 8080, rodando como `User=101:101` com `Tmpfs=` em `mode=1777` para `/var/run` e `/var/cache/nginx`. Medido: cinco healthy, `/health` pelo nginx, login do admin com a senha gerada 200 e com uma errada 401, `/mcp` chega ao servidor (406 sem o cabeçalho de event-stream) e a pilha volta depois de um restart. Reiniciar a API ou o MCP derruba o nginx (`Requires=`), então suba a unit principal depois.

### rackpad

Aceitou tudo: `ReadOnly=true` com `/tmp` de 64M, `DropCapability=ALL` e `UserNS=keep-id:uid=10001,gid=999` (o usuário `rackpad` da própria imagem; só `/data` é gravado). O health check da imagem é um `node -e` de uma linha, repetido aqui como `CMD-SHELL` porque o Quadlet quebraria as aspas na forma `CMD`. Em produção o app só responde aos hosts e origens que conhece (`TRUSTED_HOSTS`, `TRUSTED_ORIGINS`), então eles levam o nome da tailnet e a porta local. Medido: healthy, `/api/auth/status` diz `needsBootstrap`, criar o primeiro admin por `/api/auth/bootstrap` e entrar 200 (senha errada 401), o arquivo SQLite gravado e sobrevive a um restart. Descoberta, importação do Proxmox/Hyper-V e OIDC não foram exercitados.

### zublo

Uma imagem PocketBase cujo entrypoint roda como root, faz `chown` em `/pb/pb_data` e cai para o usuário `zublo` com `su-exec`, então `User=` está fora (o `su-exec` precisa de root), mas `ReadOnly=true` com `DropCapability=ALL` e só `CHOWN`, `SETGID` e `SETUID` funciona (o `DAC_OVERRIDE` foi testado e não é preciso, nem num restart sobre uma pasta que já é do usuário do app). O `PB_ENCRYPTION_KEY` é o secret `zublo-encryption-key`. Medido: healthy, `/api/health` 200, a página carrega, a API de coleções responde e os arquivos de dados são criados, e sobrevive a um restart. A configuração da primeira execução na página não foi exercitada.

### torqvoice

O app aceita `ReadOnly=true`, `DropCapability=ALL` e o usuário da própria imagem (`1001:65533`). O entrypoint (`init-db.sh`) monta a conexão a partir de `POSTGRES_*` quando `DATABASE_URL` não está definido, então não precisa de wrapper de shell, e roda as migrações do Prisma; as pastas graváveis são os envios, os backups e o cache do restic (uma pasta cada, já que um tmpfs seria de root). O PostgreSQL 16 segue o compose do projeto (`postgres:16-alpine`) com o endurecimento de sempre. O app recusa login de qualquer origem que não seja `NEXT_PUBLIC_APP_URL` (`INVALID_ORIGIN`). Medido: os dois healthy, `/api/v1/health` informa banco, armazenamento e jobs ok, migrações aplicadas, cadastro e login por `/api/public/auth` funcionam e sobrevive a um restart. E-mail, backups para o restic e as integrações de calendário não foram exercitados.

### optistack

Aceitou tudo: `ReadOnly=true` com `/tmp` de 64M, `DropCapability=ALL` e `UserNS=keep-id:uid=1000,gid=1000` (o usuário `node` da imagem base, que não tem `wget` nem `curl`, então o health check é um `fetch` do `node -e` repetido como `CMD-SHELL`). A imagem roda como root por padrão e cria `/app/uploads` na subida, então `ReadOnly=true` falhou primeiro com `EROFS ... mkdir '/app/uploads'` até essa pasta virar volume. Medido: healthy, o admin padrão nasce do secret (`POST /api/login` 200, senha errada 401), o `supplements.db` é criado e sobrevive a um restart. A análise por IA (OpenRouter ou Ollama) e o OIDC não foram exercitados.

### rsspub

Aceitou tudo: `ReadOnly=true` com `/tmp` de 128M, `DropCapability=ALL` e `UserNS=keep-id:uid=1000,gid=1000` (a imagem é um binário Rust sobre Debian slim, root por padrão; só `/app/db` é gravado). A imagem não tem curl, wget nem interpretador, então não há health check: o `ExecStartPost` pergunta à porta publicada, a partir do host. A autenticação é HTTP Basic com `RPUB_USERNAME` e o secret `RPUB_PASSWORD`; a página única em `/` é servida sem ela, o resto (o feed OPDS com `SECURE_OPDS=true`) pede. Medido: o serviço sobe e responde, `/opds` 200 com a senha gerada e 401 sem ela ou com errada, `rpub.db` criado e sobrevive a um restart. Buscar feeds e montar um EPUB não foram exercitados.

### rsshub

O app aceita `ReadOnly=true` com `/tmp` de 128M, `DropCapability=ALL` e `User=1000:1000` (o usuário `node` da imagem), com o cache no Redis. A imagem é refeita todo dia a partir do `master` e não tem número de versão (as tags das releases parecem `v2026.12.11-8834.ga137766`, mas as tags do registro são datas e commits), então é fixada pelo digest do índice multi-arquitetura em vez de uma tag; a loja não a move, troque o digest à mão. O compose do projeto tem o navegador (`browserless/chromium`) ao lado, marcado como opcional: é a opção de instalação `browser` (desligada por padrão, cerca de 1,5 GB), que acrescenta `PLAYWRIGHT_CDP_ENDPOINT` ao arquivo de ambiente do app e o container `rsshub-browserless`, na rede privada e com o token padrão do projeto. O navegador roda com o próprio uid 999 e todas as capabilities removidas, mas com raiz gravável e sem `ReadOnly=true` (o Chromium grava perfis e caches). Medido: três healthy, `/healthz` 200, a rota `/github/issue/DIYgod/RSSHub` devolve um feed e o Redis guarda as chaves de cache; com a opção, o app alcança o `/pressure` do navegador. Nenhuma rota que só funciona com o navegador foi exercitada.

### phylum

O app aceita `ReadOnly=true` com `/tmp` de 128M, `DropCapability=ALL` e `UserNS=keep-id:uid=1000,gid=1000` (a imagem é Alpine e root por padrão; só `/var/lib/phylum` é gravado). A senha do banco chega como `PHYLUM_DB__PASSWORD` por um secret, com os outros campos da conexão no arquivo de ambiente. O PostgreSQL 17 segue o compose do projeto (`postgres:17`, aqui a variante alpine) com o endurecimento de sempre. O projeto publica no Codeberg, que a verificação de releases da loja não lê, então a tag fica fixa na unit e é trocada à mão. Medido: os dois healthy, `/api/v1/info` responde com o estado da configuração da instância e a página carrega, e sobrevive a um restart. A configuração em si (que cria o primeiro usuário) e os clientes nativos não foram exercitados.

### obsidian

A build da linuxserver.io (o projeto não publica imagem), um desktop Selkies transmitido ao navegador: s6 como root e depois a sessão como o usuário `abc`. O `DropCapability=ALL` deixa `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID` e `SETUID`; sem `DAC_OVERRIDE` e `FOWNER` a sessão não mexe no próprio `/config` (`Permission denied`, `chmod: Operation not permitted`) e o Obsidian nunca abre, embora o container fique healthy. `ReadOnly=true` e `User=` estão fora (o s6 e o desktop gravam por toda a raiz e precisam de root para começar). O `ShmSize=1g` é exigência da própria imagem para o Chromium; o `seccomp=unconfined` não foi preciso, porque o wrapper abre o Obsidian com `--no-sandbox`. A página pede HTTP Basic (`CUSTOM_USER` e o secret `PASSWORD`): sem ele 401, com senha errada 401. Um erro inofensivo de `mknod /dev/input/js0` aparece no log. Medido: healthy, a senha gerada recebe 200, o processo `/opt/obsidian/obsidian` roda como `abc` depois da primeira requisição e sobrevive a um restart. Abrir de fato o desktop num navegador (o stream por websocket) não foi exercitado.

### calibre

A build da linuxserver.io (o projeto não publica imagem), o mesmo desktop Selkies do obsidian e do libreoffice, com a GUI do próprio Calibre iniciada pelo autostart da sessão; a página fica na **8080**, não na 3000 (`CUSTOM_PORT=8080` na imagem), e a unit publica, confere e põe no proxy essa. A release vem de `kovidgoyal/calibre` (`9.21.0`, a tag que a imagem usa) e a pasta de livros é a mesma `${MEDIA_DATA_DIR}/books` que o Calibre-Web lê (`:z`, duas units numa pasta). Medido na 9.21.0: só `DropCapability=ALL` falha (`chown: changing ownership of '/config': Operation not permitted`, sem processo do Calibre); as cinco capabilities do obsidian o sobem. **`ReadOnly=true` com `Tmpfs=/tmp:size=256M` funciona aqui**, ao contrário do obsidian e do libreoffice: a imagem mostra o aviso de somente leitura (serviços próprios e `PUID` desligados), registra `ln: failed to create symbolic link '/usr/bin/steam': Read-only file system` e `chmod ... /usr/bin/xdg-open`, tudo inofensivo, a sessão sobe, a página responde 200, a GUI roda e o `ebook-convert` grava pelo `/tmp` (a pasta `/config` precisa ser um volume de verdade, como na unit; sem um, a raiz somente leitura quebra tudo). O rótulo SELinux padrão basta: o Qt não tem o carregador de ícones com `bwrap` do libreoffice (`container_runtime_t` também foi medido e não mudou nada). Exercitado: 200 à senha e 401 a uma errada, `ebook-convert` de um texto para EPUB e de EPUB para MOBI, e uma biblioteca criada em `/config/lib` com um livro importado pela API Python do Calibre (o `calibredb` recusa com a GUI aberta: uma instância por usuário). A janela da GUI em si não foi vista de um navegador (o Calibre roda em Wayland aqui, que o `xdotool` não guia).

### libreoffice

A build da linuxserver.io (o projeto não publica imagem), um desktop Selkies (labwc em Wayland, Xwayland) transmitido para o navegador: s6 como root, depois a sessão como o usuário `abc`, do mesmo jeito que o obsidian, e a instalação o segue (`ShmSize=1g`, HTTP Basic com o secret `PASSWORD`). Medido na 25.8.7: só `DropCapability=ALL` falha (`chown: changing ownership of '/config': Operation not permitted`); `CHOWN`, `SETGID` e `SETUID` sobem a página (200), mas a sessão não consegue criar `/config/.config` (`Permission denied`), então `DAC_OVERRIDE` e `FOWNER` voltam: cinco capabilities. `ReadOnly=true` fica de fora (`selkies-session: cannot make a runtime directory: Permission denied`), e `User=` também (s6). **`SecurityLabelType=container_runtime_t` é o que não é óbvio**: com o rótulo SELinux padrão o Writer abre e morre na hora (`Gtk:ERROR ... Failed to load .../image-missing.svg: Loader process exited early`), porque o carregador de ícones (glycin) roda dentro de `bwrap --dev /dev`, que não consegue montar o `devpts` (`bwrap: Can't mount devpts on /dev/pts: Permission denied`). Medido com um container descartável: falha com o rótulo padrão, com `seccomp=unconfined`, com `unmask` e como root, funciona com `label=disable`, `container_runtime_t` e `container_engine_t`, e falha com `container_kvm_t`; a unit usa `container_runtime_t`, como o agente do beszel, e não `label=disable`. Exercitado: a página responde 200 à senha e 401 a uma errada; o `soffice --headless` converteu um texto em PDF e um CSV em XLSX; o Writer abriu no display da sessão (forcei X11 só para o `xdotool` poder guiá-lo), recebeu texto digitado e salvou `/tmp/doc1.odt` com ele. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### joplin

A build da linuxserver.io (`3.7.27`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` com `Tmpfs=/tmp:size=256M` funciona (a pasta `/config` precisa ser um volume de verdade, como na unit). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o processo do desktop do Joplin roda como `abc` e gravou o perfil (`database.sqlite`) com a raiz somente leitura. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### zotero

A build da linuxserver.io (`10.0.11`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` com `Tmpfs=/tmp:size=256M` funciona (a pasta `/config` precisa ser um volume de verdade, como na unit). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o processo do Zotero roda e a pasta do perfil foi criada em `/config` com a raiz somente leitura. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### gimp

A build da linuxserver.io (`version-7129680d (and its digest)`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` com `Tmpfs=/tmp:size=256M` funciona (a pasta `/config` precisa ser um volume de verdade, como na unit). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o processo da GUI do GIMP roda com a raiz somente leitura (um lote rodado de fora da sessão falha só por falta de display). A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### krita

A build da linuxserver.io (`5.3.5`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` com `Tmpfs=/tmp:size=256M` funciona (a pasta `/config` precisa ser um volume de verdade, como na unit). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o processo da GUI do Krita roda com a raiz somente leitura. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### freecad

A build da linuxserver.io (`version-26.3`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` com `Tmpfs=/tmp:size=256M` funciona (a pasta `/config` precisa ser um volume de verdade, como na unit). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o processo da GUI do FreeCAD roda com a raiz somente leitura (a imagem não tem `freecadcmd`). A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### frigate

A imagem que o projeto publica (a tag da release fixada no host), com o hardening da tabela. **A GPU é uma opção de instalação** (`gpu`, regra 22): `cpu` (a imagem padrão) ou `nvidia` (`requires` `nvidia-gpu`), que roda a build `-tensorrt` (cerca de 5 GB para baixar) com o dispositivo CDI; depois `ffmpeg.hwaccel_args: preset-nvidia` entra na configuração do Frigate. Medido numa GTX 1050 Ti (2026-12-22) com um arquivo H.264 720p em laço como câmera: o ffmpeg rodou com `-hwaccel cuda` e `scale_cuda` e apareceu no `nvidia-smi` (78 MiB, decodificador 2%), o container saudável. **O detector continuou na CPU** (o modelo OpenVINO da configuração): um detector ONNX na GPU pede um arquivo de modelo seu e não foi medido.

### handbrake

A build da linuxserver.io (`1.12.0`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` com `Tmpfs=/tmp:size=256M` funciona (a pasta `/config` precisa ser um volume de verdade, como na unit). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o `HandBrakeCLI --version` roda (só avisa que o NVENC não carregou, pois nenhuma GPU é passada) e o processo da GUI `ghb` roda com a raiz somente leitura. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada. **O NVENC do próprio HandBrake não funciona neste host** (testado em 2026-12-22, HandBrake 1.12, GTX 1050 Ti, driver 580): com o dispositivo CDI e os mesmos ajustes dos outros desktops Selkies o vídeo da tela era codificado em NVENC e o log dizia `nvenc: version 13.0 is available`, mas o `HandBrakeCLI` não listava nenhum codificador `nvenc_*` e o recusava (`Invalid video encoder (nvenc_h264)`), enquanto CUDA e a API NVENC respondiam para o mesmo usuário. A causa provável (não confirmada) é que a build da imagem pede uma API NVENC mais nova do que o driver 580, o último ramo para Pascal, oferece; uma placa mais nova pode funcionar. Nenhuma opção foi adicionada.

### vscodium

A build da linuxserver.io (`1.143.17232`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` com `Tmpfs=/tmp:size=256M` funciona (a pasta `/config` precisa ser um volume de verdade, como na unit). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o `codium --version` responde `1.143.17232` e o processo do editor roda com a raiz somente leitura. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### rustdesk

A build da linuxserver.io (`1.5.5`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` com `Tmpfs=/tmp:size=256M` funciona (a pasta `/config` precisa ser um volume de verdade, como na unit). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o `rustdesk --version` responde `1.5.5` e o processo do cliente roda com a raiz somente leitura. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### keepassxc

A build da linuxserver.io (`version-2.8.0-r1`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` fica de fora (`mkdir: cannot create directory ‘/etc/xdg/openbox’: Read-only file system`). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o `keepassxc-cli` criou um banco, adicionou uma entrada e a listou, e o processo da GUI roda. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### thunderbird

A build da linuxserver.io (`version-1153.9.0build1-0ubuntu0.24.04.1mt1`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` fica de fora (`mkdir: Read-only file system`). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o processo do Thunderbird roda e criou o perfil (`installs.ini`, pastas de crash e pings) em `/config`. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### inkscape

A build da linuxserver.io (`version-1.4.2-r8`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` fica de fora (`mkdir: cannot create directory ‘/etc/xdg/openbox’: Read-only file system`). **`SecurityLabelType=container_runtime_t` é necessário**: com o rótulo SELinux padrão a página responde 200 mas o Inkscape sai na hora (`Failed to load image .../remove-color.png: Loader process exited early`), porque o carregador de ícones (glycin) roda dentro de `bwrap --dev /dev`, que não monta o `devpts` (a mesma causa do libreoffice). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o Inkscape exportou um SVG para PNG pela linha de comando e o processo da GUI continua de pé. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### kicad

A build da linuxserver.io (`version-10.0.8-r0`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` fica de fora (`mkdir: cannot create directory ‘/etc/xdg/openbox’: Read-only file system`). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o `kicad-cli version` responde `10.0.8` e o processo do KiCad roda. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### blender

A build da linuxserver.io (`5.3.1`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` fica de fora (`mkdir: Read-only file system`). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e o Blender `5.3.1` rodou até o fim um script de renderização em segundo plano (`blender -b`) e o processo da GUI roda. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada. **A GPU é uma opção de instalação** (`gpu`, regra 22) em `blender`, `gimp`, `krita` e `freecad`: `cpu` (o padrão) ou `nvidia`. Medido numa GTX 1050 Ti (driver 580, 2026-12-22): com a opção, o log diz `GPU: NVIDIA GeForce GTX 1050 Ti on /dev/dri/renderD128`, o GLX está na biblioteca da NVIDIA e `Render node 0 encodes H264, H265 on nvenc` (o processo do blender também aparece no `nvidia-smi`, 287 MiB). Foram precisas três coisas: o dispositivo CDI; **`UserNS=keep-id` mapeando o usuário da sessão para o usuário do host**, porque os devices da NVIDIA só respondem a ele e como sub-uid a sessão recebia `Failed to open render device: Permission denied` (`User=0:0` mantém o s6 como root; o uid é `1000` no blender e `911` no gimp, krita e freecad, cujo sistema de arquivos só de leitura impede a imagem de aplicar o `PUID`, então o `abc` fica 911); e `GBM_BACKENDS_PATH=/usr/lib64/gbm` (sem ele, `DRM_IOCTL_MODE_CREATE_DUMB failed`). **`kicad` e `inkscape` não ganham opção**: as imagens são Alpine (musl) e o driver NVIDIA não carrega nelas (`dlopen failed` para a `libnvidia-encode.so.1`), o que o linuxserver.io também documenta. O zero-copy e a fluidez do viewport não foram medidos. **A codificação na GPU vale a pena nos outros desktops (obsidian, libreoffice, vscodium, webtop, rustdesk, joplin, zotero, thunderbird, keepassxc, calibre)?** Medido uma vez na imagem do gimp (mesma base), com um navegador headless conectado, H.264 1280x632 a 60 fps e uma janela repintando a 30 fps: o container usou 43,8% de um núcleo com o codificador por software e 26,1% com a opção (NVENC a 5%). O ganho é cerca de um quinto de núcleo com algo se movendo, menos num documento parado, ao custo do `keep-id`, de outro dono para o volume e de uma GPU presa ao app, então nenhuma opção foi adicionada neles.

### webtop

A build da linuxserver.io (`version-dce0b051 (and its digest)`), um desktop Selkies como o obsidian, o libreoffice e o calibre: s6 como root, a sessão como `abc`, `ShmSize=1g`, HTTP Basic com o secret `PASSWORD`. Medido: só `DropCapability=ALL` falha (`chown: changing ownership of '/app': Operation not permitted`) e as cinco capabilities do obsidian o sobem. `ReadOnly=true` fica de fora (`chmod: changing permissions of '/usr/bin/xdg-open': Read-only file system`). O rótulo SELinux padrão basta (o processo da GUI continua de pé com ele; o 200 da página sozinho não prova nada, como mostram o libreoffice e o inkscape). Exercitado pelo `qh` no host real: 200 à senha e 401 a uma errada, saudável pelo systemd e na tailnet, e a sessão de desktop Ubuntu (Ubuntu 26.04) sobe e responde a página. A transmissão do desktop para um navegador de verdade (o websocket) não foi exercitada.

### docusaurus

O Docusaurus atual (3.10.2), rodado como a página de Docker da versão 1 organiza (o projeto não tem página de Docker para a versão 3): um `Containerfile` sobre o `node:20.20.2-bookworm-slim` fixo roda o `create-docusaurus` (o modelo clássico em JavaScript) e o container roda `npm start -- --host 0.0.0.0`, o servidor de desenvolvimento com recarga a quente. `docs`, `blog`, `src`, `static` e `i18n` vêm do host e são preenchidos com o exemplo na primeira subida, e `docusaurus.config.js` e `sidebars.js` ficam numa pasta `config`, ligada por link, com `/site/node_modules` ligado ao do app, porque a configuração importa o `prism-react-renderer` e falhou com `MODULE_NOT_FOUND` a partir do caminho real `/site/config`. Pastas e não links para `src/`, porque o JSX só é compilado dentro do caminho do projeto (um link falhou com `SyntaxError: Unexpected token '<'`). Roda com `UserNS=keep-id:uid=1000,gid=1000` (o usuário do host é o usuário `node` lá dentro, então a pessoa edita as pastas do site num gerenciador de arquivos comum em vez de `podman unshare`) e `DropCapability=ALL`; `ReadOnly=true` não foi tentado (o servidor de desenvolvimento grava caches no projeto e em `/tmp`). A imagem base não tem curl, então o health check é um `fetch` do `node -e`. Medido: healthy, a página e `/docs/intro` respondem, editar um documento pelo host recompila o site (o Rspack registra `compiled successfully` de novo) e sobrevive a um restart. A edição aparecendo num navegador (a página de desenvolvimento é renderizada no cliente) e o `npm run build` não foram exercitados.

### wikijs

A versão 3 do Wiki.js, uma reescrita (Fastify no Node 26, Drizzle no PostgreSQL), com PostgreSQL 18 numa rede privada. **O PostgreSQL não é escolha, e não é o SQLite que o plano supunha**: a linha 2.x aceitava SQLite, mas a 3.x documenta "Node.js 26+ e PostgreSQL 17+" e declara só o `pg` como driver. Aceitou todas as flags, testado rodando pelo podman e instalado pelo `qh` (o administrador padrão criado no primeiro início, o login dele respondendo `changePassword` com um token de continuação, a senha nova definida e a sessão válida, uma senha errada recusada com 400, uma página criada pela API e achada pela busca, uma imagem enviada como asset (guardada no banco, então a pasta de dados só tem as pastas vazias `cache`, `content` e `repo`), as rotas `/_live` e `/_ready`; e, pelo endereço da tailnet, a prontidão e um login recusado): `ReadOnly=true` com um `/tmp` de 128 MB (2,7 MB usados), `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o `node` da própria imagem; o motor faz o `podman unshare chown` da pasta de dados), 3 processos em repouso. O `podman diff` não mostrou nada gravado na imagem além do `/etc/localtime`, então nenhum tmpfs além do `/tmp` foi preciso. As configurações do banco vêm de `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASS`, `DB_NAME`, `DB_SCHEMA` e `DB_SSL` (o `config.yml` da imagem as interpola), então a senha entra direto como secret, sem wrapper. A rota da sonda é a `/_live`, a que o próprio chart do Helm do projeto usa; qualquer outro caminho desconhecido (`/healthz`, `/api/health`) responde 200 com a página do aplicativo, então uma sonda num deles passaria o que quer que o app fizesse. O `tini` da imagem repassa o sinal de parada e o app morre com ele, saída 15, que o systemd lia como `failed`: `SuccessExitStatus=15` torna a parada limpa. A instância instalada começa com o administrador padrão `admin@example.com` / `12345678`, que o app obriga a trocar no primeiro login.

### outline

Node (Koa) com um front-end em React, PostgreSQL 18 e Redis 8 numa rede privada. Aceitou todas as flags no app, testado rodando pelo podman, com o provedor OIDC Dex no lugar de um real, e instalado pelo `qh`: o login OIDC de ponta a ponta (o redirecionamento ao provedor, o login dele com uma conta estática, a volta ao app, que criou o workspace, fez desse usuário o administrador e caiu na coleção de boas-vindas), depois um documento criado e achado pela busca, e um anexo enviado e gravado em `uploads/` na pasta de dados, tudo com `ReadOnly=true`, um `/tmp` de 128 MB (nada usado: o `podman diff` mostra só `/etc/localtime`), `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1001,gid=1001` (o `nodejs` da própria imagem; o motor faz o `podman unshare chown` da pasta de dados), 6 processos em repouso. O app migra o próprio banco no início. **Ele não pode ser usado sem um login externo, e isso decidiu como foi testado.** Numa instalação nova o provedor de e-mail nem aparece (`providers: []`, e `auth.email` responde 404): só um login por um provedor consegue criar o primeiro workspace. Então o login é OIDC, definido no `.env` (`OIDC_CLIENT_ID` e os três endereços), com o segredo do cliente como secret manual, `outline-oidc-client-secret`: a instalação o pede e aceita um valor provisório (`later`) de quem ainda não tem provedor, a ser trocado com `qh outline --secret outline-oidc-client-secret --apply`. As escritas feitas com o cookie de sessão precisam do valor do cookie `csrfToken` num cabeçalho `x-csrf-token` (sem ele, `csrf_error`, 403), o que um script tem de fazer e o navegador faz sozinho. A imagem tem shell mas não `curl`, e o entrypoint só dá `exec`, então o `Entrypoint=/bin/sh` refaz o comando com o `DATABASE_URL` montado a partir do secret da senha, como o AFFiNE faz. A sonda é o `/_health` pelo `node` na forma `CMD`, escrita sem aspas (o script não tem espaços; com aspas o Quadlet as mantém como parte do argumento e a checagem passa o que quer que o app faça), e rodada contra uma porta errada ela falha com saída 1. A licença é a Business Source License 1.1. O PostgreSQL e o Redis seguem as majors do compose do Docmost (18 e 8): o compose do próprio Outline é de desenvolvimento e não fixa versões.

### firefly-iii

PHP (Laravel) sobre nginx e PHP-FPM sob o s6-overlay (a base da serversideup), rodando como `www-data` (33), com MariaDB e um container de cron numa rede privada, como o compose do projeto. **Pela regra de que o padrão é como o projeto distribui, o banco é o MariaDB** (`mariadb:lts`, aqui o `11.8` que o repositório já usa), e **o SQLite é uma opção de instalação**: o app aceita `DB_CONNECTION=sqlite`, que guarda um arquivo só, `database.sqlite`, em `storage/database`, e tira um container. Os dois foram testados do mesmo jeito, rodando pelo podman e o do MariaDB instalado pelo `qh`: o primeiro cadastro, um token de acesso pessoal, uma conta, uma transação (o saldo 100,00 − 12,34 = 87,66), a busca achando-a e a rota do cron; no endereço da tailnet os formulários e links saem no nome https, os cookies de sessão são emitidos e um login errado volta ao login com 0 usuários criados. `ReadOnly=true` com `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=33,gid=33` (o da própria imagem; o motor faz o `podman unshare chown` das pastas de envio e de banco) pede tmpfs para o que o app grava a cada início, achado com o `podman diff`: `/tmp`, `/run` (o s6 e o `nginx.pid`, com `U=true` para ser do usuário), `/etc/nginx` (a configuração que o entrypoint gera), `/var/cache/nginx`, `/var/log/nginx`, `bootstrap/cache` e `storage`, os seis últimos com `tmpcopyup` para manter os arquivos da própria imagem. As pastas de envio e de banco são volumes montados dentro do tmpfs de `storage`, o que o Podman aceita. As chaves OAuth são gravadas em `storage` no início e o app as restaura do banco depois de uma recriação, então nada se perde. O sinal de parada da imagem é `SIGQUIT`, que faz o `podman stop` esperar o prazo inteiro e o matar (30 s, 137); o `SIGINT` do compose para em 4 s mas com saída 111, que o systemd lê como `failed`; o `StopSignal=SIGTERM` para em 3,6 s com saída 0. O `.env` recebe `APP_KEY` e `STATIC_CRON_TOKEN` como secrets, ambos de exatamente 32 caracteres (`rand-alnum 32`: uma chave de 29 fez toda página responder 500, `Unsupported cipher or incorrect key length`). O primeiro token de acesso pessoal pede um cliente do Passport que o app não cria (`Personal access client not found`); o `php artisan passport:client --personal` o cria. A sonda é o `/health`. O container de cron roda o `crond` do busybox (o compose instala o `tzdata` a cada início; o fuso do host já está definido para todo container, então esse passo foi tirado) somente leitura, com `/etc/crontabs` em tmpfs e duas capabilities, `SETGID` e `SETUID`: sem elas toda tarefa falha com `crond: can't set groups: Operation not permitted`. Foi testado disparando contra o app (um agendamento `* * * * *`, o log do app mostrando a chamada e a resposta), e a unit mantém o `0 3 * * *` do projeto. Ele sai com 143 na parada, então `SuccessExitStatus=143`. 19 processos em repouso.

### ghostfolio

NestJS com um front-end em Angular, PostgreSQL 15 e Redis 8 (com senha) numa rede privada, como o compose do projeto, que também o roda com `cap_drop: ALL`, `no-new-privileges` e `init: true`. **O PostgreSQL não é escolha**: o `prisma/schema.prisma` fixa `provider = "postgresql"`, e o Redis faz parte da pilha. A imagem roda como `node` (1000) e aceitou todas as flags no app sem mudança, testado rodando pelo podman e instalado pelo `qh`: o cadastro que devolve o token de segurança e faz do primeiro usuário `ADMIN`, o login com esse token, uma API recusada sem ele (401) e com um token errado (403), a conta padrão, uma atividade manual (10 cotas a 25, o investimento contado como 250) e o portfólio a listando; no endereço da tailnet a rota de saúde e as configurações de cadastro respondem, e o Redis recusa uma conexão sem senha (`NOAUTH`). `ReadOnly=true` com um `/tmp` de 128 MB (2,6 MB usados), `DropCapability=ALL`, `NoNewPrivileges` e `User=1000:1000` (o da própria imagem; o app não tem volume gravável, tudo está no banco), 5 processos em repouso. O comando da imagem roda o `prisma migrate deploy`, o seed e depois o servidor, e o endereço de conexão precisa da senha: com shell na imagem, o `Entrypoint=/bin/sh` monta o `DATABASE_URL` a partir do secret da senha e dá `exec` no script original, como o AFFiNE faz. O Redis recebe a senha do mesmo jeito (`--requirepass "$REDIS_PASSWORD"` vindo de um secret), e a sonda dele a passa por `REDISCLI_AUTH`, para não ficar na linha de comando. A API desta versão mudou em relação às docs antigas do projeto: as atividades são `/api/v1/activities` (não `/order`), uma conta nova nasce no cadastro, e o `POST /api/v1/account` pede um `platformId`. A parada leva 2 s com saída 0 com ou sem `init`, então o `RunInit=true` só segue o compose. O PostgreSQL fica na major que o compose valida (15, `15.20-alpine`), e não na mais nova.

Conferido de novo no `docker/docker-compose.yml` da `3.104.0`: os mesmos três containers (o app, `postgres:15-alpine`, `redis:8-alpine`), com as mesmas capabilities removidas; nenhuma peça dele é opcional, então não há opção de instalação.

### libretranslate

Python (Flask sob gunicorn) com os modelos do Argos Translate. A imagem já roda com usuário próprio (`libretranslate`, uid 1032, gid 65534) e não tem `curl`. Aceitou todas as flags, testado rodando pelo podman e instalado pelo `qh`: os modelos baixados no primeiro início (inglês, português e espanhol, 693 MB: os pacotes têm de 71 a 302 MB cada), traduções de inglês para português, de português para inglês e de espanhol para português, a detecção de idioma, a origem `auto`, a página web, e um reinício pronto em 4 s com os modelos no volume: `ReadOnly=true` com um `/tmp` de 64 MB (a marca de partida e o espaço de trabalho dos workers, 4 KB usados), `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1032,gid=65534` (o motor faz o `podman unshare chown` dos volumes), 10 processos em repouso. Dois lugares gravpáveis são precisos além do `/tmp`: a pasta pessoal inteira do usuário (`/home/libretranslate`, onde os modelos vão sob `.local` e onde o app também cria `.config`: montar só o `.local` falha com `Read-only file system: '/home/libretranslate/.config'`) e `/app/db` (os arquivos de métricas do Prometheus e o banco de chaves de API). **O padrão é como o projeto distribui, que é carregar todos os idiomas** (uns cinquenta, cerca de 10 GB), e carregar só alguns é uma opção de instalação (`LT_LOAD_ONLY`); o conjunto completo não foi baixado aqui por falta de espaço, só o mecanismo testado com três. A sonda é o próprio `scripts/healthcheck.py` do projeto na forma `CMD`: ele passa enquanto o `/tmp/booting.flag` existe, então o container aparece saudável durante o download dos modelos, e falha com saída 1 quando o servidor não responde (rodado contra uma porta errada). O entrypoint é um script `bash` que termina no gunicorn, e como PID 1 ele ignora o `SIGTERM`: o `podman stop` esperou o prazo inteiro e o matou (30 s, 137, duas vezes). O `RunInit=true` o faz parar em 0,4 s, pelo sinal (saída 143), que o systemd lê como `failed`: `SuccessExitStatus=143` torna a parada limpa.

### nocodb

Um servidor Node (um bundle de 63 MB) com o front-end em Vue, sob o `dumb-init`. **Pela regra de que o padrão é como o projeto distribui**, e já que o README dele mostra "Docker with SQLite" primeiro, o padrão é **SQLite num container só**, com dois modos de instalação para o resto do que o projeto traz: **PostgreSQL** (o segundo jeito do README) e **PostgreSQL, Redis e um worker** (o compose de produção do auto-upstall dele, que também roda Traefik e MinIO, deixados de fora). Os três foram testados rodando pelo podman, com o mesmo fluxo: o primeiro cadastro (um usuário `super`), uma base, uma tabela com duas colunas, dois registros, um filtro (`Age > 29`), 401 sem token; no modo PostgreSQL o app criou 195 tabelas, e no de produção o Redis guardou 111 chaves. O padrão também foi instalado pelo `qh` e exercitado pelo endereço da tailnet (a saúde, a interface, uma API recusando sem token e um login errado respondendo 400, sem conta criada). `ReadOnly=true` com um `/tmp` de 128 MB (nada usado), `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000`: o `podman diff` mostrou que a imagem só grava em `/usr/app/data`, o volume, então nada mais precisou de tmpfs; o usuário da própria imagem é root (que no podman rootless é o usuário do host), e como 1000 ela roda igual (o motor faz o `podman unshare chown` da pasta de dados). 7 processos em repouso, e os dados sobrevivem aos reinícios (`noco.db`, 4,4 MB). Ele sai com 143 na parada, pelo sinal: `SuccessExitStatus=143`. A sonda é o `/api/v1/health`. **O endereço de conexão precisa da senha**, e a imagem tem shell, então nos modos PostgreSQL um drop-in define o `Exec=` para montar o `NC_DB` a partir do secret da senha (`pg://db:5432?u=nocodb&p=$NC_DB_PASSWORD&d=nocodb`) e dar `exec` no script de início da imagem, o que mantém a entrada `dumb-init` dela. O worker é a mesma imagem com `NC_WORKER_CONTAINER=true` e também responde `/api/v1/health`. **O worker tem de subir depois do app**: subindo juntos, os dois tentaram criar as mesmas tabelas e o worker morreu num insert em `nc_plugins_v2` (saída 1); o compose do projeto o sobe só quando o app está saudável, e aqui o `Requires=`/`After=` no app (que espera o `Notify=healthy`) faz o mesmo. Isso criou uma dependência que o motor não tratava: ele faz a unit principal exigir (`Require`) toda unit que uma opção liga, e o worker exige o app, então os dois esperariam um pelo outro. O motor agora põe uma unit que exige o app em `Wants=` dele (o jeito como o cron do nextcloud é ligado), conferido com o gerador do Quadlet e o `systemd-analyze verify` na instalação de produção: nenhum ciclo de ordem. O app e o worker dividem uma pasta de dados, então os dois a montam com `:z`, como a regra 16 pede. As variáveis são as que o compose do projeto usa (`NC_SITE_URL`, `NC_REDIS_URL`, `NC_DISABLE_MUX`, `NC_WORKER_CONTAINER`, `NC_AUTH_JWT_SECRET`, aqui um secret para os tokens sobreviverem a uma recriação); o bundle é ofuscado, então nenhum outro nome pôde ser confirmado no código e nenhum foi definido. O PostgreSQL (17, `17.11-alpine`) e o Redis (7, `7.4-alpine`) ficam nas majors que esse compose valida.

### penpot

A ferramenta de design, como uma pilha de oito units que **segue o compose do próprio projeto** (`docker/images/docker-compose.yaml`, lido na versão que ele entrega): o front end (`penpot`, o nginx e o app web), o back end (uma JVM), o exportador (Node com um Chromium sem tela que gera PNG, SVG e PDF), o console de administração, o servidor MCP, o PostgreSQL 15, o Valkey 8.1 e o Mailpit. Nada foi acrescentado nem deixado de fora; as diferenças são pequenas e deliberadas: as estatísticas de uso estão desligadas (o compose as liga), o `disable-secure-session-cookies` saiu porque a tailnet dá HTTPS, e o PostgreSQL é a imagem `alpine`, como nos outros apps daqui. Os nomes são do projeto: o nginx do front end alcança `penpot-backend`, `penpot-exporter`, `penpot-admin-console` e `penpot-mcp` por esses nomes, então os containers os carregam. A pilha inteira foi testada rodando com podman antes de qualquer unit ser escrita: cadastro (em dois passos, `prepare-register-profile` e depois `register-profile`), login, um arquivo, um PNG enviado que o back end gravou na pasta de assets e o front end serviu em seguida (`/assets/by-id/...`, 200 e os mesmos bytes), uma prancheta vermelha adicionada com `update-file` e **exportada em PNG pelo exportador (200 x 100, o tamanho desenhado)**, o console de administração e o servidor MCP respondendo pelo front end (`/admin/`, `/mcp/stream`). Tudo rodou com `DropCapability=ALL`, `NoNewPrivileges` e `ReadOnly=true`, sem capability nenhuma: o Chromium sobe sem o sandbox próprio, do jeito que o Playwright o lança, e o PostgreSQL inicializa um banco novo como `User=70` sem capability. **O que cada imagem escreve** (`podman diff`): o entrypoint do front end reescreve `/etc/nginx` e `/var/www/app/js/config.js` e **lê os modelos dele em `/tmp`**, então essas três pastas são tmpfs com `tmpcopyup` (um `/tmp` vazio esconderia os modelos e o container não subiria); `/var/www/app/js` é o app web inteiro, 118 MB, então o tmpfs dele é de 160 MB e é copiado para a memória a cada início (8 MB falhou com `tmpcopyup: failed to copy`), o preço do `ReadOnly=true` para um arquivo só que é reescrito; o back end precisa de `/tmp` com `exec` (a JVM descompacta uma biblioteca nativa ali); o exportador precisa de `/tmp` e das três pastas da home dele (`.cache`, `.config`, `.local`) para o Chromium; o console de administração e o servidor MCP não escrevem nada; o Valkey só precisa de `/data` como tmpfs, porque é cache e barramento de mensagens e não guarda nada em disco (e a imagem tem de rodar como `User=999`, já que como root ela baixa os privilégios com `setpriv`, que exige `SETUID`); o Mailpit guarda as mensagens em `/tmp`. A pasta de assets é compartilhada pelo front end e pelo back end, então os dois a montam com `:z` (regra 16). **As paradas**: o back end sai com 143 (`SuccessExitStatus=143`); o console de administração é um processo Node como PID 1 que ignora o SIGTERM e foi morto após o tempo limite (137), então tem `RunInit=true` e passa a sair com 143 na hora (`SuccessExitStatus=143`); o PostgreSQL para com SIGINT, como diz o compose. **As sondas**: o back end e o exportador têm `curl` e respondem em `/readyz`; o front end só tem `bash`, então abre uma conexão TCP na porta dele com `/dev/tcp`; o console de administração e o servidor MCP não têm shell, então a sonda é um `node -e` escrito sem aspas (o endereço é o `process.argv[2]`); no servidor MCP é um `fetch`, mas **no console de administração o `fetch` falha com `ENOTFOUND` até para `127.0.0.1`** (o app o substitui), então ali a sonda usa `http.get` em `/admin-console/`, o caminho em que ele tem de ser servido. **O console de administração recusa o arquivo de variáveis do app**: `PENPOT_ADMIN_CONSOLE_URI` (que o front end precisa, e que o compose dá só a ele e ao back end) o faz sair com `Admin Console must be served under "/admin-console/"`, então ele tem o próprio arquivo, com cópia própria do `PENPOT_PUBLIC_URI`; a do Mailpit é o próprio comando `readyz` dele. Uns 1,7 GB de memória em uso no back end e 1 GB no exportador, 59 processos cada em repouso, e por isso esses dois têm `PidsLimit=512`. **Por que não há opções de instalação**: o projeto entrega uma variante só, e as peças dela são todas necessárias, menos o Mailpit, que apenas captura o e-mail que o app envia e é para onde o compose aponta o SMTP; ele fica porque sem ele a recuperação de senha não vai a lugar nenhum, e um servidor SMTP de verdade está a uma variável de distância.

**Opções de instalação.** O compose do projeto não tem profiles, então as oito peças são o padrão; duas delas são opcionais pelo que fazem, e a instalação oferece deixá-las de fora. `mail` (`mailpit` por padrão, ou `smtp`): sem o Mailpit o back end não tem para onde enviar até as variáveis `PENPOT_SMTP_*` do `.env` dele apontarem para um servidor de verdade (o back end deixou de esperar o Mailpit subir). `admin` (`with` por padrão, ou `without`): o entrypoint do front end acrescenta a rota do console de administração ao nginx, a menos que `PENPOT_FLAGS` tenha `disable-admin-console`, e **o nginx se recusa a subir se o host dessa rota não existir** (`host not found in upstream "penpot-admin-console"`, achado quando a primeira instalação enxuta deixou o front end falhando), então deixar o container de fora liga a flag, o que as linhas do `.env` da opção fazem (`PENPOT_FLAGS` saiu do `.env` base para os dois arquivos `admin-*`). Medido pelo `qh` com os dois de fora: os seis containers restantes saudáveis, o front end respondendo 200 e a API do back end por ele; o servidor MCP fica, porque a flag `enable-mcp` e a rota dele são como o compose do projeto o roda. Como nas outras opções, o `.env` é mantido quando o serviço é removido, então trocar `admin` numa máquina que teve o outro pede editar `PENPOT_FLAGS` à mão.

### librechat

Uma interface de chat na frente de vários provedores de IA, como uma pilha de seis units que **segue o compose do projeto** (`docker-compose.yml`, lido na versão que ele entrega): o app (Node), o MongoDB 8.0, o Meilisearch, um PostgreSQL com pgvector, a RAG API (a imagem `-dev-lite`, que gera embeddings por um provedor em vez de nesta máquina) e o novo painel de administração (Bun). Uma diferença, imposta pela regra 9: **o compose roda `librechat-dev:latest`, `librechat-admin-panel:latest` e `librechat-rag-api-dev-lite:latest`, que flutuam**, então as units fixam a imagem de release (`ghcr.io/librechat-ai/librechat:v0.8.9`, a mesma que o repositório `librechat` do registry publica) e as tags das outras duas (`1.1.0` e `v0.9.1`). O projeto mudou para a organização `LibreChat-AI` (o endereço antigo redireciona), e o `releases/latest` dele redireciona para a lista em vez de para uma tag, então a última versão sai das tags do pacote. Fora das escolhas do compose: o banco e o usuário do banco de vetores são `librechat`, não `mydatabase`/`myuser`, e as senhas e chaves são secrets em vez de valores do `.env`. A pilha inteira foi testada rodando com podman: cadastro (a primeira conta é `ADMIN`), login, a lista de conversas, a chave da busca (`/api/search/enable` verdadeiro, o Meilisearch indexando as coleções), um envio que o app mandou para a RAG API (o `POST /text` respondeu 200) e voltou como arquivo processado, e a API de administração (`/api/admin/verify` e `/users` respondendo para a administradora; o painel entra por `admin/login/local`). O embedding não foi exercitado: precisa de uma chave de provedor, e **a RAG API se recusa a subir sem chave nenhuma** (`openai.OpenAIError: Missing credentials`), então as variáveis dela vêm com `RAG_OPENAI_API_KEY=user_provided`, o valor de partida que o `.env` do projeto lhe dá, que a faz subir sem conseguir gerar embeddings. **Todos os containers rodam com `DropCapability=ALL`, `NoNewPrivileges` e `ReadOnly=true`, sem capability nenhuma**, o MongoDB, o PostgreSQL e o Meilisearch como usuários não-root nas próprias pastas. **O que cada imagem escreve** (`podman diff`): o app só os volumes que o compose monta (images, uploads, logs, skill, data) mais `~/.npm/_logs` (um tmpfs); a RAG API gravava bytecode Python (`PYTHONDONTWRITEBYTECODE=1` nas variáveis dela) e precisa que `./uploads` exista e seja gravável, então é um tmpfs de 512 MB (sem ele o container morria com `Read-only file system: './uploads/'`), e roda como `UserNS=keep-id:uid=1000,gid=1000` embora a imagem seja root; o painel de administração não escreve nada; o MongoDB um socket em `/tmp`; o PostgreSQL o socket dele em `/run/postgresql`. **Uma mensagem no log não é uma falha**: o app diz `Config file YAML format is invalid: ENOENT ... librechat.yaml` (o arquivo é opcional e o compose não monta um). **`SCHEDULES_SINGLE_PROCESS=true` é necessário**: sem ele o agendador diz que não consegue provar que é a única réplica e as rotas de escrita dele ficam indisponíveis até um reinício; as variáveis o definem. **As paradas**: o painel e o Meilisearch saem com 143 (`SuccessExitStatus=143`); os outros saem com 0. **As sondas**: o app e o painel têm `wget`; o Meilisearch tem `curl`; a RAG API só tem Python (`urllib`); o MongoDB tem o `mongosh` (o ping dele); o PostgreSQL o `pg_isready`. **O app rejeita um cliente sem User-Agent de navegador** (`middleware/uaParser.js`, "Illegal request"), por isso o `curl` contra a API dele precisa de um. Uns 640 MB no app, 480 MB no MongoDB (114 processos, por isso `PidsLimit=512`). Os secrets que não podem mudar depois do primeiro início são `librechat-creds-key` e `librechat-creds-iv` (cifram as chaves que as pessoas salvam no chat) e o par do JWT. **A única opção de instalação é o MongoDB** (regra 22): o 8.0 é o do compose e o padrão; o 4.4 (`mongo:4.4.30`, unit `librechat-mongodb44`, o mesmo alias de rede, pasta de dados própria) é para CPU sem AVX, que o MongoDB 5 em diante recusa. Uma instalação anterior à opção é lida das units no host como 8.0 (conferido num update em seco). Medido pelo systemd no 4.4: cadastro e login pela API, e login de novo depois de reiniciar o banco; zero capabilities, somente leitura. O app registra dois erros `Index build failed ... already exists with different options` no 4.4 (dois índices que compartilham a chave e diferem no filtro parcial, o que o MongoDB 4.4 recusa e as versões novas aceitam): login e lista de conversas não são afetados, mas a busca nessas coleções pode ser. Os dados do 8.0 e do 4.4 não são intercambiáveis, então a escolha fica fixa depois da primeira instalação. **Nenhuma opção desliga as outras peças**: o compose do projeto não tem como rodar sem o Meilisearch, o banco vetorial ou a RAG API, então elas ficam.

### invoiceninja

Quatro units que **seguem o compose do próprio projeto** (`dockerfiles/debian/docker-compose.yml`, lido na versão que ele entrega, sendo a imagem Debian a que o projeto documenta): o app (`invoiceninja-debian`: PHP-FPM, dois workers de fila e o agendador sob o supervisord), o **nginx** na frente (o compose usa `nginx:alpine` com o vhost do projeto; aqui `1.30.8-alpine-slim`, o que o nextcloud usa, com o vhost como o `default.conf` do app, escutando na 8080 para não precisar de capability), o MySQL 8 (`8.4.13`; o compose diz `mysql:8`) e o Redis. Não há opção de instalação: o projeto entrega uma variante só, e o MySQL é o único banco dele. As diferenças do `.env` do projeto: `APP_DEBUG=false` (o arquivo dele o liga, e ligado uma página de erro mostra código e variáveis) e as senhas e a chave são secrets; `TRUSTED_PROXIES=*` e o sistema de arquivos `debian_docker` ficam. Testado rodando com podman e depois pelo `qh` e pelo endereço da tailnet: o primeiro início migra o banco e cria a primeira conta a partir de `IN_USER_EMAIL` e `IN_PASSWORD`; o login pela API (`/api/v1/login`, que exige o cabeçalho `X-Requested-With: XMLHttpRequest`) devolve um token; criaram-se um cliente e uma fatura e **o PDF da fatura (feito pelo Chrome sem tela da imagem, como `www-data`) saiu como um PDF válido de uma página**; o `/health` responde pelo nginx; a partida a frio da pilha inteira leva uns 45 s. **O app começa como root** (o `init.sh` dele faz chown dos volumes e roda o `artisan` por `runuser`), então aceitou `DropCapability=ALL` com seis de volta, cada uma achada tirando-a de um conjunto que funcionava: `DAC_OVERRIDE` (sem ela o init não consegue trocar o `public/` e o container morre: `rm: cannot remove '/var/www/html/public/.htaccess': Permission denied`), `CHOWN` (morre do mesmo jeito no `chown`), `SETUID` e `SETGID` (`runuser`), `FOWNER` (sem ela o container sobe mas o init registra `chmod: changing permissions ... Operation not permitted` para cada arquivo de `public/`) e `KILL` (o supervisord para os filhos dele, que rodam como `www-data`: a parada leva 11 s e termina em SIGKILL, saída 137, contra 2 s e saída 0 com ela). **`ReadOnly=true` custa uma cópia na memória**: a imagem carrega o front end inteiro em `/tmp/public` (374 MB) e o init o copia para o volume `public/` e depois o apaga, então `/tmp` é um tmpfs com `tmpcopyup` (512 MB, liberado quando o init remove a cópia); `bootstrap/cache` (a configuração compilada do Laravel) e `/var/www/.config` (o perfil do Chrome e do PsySH) são tmpfs com modo 1777 porque o `www-data` escreve ali, e `/run` guarda o arquivo de pid do supervisord. `public/` e `storage/` são compartilhados com o nginx (somente leitura lá), então os dois os montam com `:z` (regra 16). O nginx roda como `User=101` com `/var/cache/nginx` e `/run` como tmpfs; ele **resolve `invoiceninja-app` quando sobe e sai se o nome não existe**, o que a ordem (`Requires=`/`After=` o app saudável) resolve, e um reinício do app o reinicia. **As sondas**: a do app é a do próprio projeto (`cgi-fcgi` contra o FPM na 9000, `/health`, com `grep -q healthy`, que evita aspas do JSON na unit); a do MySQL é `mysqladmin ping` com as senhas secretas lidas do ambiente dele (`$$` por causa do systemd); a do Redis `ping`; a do nginx `wget` em `/health`, que passa até o app. Uns 660 MB em uso no app e 560 MB no MySQL; `PidsLimit=512` no app (supervisord, filhos do FPM, workers e o Chrome).

**Sem opção de instalação** (regra 22), conferido no compose do repositório `dockerfiles` do projeto (`debian/docker-compose.yml`): os mesmos quatro containers (o app na `invoiceninja-debian`, o nginx, o MySQL 8 e o Redis), com o MySQL como banco que ele sobe, então o MySQL é o padrão e a única variante aqui. O Redis faz parte da pilha (cache, fila e sessões estão nele no `.env` do app), e o compose não traz peça que se possa deixar de fora.

### kimai

Duas units que **seguem a documentação do projeto** (`docker.html` e `docker-compose.html` no kimai.org, lidas na 2.74.0): o app (`kimai/kimai2`, Apache e PHP num container só, a imagem que o projeto chama de `stable`, aqui fixada pela release) e o MySQL. O compose usa `mysql:8.3`; a unit roda a `8.4.13`, o LTS da mesma linha, com `serverVersion=8.4.0` no endereço de conexão (o próprio quick start do projeto usa o MySQL mais recente), e o Kimai não suporta banco que não seja MySQL/MariaDB, então não há opção de banco. **A opção de instalação é a imagem**: a do próprio projeto é o padrão, e a build da linuxserver.io (`image=linuxserver`, com a forma de tag própria `{version}`) pode ser escolhida na instalação personalizada; a escolha é mantida, já que a imagem da linuxserver guarda os arquivos em `/config` e num layout diferente. Testado rodando com podman, com as duas imagens e depois pelo `qh` e pelo endereço da tailnet: o primeiro início instala o banco e cria a administradora a partir de `ADMINMAIL` e `ADMINPASS`; o login pela web (formulário com o token CSRF) cai no assistente do primeiro acesso, o painel e `/api/version` respondem, um segundo usuário feito com `bin/console kimai:user:create` entra, e pela tailnet os redirecionamentos saem com `https` (`TRUSTED_PROXIES=REMOTE_ADDR` confia no proxy que está na frente) e um pedido para outro nome de host é recusado com 400 (`TRUSTED_HOSTS` é uma expressão regular, por isso o endereço da LAN precisa ser acrescentado nela). **A imagem oficial começa como root** e baixa o Apache para `www-data`, então aceitou `DropCapability=ALL` com cinco de volta, cada uma achada tirando-a de um conjunto que funcionava: `SETUID` e `SETGID` (`AH02162: setuid: unable to change to uid: 33`: o container fica `Up` e não responde nada), `CHOWN` (`chown: changing ownership of '/opt/kimai/var/cache/...': Operation not permitted`), `DAC_OVERRIDE` (`cp: cannot create regular file '/opt/kimai/config/packages/monolog.yaml': Permission denied` e `/opt/kimai/var/installed: Permission denied`) e `FOWNER` (`sed: preserving permissions for '/usr/local/etc/php/sed...': Operation not permitted`); `KILL` não é necessária (o Apache para em 1 s, saída 0) e a `NET_BIND_SERVICE` também não (ele escuta na 8001). **`ReadOnly=true` precisa de tmpfs para o que o entrypoint reescreve** (`podman diff`): `/usr/local/etc/php` (ele faz `sed -i` do `memory_limit` no `php.ini`), `/opt/kimai/config/packages` (ele copia o `monolog.yaml` para lá) e `/opt/kimai/vendor/symfony/cache/Adapter` (um arquivo que ele corrige), todos com `tmpcopyup`, mais `/run` para o pid do Apache e `var/cache` e `var/log` (a imagem declara `/opt/kimai/var` como volume, então sem esses dois o cache e os logs iriam para um volume anônimo); `var/data` e `var/plugins` são os volumes de verdade. Um tmpfs em `/var/log/apache2` é um erro: o Apache então não consegue abrir o log de erros dele (a imagem o liga ao stderr por um link). **A imagem da linuxserver** (a opção) precisa do que toda imagem s6 precisa e de mais uma coisa: root, `ReadOnly=false`, as capabilities acima mais `KILL`, e **`Sysctl=net.ipv4.ip_unprivileged_port_start=0`** porque ela escuta na porta 80 (o drop-in da opção zera `PublishPort`, os rótulos, os volumes e os mounts com uma atribuição vazia, o que o Quadlet aceita, e monta `/config` no lugar); o `FOWNER` dela foi achado do mesmo jeito (`chmod: changing permissions of '/config/nginx': Operation not permitted`), e foi testada rodando com uma segunda administradora feita por `console kimai:user:create` (aquela imagem não lê `ADMINMAIL`/`ADMINPASS`). O endereço de conexão precisa da senha, então a unit roda o `/entrypoint.sh` da imagem (`/init` na build da linuxserver) depois de exportar `DATABASE_URL` a partir do secret da senha. Sondas: `curl` em `/en/login` (as duas imagens o têm); a do MySQL é `mysqladmin ping` com as senhas secretas lidas do ambiente dele. Uns 120 MB no app, 520 MB no MySQL.

### ollama

Uma unit, a imagem que o projeto publica (`ollama/ollama`, sendo o jeito simples em CPU o que ele documenta primeiro, então **o padrão é CPU** e **`gpu=nvidia` é a opção de instalação**; a imagem ROCm (AMD) não é oferecida porque não deu para testá-la aqui). `ReadOnly=true`, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000`: a imagem é root e guarda tudo em `$HOME/.ollama`, que o `HOME=/data` (nas variáveis dela) aponta para a pasta de dados, então o `podman diff` mostrou só `/data` escrito e nenhum tmpfs além do `/tmp` foi necessário. Testado rodando com podman e depois pelo `qh`: um modelo foi baixado (`qwen2.5:0.5b`), respondeu o `/api/chat` e o `/v1/models` compatível com a OpenAI, e foi apagado depois. **A GPU exige que o container seja root**: os arquivos de dispositivo da NVIDIA são `root:video 0660` com uma ACL para o usuário da sessão, que só o root do container (o mesmo usuário do host) tem, então como uid 1000 a inicialização do CUDA falha com `no CUDA-capable device is detected` (e o `nvidia-smi` com `Insufficient Permissions`) enquanto o container parece saudável e responde calado na CPU. O drop-in da opção define `UserNS=` (vazio: tira o `keep-id` da unit base, e o root do container volta a ser o usuário do host), `User=0:0` e `AddDevice=nvidia.com/gpu=all` (CDI, como o comfyui faz): com ele, uma GTX 1050 Ti (compute 6.1) carregou o modelo de 0,5B 100% na GPU, 10 tokens em 0,1 s contra 8 em 0,3 s na CPU, ainda com `DropCapability=ALL` e a raiz somente leitura. **Medido de novo em 2026-12-22 com a 0.40.25, e a primeira versão da opção estava errada**: com `User=0:0` mas o `UserNS=keep-id` ainda valendo, o root do container é um sub-uid (os dispositivos aparecem como `65534`), então o CUDA falha do mesmo jeito (`Failed to initialize NVML: Insufficient Permissions`, `inference compute id=cpu`, o `ollama ps` diz `100% CPU`, 41,6 tokens/s) e nada no health check percebe. Com o user namespace limpo: `library=CUDA compute=6.1`, `100% GPU`, 116,8 tokens/s no `qwen2.5:0.5b` (2,8× a CPU), VRAM 538 → 1052 MiB (`llama-server` 512 MiB) e 593 MB de RAM; instalado pelo `qh` com `--option gpu=nvidia` deu o mesmo. Isso também ensinou ao engine que o drop-in de uma opção pode mudar o usuário: o volume recebe `chown` para o usuário que a opção define (aqui root, então nenhum), e a pasta de dados de uma primeira tentativa, que o engine tinha feito para 1000, teve de ser devolvida ao root à mão. **A sonda**: a imagem não tem `curl`, então é o `ollama list`, que pergunta ao servidor. Para em menos de um segundo, saída 0. Uns 1,4 GB em uso com um modelo carregado. **Ele colide com o Ollama embutido do Open WebUI** (`openwebui-ollama`, que também se chama `ollama` na rede e na tailnet): este mapeia a porta 11435 do host para os dois não brigarem pela porta, mas só um deles pode rodar por vez com o nome `ollama`.

### romm

Duas units que **seguem o compose do projeto** (`examples/docker-compose.example.yml`, lido na 5.4.1): o app (`rommapp/romm`) e o MariaDB (`11.8.9`; o compose diz `latest`). O Redis não é uma unit: a imagem roda um Valkey próprio por dentro (`REDIS_HOST` sem valor), com `/redis-data` como volume, como o compose faz. O banco do compose é o MariaDB, então esse é o padrão e não há opções de instalação. Testado rodando com podman e depois pelo `qh`: o primeiro usuário se faz por `POST /api/users` (a API quer um corpo JSON e o cookie CSRF `romm_csrftoken` repetido no cabeçalho `x-csrftoken`, e o cookie muda depois do login), o login funciona, uma varredura (`POST /api/tasks/scan`) achou as ROMs da biblioteca, e uma ROM baixou de volta byte a byte. **Roda sem capability e sem root**: tudo o que a imagem sobe (nginx, gunicorn, os workers `rq`, o Valkey) rodou como usuário sem privilégios, então `DropCapability=ALL`, `NoNewPrivileges` e `ReadOnly=true` foi tudo o que precisou, com `/tmp` e `/etc/nginx/conf.d` como tmpfs (o entrypoint escreve o site do nginx a partir de um modelo ali; o `podman diff` não mostrou mais nada). **O tmpfs do `conf.d` tem de ser gravável por esse usuário**: com `tmpfs-mode=0755` (o do root) o entrypoint não consegue escrever o arquivo, o nginx cai no site da própria imagem e falha com `bind() to 0.0.0.0:80 failed (13: Permission denied)`; o modo padrão `1777` está certo. **`UserNS=keep-id` é o que deixa a biblioteca legível e gravável**: a pasta de jogos é da pessoa, com o uid dela, e dentro do espaço de usuários padrão o uid 1000 do container não é o do host; com `keep-id` o container roda como o usuário do host, então a varredura lê, os envios gravam, e as pastas de dados não precisam de `chown` (a unit não tem `User=`, então o engine não faz nenhum). A biblioteca é `${ROMM_LIBRARY_DIR}` com `:z` (ela pode ser compartilhada também com apps no estilo do ROMarr), e tem de conter uma pasta `roms` com uma pasta por plataforma. Os secrets são a chave de sessão (`ROMM_AUTH_SECRET_KEY`) e a senha do banco, lidas do ambiente (a imagem também lê variáveis `*_FILE`). Os provedores de metadados (ScreenScraper, RetroAchievements, SteamGridDB, IGDB) precisam de chaves da própria pessoa e estão comentados nas variáveis; o Hasheous, que não precisa de nenhuma, está ligado como no compose. **Para em uns 10 s** (saída 0). Uns 670 MB em uso no app e 140 MB no MariaDB.

### seafile

Três units que **seguem o compose CE do projeto** (`seafile-server.yml` e o `.env` dele no manual.seafile.com, lidos na 13.0): o app (`seafile-mc`), o MariaDB (`10.11`, o do compose, fixado em `10.11.20`) e o Redis (o `redis` do compose, com senha e sem persistência). O compose traz também o Caddy (o proxy TLS, que o proxy da tailnet substitui) e o SeaDoc (documentos colaborativos), que vem ligado no `.env` do projeto; **o SeaDoc fica desligado** (`ENABLE_SEADOC=false`) porque o servidor dele é alcançado por `/sdoc-server` e `/socket.io` no mesmo endereço, um roteamento que o compose faz com o Caddy e que um nó só da tailnet não faz. **A versão seguida é a linha 13.0**, a que a documentação do projeto (`latest`) aponta; a 14.0 existe (`14.0-latest`, `14.0.11`) com um compose um pouco diferente (variáveis de WebDAV e de metadados) e não é adotada até a documentação dela virar a padrão. Não há release no GitHub para seguir (o `haiwen/seafile-server` tem o antigo `v7.1.1-server` como último), então a tag fica na unit e a versão vem do registry (`registry:^13.0.N$`). **Testado rodando com podman, depois pelo `qh` e pelo endereço da tailnet**: o primeiro início cria os três bancos e a administradora (`INIT_SEAFILE_ADMIN_EMAIL`/`PASSWORD`); o login por token (`/api2/auth-token/`), uma biblioteca, um envio pelo servidor de arquivos em Go e o download de volta, em `https` com os links do servidor de envio montados a partir de `SEAFILE_SERVER_HOSTNAME`/`PROTOCOL`, e a biblioteca apagada depois. **O compose dá padrões que a imagem não dá**: sem `SEAFILE_MYSQL_DB_CCNET_DB_NAME`, `SEAFILE_MYSQL_DB_SEAFILE_DB_NAME` e `SEAFILE_MYSQL_DB_SEAHUB_DB_NAME` a instalação para em `Incomplete mysql configuration parameters, missing ccnet db name parameter`, então eles estão nas variáveis. **`ReadOnly` não é possível**: a imagem (phusion `my_init` e runit, como root) reescreve uns dois mil arquivos em `/opt/seafile` (ela liga o diretório do servidor a `/shared`), `/etc/runit` e `/etc/container_environment` a cada início, então a unit mantém a raiz gravável e em troca tem `DropCapability=ALL` com quatro de volta, cada uma achada tirando-a de um conjunto que funcionava: `CHOWN` (`nginx: [emerg] chown("/var/cache/nginx/client_temp", 33) failed (1: Operation not permitted)`), `DAC_OVERRIDE` (`open() "/var/log/nginx/error.log" failed (13: Permission denied)`), e `SETUID` e `SETGID` (o nginx então roda só o processo mestre, o container fica `Up` sem saúde e não responde nada). `FOWNER`, `KILL`, `DAC_READ_SEARCH` e `SYS_CHROOT` não são necessárias. **A porta 80 dentro do container** precisa de `Sysctl=net.ipv4.ip_unprivileged_port_start=0` e não de `NET_BIND_SERVICE`. **Para em 1 a 2 s com saída 2** (o `my_init` termina assim no SIGTERM), então `SuccessExitStatus=2`. O modo `NON_ROOT=true` do próprio projeto (um usuário `seafile` com uid 8000 depois de uma primeira execução como root, exigindo a pasta de dados `a+rwx`) não é usado. **A sonda** é `/api2/ping/` com `curl` em `127.0.0.1` (a do compose usa `localhost`). Uns 500 MB no app, 150 MB no MariaDB.

### mattermost

Duas units que **seguem o compose do projeto** (`mattermost/docker`: `docker-compose.yml` e `env.example`): o app e o PostgreSQL 18 (`18.7-alpine`, com os dados um nível abaixo, em `/var/lib/postgresql`, como aquele compose tem). **A imagem é a que o compose do projeto usa, `mattermost-enterprise-edition`** (roda com os recursos de código aberto e sem licença), e **`edition=team` na instalação personalizada roda a `mattermost-team-edition`** (a versão fixada segue aquele repositório). A versão é a última release (12.1.1; o `env.example` do próprio compose está atrasado, na 11.7.0). O compose publica uma porta de Chamadas (8443) que não é usada aqui. **O endereço de conexão leva a senha e a imagem não tem shell**, então ele não pode ser montado na unit: `mattermost-db-dsn` é um secret cuja receita o compõe a partir do `mattermost-db-password` gerado (a receita lê esse secret com `podman secret inspect`, então o secret da senha tem de ser feito antes, e uma senha trocada depois tem de ser trocada no endereço também). Testado rodando com podman e depois pelo `qh` e pela tailnet: o primeiro usuário (feito por `POST /api/v4/users`), o login (token no cabeçalho), uma equipe, uma mensagem e o envio de um arquivo funcionaram; pela tailnet, o `ping`, a configuração do cliente (com `SiteURL` em https) e um login errado respondendo 401 (a primeira conta não foi feita na instância real, porque viraria a administradora dela). **Sem root e sem capability** (a imagem roda com uid 2000), mas **`ReadOnly` não é usado**, como no compose (`MATTERMOST_CONTAINER_READONLY=false`): com ele o servidor não consegue reescrever o `client/root.html` (uma pasta de 400 MB, então um tmpfs copiaria isso a cada início). **O `/tmp` tem de ser grande** (1 GB; um tmpfs só usa o que guarda): o servidor descompacta ali os plugins pré-empacotados, e com 256 MB cada um falhou com `no space left on device`. **A sonda**: a imagem não tem `curl` nem shell, então é o `mmctl --local system status`, que exige `MM_SERVICESETTINGS_ENABLELOCALMODE=true` (um socket dentro do container). Para na hora, saída 0. Uns 430 MB.

### odoo

Duas units da **documentação da imagem oficial `odoo`** (Docker Hub): o app (`20.0-20261203`, a build com data da linha 20.0 que a imagem publica, mantida na unit) e o PostgreSQL. **O PostgreSQL 15 da documentação não funciona com o Odoo 20**: o módulo base falha ao carregar com `function any_value(integer) does not exist` e o log avisa `Postgres version is 150020, lower than minimum required 160000`, então a unit roda o `17.11-alpine`. **A senha mestra** (a que o gerenciador de bancos pede) **só pode ser definida no arquivo de configuração** (`admin_passwd` é uma opção só de arquivo no Odoo; o padrão da imagem é `admin`), então a unit monta um **secret como `/etc/odoo/odoo.conf`**, composto a partir do `odoo-master-password` gerado por uma receita que o lê com `podman secret inspect` (as configurações da própria imagem são mantidas: `addons_path`, `data_dir`, `http_interface`, mais `proxy_mode = True` para o proxy na frente). Conferido pela tailnet: um pedido de backup com senha mestra errada responde 403 e com a certa passa da checagem. Testado rodando com podman: o módulo base foi instalado com `odoo -i base` (0 erros), o `/web/session/authenticate` entrou, e um contato foi criado e lido de volta por `call_kw`; criar o banco pelo formulário web precisa de um token de página que um script não tem, e não foi exercitado. **Sem root, sem capability e com a raiz somente leitura**: a imagem roda como `odoo` (100) e o `podman diff` mostrou gravações só em `/var/lib/odoo`, então só o `/tmp` é tmpfs. A conexão é por `PGHOST`/`PGUSER`/`PGPASSWORD` (o entrypoint então não passa a senha na linha de comando). A sonda é `/web/health` com o `curl` da imagem. Para em 1 s, saída 0. Uns 100 MB em repouso.

### pixelfed

A imagem do projeto (`ghcr.io/pixelfed/pixelfed`, FrankenPHP), rodando como `www-data` em cinco units como no compose oficial: web, Horizon, agendador, banco e Redis. A web precisa de `NET_BIND_SERVICE` (o binário `frankenphp` carrega a capability no arquivo, e sem ela o exec falha com "Operation not permitted") e recusa `ReadOnly` (`symlink(): Read-only file system` no `storage:link`); o Horizon e o agendador aceitam. A imagem não tem o `healthcheck-frankenphp` que o compose usa, e só responde ao próprio domínio (404 para outro `Host`), então a sonda o envia.

**O banco é o MariaDB 12.3, não o `mysql:9` do compose:** o MySQL 9.7 recusa o `md5` numa coluna gerada das tabelas do pulse; o projeto testa o MariaDB 12.3 no CI. A conexão continua `mysql`: com `mariadb`, a migração que acrescenta `draft` a `statuses.visibility` é pulada e toda publicação falha com "Data truncated for column 'visibility'".

O `storage` fica em `/storage` (`LARAVEL_STORAGE_PATH`), semeado pela imagem no primeiro início; um segundo script roda uma vez os comandos do guia de instalação. Medido: uma publicação com foto, processada pelo Horizon, e reinícios. O token de acesso pessoal do usuário cujo id é igual ao do cliente OAuth é recusado pelo framework (os dois são 1 numa instalação nova); o painel e os apps de celular não o usam.

### planka

Duas units que **seguem o compose do projeto** (`docker-compose.yml`): o app e o PostgreSQL 16 (`16.16-alpine`). A única diferença é a senha do banco: o compose roda o PostgreSQL com `POSTGRES_HOST_AUTH_METHOD=trust` e um usuário `postgres` sem senha, aqui o usuário é `planka` com uma senha secreta, e como a imagem tem shell a unit monta o `DATABASE_URL` a partir dela (`Entrypoint=/bin/bash` e `exec ./start.sh`). Testado rodando com podman e depois pelo `qh` e pela tailnet: o primeiro início cria a administradora a partir de `DEFAULT_ADMIN_*`; **o primeiro login responde `E_FORBIDDEN` com um `pendingToken` e `step: accept-terms`** (a API precisa da assinatura dos termos de `GET /api/terms?type=general&language=en` e de `POST /api/access-tokens/accept-terms`; a interface web pergunta), e depois disso foram feitos um projeto, um quadro, uma lista e um cartão e um arquivo foi anexado (foi parar em `data/private/attachments`). **Sem root e sem capability**: a imagem roda como `node` (1000), então `DropCapability=ALL` e `ReadOnly=true` bastaram, com três tmpfs que o app exige: `/tmp` (ele sobe um Squid ali), `/app/logs` e **`/app/.tmp`** (sem ele o container sai na hora com `PLANKA cannot write to /app/.tmp as uid 1000, gid 1000`). A sonda é o `node healthcheck.js` da própria imagem (ela não tem `curl`). Para na hora, saída 0. Uns 190 MB.

### umami

Duas units que **seguem o compose do projeto** (`docker-compose.yml`): o app (`umami`, que é só PostgreSQL desde a v3) e o PostgreSQL 15 (`15.20-alpine`). O compose tem a senha do banco `umami` em texto e `TWO_FACTOR_ENCRYPTION_KEY: replace-me...`; aqui a senha, o `APP_SECRET` e a chave do duplo fator são secrets, e a unit monta o `DATABASE_URL` a partir da senha. O `init: true` do compose é o `RunInit=true`. Testado rodando com podman e depois pelo `qh` e pela tailnet: as migrações rodam no primeiro início, `admin`/`umami` entra (`/api/auth/login`), um site foi criado, um evento de acesso enviado a `/api/send` (contou 1 visualização e 1 visitante) e o site apagado. **Sem root, sem capability e com a raiz somente leitura**: a imagem roda como `nextjs` e o `podman diff` mostrou só `/etc/localtime`, então só o `/tmp` é tmpfs. **A conta padrão é `admin` com senha `umami`** (fixa do projeto, então não pode ser secret): é preciso trocá-la no primeiro login. A sonda é `/api/heartbeat` com o `curl` da imagem. Para em 1 s com saída 143 (o Node como PID 1 sob o init), então `SuccessExitStatus=143`. Uns 300 MB no app.

### wordpress

Duas units da **documentação da imagem oficial `wordpress`** (Docker Hub): a variante com Apache (`7.1.5-apache`; não há release no GitHub para seguir, então a tag fica na unit e a versão vem do registry) e o MySQL (`8.4.13`). Testado rodando com podman e depois pelo `qh` e pela tailnet: o instalador (idioma, título, administradora), o login, um post publicado e um envio de mídia pela API REST (cookie e nonce), a página inicial; pela tailnet o redirecionamento ao instalador sai em `https` (veja abaixo) e a página do instalador é servida. **`ReadOnly=true` funciona**: o `podman diff` mostrou que tudo é gravado em `/var/www/html` (o volume), e o pid e o lock do Apache vão para `/run`, um tmpfs. **A imagem começa como root**, então `DropCapability=ALL` com cinco de volta: `SETUID` (sem ela o Apache roda só o processo mestre e o container fica `Up` sem responder nada: `AH02162: setuid: unable to change to uid: 33`), `SETGID` (`AH02156`) e, **num primeiro início com o volume vazio**, `CHOWN`, `DAC_OVERRIDE` e `FOWNER` (o entrypoint faz chown da pasta para `www-data` e descompacta o WordPress nela com `tar`: só com `SETUID,SETGID` dá `chown: changing ownership of '.'`, com `CHOWN` a mais dá `tar: ./index.php: Cannot open: Permission denied`, e com `DAC_OVERRIDE` também dá `tar: Cannot change mode ... Operation not permitted`); num volume já instalado essas três não são necessárias. **A porta 80** é liberada por `Sysctl=net.ipv4.ip_unprivileged_port_start=0`. **Atrás do HTTPS da tailnet** o WordPress vê HTTP puro e gravaria links `http://`, então o `WORDPRESS_CONFIG_EXTRA` (gravado no `wp-config.php` no primeiro início) o faz confiar no `X-Forwarded-Proto`. Para em menos de um segundo com saída 2, então `SuccessExitStatus=2`. Uns 80 MB no app e 490 MB no MySQL. **Por que não há opções de instalação**: a pilha da documentação é esta; o MariaDB também serviria, mas não é o que ela descreve.

### esphome

Uma unit, a imagem que o projeto publica (`ghcr.io/esphome/esphome`, o painel na 6052), como o guia de Docker dele a roda, com duas diferenças. **Sem rede do host**: o `docker run` do projeto usa `--net=host` para o painel enxergar os dispositivos por mDNS, o que não dá atrás do proxy da tailnet (ele precisa do endereço do próprio container na rede do proxy), então os dispositivos são verificados por **ping** (`ESPHOME_DASHBOARD_USE_PING=true`) e precisam ser alcançáveis pelo IP (`use_address`). **Sem login por padrão**, como o projeto entrega; as variáveis `USERNAME` e `PASSWORD` do próprio painel estão nas variáveis do app, comentadas (testado: com elas o painel responde 401 a tudo menos `/`, e por isso a sonda, um `curl` simples em `/`, continua passando). **Sem root, sem capability e com a raiz somente leitura**: a imagem suporta um usuário não-root (o entrypoint dela diz isso), e `UserNS=keep-id` a roda como o usuário do host, então os arquivos YAML da pasta `config` são da própria pessoa e podem ser editados do host; o `podman diff` mostrou gravações só em `/config` e `/cache`, e `/tmp` é um tmpfs. **Uma compilação de verdade foi feita sob tudo isso**: uma configuração de ESP8266 (`d1_mini`) compilou para `firmware.bin` (30% da flash, uns 160 objetos), primeiro por `podman exec` e de novo na unit instalada, com o painel listando o dispositivo; uma compilação chegou a uns 33 processos e algumas centenas de MB, então `PidsLimit=512`. Salvar um arquivo pelo `/edit` HTTP do painel respondeu 405 (o editor usa o WebSocket dele), então a configuração de teste foi posta direto na pasta. Os pacotes do PlatformIO vão para `/cache` (o entrypoint o usa quando existe), então recompilar não baixa as toolchains de novo. **Gravar por USB a partir do servidor** (o `--device` do guia do projeto) não é oferecido: o instalador do painel no navegador grava pela USB da própria pessoa, o que exige a página servida em HTTPS, como a tailnet faz. Para na hora, saída 0. Uns 100 MB em repouso.

### homebridge

Uma unit, a imagem que o projeto publica (`homebridge/homebridge`, como o guia do `docker-homebridge` a roda), **na rede do host** (`Network=host`), que o guia marca como obrigatória para o HomeKit: um iPhone acha a ponte por mDNS e depois se conecta à porta HAP dela, e nenhum dos dois atravessa uma rede bridge. Duas consequências. **Ela não tem endereço para o proxy da tailnet achar**: com os rótulos de sempre o tsdproxy tentou cinco vezes detectar um destino, registrou um nó mesmo assim e todo pedido travou até estourar o tempo (60 s medidos), então a unit não leva rótulos `tsdproxy.*`, e a interface fica em `http://<host>:8581` na LAN, ou na tailnet por uma entrada no `lists.yaml` do tsdproxy apontando para o endereço tailscale do host (o `lists.yaml` do próprio repositório a traz, comentada, como traz o Cockpit). **O firewall tem de deixar o HomeKit entrar**: a interface é a 8581, o mDNS é 5353/udp e a ponte HAP escuta numa porta aleatória (foi 51132 e 51979 em dois inícios; defina `bridge.port` na configuração para fixá-la); um host com firewalld que as fecha precisa abri-las. A tag é a data da imagem (`2026-12-03`, a release do `docker-homebridge`), que o `qh` fixa a partir da release como faz com uma versão. **A imagem roda como root com s6-overlay**, então `DropCapability=ALL` com cinco de volta, achadas tirando cada uma de um conjunto que funcionava: `CHOWN` e `DAC_OVERRIDE` (sem capability nenhuma `chown: changing ownership of '/var/run/dbus': Operation not permitted`, depois o `npm install` falha e a interface nunca responde), `SETUID` e `SETGID` (os serviços baixam para os próprios usuários), e `KILL`: **sem ela a parada leva 11 s e termina em SIGKILL (saída 137)**, com ela 3 s e saída 0. `FOWNER`, `NET_RAW`, `NET_BIND_SERVICE` e `SYS_CHROOT` não são necessárias (com as nove o container também funcionou). **`ReadOnly` não é possível**: o `podman diff` mostrou o cache do npm (`/home/homebridge/.npm`, 1700 arquivos), o cache de compilação do Node, o `/run` do s6 e `/var/lib/homebridge` gravados, já que os plugins se instalam com `npm` em tempo de execução (o `hb-service add homebridge-dummy` instalou 147 pacotes em 8 s). Testado rodando com podman e depois pelo `qh`: a interface (`/api/setup-wizard/create-first-user` faz o primeiro administrador, depois `/api/auth/login` devolve um token e `/api/status/homebridge` responde `ok`), a ponte subindo (`is running on port`) e um plugin instalado. **O que não foi testado é o lado do HomeKit**: nenhum iPhone foi pareado, e uma consulta multicast do host não mostrou os registros mDNS da ponte (a interface Wi-Fi deste host pode filtrá-los, então não prova nada para nenhum lado). **O mDNS tem uma ressalva**: por padrão a imagem roda o próprio Avahi (`ENABLE_AVAHI=1`) e este host já tem um, então ela registra `Detected another IPv4 mDNS stack running on this host. This makes mDNS unreliable`; a alternativa do guia, `ENABLE_AVAHI=0` com os sockets de D-Bus e Avahi do host montados, falhou aqui (`Access denied`, depois `An unexpected D-Bus error occurred` com o rótulo do SELinux desligado), então o padrão fica e a variável está documentada. Uns 250 MB.

### octoprint

Uma unit, a imagem que o projeto publica (`octoprint/octoprint`, com o `docker-compose.yml` dele: a imagem sozinha, a porta 80 e o volume `/octoprint`; a impressora e a câmera são `devices` que o compose deixa comentados). As tags são a versão do OctoPrint (`2.0.2`), que o `qh` fixa a partir da release. **A imagem roda como root com s6-overlay e o haproxy na frente**, então `DropCapability=ALL` com três de volta, cada uma achada tirando-a de um conjunto que funcionava: `SETUID` e `SETGID` (o haproxy baixa para o próprio usuário: `[haproxy.main()] Cannot set uid 102` / `Cannot set gid 102`, o container fica `Up` e não responde nada) e `KILL` (sem ela a parada leva 10 s e termina em SIGKILL, saída 137; com ela 4 s e saída 0). `CHOWN`, `DAC_OVERRIDE` e `FOWNER` não são necessárias, porque a pasta de dados é do mesmo usuário do host a que o root do container corresponde. **`ReadOnly` não é possível**: o s6-overlay copia os scripts de init dele para `/var/run/s6` e faz `chown` neles, e com `/run` e `/var/run` como tmpfs (com ou sem `tmpcopyup`) ainda falha com `s6-chown: fatal: unable to chown /var/run/s6/etc/cont-init.d/...: Read-only file system`; o `podman diff` também mostra umas 160 gravações em `/usr/local/lib` (os pacotes Python). **A porta 80** dentro do container é liberada por `Sysctl=net.ipv4.ip_unprivileged_port_start=0`. Testado rodando com podman e depois pelo `qh` e pela tailnet: a interface responde 200 e a API 403 sem chave (o OctoPrint 2.0 sempre exige controle de acesso; um usuário feito com `octoprint user add` ainda precisa do assistente de configuração, cujo passo de controle de acesso é protegido por um token CSRF que um script não tem), e com a chave de API global (`api.key` no `config.yaml`) a API deu a versão, o estado da conexão (`Offline`, sem impressora), os perfis de impressora e aceitou um envio de G-code e o listou. **Não havia impressora nem câmera funcionando**: este host não tem dispositivo serial, e o único `/dev/video0` dele abriu bem dentro do container (o usuário do host tem uma ACL nele) mas o mjpg-streamer respondeu `video capture not supported`, então a transmissão não foi exercitada; os dois dispositivos ficam como o compose os tem, para a pessoa acrescentar (`AddDevice=` nas linhas do Quadlet do próprio app, mais `ENABLE_MJPG_STREAMER=true`). Uma impressora em `/dev/ttyACM0` ou `/dev/ttyUSB0` também precisa que o container pertença ao grupo do dispositivo (`dialout`), o que o usuário da pessoa costuma já ser. **A sonda de saúde** é o `/` da interface, não o `/api/version`, já que a API responde 403 sem chave. Uns 160 MB em repouso.

### code-server

O servidor do VS Code (Node) com o front-end web, a pasta pessoal inteira (`/home/coder`: configurações, extensões, projetos) como volume. Aceitou todas as flags, testado rodando pelo podman e instalado pelo `qh` (o login por senha pelo endereço da tailnet, uma senha errada devolvendo a página de login e a certa um 302 para o workbench, que então carrega em `/?folder=/home/coder`, e a pasta pessoal gravada): `ReadOnly=true` com um `/tmp` de 256 MB (o extension host e os sockets de IPC), `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o `coder` da própria imagem; o motor faz o `podman unshare chown` da pasta pessoal). A entrada começa com o `fixuid`, que quer ser setuid root e, com `NoNewPrivileges` e sem capabilities, imprime `fixuid is not running as root` e não faz nada: inofensivo, já que o uid já é o que ele definiria. `PidsLimit=512` em vez de 256: o editor roda um extension host, observadores de arquivos e um processo por terminal e por servidor de linguagem (6 em repouso). Para em menos de um segundo. A imagem traz `git`, mas não Node, Python, compilador nem `sudo`; com a raiz somente leitura e sem capabilities, nada fora da pasta pessoal pode ser instalado.

### comfyui

A imagem `lecode-official/comfyui-docker` (ComfyUI com PyTorch num ambiente conda, sobre CUDA 12.6), rodando como o próprio root, que o podman rootless mapeia para o usuário do host: o script de início só cria um usuário e faz `sudo` para ele quando `USER_ID` está definido, e ele fica sem definir, então os arquivos nos volumes são da pessoa sem `chown`. Aceitou `DropCapability=ALL`, `NoNewPrivileges` e `PidsLimit=256` (10 processos em repouso), testado rodando na CPU (o início em 15 s, o `/system_stats` respondendo, um workflow enviado ao `/prompt` que gerou uma imagem e a salvou em `output/`, o banco gravado em `user/`, o ComfyUI Manager respondendo `/v2/manager/version`). `ReadOnly=true` foi recusado: o Manager instala nós extras com `uv` e `pip` no ambiente conda da imagem (`failed to create directory '/root/.cache/uv': Read-only file system (os error 30)`), e é para isso que ele existe. Três coisas diferem das instruções do projeto. A tag da imagem é a construída sobre CUDA 12.6, não a `latest`: a `latest` é CUDA 12.8, cujo PyTorch 2.9 não roda mais em Pascal (GTX 10xx), e a 12.6 cobre de Pascal a Ada (uma RTX 50 precisa da build 12.8). O Manager 4.x não é mais um nó extra, e sim um pacote que o ComfyUI liga com `--enable-manager`, e a imagem o traz como pasta sem instalá-lo, então o symlink dela falha no import (`No such file or directory: '/opt/comfyui/custom_nodes/ComfyUI-Manager/__init__.py'`); `PYTHONPATH=/opt/comfyui-manager` no `.env` mais `--enable-manager` o carregam. E o ComfyUI, como PID 1, ignora SIGTERM (o `podman stop` esgotou o prazo e o matou), então a unit o para com `StopSignal=SIGINT` (parou em 2 s, saída 0). A sonda usa o Python da imagem: ela não tem `curl` nem `wget`. A GPU chega por CDI (`AddDevice=nvidia.com/gpu=all`), que precisa do NVIDIA Container Toolkit e do `nvidia-ctk cdi generate` no host e, com SELinux, do booleano `container_use_devices` ligado: sem ele o dispositivo está no container, mas é recusado (`ls: /dev/nvidia0: Permission denied`). Com ele os volumes `:Z` e o confinamento continuam, então nada de `SecurityLabelDisable`. Testado numa GTX 1050 Ti (Pascal, sm_61): a unit no ar e saudável com o mesmo hardening, o `/system_stats` informando `cuda:0` e um matmul fp16 rodado nela (a build cu126 traz `sm_60`, que a sm_61 roda). **Medido por `qh --option gpu=nvidia` (2026-12-22):** o `/system_stats` lista `cuda:0 NVIDIA GeForce GTX 1050 Ti`, e um fluxo mínimo de texto para imagem (checkpoint SD 1.5 fp16, 512x512, 10 passos, Euler) rodou em 20 s nela, a GPU a 100% e a VRAM de 732 a 3202 MiB dos 4 GB, com o hardening intacto. Nada no painel nem no motor detecta a GPU do host: com a opção ligada e sem o toolkit, a unit não sobe.

### convertx

Um servidor Bun em Debian que roda muitos conversores (FFmpeg, ImageMagick, Pandoc com XeLaTeX, LibreOffice, Calibre, Inkscape). Aceitou todas as flags, testadas rodando com conversões de verdade (uma conta criada e logada, um envio gravado em `/app/data/uploads`, depois PNG para JPG com o ImageMagick, Markdown para PDF com o Pandoc e o XeLaTeX, texto para PDF e para DOCX com o LibreOffice): `ReadOnly=true`, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o `convertx` da própria imagem; com `PUID` sem definir o entrypoint só dá `exec` no servidor, e o motor faz o `podman unshare chown` da pasta de dados). Além do volume de dados, precisa de dois tmpfs: `/tmp` (512 MB, onde os conversores trabalham) e `/home/convertx` (256 MB, `mode=1777`): sem o segundo, o LibreOffice para com `dconf-CRITICAL ... unable to create directory '/home/convertx/.cache/dconf': Read-only file system` e `Fatal Error: The application cannot be started`. A primeira conversão do LibreOffice depois de iniciar ainda pode falhar uma vez enquanto ele cria o perfil nesse tmpfs; a seguinte funciona. A recusa do Pandoc a `.txt` (`Unknown input format 'txt'`) é do projeto, também num container sem endurecimento.

### it-tools

Arquivos estáticos servidos pelo `nginx:stable-alpine`. Aceitou todas as flags, testadas rodando (a página inicial e um link direto, `/base64-string-converter`, respondendo 200, porque a config do nginx cai no `index.html`): `ReadOnly=true` com `/tmp`, `/run` e `/var/cache/nginx` em tmpfs (`mode=1777` nos dois últimos, já que o tmpfs nasce com dono root), `DropCapability=ALL` e `User=101` (o usuário do próprio nginx). Ele escuta na porta 80, então `NET_BIND_SERVICE` é a única capability mantida; as outras três que o omni-tools pede (`chown`, `setuid`, `setgid`) servem só para o nginx começar como root. Sem capability nenhuma ele sai com `bind() to 0.0.0.0:80 failed (13: Permission denied)`. A diretiva `user` do `nginx.conf` da imagem gera um aviso no log, inofensivo quando não é root.

### phase-rs

Duas imagens da mesma release. O cliente web (`phase-web`) é um `nginx-unprivileged` servindo arquivos estáticos, então já roda como `nginx` (uid 101) na porta 8080: aceitou `ReadOnly=true` com `/tmp` de 64 MB em tmpfs (o pid e os temporários do nginx e o `config.js` que o script de início gera a partir do `PHASE_MULTIPLAYER_SERVER_URL` ficam lá) e `DropCapability=ALL`, testados rodando (a página e o `/config.js` gerado respondendo). O servidor (`phase-server`, um binário Rust estático em Debian) aceitou as mesmas flags e mais `User=999`, testado rodando (os dados das cartas baixados para a pasta de dados no primeiro boot, 36.406 cartas carregadas, `/health` respondendo `ok`). A imagem dele começa como root e o entrypoint faz um `chown` e um `gosu` para o usuário `phase` (uid 999); com `User=999` esse `chown` falharia, então a unit define `Entrypoint=phase-server` para iniciar o binário direto, e o motor faz o `podman unshare chown` da pasta de dados no lugar. A `latest` do projeto no GitHub é o shell de desktop (`shell-v…`), não o motor, então a versão vem das tags `v0.N.N` do registro, não de uma release.

**Opção de instalação `multiplayer`**: `with` (o padrão) roda o servidor multijogador ao lado do cliente web; `without` roda só o cliente web, que joga sozinho e só precisa do servidor para o multijogador. Medido pelo `qh` dos dois jeitos: o cliente sozinho respondeu 200 e saudável; com o servidor os dados das cartas foram baixados e os dois ficaram saudáveis.

### librespeed

PHP no Apache (Debian), com os resultados, quando guardados, em SQLite. Aceitou `DropCapability=ALL` com três capabilities de volta, testado rodando (a página, um bloco de 1 MB do `backend/garbage.php` e o `backend/getIP.php` respondendo 200): `CHOWN` (o entrypoint faz um `chown -R www-data` da raiz web e do `/database`), e `SETUID` e `SETGID` (o Apache sobe como root e desce para `www-data`; sem elas ele registra `setgid: unable to set group id to Group 33` e não serve nada). `ReadOnly=true` foi recusado: a cada start o entrypoint esvazia `/var/www/html`, copia o app para lá e edita `/etc/apache2` com `sed -i` (`cp: cannot create regular file '/var/www/html/speedtest.js': Read-only file system`), e um tmpfs sobre `/etc/apache2` esconderia a configuração. `User=` fica de fora pelos mesmos `chown`, `rm` e `sed` como root. A versão vem da release do GitHub (`v6.3.1`); a tag da imagem tira o `v`.

### privatebin

PHP-FPM atrás do nginx em Alpine, com os pastes em arquivos simples (o armazenamento `Filesystem`, sem banco de dados). A imagem documenta o modo somente leitura, e aceitou todas as flags, testadas rodando com um paste de verdade (a página inicial respondendo 200, um paste criado pela API com status 0 e os arquivos de sal e do limitador de tráfego gravados em `/srv/data`): `ReadOnly=true`, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=65534,gid=65534` (`nobody`, o dono que a pasta de dados precisa ter; o motor faz o `podman unshare chown`), com `/tmp` e `/run` em tmpfs com `mode=1777`. A documentação da própria imagem roda o `/tmp` com `noexec`; a unit deixa isso de fora, já que o modo do tmpfs é tudo de que a imagem precisa aqui. A sonda é `wget --spider`: a imagem não tem `curl`. A versão vem da release do GitHub (`2.1.1`), que é também a tag da imagem.

### manavault

Um binário Rust em Debian slim, com SQLite. Aceitou todas as flags, testadas rodando (a sincronização do catálogo gravando em `/data`, o `manavault-healthcheck` da própria imagem respondendo, o redirecionamento para o login e uma chamada GraphQL anônima recusada com 401, o `manavault backup` gravando o zip): `ReadOnly=true` com `/tmp` de 64 MB em tmpfs, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=999,gid=999` (o `app` da própria imagem; o entrypoint só troca o dono quando começa como root, e o motor faz o `podman unshare chown` da pasta de dados). O entrypoint é trocado por um shell que faz o hash da senha a partir do secret `manavault-password` a cada início e depois dá `exec` no servidor, então não há um segundo secret para manter em sincronia; o `unset` tira a senha em texto do ambiente do servidor.

### opentodo

Um binário Go numa imagem distroless, com SQLite. Aceitou todas as flags, testadas rodando (o servidor de pé, o `/healthz` e o `/opentodo healthcheck` da própria imagem respondendo, os arquivos do banco gravados em `/data`): `ReadOnly=true` com `/tmp` de 32 MB em tmpfs, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=65532,gid=65532` (o `nonroot` da própria imagem; o motor faz o `podman unshare chown` da pasta de dados). A imagem não tem shell, então o health check é a forma `CMD` do subcomando `healthcheck` dela.

### phase

Sete peças, testadas juntas numa rede com o endurecimento aplicado (o app web de pé e respondendo `/login`, o `/service/health/` respondendo pelo proxy, o pool do worker iniciado, as migrações aplicadas pela API no primeiro início, tudo com `ReadOnly=true`, `/tmp` de 64 MB e `DropCapability=ALL`). O `User=` fica por conta das imagens onde elas já largam o root (`phase-backend` e `phase-frontend` rodam como o próprio `app`); o proxy (`nginx:alpine-slim`, `UserNS=keep-id:uid=101,gid=101` escutando na 8080, com `/run` e `/var/cache/nginx` em tmpfs `mode=1777`), o PostgreSQL (`User=70`) e o Redis (`User=999`) levam um uid fixo. Duas diferenças do compose do projeto: o nginx dele termina o TLS com certificado autoassinado, aqui é HTTP puro atrás do tsdproxy; e o one-shot `migrations` foi tirado, porque a API aplica as migrações sozinha quando `EXTERNAL_MIGRATION` não está definido, o que poupa uma unit (o worker espera a API ficar saudável). O worker roda `python manage.py rqworker default`, que nesta imagem sobe sozinho as filas default, scheduled-jobs, maintenance e log-streams; nomear mais filas é recusado (`unrecognized arguments`). A sonda do proxy usa `wget`: a imagem não tem `curl`. O Redis não guarda nada em disco (`--save "" --appendonly no`): só segura as filas de jobs.

**Sem opção de instalação.** O compose do projeto (`phasehq/console`: `nginx`, `frontend`, uma `migrations` de uma vez, `backend`, `worker`, `postgres`, `redis`) tem estas mesmas peças e nenhuma atrás de profile; a migração roda na subida do back end aqui, então não sobra nada para deixar de fora.

### pkvault

Raiz somente leitura, quatro capabilities (`chown`, `dac_override`, `setgid`,
`setuid`), sem `User=`. Testado exercitando o app — um save enviado, um backup
feito, um Pokémon movido de um save para o armazenamento e o save gravado de
volta.

A imagem roda o supervisord como root, com o nginx na 3000 na frente do backend
.NET na 5000. É isso que limita: o nginx, como root, escreve numa pasta do
usuário `nginx`, o que exige essas quatro capabilities, e o `supervisord.conf`
declara `user=root`, o que recusa qualquer outro usuário. Os detalhes estão
[nas recusas](./endurecimento.md#recusas-registradas).

Duas coisas na unit vêm daí:

- `Tmpfs=/var/lib/nginx/tmp` leva `mode=1777`: o nginx guarda ali todo envio
  acima de 16 KB, e sem isso enviar um save respondia 500.
- O `HealthCmd` pergunta à API, não só à página: com o nginx morto, o
  supervisord manteve o container `Up`, e `/api/settings` só responde quando o
  nginx e o backend respondem.

### postiz

Tudo menos o container do Temporal é somente leitura, sem capabilities, e todos
rodam com usuário que não é root. Testado exercitando o app: cadastro, login, o
envio de uma imagem de 9 MB pelo buffer do nginx, um post agendado num canal e
executado pelo worker do Temporal, num banco novo e num já em uso.

- **O Postiz roda como `www-data` (`UserNS=keep-id:uid=33,gid=33`)**, que não precisa de capability
  nenhuma. Como root precisa de quatro (`CHOWN`, `DAC_OVERRIDE`, `SETGID`,
  `SETUID`) só para o nginx subir.
- **O `HOME` aponta para um tmpfs**, `/home/postiz`, que guarda os arquivos do pm2
  e o cache do pnpm. O `/root` da própria imagem é `0700`.
- **`PidsLimit=512`.** 197 em repouso, pico de 202: os 256 do repositório são
  apertados demais para este.
- **O Temporal não é somente leitura.** Ele renderiza a configuração em
  `/etc/temporal/config` a cada partida.

**Às vezes a página não carrega depois de uma partida.** O backend pode subir sem nunca
abrir a porta 3000, sem nada em log nenhum: o nginx responde `502`, o container fica
`starting` e o `pm2 list` mostra `backend online`. Medido na unit instalada: 1 partida em
4 (e 2 em 9 no laboratório com o cache em volume). Sem ajuda, o systemd desiste em
`TimeoutStartSec` (7 minutos) e parte de novo; para não esperar:

```bash
podman exec postiz pm2 restart backend      # abre a :3000 em uns 13 segundos
```

A causa não foi encontrada: o processo fica ocioso, com as conexões ao Redis e ao Temporal abertas.

Toda recusa, com o erro, está em
[as recusas](./endurecimento.md#recusas-registradas). Uma delas é fácil
de desfazer sem querer: o cache do pnpm tem que continuar em tmpfs. Medido com ele
em volume, o backend nunca abriu a porta 3000 em 2 de 9 partidas, sem nada em log
nenhum.

**Sem opção de instalação.** O compose do projeto roda o app, o PostgreSQL, o Valkey e um Temporal com PostgreSQL próprio (mais Elasticsearch, as ferramentas de administração e a UI dele, e o Spotlight para desenvolvimento); o app precisa do Temporal para os fluxos (`TEMPORAL_ADDRESS`), então não é opcional. As peças que este repositório deixa de fora do compose são só as de operar o Temporal ou desenvolver.

### proxmox

O `PodmanArgs=--privileged` fica (`# check: ignore hardening` na unit): o entrypoint do upstream se recusa a iniciar sem ele,
de propósito, porque o Proxmox roda o systemd como PID 1 e gerencia bridges, armazenamento e KVM por dentro; e o
`NoNewPrivileges` contradiz o que o `--privileged` existe para conceder. O healthcheck usa `curl -k`: o Proxmox serve o próprio
certificado autoassinado, e `http` simples responde `301`, o que não prova que a interface está no ar.

### recyclarr

Um servidor .NET (v9, `ghcr.io/recyclarr/recyclarr`, existem tags exatas como `9.0.0`; não há `latest`) que sincroniza os perfis do TRaSH Guides com o Sonarr e o Radarr no horário dele (todo dia à meia-noite; o `settings.yml` muda isso). Medido
(2026-12-10, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M`, `UserNS=keep-id:uid=1000,gid=1000` (o padrão da própria imagem) e `NoNewPrivileges` foram todos aceitos; o servidor sobe, o `/livez` na 7983 responde
`Healthy` por dentro (a sonda da unit, com o `wget` da imagem) e o `/config` recebe `logs`, `state` e `resources`. Recusa subir sem `RECYCLARR_API_KEY` de pelo menos 32 caracteres, que é um segredo próprio (`rand-hex 32`), não uma chave do Sonarr nem do Radarr.
**Exercitado contra os apps de verdade (2026-12-10, Sonarr e Radarr instalados aqui):** o `recyclarr sync` terminou `Succeeded` nos dois com `quality_definition` (14 mudanças em cada) sob a unit endurecida; os nomes de instância têm de ser únicos entre `radarr:` e `sonarr:` (senão `Duplicate instance: main` e a configuração antiga continua valendo), e as notas agora dizem isso. A configuração é relida depois de cerca de um minuto. A imagem v9 roda um servidor, não o cron das antigas (`CRON_SCHEDULE` e `RECYCLARR_CREATE_CONFIG` sumiram), e não cria configuração: quem escreve o `recyclarr.yml` é o usuário, como mostram as notas.
Nenhuma porta é publicada (a API na 7982 é para scripts); ele entra na rede dos arr para alcançá-los pelo nome.

### configarr

Uma CLI Node 26 (`ghcr.io/raydak-labs/configarr`, tags exatas como `1.42.0`; release `v1.42.0`) que aplica os perfis do TRaSH Guides aos apps arr e **termina ao acabar**: não tem agendador. Uma unit que termina quebraria o `Restart=always` e o bloco de saúde, então a unit roda `dumb-init sh -c 'while :; do ... node index.js; sleep 86400; done'` (o `CMD` da imagem é `dumb-init node index.js`): uma execução ao subir, depois uma por dia, e enquanto o `config.yml` não existe ela olha de novo a cada minuto. A sonda é um arquivo de batimento em `/tmp` (tocado antes e depois de cada execução, saudável enquanto tiver menos de 25 h), então uma execução presa por um dia é morta e reiniciada. Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam: ela clonou o TRaSH Guides e os modelos do Recyclarr em `/app/repos` (um volume, então reiniciar não clona de novo), leu `config.yml` e `secrets.yml` e terminou com a falha esperada para um endereço que não respondeu. Não exercitada contra um Sonarr ou Radarr vivo aqui (o Recyclarr foi). Nenhuma porta é publicada; entra na rede dos apps arr.

### cleanuparr

Um app .NET (`ghcr.io/cleanuparr/cleanuparr`, tags exatas como `2.11.3`; porta 11011, `/health`; SQLite em `/config`, o PostgreSQL é opcional no projeto e não é oferecido aqui). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam (o `PUID`/`PGID` da imagem não são necessários), os bancos, chaves e logs ficam em `/config`, o `/health` responde 200 por dentro com o `curl` da imagem, ~170 MB em repouso. A conta é criada na própria página no primeiro acesso. A pasta de mídia fica em `/data` (`:z`, compartilhada com os apps arr) para as regras de "downloads sem link".

### tdarr

`ghcr.io/haveagitgat/tdarr` (servidor e um nó embutido; 3,1 GB; o repositório é `HaveAGitGat/Tdarr`, as tags de release como `3.13.00` são as da imagem). Medido (2026-12-18, a imagem à mão com as flags da unit): sob o s6-overlay como root (que é o usuário do host no rootless) precisa de `CHOWN`, `SETUID` e `SETGID`; sem `SETUID`/`SETGID` o supervisor falha com `s6-applyuidgid: unable to set supplementary group list`, sem `CHOWN` com `s6-chown: unable to chown /run`. `ReadOnly=true` é recusado: o servidor termina com `Tdarr_Server_Rust failed: Permission denied (os error 13)` no caminho da configuração. O modo sem root que o projeto documenta (`user: 1000:1000`) pede o `/run` do uid por um `tmpfs` com `uid=`, que o Podman recusa (`unknown mount option "uid=1000"`); por isso `PUID=0`/`PGID=0` (o usuário do host, como nos apps arr). A interface respondeu 200, o nó embutido passou nos testes do scanner, o `ffmpeg` codificou um padrão 1080p em x264. Pico de 81 processos com o codificador rodando, então `PidsLimit=1024` (os workers multiplicam); ~460 MB em repouso. A autenticação vem ligada e a primeira conta é criada na página. Só CPU: transcodificar por hardware pede `/dev/dri` ou um dispositivo NVIDIA e não está configurado. A porta 8266 do servidor (para nós externos) não é publicada. **A GPU é uma opção de instalação** (`gpu`, regra 22): `cpu` (o padrão) ou `nvidia` (`requires` `nvidia-gpu`), cujo drop-in só acrescenta o dispositivo CDI; o hardening fica, e você escolhe um plugin NVENC no seu fluxo. Medido numa GTX 1050 Ti (2026-12-22), instalado com `--option gpu=nvidia`: os testes de início do próprio nó deram `h264_nvenc` e `hevc_nvenc` funcionando (`av1_nvenc` habilitado, mas sem funcionar: Pascal não tem codificador AV1), e o `ffmpeg -c:v h264_nvenc` dentro do container rodou com o codificador a 100%. Uma varredura de biblioteca e um fluxo não foram rodados.

### whoami

Um binário Go estático (`docker.io/traefik/whoami`, tags exatas `v1.12.0`). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` e `UserNS=keep-id:uid=1000,gid=1000` funcionam. Por padrão escuta na porta 80, que pede `NET_BIND_SERVICE`; `WHOAMI_PORT_NUMBER=8080` evita a capability. A imagem não tem shell e `--healthcheck` não existe (`flag provided but not defined`), então a unit não tem `HealthCmd` (`# check: ignore health`) e o `ExecStartPost` pergunta a porta publicada do host, como o unpackerr.

### jotty

Um app Next.js (`ghcr.io/fccview/jotty`, tags exatas como `1.32.0`; porta 3000, `/api/health`). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam com `/app/data`, `/app/config` e `/app/.next/cache` como volumes; ~210 MB em repouso. A primeira conta é criada em `/auth/setup`.

### thelounge

Um cliente IRC em Node (`ghcr.io/thelounge/thelounge`, tags exatas como `4.5.2`; porta 9000, home `/var/opt/thelounge`). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` (o usuário `node` da imagem é o 1000) funcionam, e o `thelounge add <nome>` funciona sob elas, que é o que o botão do painel roda. Ele começa sem usuários (modo privado).

### opengist

Um app Go (`ghcr.io/thomiceli/opengist`, tags exatas como `1.16.0`; porta 6157, `/healthcheck`; SQLite em `/opengist`; PostgreSQL e MySQL são opcionais no projeto e não são oferecidos aqui). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam (`User=` não é necessário: com o keep-id o entrypoint já roda como 1000); ~30 MB em repouso. Com um endereço IP em `OG_EXTERNAL_URL` a configuração de chaves de acesso (WebAuthn) registra `field 'RPID' is not a valid domain`; com o nome da tailnet é válido. O servidor SSH de dentro escuta na 2222 sem privilégios; a porta não é publicada.

### semaphore

Um app Go (`docker.io/semaphoreui/semaphore`, tags exatas `v2.20.26`, as variantes `-ansible` e `-powershell` não são usadas; porta 3000, `/api/ping`). O `docker run` do próprio projeto usa SQLite, que é o padrão aqui (MySQL e PostgreSQL existem no projeto, não são oferecidos). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=256M` (as execuções são baixadas e rodadas ali) e `UserNS=keep-id:uid=1001,gid=1001` funcionam. `SEMAPHORE_DB_DIALECT=bolt`, que documentação antiga mostra, não existe mais: `Unknown database dialect: bolt`. A senha do administrador e a chave que criptografa as chaves guardadas entram como arquivos (`SEMAPHORE_ADMIN_PASSWORD_FILE`, `SEMAPHORE_ACCESS_KEY_ENCRYPTION_FILE`), que a imagem lê, então são montagens de `Secret=` e não ambiente. `PidsLimit=512`: as execuções criam processos filhos.

### stash

Um app Go (`docker.io/stashapp/stash`, tags exatas como `v0.32.1`; porta 9999, `/healthz`). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL` e `ReadOnly=true` com `Tmpfs=/tmp:size=256M` funcionam rodando como o root da imagem (o usuário do host no rootless; a configuração fica em `/root/.stash`), então não há `User=`/`UserNS`. As pastas de dados (`metadata`, `cache`, `generated`, `blobs`) são volumes separados em `volumes/stash`; a pasta de mídia é `:z` em `/data`. Ele pergunta ao GitHub a última versão ao iniciar (`already the latest released` no log). `PidsLimit=512`: a varredura e a geração de prévias rodam muitos processos ffmpeg. Não exercitado: scrapers e a varredura de uma biblioteca de verdade.

### readeck

Um app Go (`codeberg.org/readeck/readeck`, tags exatas como `0.23.6`; o projeto publica no Codeberg, que a checagem de atualização não lê: a versão fica fixa em `Image=`; porta 8000, `/api/info`; SQLite em `/readeck`, PostgreSQL opcional no projeto e não oferecido). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam; a imagem traz o `wget` para a sonda.

### anything-llm

Um app Node (`docker.io/mintplexlabs/anythingllm`, tags exatas como `1.21.0`; 3,6 GB; porta 3001, `/api/ping`; o repositório é `Mintplex-Labs/anything-llm`, então a unit declara o upstream). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL` e `UserNS=keep-id:uid=1000,gid=1000` funcionam, com uma pasta de storage nova (sem precisar de arquivo `.env`). `ReadOnly=true` é recusado: `EROFS: read-only file system, open '/app/server/.env'`. O comando do projeto acrescenta `--cap-add SYS_ADMIN` para o navegador headless que coleta páginas web; aqui não é concedido e o coletor de páginas web não foi exercitado (documentos, conversa e o LanceDB embutido foram). ~220 MB em repouso, 25 processos.

### lunalytics

Um app Node (`docker.io/ksjaay/lunalytics`, tags exatas como `0.10.24`; o número do Docker Hub pode andar à frente da release do GitHub; porta 2308, `/`). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam quando `/app/logs` é um volume (sem ele: `EROFS: read-only file system, mkdir '/app/logs/'`); o arquivo de configuração e o banco SQLite ficam em `/app/data`. A primeira conta é criada em `/setup`. ~95 MB em repouso.

### papra

Um app Node (`ghcr.io/papra-hq/papra`, a build `-rootless`: tags `26.7.1-rootless`; as releases do GitHub se chamam `@papra/app@26.7.1`, que a checagem de atualização não lê, então a versão fica fixa em `Image=`; porta 1221, `/api/ping`; SQLite e os documentos em `/app/app-data`). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` (o usuário da imagem é o 1000) funcionam. A imagem não tem `curl` nem `wget`, então a sonda é um `node -e fetch(...)`. O `AUTH_SECRET` é um `Secret=` (hex de 32 bytes).

### pingvin-share-x

Um app Next.js e Nest, o fork mantido do Pingvin Share (`ghcr.io/smp46/pingvin-share-x`, tags exatas `v2.3.0`; porta 3000, `/api/health`; SQLite e os uploads em `/opt/app/backend/data`). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam; o entrypoint preenche o volume `images` vazio com os logos e ícones na primeira partida. O Caddy embutido registra `mkdir /opt/app/.local: read-only file system` (ele só pula a manutenção de certificados, que esta instalação não usa). ~280 MB em repouso.

### bitmagnet

Um app Go (`ghcr.io/bitmagnet-io/bitmagnet`, tags exatas `v0.10.0`; porta 3333 para a web e a API Torznab, `/status`; a porta DHT 3334 TCP e UDP é publicada). A instalação padrão é o compose do projeto: bitmagnet e PostgreSQL 16 (`bitmagnet-postgres`), rodando com o rastreador (`--keys=http_server --keys=queue_server --keys=dht_crawler`); o exemplo do projeto com VPN (gluetun com `network_mode`) não é o padrão. Medido (2026-12-18, as imagens à mão com as flags das units): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M`, rodando como o root da imagem (o usuário do host no rootless; a configuração fica em `/root/.config/bitmagnet`), aplicou as 19 migrações e iniciou os três workers; `/status` mostra `dht`, `postgres` e `tmdb` ativos. ~90 MB em repouso. Sem uma `TMDB_API_KEY` usa a chave compartilhada do projeto (uma requisição por segundo).

### bitmagnet-postgres

PostgreSQL 16 (`postgres:16.16-alpine`, o compose do projeto usa a 16). Medido (2026-12-18): `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `/var/run/postgresql`, `DropCapability=ALL`, `User=999`, com `ShmSize=1g` como o compose do projeto pede (o rastreador grava em rajadas); ~110 MB em repouso antes de qualquer rastreamento.

### jupyterlab

`quay.io/jupyter/minimal-notebook` (1,8 GB; o projeto não publica releases no GitHub, então a tag `lab-4.6.7` fica fixa em `Image=`; porta 8888, o token em `JUPYTER_TOKEN`). Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=256M` e `UserNS=keep-id:uid=1000,gid=100` (o usuário da imagem é `jovyan` 1000, grupo `users` 100) funcionam quando `/home/jovyan` é um volume (kernels e configurações são escritos ali); um kernel subiu pela API. O `/api/status` responde 403 sem o token, então a sonda aceita 200 ou 403 (o servidor está de pé). ~130 MB em repouso.

### influxdb

InfluxDB 3 Core (`docker.io/library/influxdb`, tags `3.12.3-core`; a release é `v3.12.3`, então a unit declara o upstream e o formato de tag `{version}-core`; porta 8181). Sem interface web. Medido (2026-12-18, a imagem à mão com as flags da unit): `DropCapability=ALL` e `UserNS=keep-id:uid=1500,gid=1500` funcionam; `ReadOnly=true` é recusado: `Serve command failed: Python environment initialization failed: Package manager not available: pip package manager is not available` (o motor de processamento monta um ambiente Python no home). O token de administrador é dado como um arquivo offline (`INFLUXDB3_ADMIN_TOKEN_FILE`, JSON com `token` e `name`), gerado pela instalação a partir de um valor `apiv3_` aleatório e montado como `Secret=`; o servidor aceitou um token que não gerou. `INFLUXDB3_DISABLE_AUTHZ=health,ping` deixa a sonda chamar `/health` (senão responde 401). Uma escrita em line protocol e uma consulta SQL pela API funcionaram. ~90 MB em repouso.

### healthchecks

Um app Django (`docker.io/healthchecks/healthchecks`, tags de release `v5.1`, então `image` é `v{version}`; porta 8000). Medido (2026-12-19, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=999,gid=999` funcionam, com `/data` como único volume (o banco SQLite, `DB=sqlite`); a web respondeu 200. Sem o keep-id (volume criado pelo usuário do host) o banco não abre: `unable to open database file`. O compose do projeto tem o PostgreSQL como opção, não como padrão da imagem; o SQLite é o que a documentação de Docker mostra para uma instância só. O cadastro fica fechado (`REGISTRATION_OPEN=False`); a primeira conta se cria com `manage.py createsuperuser`, que o painel roda por um botão.

### lychee

Um app Laravel em FrankenPHP (`docker.io/lycheeorg/lychee`, tags `v7.13.2`; porta 8000). O padrão do projeto é MariaDB ou PostgreSQL; esta instalação usa o SQLite que a imagem também aceita, um arquivo só, porque o próprio compose do projeto o lista para uma instalação pequena. Medido (2026-12-19, a imagem à mão com as flags da unit): `DropCapability=ALL` pede `CHOWN`, `SETUID`, `SETGID` (o entrypoint faz do `www-data` o usuário que o keep-id mapeia e passa a ele), `DAC_OVERRIDE` e `FOWNER` (sem eles `usermod: cannot lock /etc/passwd`) e `NET_BIND_SERVICE` (sem ela o binário do FrankenPHP, que tem uma capability no arquivo, falha com `exec: /usr/local/bin/frankenphp: Operation not permitted`). `ReadOnly=true` é recusado: com `/app/storage` como volume o esqueleto da imagem (`framework/`, `debugbar/`) fica escondido e o `chown` do entrypoint falha com `No such file or directory`, e com tmpfs nesses caminhos ainda falha com `Read-only file system` em `/app/storage/bootstrap`. O SQLite precisa existir antes de o app subir (`Database file at path [...] does not exist`), então a unit roda um `touch` nele antes de cada início. O primeiro acesso roda o instalador; o primeiro início aplica as migrações e leva cerca de um minuto e meio.

### hedgedoc

Um app Node (`quay.io/hedgedoc/hedgedoc`, tags `1.12.3`; o release está no GitHub, o registro é o Quay, então o `upstream` é declarado; porta 3000, `/status`). A instalação padrão é o compose do projeto: HedgeDoc e PostgreSQL 18; o SQLite é a opção (um container a menos, o banco num arquivo só; o projeto o guarda para testes e instalações pequenas), ligada por `CMD_DB_URL`. Medido (2026-12-19, as imagens à mão com as flags das units): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=10000,gid=10000` funcionam com os dois bancos (volumes `/data` para o SQLite e `/hedgedoc/public/uploads`); um usuário se cadastrou, entrou e criou uma nota. A senha vem do secret gerado, como `CMD_DB_PASSWORD`, não dentro de uma URL de conexão.

### hedgedoc-postgres

PostgreSQL 18 (`postgres:18.6-alpine`, o que o compose do projeto usa). Medido (2026-12-19): `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `Tmpfs=/var/run/postgresql:size=16M`, `DropCapability=ALL` e `User=70` (o postgres da imagem alpine) funcionam. O PostgreSQL 18 mudou onde ficam os dados: o volume vai em `/var/lib/postgresql`, não em `/var/lib/postgresql/data`, e a imagem cria a pasta `18/docker` dentro dele. O `--data-checksums` vale só na primeira subida.

### znc

Um bouncer de IRC (`docker.io/library/znc`, a imagem oficial, tag `1.10.3` fixa no `Image=` porque o ZNC publica só tags no GitHub; administração web e IRC na mesma porta 6501). Medido (2026-12-19, pela linha de comando do gerador do Quadlet com um secret de verdade): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=100,gid=101` (o usuário `znc` da imagem) funcionam, com `/znc-data` como único volume. A imagem não cria configuração sozinha (`znc --foreground` sem ela não sobe), então o `Exec` da unit roda `znc --makeconf` uma vez, com as respostas dadas (porta, sem TLS, o usuário `admin`, a senha do secret `znc-admin-password` montado no caminho padrão, nenhuma rede) e só então inicia o ZNC; o login na web com essa senha abriu a página de configurações. O volume tem de ser do usuário do host (com `keep-id`, um `podman unshare chown` faz o app falhar ao gravar). A porta de escuta é sem TLS: o ZNC saberia fazer, mas a tailnet é a cifra.

### resilio-sync

Resilio Sync (`docker.io/resilio/sync`, imagem oficial, de código fechado, tag `2.8.1` fixa no `Image=`, sem release no GitHub para seguir; interface web 8888, porta de sincronização 55555 TCP e UDP). Medido (2026-12-19): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam, com `/mnt/sync` (configuração) e `/mnt/mounted_folders` como volumes; a interface web respondeu 200 e o arquivo de configuração que a imagem grava é `/mnt/sync/sync.conf`. A imagem não tem `curl`, `wget` nem `nc`, então o health check lê `/proc/net/tcp` atrás de um ouvinte na 8888 (hex `22B8`). O programa manda eventos anônimos de uso ao iniciar; a configuração gerada não tem chave para isso.

### openssh-server

A build da linuxserver.io (`lscr.io/linuxserver/openssh-server`, tags de release `10.3_p1-r2-ls247`; o projeto não publica imagem). Medido (2026-12-19, ssh do host com uma chave): `DropCapability=ALL` pede `CHOWN`, `SETUID`, `SETGID` (s6-overlay) e `SYS_CHROOT` (a separação de privilégio do sshd; sem ela toda conexão acaba em `chroot("/var/empty"): Operation not permitted [preauth]` e `Connection reset by peer`). `PUID=0`/`PGID=0` é o usuário do host no rootless, como nos outros apps da linuxserver. `ReadOnly=true` é recusado: `usermod: /etc/passwd.87: Read-only file system`. A entrada por senha e o `sudo` ficam desligados; a chave pública vem de `PUBLIC_KEY`. O sshd da imagem escuta na 2222, publicada no host como 2222 (o SSH do próprio host continua na 22).

### zerotier

Um nó ZeroTier (`docker.io/zyclonite/zerotier`, tags `1.16.2`; a imagem oficial `zerotier/zerotier` parou na 1.14.2 em novembro de 2024, a release do projeto é a 1.16.2). Medido (2026-12-19, a imagem à mão e depois pela linha de comando do gerador do Quadlet): `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `Tmpfs=/run:size=16M`, `DropCapability=ALL` só com `NET_ADMIN` e `/dev/net/tun` funcionam como root (o usuário do host no rootless); o nó ficou `ONLINE`, entrou numa rede pelo arquivo vazio `networks.d/<id>.conf` que o `Exec` da unit cria para cada ID de `ZT_NETWORKS` e criou a interface `zt…`. A interface existe só no namespace de rede do container: os pares alcançam o container, não o host nem os outros apps (nada roteia para o host no rootless). A saúde é o `zerotier-cli info` dizendo `ONLINE`. A identidade (`identity.secret`) e o token do nó ficam no volume. A porta 9993/udp é publicada para conexões diretas entre pares; sem ela o nó funciona pelos relés da ZeroTier.

### nginx-proxy-manager

nginx com uma API de administração em Node e o certbot (`docker.io/jc21/nginx-proxy-manager`, tags `2.17.1`; o repositório é `NginxProxyManager/nginx-proxy-manager`, então o `upstream` é declarado; administração na 81, `/api/`). Medido (2026-12-19, a imagem à mão e pela linha de comando do gerador do Quadlet): `DropCapability=ALL` pede `CHOWN`, `SETUID`, `SETGID` (s6-overlay e os workers do nginx) e `NET_BIND_SERVICE` (sem ela `nginx: [emerg] bind() to 0.0.0.0:80 failed (13: Permission denied)`, mesmo com a porta 80 do próprio container livre); `DAC_OVERRIDE` e `FOWNER` não fazem falta. `ReadOnly=true` é recusado: `cannot create /etc/s6-overlay/s6-rc.d/user/type: Read-only file system`. Roda como root (`PUID=0`, o usuário do host no rootless). SQLite, o padrão do projeto. A administração respondeu 200 e a porta do proxy serviu a página padrão. O host não consegue abrir a 80/443 como usuário (a mais baixa é a 1024), então a unit publica a 8316 e a 8317; essas duas são para encaminhar do roteador.

### zoraxy

Um proxy reverso em Go (`docker.io/zoraxydocker/zoraxy`, tag `v3.3.5` fixa no `Image=`: a release mais nova no GitHub é a `v3.3.6-rc1`, uma candidata). Medido (2026-12-19, a imagem à mão e pela linha de comando do gerador do Quadlet): `DropCapability=ALL` só com `NET_BIND_SERVICE`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `Tmpfs=/etc/ssl/certs:size=16M` funcionam. O entrypoint roda `update-ca-certificates` como root, que grava em `/etc/ssl/certs` (sem o tmpfs: `Failed to open temporary file /etc/ssl/certs/bundleXXXXXX`); ele refaz o pacote a cada início. A porta de administração padrão na imagem é a 8000 (`PORT`), não a 8564 do binário do projeto. `DOCKER=false` (não há socket) e `MDNS=false`. A página de administração respondeu com o redirecionamento para a de criar a primeira conta. Mesmo limite de 80/443 do outro proxy: a unit publica a 8319 e a 8320.

### yggdrasil

Um nó de rede mesh em Go (`yggdrasil-network/yggdrasil-go`, tag `0.5.15`). O projeto não publica uma imagem atual (a `yggdrasilnetwork/yggdrasil-go` do Docker Hub é de 2021, e o próprio `contrib/docker/Dockerfile` avisa que rodar sem privilégio não funciona), então a unit constrói uma (`yggdrasil.build`, `Containerfile`: `go install` da versão marcada em `golang:1.26-alpine`, depois Alpine com `jq`; cerca de um minuto e meio). Medido (2026-12-19, a imagem construída à mão e pela linha de comando do gerador do Quadlet): `ReadOnly=true` com `Tmpfs=/tmp:size=16M`, `DropCapability=ALL` só com `NET_ADMIN` e `/dev/net/tun` funcionam como root (o usuário do host no rootless); conectou a dois peers públicos e recebeu o endereço `200::/7` e a sub-rede `300::/64`. O script de início cria a configuração uma vez (`yggdrasil -genconf -json`, `Peers` de `YGG_PEERS`, o socket de administração na pasta de dados) e o health check consulta esse socket (`yggdrasilctl getSelf`). Nenhuma porta é publicada: o nó conecta para fora; a interface existe só no namespace de rede do container.

### reticulum

O daemon da pilha de rede Reticulum (`rnsd`, pacote `rns` 1.6.2 do PyPI; o projeto não publica imagem, então o `reticulum.build` constrói uma sobre `python:3.13-slim` com um usuário `rns` de uid 1000). Medido (2026-12-19, a imagem construída à mão e pela linha de comando do gerador do Quadlet): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=16M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam, com `/home/rns/.reticulum` (configuração, chaves, storage) como único volume: o Reticulum é uma pilha em espaço de usuário e não precisa de `/dev/net/tun` nem de capability. O script de início escreve a configuração uma vez: um servidor TCP na 4242, um cliente TCP para `RNS_CONNECT` se definido, transporte (repassar para os outros) desligado. A conexão a um nó público da comunidade ficou `Up` e trafegou; o comando de status mostrou a instância compartilhada e as interfaces, e é o health check (`rnstatus`). A instância compartilhada (37428, 37429) escuta no loopback do container e não é publicada.

### cjdns

O nó cjdns (`cjdelisle/cjdns`, tag `cjdns-v22.4`; o projeto tem tags mas não tem página de release no GitHub, e não tem imagem: o `cjdns.build` constrói uma). A construção é em dois estágios: `rust:1.99-trixie` (o cjdns 22 pede `rustc` 1.88 ou mais nova nas partes em Rust; a 1.85 do Debian trixie falha com `cjdnstool@0.1.0 requires rustc 1.88`) com `nodejs` e `python3`, rodando o `./do` do projeto, e depois `debian:trixie-slim` com o binário `cjdroute`, o `iproute2` e o `jq`; cerca de dez minutos na primeira vez. Medido (2026-12-19, a imagem construída à mão e pela linha de comando do gerador do Quadlet): `ReadOnly=true` com `Tmpfs=/tmp:size=16M`, `DropCapability=ALL` só com `NET_ADMIN` e `/dev/net/tun` funcionam como root (o usuário do host no rootless); o `tun0` subiu com o endereço `fc…/8` do nó e o UDP abriu na 51821. O script de início cria a configuração uma vez (`cjdroute --genconf`, limpa e com as portas UDP em 51821); a interface de administração fica no padrão gerado, no loopback do container. O nó não tem peers até a pessoa acrescentar (cada um pede senha e chave pública do dono do peer). A saúde é a presença do endereço `fc` no `tun0`. O log é verboso (o código UDP em Rust registra em nível debug).

### excalidraw

Um editor estático servido pelo nginx (`docker.io/excalidraw/excalidraw`; o projeto publica só `latest` para ele, construída em 2026-05-06, então a unit fixa o digest). Medido (2026-12-19, a imagem à mão e pela linha de comando do gerador do Quadlet): `ReadOnly=true` com `Tmpfs=/tmp:size=16M`, `/var/cache/nginx:size=32M` e `/var/run:size=4M`, `DropCapability=ALL` com `CHOWN`, `SETUID`, `SETGID` e `NET_BIND_SERVICE` funcionam (o nginx roda como root e passa a `nginx`; sem `CHOWN`: `chown("/var/cache/nginx/client_temp", 101) failed`). É só o editor: sem salvamento no servidor e sem sala de colaboração.

### tautulli

Um app Python (`ghcr.io/tautulli/tautulli`, tags `v2.19.2`; porta 8181, `/status`). O `start.sh` da imagem roda `groupmod`/`usermod` e `gosu` como root (`groupmod: cannot lock /etc/group` e `failed switching to "tautulli": operation not permitted` com todas as capabilities tiradas), então a unit põe `Entrypoint=python` e `Exec=Tautulli.py --datadir /config`. Medido (2026-12-19, à mão e pela linha de comando do gerador do Quadlet): assim `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=32M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam, com `/config` como único volume. Um `config.ini` com `http_proxy = 1` é semeado: sem ele o app atrás do tsdproxy redireciona para `http://`, onde nada responde (medido em 2026-12-23).

### infradeck

Sete containers das imagens publicadas pelo projeto, todos com `ReadOnly=true` e sem nenhuma capability, o PostgreSQL com o uid 70 e o Redis com o uid 999. O coletor monta `/` e `/proc` somente leitura, como o projeto faz: no Podman sem root ele lê o que o seu usuário lê, inclusive segredos. Ele e o proxy do socket rodam com `SecurityLabelType=container_runtime_t` (sem isso o SELinux bloqueia o socket). Só o proxy toca no socket do Podman, sem rede nenhuma, e responde a uma lista curta de leituras. A imagem do coletor não tem comando de saúde. `COLLECTOR_ACCESS=open`, como no compose de uma máquina só: a porta separada para coletores da pilha de servidor, o auxiliar de sistema e o de portas não estão montados.

### lan-orangutan

Na rede do host (`Network=host`), que é o que o deixa enxergar a LAN. Nenhuma capability: o Podman sem root não dá socket bruto no namespace de rede do host, com ou sem `NET_RAW`/`NET_ADMIN` (o nmap falha com `Couldn't open a raw socket`), então `NMAP_UNPRIVILEGED=1` faz a varredura por conexão, e o MAC e o fabricante vêm da tabela de vizinhos. `ReadOnly=true` com `Tmpfs=/tmp` funciona, com a senha como variável: como arquivo em `/run/secrets`, o `crun` não conseguiu criar o ponto de montagem. Medido com a varredura de uma /24 doméstica. A porta é 8291 porque a padrão do projeto, 291, é privilegiada.

### open-notebook

Os dois containers rodam com `ReadOnly=true` e nenhuma capability. O app (API, worker e página sob o supervisord) continua root por dentro, com `Tmpfs` em `/tmp` e `/var/log/supervisor`; o SurrealDB roda com o uid 65532, o da própria imagem, e não tem shell, por isso a checagem de saúde é `surreal is-ready`. Medido com as migrações, um login, um caderno com uma fonte de texto e um reinício. O compose oficial vem com `root:root` e as tags flutuantes `v2` e `v1-latest`; aqui as senhas são geradas e as versões fixadas. Os extras opcionais Docling e Crawl4AI local instalam pacotes na imagem ao subir, então não funcionam com a raiz somente leitura.

### jitsi-meet

Os quatro containers do compose oficial, todos com raiz somente leitura e sem capabilities, como o uid 1000 das imagens pelo `UserNS=keep-id`, com `/run` (exec, por causa do s6) e `/tmp` em tmpfs. A página passa pelo proxy da tailnet; a ponte de vídeo publica a UDP 10000 no host, e antes de cada início a unit grava em `JVB_ADVERTISE_IPS` os endereços do Tailscale e da rede local desta máquina. A verificação de saúde do Jicofo consulta `/about/version`: o `/about/health` responde 404 sem as checagens de saúde ligadas. O login para abrir salas é uma opção de instalação, desligada como no arquivo de ambiente do projeto. Jibri (gravação), Jigasi (telefone) e Etherpad são composes separados no projeto e não entram.

### reitti

O padrão é o compose do projeto: PostGIS 17 (a imagem alpine que ele usa, publicada só para amd64), Redis 7 e o cache de mapas, que uma opção de instalação desliga. O app roda como uid 1000 com raiz somente leitura e sem capabilities, e um tmpfs de 1 GB em `/tmp` para os envios; o PostGIS e o Redis rodam com os usuários das imagens. O cache de mapas é um nginx que precisa de `CHOWN`, `NET_BIND_SERVICE`, `SETGID` e `SETUID` (sem cada uma ele falha: `chown("/var/cache/nginx/custom", 101) failed`, `bind() to 0.0.0.0:80 failed`, `setgid(101) failed`, `setuid(101) failed`) e de raiz gravável: com `ReadOnly=true` o entrypoint não escreve o `/etc/nginx/nginx.conf` e todo mapa responde 404.

### upsnap

Raiz somente leitura e sem capabilities, na rede do host (os pacotes de ligar têm de chegar à rede), como o uid 1000 da imagem pelo `UserNS=keep-id`. O compose do projeto acrescenta `NET_RAW` para a varredura do nmap, o acompanhamento de IP e o ping raw: o rootless não dá socket raw na rede do host, então a capability não os faria funcionar (a varredura pede ao nmap um ARP privilegiado e só guarda aparelhos com MAC). O ping usa `UPSNAP_PING_PRIVILEGED=false`, que exige o `net.ipv4.ping_group_range` cobrindo o grupo do usuário.

### dossier

Os dois containers rodam com raiz somente leitura e sem capabilities. O app roda como o usuário `node` da imagem (`UserNS=keep-id:uid=1000,gid=1000`), com tmpfs em `/tmp` (o Chromium imprime os PDFs ali), `/app/.next/cache` e `/home/node`. O padrão é o compose do projeto, PostgreSQL 18; o SQLite é opção porque o app o suporta. O Ollama, perfil opcional desse compose, já é um app desta loja e não se repete aqui. O app só aceita um hash argon2id em formato próprio, derivado da senha gerada.

### ryot

A imagem já roda com usuário próprio (`ryot`, uid 1001) e não guarda arquivos fora do banco. `ReadOnly=true` com `Tmpfs` em `/tmp` e em `/home/ryot/tmp` (onde o backend grava o log, as importações e as exportações), e `XDG_CONFIG_HOME`/`XDG_DATA_HOME` apontados para `/tmp` para o Caddy. `NET_BIND_SERVICE` é necessário mesmo com a porta 8000: o binário do Caddy traz essa capability no arquivo, e sem ela no conjunto ele falha com `caddy: Operation not permitted`. Medido com as migrações, a primeira conta e um reinício. O projeto não tem SQLite; o PostgreSQL 18 é o que o compose dele sobe.

### filerun

Proprietário: medido só até a tela de licença do instalador. O app roda com o usuário da própria imagem (`filerun`, uid 1001) por `UserNS=keep-id`, então `user-files` continua sendo sua. `NET_BIND_SERVICE` é necessário: o binário `httpd` traz essa capability no arquivo e sem ela falha com `Operation not permitted`. Sem `ReadOnly=true`: o entrypoint grava ajustes do PHP em `/etc/php/conf.d` a cada subida. A imagem é fixada por digest (só há `latest`), mas o FileRun em si é baixado na primeira subida, na versão que estiver valendo. O MariaDB é o 12.3.4, a versão de longo prazo que sucede o 12.2 do compose oficial. O Elasticsearch e o Tika, que o guia acrescenta para a busca no conteúdo, ficaram de fora.

### snapotter

`ReadOnly=true` funciona, com `Tmpfs` em `/tmp` e as pastas de dados e de trabalho montadas. O app começa como root e baixa para o próprio usuário, então mantém as capabilities do compose oficial: `CHOWN`, `SETUID`, `SETGID`, `DAC_OVERRIDE`, `FOWNER` e `KILL`. O PostgreSQL roda com o uid 70 e o Redis com o uid 999, sem nenhuma. O banco tem dois papéis, como no compose oficial: o dono roda as migrações e cria o `snapotter_app`, que o app usa; aqui todas as senhas são geradas. O PostgreSQL 17 e o Redis 8 seguem esse compose.

### trek

O compose oficial já vem endurecido, e é o que roda aqui: `ReadOnly=true`, `DropCapability=ALL` mais `CHOWN`, `SETUID`, `SETGID` e `KILL`, as quatro que o entrypoint precisa para começar como root e baixar para `node`. SQLite, o padrão do projeto; o PostgreSQL é uma opção do projeto que não é oferecida aqui. Medido com as migrações, o login do administrador e uma viagem criada.

### scrob

O container começa como root para tomar a pasta de dados e depois baixa o backend e o frontend para o uid 1000, então precisa de `CHOWN`, `SETUID` e `SETGID` sobre `DropCapability=ALL` e não leva `User=`. `ReadOnly=true` com `Tmpfs=/tmp` funciona. Medido com as migrações do banco, a primeira conta e um reinício. O PostgreSQL 16 é o que o compose oficial sobe; o projeto não tem SQLite (o único driver é o `asyncpg`), e a imagem omnibus, com o banco dentro, não é usada.

### thingport

Um backend Node com nginx numa imagem só (`ghcr.io/thingport/thingport`, fixada pela tag: a "latest release" do projeto no GitHub é a da ponte do navegador, não a do app, então atualização não é detectada; porta 8080, `/api/health`). O padrão segue o compose do projeto: PostgreSQL 16 e FlareSolverr; o FlareSolverr é a opção `flaresolverr`. Só PostgreSQL (`provider = "postgresql"` no `schema.prisma`), então não há escolha de SQLite; a imagem também sabe rodar o próprio PostgreSQL 18, que não é oferecido. Medido (2026-12-24, à mão): o entrypoint roda `adduser` e `su-exec`, então como root precisa de `CHOWN`, `SETUID` e `SETGID`, e com `ReadOnly=true` não sobe. Com `UserNS=keep-id:uid=1000,gid=1000`, `Entrypoint=/sbin/tini` e o `thingport-run.sh` direto, aceita `DropCapability=ALL` e `ReadOnly=true`; o custo é não poder mudar o `UPLOAD_MAX_MB` (o nginx fica com os 512 MB gravados na imagem). FlareSolverr como no app dele.

### duplicati

Um cliente de backup em .NET (`docker.io/duplicati/duplicati`, tag estável `2.4.1.2-stable`; o projeto publica também as tags `beta` e `canary`, que não são usadas; porta 8200). Medido (2026-12-19, à mão e pela linha de comando do gerador do Quadlet): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam, com `/data` (banco de configurações e logs) e a pasta de origem em `/source` montada só para leitura. `SETTINGS_ENCRYPTION_KEY` (um secret) cifra as configurações salvas, e `DUPLICATI__WEBSERVICE_PASSWORD` (um secret) é a senha da web. O início registra que as chaves de proteção de dados ficam na memória, então as sessões da web acabam num reinício.

### plex

O Plex Media Server (`docker.io/plexinc/pms-docker`, a imagem do projeto, tag `1.43.6.11212-fa660d0cd`; as releases do repositório no GitHub são charts do Helm, então a versão vem do registro). Medido (2026-12-19, à mão e pela linha de comando do gerador do Quadlet): sob o s6-overlay como root (o usuário do host no rootless, `PUID=0`/`PGID=0`) ele pede `SETUID` e `SETGID` (`s6-applyuidgid: unable to set supplementary group list: Operation not permitted` sem elas) e `CHOWN`; com elas o `/identity` respondeu 200. `ReadOnly=true` é recusado: `s6-chown: fatal: unable to chown /var/run/s6/etc/cont-init.d/40-plex-first-run: Read-only file system`. O `touch: cannot touch '/.firstRunComplete'` é registrado e não importa. `PidsLimit=1024` porque o transcodificador multiplica processos. Só CPU: a transcodificação por hardware pede `/dev/dri` e um Plex Pass. A pasta de mídia fica só para leitura em `/data`.

### emby

O servidor Emby (`docker.io/emby/embyserver`, tags `4.10.3.0`; a linha estável, a tag `beta` é mais nova; o repositório no GitHub é `MediaBrowser/Emby.Releases`). Medido (2026-12-19, à mão e pela linha de comando do gerador do Quadlet): o caminho sem root do s6-overlay (`--user 1000`) é recusado: `/run belongs to uid 0 instead of 1000, has insecure and/or unworkable permissions, and we're lacking the privileges to fix it` (um tmpfs com `uid=` é recusado pelo Podman). Como root (o usuário do host no rootless, `PUID=0`/`PGID=0`) `DropCapability=ALL` com `CHOWN`, `SETUID`, `SETGID` e `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `Tmpfs=/run:size=16M,exec` funcionam; o `/System/Info/Public` respondeu 200. A porta do host é a 8321 porque o Jellyfin fica com a 8096. Só CPU.

### jackett

A build da linuxserver.io (`lscr.io/linuxserver/jackett`, tags de release `0.25.221` do `Jackett/Jackett`; o projeto não publica imagem; porta 9117, `/UI/Dashboard`). Medido (2026-12-19, à mão e pela linha de comando do gerador do Quadlet): sob o s6-overlay como root (o usuário do host no rootless, `PUID=0`/`PGID=0`) `DropCapability=ALL` com `CHOWN`, `SETUID` e `SETGID` funciona; o painel respondeu (o caminho raiz redireciona). `ReadOnly=true` não foi tentado: toda imagem da linuxserver.io grava no sistema de arquivos raiz no início (s6-overlay), como os apps arr daqui já registram. O painel começa sem senha de administrador; a primeira coisa a fazer é definir uma.

### transmission

A build da linuxserver.io (`lscr.io/linuxserver/transmission`, tags de release `4.1.5` do `transmission/transmission`; o projeto não publica imagem; web e RPC na 9091, pares na 51413 TCP e UDP). Medido (2026-12-19, à mão e pela linha de comando do gerador do Quadlet): como root sob o s6-overlay (`PUID=0`/`PGID=0`) `DropCapability=ALL` com `CHOWN`, `SETUID` e `SETGID` funciona (a unit do Deluge também põe `NET_BIND_SERVICE`, que não faz falta); a interface web respondeu 401 sem o login e o RPC 409 (o aperto de mão do CSRF) com ele, usando `USER=admin` e o secret gerado como `PASS`. O log tem `mkdir: cannot create directory '/transmissionic'` (e `/combustion-release`): as interfaces web alternativas opcionais da imagem, que ela não consegue instalar no caminho raiz; a interface embutida não é afetada. `ReadOnly=true` não foi tentado pelo mesmo motivo das outras imagens da linuxserver.io. O health check aceita 200 ou 401 no caminho web, então funciona com o login ligado.

### glance

Um binário em Go (`docker.io/glanceapp/glance`, tags `v0.8.8`; porta 8080, configuração `/app/config/glance.yml`). Medido (2026-12-19, a imagem à mão e pela linha de comando do gerador do Quadlet): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=16M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam, com a pasta de configuração montada só para leitura; a página respondeu 200. A imagem não inicia sem o arquivo de configuração, então o app leva um `glance.yml` inicial pequeno que o `qh` copia uma vez. O Glance relê o arquivo sozinho.

### dashy

Um app Vue servido pelo Node (`docker.io/lissy93/dashy`, a release do GitHub `4.10.0`; o Docker Hub tem também tags de correção como a `4.10.4`, que não são releases). Medido (2026-12-19, à mão e pela linha de comando do gerador do Quadlet): o usuário da própria imagem é o 1000, e `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp:size=64M` e `UserNS=keep-id:uid=1000,gid=1000` funcionam, com `/app/user-data` como único volume (gravável: o editor de configuração da página salva o `conf.yml` ali). Um `conf.yml` inicial é copiado uma vez.

### homarr

Um app Next.js atrás do nginx (`ghcr.io/homarr-labs/homarr`, tags `v2.16.0`; porta 7575; SQLite em `/appdata`). Medido (2026-12-19, à mão e pela linha de comando do gerador do Quadlet): `ReadOnly=true` é recusado porque o `run.sh` grava `/etc/nginx/nginx.conf` (`cannot create /etc/nginx/nginx.conf: Read-only file system`); um usuário sem root falha nos logs do nginx (`open() "/var/log/nginx/error.log" failed (13: Permission denied)`). Como root (o usuário do host no rootless) `DropCapability=ALL` pede `CHOWN` (`chown("/var/cache/nginx/proxy_temp", 33) failed`), `DAC_OVERRIDE` e `FOWNER` (os arquivos de log do nginx), `SETUID` e `SETGID`; com elas a página respondeu com o redirecionamento da configuração inicial. `SECRET_ENCRYPTION_KEY` é um secret gerado. Nenhum socket do Docker é montado.

### heimdall

O projeto próprio da linuxserver.io (`lscr.io/linuxserver/heimdall`, tags de release `2.8.6` do `linuxserver/Heimdall`; PHP e nginx sob o s6-overlay; porta 80). Medido (2026-12-19, à mão e pela linha de comando do gerador do Quadlet): como root (`PUID=0`) o php-fpm se recusa a iniciar (`[pool www] please specify user and group other than root`) e a página dá 502; só o `UserNS=keep-id:uid=1000,gid=1000` faz o s6-overlay rodar como 1000 e falhar (`/run belongs to uid 0 instead of 1000`), então a unit põe também `User=0:0` com `PUID=1000`/`PGID=1000`: o root do container é um subuid, o usuário do app é o seu. Com `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETUID`, `SETGID` e `NET_BIND_SERVICE` (o nginx na porta 80) a página respondeu 200 e a pasta de configuração é do usuário do host. `ReadOnly=true` não foi tentado: o s6-overlay grava no sistema de arquivos raiz.

### unpackerr

Um binário Go estático numa imagem `FROM scratch` (sem shell), `ghcr.io/unpackerr/unpackerr` (as tags `1.1.0` e `v1.1.0` são a mesma imagem). Medido (2026-12-10, a imagem à mão com as flags da unit): `DropCapability=ALL`, `ReadOnly=true`, `UserNS=keep-id:uid=1000,gid=1000` e `NoNewPrivileges`
foram todos aceitos, embora a documentação do projeto diga que o `no-new-privileges` o quebra (aqui não quebrou). Exercitado, não só iniciado: com o observador de pasta (`UN_FOLDER_0_PATH`, `UN_FOLDER_0_INTERVAL=1s`) um `.zip` solto na pasta foi extraído
(`Extraction Finished ... files extracted`) pelo container endurecido, e a página web na 5656 respondeu 200. A imagem não tem shell, então não há `HEALTHCHECK` a escrever: a unit diz isso com `# check: ignore health` e o `ExecStartPost` espera a porta publicada responder.
**Contra os apps de verdade (2026-12-10, Sonarr, Radarr e Lidarr instalados aqui):** com as chaves deles no `.env` conectou aos três e leu as filas (`Updated: 0 Items Queued`, sem erro); a importação de um download de verdade não foi exercitada (pede um indexador e um download). Roda como 1000, como o qbittorrent, então a pasta de mídia (`${MEDIA_DATA_DIR}`, montada `:z` em `/data`) é do mesmo usuário para os dois.

### rclone

Medido em `1.75.2`: root somente leitura com `/tmp` de 64 MB, zero
capabilities, sem privilégios extras. O processo roda com o seu próprio uid por
`UserNS=keep-id`, que não é hardening — é o que o deixa ler e reescrever um
`rclone.conf` com modo 600 que é seu. Sem isso o arquivo pertenceria ao root do
container e um processo comum não o leria.

Testado em laboratório com as mesmas flags: login (401 sem ele, 200 com), a
interface servida do cache depois de um restart, o health check e a criação de
um remote pela API, que gravou o `rclone.conf` com 600 e dono o usuário do host.
Não testado: um remote de nuvem de verdade, nem uma sessão no navegador pelo
tsdproxy.

Medido de novo na `1.76.0`, que trocou o `--rc-web-gui` pelo comando `rclone gui` (GUI na 5572, API na 5573): o mesmo endurecimento vale; a
GUI responde 200, a API 401 sem o login e 200 com ele, e o novo health check (`wget` na porta da GUI) fica saudável.

### savapage

Medido na `1.7.0-final`, construída aqui a partir do instalador do próprio projeto (`savapage.build` + a `Containerfile` da pasta: Debian bookworm com CUPS, Java e as
ferramentas de impressão; o projeto não publica imagem de container, e as duas da comunidade são uma candidata a release 1.6.0). O container roda o `supervisord`, que
inicia o `cupsd` como root, o notificador do CUPS como root e o servidor Java como `savapage`. As capabilities saíram de tirar uma de cada vez de um conjunto que funciona:
`CHOWN`, `FOWNER`, `KILL`, `NET_BIND_SERVICE` (o CUPS na 631), `AUDIT_WRITE`, `SETUID` e `SETGID` não saem (cada uma tirada termina no supervisor ou no app web sem subir);
`SYS_CHROOT` não foi preciso. A `DAC_OVERRIDE` fica só para o script de início, que preenche as pastas vazias montadas do host a partir da cópia guardada na imagem e as entrega
ao `savapage`; o servidor em si rodou sem ela. Recusados: `ReadOnly=true` (não tentado: o servidor, o CUPS e o supervisor gravam em vários lugares) e um `User=` que não seja root
(o supervisor e o CUPS rodam como root e trocam de usuário sozinhos).

O `app-server start` faz fork e sai com 0, o que o `supervisord` toma por queda (o programa vai a FATAL enquanto o processo Java segue vivo): o programa é um laço que espera o
processo Java. O `roottasks` do notificador instala o notificador do CUPS e sai, então roda uma vez (`autorestart = false`). A senha do administrador não é um secret do app,
e sim a linha `admin.password=` de `data/admin.properties`, que o script de início grava a partir do secret gerado; a SavaPage a transforma em hash ao iniciar. Testado pelo navegador: o login em `/admin`
com essa senha chega ao painel, que avisa que a moeda, o e-mail e a organização ainda precisam ser definidos. Saudável ocupa ~420 MB e 89 processos (threads da JVM incluídas). O primeiro início
constrói a imagem (uns 6 minutos, 1,5 GB). Não testado: uma impressora, uma impressão, a opção PostgreSQL (ainda não há: usa o Derby embutido).

### vikunja

O ladder inteiro: `ReadOnly=true`, todas as capacidades descartadas,
`UserNS=keep-id:uid=1000,gid=1000` — o uid que a própria imagem declara. Medido com as migrações
rodadas e a API respondendo, não só com o container de pé.

O healthcheck é o subcomando do próprio binário, em forma exec:

```ini
HealthCmd=["CMD", "/app/vikunja/vikunja", "healthcheck"]
```

A imagem é distroless — `/app/vikunja/vikunja` e um pacote de certificados são
tudo o que há dentro —, então o `CMD-SHELL` não teria shell onde rodar.

Um binário Go com o app web, `UserNS=keep-id:uid=1000,gid=1000`, somente leitura com `/tmp`, todas as capabilities tiradas. **O banco é a opção de instalação** (`database`): `sqlite` (o padrão, o do projeto) ou `postgres`, PostgreSQL 17 num container próprio (`vikunja-postgres`, `User=70`) numa rede privada. MySQL, que o projeto também suporta, não é oferecido: o PostgreSQL cobre a mesma necessidade. O app lê a conexão toda das variáveis `VIKUNJA_DATABASE_*`, então as linhas da opção no `.env` levam host, banco e usuário e a senha é o secret `vikunja-db-password`, entregue como `VIKUNJA_DATABASE_PASSWORD`; as linhas do `sqlite` (tipo e caminho) saíram do `.env` base para a opção, para os dois nunca ficarem juntos no arquivo. Medido pelo `qh` com PostgreSQL: uma conta cadastrada, entrando e um projeto criado pela API, os dois achados na tabela `projects` depois de um restart; com SQLite a API respondeu `/api/v1/info` como antes. Uma instalação anterior à opção passa para o layout em pasta e é lida como `sqlite`. Como no Memos, o `.env` é mantido quando o serviço é removido, então trocar de banco numa máquina que teve o outro pede limpar as linhas `VIKUNJA_DATABASE_*` à mão.

### zabbix

Medido em `alpine-7.4.16` com as mesmas flags das units: zero capabilities em
todos, `NoNewPrivileges`, e o server e o Postgres somente leitura (o server
precisa só de um `/tmp` de 64 MB). A interface web **não** é somente leitura: o
entrypoint grava a configuração do nginx em `/etc/nginx` a cada start. As duas
imagens do Zabbix já rodam como uid 1997.

**O banco é uma opção de instalação** (regra 22). O `compose.yaml` do próprio projeto (8.0) sobe o MySQL e deixa o PostgreSQL no `compose_pgsql.yaml`; por isso o MySQL é o padrão: `zabbix-mysql` (`mysql:8.4.13`, iniciado com as flags do compose `--skip-mysqlx --character-set-server=utf8mb4 --collation-server=utf8mb4_bin --log_bin_trust_function_creators=1`), `zabbix-server-mysql` e a imagem web `zabbix-web-nginx-mysql`. O PostgreSQL 17 (`zabbix-postgres`, `zabbix-server`, `zabbix-web-nginx-pgsql`) é o outro valor, e o de quem instalou antes da opção: a loja lê isso das units no host, então nada se move. Medido em `alpine-8.0.0` pelo systemd, cada variante sozinha: a interface web responde à API (`user.login`), um grupo de hosts criado por ela sobrevive a um restart, zero capabilities, server e banco somente leitura. O MySQL roda como `User=999:999` com `/var/run/mysqld` em tmpfs do dono dele, como o `gitea-mysql`; a senha de root é aleatória e ninguém a guarda. O PostgreSQL do compose é o 18; este repositório fica no 17 porque a major do diretório de dados não é um bump, e uma instalação nova ainda poderá pedir o 18.

O `RunInit=true` no server é obrigatório, não estético: sem ele o stop espera os
10 s e termina em SIGKILL. Com ele, 1–2 s.

Testado em laboratório: schema criado pelo server, Postgres alcançável dos dois,
login web (a conta padrão redireciona), dashboard servido e a porta 10051 aberta.
Não testado: um agente de verdade, nem o navegador pelo tsdproxy.

### grimorio

Um container com Python, Java e o motor de regras Forge. Aceitou todas as flags, testadas com o app rodando e uma partida real do Forge jogada nele (um 1 contra 1 pelo "Laboratório", que terminou sem queda): `ReadOnly=true` com `/tmp` de 256 MB em tmpfs, `DropCapability=ALL`, `NoNewPrivileges` e `UserNS=keep-id:uid=1000,gid=1000` (o usuário `ubuntu` da própria imagem, dono de `/data`). `RunInit=true` porque o servidor é o PID 1 e ignora o SIGTERM: sem um init, parar o container esperava os dez segundos e o matava. `Memory=4g`: uma partida do Forge chegou a 937 MB no pico aqui, e o compose do próprio projeto limita o container a 4 GB. A imagem tem 471 MB.

### forgejo

A imagem rootless (`codeberg.org/forgejo/forgejo`, tag `17.0.4-rootless`, as releases ficam no Codeberg, sem release do GitHub para acompanhar, então a tag é fixada na unit; porta 3000, dados em `/var/lib/gitea`). Medido (2026-12-19, na mão e pelo gerador do Quadlet): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp` e `UserNS=keep-id:uid=1000,gid=1000` foram aceitos, nada adicionado; as variáveis `FORGEJO__seção__CHAVE` do `.env` valem no início. O padrão é SQLite, como o app gitea; a opção `postgres` acrescenta o `forgejo-postgres` (`postgres:18.7-alpine`, `User=70`, volume em `/var/lib/postgresql`; a documentação do Forgejo ainda mostra o 14, que está fora de suporte) numa rede própria (`forgejo-net`, apelido `db`), com a senha num secret gerado (`forgejo-db-password`); a tela de instalação então abre em `db:5432`. O servidor SSH embutido fica desligado: clone por HTTPS.

### glances

O modo web do Glances (`docker.io/nicolargo/glances`, tag `5.0.0.1`, que não é a release `v5.0.0` do GitHub, então a versão é acompanhada no registry; porta 61208, `GLANCES_OPT=-w`). Medido (2026-12-19, na mão): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp` e `User=1000:1000` foram aceitos, nada adicionado. Ele enxerga CPU, memória e rede do host, mas só os processos do próprio container (sem `Pid=host`: isso entregaria a lista de processos de toda a sessão do usuário a uma API REST sem senha, o que o próprio Glances avisa no início). Só se alcança pelo endereço da tailnet.

### netdata

A imagem do agente (`docker.io/netdata/netdata`, tags `v2.13.1`; porta 19999; configuração `/etc/netdata`, dados em `/var/lib/netdata` e `/var/cache/netdata`). Medido (2026-12-19, na mão e pelo gerador do Quadlet): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp` e `Tmpfs=/run` e `UserNS=keep-id:uid=201,gid=201` (o usuário `netdata` da imagem) foram aceitos, nada adicionado; o início leva uns 25 s. Sem root ele coleta os gráficos do sistema e os serviços que acha na própria rede, mas não o que pede root ou o pid do host (por processo, `cgroups` de outros usuários, SMART dos discos): a instalação completa da documentação do projeto pede `--pid=host`, `SYS_PTRACE`, `SYS_ADMIN` e montagens de `/proc`, `/sys` e do socket do Docker, que este repositório não dá. `DO_NOT_TRACK=1` está no `.env`; nenhum vínculo com o Netdata Cloud é feito.

### kometa

Um app Python (`docker.io/kometateam/kometa`, tags `v2.5.5`; sem porta, roda por agendamento; configuração e logs em `/config`). Medido (2026-12-19, na mão e pelo gerador do Quadlet): `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp` e `UserNS=keep-id:uid=1000,gid=1000` foram aceitos, nada adicionado. Sem configuração a imagem baixa um `config.yml` modelo em `/config` no início e fica de pé esperando a hora de `KOMETA_TIMES`; a unit já traz esse modelo como ponto de partida. A checagem de saúde olha o pid 1 (`tini … kometa.py`) porque a imagem não tem `pgrep` nem porta.

### swag

`lscr.io/linuxserver/swag` (tags `5.12.1-ls510`; nginx em 80 e 443 por dentro, publicadas em 8332 e 8333). Medido (2026-12-19, na mão e pelo gerador do Quadlet): precisa de `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `NET_BIND_SERVICE`, `SETGID` e `SETUID` com `PUID=0`. Sem `VALIDATION` serve um certificado autoassinado e responde 200 na 443; com `VALIDATION=http` e um domínio inventado o Certbot falha (`Cert does not exist!`) e o nginx nunca sobe, o que é o esperado até haver um domínio de verdade. **`ReadOnly=true` recusado de propósito:** a imagem sobe somente leitura (200 na 443), mas então ignora `PUID`/`PGID` (o banner dela diz) e a pasta de configuração fica do usuário `abc` da imagem, id 911 no namespace (100910 no host), que o usuário do host não edita sem `podman unshare`; o objetivo do app é justamente editar o `proxy-confs`. O fail2ban não é configurado (rootless não alcança o firewall do host).

### ldap-auth

`lscr.io/linuxserver/ldap-auth` (tags `3.4.8-ls19`; daemon na 9000, formulário de login na 8888, publicada na 8334). Medido (2026-12-19, na mão e pelo gerador do Quadlet): `ReadOnly=true` com `Tmpfs=/run`, `Tmpfs=/tmp` e `PUID=0` foi aceito; sem capability o s6 falha (`s6-applyuidgid: fatal: unable to set supplementary group list: Operation not permitted`), então `CHOWN`, `SETGID` e `SETUID` ficam. O daemon responde 200 na porta 9000 e o formulário responde 401 até o nginx mandar os cabeçalhos do LDAP.

### rsnapshot

`lscr.io/linuxserver/rsnapshot` (tags `1.4.5-r0-ls172`; sem porta; cron do busybox sob o s6). Medido (2026-12-19, na mão e pelo gerador do Quadlet): precisa de `CHOWN`, `SETGID`, `SETUID` e `PUID=0`; um `rsnapshot alpha` por `podman exec` copiou a origem para `alpha.0` e os arquivos de configuração são do usuário do host. **`ReadOnly=true` recusado de propósito:** sobe, mas então o `PUID` é ignorado, a configuração fica do usuário `abc` da imagem (id 911 no namespace) e o `rsnapshot.log` não abre para escrita (`Could not open logfile /config/rsnapshot.log for writing`). O `crontabs/root` padrão não tem linha do rsnapshot: o agendamento é você quem acrescenta. A checagem de saúde é `pgrep -f "busybox crond"`.

### baikal

A imagem da comunidade (`docker.io/ckulka/baikal`, tag `0.10.1-nginx`; o projeto não publica nenhuma, e esta para na 0.10.1 enquanto a última do próprio Baikal é a 0.13.1; porta 80, dados em `/var/www/baikal/Specific` e `config`). **Sem opção de instalação** (regra 22): a imagem é a única distribuição e o SQLite é o padrão do Baikal (o MySQL é a outra, escolhida na página de instalação). Medido (2026-12-19, na mão e pelo gerador do Quadlet): precisa de `CHOWN`, `DAC_OVERRIDE`, `NET_BIND_SERVICE`, `SETGID` e `SETUID`, rodando como root no namespace de usuário. Recusado: `ReadOnly=true` (o script de início roda `chown -R nginx:nginx /var/www/baikal`: `Read-only file system` em cada arquivo); `BAIKAL_SKIP_CHOWN=1` com `UserNS=keep-id:uid=101,gid=101` e tmpfs em `/run`, `/var/log`, `/var/lib/nginx` e `/var/cache/nginx` (modo 1777) sobe o nginx com `Sysctl=net.ipv4.ip_unprivileged_port_start`, mas o script de init do PHP-FPM não roda como `nginx` (a pasta do pool `/run/php` nasce do `www-data` e o arquivo de pid não pode ser escrito), então toda página dá 502; com `DropCapability=ALL` mais as quatro primeiras capabilities dá o mesmo 502 até acrescentar `DAC_OVERRIDE` (`Unable to create the PID file (/run/php/php8.1-fpm.pid)`). As pastas de dados ficam com o usuário `nginx` da imagem (id 101 no namespace).

### your-spotify

Três contêineres do compose do projeto: `your-spotify` (o cliente, `docker.io/yooooomi/your_spotify_client`, tags `1.20.0`; porta 3000), `your-spotify-server` (`docker.io/yooooomi/your_spotify_server`, porta 8080) e `your-spotify-mongodb` (`mongo:8.0.20`, `User=999:999`, volume `/data/db`, sem autenticação, numa rede própria com o apelido `mongo`; o compose usa `mongo:8`). **Sem opção de instalação** (regra 22): o compose tem exatamente esses três; a build da linuxserver.io (um contêiner, a API sob `/api`) não é oferecida. Medido (2026-12-19, na mão e pelo gerador do Quadlet): o servidor aceita `DropCapability=ALL`, `ReadOnly=true` com `Tmpfs=/tmp` e `UserNS=keep-id:uid=1000,gid=1000`. O cliente aceita `DropCapability=ALL` e mais nada: **`ReadOnly=true` recusado**, o script de início reescreve `variables.js`, `index.html` e `serve.json` dentro da imagem (`sed: can't create temp file '/app/apps/client/scripts/run/serve.jsonXXXXXX': Read-only file system`), e um tmpfs sobre a pasta de build esconderia o app. Roda como root no namespace de usuário, sem capabilities. O cliente recebe `API_ENDPOINT` no início, então os dois endereços públicos (`your-spotify` e `your-spotify-api`) ficam no `.env`; a URI de redirecionamento do app do Spotify é o endereço da API mais `/oauth/spotify/callback`.

### diskover

`lscr.io/linuxserver/diskover` (a build para a qual o guia de instalação do projeto aponta; tag `v2.3.5-ls253`; web na 80) mais `diskover-elasticsearch` (`docker.elastic.co/elasticsearch/elasticsearch:8.19.26`; o projeto exige Elasticsearch 8.x, e o compose da imagem ainda mostra o 7.17). **Sem opção de instalação** (regra 22): o Elasticsearch é o único armazenamento do Diskover. Medido (2026-12-19, na mão e pelo gerador do Quadlet): o **diskover** precisa de `User=0:0` + `UserNS=keep-id:uid=1000,gid=1000` + `PUID=1000`/`PGID=1000` e das seis capabilities `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `NET_BIND_SERVICE`, `SETGID`, `SETUID`: com `PUID=0` o php-fpm se recusa (`please specify user and group other than root`), e o nginx não abre a porta 80 sem `NET_BIND_SERVICE`. `ReadOnly=true` não foi tentado (s6-overlay). **A tag está segurada de propósito:** a partir da `v2.3.5-ls254` a imagem é feita com Python 3.14 e o indexador morre no `import confuse` (`AttributeError: module 'pkgutil' has no attribute 'get_loader'`; a `ls253` é Python 3.12 e indexa). O **diskover-elasticsearch** aceita `DropCapability=ALL` e `UserNS=keep-id:uid=1000,gid=1000` com a pasta de dados do usuário do host (dar a ela o dono do id do contêiner falhou com `failed to obtain node locks`), um nó só, sem segurança, heap de 512 MB; **`ReadOnly=true` recusado**: `java.nio.file.FileSystemException: /usr/share/elasticsearch/config/elasticsearch.keystore.tmp: Read-only file system`. O `vm.max_map_count` do host já era alto o bastante; num host em que não seja, o Elasticsearch vai pedir que suba.

### mastodon

As cinco peças do `docker-compose.yml` do projeto (`v5.0.4`): `mastodon` (web, puma, porta 3000; roda `rails db:prepare` antes do puma, o que o compose deixa como passo manual), `mastodon-streaming` (`ghcr.io/mastodon/mastodon-streaming`, porta 4000), `mastodon-sidekiq`, `mastodon-postgres` e `mastodon-redis`, numa rede própria (`mastodon-net`, apelidos `db` e `redis`). Versões: o compose tem `postgres:14-alpine` e `redis:7-alpine`; este repositório usa `postgres:18.7-alpine` (o 14 saiu de suporte; o Mastodon pede 14 ou mais) e `redis:7.4-alpine`; o banco rodou as migrações no 18. **Sem opção de instalação** (regra 22): o Elasticsearch é a única peça opcional e o compose a tem comentada (`ES_ENABLED=false` aqui), então não há o que ligar. Medido (2026-12-19, na mão e pelo gerador do Quadlet): os três contêineres do Mastodon aceitam `DropCapability=ALL`, `ReadOnly=true` e `UserNS=keep-id:uid=991,gid=991` (o usuário `mastodon` da imagem), a web e o Sidekiq com `Tmpfs=/tmp` e `Tmpfs=/mastodon/tmp:size=256M,mode=1777`: a pasta tem 106 MB de cache pré-compilado que o tmpfs copia (um tmpfs de `size=64M` falha com `crun: write: No space left on device`), e sem `mode=1777` a pasta é do root e o puma não escreve o pid. O `public/system` (envios) é compartilhado pela web e pelo Sidekiq, então é `:z`. As checagens de saúde usam `/health` (web) e `/api/v1/streaming/health`; a do Sidekiq é `ps aux | grep '[s]idekiq 8'`. O `HostAuthorization` da web registra `Blocked hosts` para o IP do contêiner nas sondas do proxy: inofensivo. **Precisa de um domínio de e-mail real no cadastro:** o `tootctl accounts create` recusou `owner@example.invalid` (`email unreachable`, a checagem de MX). Os cinco secrets são gerados; o par VAPID das notificações push é feito sob demanda por um botão, porque o Mastodon (5.0.4) não o gera.

### onlyoffice

O Document Server (`docker.io/onlyoffice/documentserver`, tag `10.0.0.1`, que não é a release `v10.0.0` do GitHub, então a versão é acompanhada no registry; porta 80). **Sem opção de instalação** (regra 22): o compose do projeto é este contêiner único (PostgreSQL, Redis e RabbitMQ rodam dentro dele, sob o supervisord); a imagem aceita os externos (`DB_HOST`, `AMQP_URI`), mas é outro tipo de instalação e não é oferecida. Os volumes seguem o compose: `Data` (as chaves WOPI e certificados), os logs e o cache de arquivos; as pastas de fontes e de arquivos de exemplo do compose ficam de fora. Medido (2026-12-19, na mão e pelo gerador do Quadlet): roda como root no namespace de usuário com `DropCapability=ALL` mais `CHOWN`, `DAC_OVERRIDE`, `SETGID`, `SETUID` e `NET_BIND_SERVICE` (o supervisord sobe o nginx, o PostgreSQL, o RabbitMQ e os serviços Node com os usuários próprios); sem `FOWNER` ele ainda sobe, mas o `sed` do script de início na página de boas-vindas falha (`preserving permissions … Operation not permitted`), então ela fica, seis ao todo. `KILL` não é preciso. `ReadOnly=true` não foi tentado: o script de início escreve dentro da imagem (configuração, fontes, o `AllFonts.js` gerado). Com `JWT_ENABLED=true` uma chamada sem assinatura a `/command` responde `{"error":6}`, que é a prova de que o secret vale. O primeiro início monta a lista de fontes (30 s aqui, até 3 minutos num disco mais lento), daí o período de início longo. `ALLOW_PRIVATE_IP_ADDRESS=true` está ligado porque quem chama está na tailnet e em outros contêineres.

### docspace

ONLYOFFICE DocSpace (as "Salas", "Arquivos" e "Formulários" da ONLYOFFICE são todos este mesmo produto), do compose `install/docker/standalone` do projeto (DocSpace 4.0.2): `docspace` (`docker.io/onlyoffice/apps`, tag `4.0.2.1`, todo o backend e a web num contêiner só, sob o supervisord), `docspace-mysql` (`mysql:8.3.0`, como o compose), `docspace-opensearch` (`docker.io/onlyoffice/opensearch:3.5.0`) e `docspace-docs` (Document Server `10.0.0.1`), numa rede própria (`docspace-net`). O compose de microsserviços (uns 25 contêineres, com Redis e RabbitMQ à parte) não é usado: o standalone é o padrão do projeto para um nó só. **Sem opção de instalação** (regra 22): o MySQL, o OpenSearch e o Document Server podem ser trocados por instâncias externas no compose, o que é outro tipo de instalação e não é oferecido. Medido (2026-12-19, na mão e pelo gerador do Quadlet): o **docspace** roda como root no namespace de usuário com `DropCapability=ALL` mais `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID` e `SYS_NICE` (o compose acrescenta só `SYS_NICE`; sem nenhuma o passo dos plugins morre em `cp: failed to preserve ownership … Operation not permitted`), e `Sysctl=net.ipv4.ip_unprivileged_port_start=0` para o nginx na porta 80, como os `sysctls` do próprio compose. Três armadilhas: (1) o resolvedor do nginx da imagem é `DNS_NAMESERVER=127.0.0.11`, o do Docker, então `/ds-vpath/` (os editores) responde 502 (`send() failed (111: Connection refused) while resolving, resolver: 127.0.0.11:53`) no Podman; a unit parte por um `/bin/sh -c` que define o `DNS_NAMESERVER` a partir do `/etc/resolv.conf` e então roda o `/docker-entrypoint.sh` da imagem; (2) o `DOCUMENT_SERVER_URL_EXTERNAL` precisa estar definido, mesmo vazio, ou o nginx morre em `unknown "document_server_url_external" variable` (o envsubst da imagem só preenche variáveis definidas); (3) o serviço Identity (Java) sai sem mensagem se `SPRING_PROFILES_ACTIVE=minified,stage` e as variáveis `JDBC_*` não estiverem definidas, o que o compose põe no ambiente do serviço. O `.env` inteiro do compose não é carregado: só o que os serviços leem está no `.env` do app. `ReadOnly=true` não foi tentado (supervisord, .NET, Node e Java escrevendo na imagem e em `/app/onlyoffice/data`). O **docspace-docs** é o Document Server como no app onlyoffice (seis capabilities, root no namespace), com `JWT_HEADER=AuthorizationJwt` e `JWT_IN_BODY=true` como o compose pede; tem segredo próprio, não o do app onlyoffice. O **docspace-mysql** aceita `ReadOnly=true` com `Tmpfs=/tmp` e `/var/run/mysqld`, `User=999:999` e nenhuma capability. O **docspace-opensearch** aceita `DropCapability=ALL` e `UserNS=keep-id:uid=1000,gid=1000` com a pasta de dados do usuário do host; o heap de 4 GB e o `memlock` do compose não são usados (um usuário rootless não consegue subir o limite de trava): o heap é de 1 GB. `ReadOnly=true` não foi tentado (o Elasticsearch, parecido, recusa; veja o diskover). Verificado de ponta a ponta (2026-12-19): o assistente do primeiro acesso pela API (`PUT /api/2.0/settings/wizard/complete`, com a senha em PBKDF2-SHA256 como as configurações dizem), o login, um `.docx` novo, a configuração do editor com um JWT que confere com o segredo compartilhado, e uma conversão docx→pdf pelo Document Server, que buscou o arquivo no app. Uns 4,4 GB de RAM em uso (MySQL 0,7, OpenSearch 1,5 com heap de 1 GB, Document Server 0,6, app 1,5). O portal não foi aberto num navegador, nem atrás do HTTPS da tailnet: o nginx dele repassa o `X-Forwarded-Proto`.

### passbolt

Passbolt Community Edition do `docker-compose-ce.yaml` do projeto (`5.19.0-1-ce`): o app e o MariaDB (`mariadb:10.11.20`, como o compose), numa rede própria (`passbolt-net`, alias `db`). Usa-se a variante de imagem `-non-root` (nginx na 8080, sem capability). **Sem opção de instalação** (regra 22): o compose é estas duas peças e o projeto só suporta MariaDB/MySQL e PostgreSQL pelas mesmas configurações; não há nada opcional para trocar. Medido (2026-12-19, à mão e pelo gerador do Quadlet): o **passbolt** aceita `DropCapability=ALL` e `UserNS=keep-id:uid=33,gid=33` (`www-data`), com `Tmpfs=/tmp` e `/run`; `ReadOnly=true` é recusado: o entrypoint escreve em `/etc/environment`, no diretório do GPG, em `/etc/passbolt/certs` e em `/var/log/passbolt`. As chaves GPG e JWT (`/etc/passbolt/gpg`, `/etc/passbolt/jwt`) são geradas no primeiro início em pastas do usuário do host: entram no backup junto com o banco, senão os dados cifrados dos usuários não podem ser lidos. O **passbolt-mariadb** aceita `ReadOnly=true` com `Tmpfs=/tmp` e `/run/mysqld`, `User=999` e nenhuma capability. O Passbolt só funciona por HTTPS (`APP_FULL_BASE_URL` é o endereço da tailnet); o health check manda `X-Forwarded-Proto: https` por isso. O primeiro administrador sai de um botão (`cake passbolt register_user`), que imprime o link de configuração; convites precisam de SMTP (`EMAIL_*`). A tag (`5.19.0-1-ce`) não é a release do GitHub (`v5.19.0`), então a versão é seguida no registry.

### formbricks

Formbricks do `docker/docker-compose.yml` do projeto (`6.3.1`): o app, o PostgreSQL (`pgvector/pgvector`, tag `1.0.0-pg18`: o `pg18` do compose, fixado), o Valkey, o SpiceDB (`authzed/spicedb:v1.57.1`), o Hub (`ghcr.io/formbricks/hub`) com o seu worker e o Cube (`ghcr.io/formbricks/cube:1.8.40-2`), numa rede própria (`formbricks-net`, aliases `postgres`, `redis`, `spicedb`, `hub`, `cube`). **Sem opção de instalação** (regra 22): o Formbricks v6 não inicia sem o SpiceDB (`AUTHZED_ENABLED=true`, `AUTHZED_CONSISTENCY=fully_consistent`), o Hub e o Cube (o `validate-env` lista as variáveis deles como obrigatórias), então nada pode ficar de fora; os perfis opcionais do compose (taxonomy, LLM local, `authzed-ops`) não são oferecidos. Os serviços de execução única do compose foram incorporados: o `formbricks-migrate` é o próprio script de início do app (ele migra antes de subir; o `SKIP_STARTUP_MIGRATION` do compose é para várias réplicas), o `hub-migrate` é um `goose ... up && river migrate-up` antes do `hub-api` no comando do Hub, o `spicedb-migrate` é um `ExecStartPre` da unit do SpiceDB (`datastore migrate head`) e o `authzed-db-bootstrap` é um script em `docker-entrypoint-initdb.d` do PostgreSQL que cria o papel e o banco `spicedb` no primeiro início. Medido (2026-12-19, à mão e pelo gerador do Quadlet): tudo aceita `DropCapability=ALL` e `ReadOnly=true`. **A ordem importa:** o app tem de migrar antes do Hub, porque o Prisma recusa um banco que já tem as tabelas do Hub (`P3005`, "the database schema is not empty"); por isso o Hub é `After=formbricks.service` e o app só tem `Wants=` nele. O executor de migrações do app escreve em `packages/database/.prisma-migrations` dentro da imagem: sem um `Tmpfs=` ali (`mode=1777`) ele falha sob `ReadOnly=true` com só `Schema migration batch failed` no log (o stderr do Prisma não aparece); o app usa `UserNS=keep-id:uid=1001,gid=101` (`nextjs`). O PostgreSQL (`User=999`) quer a pasta de dados do uid 999 (`podman unshare chown`), e a imagem pgvector 18 guarda os dados em `/var/lib/postgresql/18/docker`, então o volume é a pasta pai. A imagem do Cube é distroless (sem shell): o health check é um `CMD` com o JavaScript sem espaços, porque o Podman divide o `CMD` nos espaços e ignora as aspas (`Unterminated string constant`). O SpiceDB recebe a senha do banco por `PGPASSWORD`, não na URI, já que a imagem dele também não tem shell. O worker do Hub é verificado com `pgrep`. Verificado: os sete saudáveis, `/health` responde 200 e `/` redireciona para `/setup/intro`; uma pesquisa não foi criada no navegador. Uploads vão para uma pasta local (`uploads`); S3 se configura com `S3_*`.

### orcah-studio

Orcah Studio (antes Edit Mind) do `docker-compose.yml` do projeto (variante de CPU; a `cuda` não é oferecida): `orcah-studio` (o app web, `edit-mind-web`, porta 3745), `orcah-studio-jobs` (`edit-mind-background-jobs`, a fila BullMQ, porta 4000), `orcah-studio-ml` (`edit-mind-ml`, um servidor WebSocket na 8765 com Whisper, YOLO, DeepFace e BLIP), `orcah-studio-chroma` (`chromadb/chroma:1.3.5`), PostgreSQL (`16.16-alpine`, o 16 do compose) e Redis (`7.4.8-alpine`; o `redis:7` do compose), numa rede própria (`orcah-studio-net`, aliases `web`, `background-jobs`, `ml`, `chroma`, `postgres`, `redis`). **Sem opção de instalação** (regra 22): os seis são necessários; o modelo de linguagem (Ollama ou Gemini) é uma configuração no `.env`, não um container. **Fixado por digest**: o projeto publica só `latest` (e `main-<sha>`) nas três imagens, embora tenha releases no GitHub (0.40.1), então o digest é a fixação. Medido (2026-12-20, à mão e pelo gerador do Quadlet): as três imagens do projeto rodam como root no namespace de usuário com `DropCapability=ALL` e nenhuma capability adicionada, com a raiz gravável (`ReadOnly=true` e um `User=` não-root não foram tentados: as imagens não declaram usuário e o serviço de ML grava modelos e caches, então ficam no drop-all); o PostgreSQL e o Redis aceitam `ReadOnly=true`, `User=70` e `User=999`; o Chroma aceita drop-all, como root. A senha do banco não está no `.env`: o app e os jobs montam a `DATABASE_URL` no comando, a partir de um segredo. O serviço de ML não tem `curl`: o health check abre uma conexão TCP com Python, porque qualquer requisição HTTP recebe `426 Upgrade Required` (é um servidor WebSocket). **O primeiro início é lento:** o serviço de ML baixa cerca de 4,3 GB de modelos (Whisper `medium`, BLIP, YOLO, DeepFace) antes de escutar, 6 minutos aqui, por isso o período de início é 900 s; o container de jobs também baixa os modelos de embedding, e monta a pasta de modelos em `/ml-models` além de `/app/ml-models`, porque grava em `/ml-models/embedding-models`. A pasta de dados e a de mídia são `:z` (compartilhadas pelos três containers). Verificado: os seis saudáveis, a web responde 200; nenhum vídeo foi indexado.

**GPU não oferecida** (2026-12-23, GTX 1050 Ti): a `edit-mind-ml:latest-gpu` (7,4 GB de download, 14 GB em disco) traz o PyTorch 2.9.1+cu128,
compilado para `sm_70` em diante. Na Pascal (`sm_61`) o `torch.cuda.is_available()` continua verdadeiro, então o serviço escolhe a placa e
todo kernel falha (`cudaErrorNoKernelImageForDevice`); o Whisper pediria `int8_float16`, que o CTranslate2 não lista para esta placa. Não foi
testado numa Volta ou mais nova, então a indexação com e sem GPU e o `GPU_FRAME_DECODE` não foram medidos.

### netbox

NetBox do `netbox-community/netbox-docker` (imagem `netboxcommunity/netbox:v4.7-5.1.2`, a versão do NetBox e a do projeto docker na mesma tag, então a versão é seguida no registry): `netbox` (granian na 8080), `netbox-worker` (`rqworker`, mesma imagem), `netbox-postgres` (`postgres:18.4-alpine`, o `18-alpine` do compose) e dois Valkey (`9.1.1-alpine`; o `9.1-alpine` do compose): `netbox-valkey` para a fila (`--appendonly yes`) e `netbox-valkey-cache` para o cache (nada é guardado), numa rede própria (`netbox-net`, aliases `postgres`, `redis`, `redis-cache`). **Sem opção de instalação** (regra 22): o compose é estes cinco containers e o NetBox precisa do PostgreSQL; não há o que trocar. Medido (2026-12-20, à mão e pelo gerador do Quadlet): tudo aceita `DropCapability=ALL` e `ReadOnly=true` com `Tmpfs=/tmp`; os containers do NetBox rodam como o usuário `netbox` da imagem (`User=999`; o `netbox:root` do compose é o mesmo uid), com as pastas de mídia, relatórios e scripts dele e `:z` (compartilhadas pelo app e pelo worker). As senhas não estão no `.env`: o `configuration.py` do projeto lê `/run/secrets/<nome>` (`db_password`, `redis_password`, `redis_cache_password`, `secret_key`, `api_token_pepper_1`, `superuser_password`), então são segredos em arquivo com `target=` **relativo**; um `target=/run/secrets/...` absoluto falha numa raiz somente leitura (`crun: open ... /run/secrets/...: No such file or directory`), porque o Podman só cria a pasta `/run/secrets` para alvo relativo. O PostgreSQL lê `POSTGRES_PASSWORD_FILE`, e as units do Valkey tiram o `--requirepass` do arquivo por `sh -c` (as imagens são Alpine). **O primeiro início é longo:** as migrações (umas 250) e o índice de busca levam 4 minutos de CPU aqui, e um timeout de início de 240 s o matou no meio (ele retoma na tentativa seguinte), então o período de início é 420 s e o `TimeoutStartSec` é 600. O superusuário é criado no primeiro início a partir de `SUPERUSER_NAME`/`SUPERUSER_PASSWORD` (o segredo gerado é o login que a instalação mostra). Verificado: os cinco saudáveis, o formulário de login aceita a senha gerada (302 para `/`) e `/api/status/` responde; nenhum equipamento foi criado.

### piwigo

O Piwigo na build da linuxserver.io (`lscr.io/linuxserver/piwigo`, a única imagem de contêiner mantida do projeto; a versão segue a release do `docker-piwigo`, como `16.5.0-ls373`) com MariaDB (`mariadb:10.11.20`, alias `db`), numa rede própria (`piwigo-net`). **Sem opção de instalação** (regra 22): o Piwigo só suporta MySQL/MariaDB, e a build pede um servidor de banco separado. Medido (2026-12-20, à mão e pelo gerador do Quadlet): `User=0:0` com `UserNS=keep-id:uid=1000,gid=1000` e `PUID=1000`/`PGID=1000` (as pastas continuam do usuário, sem `podman unshare`); `PUID=0` (root no namespace, como os outros apps linuxserver daqui) faz o php-fpm se recusar a iniciar (`[pool www] please specify user and group other than root`), igual ao diskover. `DropCapability=ALL` mais `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `NET_BIND_SERVICE`, `SETGID` e `SETUID` (s6 e nginx na porta 80). `ReadOnly=true` não foi tentado (as builds linuxserver gravam na imagem). O MariaDB aceita `ReadOnly=true`, `Tmpfs=/tmp` e `/run/mysqld`, `User=999` e nenhuma capability. A senha do banco é o segredo gerado, mostrado na instalação: ela é digitada uma vez no instalador do Piwigo (servidor `db`, usuário `piwigo`, banco `piwigo`), que também pede o administrador. Verificado: os dois saudáveis, o instalador aceitou o banco e criou as 35 tabelas, e a página da galeria responde; nenhuma foto foi enviada.

### projectsend

O ProjectSend na build da linuxserver.io (`lscr.io/linuxserver/projectsend`, a imagem de contêiner do projeto; a versão segue a release do `docker-projectsend`, como `r2098-ls13`) com MariaDB (`mariadb:10.11.20`, alias `db`), numa rede própria (`projectsend-net`). **Sem opção de instalação** (regra 22): o ProjectSend só suporta MySQL/MariaDB. Medido (2026-12-20, à mão e pelo gerador do Quadlet): o mesmo do piwigo: `User=0:0` com `UserNS=keep-id:uid=1000,gid=1000` e `PUID=1000`/`PGID=1000` (o php-fpm recusa `PUID=0`), `DropCapability=ALL` mais seis capabilities, `ReadOnly=true` não tentado; o MariaDB aceita `ReadOnly=true`, `User=999`. O instalador tem três etapas e a primeira pede dois cliques: o formulário do banco com **Check** (não grava nada), depois **Start** (grava o `sys.config.php`, que a imagem liga a `/config/projectsend`, então sobrevive a uma recriação), depois o formulário do site e do administrador. A senha do banco é o segredo gerado mostrado na instalação. Verificado: os dois saudáveis, o instalador foi até `install-success` por HTTP (30 tabelas) e a página inicial responde 200; nenhum arquivo foi compartilhado.

### pydio-cells

Pydio Cells do compose `tools/docker/compose/basic` (e `multibind`) do projeto: `pydio-cells` (`docker.io/pydio/cells:5.1.2`) e `pydio-cells-mysql` (`mysql:8.4.13`, a versão que os outros apps daqui usam; o compose tem `mysql:8`), numa rede própria (`pydio-cells-net`, alias `mysql`). **Linha de versão:** a release "latest" do GitHub é a `v4.4.19` (a linha de manutenção), mas a tag `latest` do Docker é a `5.1.2`, assim como a do compose; aqui se usa a 5 e se seguem as tags `5.x` do registry (`upstream = registry:`). **Sem opção de instalação** (regra 22): o compose é estes dois containers (as outras variantes do projeto acrescentam MongoDB, etcd, um proxy ou HA, que são outras implantações). A instalação sem interação é o `CELLS_INSTALL_YAML` do projeto: o `install.yml.tpl` (na pasta do app, copiado uma vez para o host, montado só para leitura) tem os sites, o admin e o banco, com os marcadores `@PYDIO_URL@`, `@ADMIN_PASSWORD@` e `@DB_PASSWORD@` que o comando do container preenche com `sed` em `/tmp/install.yml`, a partir do `.env` e dos segredos, então nenhuma senha fica em arquivo parado. **Dois endereços (dois sites):** o Cells monta os links a partir do `reverseproxyurl` de cada site, então o nome da tailnet é o site da 8080 e `http://localhost:8350` o site da 8081 (publicado como 8350, para recuperação na própria máquina); outro nome pede outro site. Medido (2026-12-20, à mão e pelo gerador do Quadlet): os dois containers aceitam `DropCapability=ALL` e `ReadOnly=true` (o Cells com `Tmpfs=/tmp` e os dados em `/var/cells`, como root no namespace de usuário; a imagem roda como root e não declara usuário); o MySQL com `Tmpfs=/tmp` e `/var/run/mysqld`, `User=999:999`. O `wget` da imagem é o do BusyBox: `--max-redirect` não existe, então o health check é um `wget -q -O /dev/null` simples. **O primeiro início instala o Cells** (banco, índices, serviços): uns 90 segundos aqui, por isso o período de início é 240 s. Verificado: os dois saudáveis, os dois sites respondem 200 e a senha de admin gerada obtém um token de sessão da API do frontend; nenhum arquivo foi enviado e a instalação não foi aberta no navegador.

### libredesk

Libredesk do `docker-compose.yml` do projeto (`v2.10.0`): `libredesk` (`docker.io/libredesk/libredesk`, o binário único em Go, porta 9000), `libredesk-postgres` (`postgres:17.12-alpine`, o `17-alpine` do compose) e `libredesk-redis` (`redis:7.4.8-alpine`, o `7-alpine` do compose), numa rede própria (`libredesk-net`, aliases `db` e `redis`). **Sem opção de instalação** (regra 22): o compose é estes três e o Libredesk precisa do PostgreSQL e do Redis. O comando do projeto (`--install --idempotent-install`, `--upgrade` e depois o servidor) é o `sh -c` do container, então o esquema é criado e atualizado a cada início. **Sem `config.toml`:** as configurações vêm de variáveis `LIBREDESK_*` (dois sublinhados valem um ponto: `LIBREDESK_DB__HOST`), que o binário lê por cima do `config.toml` da própria imagem; os três segredos (senha do banco, a chave de criptografia de 32 caracteres e a senha do usuário de sistema) são segredos `type=env`, então nenhum fica em arquivo parado. Medido (2026-12-20, à mão e pelo gerador do Quadlet): os três aceitam `DropCapability=ALL` e `ReadOnly=true` com `Tmpfs=/tmp` (o Libredesk como root no namespace de usuário, com a pasta de uploads como único volume; PostgreSQL `User=70`, Redis `User=999`). **A senha do usuário de sistema precisa ser forte** (10 a 72 caracteres com maiúscula, minúscula, dígito e caractere especial), senão o binário para no início com `system user password is not strong`: o segredo gerado é `Ld1!` mais 20 dígitos hexadecimais. O login é o usuário `System` (o e-mail dele é a string `System`). Verificado: os três saudáveis, a página inicial responde 200 e o login pela API com a senha gerada devolve o usuário; nenhuma caixa de entrada foi configurada.
