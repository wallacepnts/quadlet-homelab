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
qh --sandbox credential --kit claude          # opcional: uma chave ou um token como secret do Podman; sem ele você entra por dentro
qh --sandbox create demo --kit claude --apply
qh --sandbox start demo                       # a primeira partida constrói a imagem: minutos
qh --sandbox attach demo                      # o terminal do container (um tmux: digite `claude`)
qh --sandbox ls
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
`~/.config/containers/volumes/sandbox-<nome>/work`. `--cpus`, `--ram` (MiB) e `--credential-env` mudam o que o kit diz. Uma pasta é
recusada quando é o sistema, a home inteira, ou qualquer coisa que contenha `~/.ssh`, os secrets do Podman ou os arquivos desta ferramenta.

## O que ele não faz

- **A credencial está dentro da VM**, uma chave no ambiente ou o login na pasta dele: um processo do sandbox a lê. A correção planejada é um
  container gateway numa rede sem saída, que guarda a chave de verdade; este primeiro passo não tem isso.
- **A rede é aberta.** O sandbox alcança a internet como qualquer container; uma lista de "negar por padrão" vem com esse gateway.
- **Uma pasta que você entrega é gravável pelo agente**, hooks e arquivos de build inclusos. Entregue uma cópia, ou uma pasta que você sabe restaurar.
  O rótulo SELinux dela também vira `container_file_t` (`:z`) e fica assim depois que o sandbox some; `restorecon -R <pasta>` o devolve
  (a ferramenta pode pedir o `policycoreutils`).
- **É mais lento**: uma microVM sobe em cerca do dobro do tempo, e muitos arquivos pequenos numa pasta compartilhada custam várias vezes mais.
- **Sem sonda de saúde** (sem `podman exec` numa microVM): o `qh --sandbox ls` mostra só o estado do systemd.
- **Sair do console não para o sandbox**; o tmux de dentro guarda a sessão. Ao reconectar a tela pode parecer em branco até ser redesenhada:
  redimensione a janela, ou aperte `Ctrl-b r`.
