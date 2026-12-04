**Primeiro acesso: crie a sua conta na hora.** A primeira conta que se cadastra vira a super administradora. Até ela existir, qualquer um que chegue ao endereço pode reivindicar a instância. Depois você convida o resto da equipe em *Team & Settings* (os membros).

**Três jeitos de rodar**, escolhidos na instalação personalizada e mantidos (mudar depois é mover os dados, então o app recusa):
- *SQLite, um container* (o padrão, o primeiro jeito que o README do projeto mostra): todos os dados são um arquivo na pasta de dados do app.
- *PostgreSQL*: o segundo jeito do README, para mais dados ou muitos usuários.
- *PostgreSQL, Redis e um worker*: o compose de produção do projeto, com os trabalhos em segundo plano num container próprio.

**O endereço importa**: o `NC_SITE_URL` nas variáveis do app tem de ser o que você digita no navegador (o da tailnet, por padrão), já que os links de convites, de visões compartilhadas e de e-mails são montados a partir dele.

**Ele também lê um banco que já existe** (PostgreSQL, MySQL, SQLite): adicione-o como fonte externa numa base, e o NocoDB o mostra como ele é, sem mover os dados para o dele.

**Os anexos** vão para a pasta de dados. O backup do painel para o app e a copia (e a pasta do PostgreSQL, nos outros modos).
