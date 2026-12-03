**Primeiro acesso: a senha está no log.** O qBittorrent começa com o usuário `admin` e uma senha temporária que ele mostra a cada início até você definir uma: abra os *Logs* do app no painel e procure `A temporary password is provided for this session`. Depois defina a sua em *Ferramentas → Opções → WebUI*.

**Os downloads vão para a pasta de mídia** (`MEDIA_DATA_DIR`, montada em `/data`): ponha o *Caminho padrão para salvar* em `/data/torrents` (ou na pasta que o seu Sonarr e Radarr esperam) para eles acharem os arquivos. A partir desses apps, o endereço é `qbittorrent` porta `8169`.

**A porta web é a mesma dos dois lados** (8169): o qBittorrent responde 401 a uma requisição numa porta que não é a dele, então mudá-la é mudar o `WEBUI_PORT` e os dois lados do `PublishPort` juntos. Os torrents usam a porta 6882 (TCP e UDP); abra-a no roteador para receber pares.
