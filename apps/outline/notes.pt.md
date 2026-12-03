**O Outline só entra por um provedor de login único, então não dá para usá-lo até você conectar um.** Ele não tem senhas nem cadastro próprio: a primeira pessoa que entrar pelo provedor cria o workspace e vira administradora, então conecte-o antes que qualquer outra pessoa chegue ao endereço.

**Para conectar um provedor OIDC** (Authentik, Keycloak, Authelia e outros):
1. No provedor, crie um aplicativo OAuth/OIDC para o Outline com o endereço de retorno `<o endereço do app>/auth/oidc.callback`, e anote o id e o segredo do cliente.
2. Nas variáveis do app, defina `OIDC_CLIENT_ID` e, se o seu provedor não for um Authentik desta tailnet (o que os padrões supõem), `OIDC_AUTH_URI`, `OIDC_TOKEN_URI` e `OIDC_USERINFO_URI`, e salve. Os quatro não podem ficar vazios: o app se recusa a subir com um segredo de cliente e sem id de cliente.
3. Coloque o segredo do cliente: a instalação guardou um valor provisório (`later`), então rode `qh outline --secret outline-oidc-client-secret --apply` e cole o verdadeiro. O app reinicia.

**O e-mail** (convites e notificações) é opcional e separado do login: descomente e preencha as linhas `SMTP_*` nas variáveis do app.

**Os envios** ficam na pasta de dados e os documentos no PostgreSQL; o Redis guarda o estado da edição ao vivo e as filas. O backup do painel para o app e copia os dados.

**A licença é a Business Source License 1.1**: livre para uso seu, mas você não pode oferecer o Outline a terceiros como um serviço comercial de documentos.
