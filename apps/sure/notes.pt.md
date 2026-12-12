A primeira conta cadastrada vira a administradora; o modo de cadastro (aberto, só por convite, fechado) fica em Configurações: feche-o depois de entrar. Não há login padrão.

Ele roda um processo web e um worker Sidekiq na mesma imagem; o worker faz os trabalhos em segundo plano (saldos, patrimônio líquido, sincronizações). Se a página disser "nenhum worker do Sidekiq está conectado", o `sure-worker` ainda está subindo (ele sobe depois da unit web) ou está parado.

**O endereço da tailnet (HTTPS) funciona como vem; o da LAN em HTTP puro não**: o `RAILS_ASSUME_SSL=true` do `sure.env` faz o Rails recusar o cadastro e o login por HTTP (`The change you wanted was rejected`). Numa instalação só pela LAN (`--access local`), ponha `false` e reinicie o `sure`; o endereço da tailnet deixa de funcionar.

Os sidecars opcionais de `backup` do projeto não entram: o backup do painel cobre as pastas de dados. O assistente de IA precisa de `OPENAI_ACCESS_TOKEN` (ou de um servidor compatível) no `sure.env`.
