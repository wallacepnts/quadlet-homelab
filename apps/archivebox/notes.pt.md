**Entre pelo endereço da tailnet.** O login é `admin` com a senha que a instalação mostra (o botão de login do painel mostra de novo). O endereço tem de ser o da tailnet: o ArchiveBox marca o cookie de login como *Secure* porque o `BASE_URL` dele é https, então um navegador no endereço local simples (`http://<ip>:8164`) não consegue entrar (403). Com o acesso só local, troque `BASE_URL` e `CSRF_TRUSTED_ORIGINS` nas variáveis do app por esse endereço `http://`.

**Adicionar páginas**: *Add* na interface aceita URLs, uma exportação de favoritos ou um feed RSS; a extensão do navegador (ArchiveBox Exporter) manda as páginas direto do navegador, com uma chave de API criada no admin. Cada página leva cerca de um minuto: roda um Chromium sem tela e uns vinte extratores.

**Nada é público por padrão**: o índice pede login (`PUBLIC_INDEX=False`) e nada vai para o archive.org (`ARCHIVEDOTORG_ENABLED=False`). O JavaScript das páginas arquivadas não roda quando você as revê (`SERVER_SECURITY_MODE=safe-onedomain-nojsreplay`), o que impede uma página arquivada de agir na sua sessão.

**Ele cresce**: cada página guarda várias cópias completas. Fique de olho no tamanho da pasta de dados.
