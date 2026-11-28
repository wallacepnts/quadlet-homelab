**Entrar.** Abra `/admin` com o usuário `admin` e a senha mostrada na instalação. A SavaPage então avisa que "precisa ser configurada": em Options defina a moeda, o e-mail e a organização, e ela fica pronta. **Até lá ninguém consegue entrar na página do usuário** (ela responde que o aplicativo está sendo instalado): o primeiro login tem de ser o do administrador, em `/admin`.

**A primeira instalação constrói a imagem.** O projeto não publica imagem de container, então a loja constrói uma a partir do instalador oficial (versão 1.7.0): leva uns 6 minutos e 1,5 GB. Os próximos inícios são rápidos. O mesmo acontece numa atualização.

**Ela traz o próprio CUPS.** O servidor de impressão roda dentro do container (a porta 631 não é publicada): as impressoras são adicionadas a esse CUPS, e a SavaPage as lista como Proxy Printers. Impressoras que falam IPP não precisam de driver; para as outras, ponha o driver no CUPS do container.

**Enviando documentos.** Os usuários podem imprimir na fila por IPP/AirPrint, e-mail ou soltando um arquivo no app web, ver e editar no navegador e mandar para uma impressora. Usa o banco embutido (Derby); o PostgreSQL ainda não é oferecido.

**Português (Brasil).** A release não traz português, então a loja o acrescenta: a tradução do app web (login, impressão, PDF, financeiro, mensagens, botões) vem com a imagem e aparece quando o navegador está em português ou no botão Idioma; as telas do administrador continuam em inglês. A lista de idiomas é fixa numa classe do projeto, então o build recompila essa classe a partir do código do próprio projeto, com uma linha a mais.

**Fonte.** A wiki do próprio projeto descreve essa montagem: https://wiki.savapage.org/howto/docker
