**Primeiro acesso: termine o instalador logo.** A primeira tela (`/wp-admin/install.php`) é o instalador, aberto a quem alcançar o endereço: escolha o idioma, o título do site e a conta de administrador antes que outro o faça. Depois escreva posts, escolha um tema e acrescente plugins.

**O endereço**: o WordPress guarda o endereço do site no banco, definido a partir do endereço que você usou no instalador, então rode o instalador pelo endereço da tailnet e não pelo da LAN. O HTTPS é cuidado pela tailnet, e a unit faz o WordPress confiar nele.

**As atualizações** do núcleo, dos temas e dos plugins de dentro do WordPress gravam na pasta `html`, então funcionam, e a imagem do container (WordPress e PHP) é atualizada pelo painel. **O e-mail** (redefinição de senha) precisa de um plugin de SMTP: o container não tem servidor de e-mail.

**Os seus dados** estão no MySQL e na pasta `html` (os arquivos, envios, temas e plugins). O backup do painel para o app e copia os dois.
