# Convenções

Para acrescentar ou mudar um serviço aqui — não para instalar um. Seis destas
regras são citadas nas mensagens de erro do `check.py` (1, 7, 12, 13, 14, 18),
que é para isso que a numeração serve. Para instalar e operar, ver
[Instalando e operando](./instalacao.md).

As 24 regras deste repositório, cada uma com o caso real que a originou.
São o que o [`check.py`](../../check.py) confere automaticamente onde dá.

Regras a seguir em qualquer serviço novo neste repositório (verificado no Podman 6.1.4 —
toda unit daqui é gerada pelo Quadlet dele, e a 6.0 removeu cgroups v1, CNI e
slirp4netns, nenhum dos quais este repositório pedia; a regra 23 diz o que isso significa).

### 1. Nome de arquivo único em todo o repositório

O Quadlet nomeia a unit gerada pelo *basename* do arquivo, mesmo entre
subpastas diferentes de `~/.config/containers/systemd/`. Prefixar todo
arquivo com o nome do app: `any-sync-bundle-net.network`.

### 2. Secrets são imperativos

Extensões reconhecidas pelo Quadlet: `.container .volume .network .build
.pod .kube .artifact .image`. Fluxo de secret:

```bash
mkdir -p ~/.config/containers/secrets/<app>
echo -n "valor-secreto" > ~/.config/containers/secrets/<app>/senha.txt
chmod 600 ~/.config/containers/secrets/<app>/senha.txt
podman secret create <app>-senha ~/.config/containers/secrets/<app>/senha.txt
```

```ini
Secret=<app>-senha,target=/run/secrets/senha
```

### 3. `.network`: a chave é `NetworkName=`

```ini
[Network]
NetworkName=<app>-net
```

`Driver=bridge` é o default do Podman, só declarar se quiser deixar
explícito.

### 4. Units geradas por Quadlet: só `start`/`stop`/`restart`/`status`

O `[Install]` já é aplicado na hora da geração.

```bash
systemctl --user daemon-reload
systemctl --user start|stop|restart|status <nome>   # .service é opcional aqui
```

### 5. `Network=`/`Volume=` apontando pra outro arquivo Quadlet já injeta a dependência

```ini
Network=meu-app.network
```

adiciona `Requires=meu-app-network.service` + `After=` automaticamente no
service gerado — não declarar de novo em `[Unit]`.

### 6. Diretórios de bind mount precisam existir antes do primeiro start

`mkdir -p` todo caminho usado em `Volume=` antes de subir o serviço.

### 7. `$` em `HealthCmd` usa escape duplo

```ini
HealthCmd=CMD-SHELL test $$(comando) -eq 1
```

### 8. `Requires=` propaga parada

Parar/reiniciar uma dependência também para quem a requer. Se a
dependência falhar nessa janela, quem dependia dela não volta sozinho —
subir manualmente depois.

### 9. Toda imagem é fixada; nada atualiza sozinho

Tag de versão, ou digest onde o projeto não publica versão. Nada de `latest`,
`main`, major sozinho (`16`, `17-alpine`) nem `AutoUpdate=`: o `check.py` recusa
todos.

A exceção é a imagem do próprio app que acompanha uma release do GitHub: a unit traz
`Image=repo` **sem tag**, o `app.json` diz como é uma tag (`units.<unit>.image`,
`v{version}`), e o `qh` fixa a última release **no host**, num drop-in do Quadlet. O host
continua rodando uma tag fixa e conhecida; o repositório só nunca precisa do bump. O
`qh <app> --update --latest` a muda (um major novo exige `--major`). O resto — banco ou
cache fixado no que o compose do app valida, imagem por digest — mantém a tag na unit, e
o bump é um commit. O porquê, e como um host pode ligar na própria cópia:
[auto-update](./auto-update.md).

### 10. `PublishPort=` não abre firewall

Porta liberada no firewall do host (`firewalld`/`ufw`/`iptables`) é passo
separado.

### 11. Créditos ao projeto original

Toda pasta de serviço baseado em outro projeto o credita linkando-o: `docs` é a
documentação do projeto, e o repositório vem da imagem (ou de `source`); o painel mostra os
dois. Um fork diz isso nas `notes` dele.

### 12. `Label=`/valores com espaço precisam de aspas

```ini
Label=example.description="Publica containers na tailnet automaticamente"
```

