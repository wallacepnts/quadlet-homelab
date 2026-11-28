**Entrar.** Abra `/admin` com o usuário `admin` e a senha mostrada na instalação. A SavaPage então avisa que "precisa ser configurada": em Options defina a moeda, o e-mail e a organização, e ela fica pronta.

**A primeira instalação constrói a imagem.** O projeto não publica imagem de container, então a loja constrói uma a partir do instalador oficial (versão 1.7.0): leva uns 6 minutos e 1,5 GB. Os próximos inícios são rápidos. O mesmo acontece numa atualização.

**Ela traz o próprio CUPS.** O servidor de impressão roda dentro do container (a porta 631 não é publicada): as impressoras são adicionadas a esse CUPS, e a SavaPage as lista como Proxy Printers. Impressoras que falam IPP não precisam de driver; para as outras, ponha o driver no CUPS do container.

**Enviando documentos.** Os usuários podem imprimir na fila por IPP/AirPrint, e-mail ou soltando um arquivo no app web, ver e editar no navegador e mandar para uma impressora. Usa o banco embutido (Derby); o PostgreSQL ainda não é oferecido.

**Fonte.** A wiki do próprio projeto descreve essa montagem: https://wiki.savapage.org/howto/docker
