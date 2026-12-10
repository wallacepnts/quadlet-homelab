O Unpackerr não faz nada até você ligar um app no `.env` dele (`~/.config/containers/env/unpackerr.env`): tire o `#` do bloco do Sonarr, Radarr ou Lidarr, cole a chave de API do app e ponha a pasta onde o cliente de download grava (`/data/torrents` no layout que os outros apps de mídia usam). O caminho tem de ser o mesmo que o Sonarr e o Radarr enxergam, por isso este container também monta a pasta de mídia em `/data`. Reinicie depois de editar.

A página web (porta 5656) mostra o que ele está extraindo; defina a senha na primeira visita. Ele também extrai uma pasta qualquer: acrescente `UN_FOLDER_0_PATH=/data/autoextract` e `UN_FOLDER_0_INTERVAL=1s` (os mounts de container costumam perder os eventos de arquivo, daí o intervalo).

A imagem é um binário só, sem shell, então a unit não consegue sondá-la por dentro: o systemd espera a página responder na porta publicada antes de dar a subida por concluída.