Sem aspas, o Quadlet corta o valor no primeiro espaço (vira só
`Publica`) — sem erro, sem aviso.

### 13. `HealthCmd` com `localhost`: usar `127.0.0.1`

Em `/etc/hosts` do container, `localhost` resolve pra IPv4 (`127.0.0.1`)
**e** IPv6 (`::1`). Se o processo só escutar em IPv4, um cliente que
prefira IPv6 (`wget`, `curl` sem `-4`) recebe "Connection refused" mesmo
com o serviço no ar — testar com o IP explícito evita o problema.

```ini
HealthCmd=CMD-SHELL wget -q --spider http://127.0.0.1:3000/ || exit 1
```

### 14. `Notify=healthy` exige `HealthCmd` no Quadlet, mesmo com HEALTHCHECK na imagem

Uma imagem já ter `HEALTHCHECK` embutido no Dockerfile não basta —
`Notify=healthy` sem `HealthCmd=` declarado no `.container` falha sempre
com `sdnotify policy "healthy" requires a healthcheck to be set`. Repetir
o mesmo comando da imagem em `HealthCmd=` resolve.

**Escreva o comando de modo que o Podman 5.4 e o 6 leiam igual.** `CMD /bin/x flag`
para palavras simples; lista **sem** `"CMD"` (`["pgrep", "-f", "a b"]`) quando um
argumento tem espaço ou aspas. A forma `CMD` é partida a cada espaço e mantém as
aspas, e o Podman 5.4 não interpreta lista que começa com `"CMD"`. Lista de um item
só roda por um shell. O `check.py` recusa os dois erros.

### 15. `Secret=nome,type=env,target=VAR` — segredo como env var, não arquivo

```ini
Secret=minha-app-senha,type=env,target=POSTGRES_PASSWORD
```

Alternativa ao `target=/caminho` (monta arquivo) quando o app espera a
variável de ambiente diretamente, não um arquivo em `/run/secrets/`. Segue
a mesma regra 2 — o secret precisa existir antes via `podman secret
create`.

### 16. Container que precisa ler volumes de outros containers: `SecurityLabelDisable=true`

```ini
SecurityLabelDisable=true
```

Todo volume deste repositório usa `:Z` (rótulo SELinux **privado**,
exclusivo do container dono). Um container terceiro tentando ler esses
caminhos — mesmo só com `:ro` — toma `Permission denied`, porque `:Z` é
exclusivo por design. Ferramentas que precisam enxergar dados de vários
containers ao mesmo tempo (ex.: backup, ver [zerobyte](../../apps/zerobyte))
precisam desligar a confinação SELinux pra esse container específico.
Trade-off consciente, não usar por padrão.

**Duas units que compartilham uma pasta usam `:z`, não `:Z`.** O rótulo privado é
privado por container: cada um que sobe reetiqueta o caminho com as próprias
categorias, e o que subiu antes perde o acesso. Medido — dois containers numa
pasta com `:Z`, o primeiro lê, o segundo sobe, o primeiro recebe
`Permission denied`. Foi assim que o antigo media-stack (hoje treze apps independentes) montava `${MEDIA_DATA_DIR}` em
nove units, e só o último a subir enxergava a mídia; as duas units do authentik
e as duas do beszel compartilhavam uma pasta do mesmo jeito. O `:z` é o rótulo
compartilhado: continua confinado, legível pelos containers, e não obriga a
reetiquetar uma biblioteca inteira a cada start. O `check.py` reprova caminho
compartilhado ou aninhado montado com `:Z`.

**Montar o socket do próprio Podman é outro caso, e o `:z` não cobre.** O
rótulo cai no arquivo, mas o processo do container continua `container_t`, que
a política não autoriza a falar com o runtime. O serviço sobe, o health check
passa, e ele não enxerga container nenhum:

```
permission denied while trying to connect to the docker API at
unix:///var/run/docker.sock
```

Medido em openSUSE MicroOS com SELinux enforcing: só `:z` é negado,
`label=disable` funciona, e `label=type:container_runtime_t` funciona **com o
SELinux seguindo enforcing**. Então as units que montam o socket declaram o
tipo estreito:

```ini
SecurityLabelType=container_runtime_t
```

