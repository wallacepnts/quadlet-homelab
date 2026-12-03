**O acesso é uma senha só, sem nome de usuário.** A instalação a gera; o botão de login do painel mostra de novo. Por baixo, o servidor guarda só um hash dela (Argon2id, feito na instalação a partir dessa senha), então trocar a senha depois significa refazer os secrets do app, e não editar um campo.

**Tudo fica no seu servidor**: contas, posições e transações ficam num arquivo SQLite na pasta de dados. As cotações e o câmbio são buscados em fontes públicas pelo próprio servidor; nada da sua carteira sai dele.

**Para começar**: crie uma conta, depois importe o histórico de um CSV (*Activities → Import*) ou lance as transações à mão. O endereço tem de ser o da tailnet: o servidor só aceita login vindo da própria origem (`WF_CORS_ALLOW_ORIGINS`), então o endereço local simples é recusado.
