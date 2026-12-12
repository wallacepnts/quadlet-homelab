A primeira conta se cria com um **código de configuração** que o app imprime no log ao iniciar: `journalctl --user -u overtchat | grep setup`. Modelos, busca e fala são adicionados depois em Configurações; esta instalação é a pilha mínima do projeto (o app e o Redis), sem o SearXNG, o Kokoro, a transcrição de voz e o sandbox de código que o projeto também oferece.

Abra pelo endereço da tailnet: o cookie de login e o Host Connector (agentes de código no seu computador) usam o `BETTER_AUTH_URL`.