Prefira-o ao `SecurityLabelDisable=true` aqui: este é um container que, por
definição, tem a API que controla todos os outros — tirar o confinamento
inteiro é o caminho errado. Sete units montam o socket e levam a diretiva:
`authentik-worker`, `beszel-agent`, `beszel-agent-nvidia`, `dozzle`, `homepage`, `tsdproxy` e `wud`.
Em host sem SELinux a diretiva é inócua, e em host cuja política já rotula o
socket como `container_file_t:s0` sem categorias a falha nem aparece — que é
justamente por que vale registrar: encontrá-la depende da distribuição.

O modo de falhar é a parte a lembrar. Um `Notify=healthy` passando enquanto o
serviço é incapaz de fazer o que existe para fazer é pior que um crash, porque
nada no `systemctl status` diz isso.

### 17. Mexer manualmente em arquivo criado por container: `podman unshare`, não `sudo`

Rootless Podman mapeia os uids internos do container pra uma faixa de
uids "fantasma" no host (via user namespace, configurado em
`/etc/subuid`/`/etc/subgid`). Um arquivo criado pelo container num bind
mount pertence a esse uid mapeado (ex.: `100100`), não ao seu usuário
(`1000`) — `cp`/`mv`/`rm` direto dá `Permission denied`, porque pro
sistema de arquivos vocês são usuários completamente diferentes.
`sudo` não resolve (troca pra root real, que também não é dono). O
comando certo roda dentro do mesmo namespace que o Podman usa:

```bash
podman unshare mv origem destino
podman unshare rm caminho/arquivo
podman unshare ls -la caminho/
```

Qualquer comando de manipulação de arquivo (`mv`, `cp`, `chown`, `rm`...)
pode ser prefixado com `podman unshare` quando o alvo está dentro de
`volumes/` e pertence ao container, não a você.

**Copiar um arquivo novo *pra dentro*** (não só mover o que já existe)
precisa de um passo a mais — testado na prática: `podman unshare cp`
copia certo (dá acesso de escrita na pasta), mas o arquivo novo fica com
o **seu** uid, diferente dos vizinhos. Ajustar o dono depois, usando
`--reference` pra não precisar adivinhar o número do uid mapeado (varia
por serviço):

```bash
podman unshare cp /origem/arquivo.txt ~/.config/containers/volumes/<app>/<pasta>/
podman unshare chown --reference="$HOME/.config/containers/volumes/<app>/<pasta>/algum-arquivo-existente" \
  ~/.config/containers/volumes/<app>/<pasta>/arquivo.txt
```

### 18. `Label=` não aceita barra invertida no valor

