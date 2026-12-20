# Sandboxes: agentes de código numa microVM

Um **sandbox** roda um agente de código (o Claude Code, para começar) num container próprio **sob o handler OCI `krun`** (libkrun): o
container tem um kernel Linux só dele, ainda sem root. O agente enxerga uma pasta própria, não a sua home; a credencial dele é um secret
do Podman, nunca um arquivo nessa pasta. É uma função à parte e não um app do catálogo: uma microVM não aceita `podman exec`, então o
`HealthCmd` do catálogo não roda nela (a unit diz isso com `# check: ignore health`); o console é o `podman attach`.

Este é o lado do terminal (o motor, `sandbox.py`); a página do painel vem depois. Leia [os limites](#o-que-ele-não-faz) primeiro.

## O que precisa, uma vez

O `crun-krun` (o handler `krun` e a libkrun): `sudo zypper in crun-krun` no Tumbleweed. Num host imutável é `transactional-update` e
reboot (regra 21), e não conferi se o pacote existe lá.

## Os kits

`sandboxes/<kit>/` tem o `sandbox.json` (o agente, a versão fixada, a imagem base, o que roda, a memória e as CPUs, as variáveis da
credencial) e o `Containerfile` que constrói a imagem. Tudo é fixado (regra 9): uma tag base exata e uma versão exata do agente, e o
`check.py` reprova um Containerfile que não instala esse mesmo par. Por enquanto há um kit, o `claude`.

## Os comandos

```bash
qh --sandbox credential --kit claude          # opcional: uma chave ou um token como secret do Podman (fica fora do sandbox); sem ele você entra por dentro
qh --sandbox create demo --kit claude --apply
qh --sandbox start demo                       # a primeira partida constrói a imagem: minutos
qh --sandbox attach demo                      # o terminal do container (um tmux: digite `claude`)
qh --sandbox ls                               # o modo de cada um: inject (o gateway guarda a credencial) ou login
qh --sandbox allow demo --allow exemplo.org   # mais um host que um túnel pode alcançar, na hora
qh --sandbox stop demo
qh --sandbox rm demo --apply                  # mantém as pastas e a imagem; --purge --apply apaga, com o nome digitado
```

**Não precisa de chave de API.** Sem credencial guardada a unit não tem nenhuma: `attach`, rode `claude` e entre com `/login` (uma assinatura
do Claude serve, como num editor), ou gere um token de longa duração com `claude setup-token` e guarde-o com `qh --sandbox credential
--credential-env CLAUDE_CODE_OAUTH_TOKEN`. O que o login entrega fica na pasta própria do sandbox (`sandbox-<nome>/home`) e sobrevive a reinícios.
`--no-credential` força o login por dentro mesmo com uma credencial guardada.

O `rm --purge` também remove a imagem do kit (cerca de 1 GB; a próxima partida a constrói de novo) quando nenhum outro sandbox do kit a usa.

`create` e `rm` mostram o que fariam e só agem com `--apply`. `--workspace CAMINHO` entrega uma pasta sua como o workspace (`/work`):
leitura e escrita, e reetiquetada para o container (`:z`). Sem ele o workspace é uma pasta do próprio sandbox,
`~/.config/containers/volumes/sandbox-<nome>/work`. `--cpus`, `--ram` (MiB), `--credential-env` e `--allow HOST` mudam o que o kit diz. Uma pasta é
recusada quando é o sistema, a home inteira, ou qualquer coisa que contenha `~/.ssh`, os secrets do Podman ou os arquivos desta ferramenta.

## A saída: uma rede sem rota e um gateway

Um sandbox vive numa rede do Podman só dele (`Internal=true`): **não tem rota de saída**, nem para a internet (IPv4 ou IPv6), nem para o host. A única outra coisa
nessa rede é o **gateway** dele, um container comum (por isso tem sonda de saúde) que também está na rede do host, e que faz três coisas:

1. **A API do modelo com a credencial posta.** O sandbox aponta para o gateway (`ANTHROPIC_BASE_URL`) e tem um token só dele, com cara de chave de API e sem valor em
   nenhum outro lugar. O gateway confere o token, põe a credencial de verdade na requisição e a manda a `api.anthropic.com` por TLS; a credencial de verdade é um
   secret **só do gateway**, nunca está no sandbox. Esse é o modo *inject*: você guardou uma credencial antes (`qh --sandbox credential`). Com um token de assinatura
   (`CLAUDE_CODE_OAUTH_TOKEN`) ele vai como bearer: é o mesmo cabeçalho que o agente mandaria, mas se os termos da Anthropic para tokens de assinatura aceitam um proxy na frente
   é coisa sua a conferir; uma chave de API não tem essa dúvida.
2. **Túneis para os hosts de uma lista, e mais nenhum.** O `HTTPS_PROXY` aponta para o gateway; um `CONNECT host:443` para um host da lista passa (npm, git por
   HTTPS, pip...) e o resto é recusado. O gateway vê um nome e uma porta, não o tráfego: sem interceptar o TLS, sem certificado para confiar. A lista padrão está no kit
   (`egress.default`: npm, GitHub, PyPI); `--allow HOST` no create, ou `qh --sandbox allow NOME --allow HOST` depois, acrescenta um na hora (o gateway lê o arquivo
   `~/.config/containers/volumes/sandbox-<nome>/gateway/egress.txt` a cada requisição). `*.exemplo.org` é uma entrada separada de `exemplo.org`.
3. **`/healthz`**, para a sonda de saúde dele.

No modo *login* (sem credencial guardada, você entra por dentro) o gateway não guarda nada: só faz túnel, e a lista leva também os hosts da Anthropic que o login precisa
alcançar. O login fica então no sandbox, onde um processo dele pode lê-lo.

O gateway resolve sozinho os nomes a que se conecta, perguntando aos resolvedores do kit (`gateway.dns`): dentro de um container nessa rede o DNS da própria rede vem primeiro
e responde `no such host` para qualquer nome de fora, e uma libc aceita essa resposta.

## O painel

A página **Sandboxes** faz tudo isso sem terminal: guardar a credencial, criar um sandbox a partir de um kit (pasta própria ou uma sua, modo inject ou login, hosts a mais, CPUs e memória), ligar, parar, os hosts que o gateway deixa passar, logs (do sandbox e do gateway) e apagar (as pastas só vão com "apagar também" e o nome digitado). Cada ação é um job do `qh --sandbox …`, mostrado como uma instalação. **Console** abre a sessão tmux do agente no navegador (`podman attach`; fechar a aba não para o agente). Sem o handler `krun` a página avisa e diz o que instalar.

## Uma cópia de uma pasta (`--clone`)

```bash
qh --sandbox create fix --clone ~/projetos/site --apply
qh --sandbox pull fix            # mostra o que mudou
qh --sandbox pull fix --apply    # traz
```

O sandbox trabalha numa cópia (`git clone` num repositório: os commits, sem o que não foi commitado e sem hooks); a original nunca é
montada. O `pull` de um repositório traz os commits listados para `refs/sandbox/<nome>/<branch>`: nenhuma branch ou arquivo seu muda,
você faz o merge do que quiser. Ele nunca roda git dentro da pasta do sandbox (foi o sandbox que escreveu a config dela). O `pull` de
uma pasta comum copia os arquivos novos e alterados por cima da original e só lista os apagados. Um `.env` da pasta vai junto na cópia.

## Os outros kits

Além do `claude` há `codex` (`OPENAI_API_KEY`), `gemini` (`GEMINI_API_KEY`) e `shell` (sem agente e sem credencial). `codex` e
`gemini` **não foram testados com as APIs reais**.

## Um Docker Engine privado (`--engine`)

```bash
qh --sandbox create build --engine --apply
```

Podman dentro da microVM, com `docker` como apelido: o agente constrói imagens e sobe containers sem tocar no Podman do host. O
armazenamento é um arquivo ext4 próprio (até 20 GiB, esparso) montado dentro da VM; as imagens ficam entre reinícios e saem com
`rm --purge`. Os containers internos usam a rede da VM: a saída continua sendo o gateway, então o registry precisa estar na lista de
hosts (Docker Hub, GHCR e Quay entram sozinhos). Programa que ignora as variáveis de proxy (o `wget` do BusyBox com HTTPS) não sai.
A unit mantém as capacidades que o `newuidmap` e a montagem do disco pedem (`SYS_ADMIN`): a fronteira é a microVM, e o processo do
agente roda com o usuário dele. Medido no kit `claude` (pull, run, build, reinício); o Podman lá é o do Debian bookworm (4.3).

## Servidores MCP (remotos)

```bash
qh --sandbox mcp NOME --mcp github=https://api.githubcopilot.com/mcp/ --mcp-tools list_issues,get_issue --apply   # o token é perguntado, ou lido do stdin
qh --sandbox mcp NOME                      # lista
qh --sandbox mcp NOME --mcp-rm github --apply
```

O sandbox fala com o gateway dele (`http://sandbox-NOME-gw:8080/mcp/<nome>`, com uma chave própria); o gateway fala com o servidor por
HTTPS e põe o token do servidor como bearer. O token é um secret do Podman só do gateway: não está na unit, na pasta nem no ambiente do
sandbox. Com `--mcp-tools`, um `tools/call` de outro nome é recusado no gateway (as ferramentas continuam aparecendo na lista); as
chamadas vão para o log do gateway, pelo nome. Num sandbox `claude` os servidores são escritos no `~/.claude.json` dele; nos outros kits
adicione o endereço à mão (a chave está em `$SANDBOX_MCP_TOKEN`). Pare e ligue o sandbox depois de mudar. Só servidores por HTTP com
token fixo: sem login OAuth. O que o agente manda para as ferramentas de um servidor sai da sua máquina.

### Servidores locais (stdio)

Um servidor que fala stdio (a maioria das imagens `mcp/*`, servidores `uvx` e `npx`) roda num container próprio, atrás de uma ponte HTTP
pequena (`sandboxes/mcp_bridge.py`, só biblioteca padrão, montada somente leitura), e o gateway o alcança pelo nome:

```bash
qh --sandbox mcp NOME --mcp-stdio fetch=docker.io/mcp/fetch@sha256:<digest> --mcp-cmd 'mcp-server-fetch' --mcp-tools fetch --apply
qh --sandbox mcp NOME --mcp-stdio gh=docker.io/org/gh-mcp:2.1 --mcp-cmd 'gh-mcp' --mcp-env GITHUB_TOKEN --apply   # o valor é pedido, ou lido da entrada padrão
```

As imagens `mcp/*` só publicam `latest`, então se fixam pelo digest: `podman pull docker.io/mcp/fetch && podman image inspect docker.io/mcp/fetch --format '{{index .RepoDigests 0}}'`.

A imagem é fixada (versão ou digest, nunca `latest`) e precisa ter Python 3 (a ponte roda com o `python` da própria imagem). A unit é
endurecida (`DropCapability=ALL`, `ReadOnly=true`, `NoNewPrivileges`, `PidsLimit`) e fica numa rede, `sandbox-NOME-mcpnet`, que só o gateway
compartilha: o sandbox não resolve nem alcança o servidor, só pelo `/mcp/<nome>` do gateway, com a chave dele e a lista de ferramentas.
O token (`--mcp-env`) é um secret do Podman do container do servidor, não do gateway. O servidor tem saída para a internet, porque é para
isso que um servidor como o `fetch` serve: o que o agente pede a ele pode sair da sua máquina. Medido com o `mcp/fetch` num sandbox `shell` de verdade (microVM, ligado, parado e removido): initialize, um fetch real pelo gateway
chamado de dentro da microVM, ferramenta fora da lista recusada, chave errada recusada e o sandbox sem resolver o servidor.
Servidor em Node também precisa de Python na imagem (não testado); a ponte em Node não existe.

## O que ele não faz

- **No modo login a credencial está dentro da VM**: um processo do sandbox pode ler o login. O modo inject é o que a mantém fora.
- **Ele não lê o que passa por um túnel.** Um host permitido é permitido para o que o agente mandar a ele: o GitHub está na lista padrão, e um agente induzido por
  prompt pode empurrar código para lá se um token ou uma chave estiver ao alcance. Mantenha a lista curta e não dê ao sandbox um token que ele não deva usar.
- **Uma pasta que você entrega é gravável pelo agente**, hooks e arquivos de build inclusos. Entregue uma cópia, ou uma pasta que você sabe restaurar.
  O rótulo SELinux dela também vira `container_file_t` (`:z`) e fica assim depois que o sandbox some; `restorecon -R <pasta>` o devolve
  (a ferramenta pode pedir o `policycoreutils`).
- **É mais lento**: uma microVM sobe em cerca do dobro do tempo, e muitos arquivos pequenos numa pasta compartilhada custam várias vezes mais.
- **Sem sonda de saúde no próprio sandbox** (sem `podman exec` numa microVM): o `qh --sandbox ls` mostra só o estado do systemd; o gateway tem a dele.
- **Sair do console não para o sandbox**; o tmux de dentro guarda a sessão. Ao reconectar a tela pode parecer em branco até ser redesenhada:
  redimensione a janela, ou aperte `Ctrl-b r`.
