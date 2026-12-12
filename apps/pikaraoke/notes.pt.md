Abra o endereço na TV e acrescente `/splash` (a tela do player); os convidados leem o QR code dela para pôr músicas na fila. As suas próprias músicas vão em `~/.config/containers/volumes/pikaraoke/songs/`.

Enquanto você não definir uma senha de administrador (página Informações), todo mundo que abrir o endereço controla a reprodução e pode desligar o player. Defina lá; ela fica salva em `~/.config/containers/volumes/pikaraoke/data/`.

As músicas vêm do YouTube na hora. A imagem é somente leitura, então a atualização automática do baixador (yt-dlp) falha com um erro no log e vale a versão que veio na imagem; quando o YouTube mudar e os downloads pararem, atualize o app para uma imagem mais nova.
