**Entre** com `admin` e a senha que a instalação mostra (o botão de login do painel mostra de novo): o Pinchflat não tem contas próprias, então este login do navegador é a única tranca.

**Primeiros passos**: crie um *Media Profile* (qualidade, legendas, nomes dos arquivos: os modelos *Jellyfin* e *Plex* organizam os arquivos como séries), depois uma *Source* com a URL do canal ou da playlist. Os vídeos vão para `youtube/` dentro da pasta de mídia (`MEDIA_DATA_DIR`); adicione essa pasta como biblioteca no Jellyfin.

**O yt-dlp se atualiza a cada início.** O YouTube muda com frequência, e a cópia dentro da imagem é a da release dela; o Pinchflat baixa o yt-dlp mais novo quando sobe, então reiniciar resolve quando os downloads começam a falhar. A imagem é fixada por digest, porque o projeto publica a última release só como `latest`.

**Vídeos com restrição de idade ou só para membros** pedem os seus cookies do YouTube: exporte-os como `cookies.txt` em `config/extras/` e ligue-os nas configurações da fonte.
