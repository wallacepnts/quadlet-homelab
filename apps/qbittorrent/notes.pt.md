**Primeiro acesso: a senha está no log.** O qBittorrent começa com o usuário `admin` e uma senha temporária que ele imprime a cada início até você definir uma: abra os *Logs* do app no painel e procure `A temporary password is provided for this session`. Depois defina a sua em *Tools → Options → WebUI*.

**Os downloads vão para a pasta de mídia** (`MEDIA_DATA_DIR`, montada em `/data` e em `/downloads`, o caminho de salvamento padrão da imagem): ponha o *Default Save Path* em `/data/torrents` (ou na pasta que o seu Sonarr e Radarr esperam) para eles acharem os arquivos. Desses apps, o endereço é `qbittorrent` porta `8169`.

**A porta web é a mesma dos dois lados** (8169): o qBittorrent responde 401 a uma requisição numa porta que não é a dele, então trocá-la é trocar `QBT_WEBUI_PORT` e os dois lados do `PublishPort` juntos. Os torrents usam a porta 6882 (TCP e UDP); abra-a no roteador para pares que chegam de fora.

**Qual imagem**: por padrão a do próprio projeto (`qbittorrentofficial/qbittorrent-nox`). A instalação personalizada pode escolher a da linuxserver.io. A escolha é mantida: as duas guardam as configurações em arquivos diferentes, então trocar depois começa uma configuração nova.
