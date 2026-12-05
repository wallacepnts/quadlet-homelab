**Primeiro acesso: a conta já está criada.** O primeiro início a cria a partir de `INIT_SEAFILE_ADMIN_EMAIL` (padrão `admin@example.com`) e da senha que está nas *Credenciais* do painel; entre com elas e troque as duas no seu perfil. Para usar outro e-mail, troque `INIT_SEAFILE_ADMIN_EMAIL` nas variáveis do app **antes do primeiro início**.

**O endereço importa**: `SEAFILE_SERVER_HOSTNAME` e `SEAFILE_SERVER_PROTOCOL` nas variáveis do app têm de ser os que você digita no navegador (o da tailnet, `https`, por padrão), já que os links dos servidores de envio e download e dos compartilhamentos são montados a partir deles no primeiro início. Os clientes de desktop e de celular usam o mesmo endereço.

**Sem o SeaDoc**: os documentos colaborativos (SeaDoc) estão desligados, já que o compose do projeto os alcança por um Caddy que o endereço da tailnet não tem. Bibliotecas, sincronização, compartilhamento, WebDAV, histórico e o resto funcionam.

**Versão**: fica na linha 13.0, a que a documentação do projeto descreve; a 14.0 é um passo deliberado (veja as versões seguradas nas docs).

**Os seus dados** estão no MariaDB e na pasta `data` do app (os blocos de arquivos, a configuração e os logs). O backup do painel para o app e copia os dois.
