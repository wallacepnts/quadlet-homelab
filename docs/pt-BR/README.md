# Quadlet Homelab

**[🇺🇸 Read in English](../../README.md)**

372 serviços self-hosted como units do [Podman Quadlet](https://docs.podman.io/en/latest/markdown/podman-systemd.unit.5.html),
rootless, um serviço por pasta.

## Início rápido

```bash
curl -fsSL https://raw.githubusercontent.com/wallacepnts/quadlet-homelab/main/bootstrap.sh | bash
```

Debian e Ubuntu não trazem `curl` nem `wget` numa instalação crua — medido nas
imagens base dos dois. Ali você vai instalar pacote de qualquer forma, então
instale o `git`, que o bootstrap exige de toda maneira:

```bash
git clone https://github.com/wallacepnts/quadlet-homelab
bash quadlet-homelab/bootstrap.sh
```

Ele confere git/python3/podman e o `systemd --user`, cria as pastas do Podman,
clona o repositório em `~/quadlet-homelab`, liga as ferramentas em `~/.local/bin` e
**sobe o painel web** como um serviço `systemd --user` seu. Sem `sudo`, sem instalar
pacote. Pergunta uma vez de onde você vai abrir o painel (só desta máquina, da rede local
ou da tailnet) e termina mostrando o endereço, onde você cria a sua conta no primeiro acesso:

```
  painel no ar: http://127.0.0.1:8484
  primeiro acesso: abra o endereço e crie a sua conta (usuário e senha) agora
```

**Abra esse endereço num navegador: é assim que se usa isto.** O painel tem a Loja (os 83
serviços, por categoria, com capturas de tela) e Meus apps (o que está instalado, como um
lançador). Por ele você instala um app (só pergunta o que aquele app precisa, e deixa
personalizar portas, volumes e variáveis antes, ou experimentar por algumas horas), atualiza com
um botão, faz backup, restaura, muda as configurações, lê os logs ao vivo, abre um console no
container, pausa, para ou remove, e vê a carga, a memória e a temperatura do host. Cada botão
roda o mesmo motor `qh` que um terminal rodaria; nada no painel é uma segunda implementação.

Todo serviço fica acessível em `http://<ip-do-host>:<porta>` sem mais nada
configurado — sem domínio, sem certificado, sem mexer no roteador.

<details>
<summary>O terminal, se você preferir (avançado)</summary>

```bash
qh                   # os serviços
qh memos             # o plano de um, sem instalar
qh memos --apply     # fazer
```

[Instalar e operar](./instalacao.md) lista todos os modos.
</details>

## Atualizando

Duas coisas diferentes, nesta ordem.

**O repositório** — as units e as receitas. Rodar o mesmo comando de novo, ou
dar pull no clone; dá no mesmo:

```bash
curl -fsSL https://raw.githubusercontent.com/wallacepnts/quadlet-homelab/main/bootstrap.sh | bash
```

Ele avança o clone e cria os links que faltam — link que já aponta pra outro
clone ele nomeia, não move. Clone que divergiu é deixado em paz e avisado,
então edição local sua nunca é descartada.

**Os serviços no host** — nada se move até você mandar. No painel, um app com release
nova mostra o botão **Atualizar para X**, e Meus apps tem **Atualizar todos** para os que
têm algo a pegar (cada um reinicia; uma falha não interrompe os outros). Unit mais nova no
repositório não muda o arquivo já instalado. O mesmo, num terminal:

```bash
qh-updates                     # quais imagens estão atrás da release do upstream
qh memos --update --apply      # um serviço
qh --all --update --apply      # depois de uma leva de bumps
```

O `--update` recopia as units, puxa a imagem e reinicia. Não toca em volume,
`.env` nem secret. Serviço que já está em dia é pulado — e isso inclui o
container em execução, não só o arquivo: o Quadlet grava as labels na
criação, então uma unit certa no disco pode estar rodando num container com
as anteriores. Tag móvel (`latest`) é sempre puxada. Para passar por cima,
use `--reinstall`.

## Por que rootless

A maior parte dos gerenciadores de containers usa o Docker, com um daemon único que roda como root, e o grupo `docker` é root sem
senha no host. Aqui nada roda como root: os containers vivem nos namespaces do seu usuário, os serviços são units
`systemd --user`, e o painel é um processo seu que nunca monta o socket de containers num app (ele só lê o socket do Podman do seu usuário, para listar, sem escrever por ele). O pouco que o host precisa uma vez (a faixa
de subuid, o lingering) são passos com `sudo` que você dá de propósito; o instalador e o painel não os dão.

| | Docker com daemon root | Este repositório |
| --- | --- | --- |
| Modelo de privilégio | O daemon é root; o grupo `docker` é root | Podman rootless, containers em namespaces de usuário |
| Se um container for escapado | O host inteiro: sistema, arquivos, credenciais | Um usuário sem privilégios |
| Motor | Um daemon: se cair, todos os apps caem | Sem daemon: cada container é supervisionado pelo systemd |
| Gerência dos serviços | Política de reinício própria | Units Quadlet nativas: dependências, saúde, ordem de início |
| Volumes | `/var/lib/docker`, do root | Pastas suas, com rótulo SELinux privado (`:Z`) por serviço |
| Versões | `latest` é comum | Versão ou digest fixado em toda imagem; o `check.py` recusa tag flutuante |
| Dentro do container | O que a imagem traz | Medido por container: `DropCapability=ALL`, `NoNewPrivileges`, `PidsLimit`, `ReadOnly`, `User` onde o app aceita (regra 20) |
| O socket de containers | Costuma ser montado nos apps | Nunca é montado num app |

O estado medido de cada container, e o que cada imagem recusou, está em [`docs/pt-BR/endurecimento.md`](./endurecimento.md).

## Requisitos

- **Podman 5.4.2 ou mais novo.** O mínimo do repositório inteiro (regra 23 das
  convenções); é na 6.x que as units são rodadas e verificadas. Um app cujas units usam
  uma chave Quadlet mais nova declara isso, e o `qh` confere antes de instalar. (628 das 642 units usam
  `Notify=healthy`, e por isso a 4.x não é suportada.)
- **systemd com sessão de usuário** e cgroups v2.
- **`network-online.target` alcançado no boot.** O Quadlet ordena toda unit que
  gera atrás do `podman-user-wait-network-online.service`, que gira em
  `until systemctl is-active network-online.target` até o timeout de 90s. Um
  target só é ativado quando alguém o requer, e desktop muitas vezes não requer
  nada — medido no Tumbleweed com KDE, onde o único que pedia era um oneshot já
  terminado. A dependência é `Wants=`, então o serviço sobe: noventa segundos
  atrasado, em cada start.
  `sudo systemctl add-wants multi-user.target network-online.target` resolve, e
  o boot passa a esperar o `NetworkManager-wait-online` — segundos quando a
  máquina tem rede, `NM_ONLINE_TIMEOUT` quando não tem.
- **SELinux**, se a sua distribuição tiver. As units trazem `:Z` em 125 linhas
  de volume; onde não há SELinux elas são ignoradas e nada quebra, mas o
  isolamento por container que elas pedem também não existe. As seis units que
  montam o socket do Podman precisam de mais que rótulo — só `:z` as deixa
  saudáveis e cegas, sem enxergar container nenhum, então elas declaram
  `SecurityLabelType=container_runtime_t` (regra 16 das convenções).
- `/dev/kvm` para os seis serviços de VM, e `/dev/net/tun` para esses mais o
  gluetun. Os dois são `0666` numa instalação usual, então o rootless os
  alcança sem mudar grupo nenhum.
- `/dev/dri`, só para o `chromeos`, que repassa a GPU do host. Esse é
  `0660 root:render`, e funciona sem você entrar nesse grupo apenas porque o
  logind põe uma ACL nele para a **sessão ativa**. Um host headless rodando
  com `enable-linger` e sem seat pode não ter essa ACL, e o sintoma é um
  container que sobe e renderiza por software. Confira com
  `getfacl /dev/dri/renderD128` antes de culpar a imagem.

```bash
podman --version
systemctl is-active network-online.target
```

Medido, instalando o podman em cada uma e lendo a versão (distribuição rolling se move: o MicroOS acompanha o Tumbleweed, então chega à 6 quando o snapshot chegar):

| Distribuição | Podman | |
| --- | --- | --- |
| Arch | 6.0.2 | funciona |
| openSUSE Tumbleweed | 6.1.4 | funciona |
| openSUSE Slowroll | 6.0.2 | funciona |
| openSUSE MicroOS, Aeon, Kalpa | 5.8 | aceita, não verificada |
| Fedora 42 | 5.8.2 | aceita, não verificada |
| Debian 13 | 5.4.2 | aceita, não verificada |
| openSUSE Leap 16.0 | 5.4.2 | aceita, não verificada |
| Ubuntu 25.04 | 5.4.1 | **antiga demais** (abaixo da 5.4.2) |
| Ubuntu 24.04 LTS | 4.9.3 | **antiga demais** |
| openSUSE Leap 15.6 | 4.9.5 | **antiga demais** |
| Debian 12 | 4.3.1 | **antiga demais** |

Aeon e Kalpa são MicroOS com desktop e compartilham os repositórios dele. O
Leap Micro segue a geração do Leap que o originou, então a linha 5.x herda o
problema do Leap 15 — ele não publica imagem de container e não foi medido
aqui.

## Serviços

<!-- services:begin (generated from apps/*/app.json: python3 check.py --readme) -->

[Mídia](#mídia) · [Arquivos e documentos](#arquivos-e-documentos) · [Notas e conhecimento](#notas-e-conhecimento) · [Comunicação](#comunicação) · [Trabalho e negócios](#trabalho-e-negócios) · [Casa e vida](#casa-e-vida) · [Web e publicação](#web-e-publicação) · [Dev e infraestrutura](#dev-e-infraestrutura)

### Mídia

#### Streaming de mídia (14)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/mstream/icon.svg" width="48" height="48" alt=""> | [mStream](../../apps/mstream) | Toca sua coleção de músicas pela rede. |

##### Streaming de música e áudio (6)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/airsonic-advanced/icon.svg" width="48" height="48" alt=""> | [Airsonic-Advanced](../../apps/airsonic-advanced) | Um servidor de música compatível com apps Subsonic. |
| <img src="../../apps/audiobookshelf/icon.svg" width="48" height="48" alt=""> | [Audiobookshelf](../../apps/audiobookshelf) | Um servidor para seus audiolivros e podcasts. |
| <img src="../../apps/audiosilo/icon.svg" width="48" height="48" alt=""> | [AudioSilo](../../apps/audiosilo) | Seus audiolivros, em qualquer aparelho. |
| <img src="../../apps/karaoke-eternal/icon.png" width="48" height="48" alt=""> | [Karaoke Eternal](../../apps/karaoke-eternal) | Faça festas de karaokê com as suas próprias músicas. |
| <img src="../../apps/navidrome/icon.svg" width="48" height="48" alt=""> | [Navidrome](../../apps/navidrome) | Sua música, para qualquer app Subsonic. |
| <img src="../../apps/pikaraoke/icon.png" width="48" height="48" alt=""> | [PiKaraoke](../../apps/pikaraoke) | Um sistema de karaokê com YouTube e as suas músicas. |

##### Servidores de mídia (4)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/emby/icon.svg" width="48" height="48" alt=""> | [Emby Server](../../apps/emby) | Um servidor de mídia para a sua biblioteca. |
| <img src="../../apps/jellyfin/icon.svg" width="48" height="48" alt=""> | [Jellyfin](../../apps/jellyfin) | Um servidor de mídia para a sua coleção. |
| <img src="../../apps/plex/icon.svg" width="48" height="48" alt=""> | [Plex Media Server](../../apps/plex) | Transmita a sua mídia para qualquer aparelho. |
| <img src="../../apps/stash/icon.svg" width="48" height="48" alt=""> | [Stash](../../apps/stash) | Organiza e toca sua coleção de vídeos. |

##### Streaming de vídeo (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/dispatcharr/icon.svg" width="48" height="48" alt=""> | [Dispatcharr](../../apps/dispatcharr) | Gerencie e redirecione seus streams de IPTV. |
| <img src="../../apps/nuvio/icon.png" width="48" height="48" alt=""> | [Nuvio](../../apps/nuvio) | O servidor dos apps Nuvio: contas, biblioteca e sincronização. |
| <img src="../../apps/tvheadend/icon.svg" width="48" height="48" alt=""> | [Tvheadend](../../apps/tvheadend) | Um servidor de TV ao vivo e gravação. |

#### Jogos (8)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/deck-lotus/icon.png" width="48" height="48" alt=""> | [Deck Lotus](../../apps/deck-lotus) | Monte, teste e dê preço aos seus decks de Magic: The Gathering. |
| <img src="../../apps/grimorio/icon.svg" width="48" height="48" alt=""> | [Grimório](../../apps/grimorio) | Monte, teste e jogue os seus decks de Magic: The Gathering. |
| <img src="../../apps/manavault/icon.svg" width="48" height="48" alt=""> | [ManaVault](../../apps/manavault) | Sua coleção e seus decks de Magic, no seu servidor. |
| <img src="../../apps/phase-rs/icon.png" width="48" height="48" alt=""> | [phase.rs](../../apps/phase-rs) | Jogue Magic: The Gathering no navegador, com amigos. |

##### Painéis de servidores de jogos (4)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/pkvault/icon.svg" width="48" height="48" alt=""> | [PKVault](../../apps/pkvault) | Gerencie os seus arquivos de save de Pokémon. |
| <img src="../../apps/retrom/icon.svg" width="48" height="48" alt=""> | [Retrom](../../apps/retrom) | Uma biblioteca para os seus jogos retrô. |
| <img src="../../apps/romarr/icon.svg" width="48" height="48" alt=""> | [ROMarr](../../apps/romarr) | O *arr dos jogos: acha e organiza ROMs. |
| <img src="../../apps/romm/icon.svg" width="48" height="48" alt=""> | [RomM](../../apps/romm) | Sua biblioteca de ROMs de jogos, com um player no navegador. |

#### Gerenciamento de mídia (52)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/autobrr/icon.svg" width="48" height="48" alt=""> | [autobrr](../../apps/autobrr) | Pega lançamentos de torrent no momento em que são anunciados. |
| <img src="../../apps/bazarr/icon.svg" width="48" height="48" alt=""> | [Bazarr](../../apps/bazarr) | Legendas para seus filmes e séries. |
| <img src="../../apps/beets/icon.svg" width="48" height="48" alt=""> | [beets](../../apps/beets) | Organiza e etiqueta sua biblioteca de músicas. |
| <img src="../../apps/bitmagnet/icon.svg" width="48" height="48" alt=""> | [bitmagnet](../../apps/bitmagnet) | Monta um índice de torrents pesquisável a partir do DHT. |
| <img src="../../apps/blender/icon.svg" width="48" height="48" alt=""> | [Blender](../../apps/blender) | Blender, no navegador. |
| <img src="../../apps/calibre/icon.svg" width="48" height="48" alt=""> | [Calibre](../../apps/calibre) | O gerenciador de e-books Calibre, no navegador. |
| <img src="../../apps/chaptarr/icon.svg" width="48" height="48" alt=""> | [Chaptarr](../../apps/chaptarr) | Audiolivros e ebooks, no estilo *arr. |
| <img src="../../apps/cleanuparr/icon.svg" width="48" height="48" alt=""> | [Cleanuparr](../../apps/cleanuparr) | Remove downloads travados e maliciosos dos apps arr. |
| <img src="../../apps/configarr/icon.svg" width="48" height="48" alt=""> | [Configarr](../../apps/configarr) | Perfis do TRaSH Guides para os apps arr, a partir de um YAML. |
| <img src="../../apps/dashbrr/icon.svg" width="48" height="48" alt=""> | [Dashbrr](../../apps/dashbrr) | Um painel para os seus apps *arr e servidores de mídia. |
| <img src="../../apps/deluge/icon.svg" width="48" height="48" alt=""> | [Deluge](../../apps/deluge) | Um cliente de torrent com interface web. |
| <img src="../../apps/doory/icon.png" width="48" height="48" alt=""> | [Doory](../../apps/doory) | Um editor de design de código aberto, alternativa ao Canva. |
| <img src="../../apps/downtify/icon.svg" width="48" height="48" alt=""> | [Downtify](../../apps/downtify) | Baixe músicas e playlists do Spotify. |
| <img src="../../apps/draftila/icon.svg" width="48" height="48" alt=""> | [Draftila](../../apps/draftila) | Uma ferramenta colaborativa de design de interfaces. |
| <img src="../../apps/flaresolverr/icon.svg" width="48" height="48" alt=""> | [FlareSolverr](../../apps/flaresolverr) | Faz o Prowlarr passar pelo Cloudflare de alguns indexadores. |
| <img src="../../apps/gimp/icon.svg" width="48" height="48" alt=""> | [GIMP](../../apps/gimp) | GIMP, no navegador. |
| <img src="../../apps/handbrake/icon.png" width="48" height="48" alt=""> | [HandBrake](../../apps/handbrake) | HandBrake, no navegador. |
| <img src="../../apps/holyarrs/icon.svg" width="48" height="48" alt=""> | [HolyArrs](../../apps/holyarrs) | Séries, filmes e música num só app. |
| <img src="../../apps/inkscape/icon.svg" width="48" height="48" alt=""> | [Inkscape](../../apps/inkscape) | Inkscape, no navegador. |
| <img src="../../apps/jackett/icon.svg" width="48" height="48" alt=""> | [Jackett](../../apps/jackett) | Uma API só para vários trackers de torrent. |
| <img src="../../apps/jellydash/icon.svg" width="48" height="48" alt=""> | [Jellydash](../../apps/jellydash) | Um painel para o Jellyfin: sessões, histórico e estatísticas. |
| <img src="../../apps/jellyglance/icon.svg" width="48" height="48" alt=""> | [JellyGlance](../../apps/jellyglance) | Um painel para o seu servidor Jellyfin. |
| <img src="../../apps/kometa/icon.svg" width="48" height="48" alt=""> | [Kometa](../../apps/kometa) | Coleções, overlays e metadados para o Plex. |
| <img src="../../apps/krita/icon.png" width="48" height="48" alt=""> | [Krita](../../apps/krita) | Krita, no navegador. |
| <img src="../../apps/lazylibrarian/icon.png" width="48" height="48" alt=""> | [LazyLibrarian](../../apps/lazylibrarian) | Acompanha autores e baixa os livros deles. |
| <img src="../../apps/lidarr/icon.svg" width="48" height="48" alt=""> | [Lidarr](../../apps/lidarr) | Gerenciador de coleção de música. |
| <img src="../../apps/medusa/icon.svg" width="48" height="48" alt=""> | [Medusa](../../apps/medusa) | Mantém suas séries em dia. |
| <img src="../../apps/metube/icon.svg" width="48" height="48" alt=""> | [MeTube](../../apps/metube) | Baixe vídeos da web. |
| <img src="../../apps/mylar3/icon.png" width="48" height="48" alt=""> | [Mylar3](../../apps/mylar3) | Baixa e organiza quadrinhos. |
| <img src="../../apps/nzbget/icon.svg" width="48" height="48" alt=""> | [NZBGet](../../apps/nzbget) | Um baixador da Usenet leve. |
| <img src="../../apps/nzbhydra2/icon.svg" width="48" height="48" alt=""> | [NZBHydra 2](../../apps/nzbhydra2) | Uma busca em todos os seus indexadores da Usenet. |
| <img src="../../apps/ombi/icon.svg" width="48" height="48" alt=""> | [Ombi](../../apps/ombi) | Deixa seus usuários pedirem filmes e séries. |
| <img src="../../apps/orcah-studio/icon.svg" width="48" height="48" alt=""> | [Orcah Studio](../../apps/orcah-studio) | Busque em seus vídeos e cenas com linguagem natural. |
| <img src="../../apps/penpot/icon.svg" width="48" height="48" alt=""> | [Penpot](../../apps/penpot) | A ferramenta de design e prototipagem de código aberto. |
| <img src="../../apps/pinchflat/icon.png" width="48" height="48" alt=""> | [Pinchflat](../../apps/pinchflat) | Espelhe canais e playlists do YouTube na sua biblioteca. |
| <img src="../../apps/prowlarr/icon.svg" width="48" height="48" alt=""> | [Prowlarr](../../apps/prowlarr) | Gerenciador de indexadores para Sonarr, Radarr e Lidarr. |
| <img src="../../apps/qbittorrent/icon.svg" width="48" height="48" alt=""> | [qBittorrent](../../apps/qbittorrent) | Um cliente de torrent com interface web. |
| <img src="../../apps/radarr/icon.svg" width="48" height="48" alt=""> | [Radarr](../../apps/radarr) | Gerenciador de coleção de filmes. |
| <img src="../../apps/recyclarr/icon.svg" width="48" height="48" alt=""> | [Recyclarr](../../apps/recyclarr) | Perfis do TRaSH Guides para o Sonarr e o Radarr. |
| <img src="../../apps/rembg/icon.svg" width="48" height="48" alt=""> | [rembg](../../apps/rembg) | Remova o fundo de imagens. |
| <img src="../../apps/ryot/icon.png" width="48" height="48" alt=""> | [Ryot](../../apps/ryot) | Registre filmes, jogos, livros e treinos. |
| <img src="../../apps/sabnzbd/icon.svg" width="48" height="48" alt=""> | [SABnzbd](../../apps/sabnzbd) | Um baixador de Usenet. |
| <img src="../../apps/scrob/icon.svg" width="48" height="48" alt=""> | [Scrob](../../apps/scrob) | Registre os filmes e séries que você vê. |
| <img src="../../apps/seerr/icon.svg" width="48" height="48" alt=""> | [Seerr](../../apps/seerr) | Peça filmes e séries para o seu servidor de mídia. |
| <img src="../../apps/sickgear/icon.png" width="48" height="48" alt=""> | [SickGear](../../apps/sickgear) | Um gerenciador e buscador de séries. |
| <img src="../../apps/sonarr/icon.svg" width="48" height="48" alt=""> | [Sonarr](../../apps/sonarr) | Gerenciador de coleção de séries. |
| <img src="../../apps/tautulli/icon.svg" width="48" height="48" alt=""> | [Tautulli](../../apps/tautulli) | Estatísticas e monitoramento de um servidor Plex. |
| <img src="../../apps/tdarr/icon.svg" width="48" height="48" alt=""> | [Tdarr](../../apps/tdarr) | Transcodifica e confere sua biblioteca de mídia automaticamente. |
| <img src="../../apps/transmission/icon.svg" width="48" height="48" alt=""> | [Transmission](../../apps/transmission) | Um cliente de torrent leve com interface web. |
| <img src="../../apps/unpackerr/icon.svg" width="48" height="48" alt=""> | [Unpackerr](../../apps/unpackerr) | Extrai downloads compactados para os apps arr. |
| <img src="../../apps/wizarr/icon.svg" width="48" height="48" alt=""> | [Wizarr](../../apps/wizarr) | Convide pessoas para o seu Jellyfin e guie os primeiros passos. |
| <img src="../../apps/your-spotify/icon.svg" width="48" height="48" alt=""> | [Your Spotify](../../apps/your-spotify) | Suas próprias estatísticas de audição do Spotify. |

#### Galerias de fotos (6)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/foldergram/icon.svg" width="48" height="48" alt=""> | [Foldergram](../../apps/foldergram) | Uma galeria de fotos e vídeos para as suas pastas. |
| <img src="../../apps/immich/icon.svg" width="48" height="48" alt=""> | [Immich](../../apps/immich) | Faça backup e navegue pelas suas fotos e vídeos. |
| <img src="../../apps/lychee/icon.svg" width="48" height="48" alt=""> | [Lychee](../../apps/lychee) | Uma galeria de fotos no seu servidor. |
| <img src="../../apps/photoprism/icon.svg" width="48" height="48" alt=""> | [PhotoPrism](../../apps/photoprism) | Sua biblioteca de fotos, organizada sozinha. |
| <img src="../../apps/piwigo/icon.svg" width="48" height="48" alt=""> | [Piwigo](../../apps/piwigo) | Uma galeria de fotos para seus álbuns, públicos ou privados. |
| <img src="../../apps/pixelfed/icon.svg" width="48" height="48" alt=""> | [Pixelfed](../../apps/pixelfed) | Rede de fotos, um Instagram auto-hospedado. |

### Arquivos e documentos

#### Transferência de arquivos (24)

##### Sincronização e compartilhamento (12)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/duplicati/icon.svg" width="48" height="48" alt=""> | [Duplicati](../../apps/duplicati) | Backups cifrados para a nuvem ou um disco. |
| <img src="../../apps/filerun/icon.svg" width="48" height="48" alt=""> | [FileRun](../../apps/filerun) | O seu drive de arquivos, com licença paga. |
| <img src="../../apps/nextcloud/icon.svg" width="48" height="48" alt=""> | [Nextcloud](../../apps/nextcloud) | Sua nuvem própria: arquivos, agenda, contatos e mais. |
| <img src="../../apps/owncloud/icon.svg" width="48" height="48" alt=""> | [ownCloud](../../apps/owncloud) | A sua própria nuvem de arquivos. |
| <img src="../../apps/oxicloud/icon.svg" width="48" height="48" alt=""> | [OxiCloud](../../apps/oxicloud) | Uma nuvem privada leve para arquivos, agendas e contatos. |
| <img src="../../apps/phylum/icon.svg" width="48" height="48" alt=""> | [Phylum](../../apps/phylum) | Nuvem de arquivos com clientes que funcionam offline. |
| <img src="../../apps/pydio-cells/icon.png" width="48" height="48" alt=""> | [Pydio Cells](../../apps/pydio-cells) | Compartilhe e sincronize arquivos com sua equipe e clientes. |
| <img src="../../apps/rsnapshot/icon.svg" width="48" height="48" alt=""> | [rsnapshot](../../apps/rsnapshot) | Cópias agendadas de uma pasta. |
| <img src="../../apps/seafile/icon.svg" width="48" height="48" alt=""> | [Seafile](../../apps/seafile) | Sincronização e compartilhamento de arquivos em bibliotecas. |
| <img src="../../apps/staaash/icon.svg" width="48" height="48" alt=""> | [Staaash](../../apps/staaash) | Um drive para o seu homelab: arquivos, sincronização e links. |
| <img src="../../apps/syncthing/icon.svg" width="48" height="48" alt=""> | [Syncthing](../../apps/syncthing) | Sincronize arquivos entre os seus dispositivos. |
| <img src="../../apps/zerobyte/icon.svg" width="48" height="48" alt=""> | [Zerobyte](../../apps/zerobyte) | Faz backup dos dados dos seus apps. |

##### Armazenamento de objetos e servidores de arquivos (1)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/rclone/icon.svg" width="48" height="48" alt=""> | [rclone](../../apps/rclone) | Mova arquivos entre as suas contas na nuvem. |

##### Compartilhamento P2P (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/pairdrop/icon.svg" width="48" height="48" alt=""> | [PairDrop](../../apps/pairdrop) | Mande arquivos entre seus aparelhos pelo navegador. |
| <img src="../../apps/pyload-ng/icon.svg" width="48" height="48" alt=""> | [pyLoad-ng](../../apps/pyload-ng) | Um gerenciador de downloads de sites de arquivos. |
| <img src="../../apps/resilio-sync/icon.svg" width="48" height="48" alt=""> | [Resilio Sync](../../apps/resilio-sync) | Sincroniza pastas entre aparelhos, sem nuvem. |

##### Envio e entrega de arquivos (5)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/chibisafe/icon.svg" width="48" height="48" alt=""> | [chibisafe](../../apps/chibisafe) | Envie arquivos e compartilhe por link. |
| <img src="../../apps/pingvin-share-x/icon.svg" width="48" height="48" alt=""> | [Pingvin Share X](../../apps/pingvin-share-x) | Seu próprio serviço de compartilhar arquivos, estilo WeTransfer. |
| <img src="../../apps/projectsend/icon.svg" width="48" height="48" alt=""> | [ProjectSend](../../apps/projectsend) | Compartilhe arquivos com clientes numa área privada. |
| <img src="../../apps/sharry/icon.svg" width="48" height="48" alt=""> | [Sharry](../../apps/sharry) | Envie arquivos por links que expiram. |
| <img src="../../apps/xbackbone/icon.svg" width="48" height="48" alt=""> | [XBackBone](../../apps/xbackbone) | Recebe capturas e arquivos, gera links. |

##### Gerenciadores de arquivos web (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/copyparty/icon.svg" width="48" height="48" alt=""> | [CopyParty](../../apps/copyparty) | Um servidor de arquivos que aceita envios de qualquer aparelho. |
| <img src="../../apps/filebrowser/icon.svg" width="48" height="48" alt=""> | [FileBrowser Quantum](../../apps/filebrowser) | Um gerenciador de arquivos no navegador. |
| <img src="../../apps/folderhost/icon.svg" width="48" height="48" alt=""> | [FolderHost](../../apps/folderhost) | Um gerenciador de arquivos web com usuários e permissões. |

#### Gestão de documentos (18)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/bentopdf/icon.svg" width="48" height="48" alt=""> | [BentoPDF](../../apps/bentopdf) | Um kit de PDF que roda no seu navegador. |
| <img src="../../apps/documenso/icon.svg" width="48" height="48" alt=""> | [Documenso](../../apps/documenso) | Assine documentos pela internet. |
| <img src="../../apps/docuseal/icon.svg" width="48" height="48" alt=""> | [DocuSeal](../../apps/docuseal) | Assine documentos no seu próprio servidor. |
| <img src="../../apps/dossier/icon.svg" width="48" height="48" alt=""> | [Dossier](../../apps/dossier) | Ajuste currículos com IA e acompanhe suas candidaturas. |
| <img src="../../apps/mdrop/icon.svg" width="48" height="48" alt=""> | [mdrop](../../apps/mdrop) | Transforme documentos em Markdown. |
| <img src="../../apps/docspace/icon.png" width="48" height="48" alt=""> | [ONLYOFFICE DocSpace](../../apps/docspace) | Salas para guardar, compartilhar e coeditar arquivos. |
| <img src="../../apps/paperless-ngx/icon.svg" width="48" height="48" alt=""> | [Paperless-ngx](../../apps/paperless-ngx) | Digitalize e pesquise os seus documentos de papel. |
| <img src="../../apps/papra/icon.svg" width="48" height="48" alt=""> | [Papra](../../apps/papra) | Um arquivo minimalista para seus documentos. |
| <img src="../../apps/savapage/icon.png" width="48" height="48" alt=""> | [SavaPage](../../apps/savapage) | Um portal de impressão: fila web, cotas e contabilidade. |
| <img src="../../apps/snapotter/icon.png" width="48" height="48" alt=""> | [SnapOtter](../../apps/snapotter) | Converta e edite PDFs, imagens, vídeos e áudios. |
| <img src="../../apps/stirling-pdf/icon.svg" width="48" height="48" alt=""> | [Stirling-PDF](../../apps/stirling-pdf) | Edite e converta arquivos PDF. |

##### E-books (7)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/bookorbit/icon.svg" width="48" height="48" alt=""> | [BookOrbit](../../apps/bookorbit) | Um espaço de leitura para ebooks e audiolivros. |
| <img src="../../apps/calibre-web/icon.svg" width="48" height="48" alt=""> | [Calibre-Web](../../apps/calibre-web) | Leia sua biblioteca do Calibre no navegador. |
| <img src="../../apps/calibre-web-automated/icon.svg" width="48" height="48" alt=""> | [Calibre-Web-Automated](../../apps/calibre-web-automated) | Leia e gerencie sua biblioteca de ebooks no navegador. |
| <img src="../../apps/cops/icon.png" width="48" height="48" alt=""> | [COPS](../../apps/cops) | Um catálogo web leve para uma biblioteca do Calibre. |
| <img src="../../apps/kavita/icon.svg" width="48" height="48" alt=""> | [Kavita](../../apps/kavita) | Um leitor rápido de quadrinhos, mangás e livros. |
| <img src="../../apps/komga/icon.svg" width="48" height="48" alt=""> | [Komga](../../apps/komga) | Leia seus quadrinhos e mangás. |
| <img src="../../apps/ubooquity/icon.png" width="48" height="48" alt=""> | [Ubooquity](../../apps/ubooquity) | Um servidor doméstico para quadrinhos e e-books. |

#### Arquivamento e preservação digital (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/archivebox/icon.svg" width="48" height="48" alt=""> | [ArchiveBox](../../apps/archivebox) | Guarde páginas da web de vez, em formatos que duram. |
| <img src="../../apps/kiwix/icon.svg" width="48" height="48" alt=""> | [Kiwix](../../apps/kiwix) | Leia a Wikipédia e outras bibliotecas sem internet. |

#### Suítes de escritório (4)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/collabora/icon.svg" width="48" height="48" alt=""> | [Collabora](../../apps/collabora) | Edite documentos no navegador. |
| <img src="../../apps/edentext/icon.svg" width="48" height="48" alt=""> | [EdenText](../../apps/edentext) | Um editor de texto no navegador, para docx e odt. |
| <img src="../../apps/libreoffice/icon.svg" width="48" height="48" alt=""> | [LibreOffice](../../apps/libreoffice) | O pacote LibreOffice, no navegador. |
| <img src="../../apps/onlyoffice/icon.svg" width="48" height="48" alt=""> | [ONLYOFFICE Docs](../../apps/onlyoffice) | Editores de documentos para o Nextcloud e outros. |

### Notas e conhecimento

#### Leitores de feeds (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/freshrss/icon.svg" width="48" height="48" alt=""> | [FreshRSS](../../apps/freshrss) | Leia todos os seus feeds de notícias num só lugar. |
| <img src="../../apps/rsshub/icon.svg" width="48" height="48" alt=""> | [RSSHub](../../apps/rsshub) | Feeds RSS para sites que não têm. |
| <img src="../../apps/rsspub/icon.svg" width="48" height="48" alt=""> | [rsspub](../../apps/rsspub) | Seus feeds como um jornal diário para o e-reader. |

#### Notas e editores (17)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/affine/icon.svg" width="48" height="48" alt=""> | [AFFiNE](../../apps/affine) | Documentos, quadros brancos e bancos de dados num só espaço. |
| <img src="../../apps/anchor/icon.svg" width="48" height="48" alt=""> | [Anchor](../../apps/anchor) | Notas que sincronizam entre seus aparelhos. |
| <img src="../../apps/any-sync-bundle/icon.svg" width="48" height="48" alt=""> | [any-sync-bundle](../../apps/any-sync-bundle) | Um servidor de sincronização para o app Anytype. |
| <img src="../../apps/drawio/icon.svg" width="48" height="48" alt=""> | [draw.io](../../apps/drawio) | Desenhe diagramas e fluxogramas no navegador. |
| <img src="../../apps/excalidash/icon.svg" width="48" height="48" alt=""> | [ExcaliDash](../../apps/excalidash) | Um lugar para organizar e compartilhar desenhos do Excalidraw. |
| <img src="../../apps/excalidraw/icon.svg" width="48" height="48" alt=""> | [Excalidraw](../../apps/excalidraw) | Um quadro branco virtual com traço de mão. |
| <img src="../../apps/excaliself/icon.svg" width="48" height="48" alt=""> | [Excaliself](../../apps/excaliself) | Excalidraw com contas, pastas e colaboração ao vivo. |
| <img src="../../apps/flatnotes/icon.svg" width="48" height="48" alt=""> | [flatnotes](../../apps/flatnotes) | Notas em arquivos Markdown simples, sem banco de dados. |
| <img src="../../apps/hammer/icon.svg" width="48" height="48" alt=""> | [Hammer Sync Server](../../apps/hammer) | Sincroniza o editor de histórias Hammer entre aparelhos. |
| <img src="../../apps/hedgedoc/icon.svg" width="48" height="48" alt=""> | [HedgeDoc](../../apps/hedgedoc) | Escreva notas em markdown em conjunto, ao vivo. |
| <img src="../../apps/joplin/icon.svg" width="48" height="48" alt=""> | [Joplin](../../apps/joplin) | Joplin, no navegador. |
| <img src="../../apps/kept/icon.png" width="48" height="48" alt=""> | [Kept](../../apps/kept) | Notas no estilo do Keep que sincronizam entre os aparelhos. |
| <img src="../../apps/memos/icon.svg" width="48" height="48" alt=""> | [Memos](../../apps/memos) | Um lugar simples para notas rápidas. |
| <img src="../../apps/obsidian/icon.svg" width="48" height="48" alt=""> | [Obsidian](../../apps/obsidian) | O app de notas Obsidian, no navegador. |
| <img src="../../apps/paraph/icon.svg" width="48" height="48" alt=""> | [Paraph](../../apps/paraph) | Escreva documentos Markdown em conjunto. |
| <img src="../../apps/trilium/icon.svg" width="48" height="48" alt=""> | [Trilium Notes](../../apps/trilium) | Uma árvore de notas para montar a sua base de conhecimento. |
| <img src="../../apps/zennotes/icon.png" width="48" height="48" alt=""> | [ZenNotes](../../apps/zennotes) | Notas em Markdown, em arquivos comuns, pelo teclado. |

#### Wikis (6)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/bookstack/icon.svg" width="48" height="48" alt=""> | [BookStack](../../apps/bookstack) | Uma wiki organizada como uma biblioteca de livros. |
| <img src="../../apps/docmost/icon.svg" width="48" height="48" alt=""> | [Docmost](../../apps/docmost) | Uma wiki que a equipe escreve junta, ao vivo. |
| <img src="../../apps/dokuwiki/icon.svg" width="48" height="48" alt=""> | [DokuWiki](../../apps/dokuwiki) | Uma wiki guardada em arquivos de texto. |
| <img src="../../apps/outline/icon.svg" width="48" height="48" alt=""> | [Outline](../../apps/outline) | Uma base de conhecimento rápida e colaborativa para a equipe. |
| <img src="../../apps/oxynote/icon.svg" width="48" height="48" alt=""> | [Oxynote](../../apps/oxynote) | Uma wiki técnica com gráficos e logs ao vivo dentro das páginas. |
| <img src="../../apps/wikijs/icon.svg" width="48" height="48" alt=""> | [Wiki.js](../../apps/wikijs) | Uma wiki moderna, com editor rápido e visual limpo. |

#### Favoritos e links (6)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/faved/icon.svg" width="48" height="48" alt=""> | [Faved](../../apps/faved) | Um lugar simples para guardar favoritos. |
| <img src="../../apps/karakeep/icon.svg" width="48" height="48" alt=""> | [Karakeep](../../apps/karakeep) | Guarde e pesquise seus favoritos. |
| <img src="../../apps/linkbreeze/icon.svg" width="48" height="48" alt=""> | [LinkBreeze](../../apps/linkbreeze) | Páginas de links que você hospeda. |
| <img src="../../apps/linkstack/icon.svg" width="48" height="48" alt=""> | [LinkStack](../../apps/linkstack) | Uma página com todos os seus links. |
| <img src="../../apps/linkwarden/icon.svg" width="48" height="48" alt=""> | [Linkwarden](../../apps/linkwarden) | Guarde links e uma cópia de cada página. |
| <img src="../../apps/readeck/icon.svg" width="48" height="48" alt=""> | [Readeck](../../apps/readeck) | Guarda páginas da web para ler depois, com destaques. |

#### Aprendizado e cursos (1)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/anki/icon.svg" width="48" height="48" alt=""> | [Anki](../../apps/anki) | Um servidor de sincronização para os seus cartões do Anki. |

#### Gestão do conhecimento (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/raneto/icon.svg" width="48" height="48" alt=""> | [Raneto](../../apps/raneto) | Uma base de conhecimento em arquivos Markdown. |
| <img src="../../apps/zotero/icon.svg" width="48" height="48" alt=""> | [Zotero](../../apps/zotero) | Zotero, no navegador. |

### Comunicação

#### Comunicação (14)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/jitsi-meet/icon.svg" width="48" height="48" alt=""> | [Jitsi Meet](../../apps/jitsi-meet) | Reuniões por vídeo no navegador, no seu servidor. |

##### Chat e mensagens de equipe (5)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/ferdium-server/icon.svg" width="48" height="48" alt=""> | [Ferdium Server](../../apps/ferdium-server) | Um servidor de sincronização para o app Ferdium. |
| <img src="../../apps/gotify/icon.svg" width="48" height="48" alt=""> | [Gotify](../../apps/gotify) | Um servidor simples para enviar e receber notificações push. |
| <img src="../../apps/mattermost/icon.svg" width="48" height="48" alt=""> | [Mattermost](../../apps/mattermost) | Chat de equipe para colaboração segura. |
| <img src="../../apps/ntfy/icon.svg" width="48" height="48" alt=""> | [ntfy](../../apps/ntfy) | Envie notificações para o seu celular. |
| <img src="../../apps/vaultzap/icon.svg" width="48" height="48" alt=""> | [VaultZap](../../apps/vaultzap) | Navegue pelas suas conversas exportadas do WhatsApp. |

##### Agentes de transferência de e-mail (1)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/postfix/icon.svg" width="48" height="48" alt=""> | [Postfix](../../apps/postfix) | Envia e-mail em nome dos seus outros apps. |

##### Listas de e-mail e newsletters (1)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/listmonk/icon.svg" width="48" height="48" alt=""> | [listmonk](../../apps/listmonk) | Envie newsletters para as suas listas. |

##### Webmail (1)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/thunderbird/icon.svg" width="48" height="48" alt=""> | [Thunderbird](../../apps/thunderbird) | Thunderbird, no navegador. |

##### IRC (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/ngircd/icon.svg" width="48" height="48" alt=""> | [ngIRCd](../../apps/ngircd) | Um servidor de IRC pequeno. |
| <img src="../../apps/thelounge/icon.svg" width="48" height="48" alt=""> | [The Lounge](../../apps/thelounge) | Um cliente IRC web que fica sempre conectado. |
| <img src="../../apps/znc/icon.png" width="48" height="48" alt=""> | [ZNC](../../apps/znc) | Um bouncer de IRC que mantém você conectado. |

##### Redes sociais e fóruns (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/mastodon/icon.svg" width="48" height="48" alt=""> | [Mastodon](../../apps/mastodon) | Uma rede social federada. |
| <img src="../../apps/postiz/icon.svg" width="48" height="48" alt=""> | [Postiz](../../apps/postiz) | Agende as suas publicações nas redes sociais. |

#### Agenda e contatos (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/baikal/icon.svg" width="48" height="48" alt=""> | [Baikal](../../apps/baikal) | Um servidor CalDAV e CardDAV. |
| <img src="../../apps/keeper/icon.svg" width="48" height="48" alt=""> | [Keeper.sh](../../apps/keeper) | Mantém seus calendários sincronizados entre si. |
| <img src="../../apps/radicale/icon.svg" width="48" height="48" alt=""> | [Radicale](../../apps/radicale) | Um servidor de calendários e contatos. |

### Trabalho e negócios

#### Automação (9)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/activepieces/icon.svg" width="48" height="48" alt=""> | [Activepieces](../../apps/activepieces) | Automatize tarefas entre os seus apps. |
| <img src="../../apps/apprise-api/icon.svg" width="48" height="48" alt=""> | [Apprise API](../../apps/apprise-api) | Envia notificações para muitos serviços. |
| <img src="../../apps/changedetection/icon.svg" width="48" height="48" alt=""> | [changedetection.io](../../apps/changedetection) | Avisa quando uma página da web muda. |
| <img src="../../apps/flexget/icon.png" width="48" height="48" alt=""> | [FlexGet](../../apps/flexget) | Automatiza downloads a partir de feeds e listas. |
| <img src="../../apps/n8n/icon.svg" width="48" height="48" alt=""> | [n8n](../../apps/n8n) | Automatize tarefas entre os seus apps. |
| <img src="../../apps/node-red/icon.svg" width="48" height="48" alt=""> | [Node-RED](../../apps/node-red) | Automatize coisas ligando blocos. |
| <img src="../../apps/openwa/icon.svg" width="48" height="48" alt=""> | [OpenWA](../../apps/openwa) | Envie mensagens de WhatsApp a partir dos seus outros apps. |
| <img src="../../apps/semaphore/icon.svg" width="48" height="48" alt=""> | [Semaphore UI](../../apps/semaphore) | Uma interface web para rodar Ansible, Terraform e scripts. |
| <img src="../../apps/stealthy-auto-browse/icon.svg" width="48" height="48" alt=""> | [Stealthy Auto Browse](../../apps/stealthy-auto-browse) | Um navegador furtivo que uma API HTTP ou um agente de IA controla. |

#### Tarefas e listas (7)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/beaverhabits/icon.svg" width="48" height="48" alt=""> | [Beaver Habits](../../apps/beaverhabits) | Um acompanhador de hábitos simples. |
| <img src="../../apps/donetick/icon.svg" width="48" height="48" alt=""> | [Donetick](../../apps/donetick) | Acompanhe as tarefas de casa. |
| <img src="../../apps/jotty/icon.svg" width="48" height="48" alt=""> | [Jotty](../../apps/jotty) | Listas de tarefas e notas na sua casa. |
| <img src="../../apps/opentodo/icon.svg" width="48" height="48" alt=""> | [OpenTodo](../../apps/opentodo) | Suas tarefas, no seu próprio servidor. |
| <img src="../../apps/planka/icon.svg" width="48" height="48" alt=""> | [Planka](../../apps/planka) | Um quadro kanban para projetos e equipes. |
| <img src="../../apps/super-productivity/icon.svg" width="48" height="48" alt=""> | [Super Productivity](../../apps/super-productivity) | Lista de tarefas com controle de tempo e foco. |
| <img src="../../apps/vikunja/icon.svg" width="48" height="48" alt=""> | [Vikunja](../../apps/vikunja) | Uma lista de afazeres para tarefas e projetos. |

#### Chamados (4)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/chatwoot/icon.svg" width="48" height="48" alt=""> | [Chatwoot](../../apps/chatwoot) | Atenda clientes numa caixa de entrada só. |
| <img src="../../apps/compdesk/icon.png" width="48" height="48" alt=""> | [CompDesk](../../apps/compdesk) | Um help desk e sistema de chamados leve. |
| <img src="../../apps/libredesk/icon.png" width="48" height="48" alt=""> | [Libredesk](../../apps/libredesk) | Uma central de suporte com caixa compartilhada e chat. |
| <img src="../../apps/quackback/icon.svg" width="48" height="48" alt=""> | [Quackback](../../apps/quackback) | Feedback de clientes, caixa de suporte, roadmap e changelog. |

#### Enquetes e eventos (5)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/formbricks/icon.svg" width="48" height="48" alt=""> | [Formbricks](../../apps/formbricks) | Pesquisas e feedback dentro do produto, no seu servidor. |
| <img src="../../apps/heyform/icon.svg" width="48" height="48" alt=""> | [HeyForm](../../apps/heyform) | Crie formulários, pesquisas e quizzes sem programar. |
| <img src="../../apps/hi-events/icon.svg" width="48" height="48" alt=""> | [Hi.Events](../../apps/hi-events) | Gestão de eventos e venda de ingressos. |
| <img src="../../apps/limesurvey/icon.svg" width="48" height="48" alt=""> | [LimeSurvey](../../apps/limesurvey) | Pesquisas online com muitos tipos de pergunta. |
| <img src="../../apps/opnform/icon.svg" width="48" height="48" alt=""> | [OpnForm](../../apps/opnform) | Um construtor de formulários: pesquisas, quizzes e inscrições. |

#### Controle de tempo (1)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/kimai/icon.svg" width="48" height="48" alt=""> | [Kimai](../../apps/kimai) | Controle de horas para autônomos e equipes. |

#### Reservas e agendamento (1)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/openresto/icon.svg" width="48" height="48" alt=""> | [OpenResto](../../apps/openresto) | Reservas de mesa para restaurantes, bares e cafés. |

#### Planejamento de recursos (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/odoo/icon.svg" width="48" height="48" alt=""> | [Odoo](../../apps/odoo) | A suíte de gestão empresarial de código aberto. |
| <img src="../../apps/torqvoice/icon.svg" width="48" height="48" alt=""> | [Torqvoice](../../apps/torqvoice) | Gestão de oficina para serviços automotivos. |

#### CRM (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/monica/icon.svg" width="48" height="48" alt=""> | [Monica](../../apps/monica) | Lembre das pessoas da sua vida. |
| <img src="../../apps/twenty/icon.webp" width="48" height="48" alt=""> | [Twenty](../../apps/twenty) | Acompanhe clientes e negócios. |

### Casa e vida

#### Diversos (8)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/convertx/icon.svg" width="48" height="48" alt=""> | [ConvertX](../../apps/convertx) | Converta arquivos entre mais de mil formatos. |
| <img src="../../apps/favicons/icon.svg" width="48" height="48" alt=""> | [Favicons](../../apps/favicons) | Devolve o logo de qualquer site como um SVG pequeno. |
| <img src="../../apps/instagram-monitor/icon.svg" width="48" height="48" alt=""> | [Instagram Monitor](../../apps/instagram-monitor) | Acompanha perfis do Instagram e mostra a atividade deles. |
| <img src="../../apps/libretranslate/icon.svg" width="48" height="48" alt=""> | [LibreTranslate](../../apps/libretranslate) | Um serviço de tradução que roda no seu próprio servidor. |
| <img src="../../apps/lubelogger/icon.svg" width="48" height="48" alt=""> | [LubeLogger](../../apps/lubelogger) | Acompanhe a manutenção dos seus veículos. |
| <img src="../../apps/may/icon.svg" width="48" height="48" alt=""> | [May](../../apps/may) | Combustível, custos e manutenção dos seus veículos. |
| <img src="../../apps/ododash/icon.svg" width="48" height="48" alt=""> | [OdoDash](../../apps/ododash) | Um painel de veículos: combustível, custos e viagens. |
| <img src="../../apps/omni-tools/icon.png" width="48" height="48" alt=""> | [Omni Tools](../../apps/omni-tools) | Ferramentas úteis que rodam no seu navegador. |

#### Dinheiro e orçamento (12)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/actual-budget/icon.svg" width="48" height="48" alt=""> | [Actual Budget](../../apps/actual-budget) | Uma ferramenta simples para planejar e acompanhar seu dinheiro. |
| <img src="../../apps/financial-dashboard/icon.svg" width="48" height="48" alt=""> | [Financial Dashboard](../../apps/financial-dashboard) | Um painel para celular do Firefly III. |
| <img src="../../apps/firefly-iii/icon.svg" width="48" height="48" alt=""> | [Firefly III](../../apps/firefly-iii) | Acompanhe seu dinheiro, orçamentos e contas por conta própria. |
| <img src="../../apps/ghostfolio/icon.svg" width="48" height="48" alt=""> | [Ghostfolio](../../apps/ghostfolio) | Acompanhe ações, ETFs e criptomoedas numa carteira só. |
| <img src="../../apps/inkvoice/icon.svg" width="48" height="48" alt=""> | [Inkvoice](../../apps/inkvoice) | Faturas, orçamentos e pagamentos online para autônomos. |
| <img src="../../apps/invio/icon.svg" width="48" height="48" alt=""> | [Invio](../../apps/invio) | Crie e acompanhe faturas. |
| <img src="../../apps/invoiceninja/icon.svg" width="48" height="48" alt=""> | [Invoice Ninja](../../apps/invoiceninja) | Faturas, orçamentos e despesas para autônomos e pequenas empresas. |
| <img src="../../apps/securo/icon.svg" width="48" height="48" alt=""> | [Securo](../../apps/securo) | Um gerenciador de finanças pessoais com sincronização bancária. |
| <img src="../../apps/sure/icon.svg" width="48" height="48" alt=""> | [Sure](../../apps/sure) | Um app de finanças pessoais para contas e orçamentos. |
| <img src="../../apps/wallos/icon.svg" width="48" height="48" alt=""> | [Wallos](../../apps/wallos) | Acompanhe suas assinaturas e quanto elas custam. |
| <img src="../../apps/wealthfolio/icon.svg" width="48" height="48" alt=""> | [Wealthfolio](../../apps/wealthfolio) | Acompanhe seus investimentos sem entregar seus dados. |
| <img src="../../apps/zublo/icon.svg" width="48" height="48" alt=""> | [Zublo](../../apps/zublo) | Controle suas assinaturas e quanto custam. |

#### Automação residencial e IoT (6)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/esphome/icon.svg" width="48" height="48" alt=""> | [ESPHome](../../apps/esphome) | Crie firmware para dispositivos ESP32 e ESP8266. |
| <img src="../../apps/faster-whisper/icon.svg" width="48" height="48" alt=""> | [Faster Whisper](../../apps/faster-whisper) | Fala para texto sem internet, para o Home Assistant. |
| <img src="../../apps/home-assistant/icon.svg" width="48" height="48" alt=""> | [Home Assistant](../../apps/home-assistant) | Controle todos os seus dispositivos de casa inteligente num só lugar. |
| <img src="../../apps/homebridge/icon.svg" width="48" height="48" alt=""> | [Homebridge](../../apps/homebridge) | Leva dispositivos inteligentes para o Apple HomeKit. |
| <img src="../../apps/piper/icon.svg" width="48" height="48" alt=""> | [Piper](../../apps/piper) | Texto para fala sem internet, para o Home Assistant. |
| <img src="../../apps/zigbee2mqtt/icon.svg" width="48" height="48" alt=""> | [Zigbee2MQTT](../../apps/zigbee2mqtt) | Use dispositivos Zigbee sem o hub do fabricante. |

#### Mapas e GPS (4)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/fmd-server/icon.svg" width="48" height="48" alt=""> | [FMD Server](../../apps/fmd-server) | Encontre o seu celular Android pelo navegador. |
| <img src="../../apps/owntracks/icon.svg" width="48" height="48" alt=""> | [OwnTracks](../../apps/owntracks) | Registre a sua localização pelo celular. |
| <img src="../../apps/reitti/icon.png" width="48" height="48" alt=""> | [Reitti](../../apps/reitti) | Seu histórico de localização, com visitas, trajetos e lugares. |
| <img src="../../apps/traccar/icon.svg" width="48" height="48" alt=""> | [Traccar](../../apps/traccar) | Rastreie veículos e dispositivos por GPS. |

#### Inventário (6)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/attic/icon.svg" width="48" height="48" alt=""> | [Attic](../../apps/attic) | Inventário da casa: acompanhe tudo, perca nada. |
| <img src="../../apps/catalogit/icon.svg" width="48" height="48" alt=""> | [CatalogIT](../../apps/catalogit) | Controle o hardware e o software de uma equipe de TI. |
| <img src="../../apps/grocy/icon.svg" width="48" height="48" alt=""> | [Grocy](../../apps/grocy) | Mercado, estoque e tarefas da casa. |
| <img src="../../apps/homebox/icon.svg" width="48" height="48" alt=""> | [HomeBox](../../apps/homebox) | Mantenha um inventário de tudo o que você tem. |
| <img src="../../apps/koffan/icon.webp" width="48" height="48" alt=""> | [Koffan](../../apps/koffan) | Uma lista de compras compartilhada. |
| <img src="../../apps/rackpad/icon.svg" width="48" height="48" alt=""> | [Rackpad](../../apps/rackpad) | Inventário de racks, dispositivos e redes. |

#### Receitas (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/cookcli/icon.svg" width="48" height="48" alt=""> | [CookCLI](../../apps/cookcli) | Guarde suas receitas como arquivos de texto simples. |
| <img src="../../apps/mealie/icon.svg" width="48" height="48" alt=""> | [Mealie](../../apps/mealie) | Receitas, cardápio e lista de compras para a casa. |

#### Saúde e exercício (4)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/babybuddy/icon.png" width="48" height="48" alt=""> | [Baby Buddy](../../apps/babybuddy) | Registra o sono e as mamadas do bebê. |
| <img src="../../apps/opengym/icon.svg" width="48" height="48" alt=""> | [openGym](../../apps/opengym) | Um registro de treinos e de peso: rotinas e exercícios. |
| <img src="../../apps/optistack/icon.svg" width="48" height="48" alt=""> | [OptiStack](../../apps/optistack) | Controle suplementos e confira interações. |
| <img src="../../apps/wger/icon.svg" width="48" height="48" alt=""> | [wger](../../apps/wger) | Planeje e acompanhe os seus treinos. |

#### Manufatura (5)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/freecad/icon.svg" width="48" height="48" alt=""> | [FreeCAD](../../apps/freecad) | FreeCAD, no navegador. |
| <img src="../../apps/kicad/icon.png" width="48" height="48" alt=""> | [KiCad](../../apps/kicad) | KiCad, no navegador. |
| <img src="../../apps/manyfold/icon.svg" width="48" height="48" alt=""> | [Manyfold](../../apps/manyfold) | Organiza seus modelos de impressão 3D. |
| <img src="../../apps/octoprint/icon.svg" width="48" height="48" alt=""> | [OctoPrint](../../apps/octoprint) | A interface web da sua impressora 3D. |
| <img src="../../apps/thingport/icon.svg" width="48" height="48" alt=""> | [Thingport](../../apps/thingport) | Guarde os seus modelos 3D numa biblioteca. |

#### Gerenciadores de senhas (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/keepassxc/icon.svg" width="48" height="48" alt=""> | [KeePassXC](../../apps/keepassxc) | KeePassXC, no navegador. |
| <img src="../../apps/passbolt/icon.svg" width="48" height="48" alt=""> | [Passbolt](../../apps/passbolt) | Um gerenciador de senhas para equipes. |
| <img src="../../apps/vaultwarden/icon.svg" width="48" height="48" alt=""> | [Vaultwarden](../../apps/vaultwarden) | Um gerenciador de senhas que você hospeda. |

#### Videovigilância (1)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/frigate/icon.svg" width="48" height="48" alt=""> | [Frigate](../../apps/frigate) | Um gravador de câmeras de segurança que reconhece pessoas e objetos. |

#### Organização de viagens (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/adventurelog/icon.svg" width="48" height="48" alt=""> | [AdventureLog](../../apps/adventurelog) | Um diário de viagens para os seus roteiros e lugares. |
| <img src="../../apps/trek/icon.svg" width="48" height="48" alt=""> | [TREK](../../apps/trek) | Planeje viagens em grupo. |

### Web e publicação

#### Sistemas de gerenciamento de conteúdo (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/docusaurus/icon.svg" width="48" height="48" alt=""> | [Docusaurus](../../apps/docusaurus) | Escreva um site de documentação e veja ao vivo. |
| <img src="../../apps/grav/icon.svg" width="48" height="48" alt=""> | [Grav](../../apps/grav) | Um site sem banco de dados. |
| <img src="../../apps/wordpress/icon.svg" width="48" height="48" alt=""> | [WordPress](../../apps/wordpress) | A plataforma de sites e blogs. |

#### Análise de acessos (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/ackee/icon.svg" width="48" height="48" alt=""> | [Ackee](../../apps/ackee) | Estatísticas do seu site sem rastrear pessoas. |
| <img src="../../apps/tirreno/icon.svg" width="48" height="48" alt=""> | [tirreno](../../apps/tirreno) | Vigia os usuários do seu app contra fraude e abuso. |
| <img src="../../apps/umami/icon.svg" width="48" height="48" alt=""> | [Umami](../../apps/umami) | Análise de acessos simples e que respeita a privacidade. |

#### Mecanismos de busca (4)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/diskover/icon.svg" width="48" height="48" alt=""> | [Diskover](../../apps/diskover) | Indexa e busca os arquivos de um disco. |
| <img src="../../apps/searxng/icon.svg" width="48" height="48" alt=""> | [SearXNG](../../apps/searxng) | Pesquise na web sem ser rastreado. |
| <img src="../../apps/typesense/icon.svg" width="48" height="48" alt=""> | [Typesense](../../apps/typesense) | Um buscador rápido para os seus próprios apps. |
| <img src="../../apps/vane/icon.png" width="48" height="48" alt=""> | [Vane](../../apps/vane) | Pergunte e receba respostas com fontes. |

#### Plataformas de blog (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/ech0/icon.svg" width="48" height="48" alt=""> | [Ech0](../../apps/ech0) | Um microblog pessoal para as suas ideias. |
| <img src="../../apps/ghost/icon.webp" width="48" height="48" alt=""> | [Ghost](../../apps/ghost) | Uma plataforma de blog e newsletter. |

#### Encurtadores de URL (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/shlink/icon.svg" width="48" height="48" alt=""> | [Shlink](../../apps/shlink) | Seu encurtador de links, com estatísticas de visitas. |
| <img src="../../apps/slash/icon.svg" width="48" height="48" alt=""> | [Slash](../../apps/slash) | Nomes curtos para os links que você usa. |

### Dev e infraestrutura

#### Desenvolvimento de software (16)

##### Gerenciamento de APIs (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/hoppscotch/icon.svg" width="48" height="48" alt=""> | [Hoppscotch](../../apps/hoppscotch) | Teste APIs pelo navegador. |
| <img src="../../apps/supertokens/icon.svg" width="48" height="48" alt=""> | [SuperTokens](../../apps/supertokens) | O núcleo de autenticação com o qual o seu backend conversa. |

##### IDEs e ferramentas de dev (9)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/code-server/icon.png" width="48" height="48" alt=""> | [code-server](../../apps/code-server) | VS Code no navegador, no seu próprio servidor. |
| <img src="../../apps/gitea-runner/icon.svg" width="48" height="48" alt=""> | [Gitea Runner](../../apps/gitea-runner) | Executa os fluxos automáticos do seu Gitea. |
| <img src="../../apps/glitchtip/icon.svg" width="48" height="48" alt=""> | [GlitchTip](../../apps/glitchtip) | Rastreamento de erros compatível com o Sentry, uptime e logs. |
| <img src="../../apps/hishtory-server/icon.svg" width="48" height="48" alt=""> | [hiSHtory Server](../../apps/hishtory-server) | Sincroniza o histórico do terminal entre máquinas. |
| <img src="../../apps/it-tools/icon.svg" width="48" height="48" alt=""> | [IT Tools](../../apps/it-tools) | Ferramentas úteis para desenvolvedores, no navegador. |
| <img src="../../apps/jupyterlab/icon.svg" width="48" height="48" alt=""> | [JupyterLab](../../apps/jupyterlab) | Notebooks para rodar Python e documentar os resultados. |
| <img src="../../apps/phase/icon.svg" width="48" height="48" alt=""> | [Phase](../../apps/phase) | Segredos e chaves de API dos seus apps, no seu servidor. |
| <img src="../../apps/toolbx/icon.png" width="48" height="48" alt=""> | [Toolbx](../../apps/toolbx) | Shells Linux descartáveis para experimentar coisas. |
| <img src="../../apps/vscodium/icon.svg" width="48" height="48" alt=""> | [VSCodium](../../apps/vscodium) | VSCodium, no navegador. |

##### Gerenciamento de projetos (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/forgejo/icon.svg" width="48" height="48" alt=""> | [Forgejo](../../apps/forgejo) | Uma forja Git na sua casa. |
| <img src="../../apps/gitea/icon.svg" width="48" height="48" alt=""> | [Gitea](../../apps/gitea) | Um servidor Git simples para o seu código. |
| <img src="../../apps/plane/icon.svg" width="48" height="48" alt=""> | [Plane](../../apps/plane) | Planeje projetos com tarefas e ciclos. |

##### Testes (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/docker-android/icon.png" width="48" height="48" alt=""> | [Docker Android](../../apps/docker-android) | Um emulador de Android que você controla por ADB. |
| <img src="../../apps/mailpit/icon.svg" width="48" height="48" alt=""> | [Mailpit](../../apps/mailpit) | Captura os e-mails que seus apps enviam para você lê-los. |

#### Plataformas de autohospedagem (23)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/beszel/icon.svg" width="48" height="48" alt=""> | [Beszel](../../apps/beszel) | Mostra o quanto o seu servidor está ocupado. |
| <img src="../../apps/checkmate/icon.svg" width="48" height="48" alt=""> | [Checkmate](../../apps/checkmate) | Monitoramento de disponibilidade e servidores, com páginas de status. |
| <img src="../../apps/chromeos/icon.svg" width="48" height="48" alt=""> | [ChromeOS Flex](../../apps/chromeos) | ChromeOS Flex num container. |
| <img src="../../apps/dozzle/icon.svg" width="48" height="48" alt=""> | [Dozzle](../../apps/dozzle) | Leia os logs dos seus containers no navegador. |
| <img src="../../apps/glances/icon.svg" width="48" height="48" alt=""> | [Glances](../../apps/glances) | Um monitor de sistema no navegador. |
| <img src="../../apps/grafana/icon.svg" width="48" height="48" alt=""> | [Grafana](../../apps/grafana) | Gráficos e painéis para os seus dados. |
| <img src="../../apps/healthchecks/icon.svg" width="48" height="48" alt=""> | [Healthchecks](../../apps/healthchecks) | Avisa quando uma tarefa agendada deixa de rodar. |
| <img src="../../apps/infradeck/icon.svg" width="48" height="48" alt=""> | [Infradeck](../../apps/infradeck) | Monitore suas máquinas e containers. |
| <img src="../../apps/lunalytics/icon.svg" width="48" height="48" alt=""> | [Lunalytics](../../apps/lunalytics) | Monitoramento de disponibilidade com páginas de status. |
| <img src="../../apps/macos/icon.svg" width="48" height="48" alt=""> | [macOS](../../apps/macos) | macOS num container, visto pelo navegador. |
| <img src="../../apps/netdata/icon.svg" width="48" height="48" alt=""> | [Netdata](../../apps/netdata) | Monitoramento em tempo real com gráficos por segundo. |
| <img src="../../apps/prometheus/icon.svg" width="48" height="48" alt=""> | [Prometheus](../../apps/prometheus) | Coleta números sobre como os seus serviços funcionam. |
| <img src="../../apps/proxmox/icon.svg" width="48" height="48" alt=""> | [Proxmox VE](../../apps/proxmox) | Experimente o sistema de virtualização Proxmox. |
| <img src="../../apps/qemu/icon.svg" width="48" height="48" alt=""> | [QEMU](../../apps/qemu) | Linux ou qualquer ISO num container, visto pelo navegador. |
| <img src="../../apps/dsm/icon.svg" width="48" height="48" alt=""> | [Synology DSM](../../apps/dsm) | Synology DSM num container. |
| <img src="../../apps/traceway/icon.svg" width="48" height="48" alt=""> | [Traceway](../../apps/traceway) | Logs, traces, métricas e erros nativos do OpenTelemetry. |
| <img src="../../apps/umbrel/icon.svg" width="48" height="48" alt=""> | [Umbrel](../../apps/umbrel) | O umbrelOS e a loja de apps dele, num motor próprio. |
| <img src="../../apps/uptime-kuma/icon.svg" width="48" height="48" alt=""> | [Uptime Kuma](../../apps/uptime-kuma) | Avisa quando um serviço cai. |
| <img src="../../apps/windows/icon.svg" width="48" height="48" alt=""> | [Windows](../../apps/windows) | Windows num container, visto pelo navegador. |
| <img src="../../apps/windows-arm/icon.svg" width="48" height="48" alt=""> | [Windows ARM](../../apps/windows-arm) | Windows para ARM num container. |
| <img src="../../apps/wud/icon.svg" width="48" height="48" alt=""> | [WUD (What's Up Docker)](../../apps/wud) | Avisa quando os seus containers têm atualizações. |
| <img src="../../apps/zabbix/icon.svg" width="48" height="48" alt=""> | [Zabbix](../../apps/zabbix) | Monitora os seus servidores e a sua rede. |
| <img src="../../apps/zima/icon.svg" width="48" height="48" alt=""> | [ZimaOS](../../apps/zima) | ZimaOS, um sistema de servidor doméstico, num container. |

#### Pastebins (2)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/opengist/icon.svg" width="48" height="48" alt=""> | [Opengist](../../apps/opengist) | Seu próprio Gist: compartilhe trechos como repositórios Git. |
| <img src="../../apps/privatebin/icon.svg" width="48" height="48" alt=""> | [PrivateBin](../../apps/privatebin) | Um pastebin em que o servidor não sabe de nada. |

#### Gerenciamento de bancos de dados (3)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/influxdb/icon.svg" width="48" height="48" alt=""> | [InfluxDB](../../apps/influxdb) | Um banco de séries temporais para métricas e sensores. |
| <img src="../../apps/nocodb/icon.svg" width="48" height="48" alt=""> | [NocoDB](../../apps/nocodb) | Uma interface de planilha para os seus bancos de dados. |
| <img src="../../apps/phpmyadmin/icon.svg" width="48" height="48" alt=""> | [phpMyAdmin](../../apps/phpmyadmin) | Administre MySQL e MariaDB pelo navegador. |

#### Painéis pessoais (6)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/casa/icon.svg" width="48" height="48" alt=""> | [CasaOS](../../apps/casa) | Um painel para o servidor doméstico. |
| <img src="../../apps/dashy/icon.png" width="48" height="48" alt=""> | [Dashy](../../apps/dashy) | Uma página inicial personalizável para os seus serviços. |
| <img src="../../apps/glance/icon.svg" width="48" height="48" alt=""> | [Glance](../../apps/glance) | Um painel de feeds e informações numa página só. |
| <img src="../../apps/heimdall/icon.svg" width="48" height="48" alt=""> | [Heimdall](../../apps/heimdall) | Uma página inicial com links para os seus apps. |
| <img src="../../apps/homarr/icon.svg" width="48" height="48" alt=""> | [Homarr](../../apps/homarr) | Um painel com editor de arrastar e soltar. |
| <img src="../../apps/homepage/icon.svg" width="48" height="48" alt=""> | [homepage](../../apps/homepage) | Uma página inicial para o seu servidor doméstico. |

#### Servidores web (1)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/nginx/icon.svg" width="48" height="48" alt=""> | [nginx](../../apps/nginx) | Um servidor web para arquivos estáticos. |

#### IA generativa (9)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/agent-zero/icon.svg" width="48" height="48" alt=""> | [Agent Zero](../../apps/agent-zero) | Um agente de IA que trabalha num Linux próprio. |
| <img src="../../apps/anything-llm/icon.svg" width="48" height="48" alt=""> | [AnythingLLM](../../apps/anything-llm) | Converse com seus documentos usando qualquer modelo de IA. |
| <img src="../../apps/comfyui/icon.svg" width="48" height="48" alt=""> | [ComfyUI](../../apps/comfyui) | Gere imagens e vídeo a partir de um grafo de nós. |
| <img src="../../apps/hermes-agent/icon.svg" width="48" height="48" alt=""> | [Hermes Agent](../../apps/hermes-agent) | Um assistente de IA pessoal. |
| <img src="../../apps/librechat/icon.svg" width="48" height="48" alt=""> | [LibreChat](../../apps/librechat) | Uma interface de chat para vários provedores de IA, num lugar só. |
| <img src="../../apps/ollama/icon.svg" width="48" height="48" alt=""> | [Ollama](../../apps/ollama) | Rode grandes modelos de linguagem na sua própria máquina. |
| <img src="../../apps/open-notebook/icon.svg" width="48" height="48" alt=""> | [Open Notebook](../../apps/open-notebook) | Estude seus documentos com IA, como no NotebookLM. |
| <img src="../../apps/openwebui/icon.svg" width="48" height="48" alt=""> | [Open WebUI](../../apps/openwebui) | Uma interface de chat para modelos de IA. |
| <img src="../../apps/overtchat/icon.svg" width="48" height="48" alt=""> | [OvertChat](../../apps/overtchat) | Um chat auto-hospedado mais simples para os seus modelos. |

#### Acesso remoto (12)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/bield/icon.svg" width="48" height="48" alt=""> | [Bield](../../apps/bield) | Um painel de controle para todas as máquinas da sua tailnet. |
| <img src="../../apps/cjdns/icon.svg" width="48" height="48" alt=""> | [cjdns](../../apps/cjdns) | Um nó de rede mesh IPv6 cifrada. |
| <img src="../../apps/gluetun/icon.svg" width="48" height="48" alt=""> | [Gluetun](../../apps/gluetun) | Um cliente de VPN em container para outros containers. |
| <img src="../../apps/headscale/icon.svg" width="48" height="48" alt=""> | [Headscale](../../apps/headscale) | O seu próprio servidor para uma rede privada. |
| <img src="../../apps/neko/icon.svg" width="48" height="48" alt=""> | [neko](../../apps/neko) | Um navegador compartilhado para usar em conjunto. |
| <img src="../../apps/openssh-server/icon.png" width="48" height="48" alt=""> | [OpenSSH Server](../../apps/openssh-server) | Uma porta SSH para dentro de um container. |
| <img src="../../apps/reticulum/icon.svg" width="48" height="48" alt=""> | [Reticulum](../../apps/reticulum) | Uma pilha de rede mesh que funciona sobre qualquer enlace. |
| <img src="../../apps/rustdesk/icon.svg" width="48" height="48" alt=""> | [RustDesk](../../apps/rustdesk) | RustDesk, no navegador. |
| <img src="../../apps/tsdproxy/icon.svg" width="48" height="48" alt=""> | [tsdproxy](../../apps/tsdproxy) | Coloca os seus apps na sua tailnet automaticamente. |
| <img src="../../apps/webtop/icon.png" width="48" height="48" alt=""> | [Webtop](../../apps/webtop) | Webtop, no navegador. |
| <img src="../../apps/yggdrasil/icon.svg" width="48" height="48" alt=""> | [Yggdrasil](../../apps/yggdrasil) | Um nó de rede mesh IPv6 cifrada. |
| <img src="../../apps/zerotier/icon.svg" width="48" height="48" alt=""> | [ZeroTier](../../apps/zerotier) | Um nó ZeroTier para as suas redes virtuais. |

#### Utilitários de rede (13)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/authentik/icon.svg" width="48" height="48" alt=""> | [Authentik](../../apps/authentik) | Um servidor de login e de login único. |
| <img src="../../apps/cups/icon.svg" width="48" height="48" alt=""> | [CUPS](../../apps/cups) | Um servidor de impressão para as impressoras da sua rede. |
| <img src="../../apps/fcaptcha/icon.svg" width="48" height="48" alt=""> | [FCaptcha](../../apps/fcaptcha) | Um CAPTCHA invisível e auto-hospedado que reconhece agentes de IA. |
| <img src="../../apps/lan-orangutan/icon.svg" width="48" height="48" alt=""> | [LAN Orangutan](../../apps/lan-orangutan) | Descubra os aparelhos da sua rede. |
| <img src="../../apps/ldap-auth/icon.svg" width="48" height="48" alt=""> | [LDAP Auth](../../apps/ldap-auth) | Uma página de login e checagem LDAP para o nginx. |
| <img src="../../apps/librenms/icon.svg" width="48" height="48" alt=""> | [LibreNMS](../../apps/librenms) | Monitoramento de rede por SNMP: aparelhos, gráficos e alertas. |
| <img src="../../apps/librespeed/icon.svg" width="48" height="48" alt=""> | [LibreSpeed](../../apps/librespeed) | Um teste de velocidade da sua própria rede. |
| <img src="../../apps/netbootxyz/icon.svg" width="48" height="48" alt=""> | [netboot.xyz](../../apps/netbootxyz) | Instale um sistema operacional pela rede. |
| <img src="../../apps/netbox/icon.svg" width="48" height="48" alt=""> | [NetBox](../../apps/netbox) | A fonte da verdade da sua rede e dos seus equipamentos. |
| <img src="../../apps/smokeping/icon.png" width="48" height="48" alt=""> | [SmokePing](../../apps/smokeping) | Desenha a latência e a perda de pacotes. |
| <img src="../../apps/speedtest-tracker/icon.svg" width="48" height="48" alt=""> | [Speedtest Tracker](../../apps/speedtest-tracker) | Mede a velocidade da internet ao longo do tempo. |
| <img src="../../apps/upsnap/icon.png" width="48" height="48" alt=""> | [UpSnap](../../apps/upsnap) | Ligue as máquinas da sua rede pelo navegador. |
| <img src="../../apps/whoami/icon.svg" width="48" height="48" alt=""> | [whoami](../../apps/whoami) | Mostra a requisição que recebeu: host, IP e cabeçalhos. |

#### Proxy (5)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/haproxy-manager/icon.svg" width="48" height="48" alt=""> | [HAProxy Manager](../../apps/haproxy-manager) | Uma interface web para o HAProxy e seus certificados. |
| <img src="../../apps/nginx-proxy-manager/icon.svg" width="48" height="48" alt=""> | [Nginx Proxy Manager](../../apps/nginx-proxy-manager) | Um proxy reverso com interface web e Let's Encrypt. |
| <img src="../../apps/swag/icon.svg" width="48" height="48" alt=""> | [SWAG](../../apps/swag) | Um proxy nginx com certificados HTTPS grátis. |
| <img src="../../apps/tor/icon.svg" width="48" height="48" alt=""> | [Tor](../../apps/tor) | Um proxy que passa o seu tráfego pela rede Tor. |
| <img src="../../apps/zoraxy/icon.svg" width="48" height="48" alt=""> | [Zoraxy](../../apps/zoraxy) | Um proxy reverso com interface web e TLS. |

#### DNS (4)

| Logo | Aplicativo | Descrição |
| --- | --- | --- |
| <img src="../../apps/adguardhome/icon.svg" width="48" height="48" alt=""> | [AdGuard Home](../../apps/adguardhome) | Bloqueia anúncios e rastreadores em toda a sua rede. |
| <img src="../../apps/adguardhome-sync/icon.svg" width="48" height="48" alt=""> | [AdGuard Home Sync](../../apps/adguardhome-sync) | Copia a configuração de um AdGuard Home para outro. |
| <img src="../../apps/duckdns/icon.svg" width="48" height="48" alt=""> | [DuckDNS](../../apps/duckdns) | Mantém seu nome do DuckDNS no seu IP atual. |
| <img src="../../apps/pihole/icon.svg" width="48" height="48" alt=""> | [Pi-hole](../../apps/pihole) | Bloqueia anúncios e rastreadores na rede toda. |

<!-- services:end -->

**Nada atualiza sozinho.** Toda imagem é fixada — numa versão, ou num digest
onde o projeto não publica versão — e atualizada na mão; ver
[auto-update](./auto-update.md).

## A rede: Tailscale, Headscale ou só local

A tailnet faz parte do projeto, e uma escolha (perguntada pelo `bootstrap.sh`, trocada no painel em
**Configurações → Rede**, ou com `qh --network`) diz qual:

| Escolha | O que você tem |
| --- | --- |
| **Só local** | Sem tailnet. Os apps abrem na porta da LAN e o tsdproxy fica parado. O jeito mais simples. |
| **Tailscale** | O host entra numa tailnet do [Tailscale](https://tailscale.com) e o tsdproxy dá a cada serviço um nome HTTPS, acessível de qualquer lugar sem abrir porta. O Vaultwarden precisa dela: só decifra a sessão num contexto seguro. |
| **Headscale** | Uma rede sua, sem conta em terceiros: o projeto roda o [Headscale](https://headscale.net) (o app `headscale`), e o host e o tsdproxy entram nele. O Headscale não emite certificado HTTPS, então os apps ficam em HTTP na tailnet (o WireGuard ainda a cifra) e os que exigem HTTPS (Vaultwarden, Actual) precisam da escolha Tailscale. |

```bash
qh --network                                   # onde as coisas estão
qh --network local --apply
qh --network tailscale --apply
qh --network headscale --tailnet <your-tailnet> --apply     # --login-server URL se não for o endereço da LAN
```

O que pede root no host nunca roda às suas costas: o Tailscale é pacote do host (ele precisa *ser* o host na
rede), então é instalado pelo `install-tailscale.sh`, que mostra cada comando e pergunta antes de usar o `sudo` (o
bootstrap o oferece, e **Configurações → Rede** tem o botão **Instalar o Tailscale**, que abre o console do servidor com ele):
o gerenciador de pacotes da distro, ou `transactional-update` num host imutável (o reboot é seu). À mão é —

```bash
sudo transactional-update pkg install tailscale     # host imutável; depois reinicie
sudo systemctl enable --now tailscaled
sudo tailscale set --operator=$USER                  # deixa o painel fazer o login do host, sem root
```

— e todo o resto (o login, o servidor Headscale, o usuário e a chave dele, o secret e o `controlUrl` do tsdproxy, o
`TAILNET` das units, a atualização dos apps) são os passos do plano. Com o Tailscale, o tsdproxy pede uma chave
reutilizável do console de admin; com o Headscale, o projeto a cria. Trocar muda a label da porta proxiada dos apps
(uma atualização, que mantém os dados) e é reversível: `--network local` e depois `--network tailscale` é o caminho
de volta.

Sem tailnet, `qh --network local` grava a regra e para o tsdproxy; a regra de mais baixo nível sozinha continua
sendo `qh --set-access local`, que comenta as labels `tsdproxy.*` em vez de apagá-las.

## Ligando os apps arr

Com Sonarr, Radarr, Lidarr, Prowlarr, Bazarr e qBittorrent instalados (qualquer um deles), `qh --arr-link` (em seco; `--apply` para fazer, ou **Configurações → Rede → Ligar os apps arr** no painel) apresenta um ao outro pelas APIs deles. **Só mexe no que falta ou ainda está no padrão de fábrica**:

- **Pastas:** `/data/torrents/{tv,movies,music}` e `/data/media/{tv,movies,music}` na raiz de mídia, uma árvore só, para a importação virar hardlink; a pasta raiz de cada app.
- **Importação:** renomeação ligada, com o esquema do [TRaSH Guides](https://trash-guides.info/) (o Lidarr mantém os formatos dele), e hardlink em vez de cópia.
- **Downloads:** o qBittorrent como cliente de cada app, gravando em `/data/torrents`, com uma categoria por app e a pasta dela (gerenciamento automático de torrents ligado). Esta parte pede o login dele (defina uma senha nele antes; até lá ele cria uma temporária a cada início): `QH_QBIT_USER` e `QH_QBIT_PASS` no terminal, dois campos no painel (vão pela entrada padrão, não são guardados).
- **Ligações:** Sonarr, Radarr e Lidarr como aplicações do Prowlarr; Sonarr e Radarr conectados ao Bazarr.

Indexadores, perfis de qualidade (o Recyclarr aplica os do TRaSH), idiomas de legenda e o que monitorar continuam sendo escolha sua.

O hardlink pede que todos os apps gravem como o mesmo usuário: os arr e os clientes de download vêm com `PUID=0`, que no Podman rootless é o seu próprio usuário. Uma instalação feita antes disso mantém o `.env` com `PUID=1000`; para mudar, ponha `PUID=0` e `PGID=0` e rode `podman unshare chown -R 0:0` na pasta de mídia.

## Num servidor ARM

Quase toda imagem aqui publica variante `arm64` e instala sem mudança. Três
não publicam, e levam o serviço junto:

| Imagem | Serviço |
| --- | --- |
| `dockurr/macos` | `macos` |
| `dockurr/chromeos` | `chromeos` |
| `quay.io/toolbx/arch-toolbox` | `toolbx-arch` |

Nos serviços de VM quem decide é o convidado, não a imagem: o KVM só acelera
convidado da mesma arquitetura. O `windows`
é pra x86_64 e o `windows-arm` pra ARM64.

## Documentação

| | |
| --- | --- |
| [Instalando e operando](./instalacao.md) | instalar, atualizar, backup, restaurar, remover |
| [Recuperação e migração](./recuperacao.md) | a máquina morreu, ou você está mudando de host |
| [Sandboxes](./sandboxes.md) | agentes de código numa microVM própria (`qh --sandbox`) |
| [Referência](./referencia.md) | onde cada arquivo mora, e um `.container` anotado |
| [O manifesto do app](./manifesto.md) | `apps/<app>/app.json`: tudo o que um app diz de si mesmo |
| [Auto-update](./auto-update.md) | por que nada atualiza sozinho |
| [Endurecimento, o que foi medido](./endurecimento.md) | o que cada imagem aceitou, e os erros do que ela recusou |
| [Ferramentas](./ferramentas.md) | `qh-check` e `qh-updates` |