Diferente do `$$` da regra 7 (que é sobre o systemd expandir `$`), aqui
quem recusa é o **parser do próprio Quadlet**: qualquer `\` dentro do
valor de um `Label=` (ex.: uma regex com `\d`, `\.`) faz a linha inteira
ser descartada — `quadlet-generator: unsupported escape char` no
journal, sem erro visível em `systemctl cat` nem em `podman inspect`
(o label simplesmente não existe no container, como se a linha nunca
tivesse sido escrita). Não tem escape que resolva — nem `\\` nem aspas
em volta do valor. Reescrever sem barra invertida: `[0-9]` no lugar de
`\d`, `.` sem escapar (aceitável em regex de filtro, não crítica).

Uma armadilha vizinha, do systemd e não do Quadlet: **`%` num valor de
`Label=`** é especificador, e um que ele não resolve impede a unit de carregar
por inteiro — `Failed to resolve unit specifiers`. Porcento literal é `%%`, e o
`?color=%23888888` de uma URL do iconify vira `?color=%%23888888`; o container
continua vendo `%23`.

### 19. Uma variável só, pra várias units: `~/.config/environment.d/*.conf`

Quando vários `.container` diferentes precisam apontar pro **mesmo**
path variável (ex.: uma raiz de mídia compartilhada entre vários
serviços — ver [jellyfin](../../apps/jellyfin) e [sonarr](../../apps/sonarr)), dá pra evitar editar
cada arquivo com o path hardcoded usando uma variável de ambiente do
systemd, não um `EnvironmentFile=` comum: `EnvironmentFile=` só injeta
env var *dentro do container*, tarde demais pra afetar como o Quadlet
resolve `Volume=`. O mecanismo certo é o `environment.d(5)` do próprio
systemd — `~/.config/environment.d/*.conf` define variáveis pro
ambiente do *manager* `systemd --user` inteiro, e essas variáveis ficam
disponíveis pra expansão `${VAR}` em `Volume=`/`Environment=` de
qualquer unit desse usuário:

```bash
mkdir -p ~/.config/environment.d
cat > ~/.config/environment.d/minha-app.conf <<EOF
MEU_PATH=/caminho/real
EOF
systemctl --user daemon-reload   # obrigatório — sem isso a variável
                                  # nova não existe pro manager ainda
```

```ini
Volume=${MEU_PATH}:/algo:Z
```

Testado na prática: `systemctl cat` mostra `${MEU_PATH}` literal (é só
o texto do arquivo, sem substituição) — o que confunde, parece que não
funcionou — mas `podman inspect` do container já reflete o path
resolvido de verdade, porque a expansão acontece no `ExecStart=` gerado,
na hora que o systemd de fato inicia o processo, não na hora de gerar o
arquivo. Testar com `podman inspect <container> --format
'{{json .Mounts}}'`, não confiar só no `systemctl cat`.

**Funciona em `Environment=` e `Label=` também, não só em `Volume=`** — uma unit que
precisa saber o próprio endereço público usa `${TAILNET}` por isso (o postiz faz):

```ini
Environment=MAIN_URL=https://postiz.${TAILNET}.ts.net
```

```bash
echo "TAILNET=meu-tailnet" > ~/.config/environment.d/tailnet.conf
systemctl --user daemon-reload
```

Mantém o repo publicável sem expor o nome da tailnet, e sobrevive a
`wget` de unit atualizada — diferente de editar o valor direto no
arquivo, que o próximo download sobrescreve. **Variável não definida
expande pra string vazia, em silêncio** (`https://meu-app..ts.net`) —
conferir com `podman inspect` depois de definir.

### 20. Hardening (`ReadOnly`/`DropCapability`): testar o app, não o container

Aplicar sem testar:

```ini
PidsLimit=256
NoNewPrivileges=true
```

O `check.py` cobra esses dois e o `DropCapability=ALL` como erro; a unit que não pode aceitar um diz por quê com
`# check: ignore no-new-privileges|drop-capability|pids-limit <motivo>` (os apps de VM, as imagens `--privileged` e a
`beszel-agent-nvidia`, sem medir por falta de GPU).

256 sobra em quase tudo aqui; o Postiz (197 threads em repouso, pico de 202)
usa 512 e o Frigate (cerca de 380 com uma câmera) usa 1024. Para um app Node com vários workers, leia o `pids.current`
antes de copiar o número.

O `check.py` avisa quando uma unit está sem `NoNewPrivileges=true`. Por não
custar nada, é justamente a que ninguém nota faltando: 54 units haviam
derivado sem ela, 16 delas já com `ReadOnly` e `DropCapability=ALL` — a trava
mais barata ausente nos containers mais fechados. Quem de fato não aceita
dispensa a regra na própria unit, com o motivo; o `proxmox` faz isso, porque
`no-new-privileges` contradiz o `--privileged` sem o qual ele não sobe.

Depois testar, nesta ordem, parando no primeiro que o app recusar:

1. `DropCapability=ALL` — o log diz o que falta (`chown: Operation not
   permitted` → `AddCapability=CHOWN`). Porta abaixo de 1024 dentro do
   container precisa de `NET_BIND_SERVICE`.
2. `ReadOnly=true` + `Tmpfs=/tmp:size=64M` — quebra quando o entrypoint
   reescreve config no start, ou quando o init precisa de `/run`.
3. `User=<uid não-zero>` — o de maior impacto e o que mais quebra. Exige
   `podman unshare chown -R <uid>:<uid> <volume>`, e não funciona em imagem
   que faz `chown`/`usermod` no start.

**Container rodando não é o teste.** Exercitar o app:

```bash
podman run -d --name t --read-only --tmpfs /tmp --cap-drop=ALL <imagem> ...
sleep 14
podman exec t curl -sf -o /dev/null -w "%{http_code}" http://127.0.0.1:<porta>/
podman rm -f t
```

Dimensionar o `Tmpfs`: sem `size=` o kernel dá metade da RAM. 64M basta pra
quem só usa `/tmp` de passagem; medir com `podman exec <app> df -h /tmp` sob
uso real antes de aumentar.

`Secret=` montado como arquivo não convive com `ReadOnly=true` — usar
`type=env`.

`UserNS=` não é hardening. Ele só decide o dono dos arquivos em bind mount.
A documentação do Podman indica `--userns=keep-id:uid=U,gid=G` para isso: o usuário do host é mapeado para `U:G` lá dentro, então os arquivos que o app grava nas pastas dele são desse usuário e podem ser lidos e editados sem `podman unshare`. Um app que roda como usuário fixo não-root numa pasta com a qual a pessoa trabalha usa `UserNS=keep-id:uid=U,gid=G` *no lugar de* `User=U:G` (o motor não faz `chown` numa pasta assim). Bancos de dados e units que rodam como root mantêm o uid próprio, já que ninguém edita as pastas deles.

**Ao testar via systemd**: rodar `systemctl --user reset-failed <app>` antes de
cada tentativa. Cinco falhas seguidas batem no rate limit, e daí todo start
falha — inclusive o que funciona.

### 21. Nem tudo vira Quadlet: software que precisa *ser* o host na rede é pacote do sistema

A pergunta que decide: **este software precisa de identidade isolada (porta,
dados e rede próprios), ou precisa ser indistinguível do host na rede — mesmo
hostname, mesma tabela de rotas, integrado ao DNS que os outros processos do
host usam?** No primeiro caso, Quadlet como sempre. No segundo, o pacote da
distribuição.

O caso concreto aqui é o **Tailscale como identidade do host** — não um app
publicado atrás de um proxy, que é outra coisa e continua Quadlet. Rodar o
`tailscaled` num container com `--network=host` compartilha a interface de rede
(SSH pela tailnet funciona), mas **não** compartilha os namespaces de D-Bus e
mount: o container não consegue se integrar ao `systemd-resolved` do host, e o
MagicDNS quebra para os processos do próprio host. Outros peers continuam
resolvendo o nome desta máquina; o que quebra é a resolução *saindo* dela.

Instalar o pacote resolve: integração nativa com o `systemd-resolved` e com as
rotas, ao custo de um reboot nas distribuições que exigem.

### 22. Serviço com banco: o padrão é como o projeto distribui

A instalação padrão é o que a imagem ou o compose oficial do projeto sobe: o
mesmo banco, as mesmas peças de apoio (Redis, busca, OCR, ...), nas versões que
ele valida. Quando o projeto publica mais de uma variante, o padrão é a que ele
apresenta como principal. É isso que a documentação dele, o rastreador de
problemas e as notas de atualização descrevem, então quem as lê está lendo
sobre a instalação que tem.

**O que for a mais ou diferente é opcional, na instalação personalizada**
(`options` no `app.json`, com os arquivos na pasta `options/` do app): trocar o
banco por SQLite quando o app suporta os dois, ligar ou desligar uma peça de
apoio, usar um banco que já roda em outro lugar. O repositório não decide pela
pessoa que o mais leve é melhor; oferece, diz o que ele ganha e o que custa, e
deixa o padrão em paz.

O que as variantes mais leves ganham nesta escala (um usuário, uma máquina):
**um container a menos** (às vezes dois, quando o banco arrasta um Redis junto),
um secret a menos, e o backup vira `tar` do volume em vez de `pg_dump` com o
serviço no ar. E some a pior manutenção recorrente do repo: **major de banco não
é bump de tag**: subir Postgres 15→16 exige `pg_dump`/restore, enquanto o arquivo
SQLite acompanha o app. O que elas custam é a distância do que o projeto
documenta e testa e, em alguns apps, um modo que o projeto chama de "para
hobby", que não escala nem passa para a pilha completa depois sem recomeçar do
zero. É por isso que o rótulo da opção diz as duas coisas.

**Vale para a imagem também: a do próprio projeto é o padrão, a build da
linuxserver.io é uma opção.** Quando o projeto publica uma imagem própria, é ela
que roda por padrão, e a build da [linuxserver.io](https://www.linuxserver.io/)
do mesmo app é oferecida na instalação personalizada (`image` no valor da
opção: o repositório e a forma da tag, e a versão fixada o segue). O que aquela
build precisa (sobe como root sob o s6-overlay, usa `PUID`/`PGID`, guarda tudo em
`/config`, quer raiz gravável e algumas capabilities) é o drop-in e o
`.env.example` do valor, testados como qualquer outro. Onde o projeto não
publica imagem, a da linuxserver.io é simplesmente a imagem. A escolha é feita
na instalação e mantida: as duas guardam as configurações em arquivos
diferentes, então trocar depois começa uma configuração nova (o qbittorrent é o
exemplo).

Antes de escrever a unit, **ler o compose oficial da versão que será instalada,
e da variante** (um projeto pode publicar `sqlite-tika.yml` ao lado do
`postgres-tika.yml`), e comparar com o da versão anterior ao atualizar. Depois,
registrar em `docs/hardening.md` ("Notas por app") o que o padrão inclui e por
que cada opção existe, ou por que nenhuma existe: nem todo projeto deixa
escolher, e o sinal costuma estar no schema ou na doc de instalação (um
`provider = "postgresql"` fixo no Prisma, uma extensão de vetor que amarra a
versão do banco à do app, como no [Immich](../../apps/immich)). **Checar antes
de assumir**, pra ninguém reabrir a discussão depois.

### 23. Podman 5.4.2 é o mínimo; chave Quadlet mais nova é declarada; a referência é a 6.1.4

O Quadlet do Podman ganha chaves a cada versão, e uma unit que usa uma chave que o
Podman do host não conhece falha no gerador, na instalação. Por isso o piso é
escrito e imposto, não deixado ao host:

- **O mínimo é a 5.4.2, para todo app**: o Podman do Debian 13, o mais antigo cujo
  gerador Quadlet aceita as units (medido em 22/12/2026: todas, menos as que declaram
  um piso maior). Abaixo dele o `qh` **recusa** instalar ou atualizar e diz por quê, e
  a loja mostra antes da instalação. O que foi verificado é o gerador: as units
  rodaram muito menos na 5.x do que na 6.
- **Chave mais nova que o mínimo é declarada.** `QUADLET_KEY_SINCE`, em
  [`qhui.py`](../../qhui.py), lista a versão que trouxe cada uma (lida das notas de
  release do Podman): `ImageVolume=` 6.1; `Umask=` e `SetMountsDependency=` 6.2. Uma
  unit que usa uma precisa de `"min_podman": "<essa versão>"` no `app.json`, no mínimo
  a da chave mais nova, e o `check.py` reprova sem isso. A chave entra na tabela, com
  a versão, no mesmo commit que a usa pela primeira vez. `"min_podman"` abaixo da 5.4.2
  também é erro: o mínimo não se repete por app.
- **Referência: 6.1.4**, o Podman em uso aqui. Toda unit é conferida no gerador Quadlet
  dele (e no da 6.2.0, de 2026-11-10, rodando o `quadlet -dryrun` da imagem
  `quay.io/podman/stable:v6.2.0`): as 139 units geram sem erro e sem aviso, e o
  `podman run` gerado é o mesmo nas duas, salvo a ordem de alguns flags. O
  `check.py --quadlet` (CI) é a prova permanente, e **unit que não passa nele não
  entra**.
- **Host abaixo da 6.1.4 é avisado** (`qh --catalog` e Configurações na loja): a
  6.1.1 a 6.1.3 fecharam um tar forjado escrevendo fora da pasta, camadas ou volumes
  forjados sobrescrevendo arquivos do host em `podman load`/`volume import` e imagens
  de checkpoint desligando o sandbox. As units não são a porta de entrada, mas o
  Podman do host é: atualize o pacote.
- **A cada versão do Podman**: ler as notas, rodar o gerador dela sobre todas as units
  (a imagem acima, com `QUADLET_UNIT_DIRS`, ver [ferramentas](./ferramentas.md)),
  comparar com o da anterior e só então mudar a referência aqui. Da 6.0.2 à 6.1.4
  nada foi pedido aos apps; a 6.2.0 traz `Umask=` e `SetMountsDependency=` (opcionais)
  e muda o `UserNS=keep-id` (agora força o uid do host sobre o usuário da imagem), o
  que toca as 15 units que o usam: testar quando o host tiver a 6.2.

**Podman 5 e `keep-id:uid=`.** O 5.4.2 mantém o usuário da imagem ali (o app roda como
root), então num host 5.x o `qh` grava um drop-in `05-userns.conf` com `User=`/`Group=`;
o 6.2.1 não precisa. Uma unit copiada à mão num 5.x não o recebe.

### 24. Toda unit tem o mesmo esqueleto

O que uma unit diz do mesmo jeito, seja qual for o app, para que ler uma seja ler todas e um app novo não esqueça o que
torna os outros confiáveis. O `check.py` reprova a unit que não tem algo disso:

- **Um `Description=`** em `[Unit]`, uma linha curta dizendo o que é, em todo arquivo Quadlet: `.container` e `.network`
  igualmente. É o que o `systemctl status` e o journal mostram; mais nada lê.
- **`ContainerName=` é o nome da unit** (`immich-postgres.container` é `ContainerName=immich-postgres`). Um container que
  outros alcançam por um nome mais curto (`ollama`, `mosquitto`) diz isso com `# check: ignore container-name <motivo>` acima.
- **`Restart=always`** em `[Service]` e **`WantedBy=default.target`** em `[Install]`, como na anatomia da
  [referência](./referencia.md). Nada se habilita ou desabilita à mão (regra 4).
- **Um bloco de saúde completo**: `HealthCmd`, `HealthInterval`, `HealthTimeout`, `HealthRetries` e `HealthStartPeriod`,
  mais `Notify=healthy`, que faz o systemd só dar o início por feito quando o app responde (regra 14). Um serviço que não
  pode ter um (um shell interativo, uma imagem sem o que sondar) diz por quê com `# check: ignore health <motivo>`; uma
  sonda que falta é uma dívida escrita, não silenciosa.
- **Nenhum `Environment=` numa unit.** O que configura um app fica no `<unit>.env.example` dele (gravado uma vez em
  `~/.config/containers/env/<unit>.env` e nunca sobrescrito, então é da pessoa para editar), e a unit diz
  `EnvironmentFile=`. A única exceção é um valor que o systemd precisa expandir (`${TAILNET}` numa URL, regra 19), que um
  arquivo de env levaria como texto; `# check: ignore environment <motivo>` dispensa. Uma atualização leva para o arquivo de env
  a variável que a unit antiga do host tinha inline (acrescentada, ou o arquivo escrito quando não havia), então nada se perde.
- **`HealthOnFailure=kill`** com toda sonda: um app que fica não saudável depois do início é morto pelo Podman e o
  `Restart=always` o traz de volta, em vez de ficar de pé e morto (medido com uma unit descartável: não saudável, saída 137,
  contador de reinícios 1, ativa de novo). Um convidado que não pode ser cortado por uma sonda que falha enquanto ele ainda
  trabalha por dentro (uma VM atualizando, um motor aninhado subindo) diz por quê com
  `# check: ignore health-on-failure <motivo>`: hoje as sete VMs, `proxmox`, `proxmox-dm`, `umbrel` e `casa`.
- **`TimeoutStartSec=` é escrito**, nunca deixado nos 90 s do systemd, e fica **pelo menos 15 s acima do `HealthStartPeriod` e de
  `HealthInterval + HealthTimeout`**. O período de início é a janela em que o app pode ainda estar subindo, e o systemd não pode
  desistir dentro dela. O segundo limite é o que pega: **a primeira sonda roda um intervalo depois do início, não na hora**, e o
  `Notify=healthy` espera por ela, então um `TimeoutStartSec` que não passa do intervalo derruba o início pouco antes de o app ser
  dado como saudável. Medido no `actual` (intervalo de 60 s, `TimeoutStartSec=60`): o app estava ouvindo em 4 s e o systemd ainda
  matou o início aos 60 s (`start operation timed out`), e a loja desfez a atualização; com 120 s ele sobe saudável em 61 s. É o
  mesmo formato do bug que o Podman 6.2 corrigiu para um período de início maior que o timeout.

Fora do esqueleto, porque cada um exige teste por imagem: `ReadOnly`, `DropCapability`, `User` (regra 20). `PidsLimit` e
`NoNewPrivileges` se pedem a toda unit e avisam quando faltam. Os blocos dentro de `[Container]` já são ordenados pelo
`check.py --format` (o layout), e as imagens são fixadas (regra 9).

Quatro units levam `# check: ignore health` hoje: as quatro `toolbx-*`, um shell parado mantido por `sleep infinity`, sem nada
para sondar. Toda outra unit tem uma sonda medida dentro da própria imagem: quando a imagem não tem `curl` nem `wget`
(`cookcli`, Tika) a sonda usa o `/dev/tcp` do bash, e o `collabora` usa o `coolwsd --probe` da própria imagem.

O `HealthOnFailure=kill` (Quadlet, anterior ao mínimo 6.0, então não pede `min_podman`) **não** faz parte do esqueleto: ele
transforma um container doente num reinício pelo systemd, o que também reinicia todo serviço cuja sonda oscila sob carga ou
numa migração. É uma escolha por app (*Personalizar → código*), e a aba *Saúde* da loja mostra quando uma unit o tem.
