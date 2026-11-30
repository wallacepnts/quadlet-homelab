**Primeiro acesso.** A primeira pessoa que abrir o OpenTodo cria a conta do **dono**, então faça isso logo depois da instalação. O cadastro fica fechado: convide gente com um link em Configurações → Pessoas (ou ligue `OPENTODO_ALLOW_SIGNUP` nas configurações do app, em Configurar).

**O endereço.** Abra pelo endereço da tailnet (https). O servidor recebe esse nome como endereço base e recusa um pedido de navegador feito para outro, então a porta `http` local não entra. As passkeys funcionam pelo mesmo motivo: pedem esse endereço https.

**Celulares e agenda.** Os apps de iOS e Android e a extensão do navegador pedem o endereço do servidor: o mesmo da tailnet, então o celular precisa estar na tailnet. O CalDAV, o endpoint MCP para assistentes de IA e o push web são chaves nas Configurações (ou nas configurações do app aqui).

**Backups.** O dono pode agendar backups em Configurações → Backups (numa pasta, no S3 e outros). O backup da loja para o app durante a cópia, como nos outros.

**Atualizações.** A imagem segue as releases do projeto; a loja mostra uma nova e atualiza.
