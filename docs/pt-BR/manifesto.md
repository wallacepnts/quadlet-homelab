# O manifesto do app: `apps/<app>/app.json`

Tudo o que um app diz de si mesmo mora num arquivo só, ao lado das units. É o modelo da
[loja de apps do CasaOS](https://github.com/IceWhaleTech/CasaOS-AppStore) — lá um app é um arquivo compose com
um bloco `x-casaos` que guarda os metadados —, num JSON nosso, ao lado das units do Quadlet em vez de dentro
delas.

Uma pasta é, portanto, as units, o `.env.example` se houver, este arquivo e o logo. Não há README por app, nem
`install.ini`: a tabela de serviços dos READMEs raiz é gerada a partir dos manifestos, e o painel
mostra as notas. As descrições e as notas são escritas em inglês e português.

```json
{
  "title": "Memos",
  "short_desc": { "en": "Quick notes.", "pt": "Notas rápidas." },
  "description": { "en": "…", "pt": "…" },
  "author": "usememos",
  "source": "https://github.com/usememos/memos",
  "docs": "https://www.usememos.com/docs",
  "category": "Productivity",
  "units": { "memos": { "upstream": "usememos/memos" } }
}
```

e, ao lado, o logo e as capturas de tela como arquivos comuns:

```
apps/memos/
├── memos.container
├── app.json
├── notes.en.md              # só para app que precisa: o que fazer primeiro, e o notes.pt.md ao lado
├── icon.svg                 # o logo: icon.svg, .png, .webp ou .jpg, até 512 KB
├── icon-dark.svg            # opcional: o logo mostrado no tema escuro (mesmos formatos); o icon.svg continua o do tema claro
└── screenshots/             # opcional: 1.png, 2.png ... até seis, até 1 MB cada
```

## As notas

`notes.en.md` e `notes.pt.md` guardam o que a pessoa precisa fazer no primeiro acesso, ou o que pode machucá-la: desligar o
cadastro, trocar uma senha padrão, uma biblioteca que precisa ser posta no lugar. **Só um app que precisa tem**, sempre nos
dois idiomas, com até 2.500 caracteres cada (o `check.py` confere os dois). O que for maior, ou sobre como a unit é feita,
vai em `docs/` (o endurecimento medido está em `docs/hardening.md`). O painel mostra na tela do app.

## Os campos

| Campo | Obrigatório | Significado |
| --- | --- | --- |
| `title` | sim | O nome mostrado na loja e na tabela de serviços. |
| `short_desc` | sim | `{en, pt}`: uma frase curta e simples em cada idioma, até 70 caracteres, sem travessão nem parênteses (*Um servidor de mídia para a sua coleção.*). É a descrição na tabela e no cartão. Ressalvas vão nas notas. |
| `description` | sim | `{en, pt}`: o que o app é, em poucas linhas. O painel mostra ao abrir o app. |
| `author` | não | Quem faz o projeto (o dono de `source`). |
| `source` | não | O repositório do projeto, uma URL https. O painel o liga, e as issues e releases vêm dele. |
| `website` | não | A página do projeto, uma URL https. |
| `docs` | não | A documentação do projeto, uma URL https. |
| `architectures` | não | `["amd64", "arm64"]`: onde a imagem roda, quando se sabe (o painel também pergunta ao registry). |
| `category` | não | **Obrigatório.** Uma das categorias de `qhui.TAXONOMIA` (as categorias da loja; o grupo acima dela vem da tabela, nunca se escreve aqui); o `check.py` recusa qualquer outro nome. Infraestrutura sem lugar entre elas (homepage, postfix, toolbx) não tem. |
| `tags` | não | `["network", "privacy"]`: do que o app trata, atravessando as categorias: no máximo 5, cada uma de `TAGS` no `qhui.py` (a loja as mostra nos dados do app, um clique busca pela tag, e a busca as encontra). O nome em inglês é a chave em palavras; o em português é o da tabela. |
| `min_podman` | não | `"6.1"`: um piso acima da 5.4.2 que todo app já exige, para uma unit que usa uma chave Quadlet mais nova. Nunca abaixo da 6.0 (o `check.py` recusa). |
| `requires_https` | não | `true`: o app quebra em HTTP puro (um cofre, um service worker). O painel avisa quando ele é acessado só pela rede local. |
| `no_gui` | não | `true`: o app não tem interface web (um runner, um relay de e-mail, uma caixa de ferramentas); a loja não mostra endereço nem o botão Abrir, qualquer que seja a porta que ele publica. |
| `deprecated` | não | Texto: por que foi descontinuado. A loja não oferece instalar. |
| `secrets` | por `Secret=` | `{"<secret>": "rand-hex 32"}`: como cada secret é feito (`rand-hex N`, `rand-base64 N`, `rand-urlsafe N`, `rand-alnum N`, `shell <cmd>`, `manual <texto>`). |
| `validate` | não | `{"<secret>": "shell <cmd>"}`: uma conferência de um secret `manual` que só o outro lado sabe julgar. O valor chega por stdin. |
| `expires` | não | `{"<secret>": {"days": 90, "refused": "<regex>"}}`: um secret `manual` que deixa de funcionar sozinho. `days` é a validade, contada de quando foi gravado (a loja avisa 14 dias antes); `refused` é o que, no log da unit principal desde o último início, significa que o outro lado o recusou. Um ou os dois. A loja então oferece um campo para trocá-lo (`qh <app> --secret <nome>`). |
| `config` | não | `{"<arquivo na pasta>": "<onde cai no host>"}`: arquivos auxiliares que o `qh` copia uma vez e nunca sobrescreve. |
| `managed` | não | `{"<arquivo da pasta>": "<onde cai no host>"}`: os arquivos do próprio app — uma `Containerfile`, um script de início — que o `qh` copia a cada instalação e atualização, sobrescrevendo o que houver (ao contrário do `config`, que passa a ser da pessoa depois da primeira cópia). O `check.py` confere se os arquivos existem. |
| `vars` | por `${VAR}` em `Volume=` | `{"MEDIA_DATA_DIR": "~/data"}`: as variáveis do systemd que uma unit usa, e o padrão que a instalação oferece. |
| `ask` | não | `{"<segredo manual ou nome de vars>": {"type": "password", "label": {"en": "…", "pt": "…"}, "hint": "…", "min": 12, "max": 64, "regex": "…", "pattern_error": "…", "required": true}}`: como o formulário de instalação pergunta, como o `form_fields` do Runtipi. `type` é `text` (padrão), `password`, `email`, `number`, `url` ou `path`; `label`, `hint`, `placeholder` e `pattern_error` são um texto ou um par `{en, pt}`; `min`/`max` são um tamanho (uma faixa em `number`); `regex` precisa casar o valor inteiro. O navegador confere enquanto se digita e o servidor confere de novo antes de instalar. `default` (só em segredo `manual`) o torna opcional: vazio, o secret é criado com esse valor, ou com o que o `.env` tinha para a variável que o `Secret=` define, cuja linha então sai do `.env`; a página do app tem um campo para trocar. |
| `login` | não | `{"user": "admin", "password": "<secret>"}`, ou `{"credentials": "<secret>"}` quando um secret guarda `usuário:senha`: o que a instalação imprime. |
| `downloads` | não | `[{"file": "data/client-config.yml", "label": {"en": "…", "pt": "…"}, "hint": {…}}]`: um arquivo que o app gera para os clientes (a configuração de cliente do any-sync), oferecido para baixar na página do app depois de instalado. `file` é um caminho dentro da pasta de volumes do app, sem `/` no começo e sem `..`. |
| `choices` | não | `{"VERSION": {"question": "…", "options": [{"value": "11", "label": "Windows 11"}, "10"]}}`: uma escolha numa lista fechada que só importa na primeira instalação. Uma opção é `{value, label}` ou só o valor. A primeira é o padrão. | **O que uma resposta também define** fica na pasta do app, não no manifesto: `choices/<CHAVE>-<valor>.env.example` (linhas `CHAVE=valor` gravadas no mesmo `.env` quando essa resposta é escolhida; o idioma de um Windows também define `REGION` e `KEYBOARD`). O `check.py` confere os nomes contra as perguntas.
| `options` | não | `{"database": {"question": "…", "default": "postgres", "values": {"postgres": {"label": "PostgreSQL", "units": ["app-postgres"], "secrets": ["app-db-password"]}, "sqlite": {"label": "SQLite"}}}}`: uma escolha que o desenvolvedor oferece na primeira instalação (`question` e cada `label` são um texto ou `{"en": "…", "pt": "…"}`). Um valor cita as `units` opcionais que liga e os `secrets` de que precisa (cada um com receita em `secrets`); com `image_suffix` (`"-minimal"`) roda a imagem da unit principal com a mesma tag mais esse sufixo (uma variante mais leve da mesma versão; exige um `Image=` com tag), Com `image` (`{"repo": "lscr.io/linuxserver/app", "tag": "{version}"}`, a forma da tag é opcional) a unit principal roda como outra build do mesmo app, como a da linuxserver.io: o `Image=` da unit é a build padrão, a versão fixada segue o repositório escolhido, e o que aquela build precisa (outro usuário, capabilities, raiz gravável, as variáveis dela) é o drop-in e o `.env.example` do valor; a build é escolhida na primeira instalação e mantida, já que a configuração dela não é a da outra. **Nada mais do que um valor muda fica no manifesto**: as linhas que ele acrescenta à unit principal são um arquivo de drop-in na pasta do app, `options/<chave>-<valor>.container.conf` (linhas do Quadlet em `[Container]` / `[Service]`; a loja as mostra em Personalizar → Avançado), ou `options/<chave>-<valor>.<unit>.container.conf` para as linhas que acrescenta a outra unit do stack (escrito só quando essa unit é instalada), e as variáveis que ele liga ficam em `options/<chave>-<valor>.env.example` (linhas `CHAVE=valor`); o `qh` as escreve no `.env` da unit principal quando a linha falta, está comentada ou ainda tem o valor do `.env.example`; uma que você mudou é mantida. Uma unit que nenhum valor cita fica sempre ligada. Uma unit que um valor citava e que os valores escolhidos já não citam é parada e tem os arquivos removidos na próxima atualização (os dados ficam). Com `group` (um texto ou `{"en","pt"}`), uma opção de dois valores aparece como caixa de seleção sob o título do grupo, separada do modo de instalação (marcada = o valor que não é o `default`). No mínimo dois valores; `default` é um deles. Com `requires` (`"nvidia-gpu"`) um valor diz que precisa de algo do host: o `qh` confere (para a GPU NVIDIA, uma spec CDI em `/etc/cdi` ou `/var/run/cdi`, que o `nvidia-ctk cdi generate` escreve) e avisa antes de instalar, e a loja avisa na tela de instalação enquanto o host não tem; avisa, não bloqueia, já que o toolkit pode ser configurado logo depois. |
| `variants` | não | `{"choice": "VERSION", "values": {"xp": {"name": "xp", "title": "Windows XP", "icon": "icons/xp.svg", "bg": "#e9f1fb", "bg2": "#c9dcf2"}}}`: cada valor de uma das `choices` da instalação é um sistema próprio. A instalação vira uma instância com o nome dele (`windows-xp`: container, units, pasta de dados, `.env`, secrets e nome no tsdproxy), com o título, o logo (um arquivo na pasta do app, em `icons/`) e a cor da placa daquele sistema, e com a pergunta já respondida (o `.env` traz `VERSION=xp`). `name` é minúsculas, números e hífens, um por valor; o mesmo sistema duas vezes é recusado, e outro vai ao lado. O `check.py` confere os nomes, as cores e se cada logo existe. |
| `widgets` | não | `[{"type": "immich"}, {"type": "sonarr", "unit": "vm-qemu"}]`: alguns números de dentro do app, mostrados no azulejo e no painel dele (fotos no Immich, consultas bloqueadas no AdGuard…). `type` é um que a loja sabe ler (`svcwidgets.TYPES`: immich, adguard, paperless, uptime-kuma, sonarr, radarr, jellyfin); `unit` só numa pasta de vários. A chave de cada um é digitada no painel e fica no servidor, nunca no manifesto. |
| `scripts` | não | `[{"name": {"en": "Reload the gallery", "pt": "Recarregar a galeria"}, "command": "python manage.py seed_gallery", "unit": "app-api"}]`: até 12 comandos do app, mostrados como botões acima do terminal do container que `unit` nomeia (o principal, por padrão); um clique digita a linha no terminal e a executa. Uma linha cada, até 500 caracteres; `unit` tem de ser um `.container` da pasta. |
| `icon` | não | `{"bg": "#12352a", "fit": 1.2, "tone": "dark"}`: como o logo fica na placa dele no painel, cada chave opcional. `bg` é a cor da placa (para um logo que não aparece na automática), e `bg2` termina um degradê que começa em `bg`; `fit` (0,8 a 1,4) escala o logo, que o painel mede sozinho se faltar; `tone` é `light`, `color`, `dark` ou `full` (o logo preenche a placa; um `bg` dado junto aparece atrás das partes transparentes da imagem, para uma mascote recortada do fundo). Um app com um `icon-dark.*` ao lado do `icon.*` tem dois logos: o painel usa o que se lê na cor da placa (o `icon-dark` numa placa escura), ou segue o tema quando não há cor, e a pessoa pode fixar a versão na personalização. |
| `backup` | não | `{"mode": "stop", "exclude": ["upload/thumbs"]}`: parar o serviço durante a cópia, e as pastas que se refazem sozinhas. |
| `units` | não | Por unit, abaixo. |

## `units`

Uma entrada por `.container` que precise, com a chave sendo o basename da unit:

| Campo | Significado |
| --- | --- |
| `upstream` | De onde vem a versão dela: `owner/repo` (uma release do GitHub), `registry:<regex>`, `compose:<owner>/<repo>:<arquivo>` (um apoio fixado no que o compose do app valida), ou `-` (nada comparável). Omitido, é derivado do nome da imagem onde a convenção vale (`ghcr.io/<org>/<repo>`, `docker.io/<org>/<repo>`). |
| `image` | O formato da tag quando não é só a versão: `v{version}`, `{version}-alpine`, `{version:2}`. Uma unit cujo `Image=` **não tem tag** acompanha uma release, o `qh` fixa a última release no host (veja [auto-update](./auto-update.md)), e o formato é `{version}` a menos que isto diga outro. |
| `title` | O nome que a loja dá a este container, um texto ou `{"en": "…", "pt": "…"}`. |
| `db` | Uma unit que é um banco de dados: `{"kind": "postgres", "user": "app", "database": "app", "password": "<secret>"}` (`kind` é postgres, mariadb, mysql, redis, valkey ou mongo; a senha cita um dos `secrets` do app; `host` e `port` são opcionais, o host é o apelido de rede da unit e a porta, a do tipo). A loja mostra a página **Credenciais** da unit (usuário, senha com olho, banco, host e porta internos, a URL de conexão, cada um com botão de copiar), uma etiqueta com o tipo, um atalho para publicar a porta em `127.0.0.1` e, para PostgreSQL e MariaDB, um **dump** tirado com o banco rodando, com baixar e restaurar (a restauração pede o nome do banco e exige os outros containers do app parados). |
| `login`, `choices` | Como acima, para uma pasta de serviços independentes que não dividem um só. |

## Categorias

Seis categorias se dividem em **tipos**, como no site (Media Streaming: Music & Audio Streaming, Media Servers, Video Streaming; também File Transfer, Document Management, Communication, Games e Software Development; `SUBCATEGORIAS` em `qhui.py`). A `category` de um app pode nomear um tipo, e então ele também está na categoria: onde a categoria tem tipos, ponha o app no que cabe. Todo grupo, categoria e tipo tem um ícone (`ICONES`, nomes de ícones [Phosphor](https://phosphoricons.com), MIT, o conjunto que o site usa).

As categorias da loja seguem a lista [awesome-selfhosted](https://awesomeselfhosted.dev): **oito grupos, cada um com as suas categorias** (Mídia; Arquivos e documentos; Notas e conhecimento; Comunicação; Trabalho e negócios; Casa e vida; Web e publicação; Dev e infraestrutura), com os mesmos nomes e a mesma ordem. Um app tem **uma** categoria, `category` no `app.json`; o grupo vem da categoria, então nunca se escreve duas vezes. A categoria sem app aqui é escondida pela loja, não tirada da tabela.

A regra para escolher: a categoria é **para que o app serve**, não com o que ele é feito nem como roda. Quando duas servem, vale a que a própria descrição do projeto cita primeiro; *Miscellaneous* é o último recurso, não lugar para guardar o que ainda não foi lido.

As doze categorias da lista plana antiga (guardadas aqui para quem vem dela) não tinham lugar próprio e se espalharam pelo que cada app faz:

| Categoria plana | Para onde vão os apps |
| --- | --- |
| AI (IA) | Generative AI (o app que usa um modelo para outra coisa vai onde está essa outra coisa) |
| Downloads | Media Management (baixadores de torrent, Usenet e mídia); File Transfer (baixadores de arquivos comuns) |
| Monitoring (Monitoramento) | Self-Hosting Platforms (métricas, disponibilidade e logs do host e dos containers) |
| Virtual Machines (Máquinas Virtuais) | Self-Hosting Platforms |
| Network & Security (Rede e Segurança) | Proxy, DNS, Remote Access (VPNs, redes sobrepostas), Network Utilities (o resto); gerenciador de senhas vai para Password Managers |
| Home (Casa) | Home Automation & IoT, Inventory Management, Recipe Management, Health and Fitness, pela função |
| Personal (Pessoal) | Money & Budgeting, Health and Fitness, Genealogy, Travel Organization, pela função |
| Tools (Ferramentas) | pela função; o que sobrar vai para Miscellaneous |
| Productivity, Media, Files, Automation | pela função (Produtividade é a maior e se divide primeiro) |

A infraestrutura tem categoria como qualquer app (homepage é Personal Dashboards, postfix é Mail Transfer Agents, toolbx e gitea-runner são IDEs & Dev Tools): não há app sem categoria.

## Gerado, não escrito

A tabela de serviços do `README.md` e do `docs/pt-BR/README.md`, entre os marcadores `services:begin` e
`services:end`, vem de `title`, do arquivo do logo, de `short_desc` e de `category` (a tabela em português usa o `pt`): uma linha de links para os grupos, depois um título
por grupo e um título e uma tabela por categoria, na ordem de `qhui.TAXONOMIA`, e os apps sem categoria por último, em *Infraestrutura*. Grupo ou
categoria sem app fica de fora. O `python3 check.py --readme` a reescreve, e o `check.py` reprova quando ela está desatualizada.

## O que o formato do CasaOS tem e este não

O CasaOS traz `developer`, `tips.before_install`, `port_map`, `index`, `scheme`,
`thumbnail`, `release_notes`, e uma descrição para cada porta,
volume e variável de ambiente. Aqui as arquiteturas vêm do registry, a porta e o endereço das units, as notas de
versão do GitHub, e as notas cobrem as `tips`. A licença ficou de fora de propósito, e os comentários
também: o porquê de uma receita ter a forma que tem pertence a `docs/`, não ao manifesto.

## Conferir

O `python3 check.py` valida cada manifesto: os campos obrigatórios, o arquivo do logo, a
categoria, o formato de cada objeto, uma chave desconhecida no topo (um erro de digitação), e as regras de cada
parte (uma receita para cada `Secret=`, um `login` que cita um secret de verdade, um padrão em `vars` para cada
`${VAR}` num `Volume=`, o formato para cada unit sem tag). O `python3 manifest.py --selftest` testa o leitor.
