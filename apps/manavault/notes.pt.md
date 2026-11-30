**Primeiro acesso.** Entre com a senha que a instalação mostrou (há uma única conta de dono, sem nome de usuário). No primeiro boot o app baixa o catálogo do Scryfall em segundo plano: a busca de cartas e as importações funcionam quando ele termina, e Configurações → Logs do servidor avisa.

**O endereço.** Abra pelo endereço da tailnet (https). Os cookies são seguros e as atualizações ao vivo só aceitam o nome configurado, então a porta `http` local não entra; para usar outro endereço também, liste-o em `MANAVAULT_ALLOWED_ORIGINS` (Configurar).

**Trocar a senha.** Substitua o secret `manavault-password` e reinicie: o hash é feito a cada início.

**A chave secreta.** O `manavault-secret-key` cifra as sessões e as credenciais de IA e de backup na nuvem salvas no app; perder ou trocar a chave significa digitá-las de novo. Ela entra no backup da loja.

**Backups.** O app também agenda backups na nuvem (Google Drive, S3) em Configurações. O backup da loja para o app durante a cópia da pasta.
