**Primeiro acesso: a conta já está criada.** O primeiro início a cria a partir de `IN_USER_EMAIL` (padrão `admin@example.com`) e da senha que está nas *Credenciais* do painel; entre com elas e troque as duas nas configurações do app. Para usar outro e-mail, troque `IN_USER_EMAIL` nas variáveis do app **antes do primeiro início**.

**O endereço importa**: `APP_URL` nas variáveis do app tem de ser o que você digita no navegador (o da tailnet por padrão), já que os links das faturas e do portal do cliente são montados a partir dele.

**O e-mail só vai para o log por padrão** (`MAIL_MAILER=log`): para enviar faturas de verdade, defina `MAIL_MAILER=smtp` e os dados do seu servidor nas variáveis do app e reinicie.

**A pilha**: o nginx na frente do app (PHP-FPM, os workers de fila e o agendador num container só), o MySQL e o Redis, como o compose do projeto entrega. Os PDFs são feitos por um Chrome sem tela no container do app, por isso ele usa uns 650 MB. O cliente normal é um navegador (não um script); para a API, a requisição precisa do cabeçalho `X-Requested-With: XMLHttpRequest`.

**Os seus dados** estão no MySQL e na pasta `storage` (logos, anexos e documentos). O backup do painel para o app e copia os dois.
