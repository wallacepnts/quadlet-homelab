**Primeiro acesso: entre com `admin@example.com` e a senha `12345678`, e troque-a na hora.** O app pede uma senha nova nesse primeiro login; até você fazer isso, qualquer um que chegue ao endereço entra como administrador. Depois troque o e-mail no seu perfil e crie as demais contas (ou ligue o login único) em *Administração*.

**Esta é a Wiki.js 3**, uma reescrita da linha 2.x: ela precisa do PostgreSQL (não existe mais SQLite) e não é uma atualização direta de uma wiki 2.x. Os envios das páginas ficam no banco, então o backup do painel (que para o app e copia os dados) os cobre.

**O e-mail** (convites, redefinição de senha) precisa de um servidor SMTP, configurado em *Administração → E-mail*; sem um, crie você mesmo as contas.
