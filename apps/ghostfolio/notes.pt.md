**Primeiro acesso: crie a sua conta na hora e guarde o token de segurança.** Não há e-mail nem senha: o cadastro entrega um token de segurança longo, mostrado uma vez, e esse token é a única forma de entrar, sem recuperação se você o perder. A primeira conta é a de administrador. O cadastro fica aberto a quem chegar ao endereço até você desligá-lo na página de administração (a configuração `isUserSignupEnabled`).

**As cotações vêm de provedores públicos de dados** que o app acessa pela internet; um ativo que os provedores não conhecem ainda pode ser acompanhado com um preço manual. Lance as compras, vendas e dividendos como *atividades*, uma a uma ou importando um CSV.

**A fila é protegida por senha** (o secret `ghostfolio-redis-password`), como faz o compose do projeto.

**O PostgreSQL 15** é o que o compose do projeto usa e o que o app exige: não há banco mais leve para escolher. O backup do painel para o app e copia os dados.
