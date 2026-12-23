# Auto-update

Nada neste repositório atualiza sozinho. Toda imagem é fixada — numa tag de
versão, ou num digest onde o projeto não publica versão (monica, os
toolboxes do Arch e do Fedora, mdrop, duas do immich) — e o `check.py` recusa
unit com `AutoUpdate=` ou com tag flutuante (`latest`, `main`, um major sozinho
como `16` ou `17-alpine`). Regra 9 das [convenções](./convencoes.md).

## Onde a versão vive

A imagem do próprio app que acompanha uma release do GitHub **não tem tag no repositório**:

```
# apps/memos/memos.container
Image=docker.io/neosmemo/memos
# apps/memos/app.json, under "units"
"memos": { "image": "{version}" }              # ou v{version}, {version}-alpine, {version:2} ...
```

O `qh` preenche o formato com a última release quando instala, e grava o resultado onde só
aquele host enxerga — um drop-in do Quadlet, `memos.container.d/10-image.conf`, com um
`Image=repo:tag@sha256:...` e uma linha `# was:` com a que ele trocou. O host continua rodando uma versão
fixa e conhecida, e o `systemctl cat memos` a mostra; o repositório nunca precisa de bump por ela. O digest é o do que foi
baixado (o índice multi-arquitetura): uma tag pode ser reescrita no registry, o digest não, então um reinício em outro dia
roda os mesmos bytes. Um pin escrito antes disso tem só a tag, até a próxima mudança de versão.

```bash
qh <app> --update --apply            # recopia a unit; mantém a versão fixada no host
qh <app> --update --latest --apply   # também leva cada imagem à última release
qh <app> --update --latest --major --apply   # ...inclusive um salto para um major novo
qh-updates --host                    # o que roda aqui, contra o que o upstream lançou
```

Um salto de major fica retido a menos que você diga: as notas da release se leem antes (veja
abaixo). Um host instalado antes de as versões saírem do repositório continua rodando o que
rodava: o primeiro `--update` grava no drop-in a tag que acha na unit instalada. Para voltar,
ponha a tag que quer no `Image=` do drop-in e reinicie.

O que mantém a tag na unit — e se muda por um commit — é a imagem que NÃO é a release do
próprio app: banco ou cache fixado no que o compose do app valida (`upstream` com
`compose:` ou `-`), imagem de distro acompanhada pelo registry (`registry:`) e tudo o que é
fixado por digest.

```bash
qh-updates                     # o que está atrasado, contra a página de releases de cada projeto
qh-updates --bump --apply      # para essas: reescreve o Image=
qh <app> --update --apply      # leva para o host
```

## Por que nada atualiza sozinho

- **A versão no host é a versão no repositório.** Com tag fixa, a unit e o
  README dizem o que está rodando. Com `latest` a resposta é o que foi publicado
  por último, num momento que ninguém escolheu.
- **Quem decide o que a tag flutuante significa é o projeto.** O `latest` do
  gluetun é construído do branch principal, não das releases: passar para a
  `v3.41.3` mudou o build, não só o nome. O `16` do Postgres anda a cada versão
  menor.
- **Algumas atualizações precisam ser lidas antes.** Migração de schema sem
  volta, variável renomeada, um padrão que apaga dados — o Gitea 28 remove
  execuções de Actions com mais de 400 dias se ninguém disser o contrário. As
  notas da release são lidas antes do bump, não depois de o container ter subido
  nele.
- **O rollback nunca foi rede de proteção.** O `AutoUpdate=registry` só volta
  um container cujo healthcheck falha; um app que sobe e fica errado em silêncio
  continua na versão nova.

## Só num host

O repositório não traz isso. Um host que queira para um serviço edita a própria
cópia da unit — tag flutuante mais `AutoUpdate=registry`, e
`systemctl --user enable --now podman-auto-update.timer` uma vez — e o
`qh <app> --update` mostra essa edição antes de sobrescrevê-la.

## Seguido de propósito

Algumas imagens não estão na última release, e não por acaso:

- **karakeep-meilisearch** está fixado na versão que o `docker-compose` do próprio karakeep valida, não na do
  upstream do Meilisearch. Um Meilisearch mais novo pode pedir uma reindexação que o app não conhece.
- **any-sync-bundle-mongo44** fica no MongoDB 4.4 de propósito: é a versão para CPU sem AVX (a 5.0 em diante exige), que o compose
  do projeto mantém como alternativa comentada. O `upstream` é `-`: não há versão mais nova a seguir.
- **zabbix-postgres** fica na major que o compose oficial valida, não no Postgres mais novo: uma major do banco é
  uma migração à parte.
- **paperless-ngx-postgres** (a opção PostgreSQL) fica na major que o compose `postgres-tika` oficial valida (18), na
  variante Alpine, pelo mesmo motivo do zabbix-postgres.
- **linkwarden-postgres** e **linkwarden-meilisearch** ficam no que o `docker-compose` oficial valida (PostgreSQL 16, Alpine;
  Meilisearch v1.13.3), e não no mais novo de cada um: uma major do banco é uma migração à parte, e um Meilisearch mais novo
  pode pedir uma reindexação que o app não conhece.
- **docmost-postgres** e **docmost-redis** ficam nas majors que o `docker-compose` oficial valida (PostgreSQL 18, Redis 8): uma major
  do banco é uma migração à parte.
- **wikijs-postgres** fica na major que o compose de desenvolvimento do próprio projeto usa (PostgreSQL 18; o app pede 17 ou mais
  novo): uma major do banco é uma migração à parte.
