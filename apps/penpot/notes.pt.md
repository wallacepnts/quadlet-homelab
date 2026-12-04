**Primeiro acesso: crie a sua conta logo.** O cadastro é aberto e o e-mail não é verificado, então, até as pessoas que você quer terem contas, qualquer um que alcance o endereço pode criar uma. Quando elas existirem, acrescente `disable-registration` em `PENPOT_FLAGS` nas variáveis do app (o front end e o back end leem) e reinicie.

**É uma pilha inteira, como o compose do projeto entrega**: o front end (o app em si), o back end, o exportador que gera PNG, SVG e PDF num navegador sem tela, o console de administração (`/admin` no mesmo endereço, com o login do próprio projeto), o servidor MCP para assistentes de IA, o PostgreSQL, o Valkey e o Mailpit. O back end e o exportador são pesados (uns 1,7 GB e 1 GB de memória em uso).

**O endereço importa**: `PENPOT_PUBLIC_URI` nas variáveis do app tem de ser o que você digita no navegador (o da tailnet por padrão). O console de administração guarda uma cópia própria dele, então troque nos dois.

**O Mailpit é o captador de e-mail de saída do projeto**: nada sai da máquina. A recuperação de senha e os convites chegam na página dele (`penpot-mail` na tailnet). Para enviar de verdade, ponha o seu servidor SMTP nas variáveis `PENPOT_SMTP_*` do back end.

**As estatísticas de uso estão desligadas** (o compose do projeto as liga); defina `PENPOT_TELEMETRY_ENABLED=true` nas variáveis do back end para enviá-las.

**Os seus arquivos** estão no banco e na pasta de assets (imagens enviadas e exportações). O backup do painel para o app e copia os dois.
