**Primeiro acesso: crie a sua conta logo.** A primeira tela é um assistente que cria o primeiro usuário, o administrador; até ele ser feito, qualquer um que alcance o endereço pode tomá-lo. Depois acrescente mais usuários na área de administração.

**A biblioteca**: a pasta que você escolheu (`ROMM_LIBRARY_DIR`, `~/romm` por padrão) tem de conter uma pasta `roms` com uma pasta por plataforma, com os nomes que o RomM espera (`nes`, `snes`, `gba`, `psx`...; veja "Folder structure" na documentação do projeto), e os jogos ficam dentro. Depois de pôr arquivos ali, rode uma varredura pela interface.

**Capas e descrições precisam de um provedor de metadados.** O Hasheous funciona sem chave; para os outros (ScreenScraper, RetroAchievements, SteamGridDB, IGDB) ponha as suas chaves nas variáveis do app, tirando o comentário das linhas, e reinicie. Sem nenhum, os jogos aparecem pelo nome do arquivo.

**Jogar no navegador** (EmulatorJS) funciona para muitos consoles sem instalar nada; os saves e estados ficam por usuário na pasta `assets`. Seus arquivos de jogo nunca são movidos nem alterados por uma varredura.

**Os seus dados** estão no MariaDB e nas pastas `assets`, `config` e `resources` do app; os jogos ficam na sua própria pasta, que o backup do painel não copia. O backup para o app e copia o resto.
