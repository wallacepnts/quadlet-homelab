**Nada é guardado no servidor.** O editor roda no navegador, então os documentos ficam no aparelho (abra e salve `.docx`/`.odt` pelo navegador); o servidor só entrega a página, que também funciona offline depois de instalada como app.

**Edição compartilhada** é a opção de instalação: com o relay, o app oferece *Colaborar…*. Ponha em `ALLOWED_ORIGINS`, nas variáveis do relay, o endereço em que as pessoas realmente abrem (o da tailnet por padrão; com `--access local` é `http://<ip-do-host>:8116`), senão o relay recusa a conexão com 403.

**Assistente de IA, ditado e modelos pelo servidor** (as variáveis `EDENTEXT_*` do `docs/self-hosting.md` do projeto) fazem a imagem escrever a configuração dela ao subir, o que a raiz somente leitura desta unit não permite: para usá-los, ponha `ReadOnly=false` num drop-in da unit.
