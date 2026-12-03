**Primeiro acesso: crie a sua conta na hora.** O cadastro fica aberto a quem chegar ao endereço, e a primeira conta (id 1) é a de administrador. Quando a sua existir, ponha `NEXT_PUBLIC_DISABLE_REGISTRATION` em `true` nas variáveis do app (e depois convide as pessoas pela página de admin).

**Para salvar**: cole um link, ou use a extensão do navegador ou o app do celular (aponte-os para o endereço da tailnet e crie um token em *Settings → Access Tokens*). Cada link leva alguns segundos: o worker o abre num Chromium sem tela e guarda uma captura de tela, um PDF, um HTML de arquivo único e uma cópia legível na pasta de dados (`archives/`). Páginas atrás de login são salvas como a página de login. O arquivo cresce com a biblioteca.

**A busca** é feita pelo Meilisearch, na rede própria do app, com o índice numa pasta própria; os links em si ficam no PostgreSQL.

**Para convidar pessoas para uma coleção**, elas precisam de uma conta aqui: o Linkwarden não tem edição anônima, só coleções públicas somente para leitura.
