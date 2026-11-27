**Primeiro acesso.** Não há conta padrão. Uma instalação nova abre a página de configuração do administrador (`/admin/setup`): a primeira conta que você criar ali vira a administradora. Faça isso logo depois de instalar, antes que outra pessoa alcance o endereço.

**O endereço.** O app monta os links de compartilhamento, os convites e os retornos de login a partir de `AFFINE_SERVER_EXTERNAL_URL` (o endereço da tailnet, por padrão). Abra por esse endereço; para publicar documentos fora da sua tailnet, aponte-o para um público (um Funnel ou um túnel) nas variáveis do app e reinicie.

**Três containers.** O servidor faz a migração do banco sozinho antes de iniciar (o compose oficial faz isso num container de uso único à parte), o PostgreSQL com pgvector guarda os dados e o Redis guarda a fila e o cache. Os documentos e os anexos ficam na pasta de armazenamento do app e no banco: o backup para o app e copia os dois.

**Os apps de desktop e de celular** se conectam ao seu servidor pelo endereço dele, em "Self-hosted" na tela de login.
