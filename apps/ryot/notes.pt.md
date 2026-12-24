**Primeiro acesso**: abra o endereço e cadastre a sua conta: a primeira é a administradora. Depois feche o cadastro com `USERS_ALLOW_REGISTRATION=false` no arquivo de configuração. A senha mostrada nesta página não é o seu login: é o **token de acesso de administrador**, pedido pelas ações administrativas.

Filmes e séries precisam de um token do TMDB, e jogos, de um client ID e secret da Twitch; os dois vão no arquivo de configuração. Livros funcionam sem chave.

O projeto coleta estatística anônima de uso por padrão; `DISABLE_TELEMETRY=true` desliga. Os recursos Pro exigem uma chave paga do projeto.
