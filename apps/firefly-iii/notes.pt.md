**Primeiro acesso: cadastre-se na hora.** A primeira conta que se cadastra vira a dona, e o Firefly III passa a funcionar em modo de usuário único: ninguém mais consegue se cadastrar (para acrescentar pessoas, desligue o modo de usuário único nas configurações de administração). Até a sua existir, qualquer um que chegue ao endereço pode reivindicar a instância.

**O container de cron faz parte**: às 3h de cada dia ele chama o app para rodar as transações recorrentes, os orçamentos automáticos, os lembretes de contas e as cotações de câmbio. Sem ele nada disso acontece.

**Um token de API** (para o Data Importer, apps ou scripts) se cria em *Opções → Perfil → OAuth*. Se falhar com `Personal access client not found`, crie esse cliente uma vez: `podman exec firefly-iii php artisan passport:client --personal --name="Personal" --provider=users`.

**Importar extratos** é função do Data Importer, um app à parte do mesmo projeto que não vem instalado aqui. **O e-mail** (relatórios, lembretes de contas) pede linhas `MAIL_*` nas variáveis do app.

**Dois bancos à escolha** na instalação personalizada: MariaDB (o que o compose do projeto usa, o padrão) ou SQLite (um container a menos; os dados são um arquivo na pasta de banco). O backup do painel para o app e copia as pastas.
