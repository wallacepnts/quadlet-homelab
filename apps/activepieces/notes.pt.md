**Primeiro acesso.** Não há conta padrão: a primeira que você criar vira a administradora. O cadastro continua aberto a quem alcançar o endereço, então crie a sua logo depois de instalar.

**Webhooks e OAuth.** O app monta os links a partir de `AP_FRONTEND_URL` (o endereço da tailnet, por padrão). Um serviço de fora da sua tailnet não alcança um webhook ali: para isso, aponte o endereço para um público (um Funnel ou um túnel) nas variáveis do app e reinicie.

**Um container, banco embutido.** Esta instalação usa o modo "hobbyist" do projeto: o banco (PGlite) e a fila ficam dentro do container, e os dados são o único volume. Ele não escala para vários nós e passar para o PostgreSQL depois significa recomeçar. Usa uns 2 GB de RAM em repouso.

**O código dos fluxos roda dentro do container** (`AP_EXECUTION_MODE=UNSANDBOXED`), como no compose oficial: rode só fluxos e peças em que você confia. Uma parada espera os fluxos em execução, por até 12 minutos.
