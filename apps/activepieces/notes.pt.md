**Primeiro acesso.** Não há conta padrão: a primeira que você criar vira a administradora. O cadastro continua aberto a quem alcançar o endereço, então crie a sua logo depois de instalar.

**Webhooks e OAuth.** O app monta os links a partir de `AP_FRONTEND_URL` (o endereço da tailnet, por padrão). Um serviço de fora da sua tailnet não alcança um webhook ali: para isso, aponte o endereço para um público (um Funnel ou um túnel) nas variáveis do app e reinicie.

**Duas formas de rodar** (escolhidas na instalação e mantidas: mudar depois significa remover o app com os dados e instalar de novo).
- *Um container, banco embutido* (o padrão): o banco (PGlite) e a fila ficam dentro do container, e os dados são uma pasta só. Usa uns 1,5 GB logo depois de subir e 2,5 GB depois que os fluxos rodam. Não escala para vários nós e passar para o PostgreSQL depois significa recomeçar.
- *PostgreSQL e Redis em containers próprios*, como o compose oficial: o app serve a interface e a API, um worker roda os fluxos (o compose roda cinco; um basta para um servidor pequeno), e o PostgreSQL (com pgvector) e o Redis guardam os dados e a fila. Conte com uns 4 GB de RAM.

**O código dos fluxos roda dentro do container** (`AP_EXECUTION_MODE=UNSANDBOXED`), como no compose oficial: rode só fluxos e peças em que você confia. Uma parada espera os fluxos em execução, por até 12 minutos.