- **firefly-iii-mariadb** e **firefly-iii-cron** ficam no que o `docker-compose` do próprio projeto usa (a linha LTS do MariaDB, aqui a `11.8`;
  o `alpine` do cron): uma major do banco é uma migração à parte. **ghostfolio-postgres** fica no PostgreSQL 15, a major que o compose dele valida.
- **nocodb-postgres** e **nocodb-redis** ficam nas majors que o `docker-compose` de produção do projeto valida (PostgreSQL 17, Redis 7): uma major
  do banco é uma migração à parte.
- **penpot-postgres**, **penpot-valkey** e **penpot-mailpit** ficam no que o `docker-compose` do projeto entrega (PostgreSQL 15, Valkey 8.1, Mailpit v1, aqui fixados em `15.20-alpine`, `8.1.12` e `v1.34.1`): o banco não muda de major sem dump e restauração, e o Valkey e o Mailpit seguem o compose.
- **librechat-mongodb**, **librechat-meilisearch** e **librechat-vectordb** ficam no que o `docker-compose.yml` do projeto entrega (MongoDB 8.0.20, Meilisearch v1.35.1 e PostgreSQL 15 com pgvector 0.8.0): salto de major do banco exige dump e restauração, e o pgvector tem de casar com o major do Postgres. **librechat-admin-panel** e **librechat-rag-api** são fixados à mão (`1.1.0`, `v0.9.1`) porque o compose usa `latest` nos dois.
- **invoiceninja** (nginx), **invoiceninja-mysql** e **invoiceninja-redis** ficam no que o compose do `dockerfiles` do projeto entrega (nginx, MySQL 8 e Redis; aqui fixados em `1.30.8-alpine-slim`, `8.4.13` e `8.12.0-alpine`): um major do MySQL exige dump e restauração. A imagem do app segue a release.
- **kimai-mysql** fica na linha do MySQL que o compose do projeto usa (8.x; fixado em `8.4.13`, o LTS depois do `8.3` do compose): um major exige dump e restauração. A imagem do app segue a release (a oficial por padrão, a da linuxserver.io se escolhida).
- **romm-mariadb** fica na linha do MariaDB que os outros apps daqui usam (`11.8`; o compose do projeto diz `latest`): um major exige dump e restauração. A imagem do app segue a release.
- **listmonk** está fixado na v6.2.0, a última release estável: a "latest" do GitHub aponta para uma beta da 7.0.0 que não está marcada como pré-release. **listmonk-postgres** fica na major que o compose oficial valida (PostgreSQL 17, Alpine).
- **chatwoot-postgres** e **chatwoot-redis** seguem o compose oficial (PostgreSQL 16 com pgvector, Redis); **twenty-postgres** e **twenty-redis** também (PostgreSQL 16, Redis 8). O **twenty** leva a tag na unit: a release "latest" do GitHub lá costuma ser a do SDK (`sdk/v...`).
- **plane-postgres**, **plane-redis**, **plane-rabbitmq** e **plane-minio** ficam no que o `docker-compose` do Plane distribui (PostgreSQL 15.7, Valkey 7.2.11, RabbitMQ 3.13.6 e `pgsty/silo` por digest): atualizar junto com o que esse compose disser.
- **seafile** fica na linha **13.0** (o `latest` da documentação do projeto); a 14.0 já saiu e tem um compose um pouco diferente, então é um passo deliberado, com as notas da versão e um backup. **seafile-mariadb** fica no `10.11` do compose, e **seafile-redis** acompanha o Redis que os outros apps daqui usam.
- **planka-postgres** fica no PostgreSQL 16 (o do compose), **umami-postgres** no 15 (o do compose), **mattermost-postgres** no 18 (o `POSTGRES_IMAGE_TAG` do compose) e **odoo-postgres** no 17, porque o Odoo 20 exige 16 ou mais novo (a documentação da imagem ainda mostra 15): um major do PostgreSQL exige dump e restauração. **wordpress-mysql** fica no MySQL 8.4 (LTS). **odoo** e **wordpress** mantêm a tag na unit (a build com data do Odoo no registry e a tag `-apache` do WordPress), então andam com `qh-updates --bump`.
- **postiz-redis** segue o Valkey, não o Redis 7.2 do compose do Postiz, então não há compose para comparar; o
  registry é a referência, pegando o Valkey mais novo na mesma tag com sufixo Alpine.
- **anki** não tem imagem oficial. A usada é construída do Dockerfile do repositório do Anki por um terceiro, no
  calendário dele, então fica atrás das releases do Anki; a lista de tags do registry é a referência.
- **toolbx-arch** só tem `latest`, então é fixado por digest e movido na mão; o **toolbx-fedora** usa
  `registry:latest`, porque o Fedora numera também os prereleases e publica a release estável, a ramificada e o
  rawhide lado a lado, então o maior número não é o estável.
- **diskover** está fixado na build `v2.3.5-ls253`, a última da imagem da linuxserver.io em Python 3.12: a partir da `ls254` o indexador morre no
  Python 3.14 (o `pkgutil.get_loader` sumiu). `upstream` é `-`; só suba quando a imagem voltar a funcionar. **diskover-elasticsearch** fica no 8.x, a
  única major que o Diskover aceita.
- **baikal** usa a imagem da comunidade `ckulka/baikal` `0.10.1-nginx`: ela para no Baikal 0.10.1 enquanto a última do próprio Baikal é a 0.13.1, e não
  há imagem mais nova para acompanhar. `upstream` é `-`.
