# Instalando e operando

Isto é o terminal: o `qh`, o motor que o painel web roda por baixo. No dia a dia você usa o
[painel](./ferramentas.md#qh-store) (o `bootstrap.sh` o sobe), que faz tudo isto com botões; leia
para saber o que cada modo faz, para automatizar, ou para quando preferir um shell. Todo modo é
**dry-run por padrão**; `--apply` executa.

```bash
qh                                    # os serviços
qh traccar                            # mostra o que faria
qh traccar --apply
qh traccar --update --apply           # recopia as units, reinicia, mantém dados
qh traccar --reinstall --apply        # sobrescreve env, config e secrets
qh traccar --remove --apply           # para e tira, mantendo os dados
qh traccar --remove --purge --apply   # + apaga volumes, secrets e env
qh traccar --backup --apply --out ~/backups
qh traccar --restore ~/backups/traccar-....tar.gz --apply
qh tsdproxy --secret authkey --apply  # troca um secret digitado (lido do stdin), confere, reinicia
```

Um secret digitado que deixa de funcionar sozinho (a auth key do Tailscale dura 90 dias) é declarado no `expires` do app
(docs/pt-BR/manifesto.md). O painel marca o app quando o outro lado recusou o secret desde o último início, ou 14 dias antes
do fim, o `qh --status` imprime o mesmo aviso, e a página do app tem um campo para colar o novo: ele é conferido com o `validate` do app antes de ser gravado, um
valor recusado mantém o antigo, e o que usa o secret reinicia. O `--secret` faz o mesmo pelo terminal.

Vários de uma vez, ou `--all` pra todos:

```bash
qh memos ntfy homebox --apply
qh --all --update --apply
```

Uma unit só de uma stack — nomear a unit em vez da pasta:

```bash
qh toolbx-ubuntu --apply
qh immich-postgres --update --apply
```

Vale pra instalação, `--reinstall` e `--update`. O `--backup`, o `--restore` e
o `--remove` agem sobre os dados da pasta inteira, então pedem o nome da pasta.

## O que cada modo faz

**`--update`** é o de toda semana: bump de versão no repositório não muda o
arquivo já instalado no host, e é isso que ele resolve. Não toca em volume,
`.env` nem secret. Tag móvel (`latest`) é sempre puxada; tag fixa só quando o
host não a tem.

Uma coisa ele acrescenta: um arquivo de `config` que a unit nova monta e que o
host nunca teve é criado, com o dono do `User=` da unit. Um que já existe nunca é
reescrito — depois da primeira instalação ele é seu.

Ele recopia a unit, então o que foi editado no host se perde — e o plano diz
isso antes, linha por linha:

```
  !  ntfy.container: a cópia no host difere — isto reescreve ela, descartando 2 linha(s) próprias
       -# PublishPort left out on purpose: reached over the tailnet only
       -PidsLimit=64
```

Ele avisa, não recusa: rode sem `--apply` primeiro e leia, que é para isso que
a simulação existe. Vale passar em todos com `qh --all --update` antes de uma
rodada de atualizações, porque é aí que aparece a edição feita meses atrás e
esquecida.

**Instalação simples sobre serviço instalado recusa** e mostra os dois
caminhos:

```
filebrowser: já instalado — 1/1 unit(s) em ~/.config/containers/systemd
  --update     recopia as units e reinicia, mantendo dados, env e secrets
  --reinstall  instala de novo, SOBRESCREVENDO env, config e secrets
```

**Depois de um `--remove`**, instalar de novo encontra o `.env`, a config e os
secrets no lugar e mantém, com aviso. O `--reinstall` sobrescreve.

**O `--backup` para o serviço** antes de empacotar e sobe de novo. O `.tar.gz`
leva os volumes, os secrets e o `.env` — os dois últimos são minúsculos e são o
que torna o backup restaurável.

**`backup.exclude`** no `app.json` de um serviço lista pastas que se refazem
sozinhas (miniaturas do Immich, cache do Jellyfin), um padrão por linha, casado em
qualquer profundidade; dê caminho suficiente (`upload/thumbs`). O `--backup` as
deixa de fora e diz quanto pula; pasta que este usuário não consegue ler conta como
desconhecida (`≥`). A restauração recria as pastas de volume vazias, porque bind
mount de diretório inexistente não sobe. Os jobs do zerobyte leem a mesma chave.

**O `--restore` é troca, não mistura.** Ele apaga a raiz do volume antes de
extrair, confere se o arquivo é daquele serviço, e pede o nome digitado pra
confirmar.

## O que foi feito

Com `--apply`, a execução termina com o que de fato rodou:

```
feito: 3 instalações
  7 diretórios, 6 units e arquivos copiados, 3 volumes com dono ajustado,
  3 imagens baixadas, 3 serviços reiniciados, 1 secret criado
```

Com um serviço, a lista de passos acima já é o resumo; com `--all` ela tem
trezentas linhas e a pergunta que sobra é o que mudou.

## Estado

```bash
qh --status
```

```
service                    unit       container  repo
adguardhome                failed     —          changed
filebrowser                active     healthy    changed
memos                      active     healthy    —
```

O `unit` é o que o systemd diz, o `container` é o que o podman diz — uma unit
pode estar `active` com o app morto lá dentro, então não são a mesma pergunta.
O `repo` avisa que o arquivo aqui difere do instalado, que é o que o `--update`
resolve. Versão não está aqui: isso exige rede, e é o que o `qh-updates` faz.
Um `personalizada` no fim da linha marca um serviço com personalização local (a
tela Personalizar da loja, veja [ferramentas](./ferramentas.md)); o `--update`
a mantém e avisa.
Sai com código diferente de zero quando há algo precisando de atenção.

`qh --catalog` dá a mesma resposta em JSON, para uma interface. Ele traz também
o que a vitrine precisa: nome, ícone e descrição (en/pt), lidos das tabelas dos
READMEs, a imagem que cada unit fixa e a instalada, mais a categoria, que vem do `category`, e o grupo acima dela (`category` e `group`, cada um `{en, pt}`), os
endereços web e o que a instalação precisa perguntar (secrets `manual` e
`vars` com o padrão). Só lê. Uma interface montada em cima dele instala com o
mesmo `qh <app> --apply`, então existe um caminho de instalação, não dois. Para
restringir, nomeie serviços: `qh --catalog vaultwarden`, ou uma categoria ou um grupo (em inglês ou português):
`qh --catalog --category Wikis`, `qh --catalog --group "Notas e conhecimento"`. A resposta traz também `categories`, a árvore de
grupos e categorias que têm app, na ordem do awesome-selfhosted, cada uma com a contagem (do catálogo inteiro, seja qual for o
filtro), e `without_category`, quantos apps não têm categoria. Uma categoria com tipos os lista em `children` (e os conta); o app num tipo tem o tipo como `category` e a categoria como `parent`; todo nó traz o `icon`. `--category` numa categoria leva os seus tipos junto.

## A regra de acesso

Escolhida uma vez, seguida por toda instalação e atualização:

```bash
qh --set-access tailnet     # local | tailnet | both
qh                          # mostra a regra em vigor
```

| regra | tsdproxy | porta na LAN |
| --- | --- | --- |
| `local` | labels comentados | aberta |
| `tailnet` | ligado | **fechada** |
| `both` | ligado | aberta |


O `qh` informa quantos serviços instalados não a seguem, e o comando que os
alinha — regra que só valesse pra próxima instalação seria meia regra.

O bootstrap pergunta no primeiro uso. Enquanto não houver regra, o padrão é
`tailnet`. Nomear o `--access` num comando vence a regra só naquele comando, e
não muda nada do que está salvo.

Um serviço que não deve seguir a regra ganha uma exceção própria, salva ao lado
da regra, então o `qh --all --update` também a respeita:

```bash
qh --set-access local vaultwarden     # este só na rede local
qh vaultwarden --update --apply       # grava na unit
qh --set-access default vaultwarden   # volta à regra
```

A ordem é: `--access` no comando, depois a exceção do serviço, depois a regra,
depois o que está instalado.

## Acesso

```bash
qh traccar --apply --access local     # sem tsdproxy; só pela LAN
qh traccar --apply --access tailnet   # padrão
qh traccar --apply --access both
qh traccar --apply --href-local       # o mesmo que --access both (mantido por hábito)
```

O `--local` é atalho pra `--access local`. As labels `tsdproxy.*` são
comentadas em vez de apagadas, então mudar de ideia depois é um `--update` com
outro modo — não um `--reinstall`, que sobrescreveria env, config e secrets pra
trocar uma label.

O `--access tailnet` também **fecha a porta na LAN**. O serviço entra na rede
`tsdproxy-net` e o tsdproxy o alcança no endereço do próprio container, então
nada dele fica aberto no host. Só a porta que o tsdproxy faz proxy é fechada:
unit que também publica DNS, MQTT ou porta de torrent mantém essas em todo
modo, porque dispositivos falam com elas direto.

Uma atualização mantém o modo que o host já tem, então serviço instalado com
`--local` não volta calado pra tailnet no próximo bump. Nomear o `--access`
numa atualização muda isso:

```bash
qh memos --update --apply --access tailnet    # e fecha a porta dele na LAN
```

## Credenciais

Quando o serviço tem login, a instalação termina com ele:

```
  usuário:  admin
  senha:    7x63tlKq...
```

No `--update` não: ele não muda credencial nenhuma, e um `qh --all --update`
despejaria todas as senhas no terminal de uma vez. A instalação e o
`--reinstall` imprimem, e o `qh <app>` simples num serviço já instalado também
— que é a forma deliberada de consultar. Isso fica no seu scrollback.

Qual secret é esse vem do `app.json`. Só o que é senha digitada é impresso —
chave de JWT e token de API ao lado também são secrets:

```ini
`login`
user = admin
password = filebrowser-admin-password
```

Stack cujas units têm logins diferentes nomeia um por unit:

```ini
[login.windows]
user = Docker
password = windows-password

[login.chromeos]
user = admin
password = chromeos-password
```

Quando um secret guarda os dois lados, na forma `usuario:senha` que o app lê,
basta nomear uma vez e a instalação divide no primeiro `:`:

```ini
`login`
credentials = vaultzap-basic-auth
```

Quando o app não tem usuário nenhum, deixe o `user` de fora e só a senha é
impressa — a do koffan, e o token de registro do fmd-server:

```ini
`login`
password = koffan-password
```

O `check.py` reprova o build se algum desses nomes não for um `Secret=`
declarado por alguma unit.

Pra digitar os secrets em vez de gerá-los:

```bash
qh filebrowser --reinstall --ask-secrets --apply
```

## Opções de instalação

Um app que oferece uma escolha na primeira instalação (um banco de dados, por exemplo: `options` no `app.json`,
veja o [manifesto](./manifesto.md)) a pergunta num terminal, e usa o padrão quando não há terminal:

```bash
qh paperless-ngx --option database=postgres --apply
```

As units que o valor escolhido cita são instaladas com o app, e o ambiente, os secrets e a ordem dele vão num
drop-in da unit principal (`<unit>.container.d/20-options.conf`). A escolha fica em
`~/.config/quadlet-homelab/options.json` e depois é só leitura, porque mudá-la move os dados: remova o app com os
dados e instale de novo. Uma atualização a mantém.

Enter aceita o valor gerado, então dá pra digitar a única senha que você usa
pra entrar e deixar o resto aleatório. Exige terminal e `--apply`.

### Secrets que só se revelam errados do outro lado

Uma authkey que o outro lado recusa é o pior tipo de valor errado: a instalação
guarda, o container sobe saudável, e nada funciona — o caso do tsdproxy, onde
uma chave recusada o deixa sem publicar nó nenhum enquanto o healthcheck dele
segue verde. Uma entrada `validate` confere o valor antes de guardar:

```ini
`validate`
authkey = shell podman run --rm -i ... tailscale up --authkey="$(cat)" ...
```

O valor chega por **stdin**, nunca pela linha de comando, que o `/proc` mostra
para qualquer um na máquina. O contrato do código de saída é o que mantém a
checagem honesta:

| saída | significado |
| --- | --- |
| `0` | o valor é bom, pode guardar |
| `1` | o valor está **errado** — avisar e perguntar de novo |
| qualquer outra | a checagem não rodou: manter o valor e dizer por quê |

A última linha importa mais do que parece. Sem ela, um pull de imagem que falha,
um soluço de DNS ou um rate limit recusariam uma senha perfeitamente boa, em
laço. O `podman` já responde `125` quando não consegue rodar o container, então
a separação sai de graça do que as ferramentas já fazem.

Só secret `manual` é validado — um gerado não tem o que conferir — e o
`--prefix` pula tudo, porque ensaiar uma instalação não é hora de acessar a
rede. O `check.py` reprova o build se a chave do `validate` não for um
`Secret=` declarado, não começar com `shell `, ou não tiver receita `manual`
ao lado.

### Caminhos que a instalação não adivinha

Um `Volume=` pode citar uma variável do systemd --user em vez de um caminho —
`${MEDIA_DATA_DIR}` no jellyfin, sonarr e nos outros apps de mídia (e no komga), `${FRIGATE_MEDIA_DIR}` no
frigate — porque onde a mídia fica é decisão sua. Sem valor, o systemd a troca
por texto vazio: `${MEDIA_DATA_DIR}/downloads` vira `/downloads` e o container
não sobe.

Então a instalação confere antes. Com `--apply` num terminal ela pergunta,
oferecendo o padrão do `vars` no `app.json` da pasta, e grava a resposta
em `~/.config/environment.d/<app>.conf`; depois cria as pastas debaixo dela.
Sem terminal, ela para antes de escrever qualquer coisa e mostra a linha a
acrescentar.

```ini
`vars`
MEDIA_DATA_DIR = ~/data
```

O `check.py` reprova o build se um `Volume=` usa variável sem padrão aqui.

**Mudando depois, para todos os apps de uma vez.** A resposta é um valor só para o `systemd --user` inteiro, então a pasta de todos os apps que a usam muda junto:
`qh --set-var MEDIA_DATA_DIR=/novo/caminho` (em seco; `--apply` para fazer, `--copy-data` para copiar o conteúdo da pasta antiga para a nova como o usuário com que os containers rodam) ou
**Configurações → Rede → Pastas compartilhadas** no painel. Ele grava o valor uma vez em `~/.config/environment.d/qh-vars.conf`, tira a linha dos arquivos por app, cria a pasta com o dono da antiga,
recarrega o systemd e reinicia os apps que a usam. Os apps instalados depois acham o valor e não perguntam de novo. Os caminhos dentro dos containers (`/data/...`) não mudam.

## Perguntas durante a instalação

Alguns valores de `.env` são escolha de uma lista conhecida e só valem no
primeiro start — a edição do Windows é baixada uma vez e nunca mais revista.
Essas são perguntadas, com o padrão primeiro:

```
VERSION — qual Windows instalar
  1) 11   Windows 11 Pro — 7.9 GB   [padrão]
  2) 10   Windows 10 Pro — 5.8 GB
```

Enter aceita o padrão. Sem terminal, os padrões ficam e a instalação avisa.

## Experimentar um serviço

```bash
qh memos --trial 6h --apply        # se remove sozinho depois de 6 horas (1h–30d: 90m, 2d...)
qh memos --trial reboot --apply    # ...ou no próximo reinício do servidor
qh memos --trial 1d --trial-purge --apply   # e apaga os dados também
qh --trials                        # o que está armado, e quando cada um termina
qh memos --trial-keep --apply      # mudou de ideia: ele fica
```

Quem remove é um timer do systemd do usuário (hora absoluta com `Persistent=true`:
a máquina desligada na hora ainda o encerra quando volta; "reboot" é um serviço
ligado ao `default.target` que ignora o boot em que foi armado). O que roda é
`qh <app> --trial-expire`, que obedece ao registro e nada além, e recusa agir
antes da hora. Os dados ficam, a menos que `--trial-purge` tenha sido dado ao
armar — e isso é recusado se já existirem dados de antes. Experimento só vale
para instalação nova de um serviço inteiro; um que já está instalado nunca é
armado. Dependências trazidas junto (tsdproxy) ficam. A loja oferece "Experimentar"
no formulário de instalação, mostra quando termina e tem o botão Manter.

## Sandbox

```bash
qh traccar --apply --prefix /tmp/teste
```

Redireciona todos os caminhos, e não toca em systemd nem podman — os passos que
tocariam são impressos em vez de executados.

## Ciclo de vida

```bash
qh <app> --apply                      # instalar
qh <app> --update --apply             # depois de um bump no repositório
qh <app> --backup --apply --out ~/backups
qh <app> --remove --apply             # para e tira, mantendo os dados
qh <app> --remove --purge --apply     # apaga tudo
```

Conferindo depois:

```bash
systemctl --user is-active <app>
podman ps --filter "name=<app>"       # confirma healthy, não só iniciado
journalctl --user -u <app> -f
```

Serviço com dependências (immich, owntracks, paperless-ngx) sobe pelo principal
sozinho — o `Requires=` puxa a cadeia. Pra derrubar antes de um backup, parar
todos juntos, senão as dependências seguem gravando.

Remover a unit não desregistra o nó da tailnet sozinha: o tsdproxy nunca apaga o nó que criou. Dois jeitos de tirá-lo:

- **No admin do Tailscale**, à mão (o que vale sem token).
- **Com um token de API, automaticamente.** Gere um token de acesso no admin (Settings, Keys, *Generate access token*; no máximo 90 dias) e
  entregue-o ao qh uma vez: Configurações, Rede, *Limpar nós da tailnet* no painel, ou `qh --tailnet-key` (lê o token escondido, confere na API e
  guarda como o secret `tailscale-api-key` do Podman). Daí em diante `qh <app> --remove` espera o tsdproxy largar o nó e o apaga (só um nó
  **offline**, e só se tiver a etiqueta do tsdproxy). `qh --tailnet-health` (o cartão Tailnet em Métricas) mostra este computador na tailnet e o certificado de cada app. Quando um app fica sem certificado pelo limite do Let's Encrypt (50 certificados novos por semana na tailnet), a verificação da instalação e o cartão dizem isso, com a hora para tentar de novo.
  `qh --tailnet-prune` lista, e com `--apply` apaga, os nós de apps que **já não estão
  instalados**: com a etiqueta, offline há 14 dias ou mais (`--tailnet-days N`). Nunca toca o nó de um app instalado, um nó online ou um
  dispositivo sem etiqueta (o seu celular, o seu notebook).

  A etiqueta é a trava: faça a chave de autenticação do tsdproxy com a etiqueta `tag:tsdproxy` (Settings, Keys, *Tags*) e declare-a em
  `tagOwners` na política de acesso; um nó feito por uma chave sem ela nunca é apagado pela limpeza. `api_tag` e `prune_days` em
  `~/.config/quadlet-homelab/network.json` mudam a etiqueta e os dias. O token lê e apaga todos os dispositivos da conta, então é tão
  sensível quanto a chave do tsdproxy: o painel o envia por stdin e nunca o mostra de volta. Só na rede Tailscale; no Headscale o
  `headscale nodes delete` faz o mesmo.

### Os nomes na tailnet são públicos

Com o Tailscale, os certificados HTTPS colocam o nome completo de cada nó (`<nó>.<your-tailnet>.ts.net`) nos logs
públicos de [Certificate Transparency](https://tailscale.com/kb/1153/enabling-https). Qualquer pessoa pode pesquisá-los,
e um registro não pode ser apagado. Os apps continuam acessíveis só pela sua tailnet, mas os nomes podem ser lidos. O nó
leva o nome do app, e uma [instância](#instâncias) leva `<app>-<nome>`: não coloque no nome da instância (nem no nome do
computador) nome de pessoa, de cliente, endereço ou qualquer outra coisa privada. As opções Headscale e rede local não
emitem certificado público.

### Quem está chamando: cabeçalhos de identidade

O tsdproxy (2.3.4) diz a cada app qual usuário da tailnet fez o pedido, com `X-Forwarded-User`, `X-Forwarded-Email`,
`X-Forwarded-Preferred-Username`, `X-Auth-Request-User`, `X-Auth-Request-Email`, `Remote-User` e `X-Tsdproxy-*`.
O `…-Email` leva o nome de login, e um aparelho com tag não tem usuário, então chegam vazios. Um valor que o cliente
mande em qualquer um deles é substituído. Ele **não** manda os `Tailscale-User-*` do Tailscale Serve, nem
`X-Auth-Email`/`X-Auth-Sig`, e deixa chegar ao app o que o cliente escrever neles ou em `X-Forwarded-Groups`: não
configure um app para confiar nesses (medido em 2026-12-24). O mesmo vale para os cabeçalhos acima num app que também abre porta na rede local,
onde nada os substitui. Nenhum app daqui está configurado para login por cabeçalho. `tsdproxy.identity_headers=false`
os desliga para um app (lido no código dele, não testado aqui).

### Tailscale SSH no host (opcional)

Para abrir um terminal no servidor pela tailnet, sem porta aberta na rede e sem distribuir chaves SSH, ligue o
[Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) no host (não em um container):

```bash
sudo tailscale set --ssh
```

Rode na própria máquina ou numa sessão pela rede local: o comando trava as sessões SSH já abertas no endereço da
máquina na tailnet. Quem pode conectar é definido pelas regras `ssh` da política de acesso da tailnet. A padrão deixa
você entrar nos seus próprios aparelhos, pedindo um novo login a cada 12 horas (modo check), e **não** cobre aparelho com
tag: um servidor com tag precisa de uma regra própria. Ele responde na porta 22 só para o tráfego que vem da tailnet; o
`sshd` e a configuração dele ficam como estão.

## A atualização volta sozinha

`qh <app> --update --apply` (e o botão de atualizar do painel) guarda as units e o pin de versão que vai
substituir. Depois do restart espera até 120 segundos que cada container reiniciado fique saudável (uma unit sem
healthcheck precisa ficar ativa por alguns segundos); se algum não subir, ficar unhealthy ou entrar em loop de
restart, as units e o pin anteriores voltam, os serviços reiniciam na versão antiga, e a execução termina como falha
com uma linha `[rolled back]`, que o histórico mostra como "voltou à versão anterior". A imagem nova continua
baixada. `--rollback-wait SEGUNDOS` muda a espera, e `0` desliga a volta. Instalação, restauração e unit parada
de propósito ficam de fora.

A volta recoloca as units e a versão, não os dados: uma versão nova que migra o banco e depois falha deixa um banco que a antiga
não lê. Uma atualização faz antes o backup a frio dos dados, **por padrão num host de verdade** (`--backup-first [PASTA]` escolhe a
pasta, padrão `~/.local/share/qh-backups`, onde ficam só os dois mais recentes de cada app; `--no-backup-first` pula; com `--prefix`, um sandbox, fica desligado se não for pedido).
Pulado com aviso acima de 1 GB (faça um à mão com `--backup`). A pasta de um banco é do usuário do container e este usuário não a
lista, então o tamanho vem do `podman unshare du`; se nem isso responder, o backup sai do mesmo jeito e o aviso diz que o tamanho não
foi medido. O painel também passa a opção em toda atualização. Os arquivos antigos não são
apagados. Um backup leva os dados e os secrets e o env do app, então o arquivo sai com modo 0600, numa pasta criada com 0700.

## Instâncias

O mesmo app pode ser instalado mais de uma vez: **Nova instância** no painel do app, ou

```bash
qh memos --instance casa --apply        # instala memos-casa
```

Uma instância é um app com nome próprio, `<app>-<nome>`: units, containers, rede, volumes, `.env`, secrets e o
nome no tsdproxy ganham o sufixo, e a porta publicada vai para a próxima livre (guardada no registro). O que é
compartilhado continua (`tsdproxy-net`, a imagem, a pasta de outros apps). Daí em diante você a chama como qualquer
app: `qh memos-casa --update`, `--backup`, `--remove`, e o painel a lista como um cartão próprio, com backup,
atualização, personalizar e remover.

Como funciona: o `qh` escreve uma cópia derivada da pasta do app ao lado dela, `apps/<app>-<nome>/` (o git a
ignora e o `check.py` a pula), e a refaz a partir do app base a cada execução, então uma mudança no app chega às
instâncias. O registro é `~/.config/quadlet-homelab/instances.json`. Um app que usa a rede do host ou uma faixa de
portas não pode ter instância, e nomes internos de container não são reescritos. As opções de instalação
(`--option`) valem por instância.

## A partir de um arquivo Docker Compose

No painel: **Configurações → Instalar a partir de um arquivo Docker Compose**. Cole o arquivo, dê um nome ao app,
veja a prévia e instale. No terminal (avançado):

```bash
qh --import compose.yml --name meuapp           # prévia: o que seria escrito e o que não deu para trazer
qh --import compose.yml --name meuapp --apply   # instala; `-` lê o arquivo da entrada padrão
```

O resultado é um app comum, `apps/<nome>/` (o git o ignora e o `check.py` o pula, como numa instância), com
`app.json` próprio, então atualizar, backup e remover funcionam como em qualquer outro. A conversão: a imagem ganha
tag e digest fixados (sem tag ou `latest` se resolve no registry); portas viram `PublishPort=` na próxima porta livre
do host; volumes nomeados viram pastas em `~/.config/containers/volumes/<nome>/` com `:Z`; `environment` vai para um
`.env`, e nomes de senha viram secrets do Podman com um valor aleatório novo; vários serviços ganham rede própria e
units `<nome>-<serviço>`; `healthcheck` vira o bloco de saúde da unit. Toda unit leva `NoNewPrivileges` e
`PidsLimit`; o endurecimento além disso fica por sua conta, testando.

Recusado, com o motivo: `build`, `extends`, `profiles`, `privileged`, `pid`/`ipc` do host, o socket do Docker,
`secrets`/`configs` de topo, volumes em `/etc`, `/proc`, `/usr`… Âncoras e aliases do YAML não são lidos.
O registro fica em `instances.json` (a pasta é refeita a partir dele a cada execução).

A partir de uma imagem, sem arquivo compose: o mesmo bloco do painel tem **…ou comece por uma imagem** (busca no Docker Hub,
depois imagem, portas, volumes, variáveis, reinício e limites; escreve o compose na caixa e o resto é igual), e no terminal
`qh --import-image nginx:1.27 --name meuapp --port 8080:80 --volume data:/data --env CHAVE=valor --mem-limit 512m --cpu-limit 1 --apply`.

**Sonda de endurecimento.** `qh <nome> --harden --apply` (painel: **Testar endurecimento**) tenta, unit por unit,
`DropCapability=ALL` e `ReadOnly=true` + `Tmpfs=/tmp`, reinicia a unit e espera ficar saudável; o que continua saudável
fica na unit (e no registro do app), o que falha é gravado com o erro em `hardening.json` na pasta do app. Rode num app
instalado: ele reinicia os containers. Não tenta `User=` (pede um `podman unshare chown` de cada volume) e não devolve
capabilities (container que escuta porta abaixo de 1024 é recusado no `DropCapability=ALL`; acrescente
`AddCapability=NET_BIND_SERVICE` à mão, como nas convenções).
