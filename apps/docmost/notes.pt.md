**Primeiro acesso: abra o endereço e crie o workspace na hora.** A primeira tela cria o workspace e o dono dele; até você fazer isso, qualquer um que chegue ao endereço pode reivindicá-lo. Depois convide as pessoas por e-mail ou compartilhe um link de convite em *Configurações → Membros*.

**Convites e redefinições de senha são enviados por e-mail**, e o app não tem servidor de e-mail: defina `MAIL_DRIVER`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD` e `MAIL_FROM_ADDRESS` nas variáveis do app. Sem elas, copie o link de convite da página de membros e envie você mesmo.

**O endereço importa**: o `APP_URL` tem de ser o que você digita no navegador (o da tailnet, por padrão), já que os links dos convites são montados a partir dele.

**Os envios** (imagens e anexos) vão para a pasta de armazenamento, e as páginas para o PostgreSQL; o Redis só guarda o estado da edição ao vivo e as filas. O backup do painel para o app e copia os dados.
