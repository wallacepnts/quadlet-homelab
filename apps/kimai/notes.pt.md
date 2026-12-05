**Primeiro acesso: a conta já está criada.** O primeiro início a cria a partir de `ADMINMAIL` (padrão `admin@example.com`) e da senha que está nas *Credenciais* do painel; entre com elas, passe pelo assistente do primeiro acesso e troque as duas no seu perfil. Para usar outro e-mail, troque `ADMINMAIL` nas variáveis do app **antes do primeiro início**. (Com a imagem da linuxserver.io, crie a conta com `console kimai:user:create <nome> <e-mail> ROLE_SUPER_ADMIN` no terminal do app.)

**O endereço importa**: `TRUSTED_HOSTS` é uma expressão regular dos nomes de host a que o Kimai responde, e ele recusa qualquer outro com 400. Ela tem o endereço da tailnet; para abrir também pelo endereço da LAN, acrescente-o, como `|192\.168\.1\.10`, e reinicie.

**Qual imagem**: por padrão a do próprio projeto (`kimai/kimai2`). A instalação personalizada pode escolher a da linuxserver.io; a escolha é mantida, já que as duas guardam os arquivos de jeitos diferentes.

**O e-mail** (relatórios, redefinição de senha) não vai a lugar nenhum por padrão (`MAILER_URL=null://localhost`): ponha um endereço SMTP nele para enviar.

**Os seus dados** estão no MySQL e na pasta `data` (faturas, exportações), e os plugins vão na pasta `plugins`. O backup do painel para o app e copia todos eles.
