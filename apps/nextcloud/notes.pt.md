**Entrar.** Abra o endereço do app e entre com o usuário `admin` e a senha mostrada na instalação (é um secret gerado). O administrador e o banco são feitos no primeiro início, então não há instalador para percorrer.

**O endereço.** O Nextcloud só responde aos endereços da lista de domínios confiáveis. A instalação coloca o da tailnet; para abrir também pela rede local, acrescente esse endereço (com a porta) com `podman exec -u www-data nextcloud php occ config:system:set trusted_domains 3 --value=192.168.1.10:8140` (use o seu número e o seu endereço). O endereço da tailnet é https e o local é http; os dois funcionam.

**Qual banco.** O SQLite é o padrão e basta para uma pessoa ou poucas. Para muitos usuários ou muitos arquivos, escolha o PostgreSQL ou o MariaDB na instalação: trocar depois é possível (`occ db:convert-type`), mas dá trabalho.

**Qual servidor web.** O Apache é o padrão. O PHP-FPM com nginx é mais leve sob carga, ao custo de mais um container; com ele o endereço é servido pelo container do nginx.

**As tarefas em segundo plano** rodam num container próprio (cron), a cada cinco minutos. Se a página de administração avisar que a última tarefa foi há muito tempo, olhe o `nextcloud-cron`.

**As atualizações** vão uma versão principal por vez (o Nextcloud não pula versões): a loja pede `--major` para um salto, e o mais seguro é atualizar por cada principal em sequência, com um backup antes.
