// The store's page. Every string the server sends goes in through textContent:
// descriptions and command output come from files and processes, not from us.
"use strict";

const T = {
  pt: {
    search: "Buscar apps", tabApps: "Meus apps", tabStore: "Loja", all: "Todos", other: "Outros",
    noneInstalled: "Nenhum app instalado ainda.", goStore: "Abrir a Loja", manage: "Gerenciar",
    installedBadge: "instalado", deprecatedBadge: "descontinuado", deprecatedNote: "Descontinuado:",
    noInstall: "Não dá para instalar este app daqui.",
    play: "Iniciar / retomar", pause: "Pausar", stopApp: "Parar", pausedBadge: "pausado",
    notes: "Notas",
    tfaTitle: "Verificação em duas etapas", tfaOff: "Desligada. Com ela, depois da senha o painel pede um código de 6 dígitos do seu app autenticador.", tfaOn: (n) => `Ligada. Códigos de recuperação restantes: ${n}.`,
    tfaTurnOn: "Ligar", tfaScan: "Leia o QR code no app autenticador (Aegis, Google Authenticator, Bitwarden…) ou digite a chave:", tfaCode: "Código de 6 dígitos", tfaConfirm: "Confirmar e ligar",
    tfaCodesTitle: "Códigos de recuperação", tfaCodesNote: "Guarde estes códigos num lugar seguro: cada um entra uma vez, se você perder o celular. Eles não serão mostrados de novo.", tfaDone: "Pronto, guardei",
    tfaDisable: "Desligar", tfaPassword: "Senha", tfaDisableBtn: "Desligar a verificação", tfaReset: "Tirar a verificação de OUTRA conta (celular perdido). A sua própria se desliga acima, com a senha e um código.", tfaResetBtn: "Tirar a verificação", tfaResetDone: "Verificação removida.",
    account: "Conta", accSignedAs: (u) => `Você entrou como ${u}.`, accOthers: "Outras contas", accSignOut: "Sair",
    accCurrent: "Senha atual", accNew: "Nova senha (8 ou mais caracteres)", accNew2: "Repita a nova senha", accSave: "Trocar a senha", accSaved: "Senha trocada.", accMismatch: "As senhas não são iguais.",
    accUserName: "Usuário", accMake: "Criar a conta ou redefinir a senha dela", accMade: "Conta salva.",
    settings: "Configurações", accessRule: "Como os apps são acessados", saveRule: "Salvar regra", applyRule: "Aplicar aos instalados",
    accessDesc: { local: "Sem tsdproxy: os apps abrem pela porta da rede local.", tailnet: "A porta da LAN fica fechada.", both: "As duas portas abertas; o Abrir oferece os dois caminhos." },
    power: "Servidor", powerDesc: "Reinicia ou desliga a máquina inteira, com todos os apps. Não funciona com uma tarefa em andamento.",
    powerReboot: "Reiniciar o servidor", powerOff: "Desligar o servidor", powerSure: "Confirmar", powerCancel: "Cancelar",
    powerRebooting: "Reiniciando… o painel volta sozinho quando o servidor responder.", powerOffDone: "Desligando. Para ligar de novo, só no botão da máquina.",
    ruleDefault: "Ainda não escolhida: vale tailnet.", ruleSaved: "Regra salva.",
    ruleDrift: (n, nomes) => `${n} serviço(s) instalado(s) não seguem esta regra: ${nomes}. Aplicar atualiza e reinicia cada um.`,
    tailnetOn: "Tailnet configurada: os endereços .ts.net aparecem nos apps.", tailnetOff: "Tailnet não configurada: os apps só abrem pelo endereço da rede local.",
    updateAll: (n) => `Atualizar todos (${n})`, updateAllSure: "Confirmar: reinicia cada um", updatingAll: "Atualizando…",
    purgeData: "Apagar também os dados, os secrets e o .env", purgeWarn: "Isto apaga os volumes do serviço, e não tem volta. Faça um backup antes se os dados importam.",
    volMore: "Mais opções deste volume", labelHint: "Privado (Z): só este container lê a pasta. Compartilhado (z): vários containers a leem, como na mídia.", pickTitle: "Selecionar", pickOk: "Selecionar",
    tzTitle: "Fuso horário dos apps", tzDesc: "Uma variável global: ao salvar, o TZ do .env dos apps que seguiam o fuso anterior é atualizado, e todo container do seu usuário (inclusive os de fora do qh) passa a usar este fuso na próxima partida. Para valer já nos que estão rodando, use “Reiniciar os apps agora”.",
    tzField: "Fuso horário", tzHost: (z) => `Fuso deste servidor: ${z}`, tzUseHost: "Usar o do servidor", tzNone: "Nenhum escolhido: cada app usa o TZ que o seu .env diz.",
    tzSaved: (z) => `Fuso global: ${z}`, tzSave: "Salvar fuso", tzApply: "Reiniciar os apps agora", tzDrop: "Remover o fuso global",
    tzOwn: (n, l) => `${n} app(s) têm outro fuso no .env (um fuso próprio, mantido como está): ${l}. Para seguirem o global, mude o TZ em Configurar do app.`, tzAllSame: "Todos os apps seguem o fuso global.",
    tzBad: "Escolha um fuso da lista (como America/Sao_Paulo ou Europe/Lisbon).", tzRunning: "Aplicando o fuso horário",
    tzHostTag: "do servidor", tzNoMatch: "Nenhum fuso com esse nome.", tzMore: (n) => `+${n} fusos: digite mais para afinar a busca.`, tzType: (n) => `${n} fusos: digite para buscar (ex.: sao, lis, tokyo).`,
    pickFolder: "Escolher pasta", newFolder: "nova subpasta (opcional)", useFolder: "Usar esta pasta", up: "Subir",
    roots: "pastas permitidas", noSubfolders: "Sem subpastas aqui.", noRoots: "Nenhuma das pastas permitidas existe ainda: digite o caminho.",
    preIntro: "Antes de instalar: o que você escolher aqui é conferido agora e aplicado logo depois da instalação.",
    preSave: "Guardar para a instalação", preDiscard: "Descartar", preSaved: "Guardado: vai junto com a instalação.",
    preNone: "Nada mudou em relação ao padrão: nada a guardar.",
    preRides: (u) => `Personalização guardada para ${u}: será aplicada depois da instalação.`, pinnedOnHost: "versão no host",
    console: "Console", consoleFailed: "não foi possível abrir o console",
    consoleServer: "Console do servidor", consoleHostHint: "Um shell no próprio servidor, com o seu usuário. Clique na tela para digitar. Programas de tela cheia (vim, top) não funcionam.",
    consoleHint: "Um shell dentro do container (bash, ou sh). Clique na tela para digitar. Programas de tela cheia (vim, top) não funcionam.",
    stDisks: "Discos", stDisksNone: "O sistema não informou discos.", stNetShares: "Compartilhamentos de rede", stNotMounted: "não montado", stReadOnly: "somente leitura", stRemovable: "removível", stFreeOf: "livres de",
    tabStorage: "Armazenamento", stImages: "Imagens", stImagesUnused: "Imagens sem uso", stVolumes: "Volumes", stVolumesUnused: "Volumes sem uso",
    stDist: "Distribuição", stByImage: "Por imagem", stByApp: "Por app (imagem + dados)", stByAppNote: "A imagem compartilhada é dividida entre os apps que a usam; os dados são os de cada app em volumes/.",
    stTabImgActive: "Imagens ativas", stTabImgUnused: "Imagens sem uso", stTabVolActive: "Volumes ativos", stTabVolUnused: "Volumes sem uso", stTabCtrs: "Containers",
    stSearch: "Buscar imagens, volumes e containers…", stColImage: "Imagem", stColId: "ID", stColSize: "Tamanho", stColCreated: "Criado", stColUsedBy: "Usada por", stColStatus: "Estado",
    stColName: "Nome", stColDriver: "Driver", stColOrigin: "Origem", stInUse: "Em uso", stWanted: "Pedida por um app", stFree: "Sem uso", stNone: "Nada por aqui.", stNoneSearch: "Nenhum item com esse nome.", stNoneHelp: "Quando houver algo desta lista, ele aparece aqui.", stClearSearch: "Limpar a busca",
    opsEmptyHelp: "Instalações, atualizações, backups e paradas feitos pelo painel ou pelo qh aparecem aqui, com a saída de cada um.", evEmptyHelp: "Aparecem aqui os containers que iniciaram, pararam, caíram ou ficaram doentes na última hora.",
    stOriginQh: "do qh", stOriginExt: "de fora", ctrBtnStart: "Iniciar", ctrBtnStop: "Parar", ctrRemove: "Remover", stTypeName: "Digite o nome para confirmar", stRefresh: "Atualizar",
    stTabNetUnused: "Redes sem uso", stDeleteAll: "Apagar todos", stSortBy: (c) => `Ordenar por ${c}`, hostName: "Servidor", stForeignNote: "Em um container de fora do qh o painel só age quando você pede, e nunca remove um que esteja rodando. Nos do qh, iniciar e parar passam pelo systemd, e remover abre a remoção do app (com a confirmação e o destino dos dados).", ctrStopFirst: "Pare o container antes de remover", ctrRemoveApp: "Remove o app inteiro: abre a confirmação",
    categories: "Categorias", allApps: "Todos os apps", tabLogs: "Registros", tabLogsOnly: "Logs", opsTab: "Operações", eventsTab: "Eventos", logContainers: "Containers de fora do qh", seeAll: "Ver tudo →", logAll: "Tudo", logInfo: "Info", logErrors: "Erros", logLines: "linhas", logPause: "Pausar", logResume: "Continuar", logClear: "Limpar", logDownload: "Baixar",
    logSource: "Origem", logPanel: "Painel (qh-store)", logSystem: "Sistema (todas as units)",
    logFilter: "Filtrar linhas…", logFollow: "seguir", logConnecting: "conectando…", logLive: "ao vivo", logEnded: "encerrado", logNoMatch: "(nenhuma linha casa com o filtro)",
    filterUpdates: "Com atualização", filterProblems: "Com problema",
    summaryLine: (r, p, z) => `${r} rodando · ${p} parado(s)${z ? ` · ${z} pausado(s)` : ""}`,
    failFailed: "falhou", failLoop: "reiniciando em loop", failRestarted: "reiniciou", failExit: "saída", failLast: "última falha",
    loopBadge: (n) => `loop de restart (${n}×)`, failedBadge: (c) => `falhou (saída ${c})`, restartedBadge: (n) => `reiniciou ${n}×`, stoppedBadge: "parado", updateTag: "Atualizar", capState: "Estado", capUsing: "Em uso", capVersion: "Versão", capCategory: "Categoria", ctlStopped: (n) => `${n} parado.`, undo: "Desfazer", ctlFailed: "Não foi possível:",
    backupFirst: "Backup antes",
    envType: { bool: "sim/não", number: "número", email: "e-mail", url: "URL", ip: "IP", password: "senha" },
    resLoading: "Verificando o Podman…",
    files: "Arquivos", filesRoot: "Apps", filesEmpty: "Pasta vazia.", filesNone: "Nenhum app com dados próprios.", filesLink: "atalho (não é seguido)",
    filesDownload: "Baixar", filesBack: "Voltar à pasta", filesBinary: "Arquivo binário: só dá para baixar.", filesCut: (n) => `Mostrando só o começo (${n}).`,
    filesMore: "A pasta tem mais itens do que cabem na lista.", filesNote: "Mexer nos arquivos de um app que está rodando pode corromper os dados dele: pare o app antes de apagar ou trocar o que ele usa.",
    filesDenied: "Sem permissão para ler isto.",
    filesUnits: "Units (systemd)", filesEnv: "Variáveis (.env)",
    filesRO: "Somente leitura: dá para ver e baixar, não alterar. Para mudar uma unit use Personalizar; para um .env, Configurar. Os secrets nunca aparecem aqui.",
    rawTitle: "O .container (código)", rawRepo: "É o arquivo do repositório, como ele será instalado.", rawCustom: "É o seu .container, guardado ao lado das configurações do painel: as atualizações usam este, não o do repositório.",
    rawWarn: "Este é o arquivo que o systemd lê. Um .container escrito à mão pode executar comandos e abrir o acesso ao host. O painel confere a sintaxe e avisa o que você acrescentou ao do repositório, mas não impede.",
    rawCheck: "Verificar", rawRestore: "Voltar ao do repositório", rawCopy: "Copiar", rawCopied: "Copiado.", rawOk: "Sem problemas.", rawRunning: "O que roda agora (unit instalada e personalização)",
    rawAck: "Entendo os riscos e quero usar este .container", rawNeedAck: "Marque que entendeu os avisos para continuar.", rawFormOff: "Com um .container próprio, o formulário desta unidade não é aplicado: o que você quer mudar vai no código.",
    rawSaved: "Salvar este .container", rawDiff: "Diferente do repositório.", rawSame: "Igual ao repositório.", rawUnitReset: "O painel volta ao .container do repositório e reinicia o serviço.", rawChanged: "Edite o código ou use o formulário, não os dois ao mesmo tempo.",
    podmanTitle: "Podman", podmanLine: (v) => `Neste servidor: Podman ${v}.`,
    podmanLate: (v, rec) => `O repositório foi verificado no Podman ${rec}. As versões 6.1.1 a 6.1.3 corrigiram falhas de segurança (extração de arquivos fora da pasta, importação de imagens e volumes, imagens de checkpoint). Atualize o pacote do host quando puder: ${v} é mais antiga.`,
    podmanOk: (rec) => `Igual ou mais nova que a ${rec}, com a qual o repositório foi verificado.`,
    secretRefused: (n) => `${n} foi recusado pelo outro lado desde o último início: o que depende dele não funciona até ele ser trocado.`,
    secretExpiring: (n, d) => d <= 0 ? `${n} foi gravado há mais tempo do que dura (${-d} dia(s) além): troque antes que algo precise dele.` : `${n} vence em ${d} dia(s), contando de quando foi gravado.`,
    secretNew: "Valor novo", secretSave: "Conferir e trocar", secretCheck: "O valor novo é conferido antes de ser gravado; se for recusado, o antigo continua. Depois, o que usa o secret reinicia.",
    secretBadge: "Trocar chave", secretBadgeBad: "Chave recusada",
    driftTitle: (units) => `O .container de ${units} mudou no repositório desde a instalação`, driftHint: "Atualizar escreve o arquivo novo e reinicia o serviço. A diferença (− o que roda agora, + o que o repositório diz):", driftNone: "Sem diferença.",
    legacyTitle: (velho, n) => `Uma instalação antiga do ${velho} foi encontrada (${n} apps)`,
    legacyBody: "Cada um deles agora é um app independente, com a própria pasta de dados e as próprias configurações. Migrar move os dados e as configurações para os apps novos (nada é copiado nem apagado, só renomeado), reescreve as units a partir do repositório e liga de novo o que estava rodando.",
    legacyButton: "Migrar", legacyRunning: "Migrando…", migrateAction: "Migração",
    prStep: (n, total) => `Passo ${n} de ${total}`, prElapsed: "decorrido", prDone: "Concluído", prFailed: "Falhou neste passo", prWaiting: "esperando…",
    stMkdir: "Criar as pastas", stMkdirData: "Criar a pasta dos dados", stMkdirUnits: "Criar a pasta das units", stCopyUnit: "Copiar a unit", stCopyEnv: "Copiar as configurações (.env)", stSecret: "Criar o secret", stChown: "Ajustar o dono dos dados", stReload: "Recarregar o systemd",
    stRestart: (u) => `Reiniciar ${u}`, stHealthy: (n) => `Esperar ficar saudável (até ${n}s)`, stKeep: "Guardar a versão atual, para poder voltar", stPull: "Baixar a imagem", stStart: (u) => `Iniciar ${u}`,
    stStop: (u) => `Parar ${u}`, stRemoveUnit: "Remover a unit", stBackup: "Empacotar os dados", stRestore: "Restaurar os dados",
    prApp: (i, n, nome) => `Aplicativo ${i} de ${n} · ${nome}`, prAppsDone: (n) => `${n} aplicativos concluídos`,
    
    fGrid: "Grade", fList: "Lista", fColName: "Nome", fColSize: "Tamanho", fColDate: "Modificado", fPlaces: "Locais",
    fUpload: "Enviar", fNewFolder: "Nova pasta", fRename: "Renomear", fCopy: "Copiar", fCut: "Recortar", fPaste: "Colar", fDelete: "Apagar",
    fSure: (n) => `Confirmar: apagar ${n} ${n === 1 ? "item" : "itens"}`, fCancel: "Cancelar", fOk: "OK", fName: "Nome", fSel: (n) => `${n} selecionado${n === 1 ? "" : "s"}`,
    fSearch: "Buscar pelo nome", fSearchIn: (q) => `Resultados para "${q}"`, fSearchNone: "Nada encontrado.", fSearchMore: "Só os primeiros resultados: refine a busca.",
    fZip: "Baixar em zip", fMoved: (n, dest) => `${n} movido${n === 1 ? "" : "s"} para ${dest}.`, fRunning: "App em execução: não dá para apagar, mover nem renomear os arquivos dele.",
    fLocked: "O app está em execução: pare-o antes de apagar, mover ou renomear arquivos dele.", fTooBig: (max) => `Passa do limite de envio (${max}).`, fNoSpace: "Não cabe no disco.",
    fSending: (i, n, nome) => `Enviando ${i} de ${n}: ${nome}`, fSent: (n) => `${n} enviado${n === 1 ? "" : "s"}.`, fDrop: "Solte os arquivos aqui para enviar", fReadHere: "Escolha uma pasta de um app para mexer nos arquivos.",
    fEdit: "Editar", fSave: "Salvar", fSaved: "Salvo.", fClip: (n, modo) => `${n} ${modo === "move" ? "recortado" : "copiado"}${n === 1 ? "" : "s"}`, fExists: "Já existe.", fRefresh: "Atualizar", fSelectAll: "Selecionar tudo",
    
    resUsageRefresh: "Recalcular", resUsageLoading: "Calculando…", 
    powerLater: "Agendar", powerWhen: { "15": "em 15 minutos", "60": "em 1 hora", "240": "em 4 horas", at: "num horário…" },
    powerAction: "O quê", powerSchedule: "Agendar", powerScheduled: (acao, quando) => `${acao === "reboot" ? "Reiniciar" : "Desligar"} agendado para ${quando}.`, powerUnschedule: "Cancelar agendamento",
    hTab: "Saúde", hStatus: { healthy: "saudável", unhealthy: "com problema", starting: "iniciando", none: "sem sonda" }, hNotRunning: "O container não está rodando.",
    hStreak: (n) => `${n} ${n === 1 ? "falha seguida" : "falhas seguidas"}`, hEvery: "A cada", hTimeout: "tempo máximo", hRetries: "tentativas", hStartPeriod: "janela de início", hCommand: "Comando",
    hOnFail: "Quando fica doente", hOnFailNone: "nada: o systemd não age (a unit pode pedir `HealthOnFailure=kill` em Personalizar → código)", hRun: "Rodar agora", hRunning: "Rodando…",
    hResult: (rc) => (rc === 0 ? "A sonda passou." : `A sonda falhou (saída ${rc}).`), hRuns: "Últimas execuções", hStartedAt: "Início", hExit: "Saída", hOutput: "O que imprimiu", hNoRuns: "Nenhuma execução ainda.",
    rtTab: "Detalhes", rtIntro: "O que roda de verdade, como o Podman o vê. O Personalizar mostra o que a unit diz; aqui está o resultado.", rtImage: "Imagem", rtDigest: "Digest", rtCommand: "Comando", rtUser: "Usuário", rtWorkdir: "Pasta de trabalho",
    rtCreated: "Criado", rtStarted: "Iniciado", rtRestarts: "Reinícios", rtNetworks: "Redes", rtPorts: "Portas publicadas", rtNoPorts: "Nenhuma: só se chega por uma rede.", rtMounts: "Montagens", rtRW: "leitura e escrita", rtRO: "só leitura",
    rtEnv: "Variáveis de ambiente", rtShow: "Mostrar os valores", rtHide: "Esconder os valores", rtSecret: "secret", rtRevealNote: "Os valores aparecem mascarados: um `Secret=` do tipo env fica no ambiente do container.",
    rtLimits: "Limites e permissões", rtReadOnly: "sistema de arquivos somente leitura", rtPids: "processos", rtMemory: "memória", rtCapsDrop: "capacidades removidas", rtCapsAdd: "capacidades acrescentadas", rtSecurity: "segurança",
    forceStop: "Parar à força", forceRestart: "Reiniciar à força", forceSure: "Confirmar: mata na hora", forceHint: "Mata o container na hora (SIGKILL) e depois para ou reinicia a unit. Serve para quando ele não responde ao stop; pode perder o que não foi gravado.",
    
    imgRevision: "Revisão", 
    imgDetails: "Detalhes", imgHistory: "Camadas", imgRemove: "Apagar", imgNone: "Nenhuma imagem.",
    
    resImagesNote: (n, s) => `${n} imagem(ns) que nenhuma unit instalada nem container usa, até ${s}. Cada atualização deixa a anterior aqui. O espaço real pode ser menor: camadas são compartilhadas entre imagens.`,
    resSure: "Confirmar", resVolumesTitle: "Isto apaga dados.", resVolumesWarn: "Um volume guarda os dados de um app que não está mais usando. Digite volumes para liberar o botão.", stNetNote: "Redes que nenhum container usa e nenhuma unit declara.",
    cleanHint: (n, s) => `${n} imagem(ns) sem uso ocupam até ${s}.`, cleanOpen: "Limpar…",
    resWorking: "Apagando…",
    permsTitle: "Permissões", perm: {
      privileged: "Container privilegiado: tem acesso quase total ao host",
      podman_socket: "Controla todo o seu Podman: vê, para e cria qualquer container",
      host_network: "Usa a rede do host, sem isolamento de rede",
      cgroupns_host: "Enxerga os cgroups do host",
      selinux_off: "Sem o rótulo SELinux: pode ler volumes de outros apps",
      devices: "Acessa dispositivos do host", capabilities: "Capabilities extras do kernel" },
    alerts: "Alertas", alertsDesc: "Avisa um tópico do ntfy quando algo falha. Desligado por padrão; o mesmo aviso não se repete dentro do intervalo.",
    alertsOn: "Ativar alertas", alertServer: "Servidor ntfy (ex.: https://ntfy.exemplo.org)", alertTopic: "Tópico", alertToken: "Token (opcional)",
    alertTokenSet: "já definido; deixe em branco para manter", alertCooldown: "Não repetir antes de (horas)", alertDisk: "Disco acima de (%)",
    alertKinds: { failed: "Unit falhou", unhealthy: "Container unhealthy", restart_loop: "Loop de reinício", backup: "Backup falhou",
                  update: "Versão nova do projeto", disk: "Disco cheio" },
    alertSave: "Salvar alertas", alertTest: "Enviar teste", alertSaved: "Alertas salvos.", alertTested: "Teste enviado.",
    optionsTitle: "Opções de instalação", optionLocked: "escolhido na instalação; mudar move os dados (remova o app com os dados e instale de novo)",
    newInstance: "Nova instância", customizeInstance: "Personalizar a instância",
    instanceOf: (b) => `instância de ${b}`,
    readyToInstall: (n) => `Pronto para instalar ${n}. Leva cerca de um minuto.`,
    planTitle: "O que vai acontecer",
    backupsSeeAll: (n) => `Ver todos (${n})`, backupsNav: "Backups", backupsApp: "App", backupsAll: "Todos os apps", backupsNoApp: "O app deste backup não está no catálogo.", variantNote: (titulo, id) => `Será instalado como ${titulo}: o container, a pasta de dados e o ícone levam o nome ${id}.`, editUnit: "Editar a unit", editMine: "Minhas linhas (recomendado)", editWhole: "Arquivo inteiro", dpTitle: "Suas linhas (drop-in próprio)", dpHint: "Linhas Quadlet suas, gravadas em 60-custom.conf ao lado das geradas: valem por cima do modo e do formulário, e uma atualização não as apaga. Nada muda na loja. Vazio remove.", dpUndo: "Desfazer", dpEmpty: "Vazio: o drop-in próprio será removido.", envWhat: "Para que serve", downloadsTitle: "Arquivos para baixar", tabLook: "Aparência", lkTitle: "Título", lkIconUrl: "URL do ícone", lkIconBgHex: "Cor em hexadecimal", lkIconHint: "O ícone vem do endereço acima (https://…) ou de um arquivo deste servidor (caminho dentro da sua pasta). Para voltar ao original, escreva de novo o endereço que aparecia aqui.", lkIconBg: "Cor de fundo", lkIconBg2: "Segunda cor", lkGradient: "+ Degradê", lkNoGradient: "Sem degradê", lkIconBgNone: "Restaurar a cor original", lkWebUi: "Web UI", openVia: "Abrir pela",lkOpenTailnet: "Tailnet", lkOpenLocal: "Rede local", lkScheme: "Protocolo", lkHost: "Endereço", lkPort: "Porta", lkPath: "Caminho", lkDefault: "padrão", lkWebHint: "É para onde o botão Abrir leva. O que ficar vazio segue o endereço padrão do app.", lkNetwork: "Rede", lkNetDefault: "Rede local (padrão do Podman)", lkNetworkNewPre: "Uma rede nova só pode ser criada depois de instalar: instale e personalize o app, ou escolha uma das redes da lista.", lkNetworkNew: (n) => `Rede nova: "${n}" será criada, e o app entra nela.`, lkNetworkHint: "tsdproxy-net é a rede da tailnet; a rede local do Podman só alcança as portas publicadas. Sair da rede do tsdproxy faz o endereço da tailnet deixar de funcionar.", tagHint: "Já vem com a última versão. Abra a lista para uma das 15 mais recentes ou escreva a sua.", dockerImage: "Imagem do contêiner", dockerTag: "Versão (tag)", containerName: "Nome do contêiner", noLimit: "sem limite", latestPinned: "a última versão",
    emptyRows: "Clique em “+” para adicionar um.", hHost: "Host", hContainer: "Contêiner", hProto: "Protocolo", hIp: "IP (opcional)", hKey: "Chave", hValue: "Valor", hLabel: "Rótulo",
    qlPlaceholder: "Buscar apps… (Enter abre, Esc fecha)", qlOpen: "Abrir", qlStore: "Ver na loja", qlManage: "Gerenciar", qlWeb: (q) => `Buscar “${q}” na web`, qlNone: "Nenhum app com esse nome.",
    appearance: "Aparência", apTheme: "Tema", apThemes: { system: "Como o sistema", light: "Claro", dark: "Escuro", petroleo: "Petróleo" }, apAccent: "Cor de destaque",
    apAccents: { orange: "Laranja", blue: "Azul", green: "Verde", teal: "Petróleo", purple: "Roxo", pink: "Rosa", red: "Vermelho", slate: "Grafite" },
    apCard: "Cartões", apCards: { shadow: "Com sombra", hairline: "Com borda fina" }, apDensity: "Densidade", apDensities: { comfortable: "Confortável", compact: "Compacta" },
    apBg: "Imagem de fundo", apBgPick: "Escolher imagem…", apBgRemove: "Tirar o fundo", apBgBlur: "Desfoque", apBgDim: "Véu sobre a imagem",
    apBgHint: "PNG, JPEG ou WebP, até 8 MB. Fica no servidor, para todos os navegadores.", apSaved: "Aparência salva.",
    monDown: "não responde", monLocalOnly: "responde só pela rede local (a tailnet não)", monStatus: (c) => `responde com erro ${c}`, monMs: (ms) => `responde em ${ms} ms`,
    svcField: { photos: "fotos", videos: "vídeos", storage: "armazenamento", queries: "consultas", blocked: "bloqueadas", blocked_pct: "bloqueado",
      latency: "latência", documents: "documentos", inbox: "na caixa de entrada", up: "no ar", down: "fora do ar", wanted: "faltando", queued: "na fila",
      series: "séries", movies: "filmes", streams: "tocando agora", songs: "músicas" },
    svcNames: { immich: "Immich", adguard: "AdGuard Home", paperless: "Paperless-ngx", "uptime-kuma": "Uptime Kuma", sonarr: "Sonarr", radarr: "Radarr", jellyfin: "Jellyfin" },
    svcTitle: "Números do app", svcSetup: "Configurar widget", svcConnect: "Conecte para ver os números do app aqui.", svcSave: "Salvar", svcForget: "Esquecer",
    svcKey: "Chave de API", svcUser: "Usuário", svcPassword: "Senha", svcSlug: "Slug da página de status", svcUrl: "Endereço (opcional)",
    svcKeyKept: "já definida; deixe em branco para manter", svcNoUrl: "Sem endereço: o app não tem uma página publicada.",
    svcHelp: { immich: "Em Immich: Conta → Chaves de API, com a permissão server.statistics.", adguard: "O usuário e a senha de entrar no AdGuard Home.",
      paperless: "Em Paperless: Meu perfil → Token de API.", "uptime-kuma": "Crie uma página de status no Uptime Kuma e use o slug do endereço dela.",
      sonarr: "Em Sonarr: Settings → General → API Key.", radarr: "Em Radarr: Settings → General → API Key.", jellyfin: "Em Jellyfin: Painel → Chaves de API." },
    svcSecure: "A chave fica no servidor; o navegador só recebe os números.",
    netTitle: "Rede (tailnet)", netModes: { local: "Nenhuma", tailscale: "Tailscale", headscale: "Headscale" }, accessStep1: "1. Tailnet", accessStep2: "2. Onde os apps ficam",
    accessOpt: { tailnet: "Só pela tailnet", both: "Pela tailnet e pela rede local", local: "Só pela rede local" }, accessLocalOnly: "A única possível sem tailnet.", accessLocalNeedNone: "Escolha “Nenhuma” na etapa 1.",
    netDesc: { local: "Sem tailnet: os apps abrem pela porta na rede local e o tsdproxy fica desligado. É o jeito mais simples.",
      tailscale: "O host entra numa tailnet do Tailscale e o tsdproxy dá a cada app um nome HTTPS (um nome por app).",
      headscale: "Uma rede sua, sem conta em terceiros: o projeto roda o servidor Headscale, o host e o tsdproxy entram nele. Os apps ficam em HTTP na tailnet (o Headscale não emite certificado HTTPS)." },
    netState: "Como está", netTs: "Tailscale no host", netHs: "Servidor Headscale", netTsd: "tsdproxy",
    netNotInstalled: "não instalado", netNotRunning: "parado", netRunning: "rodando", netInstalledOnly: "instalado, parado", netNoKey: "sem a chave (authkey) ainda",
    netTailnet: "Nome da rede", netTailnetHint: "os apps ganham nomes nela", netServer: "Endereço do servidor Headscale", netServerHint: "um endereço que seus aparelhos alcancem (a LAN serve em casa)",
    varsTitle: "Pastas compartilhadas", varsDesc: "Um valor só para todos os apps que usam a mesma pasta (a de mídia, por exemplo): grava uma vez, cria a pasta nova e reinicia esses apps. Marque copiar para levar o conteúdo da pasta antiga.", varsCopy: "copiar o conteúdo da pasta antiga", varsApply: "Aplicar e reiniciar os apps", varsUsed: "usada por", varsNone: "Nenhum app instalado usa uma pasta compartilhada.",
    arrLink: "Ligar os apps arr", arrLinkDesc: "Sonarr, Radarr, Lidarr, Prowlarr e qBittorrent instalados se conhecem: o Prowlarr ganha os três como aplicações, cada um ganha a pasta de biblioteca e o qBittorrent como cliente de download (com a pasta /data/torrents). Só acrescenta o que falta; os indexadores continuam sendo escolha sua. Para o qBittorrent, defina antes uma senha nele e informe o usuário e a senha abaixo (ela não é guardada).", arrLinkUser: "Usuário do qBittorrent", arrLinkPass: "Senha do qBittorrent", arrLinkRun: "Ligar agora",
    netInstallTs: "Instalar o Tailscale", netInstallTsHint: "Abre o console do servidor e roda o instalador: ele mostra os comandos e pergunta antes (pede a senha do sudo ali).", netApply: "Aplicar", netNeed: "Falta no host (uma vez, com sudo):", netNowTs: "O Tailscale vai fazer o login: se aparecer um link abaixo, abra-o.", netDone: "Rede aplicada.",
    netHttps: "Os apps que exigem HTTPS não funcionam com Headscale:",
    pageApps: "Meus apps",
    sort_installed: "Instalados primeiro", sort_notinstalled: "Não instalados primeiro", sort_category: "Por categoria", newCustomInstall: "Nova instalação personalizada…", moreLabel: "Mais opções", menuDetails: "Ver detalhes",
    unavailable: "Indisponível", archNo: (a) => `Este app não publica imagem para ${a}.`, installingNow: "Instalando…", updatingNow: "Atualizando…", needsTag: (n) => `precisa de ${n}`, tagDb: "banco de dados",
    fInstalled: "Instalados", fNot: "Não instalados", filterLabel: "Filtrar a lista", colsGroup: "Apps por linha", colsLabel: (n) => `${n} por linha`, sort_added: "Adicionados recentemente",
    instNameHint: (p) => `O nome começa por "${p}"; o que vem depois é o nome da instância.`, instNameBad: "Depois do nome base, use letras minúsculas, números e - (até 31 caracteres).",
    onlyHere: "Só nesta máquina", onlyHereHint: "Publica as portas só em 127.0.0.1: o app só abre aqui (e pela tailnet, se houver).", usingNow: (m, c) => `Em uso agora: ${m} de memória, ${c}% de CPU.`, suggestLimit: "Sugerir um limite (o dobro)",
    expBtn: "Exportar", impBtn: "Importar", expFile: "personalizacao", expUnit: "container", expHint: "Salva as escolhas desta tela num arquivo .json (sem as senhas do Obrigatório), com o .container e as linhas que você escreveu à mão. Valores do .env que você alterou vão no arquivo.", impHint: "Preenche a tela com um arquivo exportado antes; você confere e instala.",
    expDone: "Exportado. O arquivo pode levar valores do .env que você alterou: não o compartilhe se tiver senhas.", impBad: "Arquivo inválido: use um .json exportado por esta tela.",
    impWrongApp: (x, y) => `Este arquivo é de ${x}, não de ${y}.`, impOk: (n) => `Importado (${n} container(s)). Confira e instale.`, impPartial: (n, l) => `Importado (${n} container(s)), mas não coube: ${l}.`,
    roleApp: "App", roleHelper: "Auxiliar", role_db: "Banco de dados", role_cache: "Cache", role_queue: "Fila", role_search: "Busca", unitsLabel: "Containers:",
    warnMajor: (r, a, b) => `Mudar a versão de ${a} para ${b} num ${r.toLowerCase()} pode tornar os dados ilegíveis: faça um backup antes.`,
    warnDbPort: (r) => `Publicar a porta de um ${r.toLowerCase()} deixa qualquer um na rede tentar conectar; o app já fala com ele por dentro.`,
    restoreEvery: "Restaurar todos", restoreThis: "Restaurar este container", requiredOf: (n) => `Pedido por ${n}`,
    modeAdds: "O que o modo de instalação acrescenta a esta unit", modeAddsHint: "Vem do modo escolhido em Geral, não deste formulário: a imagem, os containers de que depende e o que a imagem dele exige. Para mudar, escolha outro modo.",
    suffixNote: (x) => `Neste modo a imagem é a variante "${x}" da versão escolhida: o painel acrescenta isso sozinho, então escolha a versão sem ${x}.`,
    tabNews: "Novidades", newsAll: "Todos", newsMine: "Instalados", newsRefresh: "Atualizar",
    newsChecked: (quando) => `Verificado ${quando}`, newsBusy: (n, total) => `Buscando as novidades… ${n}/${total}`, newsEmpty: "Nenhuma novidade ainda. Volte em instantes.",
    newsNever: "ainda não", newsToday: "hoje", newsDays: (n) => `há ${n} d`, newsHours: (n) => `há ${n} h`, newsMinutes: (n) => `há ${n} min`, newsHasUpdate: "Atualização disponível", newsOpenApp: "Abrir o app",
    whatsNew: "Novidades", relOn: (tag, data) => `Versão ${tag}${data ? ` · ${data}` : ""}`, relMore: "Ver mais", relLess: "Ver menos", relGithub: "Notas completas no GitHub",
    lkLogoTheme: "Versão do logo", lkLogoAuto: "Automática (segue o tema do painel)", lkLogoLight: "Para fundo claro", lkLogoDark: "Para fundo escuro",
    isoPick: "Escolha a ISO no seu computador", isoSending: (p) => `Enviando… ${p}%`, isoSent: (n, tam) => `Enviada: ${n} (${tam}). A instalação vai usá-la.`, isoFail: "O envio falhou",
    installMode: "Como instalar", installModeHint: "A escolha vale na primeira instalação e depois fica fixa. Mudar muda os containers desta tela; o que você já preencheu nos que ficam é mantido.",
    secObrig: "Obrigatório", secGeral: "Geral", secAcesso: "Acesso", secDados: "Dados", secRecursos: "Recursos", secAvancado: "Avançado",
    changesCount: (n) => (n === 1 ? "1 alteração" : `${n} alterações`), changedHere: "Alterado aqui:", restoreField: "Voltar ao que era", restoreAll: "Restaurar tudo", fillRequired: "Preencha o que é obrigatório.",
    bellLabel: "Notificações", bellEmpty: "Tudo em dia.",
    sortBy: "Ordenar", sort_name: "Alfabeticamente", sort_state: "Por estado", sort_recent: "Último uso", sort_cpu: "Uso de processador", sort_mem: "Uso de memória", sort_update: "Com atualização primeiro", scrollLeft: "Rolar para a esquerda", scrollRight: "Rolar para a direita",
    recent: "Usados recentemente", allApps: "Todos os apps", navCollapse: "Recolher a barra lateral", navExpand: "Expandir a barra lateral",
    portConflict: "Uma porta que este app publica já está em uso:", portTaken: (p, proto, unit, dono) => `${p}/${proto} (${unit}) ${dono ? `é do ${dono}` : "está em escuta por outro programa"}.`,
    portSuggest: (n) => `A próxima livre é a ${n}.`, portUse: (n) => `Usar a porta ${n}`, portAnyway: "Instalar mesmo assim",
    tabMetrics: "Métricas", mLive: "ao vivo", mPerformance: "Desempenho", mLoad: "Carga", mCores: "Núcleos", mCached: "Cache", mActivity: "Atividade", mActivityHint: "eventos dos containers, última hora",
    mTopHint: "os containers mais ocupados", mDiskIo: "E/S de disco", mRead: "Leitura", mWrite: "Escrita", mBusy: "Ocupado", mReceived: "recebido", mStorage: "Armazenamento", mStorageHint: "onde ficam os dados",
    mFree: "livres", mEnvironment: "Ambiente", mTemp: "temperatura", mFans: "Ventoinhas", mUnavailable: "indisponível", mHardware: "Hardware", mBoard: "Placa", mHost: "Servidor", mName: "Nome",
    mSystem: "Sistema", mArch: "Arquitetura", mStack: "Pilha", mRunning: "Rodando", mStopped: "Parados", mImages: "Imagens", mVolumes: "Volumes", mContainers: "Containers",
    mTrialsHint: "apps em modo de teste", mNoTrials: "Nenhum app temporário.", mBiggest: "as maiores", mNoUnused: "Nenhuma imagem sobrando.",
    wHost: "Este servidor", wNow: "agora", wAgo: (x) => `há ${x}`, wPressure: "Pressão do sistema", wPressureHint: "% do tempo em que algo esperou, nos últimos 10 s",
    wPr: { cpu: "Processador", memory: "Memória", io: "Disco (E/S)" }, wAvg: "média de", wSwap: "Swap", wUsed: "Em uso", wNoSwap: "O servidor não usa swap.", wDiskIo: "Disco: leitura e escrita",
    wLink: "Rede física", wUp: "ligada", wDown: "desligada", wTop: "Maiores consumidores", wTrials: "Expira em breve", wUnused: "Imagens sem uso", wUnusedTotal: (n, tam) => `${n} sem uso, até ${tam}`,
    wEvents: "O que aconteceu na última hora", wEventsNone: "Nada fora do normal na última hora.",
    wEv: { start: "iniciou", stop: "parou", die: "caiu", kill: "foi encerrado à força", oom: "ficou sem memória", unhealthy: "ficou doente", recovered: "se recuperou", restart: "reiniciou" },
    hStat: { cpu: "Processador", mem: "Memória", disk: "Disco", net: "Rede" }, ctxStart: "Iniciar", ctxResume: "Retomar", ctxPause: "Pausar",
    apIconSize: "Tamanho dos ícones", apIconSizes: { small: "Pequeno", medium: "Médio", large: "Grande" }, apDepth: "Fundo", apDepths: { flat: "Chapado", soft: "Com profundidade e cor" },
    remove: "Remover", 
    linkName: "Nome", linkUrl: "https://…", linkBad: "Use um endereço http:// ou https://",
    updateAvailable: "Atualização disponível",
    getApp: "Instalar", dumpTitle: "Backup do banco (dump)", dumpNote: "Um arquivo SQL tirado com o banco rodando (pg_dump ou mariadb-dump), sem parar o app. Serve também para levar os dados a outra versão maior. Fica em backups/dumps na pasta de dados da loja.", dumpNone: "Nenhum dump ainda.", dumpNow: "Fazer um dump agora", dumpRestore: "Restaurar", dumpRestoreNow: "Substituir os dados e restaurar", dumpType: "Nome do banco", dumpRestoreNote: (b) => `Isto SUBSTITUI o que o banco ${b} tem agora pelo conteúdo do dump. Pare o app antes (os outros containers dele têm de estar parados). Digite o nome do banco para confirmar.`, dbCreds: "Credenciais", dbUser: "Usuário", dbName: "Nome do banco", dbPassword: "Senha", dbHost: "Host interno", dbPort: "Porta interna", dbUrl: "URL de conexão interna", dbNoPassword: "Este banco não tem senha: só quem está na rede do app o alcança.", dbInternalNote: "Estes dados valem para quem está na rede do app (os outros containers dele). De fora do servidor o banco não é alcançado, a menos que você exponha a porta.", dbExpose: "Expor a porta em 127.0.0.1…", dbExposeTitle: "Expor a porta", dbExposeNote: "Abre a folha Personalizar com a porta do banco já preenchida, só para esta máquina (127.0.0.1). Leia, confira o número e salve. Não a publique para a rede local sem querer: o banco não tem proteção além da senha.", tabOverview: "Visão geral", sideApp: "APP", sideContainers: "CONTAINERS", sideEnv: "Ambiente", scriptsLabel: "Comandos do app:", envAsText: "Editar como texto", envAsForm: "Voltar ao formulário", envTextHint: "O arquivo inteiro, como está: uma linha CHAVE=valor por variável, # para comentário. Salvar grava o texto todo (guarda uma cópia .bak) e reinicia o app. As variáveis aparecem aqui sem máscara.", volKind: { volume: "VOLUME", folder: "PASTA", file: "ARQUIVO" }, bkCardNone: "Nenhum backup ainda.", bkCardNow: "Fazer backup agora", bkCardAll: "Ver todos", cRun: "Execução", cCommand: "Comando", cmdEmpty: "o da imagem", cmdHint: "O que o container executa no lugar do comando da imagem (os espaços separam os argumentos; aspas agrupam). Vazio, fica o da imagem ou da unit.", cInit: "Processo init (RunInit)", initHint: "Põe um init na frente do app: ele repassa os sinais e recolhe processos mortos. Ligue para apps que ignoram o SIGTERM e demoram a parar.", cSysctls: "Sysctls", sysctlsHint: "Parâmetros do kernel só deste container (os de rede, net.*, e os de IPC que o Podman aceita).", lvLabel: "Níveis", lvAll: "Todos os níveis", stLabel: "Streams", stAll: "Todos os streams", logWrap: "Quebra de linha", logSettings: "Configurações dos logs", chCpu: "CPU", chMem: "Memória", chNetIn: "Entrada de rede", chNetOut: "Saída de rede", regTitle: "Registros de imagens", regDesc: "Para uma imagem privada (do GitHub, do GitLab, do Docker Hub): entre no registro com um usuário e uma senha ou token, e toda unit que usar essa imagem passa a conseguir baixá-la. A senha é guardada pelo Podman (`~/.config/containers/auth.json`) e nunca é mostrada de volta.", regNone: "Nenhum registro com login.", regHost: "Endereço do registro", regHostHint: "por exemplo ghcr.io, registry.gitlab.com ou docker.io", regUser: "Usuário", regPass: "Senha ou token", regPassHint: "No GitHub, um token com permissão de leitura de pacotes.", regLogin: "Entrar", regLogout: "Sair", regDone: "Entrou no registro.", cImage: "Imagem e nome", consoleShell: "Shell", consoleShellAuto: "Automático", consoleFull: "Tela cheia", consoleFullExit: "Sair da tela cheia", contTitle: "O que vai ser instalado", contContainers: (n) => `Containers (${n})`, contMain: "principal", contOptOn: "opcional · ligado por padrão", contOptOff: "opcional · desligado por padrão", contBuilt: "construída aqui", contSettings: "Ao instalar", contDefault: "padrão", contManual: "você informa", contGenerated: (n) => `${n} ${n === 1 ? "senha ou chave é gerada" : "senhas e chaves são geradas"} e guardada${n === 1 ? "" : "s"} no Podman`, contVarDefault: "padrão", factTags: "Assuntos", tagSearch: "Ver os apps com este assunto", factCategory: "Categoria", factAuthor: "Desenvolvedor", cancelling: "Cancelando…", installCancelled: "Instalação cancelada", installCustom: "Instalação personalizada…", installMore: "Instalação personalizada", lbPrev: "Anterior", lbNext: "Próxima", lbClose: "Fechar", lkSite: "Site", lkRepoGh: "Repositório no GitHub", lkRepo: "Repositório", lkDocs: "Documentação", lkDemo: "Demonstração", lkVideo: "Vídeo", factSize: "Tamanho", factLicense: "Licença", factArch: "Arquitetura", factVersion: "Versão", factUpdated: "Atualizado em", factRequires: "Requer", factAccess: "Acesso", accessTailnetHttps: "Tailnet (precisa de HTTPS)", installing: (n) => `Instalando ${n}`, inBackground: "Continuar em segundo plano", installNow: "Instalar agora", advanced: "Avançado", rolledBack: "voltou à versão anterior", techDetails: "Detalhes técnicos", logTitle: "O que foi feito", closeLabel: "Fechar",
    httpsNeeded: "precisa de HTTPS",
    httpsWarn: "Este app precisa de HTTPS: pela rede local (HTTP) o cofre e o service worker falham sem avisar. Use o acesso pela tailnet.",
    podmanOld: (need, host) => `Este app precisa do Podman ${need}+; o host tem ${host}. Atualize o Podman antes de instalar.`,
    hostCpu: "carga", hostMem: "RAM", hostUp: "ligado há",
    trialLabel: "Experimentar", trialKeep: "Manter", trialBadge: "experimento",
    trialNone: "instalar de vez", trialReboot: "até reiniciar o servidor",
    trialPurge: "apagar também os dados no fim",
    trialHint: "Remove sozinho no fim, por um timer do systemd. Só o serviço pedido, não o que ele trouxe junto.",
    trialEnds: (q, purge) => `Experimento: ${q}. Os dados ${purge ? "serão apagados" : "ficam"} no fim.`,
    trialIn: (s) => `termina em ${s}`, trialAtReboot: "termina no próximo reinício",
    trialUnits: { h: "h", d: "dias" },
    tabSummary: "Resumo", tabConfig: "Configurar", removeHint: "Remover o app e, se você quiser, os dados dele",
    cfgEnvHint: "Variáveis e opções do app", cfgLoginHint: "Usuário e senha de entrada", cfgCustomHint: "Portas, volumes e o .container", cfgExportHint: "Salva a personalização deste app num arquivo, para outra máquina ou outra instância", cfgInstanceHint: "Outra cópia do app, com dados próprios",
    customize: "Personalizar", customizedBadge: "personalizado", cPorts: "Portas", cVolumes: "Volumes",
    cEnv: "Variáveis de ambiente", restartOpt: { always: "Sempre", "on-failure": "Só se falhar", "on-abnormal": "Só se terminar de forma anormal", "on-abort": "Só se for interrompido", "on-success": "Só se terminar com sucesso", no: "Nunca" },
    typeValue: "Clique para digitar um valor (ex.: 1536m, 3g, 2.5)", cDevices: "Dispositivos", cGroups: "Grupos do container", groupName: "keep-groups, render, 105…", gpuRuntime: (r) => `Este servidor roda os containers com o ${r}, e só o crun respeita "keep-groups": um app que não é root recebe "permission denied" no dispositivo mesmo com o seu usuário nos grupos. Instale o crun (sudo zypper install crun) e ponha runtime = "crun" em [engine] num arquivo de ~/.config/containers/containers.conf.d/ (o drop-in da SUSE fixa o runc e vence o containers.conf), ou rode o app como root.`, addGpu: "+ Usar a placa de vídeo (GPU)", devicesHint: "Um dispositivo do host que o app precisa enxergar: placa de vídeo, adaptador USB. O caminho é o mesmo dentro do container.", groupsHint: "Para um dispositivo funcionar sem root, o container precisa dos grupos do seu usuário: escreva keep-groups. Também aceita o nome ou o número de um grupo.", cCaps: "Permissões extras do container",
    cRestart: "Política de reinício", add: "Adicionar", fromUnit: "(vem da unit)", removeRow: "Remover",
    ipOpt: "IP (opcional)", hostPort: "Porta no host", contPort: "Porta no container",
    hostPath: "Pasta no host", contPath: "Caminho no container", labelZ: "rótulo privado (Z)",
    labelz: "compartilhado (z)", labelNone: "sem rótulo", readOnly: "só leitura", envKey: "NOME",
    envValue: "valor", devPath: "/dev/…", previewBtn: "Ver o que será escrito", previewHide: "Esconder o que será escrito", saveApply: "Salvar e aplicar", saveOnly: "Salvar", saveOnlyHint: "Grava as mudanças sem reiniciar: o container segue como está até você aplicar.", pendingBadge: "mudanças não aplicadas", pendingNote: "Há mudanças salvas que ainda não foram aplicadas: o container segue como estava.", pendingApply: "Aplicar agora", pendingDiscard: "Descartar", cfgPendingHint: "Mudanças salvas que o container ainda não usa",
    revertBtn: "Reverter ao padrão", fileToWrite: "Arquivo que será gravado", generated: "Comando que o Quadlet gera",
    nothingChanged: "Nada diferente da unit do repositório.", filePath: "Arquivo",
    custIntro: "Muda esta instalação sem tocar na unit do repositório: a mudança fica num arquivo ao lado, " +
      "sobrevive ao Atualizar e some ao Reverter. Não há chave de privilégio (para isso, edite a unit à mão).",
    portsHint: "Publicar uma porta abre o app na rede local, qualquer que seja a regra de acesso.",
    volumesHint: (r) => `Pastas permitidas: ${r.join(", ")}. Para liberar outra, escreva o caminho em ~/.config/quadlet-homelab/store-roots.`,
    custEnvHint: "As variáveis do arquivo .env ficam em Configurar; aqui entram as extras.",
    custEnvFilled: "As variáveis do .env que será criado já vêm preenchidas. Uma variável global (como ${TZ}) vira o valor das Configurações ao instalar; escreva outro valor para dar um só a este app. O que você acrescentar abaixo entra direto no container.", envFromFile: "Vem do arquivo .env", envVar: "variável global", envVarHint: "Uma variável global: o valor vem das Configurações (o fuso horário). Escreva outro valor para dar um só a este app.",
    capsHint: "Por padrão o container começa sem nenhuma permissão especial do sistema. Cada caixa devolve uma, só para este app. Em geral não precisa mexer: marque só se o log do app reclamar de uma operação negada. Para uma que não esteja na lista, edite a unit à mão.",
    capInfo: { CHOWN: "trocar o dono de arquivos", DAC_OVERRIDE: "ignorar as permissões dos arquivos", FOWNER: "agir como dono dos arquivos", FSETID: "manter os bits setuid/setgid",
      KILL: "mandar sinais a processos de outro usuário", NET_BIND_SERVICE: "escutar em portas abaixo de 1024", NET_RAW: "sockets crus (ping e ferramentas de rede)",
      SETFCAP: "definir permissões em arquivos", SETGID: "trocar o grupo do processo", SETPCAP: "mexer nas permissões de processos", SETUID: "trocar o usuário do processo",
      SYS_CHROOT: "usar chroot", SYS_NICE: "mudar a prioridade de processos", MKNOD: "criar arquivos de dispositivo", AUDIT_WRITE: "escrever no log de auditoria" },
    limitsOff: "O systemd do seu usuário não delega os controladores memory e cpu, e com um limite o container não " +
      "sobe. Ligar é uma mudança de root (Delegate= no user@.service): veja docs/tools.md.",
    cLimits: "Limites", limMemory: "Memória máxima", limCpus: "CPUs", limMemoryHint: "ex.: 512m, 2g",
    limCpusHint: "ex.: 1.5 (um núcleo e meio)", limitsHint: "Valem na próxima partida do container. Vazio, sem limite.",
    baseChanged: "A unit do repositório mudou desde que você personalizou. A personalização zera listas e pode " +
      "esconder o que é novo: reveja e salve de novo.",
    none: "Nenhum app encontrado.", installed: "instalado", running: "rodando",
    attention: "atenção", changed: "repo mudou", install: "Instalar", update: "Atualizar",
    remove: "Remover", logs: "Logs", open: "Abrir", confirm: "Confirmar", cancel: "Cancelar",
    plan: "Plano (nada foi feito ainda)", working: "Executando…", done: "Concluído.",
    failed: "Terminou com erro", unit: "Unit", service: "systemd", container: "Container",
    repo: "Repo", start: "Iniciar", stop: "Parar", restart: "Reiniciar",
    secretHint: "Vazio = pular e criar depois à mão (ver o README).",
    exists: "já existe — vazio mantém o atual",
    removeNote: "Remove as units e para o serviço. Volumes, secrets e .env ficam. O nó da tailnet não é desregistrado: isso é no admin do Tailscale.",
    busy: "Outra tarefa está rodando. Espere ela terminar.",
    synced: "em dia", duplicated: "duplicada",
    installedTag: "Instalada", upstream: "Upstream", newVersion: "nova versão",
    gone: "imagem sumiu", checking: "verificando upstream…", checked: "upstream verificado",
    recheck: "Verificar agora", upToDate: "atualizado", pending: "release sem imagem ainda",
    login: "Login", user: "Usuário", password: "Senha", show: "Mostrar", hide: "Ocultar",
    copy: "Copiar", copied: "Copiado", noLogin: "Sem credencial para mostrar (o secret ainda não existe).",
    backups: "Backups", backupNow: "Fazer backup agora", download: "Baixar", restoreAction: "Restaurar",
    upload: "Enviar backup", noBackups: "Nenhum backup ainda.", backupDir: "Pasta",
    backupNote: "O backup para o serviço, empacota os dados e sobe de novo.",
    restoreNote: "Restaurar SOBRESCREVE os dados atuais com os do arquivo, sem volta.",
    typeToConfirm: "Digite o nome do serviço para confirmar:",
    notesFrom: "Releases desde a instalada", noNotes: "Nenhuma release nova para ler.",
    onGithub: "ver no GitHub",
    upgradeTo: (v) => `Atualizar para ${v}`,
    nothingToDo: "Nada a fazer: o instalado já é igual ao que o repositório fixa.",
    installWith: (deps) => `Instalar (com ${deps})`,
    requiresNote: (deps) => `Este app precisa de ${deps}, que ainda não está instalado. ` +
      `A instalação instala antes, na ordem certa.`,
    access: "Acesso", followRule: (m) => `Seguir a regra (${m})`,
    jobVerbs: { install: "Instalando", update: "Atualizando", upgrade: "Atualizando", remove: "Removendo", backup: "Fazendo backup de", restore: "Restaurando", access: "Aplicando o acesso de", start: "Iniciando", stop: "Parando", restart: "Reiniciando", "force-stop": "Parando à força", "force-restart": "Reiniciando à força", "update-all": "Atualizando tudo", settings: "Aplicando a regra de acesso", tz: "Aplicando o fuso horário", network: "Aplicando a rede", migrate: "Migrando", "trial-keep": "Mantendo", customize: "Aplicando a personalização de", "custom-unit": "Salvando o .container de", "custom-dropin": "Salvando as linhas próprias de", dump: "Fazendo o dump do banco de", "dump-restore": "Restaurando o banco de", secret: "Trocando o secret de" },
    modes: { local: "Rede local", tailnet: "Tailnet", both: "Rede local e tailnet" },
    configure: "Configurar", envSave: "Salvar e reiniciar", envHint: "Marque para ativar uma opção; desmarcar a comenta.",
    envNote: "Salvar reinicia o serviço (se estiver rodando). O arquivo anterior fica em .bak.",
    noEnv: "Este serviço não tem arquivo de configuração para editar.", active: "ativa",
    disk: "Disco", cpu: "CPU", mem: "Memória", runsOn: "Roda em", counting: "calculando…",
    noArm: (host, units) => `Sem imagem para ${host}: ${units}. Não vai rodar neste servidor.`,
    history: "Histórico", noHistory: "Nenhuma ação registrada ainda.", when: "Quando", what: "Ação", result: "Resultado",
    took: "Duração", from: "de", output: "Saída",
    act: { pause: "Pausar", resume: "Retomar", install: "Instalar", update: "Atualizar", upgrade: "Atualizar versão", remove: "Remover", backup: "Backup",
           restore: "Restaurar", access: "Acesso", env: "Configuração", start: "Iniciar", stop: "Parar", restart: "Reiniciar",
           customize: "Personalizar", revert: "Reverter", prune: "Limpar", "custom-unit": ".container próprio", "custom-dropin": "linhas próprias", dump: "Dump do banco", "dump-restore": "Restauração do banco", migrate: "Migração", "force-stop": "Parada à força", "force-restart": "Reinício à força", "image-rm": "Imagem apagada", tz: "Fuso horário", secret: "Troca de secret" },
    link: { project: "Site", repo: "Projeto", docs: "Documentação", issues: "Problemas", releases: "Releases", image: "Imagem", recipe: "Receita neste repositório" },
    shots: "Capturas de tela",
    lang: "English",
  },
  en: {
    search: "Search apps", tabApps: "My apps", tabStore: "Store", all: "All", other: "Other",
    noneInstalled: "No app installed yet.", goStore: "Open the Store", manage: "Manage",
    installedBadge: "installed", deprecatedBadge: "discontinued", deprecatedNote: "Discontinued:",
    noInstall: "It cannot be installed from here.",
    play: "Start / resume", pause: "Pause", stopApp: "Stop", pausedBadge: "paused",
    notes: "Notes",
    tfaTitle: "Two-factor sign-in", tfaOff: "Off. With it, after the password the panel asks for a 6-digit code from your authenticator app.", tfaOn: (n) => `On. Recovery codes left: ${n}.`,
    tfaTurnOn: "Turn on", tfaScan: "Scan the QR code with your authenticator app (Aegis, Google Authenticator, Bitwarden…) or type the key:", tfaCode: "6-digit code", tfaConfirm: "Confirm and turn on",
    tfaCodesTitle: "Recovery codes", tfaCodesNote: "Keep these codes somewhere safe: each one signs in once, if you lose your phone. They will not be shown again.", tfaDone: "Done, I saved them",
    tfaDisable: "Turn off", tfaPassword: "Password", tfaDisableBtn: "Turn off two-factor", tfaReset: "Remove the two-factor of ANOTHER account (lost phone). Yours is turned off above, with the password and a code.", tfaResetBtn: "Remove two-factor", tfaResetDone: "Two-factor removed.",
    account: "Account", accSignedAs: (u) => `You are signed in as ${u}.`, accOthers: "Other accounts", accSignOut: "Sign out",
    accCurrent: "Current password", accNew: "New password (8 or more characters)", accNew2: "Repeat the new password", accSave: "Change the password", accSaved: "Password changed.", accMismatch: "The passwords differ.",
    accUserName: "User name", accMake: "Make the account or reset its password", accMade: "Account saved.",
    settings: "Settings", accessRule: "How apps are reached", saveRule: "Save rule", applyRule: "Apply to the installed",
    accessDesc: { local: "No tsdproxy: the apps open on the LAN port.", tailnet: "The LAN port stays closed.", both: "Both ports open; Open offers both ways." },
    power: "Server", powerDesc: "Restarts or shuts down the whole machine, with every app. It does not work while a task is running.",
    powerReboot: "Restart the server", powerOff: "Shut down the server", powerSure: "Confirm", powerCancel: "Cancel",
    powerRebooting: "Restarting… the panel comes back by itself when the server answers.", powerOffDone: "Shutting down. To turn it on again, use the machine's button.",
    ruleDefault: "Not chosen yet: tailnet applies.", ruleSaved: "Rule saved.",
    ruleDrift: (n, nomes) => `${n} installed service(s) do not follow this rule: ${nomes}. Applying updates and restarts each one.`,
    tailnetOn: "Tailnet set: the .ts.net addresses show up on the apps.", tailnetOff: "Tailnet not set: apps open only at their local-network address.",
    updateAll: (n) => `Update all (${n})`, updateAllSure: "Confirm: restarts each one", updatingAll: "Updating…",
    purgeData: "Also delete the data, the secrets and the .env", purgeWarn: "This deletes the service's volumes, with no way back. Take a backup first if the data matters.",
    volMore: "More options for this volume", labelHint: "Private (Z): only this container reads the folder. Shared (z): several containers read it, as with media.", pickTitle: "Select", pickOk: "Select",
    tzTitle: "Time zone of the apps", tzDesc: "One global variable: once saved, the TZ of the .env of the apps that followed the previous zone is updated, and every container of your user (those outside qh too) uses this zone from its next start. To make the running ones take it now, use “Restart the apps now”.",
    tzField: "Time zone", tzHost: (z) => `This server's zone: ${z}`, tzUseHost: "Use the server's", tzNone: "None chosen: each app uses the TZ its .env says.",
    tzSaved: (z) => `Global zone: ${z}`, tzSave: "Save zone", tzApply: "Restart the apps now", tzDrop: "Remove the global zone",
    tzOwn: (n, l) => `${n} app(s) hold another zone in the .env (a zone of their own, kept as it is): ${l}. To make them follow the global one, change the TZ under the app's Configure.`, tzAllSame: "Every app follows the global zone.",
    tzBad: "Pick a zone from the list (like America/Sao_Paulo or Europe/Lisbon).", tzRunning: "Applying the time zone",
    tzHostTag: "this server's", tzNoMatch: "No zone with that name.", tzMore: (n) => `+${n} zones: type more to narrow it down.`, tzType: (n) => `${n} zones: type to search (e.g. sao, lis, tokyo).`,
    pickFolder: "Choose folder", newFolder: "new sub-folder (optional)", useFolder: "Use this folder", up: "Up",
    roots: "permitted folders", noSubfolders: "No sub-folders here.", noRoots: "None of the permitted folders exists yet: type the path.",
    preIntro: "Before installing: what you choose here is checked now and applied right after the install.",
    preSave: "Keep for the install", preDiscard: "Discard", preSaved: "Kept: it goes with the install.",
    preNone: "Nothing differs from the default: nothing to keep.",
    preRides: (u) => `Customization kept for ${u}: it will be applied after the install.`, pinnedOnHost: "version on the host",
    console: "Console", consoleFailed: "could not open the console",
    consoleServer: "Server console", consoleHostHint: "A shell on the server itself, as your user. Click the screen to type. Full-screen programs (vim, top) do not work.",
    consoleHint: "A shell inside the container (bash, or sh). Click the screen to type. Full-screen programs (vim, top) do not work.",
    stDisks: "Disks", stDisksNone: "The system reported no disks.", stNetShares: "Network shares", stNotMounted: "not mounted", stReadOnly: "read-only", stRemovable: "removable", stFreeOf: "free of",
    tabStorage: "Storage", stImages: "Images", stImagesUnused: "Unused images", stVolumes: "Volumes", stVolumesUnused: "Unused volumes",
    stDist: "Distribution", stByImage: "By image", stByApp: "By app (image + data)", stByAppNote: "A shared image is split among the apps that use it; the data is each app's own under volumes/.",
    stTabImgActive: "Active images", stTabImgUnused: "Unused images", stTabVolActive: "Active volumes", stTabVolUnused: "Unused volumes", stTabCtrs: "Containers",
    stSearch: "Search images, volumes and containers…", stColImage: "Image", stColId: "ID", stColSize: "Size", stColCreated: "Created", stColUsedBy: "Used by", stColStatus: "Status",
    stColName: "Name", stColDriver: "Driver", stColOrigin: "Origin", stInUse: "In use", stWanted: "Asked for by an app", stFree: "Unused", stNone: "Nothing here.", stNoneSearch: "No item with that name.", stNoneHelp: "When there is something in this list, it shows up here.", stClearSearch: "Clear the search",
    opsEmptyHelp: "Installs, updates, backups and stops done by the panel or by qh show up here, with the output of each.", evEmptyHelp: "Containers that started, stopped, crashed or turned unhealthy in the last hour show up here.",
    stOriginQh: "qh's", stOriginExt: "external", ctrBtnStart: "Start", ctrBtnStop: "Stop", ctrRemove: "Remove", stTypeName: "Type the name to confirm", stRefresh: "Refresh",
    stTabNetUnused: "Unused networks", stDeleteAll: "Delete all", stSortBy: (c) => `Sort by ${c}`, hostName: "Server", stForeignNote: "On a container outside qh the panel acts only when you ask, and never removes one that is running. On qh's own, start and stop go through systemd, and remove opens the app's removal (with its confirmation and what to do with the data).", ctrStopFirst: "Stop the container before removing it", ctrRemoveApp: "Removes the whole app: opens the confirmation",
    categories: "Categories", allApps: "All apps", tabLogs: "Records", tabLogsOnly: "Logs", opsTab: "Operations", eventsTab: "Events", logContainers: "Containers outside qh", seeAll: "See all →", logAll: "All", logInfo: "Info", logErrors: "Errors", logLines: "lines", logPause: "Pause", logResume: "Resume", logClear: "Clear", logDownload: "Download",
    logSource: "Source", logPanel: "Panel (qh-store)", logSystem: "System (all units)",
    logFilter: "Filter lines…", logFollow: "follow", logConnecting: "connecting…", logLive: "live", logEnded: "ended", logNoMatch: "(no line matches the filter)",
    filterUpdates: "With updates", filterProblems: "With problems",
    summaryLine: (r, p, z) => `${r} running · ${p} stopped${z ? ` · ${z} paused` : ""}`,
    failFailed: "failed", failLoop: "restart loop", failRestarted: "restarted", failExit: "exit", failLast: "last failure",
    loopBadge: (n) => `restart loop (${n}×)`, failedBadge: (c) => `failed (exit ${c})`, restartedBadge: (n) => `restarted ${n}×`, stoppedBadge: "stopped", updateTag: "Update", capState: "State", capUsing: "Using", capVersion: "Version", capCategory: "Category", ctlStopped: (n) => `${n} stopped.`, undo: "Undo", ctlFailed: "Could not:",
    backupFirst: "Back up first",
    envType: { bool: "yes/no", number: "number", email: "email", url: "URL", ip: "IP", password: "password" },
    resLoading: "Asking Podman…",
    files: "Files", filesRoot: "Apps", filesEmpty: "Empty folder.", filesNone: "No app with data of its own.", filesLink: "link (not followed)",
    filesDownload: "Download", filesBack: "Back to the folder", filesBinary: "A binary file: it can only be downloaded.", filesCut: (n) => `Showing only the start (${n}).`,
    filesMore: "The folder has more items than the list holds.", filesNote: "Changing the files of a running app can corrupt its data: stop the app before deleting or replacing what it uses.",
    filesDenied: "No permission to read this.",
    filesUnits: "Units (systemd)", filesEnv: "Environment (.env)",
    filesRO: "Read only: you can look and download, not change. To change a unit use Customize; for a .env, Configure. The secrets never show here.",
    rawTitle: "The .container (code)", rawRepo: "This is the repository's file, as it will be installed.", rawCustom: "This is your own .container, kept beside the panel's settings: updates use it, not the repository's.",
    rawWarn: "This is the file systemd reads. A hand-written .container can run commands and open the host up. The panel checks the syntax and flags what you added to the repository's, but does not stop you.",
    rawCheck: "Check", rawRestore: "Back to the repository's", rawCopy: "Copy", rawCopied: "Copied.", rawOk: "No problems.", rawRunning: "What runs now (installed unit and customization)",
    rawAck: "I understand the risks and want to use this .container", rawNeedAck: "Tick that you understood the warnings to go on.", rawFormOff: "With your own .container the form of this unit is not applied: what you want to change goes in the code.",
    rawSaved: "Save this .container", rawDiff: "Different from the repository's.", rawSame: "Same as the repository's.", rawUnitReset: "The panel goes back to the repository's .container and restarts the service.", rawChanged: "Edit the code or use the form, not both at once.",
    podmanTitle: "Podman", podmanLine: (v) => `On this server: Podman ${v}.`,
    podmanLate: (v, rec) => `The repository was verified on Podman ${rec}. Versions 6.1.1 to 6.1.3 fixed security flaws (files written outside a folder, image and volume imports, checkpoint images). Update the host package when you can: ${v} is older.`,
    podmanOk: (rec) => `The same as or newer than ${rec}, which the repository was verified on.`,
    secretRefused: (n) => `${n} was refused by the far end since the last start: what depends on it does not work until it is replaced.`,
    secretExpiring: (n, d) => d <= 0 ? `${n} was stored longer ago than it lasts (${-d} day(s) past): replace it before something needs it.` : `${n} expires in ${d} day(s), counting from when it was stored.`,
    secretNew: "New value", secretSave: "Check and replace", secretCheck: "The new value is checked before it is stored; if it is refused, the old one stays. Then what uses the secret restarts.",
    secretBadge: "Replace key", secretBadgeBad: "Key refused",
    driftTitle: (units) => `The .container of ${units} changed in the repository since the install`, driftHint: "Updating writes the new file and restarts the service. The difference (− what runs now, + what the repository says):", driftNone: "No difference.",
    legacyTitle: (velho, n) => `An old install of ${velho} was found (${n} apps)`,
    legacyBody: "Each of them is now an independent app, with its own data folder and its own settings. Migrating moves the data and the settings to the new apps (nothing is copied or deleted, only renamed), writes the units again from the repository and starts what was running again.",
    legacyButton: "Migrate", legacyRunning: "Migrating…", migrateAction: "Migration",
    prStep: (n, total) => `Step ${n} of ${total}`, prElapsed: "elapsed", prDone: "Done", prFailed: "Failed at this step", prWaiting: "waiting…",
    stMkdir: "Create the folders", stMkdirData: "Create the data folder", stMkdirUnits: "Create the units folder", stCopyUnit: "Copy the unit", stCopyEnv: "Copy the settings (.env)", stSecret: "Create the secret", stChown: "Set the owner of the data", stReload: "Reload systemd",
    stRestart: (u) => `Restart ${u}`, stHealthy: (n) => `Wait until it is healthy (up to ${n}s)`, stKeep: "Keep the current version, to be able to go back", stPull: "Pull the image", stStart: (u) => `Start ${u}`,
    stStop: (u) => `Stop ${u}`, stRemoveUnit: "Remove the unit", stBackup: "Pack the data", stRestore: "Restore the data",
    prApp: (i, n, nome) => `App ${i} of ${n} · ${nome}`, prAppsDone: (n) => `${n} apps done`,
    
    fGrid: "Grid", fList: "List", fColName: "Name", fColSize: "Size", fColDate: "Modified", fPlaces: "Places",
    fUpload: "Upload", fNewFolder: "New folder", fRename: "Rename", fCopy: "Copy", fCut: "Cut", fPaste: "Paste", fDelete: "Delete",
    fSure: (n) => `Confirm: delete ${n} ${n === 1 ? "item" : "items"}`, fCancel: "Cancel", fOk: "OK", fName: "Name", fSel: (n) => `${n} selected`,
    fSearch: "Search by name", fSearchIn: (q) => `Results for "${q}"`, fSearchNone: "Nothing found.", fSearchMore: "Only the first results: narrow the search.",
    fZip: "Download as zip", fMoved: (n, dest) => `${n} moved to ${dest}.`, fRunning: "The app is running: its files cannot be deleted, moved or renamed.",
    fLocked: "The app is running: stop it before deleting, moving or renaming its files.", fTooBig: (max) => `Over the upload limit (${max}).`, fNoSpace: "It does not fit on the disk.",
    fSending: (i, n, nome) => `Uploading ${i} of ${n}: ${nome}`, fSent: (n) => `${n} uploaded.`, fDrop: "Drop the files here to upload", fReadHere: "Open a folder of an app to work on its files.",
    fEdit: "Edit", fSave: "Save", fSaved: "Saved.", fClip: (n, modo) => `${n} ${modo === "move" ? "cut" : "copied"}`, fExists: "Already exists.", fRefresh: "Refresh", fSelectAll: "Select all",
    
    resUsageRefresh: "Recalculate", resUsageLoading: "Calculating…", 
    powerLater: "Schedule", powerWhen: { "15": "in 15 minutes", "60": "in 1 hour", "240": "in 4 hours", at: "at a time…" },
    powerAction: "What", powerSchedule: "Schedule", powerScheduled: (acao, quando) => `${acao === "reboot" ? "Restart" : "Shutdown"} scheduled for ${quando}.`, powerUnschedule: "Cancel the schedule",
    hTab: "Health", hStatus: { healthy: "healthy", unhealthy: "unhealthy", starting: "starting", none: "no probe" }, hNotRunning: "The container is not running.",
    hStreak: (n) => `${n} failing in a row`, hEvery: "Every", hTimeout: "timeout", hRetries: "retries", hStartPeriod: "start period", hCommand: "Command",
    hOnFail: "When it turns unhealthy", hOnFailNone: "nothing: systemd does not act (the unit can ask for `HealthOnFailure=kill` in Customize → code)", hRun: "Run now", hRunning: "Running…",
    hResult: (rc) => (rc === 0 ? "The probe passed." : `The probe failed (exit ${rc}).`), hRuns: "Last runs", hStartedAt: "Started", hExit: "Exit", hOutput: "What it printed", hNoRuns: "No run yet.",
    rtTab: "Details", rtIntro: "What really runs, as Podman has it. Customize shows what the unit says; this is the result.", rtImage: "Image", rtDigest: "Digest", rtCommand: "Command", rtUser: "User", rtWorkdir: "Working folder",
    rtCreated: "Created", rtStarted: "Started", rtRestarts: "Restarts", rtNetworks: "Networks", rtPorts: "Published ports", rtNoPorts: "None: it is reached over a network only.", rtMounts: "Mounts", rtRW: "read and write", rtRO: "read only",
    rtEnv: "Environment variables", rtShow: "Show the values", rtHide: "Hide the values", rtSecret: "secret", rtRevealNote: "Values are masked: a `Secret=` of type env ends up in the container's environment.",
    rtLimits: "Limits and permissions", rtReadOnly: "read-only filesystem", rtPids: "processes", rtMemory: "memory", rtCapsDrop: "capabilities dropped", rtCapsAdd: "capabilities added", rtSecurity: "security",
    forceStop: "Force stop", forceRestart: "Force restart", forceSure: "Confirm: kills at once", forceHint: "Kills the container at once (SIGKILL), then stops or restarts the unit. For when it does not answer the stop; what was not written is lost.",
    
    imgRevision: "Revision", 
    imgDetails: "Details", imgHistory: "Layers", imgRemove: "Delete", imgNone: "No images.",
    
    resImagesNote: (n, s) => `${n} image(s) that no installed unit or container uses, up to ${s}. Every update leaves the previous one here. The real space may be less: layers are shared between images.`,
    resSure: "Confirm", resVolumesTitle: "This deletes data.", resVolumesWarn: "A volume holds the data of an app that is no longer using it. Type volumes to enable the button.", stNetNote: "Networks that no container uses and no unit declares.",
    cleanHint: (n, s) => `${n} unused image(s) take up to ${s}.`, cleanOpen: "Clean up…",
    resWorking: "Deleting…",
    permsTitle: "Permissions", perm: {
      privileged: "Privileged container: near-total access to the host",
      podman_socket: "Controls all of your Podman: sees, stops and creates any container",
      host_network: "Uses the host network, with no network isolation",
      cgroupns_host: "Sees the host's cgroups",
      selinux_off: "No SELinux label: can read other apps' volumes",
      devices: "Accesses host devices", capabilities: "Extra kernel capabilities" },
    alerts: "Alerts", alertsDesc: "Tells an ntfy topic when something fails. Off by default; the same alert is not repeated within the interval.",
    alertsOn: "Turn alerts on", alertServer: "ntfy server (e.g. https://ntfy.example.org)", alertTopic: "Topic", alertToken: "Token (optional)",
    alertTokenSet: "already set; leave blank to keep it", alertCooldown: "Do not repeat within (hours)", alertDisk: "Disk above (%)",
    alertKinds: { failed: "Unit failed", unhealthy: "Container unhealthy", restart_loop: "Restart loop", backup: "Backup failed",
                  update: "New upstream release", disk: "Disk almost full" },
    alertSave: "Save alerts", alertTest: "Send a test", alertSaved: "Alerts saved.", alertTested: "Test sent.",
    optionsTitle: "Install options", optionLocked: "chosen at the install; changing it moves the data (remove the app with its data and install again)",
    newInstance: "New instance", customizeInstance: "Customize the instance",
    instanceOf: (b) => `instance of ${b}`,
    readyToInstall: (n) => `Ready to install ${n}. It takes about a minute.`,
    planTitle: "What will happen",
    backupsSeeAll: (n) => `See all (${n})`, backupsNav: "Backups", backupsApp: "App", backupsAll: "All apps", backupsNoApp: "This backup's app is not in the catalog.", variantNote: (titulo, id) => `It installs as ${titulo}: the container, the data folder and the icon are named ${id}.`, editUnit: "Edit the unit", editMine: "My lines (recommended)", editWhole: "Whole file", dpTitle: "Your own lines (own drop-in)", dpHint: "Quadlet lines of your own, written to 60-custom.conf beside the generated ones: they win over the mode and the form, and an update does not erase them. Nothing changes in the store. Empty removes it.", dpUndo: "Undo", dpEmpty: "Empty: the own drop-in will be removed.", envWhat: "What it is for", downloadsTitle: "Files to download", tabLook: "Appearance", lkTitle: "Title", lkIconUrl: "Icon URL", lkIconBgHex: "Colour in hexadecimal", lkIconHint: "The icon comes from the address above (https://…) or from a file on this server (a path inside your home folder). To go back to the original, write again the address that was here.", lkIconBg: "Background colour", lkIconBg2: "Second colour", lkGradient: "+ Gradient", lkNoGradient: "No gradient", lkIconBgNone: "Restore the original colour", lkWebUi: "Web UI", openVia: "Open via",lkOpenTailnet: "Tailnet", lkOpenLocal: "Local network", lkScheme: "Protocol", lkHost: "Address", lkPort: "Port", lkPath: "Path", lkDefault: "default", lkWebHint: "Where the Open button goes. Anything left empty follows the default address of the app.", lkNetwork: "Network", lkNetDefault: "Local network (Podman default)", lkNetworkNewPre: "A new network can only be created after installing: install the app and customize it, or pick one from the list.", lkNetworkNew: (n) => `New network: "${n}" will be created, and the app joins it.`, lkNetworkHint: "tsdproxy-net is the tailnet network; Podman's own network reaches only the published ports. Leaving the tsdproxy network ends the tailnet address.", tagHint: "It opens with the latest version. Open the list for one of the 15 newest, or write your own.", dockerImage: "Container image", dockerTag: "Version (tag)", containerName: "Container name", noLimit: "no limit", latestPinned: "the latest version",
    emptyRows: "Click “+” to add one.", hHost: "Host", hContainer: "Container", hProto: "Protocol", hIp: "IP (optional)", hKey: "Key", hValue: "Value", hLabel: "Label",
    qlPlaceholder: "Search apps… (Enter opens, Esc closes)", qlOpen: "Open", qlStore: "See in the store", qlManage: "Manage", qlWeb: (q) => `Search the web for “${q}”`, qlNone: "No app by that name.",
    appearance: "Appearance", apTheme: "Theme", apThemes: { system: "Like the system", light: "Light", dark: "Dark", petroleo: "Petrol" }, apAccent: "Accent colour",
    apAccents: { orange: "Orange", blue: "Blue", green: "Green", teal: "Teal", purple: "Purple", pink: "Pink", red: "Red", slate: "Slate" },
    apCard: "Cards", apCards: { shadow: "With a shadow", hairline: "With a thin border" }, apDensity: "Density", apDensities: { comfortable: "Comfortable", compact: "Compact" },
    apBg: "Background image", apBgPick: "Choose an image…", apBgRemove: "Remove the background", apBgBlur: "Blur", apBgDim: "Veil over the image",
    apBgHint: "PNG, JPEG or WebP, up to 8 MB. Kept on the server, for every browser.", apSaved: "Appearance saved.",
    monDown: "not answering", monLocalOnly: "answers on the local network only (not the tailnet)", monStatus: (c) => `answers with error ${c}`, monMs: (ms) => `answers in ${ms} ms`,
    svcField: { photos: "photos", videos: "videos", storage: "storage", queries: "queries", blocked: "blocked", blocked_pct: "blocked",
      latency: "latency", documents: "documents", inbox: "in the inbox", up: "up", down: "down", wanted: "wanted", queued: "queued",
      series: "series", movies: "movies", streams: "playing now", songs: "songs" },
    svcNames: { immich: "Immich", adguard: "AdGuard Home", paperless: "Paperless-ngx", "uptime-kuma": "Uptime Kuma", sonarr: "Sonarr", radarr: "Radarr", jellyfin: "Jellyfin" },
    svcTitle: "The app's numbers", svcSetup: "Set up the widget", svcConnect: "Connect it to see the app's numbers here.", svcSave: "Save", svcForget: "Forget",
    svcKey: "API key", svcUser: "User", svcPassword: "Password", svcSlug: "Status page slug", svcUrl: "Address (optional)",
    svcKeyKept: "already set; leave blank to keep it", svcNoUrl: "No address: the app has no published page.",
    svcHelp: { immich: "In Immich: Account → API keys, with the server.statistics permission.", adguard: "The user and password you sign in to AdGuard Home with.",
      paperless: "In Paperless: My profile → API token.", "uptime-kuma": "Create a status page in Uptime Kuma and use the slug of its address.",
      sonarr: "In Sonarr: Settings → General → API Key.", radarr: "In Radarr: Settings → General → API Key.", jellyfin: "In Jellyfin: Dashboard → API keys." },
    svcSecure: "The key stays on the server; the browser only gets the numbers.",
    netTitle: "Network (tailnet)", netModes: { local: "None", tailscale: "Tailscale", headscale: "Headscale" }, accessStep1: "1. Tailnet", accessStep2: "2. Where the apps are",
    accessOpt: { tailnet: "Through the tailnet only", both: "Through the tailnet and the local network", local: "Through the local network only" }, accessLocalOnly: "The only one possible without a tailnet.", accessLocalNeedNone: "Pick “None” in step 1.",
    netDesc: { local: "No tailnet: apps open on the LAN port and tsdproxy is off. The simplest way.",
      tailscale: "The host joins a Tailscale tailnet and tsdproxy gives each app an HTTPS name (a name per app).",
      headscale: "A network of your own, no account at a third party: the project runs the Headscale server, the host and tsdproxy join it. Apps are served over HTTP on the tailnet (Headscale issues no HTTPS certificate)." },
    netState: "Where it stands", netTs: "Tailscale on the host", netHs: "Headscale server", netTsd: "tsdproxy",
    netNotInstalled: "not installed", netNotRunning: "stopped", netRunning: "running", netInstalledOnly: "installed, stopped", netNoKey: "no authkey yet",
    netTailnet: "Network name", netTailnetHint: "the apps get names in it", netServer: "Headscale server address", netServerHint: "an address your devices can reach (the LAN does at home)",
    varsTitle: "Shared folders", varsDesc: "One value for every app that uses the same folder (the media one, for example): written once, the new folder made and those apps restarted. Tick copy to take the old folder's content along.", varsCopy: "copy the old folder's content", varsApply: "Apply and restart the apps", varsUsed: "used by", varsNone: "No installed app uses a shared folder.",
    arrLink: "Link the arr apps", arrLinkDesc: "The installed Sonarr, Radarr, Lidarr, Prowlarr and qBittorrent get to know each other: Prowlarr gets the three as applications, each gets its library folder and qBittorrent as the download client (with the /data/torrents folder). It only adds what is missing; the indexers stay your choice. For qBittorrent, set a password in it first and give the user and password below (it is not stored).", arrLinkUser: "qBittorrent user", arrLinkPass: "qBittorrent password", arrLinkRun: "Link now",
    netInstallTs: "Install Tailscale", netInstallTsHint: "Opens the server console and runs the installer: it shows the commands and asks first (the sudo password is typed there).", netApply: "Apply", netNeed: "What the host still needs (once, with sudo):", netNowTs: "Tailscale will sign in: if a link shows up below, open it.", netDone: "Network applied.",
    netHttps: "Apps that insist on HTTPS do not work with Headscale:",
    pageApps: "My apps",
    sort_installed: "Installed first", sort_notinstalled: "Not installed first", sort_category: "By category", newCustomInstall: "New custom install…", moreLabel: "More options", menuDetails: "View details",
    unavailable: "Unavailable", archNo: (a) => `This app does not publish an image for ${a}.`, installingNow: "Installing…", updatingNow: "Updating…", needsTag: (n) => `needs ${n}`, tagDb: "database",
    fInstalled: "Installed", fNot: "Not installed", filterLabel: "Filter the list", colsGroup: "Apps per row", colsLabel: (n) => `${n} per row`, sort_added: "Recently added",
    instNameHint: (p) => `The name starts with "${p}"; what follows is the instance's name.`, instNameBad: "After the base name use lowercase letters, digits and - (up to 31 characters).",
    onlyHere: "Only on this machine", onlyHereHint: "Publishes the ports on 127.0.0.1 only: the app opens here (and over the tailnet, if any).", usingNow: (m, c) => `In use now: ${m} of memory, ${c}% of CPU.`, suggestLimit: "Suggest a limit (twice that)",
    expBtn: "Export", impBtn: "Import", expFile: "customization", expUnit: "container", expHint: "Saves this sheet's choices in a .json file (without the Required passwords), with the .container and the lines you wrote by hand. .env values you changed go in the file.", impHint: "Fills the sheet from a file exported before; you check it and install.",
    expDone: "Exported. The file may carry .env values you changed: do not share it if they hold passwords.", impBad: "Invalid file: use a .json exported by this sheet.",
    impWrongApp: (x, y) => `This file is from ${x}, not ${y}.`, impOk: (n) => `Imported (${n} container(s)). Check it and install.`, impPartial: (n, l) => `Imported (${n} container(s)), but did not fit: ${l}.`,
    roleApp: "App", roleHelper: "Helper", role_db: "Database", role_cache: "Cache", role_queue: "Queue", role_search: "Search", unitsLabel: "Containers:",
    warnMajor: (r, a, b) => `Changing the version from ${a} to ${b} on a ${r.toLowerCase()} can leave its data unreadable: back it up first.`,
    warnDbPort: (r) => `Publishing a ${r.toLowerCase()}'s port lets anyone on the network try to connect; the app already reaches it inside.`,
    restoreEvery: "Restore all", restoreThis: "Restore this container", requiredOf: (n) => `Asked by ${n}`,
    modeAdds: "What the install mode adds to this unit", modeAddsHint: "It comes from the mode chosen in General, not from this form: the image, the containers it needs and what its image requires. To change it, choose another mode.",
    suffixNote: (x) => `In this mode the image is the "${x}" variant of the version chosen: the panel adds it by itself, so pick the version without ${x}.`,
    tabNews: "What's new", newsAll: "All", newsMine: "Installed", newsRefresh: "Refresh",
    newsChecked: (quando) => `Checked ${quando}`, newsBusy: (n, total) => `Looking up the news… ${n}/${total}`, newsEmpty: "Nothing new yet. Check back in a moment.",
    newsNever: "not yet", newsToday: "today", newsDays: (n) => `${n} d ago`, newsHours: (n) => `${n} h ago`, newsMinutes: (n) => `${n} min ago`, newsHasUpdate: "Update available", newsOpenApp: "Open the app",
    whatsNew: "What's new", relOn: (tag, data) => `Version ${tag}${data ? ` · ${data}` : ""}`, relMore: "Show more", relLess: "Show less", relGithub: "Full notes on GitHub",
    lkLogoTheme: "Logo version", lkLogoAuto: "Automatic (follows the panel theme)", lkLogoLight: "For a light background", lkLogoDark: "For a dark background",
    isoPick: "Choose the ISO on your computer", isoSending: (p) => `Sending… ${p}%`, isoSent: (n, tam) => `Sent: ${n} (${tam}). The install will use it.`, isoFail: "The upload failed",
    installMode: "How to install", installModeHint: "The choice holds for the first install and stays fixed after. Changing it changes the containers on this sheet; what you filled in on the ones that stay is kept.",
    secObrig: "Required", secGeral: "General", secAcesso: "Access", secDados: "Data", secRecursos: "Resources", secAvancado: "Advanced",
    changesCount: (n) => (n === 1 ? "1 change" : `${n} changes`), changedHere: "Changed here:", restoreField: "Put it back", restoreAll: "Restore all", fillRequired: "Fill in what is required.",
    bellLabel: "Notifications", bellEmpty: "All up to date.",
    sortBy: "Sort", sort_name: "Alphabetically", sort_state: "By state", sort_recent: "Last used", sort_cpu: "CPU use", sort_mem: "Memory use", sort_update: "Updates first", scrollLeft: "Scroll left", scrollRight: "Scroll right",
    recent: "Used recently", allApps: "All apps", navCollapse: "Collapse the sidebar", navExpand: "Expand the sidebar",
    portConflict: "A port this app publishes is already in use:", portTaken: (p, proto, unit, dono) => `${p}/${proto} (${unit}) ${dono ? `belongs to ${dono}` : "is listened on by another program"}.`,
    portSuggest: (n) => `The next free one is ${n}.`, portUse: (n) => `Use port ${n}`, portAnyway: "Install anyway",
    tabMetrics: "Metrics", mLive: "live", mPerformance: "Performance", mLoad: "Load", mCores: "Cores", mCached: "Cached", mActivity: "Activity", mActivityHint: "container events, last hour",
    mTopHint: "the busiest containers", mDiskIo: "Disk I/O", mRead: "Read", mWrite: "Write", mBusy: "Busy", mReceived: "received", mStorage: "Storage", mStorageHint: "where the data lives",
    mFree: "free", mEnvironment: "Environment", mTemp: "temperature", mFans: "Fans", mUnavailable: "unavailable", mHardware: "Hardware", mBoard: "Board", mHost: "Host", mName: "Name",
    mSystem: "System", mArch: "Architecture", mStack: "Stack", mRunning: "Running", mStopped: "Stopped", mImages: "Images", mVolumes: "Volumes", mContainers: "Containers",
    mTrialsHint: "apps in trial mode", mNoTrials: "No temporary apps.", mBiggest: "the biggest", mNoUnused: "No image left over.",
    wHost: "This server", wNow: "now", wAgo: (x) => `${x} ago`, wPressure: "System pressure", wPressureHint: "% of the time something waited, in the last 10 s",
    wPr: { cpu: "Processor", memory: "Memory", io: "Disk (I/O)" }, wAvg: "average of", wSwap: "Swap", wUsed: "In use", wNoSwap: "The server uses no swap.", wDiskIo: "Disk: read and write",
    wLink: "Physical network", wUp: "up", wDown: "down", wTop: "Top consumers", wTrials: "Expiring soon", wUnused: "Unused images", wUnusedTotal: (n, tam) => `${n} unused, up to ${tam}`,
    wEvents: "What happened in the last hour", wEventsNone: "Nothing out of the ordinary in the last hour.",
    wEv: { start: "started", stop: "stopped", die: "fell", kill: "was killed", oom: "ran out of memory", unhealthy: "got sick", recovered: "recovered", restart: "restarted" },
    hStat: { cpu: "Processor", mem: "Memory", disk: "Disk", net: "Network" }, ctxStart: "Start", ctxResume: "Resume", ctxPause: "Pause",
    apIconSize: "Icon size", apIconSizes: { small: "Small", medium: "Medium", large: "Large" }, apDepth: "Background", apDepths: { flat: "Flat", soft: "With depth and colour" },
    remove: "Remove", 
    linkName: "Name", linkUrl: "https://…", linkBad: "Use an http:// or https:// address",
    updateAvailable: "Update available",
    getApp: "Install", dumpTitle: "Database backup (dump)", dumpNote: "An SQL file taken while the database runs (pg_dump or mariadb-dump), without stopping the app. It also carries the data to another major version. Kept in backups/dumps in the store's data folder.", dumpNone: "No dump yet.", dumpNow: "Take a dump now", dumpRestore: "Restore", dumpRestoreNow: "Replace the data and restore", dumpType: "Database name", dumpRestoreNote: (b) => `This REPLACES what the ${b} database holds now with the dump. Stop the app first (its other containers have to be stopped). Type the database name to confirm.`, dbCreds: "Credentials", dbUser: "User", dbName: "Database", dbPassword: "Password", dbHost: "Internal host", dbPort: "Internal port", dbUrl: "Internal connection URL", dbNoPassword: "This database has no password: only what is on the app's network reaches it.", dbInternalNote: "These details work for what is on the app's network (its other containers). From outside the server the database is not reached, unless you expose the port.", dbExpose: "Expose the port on 127.0.0.1…", dbExposeTitle: "Expose the port", dbExposeNote: "Opens the Customize sheet with the database port filled in, for this machine only (127.0.0.1). Read it, check the number and save. Do not publish it to the local network by accident: the database has no protection beyond its password.", tabOverview: "Overview", sideApp: "APP", sideContainers: "CONTAINERS", sideEnv: "Environment", scriptsLabel: "App commands:", envAsText: "Edit as text", envAsForm: "Back to the form", envTextHint: "The whole file, as it is: one KEY=value line for each variable, # for a comment. Saving writes the whole text (a .bak copy is kept) and restarts the app. The variables show here unmasked.", volKind: { volume: "VOLUME", folder: "FOLDER", file: "FILE" }, bkCardNone: "No backup yet.", bkCardNow: "Back up now", bkCardAll: "See all", cRun: "Run", cCommand: "Command", cmdEmpty: "the image's own", cmdHint: "What the container runs instead of the image's command (spaces split the arguments; quotes group them). Empty keeps the image's or the unit's.", cInit: "Init process (RunInit)", initHint: "Puts an init in front of the app: it forwards signals and reaps dead processes. Turn it on for apps that ignore SIGTERM and are slow to stop.", cSysctls: "Sysctls", sysctlsHint: "Kernel parameters for this container only (the network ones, net.*, and the IPC ones Podman allows).", lvLabel: "Levels", lvAll: "All levels", stLabel: "Streams", stAll: "All streams", logWrap: "Line wrapping", logSettings: "Log settings", chCpu: "CPU", chMem: "Memory", chNetIn: "Network in", chNetOut: "Network out", regTitle: "Image registries", regDesc: "For a private image (GitHub, GitLab, Docker Hub): log in to the registry with a user and a password or token, and every unit that uses that image can pull it. The password is kept by Podman (`~/.config/containers/auth.json`) and is never shown back.", regNone: "No registry logged in.", regHost: "Registry address", regHostHint: "for example ghcr.io, registry.gitlab.com or docker.io", regUser: "User", regPass: "Password or token", regPassHint: "On GitHub, a token that may read packages.", regLogin: "Log in", regLogout: "Log out", regDone: "Logged in.", cImage: "Image and name", consoleShell: "Shell", consoleShellAuto: "Automatic", consoleFull: "Full screen", consoleFullExit: "Exit full screen", contTitle: "What will be installed", contContainers: (n) => `Containers (${n})`, contMain: "main", contOptOn: "optional · on by default", contOptOff: "optional · off by default", contBuilt: "built here", contSettings: "At install", contDefault: "default", contManual: "you provide it", contGenerated: (n) => `${n} ${n === 1 ? "secret is" : "secrets are"} generated and kept by Podman`, contVarDefault: "default", factTags: "Topics", tagSearch: "See the apps on this topic", factCategory: "Category", factAuthor: "Developer", cancelling: "Cancelling…", installCancelled: "Install cancelled", installCustom: "Custom install…", installMore: "Custom install", lbPrev: "Previous", lbNext: "Next", lbClose: "Close", lkSite: "Website", lkRepoGh: "GitHub repository", lkRepo: "Repository", lkDocs: "Documentation", lkDemo: "Demo", lkVideo: "Video", factSize: "Size", factLicense: "License", factArch: "Architecture", factVersion: "Version", factUpdated: "Updated", factRequires: "Requires", factAccess: "Access", accessTailnetHttps: "Tailnet (needs HTTPS)", installing: (n) => `Installing ${n}`, inBackground: "Continue in the background", installNow: "Install now", advanced: "Advanced", rolledBack: "rolled back to the previous version", techDetails: "Technical details", logTitle: "What was done", closeLabel: "Close",
    httpsNeeded: "needs HTTPS",
    httpsWarn: "This app needs HTTPS: over the local network (HTTP) the vault and the service worker fail without saying why. Use tailnet access.",
    podmanOld: (need, host) => `This app needs Podman ${need}+; the host has ${host}. Update Podman before installing.`,
    hostCpu: "load", hostMem: "RAM", hostUp: "up",
    trialLabel: "Try it", trialKeep: "Keep", trialBadge: "trial",
    trialNone: "install for good", trialReboot: "until the server reboots",
    trialPurge: "also delete the data at the end",
    trialHint: "Removes itself at the end, by a systemd timer. Only the service asked for, not what it pulled in.",
    trialEnds: (q, purge) => `Trial: ${q}. The data ${purge ? "will be deleted" : "stays"} at the end.`,
    trialIn: (s) => `ends in ${s}`, trialAtReboot: "ends at the next reboot",
    trialUnits: { h: "h", d: "days" },
    tabSummary: "Summary", tabConfig: "Configure", removeHint: "Remove the app and, if you want, its data",
    cfgEnvHint: "The app's variables and options", cfgLoginHint: "Username and password to sign in", cfgCustomHint: "Ports, volumes and the .container", cfgExportHint: "Saves this app's customization in a file, for another machine or another instance", cfgInstanceHint: "Another copy of the app, with its own data",
    customize: "Customize", customizedBadge: "customized", cPorts: "Ports", cVolumes: "Volumes",
    cEnv: "Environment variables", restartOpt: { always: "Always", "on-failure": "Only on failure", "on-abnormal": "Only on an abnormal exit", "on-abort": "Only if interrupted", "on-success": "Only on a clean exit", no: "Never" },
    typeValue: "Click to type a value (e.g. 1536m, 3g, 2.5)", cDevices: "Devices", cGroups: "Container groups", groupName: "keep-groups, render, 105…", gpuRuntime: (r) => `This server runs containers with ${r}, and only crun honours "keep-groups": a non-root app gets "permission denied" on the device even with your user in the groups. Install crun (sudo zypper install crun) and set runtime = "crun" under [engine] in a file of ~/.config/containers/containers.conf.d/ (the SUSE drop-in pins runc and wins over containers.conf), or run the app as root.`, addGpu: "+ Use the video card (GPU)", devicesHint: "A host device the app has to see: a video card, a USB adapter. The path is the same inside the container.", groupsHint: "For a device to work without root, the container needs your user's groups: write keep-groups. A group name or number works too.", cCaps: "Extra container permissions",
    cRestart: "Restart policy", add: "Add", fromUnit: "(from the unit)", removeRow: "Remove",
    ipOpt: "IP (optional)", hostPort: "Host port", contPort: "Container port",
    hostPath: "Host folder", contPath: "Path in the container", labelZ: "private label (Z)",
    labelz: "shared (z)", labelNone: "no label", readOnly: "read-only", envKey: "NAME",
    envValue: "value", devPath: "/dev/…", previewBtn: "See what will be written", previewHide: "Hide what will be written", saveApply: "Save and apply", saveOnly: "Save", saveOnlyHint: "Writes the changes without restarting: the container keeps running as it is until you apply.", pendingBadge: "unapplied changes", pendingNote: "There are saved changes not applied yet: the container keeps running as it was.", pendingApply: "Apply now", pendingDiscard: "Discard", cfgPendingHint: "Saved changes the container does not use yet",
    revertBtn: "Revert to default", fileToWrite: "File that will be written", generated: "Command Quadlet generates",
    nothingChanged: "Nothing different from the repository's unit.", filePath: "File",
    custIntro: "Changes this installation without touching the repository's unit: the change lives in a file " +
      "beside it, survives Update and goes away on Revert. There is no privilege switch (for that, edit the unit by hand).",
    portsHint: "Publishing a port opens the app on the local network, whatever the access rule says.",
    volumesHint: (r) => `Allowed folders: ${r.join(", ")}. To allow another, write its path in ~/.config/quadlet-homelab/store-roots.`,
    custEnvHint: "Variables of the .env file are under Configure; extras go here.",
    custEnvFilled: "The variables of the .env that will be created come filled in. A global variable (like ${TZ}) becomes the value from Settings at install; write another value to give this app one of its own. What you add below goes straight into the container.", envFromFile: "Comes from the .env file", envVar: "global variable", envVarHint: "A global variable: its value comes from Settings (the time zone). Write another value to give this app one of its own.",
    capsHint: "By default the container starts with no special system permission. Each box gives one back, for this app only. You rarely need to touch it: tick one only if the app's log complains about a denied operation. For one that is not on the list, edit the unit by hand.",
    capInfo: { CHOWN: "change file owners", DAC_OVERRIDE: "ignore file permissions", FOWNER: "act as the files' owner", FSETID: "keep setuid/setgid bits",
      KILL: "send signals to another user's processes", NET_BIND_SERVICE: "listen on ports below 1024", NET_RAW: "raw sockets (ping and network tools)",
      SETFCAP: "set permissions on files", SETGID: "change the process's group", SETPCAP: "change process permissions", SETUID: "change the process's user",
      SYS_CHROOT: "use chroot", SYS_NICE: "change process priority", MKNOD: "create device files", AUDIT_WRITE: "write to the audit log" },
    limitsOff: "Your user's systemd does not delegate the memory and cpu controllers, and with a limit the container " +
      "does not start. Turning that on is a root change (Delegate= in user@.service): see docs/tools.md.",
    cLimits: "Limits", limMemory: "Memory limit", limCpus: "CPUs", limMemoryHint: "e.g. 512m, 2g",
    limCpusHint: "e.g. 1.5 (a core and a half)", limitsHint: "Takes effect the next time the container starts. Empty means no limit.",
    baseChanged: "The repository's unit changed since you customized it. The customization resets lists and may " +
      "hide what is new: review it and save again.",
    none: "No app found.", installed: "installed", running: "running",
    attention: "attention", changed: "repo changed", install: "Install", update: "Update",
    remove: "Remove", logs: "Logs", open: "Open", confirm: "Confirm", cancel: "Cancel",
    plan: "Plan (nothing done yet)", working: "Running…", done: "Done.",
    failed: "Finished with an error", unit: "Unit", service: "systemd", container: "Container",
    repo: "Repo", start: "Start", stop: "Stop", restart: "Restart",
    secretHint: "Empty = skip and create it by hand later (see the README).",
    exists: "already exists — empty keeps it",
    removeNote: "Removes the units and stops the service. Volumes, secrets and .env stay. The tailnet node is not deregistered: do that in the Tailscale admin.",
    busy: "Another job is running. Wait for it to finish.",
    synced: "in sync", duplicated: "duplicated",
    installedTag: "Installed", upstream: "Upstream", newVersion: "new version",
    gone: "image gone", checking: "checking upstream…", checked: "upstream checked",
    recheck: "Check now", upToDate: "up to date", pending: "released, image not out yet",
    login: "Login", user: "User", password: "Password", show: "Show", hide: "Hide",
    copy: "Copy", copied: "Copied", noLogin: "No credential to show (the secret does not exist yet).",
    backups: "Backups", backupNow: "Back up now", download: "Download", restoreAction: "Restore",
    upload: "Upload backup", noBackups: "No backups yet.", backupDir: "Folder",
    backupNote: "The backup stops the service, packs the data and starts it again.",
    restoreNote: "Restoring OVERWRITES the current data with the archive's, with no way back.",
    typeToConfirm: "Type the service name to confirm:",
    notesFrom: "Releases since the installed one", noNotes: "No new release to read.",
    onGithub: "see on GitHub",
    upgradeTo: (v) => `Update to ${v}`,
    nothingToDo: "Nothing to do: what is installed already matches what the repository pins.",
    installWith: (deps) => `Install (with ${deps})`,
    requiresNote: (deps) => `This app needs ${deps}, which is not installed yet. ` +
      `The install puts it in first, in the right order.`,
    access: "Access", followRule: (m) => `Follow the rule (${m})`,
    jobVerbs: { install: "Installing", update: "Updating", upgrade: "Updating", remove: "Removing", backup: "Backing up", restore: "Restoring", access: "Applying the access of", start: "Starting", stop: "Stopping", restart: "Restarting", "force-stop": "Force-stopping", "force-restart": "Force-restarting", "update-all": "Updating everything", settings: "Applying the access rule", tz: "Applying the time zone", network: "Applying the network", migrate: "Migrating", "trial-keep": "Keeping", customize: "Applying the customization of", "custom-unit": "Saving the .container of", "custom-dropin": "Saving the own lines of", dump: "Taking the dump of the database of", "dump-restore": "Restoring the database of", secret: "Replacing the secret of" },
    modes: { local: "Local network", tailnet: "Tailnet", both: "Local network and tailnet" },
    configure: "Configure", envSave: "Save and restart", envHint: "Tick to turn an option on; unticking comments it out.",
    envNote: "Saving restarts the service (if it is running). The previous file stays as .bak.",
    noEnv: "This service has no settings file to edit.", active: "on",
    disk: "Disk", cpu: "CPU", mem: "Memory", runsOn: "Runs on", counting: "counting…",
    noArm: (host, units) => `No image for ${host}: ${units}. It will not run on this server.`,
    history: "History", noHistory: "No action recorded yet.", when: "When", what: "Action", result: "Result",
    took: "Took", from: "from", output: "Output",
    act: { pause: "Pause", resume: "Resume", install: "Install", update: "Update", upgrade: "Update version", remove: "Remove", backup: "Backup",
           restore: "Restore", access: "Access", env: "Settings", start: "Start", stop: "Stop", restart: "Restart",
           customize: "Customize", revert: "Revert", prune: "Clean up", "custom-unit": "own .container", "custom-dropin": "own lines", dump: "Database dump", "dump-restore": "Database restore", migrate: "Migration", "force-stop": "Force stop", "force-restart": "Force restart", "image-rm": "Image deleted", tz: "Time zone", secret: "Secret replaced" },
    link: { project: "Website", repo: "Project", docs: "Documentation", issues: "Issues", releases: "Releases", image: "Image", recipe: "Recipe in this repository" },
    shots: "Screenshots",
    lang: "Português",
  },
};

const S = {
  lang: localStorage.getItem("qh-lang") || (navigator.language.startsWith("pt") ? "pt" : "en"),
  backupFirst: localStorage.getItem("qh-backup-first") === "1",   // the box next to Update, remembered
  rule: "tailnet",          // the host's access rule (qh --set-access)
  apps: [], group: null, filter: null, search: "", current: null, preCustom: {}, preLook: {}, preUnit: {}, preUnitAck: {}, preDrop: {}, preDropAck: {}, portaOk: {}, mh: {},
  order: ["name", "state", "recent", "cpu", "mem", "update"].includes(localStorage.getItem("qh-order")) ? localStorage.getItem("qh-order") : "name",
  recent: (() => { try { const r = JSON.parse(localStorage.getItem("qh-recent") || "[]"); return Array.isArray(r) ? r.slice(0, 8) : []; } catch (e) { return []; } })(),
  storeOrder: ["name", "installed", "notinstalled", "category", "added", "update"].includes(localStorage.getItem("qh-store-order")) ? localStorage.getItem("qh-store-order") : "name",
  storeFilter: "all",       // the store: all, installed, notinstalled
  storeCols: [1, 2, 3].includes(Number(localStorage.getItem("qh-store-cols"))) ? Number(localStorage.getItem("qh-store-cols")) : 2,
  respostas: {},            // the install questions answered in the custom sheet, per app ({app: {"unit|key": value}})
  opcoes: {},               // the install choices made in the custom sheet, per app ({app: {option: value}})
  cat: null,                // the category chosen in the title of My apps (null = all)    // how My apps is sorted
  view: null,               // "apps" (what is installed) or "store" (the catalog); kept in the URL hash
  stats: {},                // unit -> {cpu, mem}, from /api/stats
  upd: {}, checked: null,   // unit -> qh-updates --host row; when it was asked
};
const t = (k) => T[S.lang][k];
const $ = (id) => document.getElementById(id);

// Stale while revalidate: the last answers are kept in the browser and painted at once on a reload, then asked again. Nothing is
// repainted when the new answer says the same as the old one, so the page does not blink (the catalog alone takes over a second).
const CACHE_PREFIX = "qh-c:", cacheTexto = {};
function cacheLer(k) {
  try { const v = localStorage.getItem(CACHE_PREFIX + k); if (v) { cacheTexto[k] = v; return JSON.parse(v); } } catch (e) { /* no cache */ }
  return null;
}
function cacheGuardar(k, v, texto) {
  try {
    const txt = texto || JSON.stringify(v);
    if (cacheTexto[k] === txt) return;
    cacheTexto[k] = txt;
    localStorage.setItem(CACHE_PREFIX + k, txt);
  } catch (e) { /* a full or blocked storage only costs the head start */ }
}

// h("div", {class: "x"}, "text", child) — strings become text nodes, never HTML.
function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) {
    if (kid === null || kid === undefined || kid === false) continue;
    el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
  }
  return el;
}

// -- Markdown, for release notes ---------------------------------------------
// Headings, lists, quotes, code and links, built as DOM nodes — never as HTML:
// the notes are someone else's text. Raw HTML in them (badges, store buttons)
// is stripped to its text, and images are dropped.

function mdInline(text) {
  const out = [];
  const re = /(`[^`]+`)|\[((?:[^\[\]]|\[[^\]]*\])+)\]\((https?:\/\/[^)\s]+)[^)]*\)|\*\*([^*]+)\*\*|__([^_]+)__|(https?:\/\/[^\s<>)\]]+)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(text.slice(last, m.index));
    const link = (href, label) => h("a", { href, target: "_blank", rel: "noopener noreferrer" }, label);
    if (m[1]) out.push(h("code", {}, m[1].slice(1, -1)));
    else if (m[2]) out.push(link(m[3], m[2]));
    else if (m[4] || m[5]) out.push(h("strong", {}, m[4] || m[5]));
    else if (m[6]) out.push(link(m[6], m[6]));
    last = re.lastIndex;
  }
  if (last < text.length) out.push(text.slice(last));
  return out;
}

function md(src) {
  const text = (src || "").replace(/\r/g, "")
    .replace(/<!--[\s\S]*?-->/g, "")
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<\/?(p|div|h[1-6]|ul|ol|li|details|summary|table|tr|td|th|picture)\b[^>]*>/gi, "\n")
    .replace(/<[^>]+>/g, "")
    .replace(/!\[[^\]]*\]\([^)]*\)/g, "")
    .replace(/\[\s*\]\([^)]*\)/g, "")
    .replace(/&nbsp;/g, " ").replace(/&lt;/g, "<").replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, "&");
  const nodes = [];
  let para = [], list = null, code = null;
  const flushPara = () => { if (para.length) nodes.push(h("p", {}, mdInline(para.join(" ")))); para = []; };
  const flushList = () => { if (list) nodes.push(list); list = null; };
  const flush = () => { flushPara(); flushList(); };
  for (const line of text.split("\n")) {
    if (code) {
      if (/^\s*```/.test(line)) { nodes.push(h("pre", { class: "code" }, code.join("\n"))); code = null; }
      else code.push(line);
      continue;
    }
    let m;
    if (/^\s*```/.test(line)) { flush(); code = []; }
    else if (!line.trim()) flush();
    else if ((m = line.match(/^\s{0,3}(#{1,6})\s+(.*?)[\s#]*$/))) {
      flush();
      nodes.push(h("p", { class: `md-h md-h${m[1].length}` }, mdInline(m[2])));
    } else if (/^\s{0,3}([-*_])(\s*\1){2,}\s*$/.test(line)) { flush(); nodes.push(h("hr")); }
    else if ((m = line.match(/^(\s*)([-*+]|\d+[.)])\s+(.*)$/))) {
      flushPara();
      if (!list) list = h("ul", {});
      const nivel = Math.min(3, Math.floor(m[1].replace(/\t/g, "  ").length / 2));
      list.append(h("li", { class: `md-l${nivel}` }, mdInline(m[3])));
    } else if ((m = line.match(/^\s*>\s?(.*)$/))) { flush(); nodes.push(h("blockquote", {}, mdInline(m[1]))); }
    else if (list && /^\s+\S/.test(line)) list.lastChild.append(" ", ...mdInline(line.trim()));
    else { flushList(); para.push(line.trim()); }
  }
  if (code) nodes.push(h("pre", { class: "code" }, code.join("\n")));
  flush();
  return nodes;
}

// The README descriptions carry markdown links; the text is what reads well here.
const plain = (s) => (s || "").replace(/\[([^\]]+)\]\([^)]*\)/g, "$1").replace(/`/g, "");

// replaceChildren turns a null or false argument into the words "null" and "false"
// (h() skips them): every fill of a container goes through here.
const fill = (el, ...kids) => el.replaceChildren(...kids.filter((k) => k !== null && k !== undefined && k !== false));

async function api(path, body) {
  const opts = body === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-QH-Store": "1" },
    body: JSON.stringify({ ...body, lang: S.lang }),
  };
  const r = await fetch(path, opts);
  if (r.status === 401) { location.href = "/login"; throw new Error("login"); }
  const data = await r.json();
  if (!r.ok) throw Object.assign(new Error(data.error || r.status), { status: r.status });
  if (data && data.job && typeof pollJobs === "function") setTimeout(() => pollJobs(true), 200);       // a job began: the badge, without waiting for the next poll
  return data;
}

// -- state of an app --------------------------------------------------------

// The tag of an image reference; a digest-only reference has none to show.
function tagOf(image) {
  if (!image) return "";
  const s = image.split("@")[0];
  const i = s.lastIndexOf(":");
  if (i > s.lastIndexOf("/")) return s.slice(i + 1);
  return image.includes("@") ? "digest" : "latest";
}

function mainUnit(app) {
  const inst = app.units.filter((u) => u.installed);
  return inst.find((u) => u.unit === app.main_unit) || inst[0];
}

// Order is priority: a broken service matters more than a new release.
// What systemd knows about a unit that is not simply running: restarts, exit code, last failure.
function failText(u) {
  const f = u.failure;
  const quando = f.last ? new Date(f.last * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en") : null;
  return [`${u.unit}:`, f.state === "failed" ? t("failFailed") : f.sub === "auto-restart" ? t("failLoop") : t("failRestarted"),
    f.restarts ? `${f.restarts}×` : null, `${t("failExit")} ${f.exit}`, f.result !== "success" ? `(${f.result})` : null,
    quando ? `· ${t("failLast")} ${quando}` : null].filter(Boolean).join(" ");
}

function failBadge(inst) {
  const com = inst.filter((u) => u.failure && !u.stopped);
  if (!com.length) return null;
  const laco = com.find((u) => u.failure.sub === "auto-restart");
  const caiu = com.find((u) => u.failure.state === "failed");
  const mais = Math.max(...com.map((u) => u.failure.restarts));
  const titulo = com.map(failText).join("\n");
  if (laco) return ["bad", t("loopBadge")(laco.failure.restarts), titulo];
  if (caiu) return ["bad", t("failedBadge")(caiu.failure.exit), titulo];
  return mais ? ["warn", t("restartedBadge")(mais), titulo] : null;
}

function health(app) {
  const inst = app.units.filter((u) => u.installed);
  if (!inst.length) return null;
  // Stopped on purpose (masked): not an alarm, and it will stay so after a reboot.
  if (inst.every((u) => u.stopped)) return ["plain", t("stoppedBadge")];
  const falha = failBadge(inst);
  if (falha && falha[0] === "bad") return falha;
  if (inst.some((u) => u.service !== "active" || ["unhealthy", "down"].includes(u.container)))
    return ["bad", t("attention")];
  const rows = inst.map((u) => S.upd[u.unit]).filter(Boolean);
  if (rows.some((r) => r.bucket === "GONE")) return ["bad", t("gone")];
  if (inst.some((u) => u.container === "paused")) return ["warn", t("pausedBadge")];
  if (app.deprecated) return ["warn", t("deprecatedBadge")];
  if (app.trial) return ["warn", t("trialBadge")];
  if (falha) return falha;
  const venc = app.secret_alerts || [];
  if (venc.some((x) => x.refused)) return ["bad", t("secretBadgeBad")];
  if (venc.length) return ["warn", t("secretBadge")];
  const atras = rows.find((r) => r.bucket === "BEHIND");
  if (atras) return ["warn", `${t("newVersion")} ${atras.there}`];
  if (inst.some((u) => u.drift)) return ["warn", t("changed")];
  return ["ok", t("running")];
}

// The upstream cell: what upstream released, coloured by whether it asks anything.
function upstreamCell(u) {
  const r = S.upd[u.unit];
  if (!r) return ["", S.checked ? "—" : "…"];
  if (r.bucket === "BEHIND") return ["warn", r.there];
  if (r.bucket === "GONE") return ["bad", t("gone")];
  if (r.bucket === "up to date") return ["ok", t("upToDate")];
  if (r.bucket === "PENDING") return ["warn", `${r.there} (${t("pending")})`];
  return ["", r.status];
}

// Marked in app.json (deprecated): why a service is discontinued, in the page's language.
// "ends in 5 h 20 min" / "ends at the next reboot", from the record the catalog carries.
function trialWhen(tr) {
  if (tr.expires === null || tr.expires === undefined) return t("trialAtReboot");
  const min = Math.max(1, Math.round((tr.expires - Date.now() / 1000) / 60));
  const q = min < 60 ? `${min} min` : min < 2880 ? `${Math.floor(min / 60)} h ${String(min % 60).padStart(2, "0")} min`
    : `${Math.round(min / 1440)} ${t("trialUnits").d}`;
  return t("trialIn")(q);
}
const depReason = (a) => (a.deprecated ? a.deprecated[S.lang] || a.deprecated.en : null);

const groupOf = (app) => (app.group ? app.group[S.lang] : t("other"));
// The Store is the catalog of the repository, untouched: an instance (another copy of an app, made by the person) lives in My apps only.
const daLoja = () => S.apps.filter((a) => !a.instance_of);

// -- grid -------------------------------------------------------------------

function renderChrome() {
  document.documentElement.lang = S.lang === "pt" ? "pt-BR" : "en";
  $("search").placeholder = t("search");
  $("search").setAttribute("aria-label", t("search"));
  // Icon buttons: the glyph is drawn in CSS; the words are the accessible name and the tooltip.
  $("lang").textContent = t("lang");
  for (const [id, key] of [["recheck", "recheck"]]) {
    $(id).textContent = "";
    $(id).title = t(key);
    $(id).setAttribute("aria-label", t(key));
  }
  for (const [id, key] of [["backups-btn", "backupsNav"], ["files-btn", "files"], ["settings-btn", "settings"]]) {
    fill($(id), h("span", { class: "nl" }, t(key)));
    $(id).title = t(key);
  }
  renderHead();
  const fechada = document.body.dataset.nav === "collapsed";
  $("nav-toggle").textContent = fechada ? "⇥" : "⇤";
  $("nav-toggle").title = $("nav-toggle").getAttribute && fechada ? t("navExpand") : t("navCollapse");
  $("nav-toggle").setAttribute("aria-label", fechada ? t("navExpand") : t("navCollapse"));
  $("p-close").setAttribute("aria-label", t("closeLabel"));
  $("p-tech-title").textContent = t("techDetails");
  $("p-log-title").textContent = t("logTitle");
  renderTabs();
}

// The page title and the tabs: cheap, so the grid may call it at every refresh.
function renderHead() {
  $("page-title").textContent = S.view === "store" ? t("tabStore") : S.view === "news" ? t("tabNews") : S.view === "metrics" ? t("tabMetrics") : S.view === "logs" ? t("tabLogs") : S.view === "storage" ? t("tabStorage") : S.view === "files" ? t("files") : S.view === "backups" ? t("backupsNav") : S.view === "settings" ? t("settings") : t("pageApps");
  $("search-box").hidden = ["metrics", "logs", "storage", "files", "backups", "settings", "news"].includes(S.view);
  renderTabs();
  renderBell();
}

const installed = () => S.apps.filter((a) => a.installed);

// Two screens, as CasaOS has them: what is installed (a launcher) and the catalog
// (somewhere to find and install). The choice lives in the URL hash, so a reload
// or a bookmark lands on the same one.
function renderTabs() {
  const aba = (id, key, view, n) => {
    fill($(id), h("span", { class: "nl" }, t(key)), h("span", { class: "count" }, String(n)));
    $(id).title = t(key);
    $(id).setAttribute("aria-selected", String(S.view === view));
  };
  aba("tab-apps", "tabApps", "apps", installed().length);
  aba("tab-store", "tabStore", "store", daLoja().length);
  fill($("tab-news"), h("span", { class: "nl" }, t("tabNews")));
  $("tab-news").title = t("tabNews");
  $("tab-news").setAttribute("aria-selected", String(S.view === "news"));
  fill($("tab-metrics"), h("span", { class: "nl" }, t("tabMetrics")));
  $("tab-metrics").title = t("tabMetrics");
  $("tab-metrics").setAttribute("aria-selected", String(S.view === "metrics"));
  fill($("tab-logs"), h("span", { class: "nl" }, t("tabLogs")));
  $("tab-logs").title = t("tabLogs");
  $("tab-logs").setAttribute("aria-selected", String(S.view === "logs"));
  fill($("tab-storage"), h("span", { class: "nl" }, t("tabStorage")));
  $("tab-storage").title = t("tabStorage");
  $("tab-storage").setAttribute("aria-selected", String(S.view === "storage"));
  $("files-btn").setAttribute("aria-selected", String(S.view === "files"));
  $("backups-btn").setAttribute("aria-selected", String(S.view === "backups"));
  $("settings-btn").setAttribute("aria-selected", String(S.view === "settings"));
}

function setView(view) {
  S.view = view;
  S.group = null;
  S.filter = null;
  if (typeof history !== "undefined" && history.replaceState) history.replaceState(null, "", `#${view}`);
  renderTabs();
  renderGroups();
  renderGrid();
  if (view !== "logs") closeLogs();
  if (view === "storage") { if (!S.st.images) S.st.loaded = false; S.st.painted = false; renderStorage(); loadStorage(); }
  if (view === "metrics") { pollPerf(); pollWidgets(); }
  if (view === "news") loadNews();
}

// What needs a look among the installed: something newer to take (a release upstream, or the
// repository changed since the install), and anything the badge calls a problem.
const hasUpdate = (a) => behind(a).length > 0 || a.units.some((u) => u.installed && u.drift);
const hasProblem = (a) => { const st = health(a); return !!st && st[0] === "bad"; };
const FILTERS = { updates: hasUpdate, problems: hasProblem };

// Meus apps has no chips or summary line any more: updates and problems live in the bell (renderBell).
function renderFilters() {
  $("groups").hidden = true;
  $("summary").hidden = true;
}

// The bell in the corner: what needs a look (updates, problems) and the update-all button.
function renderBell() {
  const mine = installed(), subir = mine.filter(hasUpdate), mal = mine.filter(hasProblem), n = subir.length + mal.length;
  const rodando = mine.filter((a) => runState(a) === "running").length, pausados = mine.filter((a) => runState(a) === "paused").length;
  const bell = $("bell");
  fill(bell, n ? h("span", { class: "bell-n" }, String(n)) : null);
  bell.title = t("bellLabel"); bell.setAttribute("aria-label", n ? `${t("bellLabel")} (${n})` : t("bellLabel"));
  const lista = (titulo, apps) => apps.length ? h("div", { class: "notif-sec" }, h("h4", {}, titulo, h("span", { class: "count" }, String(apps.length))),
    ...apps.map((a) => h("button", { type: "button", class: "notif-it", onclick: () => { fecharBell(); openPanel(a.id); } }, iconPlate(a, "xs"), h("span", {}, a.name)))) : null;
  fill($("notif"), h("h3", {}, t("bellLabel")),
    n ? null : h("p", { class: "muted" }, t("bellEmpty")),
    lista(t("filterUpdates"), subir),
    subir.length ? h("button", { type: "button", id: "update-all", class: "ghost",
      onclick: (ev) => {
        const b = ev.target;
        if (!b.dataset.sure) { b.dataset.sure = "1"; b.textContent = t("updateAllSure"); return; }
        fecharBell();
        jobWindow(t("updatingAll"), () => api("/api/update-all", {}));
      } }, t("updateAll")(subir.length)) : null,
    lista(t("filterProblems"), mal),
    mine.length ? h("p", { class: "muted notif-foot" }, t("summaryLine")(rodando, mine.length - rodando - pausados, pausados)) : null);
}
function fecharBell() { $("notif").hidden = true; $("bell").setAttribute("aria-expanded", "false"); }
$("bell").addEventListener("click", (ev) => {
  ev.stopPropagation();
  const abrir = $("notif").hidden;
  $("notif").hidden = !abrir; $("bell").setAttribute("aria-expanded", String(abrir));
});
document.addEventListener("click", (ev) => { if (!$("notif").hidden && !(ev.target.closest && ev.target.closest("#notif"))) fecharBell(); });
document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") fecharBell(); });

function renderGroups() {
  if (S.view === "apps") return renderFilters();
  $("summary").hidden = true;
  $("groups").hidden = S.view !== "store";
  const loja = daLoja();
  const groups = [...new Set(loja.map(groupOf))].sort((a, b) => a.localeCompare(b, S.lang));
  const chip = (g, label, n) => h("button", {
    type: "button", "aria-pressed": String(S.group === g),
    onclick: () => { S.group = g; renderGroups(); renderGrid(); },
  }, label, " ", h("span", { class: "count" }, String(n)));
  $("groups").classList.add("rail");            // a column beside the grid on a wide screen, the row of chips on a narrow one
  fill($("groups"),
    h("div", { class: "rail-h" }, h("small", {}, t("categories")), h("b", {}, t("tabStore"))),
    chip(null, t("allApps"), loja.length), ...groups.map((g) => chip(g, g, loja.filter((a) => groupOf(a) === g).length)));
}

// Search: lower case, no accents, hyphens as spaces ("midia" finds Mídia, "home assistant" finds home-assistant); every word has to be somewhere in
// the name, id, description (both languages), category or developer.
const norm = (s) => String(s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[-_.]+/g, " ");
const palheiro = (a) => (a._busca ||= norm(`${a.name} ${a.id} ${a.description.en} ${a.description.pt} ${(a.group && (a.group.en + " " + a.group.pt)) || ""} ${(a.tags || []).map((x) => x.en + " " + x.pt).join(" ")} ${a.author || ""}`));
const matches = (a, q) => {
  if (!q) return true;
  const alvo = palheiro(a);
  return norm(q).split(/\s+/).filter(Boolean).every((p) => alvo.includes(p));
};
// What the name says about the search: starts with it (0), has it (1), only the rest does (2): the apps named for it come first.
const nomeBate = (a, q) => { const n = norm(a.name), p = norm(q).trim(); return !p ? 0 : n.startsWith(p) ? 0 : n.includes(p) ? 1 : 2; };

// The page of an installed app, when there is exactly one to open: the tile goes
// straight to it. A stack with a dozen web UIs has no single answer, and the tile
// opens its panel instead.
// The mode an app is reached in: its own exception to the rule, else the rule (local, tailnet, or both).
const acessoDe = (a) => (a.access && (a.access.exception || a.access.mode)) || S.rule || "tailnet";

// The address of one web interface by the mode: the tailnet's, the local one, or (both) the tailnet's first. Never the network the mode excludes.
const urlDaRegra = (a, w) => { const m = acessoDe(a); return m === "local" ? w.local : m === "tailnet" ? w.tailnet : (w.tailnet || w.local); };

// The Web UI the person set, one address for each network: {tailnet: {scheme, host, port, path}, local: {…}}. The first version kept a
// single address, which is read as the main network's.
function webuiDe(a) {
  const w = (a.look || {}).webui || {};
  if (w.tailnet || w.local) return w;
  return w.scheme || w.host || w.port || w.path ? { [acessoDe(a) === "local" ? "local" : "tailnet"]: w } : {};
}

// An address with the parts the person set laid over it; each part left empty stays what it was.
function aplicaPartes(base, p) {
  if (!p || !base) return base;
  try {
    const u = new URL(base);
    if (p.scheme) u.protocol = `${p.scheme}:`;
    if (p.host) u.hostname = p.host;
    if (p.port) u.port = String(p.port);
    if (p.path) u.pathname = p.path;
    return u.toString();
  } catch (e) { return base; }
}

// The addresses Open can go to, by the mode: only the tailnet's, only the local one, or both, each with its own Web UI laid over it.
// The other network is not a way in: with the tailnet only, the LAN port is closed, and with the local network only, the tailnet name
// is not served. An app with several web interfaces has none here (its units list their own links).
function enderecosAbrir(a) {
  const instaladas = new Set(a.units.filter((u) => u.installed).map((u) => u.unit));
  const webs = a.web.filter((w) => instaladas.has(w.unit));
  if (webs.length !== 1) return [];
  const w = webs[0], modo = acessoDe(a), mia = webuiDe(a), saida = [];
  if (modo !== "local" && w.tailnet) saida.push([t("lkOpenTailnet"), aplicaPartes(w.tailnet, mia.tailnet)]);
  if (modo !== "tailnet" && w.local) saida.push([t("lkOpenLocal"), aplicaPartes(w.local, mia.local)]);
  return saida;
}

const openUrl = (a) => (enderecosAbrir(a)[0] || [])[1] || null;

// With both networks on, Open has two ways to go.
const opcoesAbrir = (a) => { const e = enderecosAbrir(a); return e.length > 1 ? e : []; };

// Where an installed app is: running, paused (frozen, still "active" to systemd), or stopped.
function runState(a) {
  const inst = a.units.filter((u) => u.installed);
  if (inst.some((u) => u.container === "paused")) return "paused";
  return inst.some((u) => u.service === "active") ? "running" : "stopped";
}

// ▶ ⏸ ■ for a whole app. Each is enabled only where it does something.
function controls(a) {
  const st = runState(a);
  const u = mainUnit(a);
  // An icon with the name as a tooltip (and as the accessible name): the bar is the actions of the app in one row.
  const icone1 = (nome, titulo, ligado, acao, classe = "") => h("button", {
    type: "button", class: `ctl ico ${classe}`.trim(), "data-tip": titulo, "aria-label": `${titulo} ${a.name}`, disabled: !ligado, onclick: acao }, icone(nome));
  return h("div", { class: "controls" },
    icone1("play", t("play"), st !== "running", () => control(a, "play")),
    icone1("pause", t("pause"), st === "running", () => control(a, "pause")),
    icone1("stop", t("stopApp"), st !== "stopped", () => control(a, "stop")),
    icone1("restart", t("restart"), st === "running", () => restartApp(a)),
    u ? icone1("logs", t("tabLogsOnly"), true, () => emSecao(() => showLogs(u.unit))) : null,
    u ? icone1("terminal", t("console"), st === "running", () => emSecao(() => showConsole(u.unit))) : null,
    a.notes ? icone1("note", t("notes"), true, () => { const d = $("p-notes"); d.open = true; d.scrollIntoView({ block: "center", behavior: "smooth" }); }) : null,
    icone1("gear", t("customize"), true, () => showCustom(a)),
    icone1("trash", t("remove"), true, () => plan("remove"), "danger"));
}

// Restart the app's main unit in the background, like control(): only a failure is worth a word.
async function restartApp(a) {
  const u = mainUnit(a);
  if (!u) return;
  try {
    const { job } = await api("/api/unit", { unit: u.unit, verb: "restart" });
    let st;
    do {
      await new Promise((r2) => setTimeout(r2, 600));
      st = await api(`/api/job/${job}?from=0`);
    } while (st.rc === null);
    if (st.rc !== 0) toast(`${t("ctlFailed")} ${a.name} — ${(st.output || "").trim().split("\n").pop()}`);
  } catch (e) { toast(e.status === 409 ? t("busy") : `${t("ctlFailed")} ${e.message}`); }
  await load();
}

// An icon of the one set (22.4): a mask in the text colour, hidden from a screen reader (the button or the text beside it names it).
const icone = (nome) => h("span", { class: `i i-${nome}`, "aria-hidden": "true" });
// A message inside a card: yellow for a warning, blue for information, with its icon (instead of a loose grey line).
const callout = (tipo, ...conteudo) => h("div", { class: `callout ${tipo}`, role: "note" }, icone(tipo === "warn" ? "alert" : "info"), h("div", {}, ...conteudo));
const ICONE_DO_GLIFO = { "↯": "activity", "⇄": "swap", "⇅": "updown", "∿": "wave", "⌁": "zap", "⌂": "home", "⌗": "grid", "⌫": "eraser", "⌬": "chip", "⏲": "clock",
  "▤": "layers", "▦": "memory", "◔": "gauge", "♨": "flame", "❖": "stack" };

// Something is loading and there is nothing yet to show: grey bars, not a line of words (it shimmers, unless the person asked for less motion).
function esqueleto(linhas = 3) {
  return h("div", { class: "skeleton", "aria-busy": "true", role: "status", "aria-label": t("resLoading") },
    ...Array.from({ length: linhas }, (_, i) => h("i", { class: i % 3 === 2 ? "short" : "" })));
}

// An empty place says what goes here and what to do about it, not only that it is empty.
function vazio(texto, ajuda, rotulo, acao) {
  return h("div", { class: "vazio" }, h("b", {}, texto), ajuda ? h("p", { class: "muted" }, ajuda) : null,
    rotulo ? h("button", { type: "button", class: "ghost", onclick: acao }, rotulo) : null);
}

// Below 720 px a table becomes cards: each cell carries its column's name (CSS draws it).
function rotularTabelas(el) {
  for (const tb of el.querySelectorAll("table.stg, table.hist")) {
    const nomes = [...tb.querySelectorAll("th")].map((x) => x.textContent.trim());
    for (const tr of tb.querySelectorAll("tr")) [...tr.children].forEach((td, i) => { if (td.tagName === "TD") td.setAttribute("data-label", nomes[i] || ""); });
  }
}

// `acao`: a button in the notice, for the thing a person may want to take back (stop → Undo) while it is still on screen.
// A file saved by the browser: the text, under a name.
function baixar(nome, texto) {
  const url = URL.createObjectURL(new Blob([texto], { type: "application/json" }));
  const a = h("a", { href: url, download: nome });
  try { document.body.append(a); a.click(); a.remove(); } catch (e) { /* the page has no DOM click (tests) */ }
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function toast(texto, acao) {
  const el = $("toast");
  el.textContent = texto;
  if (acao) {
    const b = h("button", { type: "button", class: "link", onclick: () => { el.hidden = true; acao.fazer(); } }, acao.rotulo);
    el.append(" ", b);
  }
  el.hidden = false;
  clearTimeout(toast.fim);
  toast.fim = setTimeout(() => { el.hidden = true; }, acao ? 9000 : 6000);
}

// Runs in the background and refreshes the grid; only a failure is worth a word.
async function control(a, verb) {
  try {
    const { job } = await api("/api/control", { app: a.id, verb });
    let st;
    do {
      await new Promise((r) => setTimeout(r, 600));
      st = await api(`/api/job/${job}?from=0`);
    } while (st.rc === null);
    if (st.rc !== 0) toast(`${t("ctlFailed")} ${a.name} — ${(st.output || "").trim().split("\n").pop()}`);
    else if (verb === "stop") toast(t("ctlStopped")(a.name), { rotulo: t("undo"), fazer: () => control(a, "play") });
  } catch (e) { toast(e.status === 409 ? t("busy") : `${t("ctlFailed")} ${e.message}`); }
  await load();
}

// Running, paused and stopped are told by one coloured dot, nothing written; a newer version by a small
// arrow on the icon. Only what needs a decision (a failure, discontinued, a trial) keeps its words.
function runDot(a, curto = false) {          // `curto`: the card on hover has one line to say it ("rodando · 63 ms")
  const st = health(a);
  if (st && st[0] === "bad") return ["bad", st[1]];
  const r = runState(a);
  // The site monitor: a running container whose app does not answer is a red dot, not a green one.
  const m = (S.mon || {})[a.id];
  if (r === "running" && m && !m.ok) return ["bad", m.status ? t("monStatus")(m.status) : t("monDown")];
  if (r === "running" && m && m.ok && m.tailnet_down) return ["warn", `${t("running")} · ${t("monLocalOnly")}`];
  if (r === "running") return ["ok", m && m.ok ? `${t("running")} · ${curto ? `${m.ms} ms` : t("monMs")(m.ms)}` : t("running")];
  return r === "paused" ? ["warn", t("pausedBadge")] : ["off", t("stoppedBadge")];
}

async function pollMonitor() {
  if (document.hidden || !S.apps.some((a) => a.installed)) return;
  try {
    S.mon = (await api("/api/monitor")).apps;
    if (S.view === "apps") renderGrid();
  } catch (e) { /* next turn */ }
}


// -- icon plates ----------------------------------------------------------------------------
// The logo sits on a squircle plate whose tone comes from the logo itself: read once from the image the server
// already serves (same origin, so the canvas may read it) — its hue, whether it is a full square, mostly white,
// vivid or grey, and how much room it takes, so every logo weighs the same. app.json `icon` overrides any of it.
let ICON_INFO = {};
try { ICON_INFO = JSON.parse(localStorage.getItem("qh-icons7")) || {}; } catch (e) { ICON_INFO = {}; }
const hueDe = (txt) => { let n = 0; for (const c of String(txt)) n = (n * 31 + c.charCodeAt(0)) % 360; return n; };
const preso = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

// Some browsers (Firefox with anti-fingerprinting, Brave) scramble what a canvas gives back: the analysis would read noise, and the tile
// cut would leave a made-up picture on the plate (a grid of dots, a letter). A known colour is drawn and read twice: if it does not come
// back exactly, the canvas is not trusted and the icons are shown as they are.
let CANVAS_FIEL = null;
function canvasFiel() {
  if (CANVAS_FIEL !== null) return CANVAS_FIEL;
  try {
    const cv = document.createElement("canvas");
    cv.width = cv.height = 16;
    const cx = cv.getContext("2d", { willReadFrequently: true });
    cx.fillStyle = "rgb(37, 99, 235)"; cx.fillRect(0, 0, 16, 16);
    cx.fillStyle = "rgb(250, 190, 20)"; cx.fillRect(0, 0, 8, 8);
    const le = () => cx.getImageData(0, 0, 16, 16).data;
    const a = le(), b = le();
    const ok = (d, i, r, g, bl) => d[i] === r && d[i + 1] === g && d[i + 2] === bl && d[i + 3] === 255;
    CANVAS_FIEL = ok(a, 0, 250, 190, 20) && ok(a, (15 * 16 + 15) * 4, 37, 99, 235) && a.every((v, i) => v === b[i]);
  } catch (e) { CANVAS_FIEL = false; }
  return CANVAS_FIEL;
}
function analyseImage(img) {
  if (!canvasFiel()) return { h: hueDe(img.src || ""), fit: 1, tone: "light" };
  const N = 96, cv = document.createElement("canvas");
  cv.width = cv.height = N;
  const cx = cv.getContext("2d", { willReadFrequently: true });
  const ar = img.naturalWidth / img.naturalHeight || 1;
  let W = N, H = N;
  if (ar > 1) H = N / ar; else W = N * ar;
  cx.drawImage(img, (N - W) / 2, (N - H) / 2, W, H);
  let d;
  try { d = cx.getImageData(0, 0, N, N).data; } catch (e) { return null; }
  let x0 = N, y0 = N, x1 = -1, y1 = -1, n = 0, lum = 0, sat = 0, branco = 0, hx = 0, hy = 0;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = (y * N + x) * 4, a = d[i + 3];
    if (a <= 24) continue;
    n++; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
    const r = d[i] / 255, g = d[i + 1] / 255, b = d[i + 2] / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), s = mx ? (mx - mn) / mx : 0;
    const l = 0.2126 * r + 0.7152 * g + 0.0722 * b;
    lum += l; sat += s;
    if (l > 0.9 && s < 0.12) branco++;
    if (s > 0.25 && a > 128) {
      const h = Math.atan2(Math.sqrt(3) * (g - b), 2 * r - g - b);
      hx += Math.cos(h) * s; hy += Math.sin(h) * s;
    }
  }
  if (!n) return null;
  const area = n / (N * N), caixa = Math.max(x1 - x0 + 1, y1 - y0 + 1) / N;
  const cantos = [[0, 0], [N - 1, 0], [0, N - 1], [N - 1, N - 1]].filter(([x, y]) => d[(y * N + x) * 4 + 3] > 200).length;
  const mLum = lum / n, mSat = sat / n, mBranco = branco / n;
  const matiz = hx || hy ? Math.round(((Math.atan2(hy, hx) * 180) / Math.PI + 360) % 360) : 220;
  // A rounded tile (the icon is its own coloured square, corners transparent): it fills the cover, the corners painted with the colour of its edge.
  const meio = [[N >> 1, 3], [N >> 1, N - 4], [3, N >> 1], [N - 4, N >> 1]].map(([x, y]) => (y * N + x) * 4);
  const ladoOpaco = meio.every((i) => d[i + 3] > 230);
  let tile = null, gcaixa = 0;
  if (ladoOpaco && cantos < 3 && caixa > 0.92 && area > 0.8) {
    const m = (k) => Math.round(meio.reduce((acc, i) => acc + d[i + k], 0) / 4);
    const spread = Math.max(...[0, 1, 2].map((k) => Math.max(...meio.map((i) => d[i + k])) - Math.min(...meio.map((i) => d[i + k]))));
    if (spread < 40) {
      tile = `rgb(${m(0)}, ${m(1)}, ${m(2)})`;
      // the size of the drawing itself, off the tile: it is what is made the same size in every icon
      const bg = [m(0), m(1), m(2)];
      let gx0 = N, gy0 = N, gx1 = -1, gy1 = -1;
      for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
        const i = (y * N + x) * 4;
        if (d[i + 3] < 128 || Math.hypot(d[i] - bg[0], d[i + 1] - bg[1], d[i + 2] - bg[2]) < 48) continue;
        gx0 = Math.min(gx0, x); gx1 = Math.max(gx1, x); gy0 = Math.min(gy0, y); gy1 = Math.max(gy1, y);
      }
      gcaixa = gx1 >= 0 ? Math.max(gx1 - gx0 + 1, gy1 - gy0 + 1) / N : 0;
      if (gcaixa < 0.1) tile = null;
    }
  }
  let tone = "light";
  if (tile) tone = "tile";
  else if (area > 0.9 || cantos >= 3) tone = "full";
  else if (mBranco > 0.2 || mLum > 0.82 || (mSat < 0.15 && mLum > 0.3 && mLum < 0.75)) tone = "dark";
  else if (mSat > 0.5) tone = "color";
  const reforco = preso(Math.pow(0.6 / area, 0.18), 0.95, 1.18);
  // Every drawing is made to fill the same share of its plate (ALVO), whatever the file's own margins are.
  const ALVO = 0.66, fit = tone === "full" ? 1 : tone === "tile" ? +preso(ALVO / (0.7 * gcaixa), 0.8, 1.7).toFixed(2) : +preso(ALVO / (0.7 * caixa), 0.9, 1.5).toFixed(2);
  return { tone, ...(tile ? { tile } : {}), h: matiz, fit };
}

// A tile icon (its own coloured square) with the colour taken out, so the colour chosen for the cover replaces the whole background:
// what is near the tile colour turns transparent, and the soft edge of what stays is un-mixed from it.
function semFundoTile(img, tile) {
  if (!canvasFiel()) return null;
  const m = /rgb\((\d+), (\d+), (\d+)\)/.exec(tile || "");
  if (!m || !img.naturalWidth) return null;
  const bg = [+m[1], +m[2], +m[3]], N = Math.min(256, img.naturalWidth), cv = document.createElement("canvas");
  cv.width = cv.height = N;
  const cx = cv.getContext("2d", { willReadFrequently: true });
  cx.drawImage(img, 0, 0, N, N);
  let im;
  try { im = cx.getImageData(0, 0, N, N); } catch (e) { return null; }
  const d = im.data;
  // The colour to take off is the picture's own at its edges, not what a cache says it was: a stale reading must not take the drawing off instead.
  const borda = [[N >> 1, 3], [N >> 1, N - 4], [3, N >> 1], [N - 4, N >> 1]].map(([x, y]) => (y * N + x) * 4);
  if (borda.every((i) => d[i + 3] > 230)) {
    const real = [0, 1, 2].map((k) => Math.round(borda.reduce((acc, i) => acc + d[i + k], 0) / 4));
    if (Math.hypot(real[0] - bg[0], real[1] - bg[1], real[2] - bg[2]) > 24) { bg[0] = real[0]; bg[1] = real[1]; bg[2] = real[2]; }
  }
  for (let i = 0; i < d.length; i += 4) {
    if (!d[i + 3]) continue;
    const dist = Math.hypot(d[i] - bg[0], d[i + 1] - bg[1], d[i + 2] - bg[2]);
    const k = preso((dist - 16) / 80, 0, 1);
    if (k < 1) for (let c = 0; c < 3; c++) d[i + c] = k ? preso((d[i + c] - (1 - k) * bg[c]) / k, 0, 255) : d[i + c];
    d[i + 3] = Math.round(d[i + 3] * k);
  }
  cx.putImageData(im, 0, 0);
  return cv.toDataURL("image/png");
}
// On a tile icon, a chosen background replaces the tile's own; without one the original comes back.
function trocaFundoTile(p, img) {
  // Whatever happens below, the picture is never left invisible: a load that never comes (a lazy image in a dialog, a cache that moved on) must not hide the logo.
  clearTimeout(img._seguro); img._seguro = setTimeout(() => { if (img.style.opacity === "0") img.style.opacity = ""; }, 2500);
  // Until the tile is taken off the picture, the picture stays invisible: its own (black, rounded) tile must not show for a moment on the plate.
  if (!p._tile) { img.style.opacity = ""; return; }
  if (!img.naturalWidth) { img.style.opacity = "0"; img.addEventListener("load", () => trocaFundoTile(p, img), { once: true }); return; }
  if (img._cut === undefined) img._cut = semFundoTile(img, p._tile);
  if (!img._cut) { p.setAttribute("data-tone", "full"); img.style.opacity = ""; return; }          // it could not be read: the whole tile, as it is
  if (!img._orig) img._orig = img.src;
  if (img.src !== img._cut) { img.style.opacity = "0"; img.addEventListener("load", () => { img.style.opacity = ""; }, { once: true }); img.src = img._cut; }
  else img.style.opacity = "";
}

// The background behind an icon: one colour, or a gradient from the first to the second.
const fundoIcone = (c1, c2) => (c2 ? `linear-gradient(160deg, ${c1}, ${c2})` : c1);

function decoratePlate(p, a, img) {
  const cfg = a.icon_cfg || {};
  const aplica = (info) => {
    img._info = info;                                // the last reading, so a colour chosen later (the sheet) can redraw the plate
    p.style.setProperty("--h", String(info.h));
    p.style.setProperty("--fit", String(cfg.fit || info.fit));
    // A logo that fills its whole plate (the four squares of Windows) has no plate colour to change: once a colour is chosen it sits on a plate.
    const tone0 = cfg.tone || info.tone, tone = tone0 === "full" && p._cor ? "light" : tone0;
    if (tone && tone !== "light") p.setAttribute("data-tone", tone); else p.removeAttribute("data-tone");
    if (tone === "tile" && info.tile) p.style.setProperty("--tilec", info.tile);
    p._tile = tone === "tile" ? info.tile : null;
    trocaFundoTile(p, img);
    // A full-bleed picture with see-through parts (the mascot cut out of its background) shows the colour the manifest gives behind it: that is `data-fullbg`, not a plate chosen over a logo.
    p.removeAttribute("data-fullbg");
    if (cfg.bg && tone !== "full") { p.setAttribute("data-custom", "1"); p.style.setProperty("--bgc", fundoIcone(cfg.bg, cfg.bg2)); }
    else { p.removeAttribute("data-custom"); if (cfg.bg && tone === "full") { p.setAttribute("data-fullbg", "1"); p.style.setProperty("--bgc", fundoIcone(cfg.bg, cfg.bg2)); } }
  };
  p.style.setProperty("--h", String(hueDe(a.id)));
  img._aplica = aplica;                              // the plate that holds this image now: a kept image moves from plate to plate
  const conhecida = ICON_INFO[a.icon];
  if (conhecida) return aplica(conhecida);
  aplica({ h: hueDe(a.id), fit: 1, tone: "light" });
  if (cfg.bg) { img.style.opacity = "0"; clearTimeout(img._seguro); img._seguro = setTimeout(() => { if (img.style.opacity === "0") img.style.opacity = ""; }, 2500); }   // a chosen plate and a picture not read yet: it may carry a tile of its own, so it waits for the reading (never for long)
  if (img._lendo) return;                            // one read per image: a second one would read the picture already cut and keep the wrong tone
  img._lendo = true;
  const ler = () => {
    img._lendo = false;
    if (img._orig) return;                           // already cut (the tile taken off): it is another picture now
    const info = analyseImage(img);
    if (!info) { img.style.opacity = ""; return; }
    ICON_INFO[a.icon] = info;
    try { localStorage.setItem("qh-icons7", JSON.stringify(ICON_INFO)); } catch (e) { /* the cache is a courtesy */ }
    img._aplica(info);
  };
  if (img.complete && img.naturalWidth) ler(); else img.addEventListener("load", ler, { once: true });
}

function iconPlate(a, tam = "") {
  const img = h("img", { src: a.icon, alt: "", loading: "lazy", referrerpolicy: "no-referrer" });
  const p = h("span", { class: `plate ${tam}`.trim() }, img);
  decoratePlate(p, a, img);
  logoEscuro(p, a, img);
  return p;
}

// An app with a logo of its own for the dark theme (`icon-dark.*`): both are in the plate, and the CSS shows the one for the theme in use,
// so a change of theme needs no redraw. The plate's colour and tone are read from the main logo. Safe to call again on the same plate.
function logoEscuro(p, a, img) {
  for (const velho of p.querySelectorAll("img.dk")) velho.remove();
  img.classList.remove("lt");
  p.removeAttribute("data-dual"); p.removeAttribute("data-logo");
  if (!a.icon_dark) return;
  img.classList.add("lt");
  p.append(h("img", { class: "dk", src: a.icon_dark, alt: "", loading: "lazy", referrerpolicy: "no-referrer" }));
  p.setAttribute("data-dual", "1");
  // The version: what the person fixed, else the one that reads on the plate's colour (a dark plate takes the light drawing), else the theme's (CSS).
  const escolha = (a.look || {}).icon_theme, porFundo = logoPorFundo(a.icon_cfg || {});
  const v = escolha === "light" || escolha === "dark" ? escolha : porFundo;
  if (v) p.setAttribute("data-logo", v); else p.removeAttribute("data-logo");
}

// Which version of a two-logo icon reads on a plate colour: the dark-theme one (light drawing) on a dark plate, the other on a light one. "" when no colour is set.
function logoPorFundo(cfg) {
  const lum = (hex) => {
    const m = /^#?([0-9a-f]{6})$/i.exec(hex || "");
    if (!m) return null;
    const n = parseInt(m[1], 16), f = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
    return 0.2126 * f((n >> 16) & 255) + 0.7152 * f((n >> 8) & 255) + 0.0722 * f(n & 255);
  };
  const l1 = lum(cfg.bg), l2 = lum(cfg.bg2);
  if (l1 === null) return "";
  return (l2 === null ? l1 : (l1 + l2) / 2) < 0.2 ? "dark" : "light";
}

// -- recently used ----------------------------------------------------------------------------
function touchRecent(id) {
  S.recent = [id, ...(S.recent || []).filter((x) => x !== id)].slice(0, 8);
  try { localStorage.setItem("qh-recent", JSON.stringify(S.recent)); } catch (e) { /* kept for this session */ }
}

// -- the card over a cover: what the app is doing now, and the three things done most --------------------
// It opens when the pointer rests on a cover (a touch screen has the long-press menu instead), stays while the pointer is on it, and goes away on scroll.
const CARTAO_ABRE = 500, CARTAO_SOME = 300;          // ms: the pointer rests this long on a cover before its card opens, and is away this long before it goes
let cartaoFim = null, cartaoIni = null, cartaoAlvo = null;
function ocultarCartao() {
  clearTimeout(cartaoFim); clearTimeout(cartaoIni);
  const el = $("cap-tip"); if (el) el.hidden = true;
  if (cartaoAlvo && cartaoAlvo.classList) cartaoAlvo.classList.remove("tip-on");        // the cover keeps its hover look while the card is open
}
// Goes away at once when the pointer leaves both the cover and the card; moving from one to the other (the card reaches over the gap) keeps it.
function agendarOcultar(ev) {
  const para = ev && ev.relatedTarget, el = $("cap-tip");
  const dentro = (n, no) => !!(n && no && no.contains && no.contains(n));
  if (para && el && !el.hidden && (dentro(para, el) || dentro(para, cartaoAlvo))) { clearTimeout(cartaoFim); return; }
  clearTimeout(cartaoIni);                                  // not open yet: it never will be
  clearTimeout(cartaoFim);
  cartaoFim = setTimeout(ocultarCartao, CARTAO_SOME);               // a moment to come back before it goes
}
// Beside the cover, the top of the card level with the top of the cover as it looks in hover (bigger by a few pixels): measured in that final state.
function posicionarCartao(el, alvo, wPadrao, hPadrao) {
  const placa = (alvo.querySelector && alvo.querySelector(".plate")) || alvo;
  if (alvo.classList) {
    const t0 = placa.style.transition;
    placa.style.transition = "none";
    alvo.classList.add("tip-on");
    var r = placa.getBoundingClientRect ? placa.getBoundingClientRect() : { left: 0, right: 0, top: 0 };
    void placa.offsetWidth;
    placa.style.transition = t0;
  } else r = { left: 0, right: 0, top: 0 };
  const w = el.offsetWidth || wPadrao, vw = globalThis.innerWidth || 1200, vh = globalThis.innerHeight || 800;
  const folga = 2;                       // almost touching: a wider gap shows a sliver of the next cover between the two
  el.style.left = `${r.right + folga + w > vw ? Math.max(8, r.left - w - folga) : r.right + folga}px`;
  el.style.top = `${Math.max(8, Math.min(r.top, vh - (el.offsetHeight || hPadrao) - 8))}px`;
}
function mostrarCartao(alvo, a) {
  clearTimeout(cartaoFim); clearTimeout(cartaoIni);
  if (cartaoAlvo === alvo && $("cap-tip") && !$("cap-tip").hidden) return;           // already open for this cover: nothing to redraw
  if (cartaoAlvo && cartaoAlvo !== alvo && cartaoAlvo.classList) cartaoAlvo.classList.remove("tip-on");
  cartaoAlvo = alvo;
  cartaoIni = setTimeout(() => {
    if ($("ctx").classList.contains("open") || document.querySelector("dialog[open]")) return;
    if (alvo.isConnected === false) return;                       // the grid was redrawn meanwhile: this cover is gone
    $("cap-tip").className = "";
    const el = $("cap-tip"), principal = mainUnit(a), [cor, estado] = runDot(a, true), rodando = runState(a) !== "stopped";
    const novo = behind(a)[0], url = openUrl(a), res = resText(a);
    const linha = (k, v) => v ? [h("dt", {}, k), h("dd", {}, v)] : [];
    fill(el, h("h4", {}, a.name),
      h("dl", {}, ...linha(t("capState"), h("span", { class: "cap-state", title: runDot(a)[1] }, h("i", { class: `led ${cor}`, "aria-hidden": "true" }), ` ${estado}`)), ...linha(t("capUsing"), res),
        ...linha(t("capVersion"), principal ? `${tagOf(principal.installed_image)}${novo ? ` → ${S.upd[novo.unit].there}` : ""}` : ""), ...linha(t("capCategory"), groupOf(a))),
      h("div", { class: "cap-btns" },
        h("button", { type: "button", class: "go", onclick: () => { ocultarCartao(); if (url) { touchRecent(a.id); window.open(url, "_blank", "noopener"); } else openPanel(a.id); } }, url ? t("open") : t("manage")),
        h("button", { type: "button", onclick: () => { ocultarCartao(); control(a, rodando ? "stop" : "play"); } }, rodando ? t("stopApp") : t("ctxStart")),
        h("button", { type: "button", title: t("customize"), "aria-label": t("customize"), onclick: () => { ocultarCartao(); openPanel(a.id); showCustom(current()); } }, icone("gear"))));
    el.onmouseenter = () => { clearTimeout(cartaoFim); }; el.onmouseleave = (ev) => agendarOcultar(ev);
    el.hidden = false;
    posicionarCartao(el, alvo, 262, 220);
  }, CARTAO_ABRE);
}
globalThis.addEventListener && addEventListener("scroll", ocultarCartao, true);

// -- the right-click menu of an app ----------------------------------------------------------
const hideCtx = () => $("ctx").classList.remove("open");
function ctxMenu(x, y, a) {
  const m = $("ctx"), [cls, estado] = runDot(a), rodando = runState(a) !== "stopped", pausado = runState(a) === "paused";
  const novo = behind(a)[0], mudou = a.units.find((u) => u.installed && u.drift), url = openUrl(a), principal = mainUnit(a);
  const item = (rotulo, acao, extra = "") => h("button", { type: "button", role: "menuitem", class: `it ${extra}`.trim(), onclick: () => { hideCtx(); acao(); } }, rotulo);
  const gerir = (f) => () => { openPanel(a.id); f(); };
  fill(m,
    h("div", { class: "hd" }, iconPlate(a, "xs"), h("div", {}, h("b", {}, a.name),
      h("small", {}, h("i", { class: `dot ${cls}` }), `${estado}${principal ? ` · ${tagOf(principal.installed_image)}` : ""}`))),
    novo ? item(`↑ ${t("upgradeTo")(S.upd[novo.unit].there)}`, gerir(() => updateNow("upgrade")), "up")
      : mudou ? item(`↑ ${t("update")}`, gerir(() => updateNow("update")), "up") : null,
    ...(opcoesAbrir(a).length ? opcoesAbrir(a).map(([rotulo, u]) => item(`${t("openVia")} ${rotulo.toLowerCase()}`, () => { touchRecent(a.id); window.open(u, "_blank", "noopener"); }))
      : [url ? item(t("open"), () => { touchRecent(a.id); window.open(url, "_blank", "noopener"); }) : null]),
    item(t("manage"), () => openPanel(a.id)),
    item(t("customize"), gerir(() => showCustom(current()))),
    h("div", { class: "sep" }),
    rodando ? item(t("restart"), () => restartApp(a)) : item(t("ctxStart"), () => control(a, "play")),
    rodando && !pausado ? item(t("ctxPause"), () => control(a, "pause")) : null,
    pausado ? item(t("ctxResume"), () => control(a, "play")) : null,
    rodando ? item(t("stopApp"), () => control(a, "stop")) : null,
    rodando && principal ? item(t("console"), gerir(() => showConsole(principal.unit))) : null,
    principal ? item(t("logs"), gerir(() => showLogs(principal.unit))) : null,
    h("div", { class: "sep" }),
    item(t("remove"), gerir(() => plan("remove")), "dn"));
  m.classList.add("open");
  const w = m.offsetWidth || 280, alt = m.offsetHeight || 360, vw = globalThis.innerWidth || 1200, vh = globalThis.innerHeight || 800;
  m.style.left = `${Math.max(8, Math.min(x, vw - w - 8))}px`;
  m.style.top = `${Math.max(8, Math.min(y, vh - alt - 8))}px`;
}
document.addEventListener("click", hideCtx);
document.addEventListener("scroll", hideCtx, true);
document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") hideCtx(); });

// What a cover looks like, apart from its plate (which is drawn from the image): to tell a cover that changed from one that did not.
function assinatura(no) {
  const c = no.cloneNode(true), pl = c.querySelector(".plate"), a = no._app || {};
  if (pl) pl.remove();
  c.classList.remove("tip-on");
  return `${c.outerHTML}|${a.icon}|${a.icon_dark || ""}|${JSON.stringify(a.icon_cfg || null)}`;
}
// Puts `novos` (covers, each with its `_app`) in `pai`, leaving in place the ones that did not change: no new node, so no image to load again,
// no hover to restart under the pointer. Only what differs is replaced, moved or removed.
function reconciliar(pai, novos) {
  if (!pai.children || typeof pai.children[Symbol.iterator] !== "function" || !pai.insertBefore) { fill(pai, ...novos); return; }      // no real DOM (the tests)
  const velhos = new Map();
  for (const c of pai.children) if (c._app) velhos.set(c._app.id, c);
  const finais = novos.map((n) => {
    n._sig = assinatura(n);
    const o = velhos.get(n._app.id);
    if (o && o._sig === n._sig) { o._app = n._app; return o; }
    return n;
  });
  finais.forEach((no, i) => { const atual = pai.children[i]; if (atual !== no) pai.insertBefore(no, atual || null); });
  while (pai.children.length > finais.length) pai.lastElementChild.remove();
}
function tile(a) {
  const st = health(a), url = openUrl(a);
  const silencioso = !st || [t("running"), t("pausedBadge"), t("stoppedBadge"), t("changed")].includes(st[1]) || st[1].startsWith(t("newVersion"));
  let tempo;
  const [corLed, textoLed] = runDot(a);
  const corpo = [
    iconPlate(a),
    h("h3", {}, a.name),
    !silencioso && h("span", { class: `badge ${st[0]}`, title: st[2] || null }, st[1]),
    svcLine(a),
    h("span", { class: `led ${corLed}`, "aria-hidden": "true", title: textoLed }),         // the state, as a square lamp in the corner of the cover
    hasUpdate(a) ? h("span", { class: "cap-tag" }, t("updateTag")) : null,
  ];
  const abre = () => touchRecent(a.id);
  const carta = h("div", { class: "card tile", "data-run": runState(a),      // a stopped or paused app greys out (CSS)
    oncontextmenu: (ev) => { ev.preventDefault(); ev.stopPropagation(); ocultarCartao(); ctxMenu(ev.clientX, ev.clientY, carta._app); },
    onmouseenter: (ev) => mostrarCartao(ev.currentTarget || ev.target, carta._app), onmouseleave: (ev) => agendarOcultar(ev),
    ontouchstart: (ev) => { const p = ev.touches && ev.touches[0]; if (p) tempo = setTimeout(() => ctxMenu(p.clientX, p.clientY, carta._app), 550); },
    ontouchend: () => clearTimeout(tempo), ontouchmove: () => clearTimeout(tempo) },
    url
      ? h("a", { class: "tile-open", href: url, target: "_blank", rel: "noopener noreferrer", "aria-label": `${t("open")} ${a.name}`, onclick: abre }, ...corpo)
      : h("button", { class: "tile-open", type: "button", onclick: () => { abre(); openPanel(a.id); } }, ...corpo));
  carta._app = a;                     // the app it shows now: a cover that is kept across a redraw gets the new object (reconciliar)
  return carta;
}

// The "…" of a store row: a small menu beside the button, like the Steam list's.
// A square cover of a store app, for the "added recently" row.
const capaLoja = (a) => h("button", { type: "button", class: "card tile", "data-run": "running", onclick: () => openPanel(a.id, true, "store") }, iconPlate(a), h("h3", {}, a.name));

function storeMenu(btn, a) {
  const m = $("ctx"), gh = a.source && /^https:\/\/github\.com\//.test(a.source);
  const item = (rotulo, acao) => h("button", { type: "button", role: "menuitem", class: "it", onclick: () => { hideCtx(); acao(); } }, rotulo);
  const ext = (u) => () => window.open(u, "_blank", "noopener");
  fill(m, item(t("menuDetails"), () => openPanel(a.id, true, "store")),
    a.installed || a.deprecated ? null : item(t("installCustom"), () => { openPanel(a.id, false, "store"); showCustom(a, null, true); }),
    a.installed && !a.instance_of && !a.deprecated && !a.units.some((u) => u.only_unit) ? item(t("newCustomInstall"), () => { S.current = a.id; showInstanceSheet(a); }) : null,
    a.website ? item(t("lkSite"), ext(a.website)) : null,
    a.source ? item(t(gh ? "lkRepoGh" : "lkRepo"), ext(a.source)) : null,
    a.docs ? item(t("lkDocs"), ext(a.docs)) : null);
  m.classList.add("open");
  const r = btn.getBoundingClientRect ? btn.getBoundingClientRect() : { left: 0, bottom: 0, right: 0 };
  const w = m.offsetWidth || 220, vw = globalThis.innerWidth || 1200, vh = globalThis.innerHeight || 800;
  m.style.left = `${Math.max(8, Math.min(r.right - w, vw - w - 8))}px`;
  m.style.top = `${Math.max(8, Math.min(r.bottom + 4, vh - (m.offsetHeight || 160) - 8))}px`;
}

// Why an app cannot be installed here, or null: a Podman older than it needs, or an architecture it does not publish.
const ARQ_HOST = { x86_64: "amd64", aarch64: "arm64", arm64: "arm64", amd64: "amd64" };
function indisponivel(a) {
  if (a.podman_too_old) return t("podmanOld")(a.min_podman, S.podman);
  const host = ARQ_HOST[(((S.hostData || {}).host || {}).arch) || ""];
  const lista = (a.architectures || []).map((x) => String(x).replace(/^linux\//, ""));
  if (host && lista.length && !lista.includes(host)) return t("archNo")(host);
  return null;
}
// The button of a store row: what it can do now (install, update, wait, or nothing, with the reason).
function botaoLoja(a) {
  const ocupado = S.activeApp === a.id ? S.activeAction : null;
  if (ocupado) return h("span", { class: "get got", "aria-live": "polite" }, ocupado === "install" ? t("installingNow") : t("updatingNow"));
  if (a.installed) return h("span", { class: "get got", "aria-hidden": "true" }, t("installedBadge"));      // updating is done from My apps and the bell, not here
  const motivo = indisponivel(a);
  if (motivo) return h("button", { type: "button", class: "get", disabled: true, title: motivo, "aria-label": `${t("unavailable")}: ${motivo}` }, t("unavailable"));
  return h("button", { type: "button", class: "get", onclick: () => instalar(a.id) }, t("getApp"));
}
// The labels under a row's description: its category, what it needs that is not installed, a database of its own.
function etiquetasLoja(a) {
  const banco = a.units.some((u) => /(postgres|mariadb|mysql|mongo|redis|valkey|memcached)/.test(u.unit));
  return [groupOf(a), ...(a.installed ? [] : needs(a).map((x) => t("needsTag")(x.name))), ...(banco ? [t("tagDb")] : [])].slice(0, 3);
}

function storeCard(a) {
  const motivo = a.installed || a.deprecated ? null : indisponivel(a);
  return h("div", { class: `card store${motivo ? " off" : ""}`,
    onmouseenter: (ev) => mostrarCartaoLoja(ev.currentTarget || ev.target, a), onmouseleave: (ev) => agendarOcultar(ev) },
    h("button", { type: "button", class: "store-open", "aria-label": a.name, onclick: () => { ocultarCartao(); openPanel(a.id, true, "store"); } }),
    iconPlate(a, "lg"),
    h("div", { class: "tx" }, h("h3", {}, a.name, a.deprecated ? h("span", { class: "badge warn" }, a.installed ? `${t("deprecatedBadge")} · ${t("installedBadge")}` : t("deprecatedBadge")) : null),
      h("p", { class: "desc" }, plain(a.description[S.lang] || a.description.en))),
    h("div", { class: "tags" }, ...etiquetasLoja(a).map((x) => h("span", { class: "tag" }, x))),
    h("button", { type: "button", class: "more", title: t("moreLabel"), "aria-label": `${t("moreLabel")} ${a.name}`, onclick: (ev) => { ev.stopPropagation(); ocultarCartao(); storeMenu(ev.currentTarget || ev.target, a); } }, "···"),
    a.deprecated ? null : botaoLoja(a));
}

// The card over a store row, after a second: the first screenshot, the whole description and who makes it.
function mostrarCartaoLoja(alvo, a) {
  clearTimeout(cartaoFim); clearTimeout(cartaoIni);
  if (cartaoAlvo === alvo && $("cap-tip") && !$("cap-tip").hidden) return;           // already open for this cover: nothing to redraw
  if (cartaoAlvo && cartaoAlvo !== alvo && cartaoAlvo.classList) cartaoAlvo.classList.remove("tip-on");
  cartaoAlvo = alvo;
  cartaoIni = setTimeout(() => {
    if ($("ctx").classList.contains("open") || document.querySelector("dialog[open]")) return;
    if (alvo.isConnected === false) return;                       // the grid was redrawn meanwhile: this cover is gone
    const el = $("cap-tip"), foto = (a.screenshots || [])[0];
    const linha = (k, v) => v ? [h("dt", {}, k), h("dd", {}, v)] : [];
    el.className = "wide";
    fill(el, foto ? h("img", { class: "shot", src: foto, alt: "", loading: "lazy" }) : null, h("h4", {}, a.name),
      h("p", { class: "cap-desc" }, plain(a.description[S.lang] || a.description.en)),
      h("dl", {}, ...linha(t("capCategory"), groupOf(a)), ...linha(t("factAuthor"), a.author), ...linha(t("factLicense"), a.license), ...linha(t("factArch"), (a.architectures || []).join(", "))));
    el.onmouseenter = () => { clearTimeout(cartaoFim); }; el.onmouseleave = (ev) => agendarOcultar(ev);
    el.hidden = false;
    posicionarCartao(el, alvo, 320, 260);
  }, CARTAO_ABRE);
}

// -- home: greeting, the server at a glance, what you used last --------------------------------------
S.hist = { cpu: [], mem: [], disk: [], net: [] };
function pushHist(d) {
  const poe = (k, v) => { if (v === null || v === undefined || Number.isNaN(v)) return; S.hist[k].push(v); if (S.hist[k].length > 24) S.hist[k].shift(); };
  poe("cpu", d.cpu && d.cpu.pct !== null && d.cpu.pct !== undefined ? d.cpu.pct : (d.load !== null && d.cpus ? Math.min(100, (d.load / d.cpus) * 100) : null));
  poe("mem", d.mem ? (d.mem.used / d.mem.total) * 100 : null);
  poe("disk", d.disk ? (d.disk.used / d.disk.total) * 100 : null);
  poe("net", d.net && d.net.rx_rate !== null && d.net.rx_rate !== undefined ? d.net.rx_rate : null);
}

// -- Metrics: one page for the state of the server, and what happened in the last hour -------------------------------------

const nivelPressao = (v) => (v >= 40 ? "bad" : v >= 10 ? "warn" : "ok");
const MH_MAX = 90;                   // the points the charts keep: 90 readings of 5 s, seven and a half minutes

function desde(seg) {
  const n = Math.max(0, Math.round(Date.now() / 1000 - seg));
  return n < 60 ? t("wNow") : n < 3600 ? t("wAgo")(`${Math.floor(n / 60)} min`) : t("wAgo")(`${Math.floor(n / 3600)} h`);
}

// The events, the way a person reads them: one line for each app, the newest first, saying what it did and how many times
// ("Navidrome: fell 6× (exit 1), started 6×"), not a line for every start and every fall of a crash loop.
function eventosAgrupados(lista) {
  const porUnit = new Map();
  for (const e of lista || []) {                    // the list is newest first
    if (!porUnit.has(e.unit)) porUnit.set(e.unit, { unit: e.unit, t: e.t, kind: e.kind, partes: new Map() });
    const g = porUnit.get(e.unit);
    const k = g.partes.get(e.kind) || { kind: e.kind, n: 0, text: e.text };
    k.n += 1;
    g.partes.set(e.kind, k);
  }
  return [...porUnit.values()].sort((x, y) => y.t - x.t);
}

// The readings the charts draw: a longer tail than the Home's four little sparklines.
function pushMetricas(d) {
  const poe = (k, v) => { if (v === null || v === undefined || Number.isNaN(v)) return; (S.mh[k] = S.mh[k] || []).push(v); if (S.mh[k].length > MH_MAX) S.mh[k].shift(); };
  poe("cpu", d.cpu && d.cpu.pct);
  poe("read", d.io && d.io.read_rate);
  poe("write", d.io && d.io.write_rate);
  poe("rx", d.net && d.net.rx_rate);
  poe("tx", d.net && d.net.tx_rate);
}

function renderMetrics() {
  const el = $("metrics");
  if (S.view !== "metrics") return;
  const d = S.hostData || {}, M = S.mh || {};
  const pct = (v, casas = 0) => (v === undefined || v === null ? "—" : `${v.toFixed(casas)}%`);
  const barras = (arr, escala) => h("div", { class: "spark big" }, ...(arr || []).map((v) => {
    const b = h("i");
    b.style.height = `${Math.max(3, Math.min(100, escala ? (v / escala) * 100 : v))}%`;
    return b;
  }));
  const barra = (valor, nivel) => { const i = h("i", { class: nivel || "" }); i.style.width = `${Math.max(2, Math.min(100, valor))}%`; return h("div", { class: "bar" }, i); };
  const card = (glifo, titulo, sub, corpo, extra = "") => h("div", { class: `mcard ${extra}`.trim() },
    h("div", { class: "mc-head" }, h("span", { class: "mc-ico", "aria-hidden": "true" }, icone(ICONE_DO_GLIFO[glifo] || "dot")),
      h("div", {}, h("b", {}, titulo), sub ? h("small", {}, sub) : null)), corpo);
  const linha = (rotulo, valor, extra) => h("div", { class: "w-row" }, h("span", {}, rotulo), h("b", {}, valor), extra || null);
  const grande = (valor, legenda) => h("div", { class: "mc-big" }, h("b", {}, valor), legenda ? h("small", {}, legenda) : null);
  const appDeUnit = (u) => S.apps.find((a) => a.units.some((x) => x.unit === u));
  const nomeDe = (u) => (appDeUnit(u) || {}).name || u;
  const mbps = (v) => (v === null || v === undefined ? "—" : `${((v * 8) / 1e6).toFixed(v * 8 < 1e7 ? 1 : 0)} Mb/s`);
  const cartoes = [];
  const vivo = t("mLive");
  // Performance: the processor, as a number and a chart, with the load the kernel reports
  cartoes.push(card("∿", t("mPerformance"), vivo, h("div", {},
    grande(d.cpu && d.cpu.pct !== undefined ? pct(d.cpu.pct) : "—", "CPU"), barras(M.cpu),
    h("div", { class: "mc-foot" }, linha(t("mLoad"), d.loads ? d.loads.map((x) => x.toFixed(2)).join(" · ") : "—"), linha(t("mCores"), String(d.cpus || "—"))))));
  if (d.mem) {
    const usada = (d.mem.used / d.mem.total) * 100;
    cartoes.push(card("▦", t("hStat").mem, vivo, h("div", {}, grande(pct(usada), `${mib(d.mem.used)} / ${mib(d.mem.total)}`), barra(usada, usada > 90 ? "bad" : usada > 75 ? "warn" : ""),
      h("div", { class: "mc-chips" }, d.mem.cached ? h("span", {}, `${t("mCached")} ${mib(d.mem.cached)}`) : null, d.mem.slab ? h("span", {}, `Slab ${mib(d.mem.slab)}`) : null))));
  }
  if (d.swap) {
    const sw = d.swap.total ? (d.swap.used / d.swap.total) * 100 : 0;
    cartoes.push(card("⇄", t("wSwap"), vivo, d.swap.total ? h("div", {}, grande(pct(sw), `${mib(d.swap.used)} / ${mib(d.swap.total)}`), barra(sw, sw > 75 ? "bad" : sw > 40 ? "warn" : ""))
      : h("p", { class: "muted" }, t("wNoSwap"))));
  }
  // What happened in the last hour: starts, stops, crashes (with the exit code), health that failed and came back.
  const ev = eventosAgrupados(S.events);
  cartoes.push(card("↯", t("mActivity"), t("mActivityHint"), ev.length
    ? h("div", { class: "w-events" }, ...ev.slice(0, 8).map((e) => {
      const app = appDeUnit(e.unit);
      const dito = [...e.partes.values()].map((k) => `${t("wEv")[k.kind] || k.kind}${k.n > 1 ? ` ${k.n}×` : ""}${k.text ? ` (${k.text})` : ""}`).join(", ");
      return h("button", { type: "button", class: `w-ev ev-${e.kind}`, onclick: () => app && openPanel(app.id) },
        h("span", { class: "ev-when" }, desde(e.t)), h("b", {}, nomeDe(e.unit)), h("span", {}, dito));
    }), h("button", { type: "button", class: "link", onclick: () => { S.logTab = "events"; S.logMounted = null; setView("logs"); } }, t("seeAll")))
    : h("p", { class: "muted" }, S.events ? t("wEventsNone") : t("working")), "wide"));
  // The busiest containers, from the per-app numbers the panel already polls.
  const gastam = S.apps.filter((a) => a.installed).map((a) => ({ a, r: resources(a) })).filter((x) => x.r).sort((x, y) => y.r.cpu - x.r.cpu).slice(0, 6);
  cartoes.push(card("♨", t("wTop"), t("mTopHint"), gastam.length
    ? h("div", { class: "mc-tiles" }, ...gastam.map((x) => h("button", { type: "button", class: "mc-tile", onclick: () => openPanel(x.a.id) },
      h("b", {}, x.a.name), h("span", { class: x.r.cpu >= 50 ? "bad" : "" }, `${x.r.cpu.toFixed(1)}%`), h("small", {}, mib(x.r.mem)), barra(x.r.cpu, x.r.cpu >= 50 ? "bad" : "")))) : h("p", { class: "muted" }, t("working")), "wide"));
  if (d.pressure) {
    cartoes.push(card("◔", t("wPressure"), t("wPressureHint"), h("div", {}, ...["cpu", "memory", "io"].filter((k) => d.pressure[k]).map((k) => {
      const some = d.pressure[k].some, full = d.pressure[k].full;
      return h("div", { class: "w-pr" }, linha(t("wPr")[k], pct(some.avg10, some.avg10 < 10 ? 1 : 0)), barra(some.avg10, nivelPressao(some.avg10)),
        h("small", { class: "muted" }, `1 min ${some.avg60.toFixed(1)}% · 5 min ${some.avg300.toFixed(1)}%${full ? ` · full ${full.avg10.toFixed(1)}%` : ""}`));
    }))));
  }
  if (d.io) {
    cartoes.push(card("⇅", t("mDiskIo"), vivo, h("div", {}, linha(t("mRead"), d.io.read_rate === null ? "—" : `${bytes(d.io.read_rate)}/s`), linha(t("mWrite"), d.io.write_rate === null ? "—" : `${bytes(d.io.write_rate)}/s`),
      barras(M.read, Math.max(1, ...(M.read || [1]), ...(M.write || [1]))),
      d.io.busy !== null && d.io.busy !== undefined ? h("div", { class: "w-pr" }, linha(t("mBusy"), pct(d.io.busy)), barra(d.io.busy, d.io.busy > 90 ? "bad" : d.io.busy > 60 ? "warn" : "")) : null)));
  }
  if (d.net) {
    cartoes.push(card("⌗", t("hStat").net, vivo, h("div", {}, grande(`↓ ${mbps(d.net.rx_rate)}`, t("mReceived")), barras(M.rx), linha("↑", mbps(d.net.tx_rate)))));
  }
  if (d.links && d.links.length) {
    const principal = d.links.find((l) => l.state === "up") || d.links[0];
    const outros = d.links.filter((l) => l !== principal);
    cartoes.push(card("⌁", t("wLink"), vivo, h("div", {},
      h("div", { class: "mc-iface" }, h("b", {}, principal.name), h("span", { class: principal.state === "up" ? "ok" : "bad" }, principal.state === "up" ? t("wUp") : t("wDown")),
        h("small", {}, [principal.wireless ? "Wi-Fi" : "Ethernet", principal.speed ? `${principal.speed} Mb/s` : ""].filter(Boolean).join(" · "))),
      ...outros.map((l) => linha(l.name, l.state === "up" ? t("wUp") : t("wDown"))))));
  }
  if (d.disk || (d.filesystems && d.filesystems.length)) {
    const dd = d.disk ? (d.disk.used / d.disk.total) * 100 : null;
    cartoes.push(card("▤", t("mStorage"), t("mStorageHint"), h("div", {},
      d.disk ? h("div", {}, grande(pct(dd), `${bytes(d.disk.total - d.disk.used)} ${t("mFree")}`), barra(dd, dd > 90 ? "bad" : dd > 75 ? "warn" : "")) : null,
      ...(d.filesystems || []).map((f) => { const u = (f.used / f.total) * 100; return h("div", { class: "w-pr" }, linha(f.mount, pct(u), h("small", { class: "muted" }, `${f.type} · ${bytes(f.total)}`)), barra(u, u > 90 ? "bad" : u > 75 ? "warn" : "")); }))));
  }
  if (d.temp !== null && d.temp !== undefined) {
    cartoes.push(card("♨", t("mEnvironment"), vivo, h("div", {}, grande(`${d.temp.toFixed(0)}°C`, t("mTemp")), barra((d.temp / 100) * 100, d.temp >= 85 ? "bad" : d.temp >= 70 ? "warn" : ""),
      linha(t("mFans"), d.fans ? d.fans.map((r) => `${r} rpm`).join(" · ") : t("mUnavailable")))));
  }
  const hw = d.host || {};
  cartoes.push(card("⌬", t("mHardware"), null, h("div", {}, linha(t("mCores"), String(d.cpus || "—")), linha("CPU", hw.cpu_model || "—"), linha(t("mBoard"), hw.board || "—"),
    d.mem ? linha(t("hStat").mem, bytes(d.mem.total)) : null)));
  cartoes.push(card("⌂", t("mHost"), null, h("div", {}, linha(t("mName"), hw.name || "—"), linha(t("mSystem"), hw.os || "—"), linha("Kernel", hw.kernel || "—"), linha(t("mArch"), hw.arch || "—"),
    linha("Uptime", d.uptime ? tempoLongo(d.uptime) : "—"))));
  const mine = S.apps.filter((a) => a.installed), st = S.stack || {};
  cartoes.push(card("❖", t("mStack"), S.podman ? `Podman ${S.podman}` : null, h("div", { class: "mc-grid4" },
    ...[[t("tabApps"), mine.length], [t("mRunning"), st.running ?? "—"], [t("mStopped"), st.stopped ?? "—"], [t("mImages"), st.images ?? "—"], [t("mVolumes"), st.volumes ?? "—"], [t("mContainers"), st.containers ?? "—"]]
      .map(([r, v]) => h("div", { class: "mc-num" }, h("small", {}, r), h("b", {}, String(v)))))));
  const vencem = mine.filter((a) => a.trial);
  cartoes.push(card("⏲", t("wTrials"), t("mTrialsHint"), vencem.length ? h("div", {}, ...vencem.map((a) => linha(a.name, trialWhen(a.trial)))) : h("p", { class: "muted" }, t("mNoTrials"))));
  cartoes.push(card("⌫", t("wUnused"), t("mBiggest"), S.unused && S.unused.total
    ? h("div", {}, ...S.unused.images.map((i) => linha(String(i.name).replace(/^(docker\.io|ghcr\.io|lscr\.io|quay\.io)\//, ""), mib(i.size))),
      h("div", { class: "w-foot" }, h("span", { class: "muted" }, t("wUnusedTotal")(S.unused.total, mib(S.unused.rec))), h("button", { type: "button", class: "link", onclick: () => abrirArmazenamento("imgUnused") }, t("cleanOpen"))))
    : h("p", { class: "muted" }, S.unused ? t("mNoUnused") : t("working")), "wide"));
  fill(el, h("div", { class: "mcards" }, ...cartoes));
}

// "3 days 4 h", "5 h 12 min": how long, in the two biggest units.
function tempoLongo(seg) {
  const dias = Math.floor(seg / 86400), horas = Math.floor((seg % 86400) / 3600), min = Math.floor((seg % 3600) / 60);
  return dias ? `${dias} d ${horas} h` : horas ? `${horas} h ${min} min` : `${min} min`;
}

async function pollWidgets() {
  if (document.hidden || S.view !== "metrics") return;
  const pedidos = [api("/api/events").then((r) => { S.events = r.events; }), api("/api/stack").then((r) => { S.stack = r.stack; })];
  if (!S.unusedAt || Date.now() - S.unusedAt > 300000) {
    pedidos.push(api("/api/resources").then((r) => { S.unused = { images: (r.images || []).slice(0, 3), total: (r.images || []).length, rec: r.reclaimable || 0 }; S.unusedAt = Date.now(); }));
  }
  await Promise.allSettled(pedidos);
  for (const [chave, campo] of [["events", "events"], ["stack", "stack"], ["unused", "unused"]]) if (S[campo] !== undefined && S[campo] !== null) cacheGuardar(chave, S[campo]);
  renderMetrics();
}

const ORDENS_LOJA = ["name", "installed", "notinstalled", "category", "added", "update"];
const FILTROS_LOJA = { all: () => true, installed: (a) => a.installed, notinstalled: (a) => !a.installed };
const lojaMostrada = () => daLoja().filter((a) => (!S.group || groupOf(a) === S.group) && (FILTROS_LOJA[S.storeFilter] || FILTROS_LOJA.all)(a));
const ORDENS = ["name", "state", "recent", "cpu", "mem", "update"];
function renderHome() {
  const el = $("home");
  const filtrando = !!S.search.trim() || !!S.filter;
  if (S.view === "store" && !S.search.trim()) {
    const novos = !S.group && S.storeFilter === "all" ? daLoja().filter((a) => a.added && !a.deprecated).sort((x, y) => y.added - x.added).slice(0, 8) : [];
    const fila = h("div", { class: "row-scroll" }, ...novos.map(capaLoja));
    const rolar = (d) => () => fila.scrollBy({ left: d * fila.clientWidth * .9, behavior: "smooth" });
    const seg = (valor, atual, rotulo, ao) => h("button", { type: "button", "aria-pressed": String(valor === atual), onclick: () => ao(valor) }, rotulo);
    fill(el,
      novos.length ? h("div", {}, h("div", { class: "sect" }, t("sort_added"), h("span", { class: "rule" }),
        h("button", { type: "button", class: "arrow", "aria-label": t("scrollLeft"), onclick: rolar(-1) }, icone("chevron-left")),
        h("button", { type: "button", class: "arrow", "aria-label": t("scrollRight"), onclick: rolar(1) }, icone("chevron-right"))), fila) : null,
      h("div", { class: "sect" }, h("span", { class: "title-text" }, S.group || t("allApps")), h("small", {}, `(${lojaMostrada().length})`),
        h("div", { class: "seg", role: "group", "aria-label": t("filterLabel") },
          ...[["all", t("all")], ["installed", t("fInstalled")], ["notinstalled", t("fNot")]].map(([k, r]) => seg(k, S.storeFilter, r, (v) => { S.storeFilter = v; renderGrid(); }))),
        h("label", { class: "order" }, t("sortBy"), h("select", { "aria-label": t("sortBy"), onchange: (ev) => { S.storeOrder = ev.target.value; try { localStorage.setItem("qh-store-order", S.storeOrder); } catch (e) { /* session only */ } renderGrid(); } },
          ...ORDENS_LOJA.map((k) => h("option", { value: k, selected: S.storeOrder === k }, t(`sort_${k}`))))),
        h("span", { class: "rule" }),
        h("div", { class: "seg cols", role: "group", "aria-label": t("colsGroup") },
          ...[1, 2, 3].map((n) => h("button", { type: "button", "aria-pressed": String(S.storeCols === n), title: t("colsLabel")(n), "aria-label": t("colsLabel")(n),
            onclick: () => { S.storeCols = n; try { localStorage.setItem("qh-store-cols", String(n)); } catch (e) { /* session only */ } renderGrid(); } }, String(n))))));
    return;
  }
  if (S.view !== "apps" || !installed().length || filtrando) { fill(el); return; }
  const mine = installed();
  const recentes = (S.recent || []).map((id) => mine.find((a) => a.id === id)).filter(Boolean).slice(0, 8);
  const cats = [...new Set(mine.map(groupOf))].sort((x, y) => x.localeCompare(y, S.lang));
  let fila = el.querySelector && el.querySelector(".row-scroll[data-recentes]");       // the same row as before, so its covers (and the scroll) stay
  if (fila) reconciliar(fila, recentes.map(tile));
  else { fila = h("div", { class: "row-scroll", "data-recentes": "1" }); reconciliar(fila, recentes.map(tile)); }
  const rolar = (d) => () => fila.scrollBy({ left: d * fila.clientWidth * .9, behavior: "smooth" });
  fill(el,
    recentes.length ? h("div", {}, h("div", { class: "sect" }, t("recent"), h("span", { class: "rule" }),
      h("button", { type: "button", class: "arrow", "aria-label": t("scrollLeft"), onclick: rolar(-1) }, icone("chevron-left")),
      h("button", { type: "button", class: "arrow", "aria-label": t("scrollRight"), onclick: rolar(1) }, icone("chevron-right"))), fila) : null,
    h("div", { class: "sect" }, h("select", { class: "title-select", "aria-label": t("allApps"), onchange: (ev) => { S.cat = ev.target.value || null; renderGrid(); } },
        h("option", { value: "", selected: !S.cat }, t("allApps")), ...cats.map((c) => h("option", { value: c, selected: S.cat === c }, c))),
      h("small", {}, `(${mine.length})`), h("label", { class: "order" }, t("sortBy"),
      h("select", { "aria-label": t("sortBy"), onchange: (ev) => { S.order = ev.target.value; try { localStorage.setItem("qh-order", S.order); } catch (e) { /* session only */ } renderGrid(); } },
        ...ORDENS.map((k) => h("option", { value: k, selected: S.order === k }, t(`sort_${k}`))))), h("span", { class: "rule" })));
}

// An install made under an app the repository split (media-stack): said above everything, with the way to move it.
function renderLegacy() {
  const el = $("legacy"), achados = S.legacy || [];
  el.hidden = !achados.length;
  fill(el, ...achados.flatMap((x) => [
    h("b", {}, t("legacyTitle")(x.from, x.units.length)),
    h("p", { class: "muted" }, t("legacyBody")),
    h("button", { type: "button", onclick: () => jobWindow(t("legacyRunning"), () => api("/api/migrate", { from: x.from })) }, t("legacyButton"))]));
}

function renderGrid() {
  const metricas = S.view === "metrics";
  $("grid").hidden = metricas;
  $("home").hidden = metricas;
  $("metrics").hidden = !metricas;
  $("logs-page").hidden = S.view !== "logs";
  $("storage-page").hidden = S.view !== "storage";
  $("files-page").hidden = S.view !== "files";
  $("settings-page").hidden = S.view !== "settings";
  $("backups-page").hidden = S.view !== "backups";
  $("news-page").hidden = S.view !== "news";
  if (S.view === "news") { $("grid").hidden = true; $("home").hidden = true; $("empty").hidden = true; renderNews(); renderHead(); return; }
  if (S.view === "files" || S.view === "settings" || S.view === "backups") { $("grid").hidden = true; $("home").hidden = true; $("empty").hidden = true; renderHead(); return; }
  if (S.view === "storage") { $("grid").hidden = true; $("home").hidden = true; $("empty").hidden = true; if (!S.st.painted) renderStorage(); renderHead(); return; }
  if (S.view === "logs") { $("grid").hidden = true; $("home").hidden = true; $("empty").hidden = true; renderLogsPage(); renderHead(); return; }
  if (metricas) { $("empty").hidden = true; renderMetrics(); renderHead(); return; }
  renderLegacy();
  const q = S.search.trim().toLowerCase();
  const meus = S.view === "apps";
  const pool = meus ? installed().filter(FILTERS[S.filter] || (() => true)).filter((a) => !S.cat || groupOf(a) === S.cat)
                    : lojaMostrada();
  const shown = pool.filter((a) => matches(a, q));
  if (!meus) {
    const chave = { installed: (a) => (a.installed ? 0 : 1), notinstalled: (a) => (a.installed ? 1 : 0), category: () => 0,
      added: (a) => -(a.added || 0), update: (a) => (hasUpdate(a) ? 0 : 1) }[S.storeOrder] || (() => 0);
    shown.sort((x, y) => chave(x) - chave(y) || (S.storeOrder === "category" ? groupOf(x).localeCompare(groupOf(y), S.lang) : 0) || x.name.localeCompare(y.name, S.lang));
  }
  if (meus) {
    const uso = (a, k) => { const r = resources(a); return r ? r[k] : -1; };
    const chave = {
      state: (a) => ({ running: 0, paused: 1 }[runState(a)] ?? 2),
      recent: (a) => { const i = (S.recent || []).indexOf(a.id); return i < 0 ? 99 : i; },
      cpu: (a) => -uso(a, "cpu"), mem: (a) => -uso(a, "mem"), update: (a) => (hasUpdate(a) ? 0 : 1),
    }[S.order] || (() => 0);
    shown.sort((x, y) => chave(x) - chave(y) || x.name.localeCompare(y.name, S.lang));
  }
  if (q) shown.sort((x, y) => nomeBate(x, q) - nomeBate(y, q));       // stable: the chosen order stays inside each group
  $("grid").className = meus ? "apps" : "";
  if (meus) $("grid").removeAttribute("data-cols"); else $("grid").setAttribute("data-cols", String(S.storeCols));
  if (meus) reconciliar($("grid"), shown.map(tile));       // a cover that did not change stays where it is: the hover on it is not restarted
  else fill($("grid"), ...shown.map(storeCard));
  renderHome();
  renderHead();
  $("empty").hidden = shown.length > 0;
  if (!shown.length) {
    const semApps = meus && !installed().length && !q;
    fill($("empty"), semApps ? t("noneInstalled") : t("none"),
      semApps ? h("button", { type: "button", onclick: () => setView("store") }, t("goStore")) : null);
  }
}

function aplicarCatalogo(cat) {
  S.apps = cat.apps;
  S.rule = cat.access;
  S.podman = cat.podman;
  S.podmanRec = cat.podman_recommended;
  S.podmanOutdated = !!cat.podman_outdated;
  S.ociRuntime = cat.oci_runtime || "";
  S.legacy = cat.legacy || [];
  if (!S.view) {
    const hash = (location.hash || "").slice(1);
    S.view = ["apps", "store", "news", "metrics", "logs", "storage"].includes(hash) ? hash : (installed().length ? "apps" : "store");
    setTimeout(pollWidgets, 0);          // the cards of the Metrics page that come from the server, now that there is a view to draw them in
  }
}

function pintarTudo() {
  renderTabs();
  renderGroups();
  renderGrid();
  if (S.current && $("panel").open) renderPanel();
}

// The last session's answers, before anything is asked: the grid, the update marks and the numbers are there on the first paint.
function restaurar() {
  const cat = cacheLer(`catalog:${S.lang}`);
  if (!cat || !Array.isArray(cat.apps)) return;
  S.catJson = cacheTexto[`catalog:${S.lang}`];
  aplicarCatalogo(cat);
  const u = cacheLer("upd");
  if (u && u.upd) { S.upd = u.upd; S.checked = u.checked; S.updJson = cacheTexto.upd; }
  for (const [chave, campo] of [["stats", "stats"], ["host", "hostData"], ["events", "events"], ["stack", "stack"], ["unused", "unused"]]) {
    const v = cacheLer(chave);
    if (v !== null) S[campo] = v;
  }
  const arm = cacheLer("storage");              // the Storage page, too: a reload on it shows the last lists at once
  if (arm && Array.isArray(arm.images)) {
    Object.assign(S.st, { images: arm.images, vols: arm.vols, ctrs: arm.ctrs, redes: arm.redes || [], loaded: true, error: null });
    S.st.json = JSON.stringify([arm.images, arm.vols, arm.ctrs, arm.redes || []]);
  }
  if (S.hostData && typeof pushHist === "function") pushHist(S.hostData);       // the four numbers have a value before the first reading
  pintarTudo();
  if (S.checked) $("checked").textContent = `${t("checked")} ${new Date(S.checked * 1000).toLocaleTimeString(S.lang === "pt" ? "pt-BR" : "en")}`;
}

async function load() {
  const cat = await api(`/api/catalog?lang=${S.lang}`);
  const texto = JSON.stringify(cat);
  const igual = S.catJson === texto;
  S.catJson = texto;
  aplicarCatalogo(cat);
  cacheGuardar(`catalog:${S.lang}`, cat, texto);
  if (!igual || !S.pintado) pintarTudo();        // the same answer as the one on the screen: nothing to redraw
  S.pintado = true;
  loadUpdates(false);
  pollStats();
}

// Asked after the catalog, never before it: the grid does not wait on GitHub.
async function loadUpdates(refresh) {
  if (refresh || !S.checked) $("checked").textContent = t("checking");      // asking again in the background keeps the last time shown
  $("recheck").disabled = true;
  try {
    const u = await api(`/api/updates${refresh ? "?refresh=1" : ""}`);
    const novo = JSON.stringify(u.rows);
    S.upd = Object.fromEntries(u.rows.map((r) => [r.unit, r]));
    S.checked = u.checked;
    cacheGuardar("upd", { upd: S.upd, checked: S.checked });
    if (novo !== S.updJson) {
      S.updJson = novo;
      renderGroups();
      renderGrid();
      if (S.current && $("panel").open) renderPanel();
    }
  } catch (e) { /* the store works without it */ }
  finally {
    $("recheck").disabled = false;
    $("checked").textContent = S.checked
      ? `${t("checked")} ${new Date(S.checked * 1000).toLocaleTimeString(S.lang === "pt" ? "pt-BR" : "en")}`
      : "";
  }
}

// -- panel ------------------------------------------------------------------

// Two screens for an installed app: the manager (from My apps) and the store page (from the Store), where the only
// difference from an app that is not installed is Open in place of Install. `gerenciando` says which one is on.
const gerenciando = (a) => !!a.installed && S.panelMode !== "store";

function openPanel(id, mostrar = true, modo = "manage") {
  closeLogs();
  S.current = id;
  S.panelMode = modo;
  S.info = { disk: null, arch: null };       // asked per app, when its panel opens
  renderPanel();
  loadInfo(id);
  $("p-form").hidden = true;
  $("p-out").hidden = true;
  if ($("p-out")._visor) visorSaida("p-out").set("");
  $("p-log").hidden = true;
  $("p-log").open = false;
  $("p-progress").hidden = true;             // the previous app's steps must not show on this one
  S.tab = "resumo";
  for (const n of TABS) $("panel").classList.toggle(`tab-${n}`, n === "resumo");
  if (current()) renderCharts(current());
  setStatus(null);
  $("p-tech").open = false;
  $("p-clean").hidden = true;
  $("p-section").hidden = true;
  if (mostrar) $("panel").showModal();
}

const current = () => S.apps.find((a) => a.id === S.current);


// Disk and architecture are not in the catalog: they cost a walk of the volumes
// and a registry lookup, so they are asked for when someone opens the panel.
// The links at the end of an app's store page, each named by what it is: the project's site, its repository, the
// documentation, a live demo, a video. They come from the manifest (website, source, docs, demo, video).
function renderStoreLinks(a) {
  const gh = a.source && /^https:\/\/github\.com\//.test(a.source);
  const itens = [["lkSite", a.website], [gh ? "lkRepoGh" : "lkRepo", a.source], ["lkDocs", a.docs], ["lkDemo", a.demo], ["lkVideo", a.video]]
    .filter(([, url]) => url);
  $("p-project").hidden = !itens.length;
  fill($("p-project"), ...(itens.length ? [h("div", { class: "linklist" },
    ...itens.map(([k, url]) => h("div", { class: "kv" }, h("span", {}, t(k)),
      h("a", { href: url, target: "_blank", rel: "noopener noreferrer" }, url.replace(/^https:\/\//, "").replace(/\/$/, "")))))] : []));
}

async function loadInfo(id) {
  const a = current();
  const pedidos = [];
  if (gerenciando(a)) pedidos.push(api(`/api/disk?app=${encodeURIComponent(id)}`).then((d) => { S.info.disk = d; }));
  pedidos.push(api(`/api/arch?app=${encodeURIComponent(id)}`).then((d) => { S.info.arch = d; }));
  if (!gerenciando(a)) renderStoreLinks(a);
  else api(`/api/links?app=${encodeURIComponent(id)}`).then(({ links }) => {
    if (S.current !== id) return;
    const site = a.website && !links.some((l) => l.url === a.website) ? [{ kind: "project", url: a.website }] : [];
    fill($("p-project"), ...site.concat(links).map((l) =>
      h("a", { href: l.url, target: "_blank", rel: "noopener noreferrer" }, `${t("link")[l.kind]} ↗`)));
  }).catch(() => {});
  if (gerenciando(a)) fill($("p-project"));
  renderInfo();
  await Promise.allSettled(pedidos);
  if (S.current === id && $("panel").open) renderInfo();
}

const dataCurta = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString(S.lang === "pt" ? "pt-BR" : "en-US", { day: "numeric", month: "short", year: "numeric" });

// What an app needs besides itself, for its card: the other apps whose network it joins and the containers its stack
// brings (a database, a cache). The tailnet proxy is not in it: with the network set to local only it is stopped and the
// app still works, so it is a way to reach the app, shown as Access. An app made of alternatives has no such list.
function requer(a) {
  if (a.units.some((u) => u.only_unit)) return null;
  const apps = (a.depends || []).filter((id) => id !== "tsdproxy").map((id) => { const x = S.apps.find((y) => y.id === id); return x ? x.name : id; });
  const prefixo = `${a.id}-`;
  const partes = a.units.filter((u) => u.unit !== a.main_unit && u.unit.startsWith(prefixo))
    .map((u) => { const n = u.unit.slice(prefixo.length).replace(/-/g, " "); return n.charAt(0).toUpperCase() + n.slice(1); });
  const todos = [...apps, ...partes];
  return todos.length ? todos.join(", ") : null;
}

// The card beside an app in the store: what is known before installing it. The size and the architectures come from
// the registry (asked when the panel opens), so this is painted again when they arrive. Memory is not here: nobody
// publishes it, and a made-up number is worse than none.
// Only the exception is worth a row: an app that insists on HTTPS needs the tailnet (the same line would otherwise read the
// same on every app).
const acesso = (a) => (a.requires_https ? t("accessTailnetHttps") : null);

function renderFacts() {
  const a = current(), caixa = S.factsEl;
  if (!a || !caixa) return;
  const info = S.info || {}, arq = info.arch || {};
  const ordem = ["amd64", "arm64", "arm", "386"];
  const roda = (arq.runs || a.architectures || []).map((x) => x.replace(/^linux\//, ""));   // the registry's answer, else what the manifest says
  const todas = [...ordem.filter((x) => roda.includes(x)), ...roda.filter((x) => !ordem.includes(x)).sort()];   // the usual ones first, then the rest
  const principal = a.units.find((u) => u.unit === a.main_unit) || a.units[0];
  const v = principal && tagOf(principal.image), versao = arq.version || (v && v !== "latest" ? v : null);   // the project's latest release, else the tag the unit pins
  const fato = (k, v) => v ? h("div", { class: "kv" }, h("span", {}, t(k)), h("span", {}, v)) : null;
  fill(caixa,
    fato("factCategory", a.group && (a.group[S.lang] || a.group.en)),
    fato("factAuthor", a.author),
    fato("factLicense", a.license),
    fato("factSize", arq.download ? `${sizeOf(arq.download)}` : null),
    fato("factArch", roda.length ? todas.join(", ") : null),
    fato("factVersion", versao),
    fato("factUpdated", arq.updated ? dataCurta(arq.updated) : null),
    fato("factRequires", requer(a)),
    fato("factAccess", acesso(a)),
    a.tags && a.tags.length ? h("div", { class: "kv tags-kv" }, h("span", {}, t("factTags")),
      h("span", { class: "tag-chips" }, ...a.tags.map((x) => h("button", { type: "button", class: "tag tag-chip", title: t("tagSearch"), onclick: () => buscarTag(x) }, x[S.lang] || x.en)))) : null);
}
// A tag chip searches the store for that tag: the panel closes and the list shows the apps that carry it.
function buscarTag(x) {
  const termo = x[S.lang] || x.en;
  $("panel").close();
  if (S.view !== "store") setView("store");
  $("search").value = termo;
  S.search = termo;
  renderGrid();
}

function renderInfo() {
  const a = current(), info = S.info || {};
  if (!a) return;
  // No CPU or memory here: the Resources screen and the top bar have them, and a store page is not a monitor.
  const partes = [];
  if (gerenciando(a)) partes.push(`${t("disk")} ${info.disk ? (info.disk.bytes === null ? "—" : mib(info.disk.bytes)) : t("counting")}`);
  if (a.units.some((u) => u.installed && u.override)) partes.push(t("customizedBadge"));
  if (a.units.some((u) => u.installed && u.pending)) partes.push(t("pendingBadge"));
  const arq = info.arch;
  if (gerenciando(a) && arq && arq.runs && arq.runs.length) partes.push(`${t("runsOn")} ${arq.runs.join(", ")}`);
  renderFacts();
  const sem = arq ? arq.units.filter((u) => u.ok === false).map((u) => u.unit) : [];
  fill($("p-info"),
    partes.join(" · "),
    sem.length ? h("span", { class: "note" }, " ", t("noArm")(arq.host, sem.join(", "))) : null);
}

// The page before the install: what the app brings (its containers, the optional ones marked with what switches them on)
// and what the install will ask or decide, with the defaults.
function renderContents(a) {
  const caixa = $("p-contents");
  caixa.hidden = true;
  if (!a || gerenciando(a) || a.installed) return;
  const todas = [...(a.units || []), ...(a.off_units || [])];
  const unidades = [...todas.filter((u) => u.unit === a.main_unit), ...todas.filter((u) => u.unit !== a.main_unit)];
  const ops = a.options || [];
  const ligadaPor = (u) => {      // [option, value] pairs that name the unit
    const r = [];
    for (const o of ops) for (const v of o.values) if ((v.units || []).includes(u.unit)) r.push([o, v]);
    return r;
  };
  const nome = (u) => {
    if (u.unit === a.main_unit) return a.name;
    const ti = u.title && (typeof u.title === "object" ? (u.title[S.lang] || u.title.en) : u.title);
    if (ti) return ti;
    const base = u.unit.replace(new RegExp(`^${a.id}-?`), "") || a.name;
    return base.charAt(0).toUpperCase() + base.slice(1).replace(/-/g, " ");
  };
  const imagem = (u) => (/\.build$/.test(u.image || "") ? t("contBuilt") : String(u.image || "").replace(/^(docker\.io|ghcr\.io|quay\.io|lscr\.io)\//, "").replace(/^library\//, ""));
  const linhas = unidades.map((u) => {
    const por = ligadaPor(u);
    const padrao = por.some(([o, v]) => v.value === o.default);
    return h("div", { class: "cont-row" },
      h("span", { class: "cont-name" }, nome(u)),
      u.unit === a.main_unit ? h("span", { class: "tag" }, t("contMain")) : null,
      u.optional ? h("span", { class: `tag ${padrao ? "" : "off"}` }, padrao ? t("contOptOn") : t("contOptOff")) : null,
      h("span", { class: "muted cont-img" }, imagem(u)));
  });
  const ajustes = [];
  for (const o of ops) {
    const padrao = o.values.find((v) => v.value === o.default) || o.values[0];
    ajustes.push(h("div", { class: "cont-set" }, h("span", {}, askText(o.question)),
      h("span", { class: "muted" }, `${t("contDefault")}: ${askText(padrao.label)}`)));
  }
  for (const v of (a.asks && a.asks.vars) || []) {
    const rot = v.field && v.field.label ? (v.field.label[S.lang] || v.field.label.en) : v.name;
    ajustes.push(h("div", { class: "cont-set" }, h("span", {}, rot), h("span", { class: "muted" }, v.default ? `${t("contDefault")}: ${v.default}` : "")));
  }
  for (const m of (a.asks && a.asks.secrets) || []) {
    const rot = m.field && m.field.label ? (m.field.label[S.lang] || m.field.label.en) : m.secret;
    ajustes.push(h("div", { class: "cont-set" }, h("span", {}, rot), h("span", { class: "muted" }, t("contManual"))));
  }
  if (a.secrets_generated) ajustes.push(h("div", { class: "cont-set" }, h("span", { class: "muted" }, t("contGenerated")(a.secrets_generated))));
  if (!linhas.length && !ajustes.length) return;
  caixa.hidden = false;
  fill(caixa, h("h3", {}, t("contTitle")),
    linhas.length ? h("div", { class: "cont-list" }, h("strong", {}, t("contContainers")(linhas.length)), ...linhas) : null,
    ajustes.length ? h("div", { class: "cont-list" }, h("strong", {}, t("contSettings")), ...ajustes) : null);
}

function stateClass(v) {
  if (v === "paused") return "warn";
  if (["active", "healthy", "up"].includes(v)) return "ok";
  if (["failed", "unhealthy", "down", "inactive"].includes(v)) return "bad";
  if (v === "changed" || v === "duplicated") return "warn";
  return null;
}

// The manager of an installed app is split by what you are doing: Summary (what it is and how it runs), Configure,
// Files, Backups, History. Files and History are screens of their own and open over the panel.
const TABS = ["resumo", "config", "env", "files", "backups", "history"];

// A container's own page (logs, console, credentials) opens over the overview, which steps out of the way: no overview blocks under it.
function emSecao(abrir) {
  S.tab = "unit";
  for (const n of TABS) $("panel").classList.remove(`tab-${n}`);
  $("p-form").hidden = true;
  clearInterval(S.chartTimer); S.chartTimer = null;
  const a = current();
  if (a) renderPanelTabs(a);
  return abrir();
}

// The name of a container in words: the title the app gives it, else what follows the app's name in its unit's.
function nomeUnid(a, u) {
  if (u.unit === a.main_unit) return a.name;
  const ti = u.title && (typeof u.title === "object" ? (u.title[S.lang] || u.title.en) : u.title);
  if (ti) return ti;
  const base = u.unit.replace(new RegExp(`^${a.id}-?`), "") || a.name;
  return base.charAt(0).toUpperCase() + base.slice(1).replace(/-/g, " ");
}

// The Customize sheet opened at one of its sections (the side navigation links straight to them).
async function abrirPersonalizar(a, aba, unit = null) {
  await showCustom(a, unit);
  const b = document.querySelector(`.cust-secs button[data-sec="${aba}"]`);
  if (b) b.click();
}

// The side navigation of an installed app: its containers (a dot for the state, a tooltip with what each is) and its pages.
function renderPanelTabs(a) {
  const barra = $("p-tabs");
  barra.hidden = !gerenciando(a);
  $("p-danger").hidden = !gerenciando(a);
  if (!gerenciando(a)) { fill(barra); fill($("p-danger")); return; }
  const item = (chave, rotulo, acao, ligado = S.tab === chave) =>
    h("button", { type: "button", role: "tab", class: "tab" + (ligado ? " on" : ""), "aria-selected": String(ligado), onclick: acao }, rotulo);
  const unidades = a.units.filter((u) => u.installed);
  const dica = (u) => `${nomeUnid(a, u)} · ${u.service || "—"} · ${String(u.installed_image || u.image || "").replace(/^(docker\.io|ghcr\.io|quay\.io|lscr\.io)\//, "")}`
    + (u.optional ? ` · ${t("contOptOn").split(" · ")[0]}` : "") + (u.pending ? ` · ${t("pendingBadge")}` : "");
  const containers = unidades.length > 1 ? h("div", { class: "side-sec" }, h("small", { class: "side-title" }, t("sideContainers")),
    ...unidades.map((u) => h("button", { type: "button", class: "side-ctr", title: dica(u), "aria-label": dica(u), onclick: () => emSecao(() => (u.db ? showDbCreds(u.unit) : showLogs(u.unit))) },
      h("span", { class: `dot ${stateClass(u.service) || ""}` }), h("span", { class: "side-name" }, nomeUnid(a, u)),
      u.db ? h("span", { class: "tag side-kind" }, u.db.kind.toUpperCase()) : null))) : null;
  const secoes = { acesso: t("secAcesso"), dados: t("secDados"), recursos: t("secRecursos"), avancado: t("secAvancado") };
  const nav = h("div", { class: "side-sec" }, h("small", { class: "side-title" }, t("sideApp")),
    item("resumo", t("tabOverview"), () => setTab("resumo")),
    item("config", t("tabConfig"), () => setTab("config")),
    a.has_env ? item("env", t("sideEnv"), () => setTab("env")) : null,
    ...Object.entries(secoes).map(([k, r]) => item(`c-${k}`, r, () => abrirPersonalizar(a, k), false)),
    a.has_data ? item("files", `${t("files")} ↗`, () => setTab("files")) : null,
    item("backups", t("backups"), () => setTab("backups")),
    item("history", t("history"), () => setTab("history")));
  fill(barra, containers, nav);
  fill($("p-danger"),
    h("span", {}, t("removeHint")),
    h("button", { type: "button", class: "danger", onclick: () => plan("remove") }, t("remove")));
}

function setTab(k) {
  const a = current();
  if (k === "files") { $("panel").close(); openFiles(a.id); return; }
  if (k === "history") { const u = mainUnit(a); if (u) showHistory(u.unit); return; }
  S.tab = k;
  const p = $("panel");
  for (const n of TABS) p.classList.toggle(`tab-${n}`, n === k);
  $("p-form").hidden = true;
  if (k !== "resumo") { clearInterval(S.chartTimer); S.chartTimer = null; }
  if (k === "resumo") { $("p-section").hidden = true; renderCharts(a); }
  else if (k === "backups") showBackups(a);
  else if (k === "config") showConfigTab(a);
  else if (k === "env") showEnv(a);
  renderPanelTabs(a);
}

// The last backups of an app and the button to make one, in the card of its data (the Backups tab has the whole list).
function cartaoBackups(a) {
  const lista = h("div", { class: "cfg-bks" });
  const cartao = h("div", { class: "cust-group" }, h("h4", {}, t("backups")), lista,
    h("div", { class: "row" },
      h("button", { type: "button", class: "ghost", onclick: () => { $("custom").close(); setTab("backups"); plan("backup"); } }, t("bkCardNow")),
      h("button", { type: "button", class: "link", onclick: () => { $("custom").close(); setTab("backups"); } }, t("bkCardAll"))));
  api(`/api/backups?app=${encodeURIComponent(a.id)}`).then((b) => {
    const poucos = (b.backups || []).slice(0, 3);
    fill(lista, ...(poucos.length ? poucos.map((x) => h("div", { class: "cfg-bk" },
      h("span", {}, new Date(x.date * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en")), h("span", { class: "muted" }, tamanho(x.size))))
      : [h("p", { class: "muted" }, t("bkCardNone"))]));
  }).catch(() => fill(lista, h("p", { class: "muted" }, t("bkCardNone"))));
  return cartao;
}

// What can be changed on an installed app, one row each; picking one opens its own editor in this same place.
function showConfigTab(a) {
  const caixaBk = h("div", { class: "cfg-bks" });
  const linha = (titulo, dica, acao) => h("div", { class: "cfg-row" },
    h("button", { type: "button", class: "ghost", onclick: acao }, titulo), h("span", { class: "muted" }, dica));
  section(
    ...(a.has_env ? [linha(t("configure"), t("cfgEnvHint"), () => showEnv(a))] : []),
    ...(a.has_login ? [linha(t("login"), t("cfgLoginHint"), () => showLogin(a))] : []),
    linha(t("customize"), t("cfgCustomHint"), () => showCustom(a)),
    linha(t("expBtn"), t("cfgExportHint"), () => showCustom(a, null, false, null, null, true)),
    ...a.units.filter((u) => u.installed && u.pending).map((u) => h("div", { class: "cfg-row pending-row" },
      h("button", { type: "button", onclick: () => follow(() => api("/api/custom/commit", { unit: u.unit })) }, `${t("pendingApply")} · ${u.unit}`),
      h("button", { type: "button", class: "ghost", onclick: () => follow(() => api("/api/custom/discard", { unit: u.unit })) }, t("pendingDiscard")),
      h("span", { class: "muted" }, t("cfgPendingHint")))),
    ...(!a.instance_of && !a.deprecated && !a.units.some((u) => u.only_unit)
      ? [linha(t("newInstance"), t("cfgInstanceHint"), () => { S.current = a.id; showInstanceSheet(a); })] : []),
    h("h4", { class: "cfg-bk-title" }, t("backups")), caixaBk);
  api(`/api/backups?app=${encodeURIComponent(a.id)}`).then((b) => {
    const poucos = b.backups.slice(0, 5);
    fill(caixaBk, ...(poucos.length ? poucos.map((x) => h("div", { class: "cfg-bk" },
        h("span", {}, new Date(x.date * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en")), h("span", { class: "muted" }, tamanho(x.size)),
        h("a", { class: "button ghost", href: `/api/backup/file?app=${encodeURIComponent(a.id)}&file=${encodeURIComponent(x.file)}`, download: x.file }, `⬇ ${t("download")}`),
        h("button", { type: "button", onclick: () => { setTab("backups"); plan("restore", x.file); } }, t("restoreAction"))))
      : [h("p", { class: "muted" }, t("noBackups"))]),
      h("div", { class: "row" }, h("button", { type: "button", class: "ghost", onclick: () => { setTab("backups"); plan("backup"); } }, t("backupNow")),
        b.backups.length > poucos.length ? h("button", { type: "button", class: "ghost", onclick: () => setTab("backups") }, t("backupsSeeAll")(b.backups.length)) : null));
  }).catch(() => {});
}

// The lightbox: one screenshot large, with arrows (and the arrow keys) to walk through them. Esc, the ✕ or a click outside close it.
function openLightbox(urls, i) {
  S.lb = { urls, i };
  paintLightbox();
  if (!$("lightbox").open) $("lightbox").showModal();
}

function paintLightbox() {
  const { urls, i } = S.lb;
  $("lb-img").src = urls[i];
  $("lb-count").textContent = `${i + 1} / ${urls.length}`;
  $("lb-prev").hidden = $("lb-next").hidden = urls.length < 2;
}

function lightboxGo(passo) {
  if (!S.lb) return;
  S.lb.i = (S.lb.i + passo + S.lb.urls.length) % S.lb.urls.length;
  paintLightbox();
}

// A pill with a small arrow inside: the main part acts at once, the arrow opens a menu of the other ways. `principal` is
// the element of the main part (a button or a link); `itens` are [label, action].
function splitButton(principal, itens, rotuloSeta) {
  const menu = h("div", { class: "split-menu", role: "menu" },
    ...itens.map(([rotulo, acao]) => h("button", { type: "button", role: "menuitem", onclick: acao }, rotulo)));
  menu.hidden = true;
  const seta = h("button", { type: "button", class: "split-arrow", "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": rotuloSeta,
    onclick: (ev) => {
      ev.stopPropagation();
      menu.hidden = !menu.hidden;
      seta.setAttribute("aria-expanded", String(!menu.hidden));
      if (!menu.hidden) document.addEventListener("click", () => { menu.hidden = true; seta.setAttribute("aria-expanded", "false"); }, { once: true });
    } });
  return h("div", { class: "split" }, principal, seta, menu);
}

// On the store page of an installed app: Open (a pill with an arrow) whose menu makes another instance of it. An app that
// cannot be instanced, or has no address, gets the part it can.
function novaInstancia(a, abrir) {
  const pode = !a.instance_of && !a.deprecated && !a.units.some((u) => u.only_unit);
  const abre = abrir ? h("a", { class: "btn split-main", href: abrir, target: "_blank", rel: "noopener noreferrer" }, t("open")) : null;
  const vias = abre ? opcoesAbrir(a).map(([rotulo, url]) => [`${t("openVia")} ${rotulo.toLowerCase()} — ${url.replace(/^https?:\/\//, "").replace(/\/$/, "")}`, () => window.open(url, "_blank", "noopener")]) : [];
  if (!pode) return abre ? (vias.length ? splitButton(abre, vias, t("openVia")) : abre) : h("span", {});
  const nova = () => { S.current = a.id; showInstanceSheet(a); };
  if (!abre) return h("button", { type: "button", class: "split-main", onclick: nova }, t("newCustomInstall").replace("…", ""));
  return splitButton(abre, [...vias, [t("newCustomInstall"), nova]], t("newCustomInstall").replace("…", ""));
}

// What's new: the latest release of the project as GitHub publishes it, on the store screen (the manager's screen has the update notes). Asked
// once the screen is up, so a slow GitHub never holds the panel; the answer is dropped when the person has moved to another app.
const NOVIDADES = {};
async function novidades(a) {
  const caixa = $("p-new");
  caixa.hidden = true;
  if (gerenciando(a)) return;
  const mostra = (r) => {
    if (!r || !r.tag || current().id !== a.id) return;
    const corpo = h("div", { class: "md" }, r.body ? md(r.body) : "—");
    const mais = h("button", { type: "button", class: "link" }, t("relMore"));
    mais.onclick = () => { const aberto = caixa.classList.toggle("open"); mais.textContent = aberto ? t("relLess") : t("relMore"); };
    fill(caixa, h("h4", {}, t("whatsNew")), h("p", { class: "rel-meta" }, `${t("relOn")(r.tag, r.date)}${r.name && r.name !== r.tag ? ` — ${r.name}` : ""}`), corpo,
      h("div", { class: "rel-links" }, mais, r.url && h("a", { href: r.url, target: "_blank", rel: "noopener noreferrer" }, `${t("relGithub")} ↗`)));
    caixa.classList.remove("open");
    caixa.hidden = false;
    corpo.classList.toggle("cut", corpo.scrollHeight > corpo.clientHeight + 4);
    mais.hidden = !corpo.classList.contains("cut");
  };
  if (a.id in NOVIDADES) return mostra(NOVIDADES[a.id]);
  try { const r = (await api(`/api/whatsnew?app=${encodeURIComponent(a.id)}`)).release; NOVIDADES[a.id] = r; mostra(r); }
  catch (e) { /* no notes to show: the section stays out */ }
}

function renderPanel() {
  const a = current();
  $("p-icon").src = a.icon || "";
  decoratePlate($("p-plate"), a, $("p-icon"));
  logoEscuro($("p-plate"), a, $("p-icon"));
  $("p-name").textContent = a.name;
  $("p-meta").textContent = [gerenciando(a) ? runDot(a)[1] : "", (a.group && a.group[S.lang]) || "", gerenciando(a) ? a.author : ""].filter(Boolean).join(" · ");   // the store card has the developer
  // Two screens for one app. The store's (not installed) is about the app itself and about installing it: the long
  // description and the screenshots. The manager's (installed) is about running it: the short description, no screenshots.
  $("panel").classList.toggle("manage", gerenciando(a));
  $("panel").classList.toggle("store", !gerenciando(a));     // the store screen: content on the left, a card with Install on the right
  const sobre = !gerenciando(a) && a.about && (a.about[S.lang] || a.about.en);
  const deInst = a.instance_of ? ` — ${t("instanceOf")(a.instance_of)}` : "";
  $("p-desc").textContent = plain(sobre || a.description[S.lang] || a.description.en)
    + deInst;

  renderSvc(a);
  // Images the project hosts (app.json, screenshots): a strip with an arrow on each side (no scrollbar); a click opens
  // the lightbox. The link stays a real one, so a middle click still opens the image in a tab.
  const fotos = a.screenshots || [];
  const faixa = h("div", { class: "shots" }, ...fotos.map((u, i) =>
    h("a", { href: u, target: "_blank", rel: "noopener noreferrer", "aria-label": `${t("shots")} ${i + 1}`,
             onclick: (ev) => { ev.preventDefault(); openLightbox(fotos, i); } },
      h("img", { src: u, alt: "", loading: "lazy", referrerpolicy: "no-referrer" }))));
  const seta = (dir, rotulo) => h("button", { type: "button", class: `g-arrow ${dir < 0 ? "g-left" : "g-right"}`, "aria-label": rotulo,
    onclick: () => faixa.scrollBy({ left: dir * Math.max(200, faixa.clientWidth * 0.8), behavior: "smooth" }) });
  const esq = seta(-1, t("lbPrev")), dir = seta(1, t("lbNext"));
  const setas = () => {      // an arrow shows only where there is more to see
    const fim = faixa.scrollWidth - faixa.clientWidth - 2;
    esq.hidden = !(faixa.scrollLeft > 2);
    dir.hidden = !(faixa.scrollLeft < fim);
  };
  faixa.addEventListener("scroll", setas);
  fill($("p-shots"), faixa, esq, dir);
  setTimeout(setas, 60); setTimeout(setas, 600);       // after the images give the strip its width
  $("p-shots").hidden = gerenciando(a) || !(a.screenshots || []).length;
  novidades(a);

  const instaladas = new Set(a.units.filter((u) => u.installed).map((u) => u.unit));
  // With a single address the primary "Open" button already goes there; the list is for stacks with several.
  fill($("p-links"), ...a.web
    .filter((w) => a.web.length > 1 && instaladas.has(w.unit) && urlDaRegra(a, w))
    .map((w) => h("a", { href: urlDaRegra(a, w), target: "_blank", rel: "noopener noreferrer" },
      `${t("open")} ${a.web.length > 1 ? w.unit : ""}`.trim() + " ↗")));

  const linhas = a.units.filter((u) => u.installed);
  $("p-units").hidden = !linhas.length;
  $("p-tech").hidden = !gerenciando(a);          // the units table has nothing to say before the install
  fill($("p-units"), 
    h("tr", {}, ...["unit", "service", "container", "installedTag", "upstream", "repo", ""]
      .map((k) => h("th", {}, k ? t(k) : ""))),
    ...linhas.map((u) => h("tr", {},
      h("td", {}, u.unit),
      h("td", { class: stateClass(u.service) }, u.service || "—"),
      h("td", { class: stateClass(u.container) }, u.container || "—"),
      h("td", {}, tagOf(u.installed_image)),
      h("td", { class: upstreamCell(u)[0] || null }, upstreamCell(u)[1]),
      h("td", { class: u.drift ? stateClass(u.drift) : "ok" }, `${u.templated ? t("pinnedOnHost") : tagOf(u.image)} · ${t(u.drift || "synced")}`),
      h("td", {},
        ...(u.service === "active" ? ["restart", "stop"] : ["start"]).map((v) =>
          h("button", { type: "button", class: "ghost", onclick: () => unitVerb(u.unit, v) }, t(v))),
        h("button", { type: "button", class: "ghost", onclick: () => showLogs(u.unit) }, t("logs")),
        u.service === "active" && (u.container || "—") !== "—"
          ? h("button", { type: "button", class: "ghost", onclick: () => showConsole(u.unit) }, t("console")) : null,
        (u.container || "—") !== "—" ? h("button", { type: "button", class: "ghost", onclick: () => showHealth(u.unit) }, t("hTab")) : null,
        (u.container || "—") !== "—" ? h("button", { type: "button", class: "ghost", onclick: () => showRuntime(u.unit) }, t("rtTab")) : null,
        u.service === "active" ? forceButton(u.unit, "force-restart", "forceRestart") : null,
        u.service === "active" ? forceButton(u.unit, "force-stop", "forceStop") : null))));

  // The reason, where it is read; and a service that is discontinued is not offered for install.
  const motivo = depReason(a);
  const trial = gerenciando(a) && a.trial ? t("trialEnds")(trialWhen(a.trial), a.trial.purge) : null;
  const caidas = a.units.filter((u) => u.installed && u.failure && !u.stopped);
  $("p-fail").hidden = !caidas.length;
  fill($("p-fail"), ...caidas.map((u) => h("p", {}, failText(u))));
  const mudaram = gerenciando(a) ? a.units.filter((u) => u.installed && u.drift === "changed") : [];
  $("p-drift").hidden = !mudaram.length;
  if (mudaram.length) showDrift(a, mudaram);
  const vencidos = gerenciando(a) ? (a.secret_alerts || []) : [];
  $("p-secret").hidden = !vencidos.length;
  fill($("p-secret"), ...(vencidos.length ? secretAlert(a, vencidos) : []));
  const velho = a.podman_too_old ? t("podmanOld")(a.min_podman, S.podman) : null;
  // What to do at the first run and what is odd about the app: the notes that live beside its unit (no README per app).
  const notas = a.notes && (a.notes[S.lang] || a.notes.en);
  $("p-notes").hidden = !notas;
  $("p-notes-title").textContent = t("notes");
  fill($("p-notes-body"), ...(notas ? md(notas) : []));
  // What the unit asks for beyond its own container, read from the unit itself: seen before the click.
  const perms = a.permissions || [];
  // The install options, read-only once chosen.
  const ops = gerenciando(a) ? (a.options || []) : [];
  $("p-options").hidden = !ops.length;
  fill($("p-options"), ...(ops.length ? [h("strong", {}, t("optionsTitle"))] : []),
    ...ops.map((o) => h("div", {}, `${askText(o.question)} ${askText((o.values.find((v) => v.value === o.chosen) || {}).label) || o.chosen}`)),
    ...(ops.length && a.options_locked ? [h("div", { class: "muted" }, t("optionLocked"))] : []));
  // Files the app makes for its clients (the any-sync client config): one click to download from the app's own data folder.
  const baixas = gerenciando(a) && a.installed ? (a.downloads || []) : [];
  $("p-downloads").hidden = !baixas.length;
  fill($("p-downloads"), ...(baixas.length ? [h("strong", {}, t("downloadsTitle"))] : []),
    ...baixas.map((b) => h("div", { class: "dl-row" },
      h("a", { class: "button dl-btn", href: `/api/files/download?path=${encodeURIComponent(`${a.id}/${b.file}`)}`, download: "" }, `⬇ ${b.label[S.lang] || b.label.en}`),
      b.hint && (b.hint[S.lang] || b.hint.en) ? h("span", { class: "muted" }, b.hint[S.lang] || b.hint.en) : null)));
  renderContents(a);
  if (!S.tab || S.tab === "resumo" || !gerenciando(a)) renderCharts(a);
  $("p-perms").hidden = !perms.length;
  fill($("p-perms"), ...(perms.length ? [h("strong", {}, t("permsTitle"))] : []),
    ...perms.map((p) => h("div", { class: `perm perm-${p.kind}` },
      t("perm")[p.kind] + (p.kind === "devices" || p.kind === "capabilities" ? `: ${p.items.join(", ")}` : ""))));
  // Over plain HTTP (the local-only rule or exception) an app that needs HTTPS breaks silently.
  const httpsRisco = a.requires_https && (a.access.exception || S.rule) === "local";
  $("p-notice").hidden = !motivo && !trial && !velho && !httpsRisco;
  if (motivo) $("p-notice").textContent = `${t("deprecatedNote")} ${motivo}${a.installed ? "" : ` ${t("noInstall")}`}`;
  else if (velho) $("p-notice").textContent = velho;
  else if (httpsRisco) $("p-notice").textContent = t("httpsWarn");
  else if (trial) $("p-notice").textContent = trial;
  // The thing most people came for goes first and is the loudest: open the app.
  const abrir = a.installed ? openUrl(a) : null;
  const botaoAbrir = () => {
    const ops = opcoesAbrir(a);
    if (!abrir) return null;
    const link = h("a", { class: ops.length ? "btn split-main" : "btn", href: abrir, target: "_blank", rel: "noopener noreferrer" }, t("open"));
    return ops.length ? splitButton(link, ops.map(([rotulo, url]) => [`${t("openVia")} ${rotulo.toLowerCase()} — ${url.replace(/^https?:\/\//, "").replace(/\/$/, "")}`, () => window.open(url, "_blank", "noopener")]), t("openVia")) : link;
  };
  // Saved changes the container does not use yet: the main button of the bar, as "Deploy" is in Easypanel.
  const pendente = gerenciando(a) ? a.units.find((u) => u.installed && u.pending) : null;
  const botoesPendente = pendente ? [h("div", { class: "pending-strip" }, h("span", {}, t("pendingNote")),
    h("button", { type: "button", class: "pending-apply", title: t("cfgPendingHint"), onclick: () => follow(() => api("/api/custom/commit", { unit: pendente.unit })) }, t("pendingApply")),
    h("button", { type: "button", class: "ghost", onclick: () => follow(() => api("/api/custom/discard", { unit: pendente.unit })) }, t("pendingDiscard")))] : [];
  const acoes = gerenciando(a) ? [botaoAbrir(), ...botoesPendente, controls(a)].filter(Boolean)
    : a.installed ? [novaInstancia(a, abrir)]       // the store page of an installed app: Open, and the arrow for another copy
    : [];
  if (!a.installed) {
    if (!a.deprecated) {
      const deps = needs(a);
      // One button that installs; the arrow opens the install that needs a say first.
      acoes.push(splitButton(
        h("button", { type: "button", class: "split-main", onclick: () => instalar(a.id) },
          deps.length ? t("installWith")(deps.map((x) => x.name).join(", ")) : t("install")),
        [[S.preCustom[a.id] || S.preUnit[a.id] ? `${t("installCustom")} ✓` : t("installCustom"), () => showCustom(a, null, true)]],
        t("installMore")));
    }
  }
  else if (gerenciando(a)) {
    // One update button, and only when there is something to update: a newer
    // upstream release than what runs (bump the repository if it is behind
    // too, then update — the bump is a no-op when the repository already has
    // it), or a repository that changed since the install (update). Its label
    // says where it goes, and clicking it does it — no plan, no Confirm.
    const novo = behind(a)[0];
    const mudou = a.units.find((u) => u.installed && u.drift);
    if (novo)
      acoes.push(h("button", { type: "button", onclick: () => updateNow("upgrade") },
        t("upgradeTo")(S.upd[novo.unit].there)));
    else if (mudou) {
      const alvo = !mudou.templated && tagOf(mudou.image) !== tagOf(mudou.installed_image) ? tagOf(mudou.image) : null;
      acoes.push(h("button", { type: "button", onclick: () => updateNow("update") },
        alvo ? t("upgradeTo")(alvo) : t("update")));
    }
    if (a.trial)
      acoes.push(h("button", { type: "button", onclick: () => keepTrial() }, t("trialKeep")));
    if (a.has_data && (novo || mudou))
      acoes.push(h("label", { class: "check" },
        h("input", { id: "backup-first", type: "checkbox", checked: S.backupFirst,
                     onchange: (ev) => { S.backupFirst = ev.target.checked; localStorage.setItem("qh-backup-first", S.backupFirst ? "1" : ""); } }),
        " " + t("backupFirst")));
  }
  // A not-installed app has no history and no second copy to make: those are in the tabs of an installed one.
  renderPanelTabs(a);
  $("p-actions").classList.toggle("act-bar", gerenciando(a));
  fill($("p-actions"), ...acoes, gerenciando(a) && a.web.length ? accessPicker(a) : null,
    ...(gerenciando(a) ? [] : [(S.factsEl = h("div", { class: "facts" })), $("p-new")]));       // the news of the release sit under the facts, in the side card
  if (gerenciando(a)) S.factsEl = null;
  renderFacts();
}

// One plain line says how it is going; the raw output is there for whoever wants it, one click away.
function setStatus(kind, texto) {
  const el = $("p-status");
  el.hidden = !kind;
  el.className = kind ? `status-line ${kind}` : "status-line";
  el.textContent = texto || "";
}

function out(text, append = false) {
  $("p-out").hidden = false;
  $("p-log").hidden = false;
  const v = visorSaida("p-out");
  if (append) v.add(text); else v.set(text);
}

function busy(on) {
  for (const b of $("panel").querySelectorAll("button:not(#p-close)")) b.disabled = on;
}

// "Install" installs: no second confirmation. Only what cannot be guessed (a secret to paste, a variable, a choice the
// developer offers) or a reason not to (discontinued, Podman too old) brings the panel up first.
// What the custom-install sheet asked (a secret, a variable) goes into the install form, so it is not asked twice.
function preencherForm(v) {
  if (!v) return;
  for (const i of $("p-form").querySelectorAll("[data-option]")) if (v.options && v.options[i.dataset.option]) { i.value = v.options[i.dataset.option]; i.dataset.feito = "1"; }
  for (const i of $("p-form").querySelectorAll("[data-secret]")) if (v.secrets && v.secrets[i.dataset.secret]) i.value = v.secrets[i.dataset.secret];
  for (const i of $("p-form").querySelectorAll("[data-var]")) if (v.vars && v.vars[i.dataset.var]) i.value = v.vars[i.dataset.var];
}
async function instalar(id, valores = null) {
  const aberto = $("panel").open && S.current === id;
  if (!aberto) openPanel(id, false, "store");
  const a = current();
  if (!a.deprecated && !a.podman_too_old) await plan("install");
  preencherForm(valores);
  // With the answers already given, only what is still empty (and required), or a choice to make, keeps the panel in front.
  const falta = valores
    ? [...$("p-form").querySelectorAll("[data-option],[data-choice]")].some((i) => !i.dataset.feito) || [...$("p-form").querySelectorAll("[data-secret],[data-var]")].some((i) => i.required && !i.value)
    : ["secret", "var", "option", "choice"].some((k) => $("p-form").querySelector(`[data-${k}]`));
  if (!a.deprecated && !a.podman_too_old && !$("p-form").hidden && !falta) { await run("install"); return; }
  if (!$("panel").open) $("panel").showModal();
}

async function plan(action, file = "") {
  const a = current();
  busy(true);
  if (!["restore", "backup"].includes(action)) $("p-section").hidden = true;
  try {
    const escolhas = action === "install" ? Object.entries(S.opcoes[a.id] || {}).map(([k, v]) => `&option=${encodeURIComponent(`${k}=${v}`)}`).join("") : "";
    const p = await api(`/api/plan?app=${encodeURIComponent(a.id)}&action=${action}` +
                        `&file=${encodeURIComponent(file)}&lang=${S.lang}${escolhas}`);
    $("p-log-title").textContent = t("planTitle");
    out(`# ${t("plan")}\n\n${p.output}`);
    if (p.nothing) {
      // No Confirm for a plan with no steps: it would run and change nothing.
      $("p-form").hidden = true;
      out(`\n${t("nothingToDo")}\n`, true);
    } else buildForm(a, action, file);
  } catch (e) { out(String(e.message)); }
  finally { busy(false); }
}

// -- sections: what's new, login, backups ------------------------------------

const behind = (a) => a.units.filter((u) => u.installed && S.upd[u.unit] && S.upd[u.unit].bucket === "BEHIND");

function section(...kids) {
  fill($("p-section"), ...kids);
  $("p-section").hidden = false;
}

async function showNotes(a) {
  section(h("p", { class: "muted" }, t("checking")));
  const blocos = [h("h3", {}, t("notesFrom"))];
  for (const u of behind(a)) {
    try {
      const n = await api(`/api/notes?unit=${encodeURIComponent(u.unit)}`);
      if (behind(a).length > 1) blocos.push(h("h4", {}, u.unit));
      if (!n.releases.length) blocos.push(h("p", { class: "muted" }, n.reason || t("noNotes")));
      n.releases.forEach((r, i) => blocos.push(
        h("details", { open: i === 0 },
          h("summary", {}, `${r.tag}${r.name && r.name !== r.tag ? ` — ${r.name}` : ""}  ·  ${r.date}`),
          h("div", { class: "md" }, r.body ? md(r.body) : "—"),
          r.url && h("a", { href: r.url, target: "_blank", rel: "noopener noreferrer" }, `${t("onGithub")} ↗`))));
    } catch (e) { blocos.push(h("p", { class: "note" }, String(e.message))); }
  }
  section(...blocos);
}

// -- What's new, for the whole store: the newest release of each app that has a GitHub repository (the server reads their feeds in the background) -----------
S.news = { items: [], updating: false, checked: 0, done: 0, total: 0, only: "all", aberto: {} };
let newsTimer = null;
async function loadNews(forcar = false) {
  clearTimeout(newsTimer);
  try {
    const r = await api(`/api/news${forcar ? "?refresh=1" : ""}`);
    Object.assign(S.news, { items: r.items, updating: r.updating, checked: r.checked, done: r.done, total: r.total });
  } catch (e) { /* the page keeps what it had */ }
  if (S.view === "news") renderNews();
  if (S.news.updating && S.view === "news") newsTimer = setTimeout(() => loadNews(), 3000);
}
function haTempo(ts) {
  const seg = Math.max(0, Date.now() / 1000 - ts);
  if (!ts) return t("newsNever");
  return seg < 3600 ? t("newsMinutes")(Math.max(1, Math.round(seg / 60))) : seg < 86400 ? t("newsHours")(Math.round(seg / 3600)) : t("newsDays")(Math.round(seg / 86400));
}
function newsItem(i, a) {
  const aberto = !!S.news.aberto[i.app];
  const corpo = h("div", { class: "md" }, i.body ? md(i.body) : "—");
  const cartao = h("article", { class: `newsitem${aberto ? " open" : ""}` });
  const mais = h("button", { type: "button", class: "link" }, t(aberto ? "relLess" : "relMore"));
  mais.onclick = () => { const x = cartao.classList.toggle("open"); S.news.aberto[i.app] = x; mais.textContent = t(x ? "relLess" : "relMore"); };
  const dias = Math.floor((Date.now() - new Date(`${i.date}T12:00:00`).getTime()) / 86400000);
  const quando = `${dataCurta(i.date)} · ${dias <= 0 ? t("newsToday") : t("newsDays")(dias)}`;
  fill(cartao, iconPlate(a, "sm"),
    h("div", {}, h("div", { class: "nh" },
        h("h3", {}, h("a", { class: "name", onclick: () => openPanel(a.id) }, a.name)),
        h("span", { class: "ver" }, i.tag), h("span", { class: "when" }, quando),
        h("span", { class: "tags" }, a.installed ? h("span", { class: "tag" }, t("installedBadge")) : null, a.installed && hasUpdate(a) ? h("span", { class: "tag up" }, t("newsHasUpdate")) : null)),
      corpo,
      h("div", { class: "nlinks" }, mais, h("a", { href: i.url, target: "_blank", rel: "noopener noreferrer" }, `${t("relGithub")} ↗`), h("a", { onclick: () => openPanel(a.id) }, t("newsOpenApp")))));
  // the fade and the "show more" only where the notes are longer than the box
  requestAnimationFrame(() => { const cortado = corpo.scrollHeight > corpo.clientHeight + 4 || cartao.classList.contains("open"); corpo.classList.toggle("cut", cortado && !cartao.classList.contains("open")); mais.hidden = !(corpo.scrollHeight > 150 || cartao.classList.contains("open")); });
  return cartao;
}
function renderNews() {
  const pg = $("news-page");
  const porId = new Map(S.apps.map((a) => [a.id, a]));
  const itens = S.news.items.filter((i) => porId.has(i.app)).filter((i) => S.news.only === "all" || porId.get(i.app).installed);
  const seg = (v, rot) => h("button", { type: "button", "aria-pressed": String(S.news.only === v), onclick: () => { S.news.only = v; renderNews(); } }, rot);
  const status = S.news.updating ? t("newsBusy")(S.news.done, S.news.total) : t("newsChecked")(haTempo(S.news.checked));
  fill(pg, h("div", { class: "newsbar" }, h("div", { class: "seg" }, seg("all", t("newsAll")), seg("installed", t("newsMine"))), h("span", { class: "sp" }),
      h("span", { class: "muted" }, status), h("button", { type: "button", class: "ghost", onclick: () => loadNews(true), disabled: S.news.updating }, t("newsRefresh"))),
    ...(itens.length ? itens.map((i) => newsItem(i, porId.get(i.app))) : [h("p", { class: "muted" }, S.news.updating ? t("newsBusy")(S.news.done, S.news.total) : t("newsEmpty"))]));
}

// -- history: what was done, when, and how it ended, kept on disk -----------------

const appName = (id) => id === "_host" ? t("hostName") : (S.apps.find((a) => a.id === id) || { name: id }).name;

// -- Customize: a drop-in beside the unit, the way CasaOS lets you edit an app -------------
// The unit stays the repository's. Each group is shown as the unit carries it now (with
// any earlier customization applied); what the person edits is sent whole, and the
// server decides what differs from the unit, checks it, and writes only that.

const campo = (type, value, placeholder, extra = {}) =>
  h("input", { type, value: value ?? "", placeholder, autocomplete: "off", ...extra });
const escolha = (opcoes, atual) => {
  const s = h("select", {}, ...opcoes.map(([v, rotulo]) => h("option", { value: v, selected: v === atual }, rotulo)));
  s.value = atual;
  return s;
};

const linhas = {
  ports(it) {
    if (it && it.opaque) return opaca(it);
    const bind = campo("text", it && it.bind, t("ipOpt")), host = campo("number", it ? it.host : "", t("hostPort"));
    const cont = campo("number", it ? it.container : "", t("contPort"));
    const proto = escolha([["tcp", "TCP"], ["udp", "UDP"]], (it && it.proto) || "tcp");
    return { els: [bind, host, cont, proto], read: () => host.value === "" ? null :
      { bind: bind.value.trim(), host: Number(host.value), container: Number(cont.value), proto: proto.value } };
  },
  volumes(it) {
    if (it && it.opaque) return opaca(it);
    const host = campo("text", it && it.host, t("hostPath")), cont = campo("text", it && it.container, t("contPath"));
    const escolher = dirPicker(host);
    const rotulo = escolha([["Z", t("labelZ")], ["z", t("labelz")], ["", t("labelNone")]], it ? it.label : "Z");
    const ro = h("input", { type: "checkbox", checked: !!(it && it.ro), "aria-label": t("readOnly") });
    // The two settings few people touch sit behind a gear on the row: the common line is just Host and Container, as in CasaOS.
    const mais = h("div", { class: "vol-more" }, h("label", { class: "check" }, ro, ` ${t("readOnly")}`),
      h("label", { class: "vol-label" }, `${t("hLabel")} `, rotulo), h("span", { class: "cust-note" }, t("labelHint")));
    mais.hidden = true;
    let aberto = false;
    const engrenagem = h("button", { type: "button", class: "vol-gear", title: t("volMore"), "aria-label": t("volMore"), "aria-expanded": "false",
      onclick: () => { aberto = !aberto; mais.hidden = !aberto; engrenagem.setAttribute("aria-expanded", String(aberto)); } }, icone("gear"));
    const marca = () => engrenagem.classList.toggle("on", ro.checked || rotulo.value !== "Z");     // a mark when a row is not the plain default
    ro.addEventListener("change", marca);
    rotulo.addEventListener("change", marca);
    marca();
    // What the host side is: a named volume (no path), a folder or a file, as a small tag on the row.
    const tipo = h("span", { class: "tag vol-kind" });
    const marcaTipo = () => {
      const v = host.value.trim();
      const k = !v ? "" : !/^[/%~$]/.test(v) ? "volume" : ((S.volKinds || {})[v] === "file" ? "file" : "folder");
      tipo.textContent = k ? t("volKind")[k] : ""; tipo.hidden = !k;
      host.classList.toggle("with-kind", !!k);
    };
    host.addEventListener("input", marcaTipo);
    marcaTipo();
    return { els: [h("div", { class: "host-wrap" }, host, tipo, escolher.btn), cont, engrenagem, mais],
      read: () => host.value.trim() === "" ? null :
        { host: host.value.trim(), container: cont.value.trim(), label: rotulo.value, ro: ro.checked, extra: (it && it.extra) || [] } };
  },
  env(it) {
    if (it && it.opaque) return opaca(it);
    const k = campo("text", it && it.key, t("envKey")), v = campo("text", it && it.value, t("envValue"));
    return { els: [k, v], read: () => k.value.trim() === "" ? null : { key: k.value.trim(), value: v.value } };
  },
  devices(it) {
    if (it && it.opaque) return opaca(it);
    const d = campo("text", it && it.path, t("devPath"));
    return { els: [d], read: () => d.value.trim() === "" ? null : { path: d.value.trim() } };
  },
  groups(it) {
    if (it && it.opaque) return opaca(it);
    const g = campo("text", it && it.name, t("groupName"));
    return { els: [g], read: () => g.value.trim() === "" ? null : { name: g.value.trim() } };
  },
  sysctls(it) {
    if (it && it.opaque) return opaca(it);
    const k = campo("text", it && it.key, "net.ipv4.ip_forward"), v = campo("text", it && it.value, "1");
    return { els: [k, v], read: () => k.value.trim() === "" ? null : { key: k.value.trim(), value: v.value.trim() } };
  },
};

// The folder picker beside a volume's host path (what CasaOS has): the folders inside the permitted roots,
// by the server's own list, so it cannot lead anywhere the form would refuse. A new sub-folder is typed
// and created when the customization is applied.
function dirPicker(campoHost) {
  const NOVA = /^[A-Za-z0-9._@+-]+$/;
  let atual = null, novaIn = null;
  async function ir(caminho) {
    let r;
    try { r = await api(`/api/dirs?path=${encodeURIComponent(caminho || "")}`); }
    catch (e) { return caminho ? ir("") : fill($("pk-body"), h("p", { class: "note" }, String(e.message))); }
    atual = r;
    novaIn = h("input", { type: "text", placeholder: t("newFolder"), "aria-label": t("newFolder"), autocomplete: "off" });
    fill($("pk-body"),
      h("div", { class: "picker-bar" },
        r.path ? h("button", { type: "button", class: "ghost", title: t("up"), "aria-label": t("up"), onclick: () => ir(r.parent || "") }, "↑") : null,
        h("code", {}, r.shown || t("roots"))),
      r.dirs.length
        ? h("ul", { class: "picker-list" }, ...r.dirs.map((d) =>
            h("li", {}, h("button", { type: "button", class: "ghost", onclick: () => ir(d.path) }, icone("folder"), ` ${d.name}`))))
        : h("p", { class: "cust-note" }, r.path ? t("noSubfolders") : t("noRoots")),
      r.path ? novaIn : null);
    $("pk-ok").disabled = !r.path;                    // the list of roots is not a folder to pick
  }
  const usar = () => {
    if (!atual || !atual.path) return;
    const nome = novaIn ? novaIn.value.trim() : "";
    if (nome && !NOVA.test(nome)) return novaIn.setAttribute("aria-invalid", "true");
    campoHost.value = atual.value + (nome ? `/${nome}` : "");
    $("pickdlg").close();
  };
  const abrir = () => {
    $("pk-ok").onclick = usar;
    $("pk-cancel").onclick = () => $("pickdlg").close();
    $("pk-title").textContent = t("pickTitle");
    $("pk-ok").textContent = t("pickOk");
    $("pk-cancel").textContent = t("cancel");
    $("pickdlg").showModal();
    ir(campoHost.value.trim().includes("$") ? "" : campoHost.value.trim());
  };
  // The folder icon sits inside the Host field.
  const btn = h("button", { type: "button", class: "pick-in", title: t("pickFolder"), "aria-label": t("pickFolder"), onclick: abrir }, icone("folder"));
  return { btn };
}

// An entry that is not a plain shape (a ${VAR} in a port, say): shown, kept as it is, removable.
const opaca = (it) => ({ els: [h("code", {}, it.raw), h("span", { class: "cust-note" }, t("fromUnit"))],
                         read: () => ({ raw: it.raw, opaque: true }) });

function grupo(nome, titulo, dica, itens, cab = null, fixos = []) {
  const rows = [], caixa = h("div");
  // Column titles above the rows, as in CasaOS: what each box is, said once instead of in every row.
  const mostrar = () => fill(caixa, ...(rows.length || fixos.length
    ? [cab ? h("div", { class: "cust-head", "data-kind": nome, "aria-hidden": "true" }, ...cab.map((x) => h("span", {}, x))) : null, ...fixos.map((f) => f.row), ...rows.map((r) => r.row)]
    : [h("p", { class: "cust-empty" }, `ⓘ ${t("emptyRows")}`)]));
  const juntar = (it) => {
    const r = linhas[nome](it);
    r.row = h("div", { class: "cust-row", "data-kind": nome }, ...r.els,
      h("button", { type: "button", class: "x", title: t("removeRow"), "aria-label": t("removeRow"),
                    onclick: () => { rows.splice(rows.indexOf(r), 1); mostrar(); } }, "✕"));
    rows.push(r);
  };
  itens.forEach(juntar);
  mostrar();
  return { el: h("div", { class: "cust-group" },
      h("h4", {}, titulo, h("button", { type: "button", class: "ghost", onclick: () => { juntar(null); mostrar(); } }, `+ ${t("add")}`)),
      dica && h("p", { class: "cust-note" }, dica), caixa),
    read: () => rows.map((r) => r.read()).filter(Boolean),
    add: (it) => { juntar(it); mostrar(); },
    restaurar: () => { rows.length = 0; itens.forEach(juntar); mostrar(); },
    set: (novos) => { rows.length = 0; novos.forEach(juntar); mostrar(); } };
}

// A slider with the stops written under it, as in CasaOS; the last stop is "no limit". It only changes the
// value once moved, so a limit the unit already has that is not one of the stops is kept as it is.
function limiteDeslizante(paradas, rotulos, atual, aoMudar, ligado) {
  const mem = rotulos.tipo === "mem";
  // The number a typed value stands for (bytes for memory, cores for CPU), to put the slider on the nearest stop; null when it is not one.
  const valor = (txt) => {
    const m = (mem ? /^(\d+(?:\.\d+)?)\s*([kmg])?b?$/i : /^(\d+(?:\.\d+)?)()$/).exec(String(txt).trim());
    if (!m || !Number(m[1])) return null;
    return Number(m[1]) * (mem ? { "": 1, k: 1024, m: 1024 ** 2, g: 1024 ** 3 }[m[2].toLowerCase()] : 1);
  };
  const i0 = atual === "" ? paradas.length - 1 : Math.max(0, paradas.findIndex((p, i) => i < paradas.length - 1 && p.v === atual));
  // Where a typed value sits between the stops (they double each time, so the scale is a log one); the last stop is "no limit".
  const fins = paradas.slice(0, -1).map((p) => valor(p.v));
  const posicao = (n) => {
    if (n <= fins[0]) return 0;
    for (let i = 1; i < fins.length; i++) if (n <= fins[i]) return i - 1 + Math.log(n / fins[i - 1]) / Math.log(fins[i] / fins[i - 1]);
    return Math.min(paradas.length - 1.1, fins.length - 1 + Math.log(n / fins[fins.length - 1]) / Math.log(2));
  };
  // The words for a typed size: "5g" is 5 GB, "1536m" is 1536 MB; a CPU count is the number.
  const rotuloDe = (v) => {
    const parada = paradas.find((p) => p.v === v);
    if (parada) return parada.rotulo;
    const m = mem ? /^(\d+(?:\.\d+)?)([kmg])?$/.exec(v) : null;
    return m && m[2] ? `${m[1]} ${m[2].toUpperCase()}B` : v;
  };
  const r = h("input", { type: "range", min: 0, max: paradas.length - 1, step: "any", value: i0, disabled: !ligado, "aria-label": rotulos.nome });
  r.value = String(atual !== "" && i0 === 0 && valor(atual) !== null && valor(atual) !== fins[0] ? posicao(valor(atual)) : i0);
  const texto0 = atual === "" ? t("noLimit") : rotuloDe(atual);
  // The value is a box too: a size the stops do not have (1536m, 3g, 2.5) is written here.
  const lido = h("input", { type: "text", class: "slider-val", value: texto0, disabled: !ligado, autocomplete: "off", spellcheck: "false",
    "aria-label": `${rotulos.nome} (${t("typeValue")})`, title: t("typeValue") });
  let corrente = atual;
  r.addEventListener("input", () => {
    r.value = String(Math.round(Number(r.value)));                   // dragged, it moves from stop to stop
    const p = paradas[Number(r.value)];
    corrente = p.v;
    aoMudar(p.v);
    lido.value = p.v === "" ? t("noLimit") : p.rotulo;
    lido.removeAttribute("aria-invalid");
  });
  const aceitar = () => {
    const txt = lido.value.trim();
    if (txt === "" || txt === "∞" || txt.toLowerCase() === t("noLimit").toLowerCase()) {
      corrente = ""; aoMudar(""); r.value = String(paradas.length - 1); lido.value = t("noLimit"); lido.removeAttribute("aria-invalid"); return;
    }
    const n = valor(txt);
    if (n === null) { lido.setAttribute("aria-invalid", "true"); return; }
    lido.removeAttribute("aria-invalid");
    const v = txt.replace(/\s+/g, "").replace(/b$/i, "").toLowerCase();      // "2 GB" and "2gb" are 2g
    corrente = v; aoMudar(v);
    r.value = String(posicao(n));
    lido.value = rotuloDe(v);
  };
  lido.addEventListener("change", aceitar);
  lido.addEventListener("keydown", (ev) => { if (ev.key === "Enter") { ev.preventDefault(); aceitar(); } });
  const caixa = h("div", { class: "slider" }, h("div", { class: "slider-head" }, h("span", {}, rotulos.nome), lido), r,
    h("div", { class: "slider-ticks", "aria-hidden": "true" }, ...paradas.map((p) => h("span", {}, p.v === "" ? "∞" : p.rotulo))));
  caixa.mudou = () => corrente !== atual;
  caixa.definir = (v) => { lido.value = v; aceitar(); };
  caixa.restaurar = () => {
    corrente = atual; aoMudar(atual);
    r.value = String(atual !== "" && i0 === 0 && valor(atual) !== null && valor(atual) !== fins[0] ? posicao(valor(atual)) : i0);
    lido.value = atual === "" ? t("noLimit") : rotuloDe(atual); lido.removeAttribute("aria-invalid");
  };
  return caixa;
}
const PARADAS_MEM = [["256m", "256 MB"], ["512m", "512 MB"], ["1g", "1 GB"], ["2g", "2 GB"], ["4g", "4 GB"], ["8g", "8 GB"], ["", ""]]
  .map(([v, rotulo]) => ({ v, rotulo }));
const PARADAS_CPU = [["0.25", "¼"], ["0.5", "½"], ["1", "1"], ["2", "2"], ["4", "4"], ["8", "8"], ["", ""]]
  .map(([v, rotulo]) => ({ v, rotulo }));

// What a helper container of an app is, by its name and its image: a database, a cache, a queue, a search index. Those keep data (or sit
// beside the app's), so the sheet is more careful with them.
const PAPEIS = [[/postgres|postgis|pgvector|timescale|mariadb|mysql|mongo|cockroach|clickhouse|(?:^|[-_\s])(?:db|database)(?:[-_\s:]|$)/i, "db"], [/redis|valkey|memcached|dragonfly/i, "cache"],
  [/rabbit|nats|kafka|mosquitto/i, "queue"], [/meili|elastic|typesense|opensearch|solr/i, "search"]];
// The program behind a database, cache, queue or search container, by its image and its name: what the tab of that container says.
const MOTORES = [[/timescale/i, "TimescaleDB"], [/postgis/i, "PostGIS"], [/postgres|pgvector/i, "PostgreSQL"], [/mariadb/i, "MariaDB"], [/mysql/i, "MySQL"],
  [/mongo/i, "MongoDB"], [/cockroach/i, "CockroachDB"], [/clickhouse/i, "ClickHouse"], [/valkey/i, "Valkey"], [/redis/i, "Redis"], [/memcached/i, "Memcached"],
  [/dragonfly/i, "Dragonfly"], [/rabbit/i, "RabbitMQ"], [/nats/i, "NATS"], [/kafka/i, "Kafka"], [/mosquitto/i, "Mosquitto"], [/meili/i, "Meilisearch"],
  [/opensearch/i, "OpenSearch"], [/elastic/i, "Elasticsearch"], [/typesense/i, "Typesense"], [/solr/i, "Solr"]];
const motorDe = (...textos) => { const txt = textos.join(" "); const m = MOTORES.find(([r]) => r.test(txt)); return m ? m[1] : null; };
const papelDe = (unit, imagem = "") => { const txt = `${unit} ${imagem}`; const m = PAPEIS.find(([r]) => r.test(txt)); return m ? m[1] : null; };
// The main number of a version tag ("16-alpine" → 16, "v17.2" → 17), or null.
const maiorDe = (tag) => { const m = /(\d+)/.exec(String(tag || "")); return m ? Number(m[1]) : null; };

// The form of ONE unit (a container). `pre`: before an install — it works on the unit as it will be written
// and the choice is kept in S.preCustom; the install applies it once the unit exists.
async function formDaUnidade(a, u, pre, topo = null, extras = null, inst = null, modo = null) {
  const unit = u.unit;
  // The install mode being looked at: the .env the sheet shows is the one that mode would write.
  const modoPedido = pre ? (a.options || []).map((o) => `&option=${encodeURIComponent(`${o.key}=${(S.opcoes[a.id] || {})[o.key] || o.chosen}`)}`).join("") : "";
  let d = await api(`/api/custom?unit=${encodeURIComponent(unit)}${pre ? "&pre=1" : ""}${modoPedido}`);
  const guardada = pre && (S.preCustom[a.id] || {})[unit];
  if (guardada) {          // what was chosen before comes back in the form
    d = { ...d, effective: { ...d.effective, ports: guardada.ports, volumes: guardada.volumes, env: guardada.env,
                             devices: guardada.devices, caps: guardada.caps, groups: guardada.groups || d.effective.groups || [] },
          restart: guardada.restart || d.restart, limit_values: { memory: guardada.limits.memory, cpus: guardada.limits.cpus } };
  }
  // The variables of the `.env` the install is about to write, filled in with the example's values: a change here is written into that
  // .env (not into the unit), so the app starts the way it was set. The name is fixed; only the value is the person's to change.
  const envFile = (pre ? d.env_file || [] : []).map((v) => {
    const guardado = guardada && guardada.envfile && guardada.envfile[v.key];
    const valor = campo("text", guardado !== undefined && guardado !== false ? guardado : v.value, "", { "aria-label": v.key, spellcheck: "false" });
    // A value that is a global variable (`${TZ}`) is shown as the variable, as CasaOS shows `$TZ`: the install writes what it stands for
    // (the zone chosen in Settings). Writing another value gives this app one of its own.
    const resolvido = v.var ? h("span", { class: "env-resolved", title: t("envVarHint") }, `→ ${v.resolved}`) : null;
    const textoAjuda = S.lang === "pt" && v.help_pt ? v.help_pt : v.help;
    const ajuda = textoAjuda ? h("p", { class: "env-help", hidden: true }, plain(textoAjuda)) : null;
    const quePraQue = textoAjuda ? h("button", { type: "button", class: "env-q", title: t("envWhat"), "aria-label": `${t("envWhat")}: ${v.key}`, "aria-expanded": "false",
      onclick: () => alternaAjuda(ajuda, quePraQue) }, "?") : null;
    return { key: v.key, ini: v.value, valor, row: h("div", { class: "cust-row env-file", "data-kind": "env" },
      h("span", { class: "env-namebox" }, quePraQue || h("span", { class: "env-q-gap" }),
        h("input", { type: "text", value: v.key, readonly: true, class: "env-name", "aria-label": `${t("hKey")} ${v.key}` })), valor,
      h("span", { class: "env-tail" },
        h("span", { class: v.var ? "env-from env-global" : "env-from", title: v.var ? t("envVarHint") : t("envFromFile") }, v.var ? t("envVar") : ".env"),
        resolvido),
      ajuda) };
  });
  const envFileConfig = () => Object.fromEntries(envFile.filter((f) => f.valor.value !== f.ini).map((f) => [f.key, f.valor.value]));
  S.volKinds = d.volume_kinds || {};
  const G = {
    ports: grupo("ports", t("cPorts"), t("portsHint"), d.effective.ports, [t("hHost"), t("hContainer"), t("hProto"), t("hIp"), ""]),
    volumes: grupo("volumes", t("cVolumes"), t("volumesHint")(d.roots), d.effective.volumes, [t("hHost"), t("hContainer"), "", ""]),
    env: grupo("env", t("cEnv"), envFile.length ? t("custEnvFilled") : t("custEnvHint"), d.effective.env, [t("hKey"), t("hValue"), ""], envFile),
    devices: grupo("devices", t("cDevices"), t("devicesHint"), d.effective.devices),
    groups: grupo("groups", t("cGroups"), t("groupsHint"), d.effective.groups || []),
    sysctls: grupo("sysctls", t("cSysctls"), t("sysctlsHint"), d.effective.sysctls || [], [t("hKey"), t("hValue"), ""]),
  };
  // From a database's page: a published port for it, on this machine only, waiting for the person to read it and save.
  if (S.preAddPort && S.preAddPort.unit === unit) { G.ports.add({ bind: "127.0.0.1", host: S.preAddPort.host, container: S.preAddPort.container, proto: "tcp" }); S.preAddPort = null; }
  // The usual one: the video card for hardware transcoding. The render node, and the user's own groups following it in.
  const gpu = h("button", { type: "button", class: "ghost", onclick: () => {
    const tem = (g, f) => G[g].read().some(f);
    if (!tem("devices", (x) => x.path.startsWith("/dev/dri/renderD128"))) G.devices.add({ path: "/dev/dri/renderD128" });
    if (!tem("groups", (x) => x.name === "keep-groups")) G.groups.add({ name: "keep-groups" });
  } }, t("addGpu"));
  const tem = new Set(d.effective.caps.map((c) => c.name));
  const caps = [...new Set([...d.caps_ok, ...tem])].map((n) =>
    ({ n, box: h("input", { type: "checkbox", id: `cap-${unit}-${n}`, checked: tem.has(n) }) }));
  const reinicio = escolha(d.restarts.map((r) => [r, t("restartOpt")[r] ? `${t("restartOpt")[r]} (${r})` : r]), d.restart || "always");
  // Limits need the controllers delegated to the user; a field the host cannot honour is shown, disabled,
  // with the reason. Its value still goes back as it is, so what the unit already says is never "changed".
  const lv = d.limit_values || { memory: "", cpus: "" };
  let mem = lv.memory, cpus = lv.cpus;
  // The command the container runs (`Exec=`) and an init process in front of it (`RunInit=`): what the unit carries, or the person's own.
  const comando0 = d.command_override || d.command_base || "", init0 = d.init_override !== null && d.init_override !== undefined ? d.init_override : !!d.init_base;
  const campoComando = h("input", { type: "text", value: comando0, placeholder: d.command_base ? "" : t("cmdEmpty"), autocomplete: "off", spellcheck: "false", "aria-label": t("cCommand") });
  const caixaInit = h("input", { type: "checkbox", checked: init0, id: `init-${unit}` });
  const config = () => ({ ports: G.ports.read(), volumes: G.volumes.read(), env: G.env.read(), devices: G.devices.read(), groups: G.groups.read(),
    sysctls: G.sysctls.read(), command: campoComando.value.trim(), init: caixaInit.checked,
    caps: caps.filter((c) => c.box.checked).map((c) => ({ name: c.n })), restart: reinicio.value,
    limits: { memory: String(mem).trim(), cpus: String(cpus).trim() }, image: imagemConfig(), network: redeConfig(),
    ...(Object.keys(envFileConfig()).length ? { envfile: envFileConfig() } : {}) });
  // What the app uses now (when it is running here), and a limit of twice that to start from: a limit under the real use makes it restart.
  const uso = S.stats[unit];
  const usoAgora = uso && d.limits.memory ? h("p", { class: "cust-note" }, t("usingNow")(mib(uso.mem), uso.cpu.toFixed(1)), " ",
    h("button", { type: "button", class: "link", onclick: () => slMem.definir(`${Math.max(256, Math.ceil((uso.mem / 1048576) * 2 / 128) * 128)}m`) }, t("suggestLimit"))) : null;
  const slMem = limiteDeslizante(PARADAS_MEM, { nome: t("limMemory"), tipo: "mem" }, lv.memory, (v) => { mem = v; }, d.limits.memory);
  const slCpu = limiteDeslizante(PARADAS_CPU, { nome: t("limCpus"), tipo: "cpu" }, lv.cpus, (v) => { cpus = v; }, d.limits.cpu);
  const saida = h("div", { class: "cust-out", hidden: true });
  // The unit as text: what it is, and the person's own version of it. Saved as a whole file the install and every
  // update then use, instead of the repository's; the form above does not apply to a unit rewritten this way.
  const rawSec = rawUnit(a, unit, d, pre);
  const dropSec = dropinUnit(a, unit, d, pre);
  // One place to edit the unit, two ways: the person's own lines (a drop-in, the safe one, first) or the whole file (it stops following the repository).
  const editUnit = (() => {
    const abas = { drop: h("button", { type: "button", role: "tab" }, t("editMine")), raw: h("button", { type: "button", role: "tab" }, t("editWhole")) };
    const mostra = (k) => {
      dropSec.el.hidden = k !== "drop"; rawSec.el.hidden = k !== "raw";
      (k === "drop" ? dropSec.el : rawSec.el).open = true;
      for (const [x, b] of Object.entries(abas)) b.setAttribute("aria-selected", String(x === k));
    };
    abas.drop.onclick = () => mostra("drop"); abas.raw.onclick = () => mostra("raw");
    const abrirRaw = rawSec.open, abrirDrop = dropSec.open;
    rawSec.open = () => { mostra("raw"); abrirRaw(); };
    dropSec.open = () => { mostra("drop"); abrirDrop(); };
    mostra(d.custom_unit || (pre && (S.preUnit[a.id] || {})[unit] !== undefined && (S.preUnit[a.id] || {})[unit] !== false) ? "raw" : "drop");
    return h("div", { class: "cust-group tech edit-unit" }, h("h4", {}, t("editUnit")), h("div", { class: "seg", role: "tablist" }, abas.drop, abas.raw), dropSec.el, rawSec.el);
  })();
  // The image and its tag, both editable: what runs now (the drop-in's, else the version the host pinned, else the
  // repository's), and the tag a list of the registry's versions offers, or anything the person writes.
  // An install mode can run the main unit's image under a variant of the same tag ("-minimal"): the mode puts the suffix on by itself, so the
  // version here is the plain one, the list leaves the variants out, and a tag written here gets the suffix back.
  const sufixos = [...new Set((a.options || []).flatMap((o) => o.values.map((v) => v.image_suffix).filter(Boolean)))];
  const ehPrincipal = !a.main_unit || unit === a.main_unit;
  const escolhidas = Object.fromEntries((a.options || []).map((o) => [o.key, (S.opcoes[a.id] || {})[o.key] || o.chosen]));
  const sufixoAtivo = ehPrincipal ? ((a.options || []).flatMap((o) => o.values.filter((v) => v.value === escolhidas[o.key]).map((v) => v.image_suffix)).find(Boolean) || "") : "";
  const efetiva = (d.image_override || u.installed_image || u.image || "").replace(/@sha256:.*/, "");
  const [repoIni, tagIni0] = /^(.*?)(?::([^/:]+))?$/.exec(efetiva).slice(1).map((x) => x || "");
  const tagIni = sufixoAtivo && tagIni0.endsWith(sufixoAtivo) ? tagIni0.slice(0, -sufixoAtivo.length) : tagIni0;
  const lerLeitura = (rotulo, valor) => h("label", { class: "field ro" }, rotulo, h("input", { type: "text", value: valor, readonly: true }));
  const campoImagem = h("input", { type: "text", value: repoIni, spellcheck: "false", autocomplete: "off", "aria-label": t("dockerImage") });
  const campoTag = h("input", { type: "text", value: tagIni, spellcheck: "false", autocomplete: "off", role: "combobox", "aria-expanded": "false",
    placeholder: u.templated || !tagIni ? t("latestPinned") : "", "aria-label": t("dockerTag") });
  // The versions the registry offers: the newest few in a list of our own (a datalist only shows what matches what is typed,
  // which hides all but one once a version is in the field). Opening with no version chosen fills in the newest.
  const lista = h("ul", { class: "combo-list", role: "listbox" });
  lista.hidden = true;
  let tagBase = tagIni, automatica = !tagIni;       // `tagBase`: what the field says when untouched, so that is not a change
  const fecha = () => { lista.hidden = true; campoTag.setAttribute("aria-expanded", "false"); };
  let quantas = 0;
  const abre = () => { if (!quantas) return; lista.hidden = false; campoTag.setAttribute("aria-expanded", "true");
    document.addEventListener("click", fecha, { once: true }); };
  const seta = h("button", { type: "button", class: "combo-arrow", "aria-label": t("dockerTag"),
    onclick: (ev) => { ev.stopPropagation(); lista.hidden ? abre() : fecha(); } });
  campoTag.addEventListener("input", () => { automatica = false; });
  const carregaTags = async () => {
    let versoes = [];
    try { versoes = ((await api(`/api/tags?image=${encodeURIComponent(campoImagem.value.trim())}`)).tags || []).filter((v) => !(ehPrincipal && sufixos.some((sf) => v.endsWith(sf)))); }
    catch (e) { /* no list: the tag can still be typed */ }
    quantas = versoes.length;
    fill(lista, ...versoes.map((v) => h("li", { role: "option" }, h("button", { type: "button",
      onclick: (ev) => { ev.stopPropagation(); campoTag.value = v; automatica = false; fecha(); } }, v))));
    if (versoes.length && automatica && !campoTag.value.trim() || (versoes.length && automatica && campoImagem.value.trim() !== repoIni)) {
      campoTag.value = versoes[0];
      if (campoImagem.value.trim() === repoIni) tagBase = versoes[0];
    }
  };
  campoImagem.addEventListener("change", carregaTags);
  carregaTags();
  // The network: one of the `.network` units that exist; left as it was it writes nothing.
  // A combo, like the version's: pick one of the networks that exist, or write a name, and a new network is made for it.
  const redes = d.networks || [];
  const redeIni = d.network_override || d.network_base || "__default";
  const rotuloRede = (n) => (n === "__default" ? t("lkNetDefault") : n.replace(/\.network$/, ""));
  const rede = h("input", { type: "text", value: rotuloRede(redeIni), spellcheck: "false", autocomplete: "off", role: "combobox", "aria-expanded": "false", "aria-label": t("lkNetwork") });
  // What the field says, as a value for the unit: a listed name is its `.network`, a name of its own gets the suffix, empty is "as it was".
  const valorRede = () => {
    const txt = rede.value.trim();
    if (!txt) return redeIni;
    const achada = redes.find((n) => rotuloRede(n) === txt);
    if (achada) return achada;
    return /\.network$/.test(txt) ? txt : `${txt}.network`;
  };
  const redeNova = () => { const v = valorRede(); return v !== "__default" && !redes.includes(v) ? v : null; };
  const listaRede = h("ul", { class: "combo-list", role: "listbox" });
  listaRede.hidden = true;
  const fechaRede = () => { listaRede.hidden = true; rede.setAttribute("aria-expanded", "false"); };
  const abreRede = () => { listaRede.hidden = false; rede.setAttribute("aria-expanded", "true"); document.addEventListener("click", fechaRede, { once: true }); };
  fill(listaRede, ...redes.map((n) => h("li", { role: "option" }, h("button", { type: "button",
    onclick: (ev) => { ev.stopPropagation(); rede.value = rotuloRede(n); fechaRede(); avisoRede(); } }, rotuloRede(n)))));
  const setaRede = h("button", { type: "button", class: "combo-arrow", "aria-label": t("lkNetwork"),
    onclick: (ev) => { ev.stopPropagation(); listaRede.hidden ? abreRede() : fechaRede(); } });
  const notaRede = h("p", { class: "cust-note" }, t("lkNetworkHint"));
  function avisoRede() { const n = redeNova(); notaRede.textContent = n ? (pre ? t("lkNetworkNewPre") : t("lkNetworkNew")(n.replace(/\.network$/, ""))) : t("lkNetworkHint"); }
  rede.addEventListener("input", avisoRede);
  const redeConfig = () => { const v = valorRede(); return v !== redeIni || d.network_override ? v : ""; };
  const imagemConfig = () => {
    const tag = campoTag.value.trim();
    const ref = campoImagem.value.trim() + (tag ? `:${tag}${sufixoAtivo && !tag.endsWith(sufixoAtivo) ? sufixoAtivo : ""}` : "");
    const mudou = campoImagem.value.trim() !== repoIni || campoTag.value.trim() !== tagBase;
    return mudou || d.image_override ? ref : "";          // untouched: the unit, and its pinned version, are left alone
  };
  // A database, cache or queue beside the app: a new major version can leave its data unreadable, and its port is for the app, not the network.
  const aux = !!a.main_unit && unit !== a.main_unit, papel = aux ? papelDe(unit, repoIni) : null;
  const avisoMaior = h("p", { class: "cust-alert", role: "alert", hidden: true }), avisoPorta = h("p", { class: "cust-alert", role: "alert", hidden: true });
  const avisos = () => {
    if (!papel) return;
    const antes = maiorDe(tagBase), agora = maiorDe(campoTag.value);
    const muda = antes !== null && agora !== null && antes !== agora;
    avisoMaior.hidden = !muda; if (muda) avisoMaior.textContent = t("warnMajor")(t(`role_${papel}`), antes, agora);
    const aberta = G.ports.read().some((x) => !x.opaque && !x.raw && x.host);
    avisoPorta.hidden = !aberta; if (aberta) avisoPorta.textContent = t("warnDbPort")(t(`role_${papel}`));
  };
  // The screen in sections (Required, General, Access, Data, Resources, Advanced): one at a time, each with a dot when something in it
  // changed (or is wrong) and a bar that says what changed and puts it back.
  const iniG = Object.fromEntries(Object.keys(G).map((g) => [g, JSON.stringify(G[g].read())]));
  const gr = (g, r) => ({ r, alvo: G[g].el, mudou: () => JSON.stringify(G[g].read()) !== iniG[g], restaurar: () => G[g].restaurar() });
  const capsIni = JSON.stringify([...tem].sort()), reinicioIni = reinicio.value;
  const campos = {
    geral: [{ r: `${t("dockerImage")} · ${t("dockerTag")}`, alvo: campoImagem, mudou: () => campoImagem.value.trim() !== repoIni || campoTag.value.trim() !== tagBase,
      restaurar: () => { campoImagem.value = repoIni; campoTag.value = tagBase; } }, ...(topo ? topo.campos.look : [])],
    acesso: [...(topo ? topo.campos.web : []), { r: t("lkNetwork"), alvo: rede, mudou: () => valorRede() !== redeIni, restaurar: () => { rede.value = rotuloRede(redeIni); avisoRede(); } }, gr("ports", t("cPorts"))],
    dados: [gr("volumes", t("cVolumes")), gr("env", t("cEnv")), ...(envFile.length ? [{ r: ".env", alvo: envFile[0].valor, mudou: () => Object.keys(envFileConfig()).length > 0,
      restaurar: () => envFile.forEach((f) => { f.valor.value = f.ini; }) }] : [])],
    recursos: [{ r: t("limMemory"), alvo: slMem, mudou: () => slMem.mudou(), restaurar: () => slMem.restaurar() }, { r: t("limCpus"), alvo: slCpu, mudou: () => slCpu.mudou(), restaurar: () => slCpu.restaurar() },
      gr("devices", t("cDevices")), gr("groups", t("cGroups"))],
    avancado: [{ r: t("cCommand"), alvo: campoComando, mudou: () => campoComando.value.trim() !== comando0.trim(), restaurar: () => { campoComando.value = comando0; } },
      { r: t("cInit"), alvo: caixaInit, mudou: () => caixaInit.checked !== init0, restaurar: () => { caixaInit.checked = init0; } },
      gr("sysctls", t("cSysctls")),
      { r: t("cRestart"), alvo: reinicio, mudou: () => reinicio.value !== reinicioIni, restaurar: () => { reinicio.value = reinicioIni; } },
      { r: t("cCaps"), alvo: null, mudou: () => JSON.stringify(caps.filter((c) => c.box.checked).map((c) => c.n).sort()) !== capsIni, restaurar: () => caps.forEach((c) => { c.box.checked = tem.has(c.n); }) }],
  };
  // For a new instance the container name is the field that names it: written, it makes a new draft (`app-<what follows the base name>`).
  let nomeContainer = lerLeitura(t("containerName"), unit);
  if (inst && inst.renomear) {
    const entrada = h("input", { type: "text", value: unit, spellcheck: "false", autocomplete: "off", "aria-label": t("containerName") });
    const nota = h("p", { class: "cust-note" }, t("instNameHint")(inst.prefixo));
    entrada.addEventListener("change", async () => {
      const v = entrada.value.trim();
      if (v === unit) return;
      entrada.disabled = true;
      const erro = await inst.renomear(v);
      if (erro) { entrada.disabled = false; entrada.value = unit; nota.textContent = erro; nota.classList.add("bad"); }
    });
    nomeContainer = h("div", {}, h("label", { class: "field" }, t("containerName"), entrada), nota);
  }
  const paineis = {
    geral: [modo, d.base_changed ? callout("warn", t("baseChanged")) : null, d.pending ? callout("info", t("pendingNote")) : null, d.override ? h("p", { class: "cust-note" }, `${t("filePath")}: ${d.file}`) : null,
      h("div", { class: "cust-group" }, h("h4", {}, t("cImage")),
        h("div", { class: "cust-two" }, h("label", { class: "field" }, t("dockerImage"), campoImagem), h("label", { class: "field" }, t("dockerTag"), h("div", { class: "combo" }, campoTag, seta, lista))),
        h("p", { class: "cust-note" }, t("tagHint")), sufixoAtivo ? h("p", { class: "cust-note" }, t("suffixNote")(sufixoAtivo)) : null, avisoMaior, nomeContainer),
      topo ? topo.look : null],
    acesso: [topo ? topo.web : null, h("label", { class: "field" }, t("lkNetwork"), h("div", { class: "combo" }, rede, setaRede, listaRede)), notaRede, avisoPorta, G.ports.el,
      h("div", { class: "cust-presets" }, h("button", { type: "button", class: "ghost", title: t("onlyHereHint"), onclick: () => G.ports.set(G.ports.read().map((p) => (p.opaque || p.raw ? p : { ...p, bind: "127.0.0.1" }))) }, t("onlyHere")),
        h("span", { class: "cust-note" }, t("onlyHereHint")))],
    dados: [G.volumes.el, G.env.el, !pre && a.has_data ? cartaoBackups(a) : null],
    recursos: [G.devices.el, h("div", { class: "cust-presets" }, gpu), S.ociRuntime && S.ociRuntime !== "crun" ? callout("warn", t("gpuRuntime")(S.ociRuntime)) : null, G.groups.el,
      h("div", { class: "cust-group" }, h("h4", {}, t("cLimits")), h("p", { class: "cust-note" }, d.limits.memory && d.limits.cpu ? t("limitsHint") : t("limitsOff")),
        usoAgora, slMem, slCpu)],
    avancado: [d.mode_dropin ? h("details", { class: "cust-group tech mode-adds", open: true }, h("summary", {}, t("modeAdds")), h("p", { class: "cust-note" }, t("modeAddsHint")),
        h("pre", { class: "mode-text" }, d.mode_dropin.trim())) : null,
      editUnit,
      h("div", { class: "cust-group" }, h("h4", {}, t("cRun")),
        h("label", { class: "field" }, t("cCommand"), campoComando), h("p", { class: "cust-note" }, t("cmdHint")),
        h("label", { class: "check" }, caixaInit, ` ${t("cInit")}`), h("p", { class: "cust-note" }, t("initHint"))),
      h("div", { class: "cust-group" }, h("h4", {}, t("cRestart")), reinicio),
      G.sysctls.el,
      h("details", { class: "cust-group tech adv", open: caps.some((c) => c.box.checked) },
        h("summary", {}, t("cCaps")), h("p", { class: "cust-note" }, t("capsHint")),
        h("div", { class: "caps" }, ...caps.map((c) => h("label", { class: "check cap", for: `cap-${unit}-${c.n}`, title: t("capInfo")[c.n] || c.n },
          c.box, h("span", {}, c.n, t("capInfo")[c.n] ? h("small", {}, t("capInfo")[c.n]) : null))))),
      ],
  };
  const ordem = [...(extras && extras.length ? ["obrig"] : []), "geral", "acesso", "dados", "recursos", "avancado"];
  const nomes = { obrig: t("secObrig"), geral: t("secGeral"), acesso: t("secAcesso"), dados: t("secDados"), recursos: t("secRecursos"), avancado: t("secAvancado") };
  const erros = Object.fromEntries(ordem.map((k) => [k, []]));
  const uls = Object.fromEntries(ordem.map((k) => [k, h("ul", { class: "cust-errors cust-live", hidden: true })]));
  const caixas = Object.fromEntries(ordem.map((k) => [k, h("div", { class: "cust-sec", role: "tabpanel", hidden: true },
    uls[k], ...(k === "obrig" ? extras : paineis[k]))]));
  const abas = h("nav", { class: "cust-secs", role: "tablist" }), barra = h("div", { class: "cust-changes", hidden: true });
  let ativa = ordem[0];
  const botaoAba = Object.fromEntries(ordem.map((k) => [k, h("button", { type: "button", role: "tab", "data-sec": k, onclick: () => irPara(k) }, nomes[k])]));
  const faltam = () => (extras || []).filter((x) => String(x.tagName || x.tag || "").toLowerCase() === "input" && (x.required || (x.attrs && x.attrs.required !== undefined)) && !String(x.value || "").trim());
  const mudados = (k) => (campos[k] || []).filter((c) => c.mudou());
  const classe = (msg) => (/^(porta|port|PublishPort)|\b(porta|port)\b/i.test(msg) ? "acesso" : /rede|network/i.test(msg) ? "acesso" : /^volume|vari[aá]vel|\.env|env/i.test(msg) ? "dados"
    : /dispositivo|device|grupo|group|mem[oó]ria|memory|cpu/i.test(msg) ? "recursos" : /capabilit|permiss|rein[ií]cio|restart/i.test(msg) ? "avancado" : "geral");
  function pintaBarra() {
    const lista = mudados(ativa);
    barra.hidden = !lista.length;
    fill(barra, h("span", {}, t("changedHere")), ...lista.map((c) => h("button", { type: "button", class: "chg", title: t("restoreField"),
      onclick: () => { c.restaurar(); recalc(); } }, `${c.r} ↺`)));
  }
  function recalc() {
    for (const k of ordem) {
      const m = mudados(k);
      for (const c of campos[k] || []) if (c.alvo && c.alvo.classList) c.alvo.classList.toggle("changed", m.includes(c));
      botaoAba[k].classList.toggle("changed", m.length > 0);
      botaoAba[k].classList.toggle("bad", erros[k].length > 0 || (k === "obrig" && faltam().length > 0));
    }
    pintaBarra();
    avisos();
    if (api2.aoMudar) api2.aoMudar();
  }
  function irPara(k) {
    ativa = k;
    for (const x of ordem) { caixas[x].hidden = x !== k; botaoAba[x].setAttribute("aria-selected", String(x === k)); }
    pintaBarra();
  }
  const el = h("form", { class: "cust", onsubmit: (ev) => ev.preventDefault() }, abas, barra, ...ordem.map((k) => caixas[k]), saida);
  fill(abas, ...ordem.map((k) => botaoAba[k]));
  irPara(ordem[0]);
  // What is wrong, as the person types: the server's own check (the preview), a moment after the last change, shown at the top of the
  // section it belongs to and as a red dot on its tab.
  let espera = null, vez = 0;
  async function validaAgora() {
    if (!$("custom").open) return;                  // the sheet was closed (a draft goes with it): nothing to check
    const minha = ++vez;
    let r;
    try { r = await api("/api/custom/preview", { unit, config: config(), ...(pre ? { pre: true } : {}) }); } catch (e) { return; }
    if (minha !== vez) return;
    for (const k of ordem) erros[k] = [];
    for (const m of r.errors || []) erros[classe(m)].push(m);
    for (const k of ordem) {
      const ul = uls[k];
      ul.hidden = !erros[k].length;
      fill(ul, ...erros[k].map((m) => h("li", {}, m)));
    }
    recalc();
  }
  const agenda = () => { recalc(); clearTimeout(espera); espera = setTimeout(validaAgora, 700); };
  for (const ev of ["input", "change", "click"]) el.addEventListener(ev, agenda);
  const api2 = { aoMudar: null };

  async function previa() {
    saida.hidden = false;
    try {
      const r = await api("/api/custom/preview", { unit, config: config(), ...(pre ? { pre: true } : {}) });
      fill(saida,
        r.errors.length ? h("ul", { class: "cust-errors" }, ...r.errors.map((e) => h("li", {}, e))) : null,
        r.warnings.length ? h("ul", { class: "cust-warn" }, ...r.warnings.map((w) => h("li", {}, w))) : null,
        r.changed ? h("details", { open: true }, h("summary", {}, t("fileToWrite")), h("pre", {}, r.text))
                  : (r.errors.length ? null : h("p", { class: "cust-note" }, t("nothingChanged"))),
        r.generated ? h("details", {}, h("summary", {}, t("generated")), h("pre", {}, r.generated)) : null);
      if (r.errors.length) irPara(classe(r.errors[0]));
      return r;
    } catch (e) { fill(saida, h("p", { class: "note" }, String(e.message))); return { errors: [String(e.message)], changed: false }; }
  }
  // What an imported file puts in the form: each group of rows, the permissions, the restart policy, the limits, the image, the network.
  const importar = (c) => {
    const ignorados = [];
    if (!c || typeof c !== "object") return ignorados;
    for (const g of ["ports", "volumes", "env", "devices", "groups", "sysctls"]) if (Array.isArray(c[g])) G[g].set(c[g].filter((x) => x && typeof x === "object"));
    if (Array.isArray(c.caps)) {
      const nomes = new Set(c.caps.map((x) => x && x.name));
      caps.forEach((k) => { k.box.checked = nomes.has(k.n); });
      for (const n of nomes) if (n && !caps.some((k) => k.n === n)) ignorados.push(`${t("cCaps")}: ${n}`);
    }
    if (typeof c.restart === "string" && d.restarts.includes(c.restart)) reinicio.value = c.restart;
    if (c.limits && typeof c.limits === "object") {
      if (typeof c.limits.memory === "string") slMem.definir(c.limits.memory);
      if (typeof c.limits.cpus === "string") slCpu.definir(c.limits.cpus);
    }
    if (typeof c.image === "string" && c.image) { const m = /^(.*?)(?::([^/:]+))?$/.exec(c.image); campoImagem.value = m[1]; campoTag.value = m[2] || ""; }
    if (typeof c.network === "string" && c.network) { rede.value = rotuloRede(c.network); avisoRede(); }
    if (c.envfile && typeof c.envfile === "object") envFile.forEach((f) => { if (typeof c.envfile[f.key] === "string") f.valor.value = c.envfile[f.key]; });
    recalc(); agenda();
    return ignorados;
  };
  recalc();
  const restaurarTudo = () => { for (const k of ordem) for (const c of campos[k] || []) if (c.mudou()) c.restaurar(); recalc(); };
  const mudancas = () => ordem.flatMap((k) => mudados(k).map((c) => ({ sec: k, r: c.r })));
  return { unit, el, d, config, previa, saida, guardada: !!guardada, raw: rawSec, drop: dropSec, mudancas, restaurarTudo, faltam, irPara, recalc, importar, temErro: () => ordem.some((k) => erros[k].length) || faltam().length > 0, set aoMudar(f) { api2.aoMudar = f; } };
}

// The `.container` as text, in the Customize screen: read it, change it, check it, keep it as the person's own.
function rawUnit(a, unit, d, pre) {
  d = { unit_source: "", repo_text: "", ...d };
  const salvo = pre && (S.preUnit[a.id] || {})[unit];
  const inicial = salvo !== undefined && salvo !== false ? salvo : d.unit_source;
  const area = h("textarea", { class: "raw", rows: 18, spellcheck: false, "aria-label": `${unit}.container`, id: `raw-${unit}` });
  area.value = inicial;
  const saida = h("div", { class: "cust-out" });
  const ack = h("input", { type: "checkbox", id: `rawack-${unit}` });
  const ackLinha = h("label", { class: "check", hidden: true }, ack, ` ${t("rawAck")}`);
  const estado = h("p", { class: "cust-note" });
  const atual = () => area.value;
  const difere = () => area.value.trim() !== d.repo_text.trim();
  const editado = () => area.value !== d.unit_source;          // against what is saved (installed) now
  const marca = () => { estado.textContent = difere() ? t("rawDiff") : t("rawSame"); };
  area.addEventListener("input", marca);
  marca();
  async function revisar() {
    let r;
    try { r = await api("/api/custom/unit-check", { unit, text: area.value }); }
    catch (e) { fill(saida, h("p", { class: "note" }, String(e.message))); return { errors: [String(e.message)], warnings: [] }; }
    fill(saida,
      r.errors.length ? h("ul", { class: "cust-errors" }, ...r.errors.map((x) => h("li", {}, x))) : null,
      r.warnings.length ? h("ul", { class: "cust-warn" }, ...r.warnings.map((x) => h("li", {}, x))) : null,
      !r.errors.length && !r.warnings.length ? h("p", { class: "cust-note" }, t("rawOk")) : null);
    ackLinha.hidden = !r.warnings.length;
    return r;
  }
  const el = h("details", { class: "cust-group tech raw-sec", open: !!d.custom_unit || (salvo !== undefined && salvo !== false) },
    h("summary", {}, t("rawTitle")),
    h("p", { class: "cust-note" }, d.custom_unit ? t("rawCustom") : t("rawRepo")),
    callout("warn", t("rawWarn")),
    area, estado,
    h("div", { class: "row" },
      h("button", { type: "button", class: "ghost", onclick: revisar }, t("rawCheck")),
      h("button", { type: "button", class: "ghost", onclick: () => { area.value = d.repo_text; marca(); } }, t("rawRestore")),
      h("button", { type: "button", class: "ghost", onclick: async () => {
        try { await navigator.clipboard.writeText(area.value); estado.textContent = t("rawCopied"); } catch (e) { /* no clipboard here */ }
      } }, t("rawCopy"))),
    saida, ackLinha,
    d.installed_text ? h("details", {}, h("summary", {}, t("rawRunning")),
      h("pre", {}, d.installed_text + (d.text ? `\n# ---- ${d.file} ----\n${d.text}` : ""))) : null);
  return { el, value: atual, difere, editado, revisar, ack: () => ack.checked, open: () => { el.open = true; }, colocar: (texto) => { area.value = texto; marca(); el.open = true; } };
}

// The person's own lines for a unit, as a Quadlet drop-in (`60-custom.conf`) beside the generated ones: they win over the mode's and the form's, and
// survive an update. Nothing in the repository changes. Saved with the install (before it) or at once (after it).
function dropinUnit(a, unit, d, pre) {
  const salvo = pre && (S.preDrop[a.id] || {})[unit];
  const guardado = d.custom_dropin || "";
  const inicial = salvo !== undefined && salvo !== false ? salvo : guardado;
  const area = h("textarea", { class: "raw drop", rows: 8, spellcheck: false, "aria-label": t("dpTitle"), id: `drop-${unit}`, placeholder: "[Container]\nEnvironment=KEY=value\n" });
  area.value = inicial;
  const saida = h("div", { class: "cust-out" });
  const ack = h("input", { type: "checkbox", id: `dropack-${unit}` });
  const ackLinha = h("label", { class: "check", hidden: true }, ack, ` ${t("rawAck")}`);
  const difere = () => area.value.trim() !== guardado.trim();
  async function revisar() {
    let r;
    try { r = await api("/api/custom/dropin-check", { unit, text: area.value }); }
    catch (e) { fill(saida, h("p", { class: "note" }, String(e.message))); return { errors: [String(e.message)], warnings: [] }; }
    fill(saida,
      r.errors.length ? h("ul", { class: "cust-errors" }, ...r.errors.map((x) => h("li", {}, x))) : null,
      r.warnings.length ? h("ul", { class: "cust-warn" }, ...r.warnings.map((x) => h("li", {}, x))) : null,
      !r.errors.length && !r.warnings.length ? h("p", { class: "cust-note" }, r.empty ? t("dpEmpty") : t("rawOk")) : null);
    ackLinha.hidden = !r.warnings.length;
    return r;
  }
  const el = h("details", { class: "cust-group tech drop-sec", open: !!guardado || (salvo !== undefined && salvo !== false) },
    h("summary", {}, t("dpTitle")),
    h("p", { class: "cust-note" }, t("dpHint")),
    area,
    h("div", { class: "row" },
      h("button", { type: "button", class: "ghost", onclick: revisar }, t("rawCheck")),
      h("button", { type: "button", class: "ghost", onclick: () => { area.value = guardado; saida.textContent = ""; } }, t("dpUndo"))),
    saida, ackLinha);
  return { el, value: () => area.value, difere, revisar, ack: () => ack.checked, open: () => { el.open = true; }, colocar: (texto) => { area.value = texto; el.open = true; } };
}

// A unit the repository changed after the install counts as an update; this says what changed, before it is applied.
async function showDrift(a, unidades) {
  $("p-drift-title").textContent = t("driftTitle")(unidades.map((u) => u.unit).join(", "));
  $("p-drift-hint").textContent = t("driftHint");
  const partes = [];
  for (const u of unidades) {
    try {
      const d = await api(`/api/drift?unit=${encodeURIComponent(u.unit)}`);
      if (a.id !== S.current) return;                           // the person went elsewhere meanwhile
      if (unidades.length > 1) partes.push(h("b", {}, u.unit), "\n");
      for (const linha of (d.diff || t("driftNone")).split("\n"))
        partes.push(h("span", { class: linha.startsWith("+") && !linha.startsWith("+++") ? "add" : linha.startsWith("-") && !linha.startsWith("---") ? "del" : "ctx" }, `${linha}\n`));
    } catch (e) { partes.push(String(e.message), "\n"); }
  }
  fill($("p-drift-diff"), ...partes);
}

// What the person sees: a sheet over the page, a tab per container, the fields of the chosen one, and the
// one thing to do at the bottom — Install (before the install) or Save and apply.
// Appearance and address, at the top of the app's own tab in the Customize sheet: the name the app shows, its icon (the address the
// icon comes from, which the field shows, or a path to a file on this server) and the colour behind it, and where Open goes. Everything
// is saved with the sheet, and anything left empty is the app's own default.
function formAparencia(a) {
  const lk = a.look || {};
  const campo = (rotulo, el) => h("label", { class: "field" }, rotulo, el);
  // The name shows as the field's own text, like the image's: written back as it is, it is no custom title at all.
  const nomeOriginal = a.name_default || a.name;
  const titulo = h("input", { type: "text", value: lk.title || nomeOriginal, placeholder: nomeOriginal, maxlength: "60", "aria-label": t("lkTitle") });
  // The icon in use: where it came from when the person set it, else the manifest's own (a path on this panel).
  const semV = (u) => String(u || "").replace(/\?v=\d+$/, "");        // the `?v=` is the file's date, there for the browser's cache: not for the person to read
  const iconeIni = semV(lk.icon_src || (a.icon_default || a.icon || ""));
  const campoIcone = h("input", { type: "text", value: iconeIni, spellcheck: "false", autocomplete: "off", "aria-label": t("lkIconUrl") });
  const img = h("img", { src: a.icon || "", alt: "", referrerpolicy: "no-referrer" });
  const placa = h("span", { class: "plate lg" }, img);
  decoratePlate(placa, a, img);
  // The logo for the theme: only an app with an `icon-dark.*` has the choice. The preview shows it at once.
  let tema = (lk.icon_theme === "light" || lk.icon_theme === "dark") ? lk.icon_theme : "";
  const tema0 = tema;
  const aplicaTema = () => logoEscuro(placa, { ...a, icon_cfg: { ...(a.icon_cfg || {}), bg: cor, bg2: cor2 }, look: { ...lk, icon_theme: tema } }, img);
  const campoTema = a.icon_dark ? h("select", { "aria-label": t("lkLogoTheme") },
    h("option", { value: "" }, t("lkLogoAuto")), h("option", { value: "light" }, t("lkLogoLight")), h("option", { value: "dark" }, t("lkLogoDark"))) : null;
  if (campoTema) { campoTema.value = tema; campoTema.addEventListener("change", () => { tema = campoTema.value; aplicaTema(); }); }
  // The colour: the swatch and the hex beside it say the same thing, and either one sets it.
  // The colour: a swatch and its hexadecimal, and optionally a second pair, which makes a gradient. Either of a pair sets it.
  const padraoApp = a.icon_cfg || {};          // the colours the app's manifest asks for: where the sheet starts, until the person picks others
  let cor0 = lk.icon_bg || padraoApp.bg || "", cor = cor0, cor20 = lk.icon_bg ? lk.icon_bg2 || "" : (padraoApp.bg2 || ""), cor2 = cor20;
  const par = (valor, rotulo, aoMudar) => {
    const seletor = h("input", { type: "color", value: valor || "#ffffff", "aria-label": rotulo });
    const hex = h("input", { type: "text", value: valor, placeholder: "#rrggbb", maxlength: "7", spellcheck: "false", autocomplete: "off", class: "hex", "aria-label": `${rotulo} (hex)` });
    seletor.addEventListener("input", () => { hex.value = seletor.value; aoMudar(seletor.value); });
    hex.addEventListener("input", () => {
      const v = hex.value.trim();
      if (/^#[0-9a-fA-F]{6}$/.test(v)) { seletor.value = v.toLowerCase(); aoMudar(v.toLowerCase()); } else if (!v) aoMudar("");
    });
    return { seletor, hex };
  };
  const pinta = () => {
    placa._cor = !!cor;
    if (img._info) img._aplica(img._info);         // the tone may change with the colour (a full-bleed logo takes a plate)
    if (cor) { placa.setAttribute("data-custom", "1"); placa.style.setProperty("--bgc", fundoIcone(cor, cor2)); } else placa.removeAttribute("data-custom");
    aplicaTema();                                  // the logo version follows the colour chosen
  };
  aplicaTema();
  // With no colour chosen, the swatch and the hint show the icon's own default (a tile icon's colour), not a blank.
  const rgbHex = (txt) => { const m = /rgb\((\d+), (\d+), (\d+)\)/.exec(txt || ""); return m ? `#${[1, 2, 3].map((i) => (+m[i]).toString(16).padStart(2, "0")).join("")}` : ""; };
  const c1 = par(cor, t("lkIconBg"), (v) => { cor = v; if (!cor) cor2 = ""; mostra(); pinta(); mostraPadrao(); });
  function mostraPadrao() {
    const p = rgbHex(placa._tile);
    c1.hex.placeholder = p || "#rrggbb";
    if (!cor && p) { c1.seletor.value = p; c1.hex.value = p; }       // the default is real text, to select and copy; it is not a chosen colour until it is changed
    c1.hex.classList.toggle("is-default", !cor && !!p);
  }
  mostraPadrao();
  img.addEventListener("load", mostraPadrao);
  const c2 = par(cor2, t("lkIconBg2"), (v) => { cor2 = v; pinta(); });
  const campoCor = c1.seletor, campoHex = c1.hex;
  const grupo2 = h("span", { class: "look-color-2" }, h("span", { class: "look-color-label" }, "→"), c2.seletor, c2.hex);
  const degrade = h("button", { type: "button", class: "link", onclick: () => {
    if (cor2 || !cor) { cor2 = ""; c2.hex.value = ""; } else { cor2 = "#7b9bff"; c2.hex.value = cor2; c2.seletor.value = cor2; }
    mostra(); pinta(); } }, "");
  const semCor = h("button", { type: "button", class: "link", onclick: () => { cor = ""; cor2 = ""; c1.hex.value = ""; c2.hex.value = ""; mostra(); pinta(); mostraPadrao(); } }, t("lkIconBgNone"));
  // The second pair and the gradient button follow the first colour: with none there is nothing to blend.
  function mostra() {
    grupo2.hidden = !cor2;
    degrade.hidden = !cor;
    degrade.textContent = cor2 ? t("lkNoGradient") : t("lkGradient");
  }
  mostra();
  // The Web UI: a row for each network the app is reached on (the tailnet's, the local one, or both), with that address as the hint.
  const w0 = webuiDe(a), modo = acessoDe(a), x0 = a.web[0] || {};
  const alvos = [];
  if (modo !== "local") alvos.push(["tailnet", t("lkOpenTailnet"), x0.tailnet || ""]);
  if (modo !== "tailnet") alvos.push(["local", t("lkOpenLocal"), x0.local || ""]);
  const linhas = alvos.map(([id, rotulo, url]) => {
    let u = null;
    try { u = new URL(url); } catch (e) { /* no usable address */ }
    const p0 = w0[id] || {};
    const nome = (r) => `${r} (${rotulo})`;
    const esquema = h("select", { "aria-label": nome(t("lkScheme")) }, h("option", { value: "" }, `${u ? u.protocol.replace(":", "") : "http"} (${t("lkDefault")})`),
      h("option", { value: "http" }, "http"), h("option", { value: "https" }, "https"));
    esquema.value = p0.scheme || "";
    // The fields hold the address Open goes to, as real text (selectable, copyable): what is set, or else the app's own default.
    // What equals the default is read back as "not set", so the default is never saved as if it were a choice.
    const dHost = u ? u.hostname : "", dPorta = u ? (u.port || (u.protocol === "https:" ? "443" : "80")) : "80", dCaminho = u ? (u.pathname || "/") : "/";
    const host = h("input", { type: "text", value: p0.host || dHost, placeholder: dHost || "host", spellcheck: "false", autocomplete: "off", "aria-label": nome(t("lkHost")) });
    const porta = h("input", { type: "text", inputmode: "numeric", value: p0.port ? String(p0.port) : dPorta, placeholder: dPorta, "aria-label": nome(t("lkPort")) });
    const caminho = h("input", { type: "text", value: p0.path || dCaminho, placeholder: dCaminho, spellcheck: "false", autocomplete: "off", "aria-label": nome(t("lkPath")) });
    const sem = (v, padrao) => (v.trim() === padrao ? "" : v.trim());
    const ler = () => ({ scheme: esquema.value, host: sem(host.value, dHost), port: sem(porta.value, dPorta), path: sem(caminho.value, dCaminho) });
    const el = h("div", { class: "web-row" }, h("div", { class: "web-net" }, rotulo),
      h("div", { class: "web-ui" }, esquema, host, h("span", { class: "web-colon" }, ":"), porta, caminho));
    const aplicar = (w) => { esquema.value = (w && w.scheme) || ""; host.value = (w && w.host) || dHost; porta.value = w && w.port ? String(w.port) : dPorta; caminho.value = (w && w.path) || dCaminho; };
    const reset = () => { esquema.value = p0.scheme || ""; host.value = p0.host || dHost; porta.value = p0.port ? String(p0.port) : dPorta; caminho.value = p0.path || dCaminho; };
    return { id, el, ler, reset, aplicar, inicial: { scheme: p0.scheme || "", host: p0.host || "", port: p0.port ? String(p0.port) : "", path: p0.path || "" } };
  });
  const aviso = h("p", { class: "cust-note", role: "status" });
  const look = h("div", { class: "look cust-group" },
    h("h4", {}, t("tabLook")),
    campo(t("lkTitle"), titulo),
    h("div", { class: "look-icon" }, placa,
      h("div", { class: "look-icon-fields" },
        campo(t("lkIconUrl"), campoIcone),
        ...(campoTema ? [campo(t("lkLogoTheme"), campoTema)] : []),
        h("div", { class: "look-color" }, h("span", { class: "look-color-label" }, t("lkIconBg")), campoCor, campoHex, grupo2, degrade, semCor))),
    h("p", { class: "cust-note" }, t("lkIconHint")),
    aviso);
  const web = h("div", { class: "cust-group" }, h("h4", {}, t("lkWebUi")),
    ...linhas.map((l) => l.el),
    h("p", { class: "cust-note" }, t("lkWebHint")));
  const el = h("div", { class: "look" }, look, web);
  // A network not shown now (the rule changed) keeps what was saved for it.
  const webui = () => ({ ...Object.fromEntries(["tailnet", "local"].filter((id) => w0[id] && !linhas.some((l) => l.id === id)).map((id) => [id, w0[id]])),
    ...Object.fromEntries(linhas.map((l) => [l.id, l.ler()])) });
  const tituloProprio = () => (titulo.value.trim() === nomeOriginal ? "" : titulo.value.trim());
  const atual = () => ({ title: tituloProprio(), icon_bg: cor, icon_bg2: cor2, icon_theme: tema, webui: webui() });
  const inicial = JSON.stringify({ title: lk.title || "", icon_bg: cor0, icon_bg2: cor20, icon_theme: tema0, webui: { ...Object.fromEntries(["tailnet", "local"].filter((id) => w0[id] && !linhas.some((l) => l.id === id)).map((id) => [id, w0[id]])),
    ...Object.fromEntries(linhas.map((l) => [l.id, l.inicial])) } });
  // True when something was saved (so the screen knows to reload). An icon field left as it was is no change; the manifest's own
  // address written back puts the original icon again; anything else is fetched (https://…) or read (a path), and an error stops the save.
  const salvar = async () => {
    let mudou = false;
    const ic = campoIcone.value.trim();
    if (ic !== iconeIni.trim()) {
      mudou = true;
      aviso.textContent = t("working");
      try {
        if (!ic || ic === semV(a.icon_default)) await api("/api/look/icon", { app: a.id, remove: true });
        else await api("/api/look/icon", { app: a.id, url: ic });
        aviso.textContent = "";
      } catch (e) { aviso.textContent = String(e.message); throw e; }
    }
    if (JSON.stringify(atual()) !== inicial) { await api("/api/look", { app: a.id, ...atual() }); mudou = true; }
    return mudou;
  };
  // What the "changes" bar of the sheet follows: each part of the look, what it was, and how to put it back.
  const iniWeb = JSON.stringify(webui());
  const campos = {
    look: [
      { r: t("lkTitle"), alvo: titulo, mudou: () => titulo.value.trim() !== (lk.title || nomeOriginal).trim(), restaurar: () => { titulo.value = lk.title || nomeOriginal; } },
      { r: t("lkIconUrl"), alvo: campoIcone, mudou: () => campoIcone.value.trim() !== iconeIni.trim(), restaurar: () => { campoIcone.value = iconeIni; } },
      ...(campoTema ? [{ r: t("lkLogoTheme"), alvo: campoTema, mudou: () => tema !== tema0, restaurar: () => { tema = tema0; campoTema.value = tema0; aplicaTema(); } }] : []),
      { r: t("lkIconBg"), alvo: campoHex, mudou: () => cor !== cor0 || cor2 !== cor20,
        restaurar: () => { cor = cor0; cor2 = cor20; c1.hex.value = cor0; c2.hex.value = cor20; if (cor0) c1.seletor.value = cor0; mostra(); pinta(); mostraPadrao(); } }],
    web: [{ r: t("lkWebUi"), alvo: web, mudou: () => JSON.stringify(webui()) !== iniWeb, restaurar: () => linhas.forEach((l) => l.reset()) }],
  };
  // The look as a file (export) and from a file (import).
  const exportar = () => ({ ...atual(), icon: campoIcone.value.trim() });
  const importar = (l) => {
    if (!l || typeof l !== "object") return;
    titulo.value = typeof l.title === "string" && l.title ? l.title : (lk.title || nomeOriginal);
    campoIcone.value = typeof l.icon === "string" && l.icon ? l.icon : iconeIni;
    cor = /^#[0-9a-fA-F]{6}$/.test(l.icon_bg || "") ? l.icon_bg.toLowerCase() : ""; cor2 = cor && /^#[0-9a-fA-F]{6}$/.test(l.icon_bg2 || "") ? l.icon_bg2.toLowerCase() : "";
    c1.hex.value = cor; c2.hex.value = cor2; if (cor) c1.seletor.value = cor; if (cor2) c2.seletor.value = cor2;
    mostra(); pinta(); mostraPadrao();
    if (campoTema) { tema = l.icon_theme === "light" || l.icon_theme === "dark" ? l.icon_theme : ""; campoTema.value = tema; aplicaTema(); }
    if (l.webui && typeof l.webui === "object") for (const r of linhas) if (l.webui[r.id] && typeof l.webui[r.id] === "object") r.aplicar(l.webui[r.id]);
  };
  return { el, look, web, campos, salvar, exportar, importar };
}

async function showCustom(a, unit, pre = false, inst = null, estado = null, soExportar = false) {
  // A new instance's container name is the main unit's: what the install mode picks (Toolbx: toolbx-<system>-<name>) changes its prefix.
  if (inst && inst.nome && a.main_unit && a.main_unit.endsWith(`-${inst.nome}`)) inst.prefixo = a.main_unit.slice(0, a.main_unit.length - inst.nome.length);
  const todas = pre ? a.units : a.units.filter((u) => u.installed);
  const principal = a.units.find((u) => u.unit === a.main_unit) || mainUnit(a);
  // The app itself first, then its helpers (database, cache, workers) in their own tabs.
  const unidades = [...todas].sort((x, y) => (y === principal) - (x === principal));
  unit = unit || (principal && unidades.includes(principal) ? principal : unidades[0]).unit;
  const aparencia = formAparencia(a);
  // What the install cannot go on without (a password the app asks for, a variable with no default): at the top of the sheet, marked as required,
  // and Install waits until it is filled in. Not for an instance (it has none of its own).
  const donos = pre && !inst ? needs(a) : [];
  const obrig = pre && !inst ? [...donos.flatMap((x) => { const c = asksFields(x); return c.length ? [h("h4", {}, t("requiredOf")(x.name)), ...c] : []; }), ...asksFields(a)] : [];
  // The install mode the app offers (app.json "options"): at the top of General, and choosing another redraws the containers it switches on.
  const escolhas = Object.fromEntries((a.options || []).map((o) => [o.key, (S.opcoes[a.id] || {})[o.key] || o.chosen]));
  const perguntas = pre && !inst ? (a.choices || []).map((c) => {
    const chave = `${c.unit || ""}|${c.key}`, sel = h("select", { "aria-label": choiceText(c.question) }, ...c.options.map((o) => h("option", { value: o.value }, o.label || o.value)));
    sel.value = (S.respostas[a.id] || {})[chave] || c.options[0].value;
    sel.addEventListener("change", () => { (S.respostas[a.id] = S.respostas[a.id] || {})[chave] = sel.value; mostra(); });
    const v = a.variants && a.variants.choice === c.key;
    const nota = h("p", { class: "cust-note" });
    const mostra = () => { const x = v && a.variants.values[sel.value]; nota.textContent = x ? t("variantNote")(x.title, `${a.id}-${x.name}`) : ""; };
    mostra();
    return [h("label", { class: "field" }, choiceText(c.question), sel), ...(a.own_iso && v ? [campoIso(a, sel)] : []), nota];
  }).flat() : [];
  const opcoesVivas = a.options_locked ? [] : a.options || [];
  const trocarOpcao = async (o, valor, volta) => {
    const novas = { ...escolhas, [o.key]: valor };
    const guardado = { look: aparencia.exportar(), units: Object.fromEntries(formas.map((f) => [chaveDe(f), f.config()])) };
    try {
      const r = await api(`/api/catalog-option?app=${encodeURIComponent(a.id)}&lang=${S.lang}&${Object.entries(novas).map(([k, v]) => `option=${encodeURIComponent(`${k}=${v}`)}`).join("&")}`);
      S.opcoes[a.id] = novas;
      await showCustom(r.app, null, true, inst, guardado);
    } catch (e) { toast(String(e.message)); volta(); }
  };
  // A grouped yes/no option is a checkbox under the group's title; the rest are lists.
  const comoCaixa = (o) => o.group && o.values.length === 2;
  const campoDe = (o) => {
    if (comoCaixa(o)) {
      const ligado = o.values.find((v) => v.value !== o.default) || o.values[1];
      const cx = h("input", { type: "checkbox", checked: escolhas[o.key] === ligado.value });
      const outro = o.values.find((v) => v !== ligado);
      cx.addEventListener("change", () => trocarOpcao(o, cx.checked ? ligado.value : outro.value, () => { cx.checked = !cx.checked; }));
      return h("label", { class: "check opt-check" }, cx, h("span", {}, h("strong", {}, askText(o.question)), h("small", { class: "muted" }, askText(ligado.label))));
    }
    const sel = h("select", { "aria-label": askText(o.question) }, ...o.values.map((v) => h("option", { value: v.value, selected: v.value === escolhas[o.key] }, askText(v.label))));
    sel.value = escolhas[o.key];
    sel.addEventListener("change", () => trocarOpcao(o, sel.value, () => { sel.value = escolhas[o.key]; }));
    return h("label", { class: "field" }, askText(o.question), sel);
  };
  const soltas = opcoesVivas.filter((o) => !comoCaixa(o)), caixas = opcoesVivas.filter(comoCaixa);
  const modo = pre && (opcoesVivas.length || (a.options || []).length && !a.options_locked || perguntas.length) ? h("div", { class: "cust-group install-mode" }, h("h4", {}, t("installMode")),
    ...perguntas, ...soltas.map(campoDe),
    ...(soltas.length ? [callout("info", t("installModeHint"))] : [])) : null;
  const conteudo = pre && caixas.length ? h("div", { class: "cust-group install-content" }, h("h4", {}, askText(caixas[0].group)), ...caixas.map(campoDe)) : null;
  const modoTudo = modo && conteudo ? h("div", {}, modo, conteudo) : modo || conteudo;
  const chaveDe = (f) => (principal && f.unit === principal.unit ? "main" : f.unit.startsWith(`${a.id}-`) ? f.unit.slice(a.id.length + 1) : f.unit);
  const formas = [];
  try { for (const u of unidades) formas.push(await formDaUnidade(a, u, pre, u === principal ? aparencia : null, u === principal ? obrig : null, u === principal ? inst : null, u === principal ? modoTudo : null)); }
  catch (e) { return section(h("p", { class: "note" }, String(e.message))); }
  if (estado) {
    aparencia.importar(estado.look);
    for (const f of formas) { const c = estado.units[chaveDe(f)]; if (c) f.importar(c); }
  }
  let ativa = formas.find((f) => f.unit === unit) || formas[0];
  const corpo = $("c-body"), abas = $("c-tabs");
  $("c-title").textContent = pre ? `${t("install")} ${a.name}` : `${t("customize")} · ${a.name}`;

  // Export and import: the choices of the sheet as a file (never the secrets typed under Required), and back.
  const baseId = inst ? inst.base.id : a.id;
  const chave = chaveDe;
  const exportar = () => {
    // What was written by hand goes too: the `.container` kept as the person's own, and the drop-in lines, per unit (only when they differ from the repository's).
    const proprio = {};
    for (const f of formas) {
      const x = {};
      if (f.raw && f.raw.difere()) x.container = f.raw.value();
      if (f.drop && f.drop.difere()) x.dropin = f.drop.value();
      if (Object.keys(x).length) proprio[chave(f)] = x;
    }
    const dados = { qh_custom: 1, app: baseId, name: a.name_default || a.name, look: aparencia.exportar(), units: Object.fromEntries(formas.map((f) => [chave(f), f.config()])),
      ...(Object.keys(proprio).length ? { own: proprio } : {}) };
    baixar(`${baseId}-${t("expFile")}.json`, JSON.stringify(dados, null, 2));
    toast(t("expDone"));
  };
  const arquivo = h("input", { type: "file", accept: "application/json,.json", hidden: true, "aria-hidden": "true", tabindex: "-1" });
  arquivo.addEventListener("change", async () => {
    const f = arquivo.files && arquivo.files[0];
    if (!f) return;
    if (f.size > 262144) return toast(t("impBad"));
    let dados;
    try { dados = JSON.parse(await f.text()); } catch (e) { return toast(t("impBad")); }
    if (!dados || dados.qh_custom !== 1 || !dados.units || typeof dados.units !== "object") return toast(t("impBad"));
    if (dados.app !== baseId) return toast(t("impWrongApp")(dados.app, baseId));
    const ignorados = []; let n = 0;
    aparencia.importar(dados.look);
    for (const fo of formas) { const c = dados.units[chave(fo)]; if (c) { ignorados.push(...fo.importar(c)); n++; } }
    for (const k of Object.keys(dados.units)) if (!formas.some((fo) => chave(fo) === k)) ignorados.push(`${t("expUnit")} ${k}`);
    // the hand-written parts come into the editors of the sheet, to be checked there like anything typed
    for (const [k, x] of Object.entries(dados.own && typeof dados.own === "object" ? dados.own : {})) {
      const fo = formas.find((q) => chave(q) === k);
      if (!fo || !x || typeof x !== "object") { ignorados.push(`${t("expUnit")} ${k}`); continue; }
      if (typeof x.container === "string" && fo.raw) fo.raw.colocar(x.container);
      if (typeof x.dropin === "string" && fo.drop) fo.drop.colocar(x.dropin);
    }
    atualiza();
    toast(ignorados.length ? t("impPartial")(n, ignorados.join(", ")) : t("impOk")(n));
    try { arquivo.value = ""; } catch (e) { /* the same file can be chosen again */ }
  });
  // The count of changes, a way back to the original, and the main button (Install waits for what is required).
  const cont = h("span", { class: "cust-count", role: "status" });
  const restaurarTudo = h("button", { type: "button", class: "link foot-link", onclick: () => { formas.forEach((f) => f.restaurarTudo()); atualiza(); } }, formas.length > 1 ? t("restoreEvery") : t("restoreAll"));
  const restaurarEste = h("button", { type: "button", class: "link foot-link", onclick: () => { ativa.restaurarTudo(); atualiza(); } }, t("restoreThis"));
  const principalBtn = h("button", { type: "button", onclick: () => (pre ? confirmarInstalacao() : aplicar()) }, pre ? t("install") : t("saveApply"));
  const salvarBtn = pre ? null : h("button", { type: "button", class: "ghost", title: t("saveOnlyHint"), onclick: () => aplicar(true) }, t("saveOnly"));
  function atualiza() {
    const n = formas.reduce((s, f) => s + f.mudancas().length, 0), falta = formas.some((f) => f.faltam().length);
    const por = formas.map((f) => [rotuloUnid(f), f.mudancas().length]).filter(([, k]) => k);
    cont.textContent = n ? (formas.length > 1 ? `${t("changesCount")(n)} (${por.map(([r, k]) => `${r} ${k}`).join(" · ")})` : t("changesCount")(n)) : "";
    restaurarTudo.hidden = !n;
    restaurarEste.hidden = formas.length < 2 || !ativa || !ativa.mudancas().length;
    if (typeof pintaChips === "function" && chipsUnid) pintaChips();
    principalBtn.disabled = !!(pre && falta);
    principalBtn.title = pre && falta ? t("fillRequired") : "";
  }
  // "See what will be written": a quiet link; the preview opens in the sheet, under the fields, and the link closes it again.
  const verEscrito = h("button", { type: "button", class: "link foot-link", onclick: async () => {
    if (!ativa.saida.hidden) { ativa.saida.hidden = true; } else { await ativa.previa(); ativa.saida.scrollIntoView && ativa.saida.scrollIntoView({ block: "nearest" }); }
    rotuloVer();
  } });
  const rotuloVer = () => { verEscrito.textContent = ativa && !ativa.saida.hidden ? t("previewHide") : t("previewBtn"); };
  // The containers: one chip each, "App" or the role and the name ("Database · postgres"), a dot when something in it changed (or is wrong).
  const nomeCurto = (x) => (x.unit.startsWith(`${a.id}-`) ? x.unit.slice(a.id.length + 1) : x.unit);
  const rotuloUnid = (x) => (x.unit === (principal && principal.unit) ? t("roleApp") : (() => { const p = papelDe(x.unit, (x.d && (x.d.image_override || "")) || ""); return p ? t(`role_${p}`) : t("roleHelper"); })());
  // A helper container is named by the program it runs ("PostgreSQL", "Redis"), short and telling; the role is in the tooltip. A program not on the
  // list falls back to the role ("Database" when it is the only one) or the role and the short name; two of the same program keep the short name.
  const ehApp = (x) => x.unit === (principal && principal.unit);
  const imagemDe = (x) => (x.d && x.d.image_override) || (a.units.find((u) => u.unit === x.unit) || {}).image || "";
  const papelUnid = (x) => (ehApp(x) ? null : papelDe(x.unit, imagemDe(x)));
  const motores = formas.map((x) => (ehApp(x) ? null : motorDe(imagemDe(x).replace(/@sha256:.*/, "").replace(/:[^/]*$/, ""), x.unit)));
  const bancos = formas.filter((x) => papelUnid(x) === "db").length;
  // The name the app gives the container itself (app.json units.<unit>.title), in the language of the panel.
  const tituloDe = (x) => { const tt = (a.units.find((u) => u.unit === x.unit) || {}).title; return tt ? (typeof tt === "string" ? tt : tt[S.lang] || tt.en || "") : ""; };
  // With no program and no title, the container is named by what its unit says, in words ("doory-api-2h" of the instance "2h" → "Api"), not by "Auxiliar".
  const nomeLegivel = (x) => { let n = nomeCurto(x); const sufixo = a.instance_of ? a.id.slice(a.instance_of.length) : ""; if (sufixo && n.endsWith(sufixo)) n = n.slice(0, -sufixo.length); n = n.replace(new RegExp(`^${(a.instance_of || a.id).replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}-`), ""); return n.replace(/[-_]+/g, " ").replace(/^\p{L}/u, (c) => c.toUpperCase()); };
  const nomeDeUnid = (x, i) => {
    if (ehApp(x)) return t("roleApp");
    if (tituloDe(x)) return tituloDe(x);
    if (motores[i]) return motores.filter((m) => m === motores[i]).length > 1 ? `${motores[i]} · ${nomeCurto(x)}` : motores[i];
    return papelUnid(x) === "db" && bancos === 1 ? t("role_db") : nomeLegivel(x);
  };
  const chipsUnid = formas.map((x, i) => h("button", { type: "button", role: "tab", onclick: () => mostrar(x),
    title: ehApp(x) ? "" : `${papelUnid(x) ? t(`role_${papelUnid(x)}`) : t("roleHelper")} · ${nomeCurto(x)}${imagemDe(x) ? ` · ${imagemDe(x).replace(/@sha256:.*/, "")}` : ""}` }, nomeDeUnid(x, i)));
  const pintaChips = () => formas.forEach((x, i) => {
    chipsUnid[i].setAttribute("aria-selected", String(x === ativa));
    chipsUnid[i].classList.toggle("changed", x.mudancas().length > 0);
    chipsUnid[i].classList.toggle("bad", x.temErro());
  });
  const mostrar = (f) => {
    ativa = f;
    rotuloVer();
    fill(abas, h("span", { class: "units-label" }, t("unitsLabel")), ...chipsUnid);
    pintaChips();
    atualiza();
    abas.hidden = formas.length < 2;
    fill(corpo, inst ? inst.linha : null, pre ? h("p", { class: "cust-note" }, t("preIntro")) : h("p", { class: "cust-note" }, t("custIntro")), f.el);
  };

  // Every unit with a change is checked first; the first with an error is brought forward and nothing goes on.
  const conferir = async () => {
    for (const f of formas) {
      const r = await f.previa();
      if (r.errors.length) { mostrar(f); return null; }
      f.r = r;
    }
    return formas.filter((f) => f.r.changed);
  };
  const confirmarInstalacao = async () => {      // not `instalar`: that name is the global one this ends in (instalar(id, values))
    if (a.variants && !inst) {
      // The system is chosen in the form (windows-11, windows-xp…), so the app the look belongs to does not exist yet: it goes with the install.
      const { icon, ...visual } = aparencia.exportar();
      const mudou = Object.entries(visual).some(([k, v]) => k !== "webui" && v) || Object.values(visual.webui || {}).some((w) => Object.values(w).some(Boolean));
      if (mudou) S.preLook[a.id] = visual; else delete S.preLook[a.id];
    } else {
      try { await aparencia.salvar(); } catch (e) { mostrar(formas.find((f) => f.unit === (principal && principal.unit)) || formas[0]); return; }
    }
    const mudadas = await conferir();
    if (!mudadas) return;
    if (mudadas.length && formas.some((f) => f.raw.difere() && mudadas.includes(f))) {   // both at once: the code wins
      const f = formas.find((x) => x.raw.difere() && mudadas.includes(x));
      mostrar(f); f.raw.open();
      fill(f.el.querySelector(".raw-sec .cust-out") || f.el, h("p", { class: "note" }, t("rawFormOff")));
    }
    // A unit rewritten whole is reviewed first; its form is not applied (the code is the change).
    const proprias = {};
    let precisaAck = false;
    for (const f of formas) {
      if (!f.raw.difere()) continue;
      const rv = await f.raw.revisar();
      if (rv.errors.length) { mostrar(f); f.raw.open(); return; }
      if (rv.warnings.length && !f.raw.ack()) { precisaAck = true; mostrar(f); f.raw.open(); }
      proprias[f.unit] = f.raw.value();
    }
    if (precisaAck) return;
    const proprios = {};
    for (const f of formas) {
      if (!f.drop.difere()) continue;
      const rv = await f.drop.revisar();
      if (rv.errors.length) { mostrar(f); f.drop.open(); return; }
      if (rv.warnings.length && !f.drop.ack()) { mostrar(f); f.drop.open(); return; }
      proprios[f.unit] = f.drop.value();
    }
    if (Object.keys(proprios).length) { S.preDrop[a.id] = proprios; S.preDropAck[a.id] = true; } else { delete S.preDrop[a.id]; delete S.preDropAck[a.id]; }
    S.preCustom[a.id] = {};
    for (const f of mudadas) if (!(f.unit in proprias)) S.preCustom[a.id][f.unit] = f.config();
    if (!Object.keys(S.preCustom[a.id]).length) delete S.preCustom[a.id];
    if (Object.keys(proprias).length) { S.preUnit[a.id] = proprias; S.preUnitAck[a.id] = true; } else { delete S.preUnit[a.id]; delete S.preUnitAck[a.id]; }
    if (inst) {
      const custom = S.preCustom[a.id] || null, unidades = S.preUnit[a.id] || null, ack = !!S.preUnitAck[a.id], linhas = S.preDrop[a.id] || null;
      inst.manter = true;
      $("custom").close();
      await installFlow(inst.base, () => api("/api/run", { app: inst.base.id, action: "install", instance: inst.nome,
        ...(Object.keys(escolhas).length ? { options: { ...escolhas } } : {}),
        ...(custom ? { custom } : {}), ...(unidades ? { custom_units: unidades, ack } : {}), ...(linhas ? { custom_dropins: linhas, ack_dropin: true } : {}) }), {});
      delete S.preCustom[a.id]; delete S.preUnit[a.id]; delete S.preUnitAck[a.id]; delete S.preDrop[a.id]; delete S.preDropAck[a.id];
      return;
    }
    const valores = { secrets: {}, vars: {}, options: { ...escolhas } };
    if (Object.keys(escolhas).length) S.opcoes[a.id] = { ...escolhas };
    for (const x of obrig) {
      if (x.dataset && x.dataset.secret && x.value) valores.secrets[x.dataset.secret] = x.value;
      else if (x.dataset && x.dataset.var && x.value) valores.vars[x.dataset.var] = x.value;
    }
    $("custom").close();
    if ($("panel").open) { await plan("install"); preencherForm(valores); } else await instalar(a.id, valores);
  };
  const aplicar = async (adiar = false) => {
    // A unit whose code was edited is saved as the person's own first (reviewed, and the warnings acknowledged).
    const editadas = formas.filter((f) => f.raw.editado());
    for (const f of editadas) {
      const rv = await f.raw.revisar();
      if (rv.errors.length || (rv.warnings.length && !f.raw.ack())) { mostrar(f); f.raw.open(); return; }
    }
    const linhasEditadas = formas.filter((f) => f.drop.difere());
    for (const f of linhasEditadas) {
      const rv = await f.drop.revisar();
      if (rv.errors.length || (rv.warnings.length && !f.drop.ack())) { mostrar(f); f.drop.open(); return; }
    }
    let olhou = false;
    try { olhou = await aparencia.salvar(); } catch (e) { mostrar(formas.find((f) => f.unit === (principal && principal.unit)) || formas[0]); return; }
    const mudadas = editadas.length ? [] : await conferir();
    if (!mudadas) return;
    if (!mudadas.length && !editadas.length && !linhasEditadas.length) { if (olhou) { $("custom").close(); await load(); } return; }
    $("custom").close();
    // A whole .container is written by qh with its own restart, so it cannot wait: then everything applies.
    const adia = adiar === true && !editadas.length;
    for (const f of editadas)
      await follow(() => api("/api/custom/unit-save", { unit: f.unit, text: f.raw.value(), ack: f.raw.ack() }));
    for (const f of mudadas) await follow(() => api("/api/custom/apply", { unit: f.unit, config: f.config(), ...(adia ? { defer: true } : {}) }));
    for (const f of linhasEditadas) await follow(() => api("/api/custom/dropin-save", { unit: f.unit, text: f.drop.value(), ack: f.drop.ack(), ...(adia ? { defer: true } : {}) }));
  };
  const reverter = async () => {
    $("custom").close();
    await follow(() => api("/api/custom/reset", { unit: ativa.unit }));
  };
  const descartar = () => {
    delete S.preCustom[a.id];
    delete S.preUnit[a.id];
    delete S.preUnitAck[a.id];
    delete S.preDrop[a.id]; delete S.preDropAck[a.id];
    $("custom").close();
    showCustom(a, ativa.unit, true);
  };

  fill($("c-foot"),
    verEscrito,
    h("button", { type: "button", class: "link foot-link", title: t("expHint"), onclick: exportar }, t("expBtn")),
    h("button", { type: "button", class: "link foot-link", title: t("impHint"), onclick: () => arquivo.click && arquivo.click() }, t("impBtn")),
    arquivo,
    pre && (S.preCustom[a.id] || S.preUnit[a.id] || S.preDrop[a.id]) ? h("button", { type: "button", class: "danger", onclick: descartar }, t("preDiscard")) : null,
    !pre && formas.some((f) => f.d.pending) ? h("button", { type: "button", class: "link foot-link", onclick: async () => {
      const f = formas.find((x) => x.d.pending); $("custom").close(); await follow(() => api("/api/custom/commit", { unit: f.unit })); } }, t("pendingApply")) : null,
    !pre && formas.some((f) => f.d.pending) ? h("button", { type: "button", class: "link foot-link", onclick: async () => {
      const f = formas.find((x) => x.d.pending); $("custom").close(); await follow(() => api("/api/custom/discard", { unit: f.unit })); } }, t("pendingDiscard")) : null,
    !pre && formas.some((f) => f.d.override) ? h("button", { type: "button", class: "danger", onclick: reverter }, t("revertBtn")) : null,
    !pre && formas.some((f) => f.d.custom_unit) ? h("button", { type: "button", class: "danger", title: t("rawUnitReset"), onclick: async () => {
      const f = formas.find((x) => x.d.custom_unit && x.unit === ativa.unit) || formas.find((x) => x.d.custom_unit);
      $("custom").close();
      await follow(() => api("/api/custom/unit-reset", { unit: f.unit }));
    } }, t("rawRestore")) : null,
    cont, restaurarEste, restaurarTudo,
    h("span", { class: "grow" }),
    h("button", { type: "button", class: "ghost", onclick: () => $("custom").close() }, t("cancel")),
    salvarBtn, principalBtn);
  formas.forEach((f) => { f.aoMudar = atualiza; });
  atualiza();
  $("custom").onkeydown = (ev) => { if ((ev.ctrlKey || ev.metaKey) && ev.key === "Enter" && !principalBtn.disabled) { ev.preventDefault(); principalBtn.click(); } };
  mostrar(ativa);
  if (soExportar) { exportar(); return; }           // the file of an installed app straight from Settings, without the sheet
  if (!$("custom").open) $("custom").showModal();
}

// The settings of a service: its .env, as the .example files lay it out. An
// optional setting ships commented out; ticking it turns it on, unticking an
// active one comments it out again. Only what changed is sent.
// The box for one setting, by the type its .env.example declares (`# type: number`): the right input
// for the browser to validate, and `read()` for what goes back. A value the type would not hold
// (the file says `4G` for a number) stays a text box, so opening the form never blanks it.
const unquote = (v) => String(v).trim().replace(/^["']|["']$/g, "");
function envInput(e, id) {
  const tipo = e.type || "text";
  if (tipo === "bool" && e.bool) {
    const [on, off] = e.bool;
    const el = h("input", { id, type: "checkbox", checked: unquote(e.value).toLowerCase() === on.toLowerCase(), disabled: !e.active });
    return { el, read: () => (el.checked ? on : off) };
  }
  const v = unquote(e.value);
  const servePara = { number: v === "" || (v.trim() !== "" && !Number.isNaN(Number(v))),
                      email: true, url: true, ip: true, password: true }[tipo];
  const html = !servePara ? (e.sensitive ? "password" : "text")
    : { password: "password", number: "number", email: "email", url: "url" }[tipo] || (e.sensitive ? "password" : "text");
  const el = h("input", { id, type: html, value: e.value, autocomplete: "off", disabled: !e.active,
                          step: html === "number" ? "any" : null,
                          pattern: tipo === "ip" && servePara ? "[0-9A-Fa-f:.]+" : null,
                          title: tipo === "ip" ? "IPv4 / IPv6" : null });
  return { el, read: () => el.value };
}

// The "?" of an env variable: one explanation open at a time (opening another closes the previous one).
let ajudaAberta = null;
function alternaAjuda(texto, botao) {
  if (ajudaAberta && ajudaAberta.texto !== texto) { ajudaAberta.texto.hidden = true; ajudaAberta.botao.setAttribute("aria-expanded", "false"); }
  texto.hidden = !texto.hidden;
  botao.setAttribute("aria-expanded", String(!texto.hidden));
  ajudaAberta = texto.hidden ? null : { texto, botao };
}

const envHelp = (e) => (S.lang === "pt" && e.help_pt ? e.help_pt : e.help);

// A text box with the line numbers beside it (the .env as text): the numbers follow what is typed and the scroll.
function editorComNumeros(valor) {
  const numeros = h("pre", { class: "ed-nums", "aria-hidden": "true" });
  const area = h("textarea", { class: "ed-area", spellcheck: "false", autocomplete: "off", wrap: "off", rows: 12 });
  area.value = valor;
  const conta = () => { numeros.textContent = Array.from({ length: Math.max(area.value.split("\n").length, 1) }, (_, i) => i + 1).join("\n"); };
  area.addEventListener("input", conta);
  area.addEventListener("scroll", () => { numeros.scrollTop = area.scrollTop; });
  conta();
  return { el: h("div", { class: "ed" }, numeros, area), area, valor0: valor };
}

async function showEnv(a) {
  try {
    const { files } = await api(`/api/env?app=${encodeURIComponent(a.id)}`);
    if (!files.length) return section(h("p", { class: "muted" }, t("noEnv")));
    const linhas = [];
    for (const f of files) {
      const campos = f.entries.map((e, i) => {
        const id = `e-${f.file}-${i}`;
        const caixa = h("input", { type: "checkbox", id: `${id}-on`, checked: e.active, "aria-label": t("active") });
        const { el: valor, read } = envInput(e, id);
        caixa.onchange = () => { valor.disabled = !caixa.checked; };
        return { e, caixa, valor, read, linha: h("div", { class: "env-row" },
          caixa, h("label", { for: id }, e.key), valor,
          e.type && e.type !== "text" ? h("span", { class: "muted env-type" }, t("envType")[e.type] || e.type) : null,
          envHelp(e) && h("button", { type: "button", class: "env-q", title: t("envWhat"), "aria-label": `${t("envWhat")}: ${e.key}`, "aria-expanded": "false",
            onclick: (ev) => alternaAjuda(ev.currentTarget.parentNode.querySelector(".help"), ev.currentTarget) }, "?"),
          envHelp(e) && h("p", { class: "help", hidden: true }, plain(envHelp(e)))) };
      });
      linhas.push(h("h4", {}, f.file), ...campos.map((c) => c.linha));
      f.campos = campos;
    }
    // The same files as text: one box for each, loaded when the person asks for it.
    const caixaTexto = h("div", { class: "env-text", hidden: true });
    const editores = [];
    let emTexto = false;
    const alterna = h("button", { type: "button", class: "ghost" }, t("envAsText"));
    const blocoLinhas = h("div", { class: "env-rows" }, ...linhas);
    alterna.onclick = async () => {
      emTexto = !emTexto;
      if (emTexto && !editores.length) {
        try {
          for (const f of files) {
            const { text } = await api(`/api/env/raw?app=${encodeURIComponent(a.id)}&file=${encodeURIComponent(f.file)}`);
            const ed = editorComNumeros(text);
            editores.push({ file: f.file, ...ed });
            caixaTexto.append(h("h4", {}, f.file), ed.el);
          }
          caixaTexto.append(callout("info", t("envTextHint")));
        } catch (e) { emTexto = false; toast(String(e.message)); return; }
      }
      blocoLinhas.hidden = emTexto; caixaTexto.hidden = !emTexto;
      alterna.textContent = emTexto ? t("envAsForm") : t("envAsText");
    };
    const form = h("form", { class: "env" }, h("h3", {}, t("configure")),
      h("p", { class: "help" }, `${t("envHint")} ${t("envNote")}`), h("div", { class: "row" }, alterna), blocoLinhas, caixaTexto,
      h("div", { class: "row" }, h("button", { type: "submit" }, t("envSave"))));
    form.onsubmit = async (ev) => {
      ev.preventDefault();
      if (emTexto) {
        for (const ed of editores) {
          if (ed.area.value === ed.valor0) continue;
          $("p-section").hidden = true;
          await follow(() => api("/api/env/raw/save", { app: a.id, file: ed.file, text: ed.area.value }));
        }
        return;
      }
      for (const f of files) {
        const mudar = {}, off = [];
        for (const { e, caixa, read } of f.campos) {
          const novo = read();
          if (caixa.checked && (!e.active || (e.type === "bool" ? novo.toLowerCase() !== unquote(e.value).toLowerCase() : novo !== e.value))) mudar[e.key] = novo;
          else if (!caixa.checked && e.active) off.push(e.key);
        }
        if (!Object.keys(mudar).length && !off.length) continue;
        $("p-section").hidden = true;
        await follow(() => api("/api/env/save", { app: a.id, file: f.file, set: mudar, off }));
      }
    };
    section(form);
  } catch (e) { section(h("p", { class: "note" }, String(e.message))); }
}

async function showLogin(a) {
  try {
    const l = await api(`/api/login?app=${encodeURIComponent(a.id)}`);
    if (!l.available) return section(h("p", { class: "muted" }, t("noLogin")));
    const senha = h("input", { type: "password", readonly: true, value: l.password });
    const copiar = (valor, botao) => navigator.clipboard.writeText(valor)
      .then(() => { botao.textContent = t("copied"); });
    const linhas = [h("h3", {}, t("login"))];
    if (l.user) {
      const b = h("button", { type: "button", class: "ghost" }, t("copy"));
      b.onclick = () => copiar(l.user, b);
      linhas.push(h("div", { class: "cred" }, h("label", {}, t("user")),
                    h("input", { type: "text", readonly: true, value: l.user }), b));
    }
    const ver = h("button", { type: "button", class: "ghost" }, t("show"));
    ver.onclick = () => {
      const oculto = senha.type === "password";
      senha.type = oculto ? "text" : "password";
      ver.textContent = oculto ? t("hide") : t("show");
    };
    const cp = h("button", { type: "button", class: "ghost" }, t("copy"));
    cp.onclick = () => copiar(l.password, cp);
    linhas.push(h("div", { class: "cred" }, h("label", {}, t("password")), senha, ver, cp));
    section(...linhas);
  } catch (e) { section(h("p", { class: "note" }, String(e.message))); }
}

const mib = (n) => n >= 1 << 30 ? `${(n / (1 << 30)).toFixed(1)} GB` : `${Math.round(n / (1 << 20))} MB`;

// CPU and memory of an app: the sum over its units that are running.
function resources(a) {
  const us = a.units.filter((u) => u.installed && S.stats[u.unit]).map((u) => S.stats[u.unit]);
  if (!us.length) return null;
  return { cpu: us.reduce((s, x) => s + x.cpu, 0), mem: us.reduce((s, x) => s + x.mem, 0) };
}

const resText = (a) => { const r = resources(a); return r ? `${r.cpu.toFixed(1)}% · ${mib(r.mem)}` : ""; };

// In place, not a re-render: it runs every few seconds and must not reset hover or focus.
function updateResources() {
  for (const a of S.apps) {
    const el = document.querySelector(`[data-res="${a.id}"]`);
    if (el) el.textContent = resText(a);
  }
  if (S.current && $("panel").open) renderInfo();
}

async function pollStats() {
  if (document.hidden || streamVivo() || !S.apps.some((a) => a.installed)) return;
  try { aplicaStats((await api("/api/stats")).stats); } catch (e) { /* next turn */ }
}
function aplicaStats(stats) {
  if (!S.apps.some((a) => a.installed)) return;
  S.stats = stats;
  cacheGuardar("stats", S.stats);
  updateResources();
}

const tamanho = (n) => n > 1 << 30 ? `${(n / (1 << 30)).toFixed(1)} GB`
  : n > 1 << 20 ? `${(n / (1 << 20)).toFixed(1)} MB` : `${Math.ceil(n / 1024)} KB`;

// The person's own ISO, chosen in the browser: sent as it is picked to where the install will look for it (the instance's storage folder).
// Shown only while the question's "my own ISO" value is the one selected; `sel` is that question's select.
function campoIso(a, sel) {
  const arquivo = h("input", { type: "file", accept: ".iso,.img", "aria-label": t("isoPick") });
  const estado = h("p", { class: "cust-note" });
  const caixa = h("div", { class: "iso-pick" }, h("label", { class: "field" }, t("isoPick"), arquivo), estado);
  const mostra = () => { caixa.hidden = sel.value !== a.own_iso; };
  sel.addEventListener("change", mostra); mostra();
  arquivo.addEventListener("change", () => {
    const f = arquivo.files[0];
    if (!f) return;
    const x = new XMLHttpRequest();
    x.open("POST", `/api/iso/upload?app=${encodeURIComponent(a.id)}`);
    x.setRequestHeader("X-QH-Store", "1");
    x.setRequestHeader("Content-Type", "application/octet-stream");
    x.upload.onprogress = (e) => { if (e.lengthComputable) estado.textContent = t("isoSending")(Math.round(100 * e.loaded / e.total)); };
    x.onload = () => {
      let d = {};
      try { d = JSON.parse(x.responseText); } catch (e) { /* not JSON */ }
      estado.textContent = x.status === 201 ? t("isoSent")(f.name, tamanho(f.size)) : `${t("isoFail")}: ${d.error || x.status}`;
    };
    x.onerror = () => { estado.textContent = t("isoFail"); };
    estado.textContent = t("isoSending")(0);
    x.send(f);
  });
  return caixa;
}

async function showBackups(a) {
  try {
    const b = await api(`/api/backups?app=${encodeURIComponent(a.id)}`);
    const arquivo = h("input", { type: "file", accept: ".gz,.tar.gz,application/gzip" });
    const enviar = h("button", { type: "button", class: "ghost" }, t("upload"));
    enviar.onclick = () => upload(a, arquivo);
    section(
      h("h3", {}, t("backups")),
      h("p", { class: "muted" }, `${t("backupDir")}: ${b.dir}`),
      b.backups.length
        ? h("table", { class: "backups" }, ...b.backups.map((x) => h("tr", {},
            h("td", {}, x.file),
            h("td", {}, new Date(x.date * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en")),
            h("td", {}, tamanho(x.size)),
            h("td", {},
              h("a", { href: `/api/backup/file?app=${encodeURIComponent(a.id)}&file=${encodeURIComponent(x.file)}`,
                       download: x.file }, t("download")), " ",
              h("button", { type: "button", class: "ghost", onclick: () => plan("restore", x.file) },
                t("restoreAction"))))))
        : h("p", { class: "muted" }, t("noBackups")),
      h("div", { class: "row" },
        h("button", { type: "button", onclick: () => plan("backup") }, t("backupNow")), arquivo, enviar));
  } catch (e) { section(h("p", { class: "note" }, String(e.message))); }
}

async function upload(a, input) {
  const f = input.files[0];
  if (!f) return;
  busy(true);
  out(`${t("working")}\n`);
  try {
    const r = await fetch(`/api/backup/upload?app=${encodeURIComponent(a.id)}`, {
      method: "POST", body: f,
      headers: { "X-QH-Store": "1", "Content-Type": "application/octet-stream" },
    });
    const d = await r.json();
    out(r.ok ? `${d.file}\n${t("done")}\n` : `${d.error}\n`, true);
  } catch (e) { out(String(e.message), true); }
  finally { busy(false); showBackups(a); }
}

// What the terminal would have asked: `manual` secrets and unset [vars].
function buildForm(a, action, file = "") {
  const form = $("p-form");
  const campos = [];
  if (action === "backup") campos.push(h("p", { class: "help" }, t("backupNote")));
  if (action === "restore") {
    // The same guard as the terminal: the name, typed. qh checks it again.
    campos.push(h("p", { class: "note" }, t("restoreNote")));
    campos.push(h("label", { for: "confirm" }, `${t("typeToConfirm")} ${a.id}`));
    campos.push(h("input", { id: "confirm", type: "text", "data-confirm": "1", autocomplete: "off" }));
  }
  if (action === "install") {
    // The services it needs come first, and so do their questions.
    const deps = needs(a);
    campos.push(h("p", { class: "lead" }, t("readyToInstall")(a.name)));
    if (deps.length) campos.push(h("p", { class: "note" }, t("requiresNote")(deps.map((x) => x.name).join(", "))));
    for (const x of [...deps, a]) campos.push(...asksFields(x));
  }
  if (action === "install") {
    // What the developer offers at the first install (a database, say): chosen here, read-only afterwards.
    for (const o of a.options || []) {
      const sel = h("select", { "data-option": o.key, "aria-label": askText(o.question) },
        ...o.values.map((v) => h("option", { value: v.value, selected: v.value === o.chosen }, askText(v.label))));
      sel.value = o.chosen;
      campos.push(h("label", {}, `${askText(o.question)} `, sel));
    }
  }
  if (action === "install") {
    // What the app asks once, at the first install, and keeps in its .env (the Windows edition, the Linux to download): the first one on the
    // list is the default. The question and the labels come from the project's own list, in English.
    for (const c of a.choices || []) {
      const sel = h("select", { "data-choice": c.key, "data-choice-unit": c.unit || "", "aria-label": choiceText(c.question) },
        ...c.options.map((o) => h("option", { value: o.value }, o.label || o.value)));
      sel.value = (S.respostas[a.id] || {})[`${c.unit || ""}|${c.key}`] || c.options[0].value;
      campos.push(h("label", {}, `${choiceText(c.question)} `, sel));
      if (a.own_iso && a.variants && a.variants.choice === c.key) campos.push(campoIso(a, sel));
      // An app whose answers are systems of their own is installed as the one chosen: its name, title and logo
      if (a.variants && a.variants.choice === c.key) {
        const nota = h("p", { class: "cust-note", id: "variant-note" });
        const mostra = () => { const v = a.variants.values[sel.value]; nota.textContent = v ? t("variantNote")(v.title, `${a.id}-${v.name}`) : ""; };
        sel.addEventListener("change", mostra); mostra();
        campos.push(nota);
      }
    }
  }
  if (action === "install") {
    // Trying an app for a while is for people who know they want it: tucked away, not in the way of the install.
    campos.push(h("details", { class: "tech adv" }, h("summary", {}, t("advanced")),
      h("label", { for: "trial" }, t("trialLabel")),
      h("select", { id: "trial", "data-trial": "1" },
        ...[["", t("trialNone")], ["1h", "1 h"], ["6h", "6 h"], ["1d", "1 d"], ["7d", "7 d"], ["reboot", t("trialReboot")]]
          .map(([v, r]) => h("option", { value: v }, r))),
      h("label", { class: "check" }, h("input", { id: "trial-purge", type: "checkbox" }), " " + t("trialPurge")),
      h("p", { class: "help" }, t("trialHint"))));
  }
  if (action === "install" && (S.preCustom[a.id] || S.preUnit[a.id]))
    campos.push(h("p", { class: "note" }, t("preRides")([...Object.keys(S.preCustom[a.id] || {}), ...Object.keys(S.preUnit[a.id] || {})].join(", "))));
  if (action === "remove") {
    campos.push(h("p", { class: "note" }, t("removeNote")));
    // Deleting the data is its own, typed, step — the same guard a restore has.
    const confirma = h("input", { id: "purge-confirm", type: "text", "data-confirm": "1", autocomplete: "off" });
    const bloco = h("div", { class: "purge" }, h("p", { class: "note bad" }, t("purgeWarn")),
      h("label", { for: "purge-confirm" }, `${t("typeToConfirm")} ${a.id}`), confirma);
    bloco.hidden = true;
    // Deleting the data needs the name typed: until it is, Confirm stays off, so there is no round trip to an error.
    const valida = () => { if (botaoOk) botaoOk.disabled = !!caixa.checked && confirma.value.trim() !== a.id; };
    const caixa = h("input", { id: "purge", "data-purge": "1", type: "checkbox", onchange: (ev) => { bloco.hidden = !ev.target.checked; valida(); } });
    confirma.addEventListener("input", valida);
    campos.push(h("label", { class: "check" }, caixa, ` ${t("purgeData")}`), bloco);
  }
  const botaoOk = h("button", { type: "submit", class: ["remove", "restore"].includes(action) ? "danger" : null },
    action === "install" ? t("installNow") : t("confirm"));
  campos.push(h("div", {},
    botaoOk, " ",
    h("button", { type: "button", class: "ghost", onclick: () => { form.hidden = true; } }, t("cancel"))));
  fill(form, ...campos);
  form.onsubmit = (ev) => { ev.preventDefault(); run(action, file); };
  form.hidden = false;
}

async function keepTrial() {
  const a = current();
  await follow(() => api("/api/run", { app: a.id, action: "trial-keep" }));
}

// Before an install: a port the app would publish that something already holds ("address already in use" is what the install would say,
// a minute later, with the app half in place). Says which, who has it, and offers the next free one.
async function conflitosDePorta(a) {
  try { return (await api(`/api/ports?app=${encodeURIComponent(a.id)}`)).conflicts || []; } catch (e) { return []; }
}

async function avisoPorta(a, conflitos) {
  if (!$("panel").open) $("panel").showModal();
  const dono = (c) => (c.taken_by ? S.apps.find((x) => x.id === c.taken_by) || { name: c.taken_by } : null);
  const linhas = conflitos.map((c) => h("li", {}, t("portTaken")(c.host, c.proto, c.unit, dono(c) ? dono(c).name : null), " ", t("portSuggest")(c.suggest)));
  // Moving to the free port is a customization of the install (the ports of the unit, with that one changed), kept until it is made.
  const usar = async () => {
    const porUnit = {};
    for (const c of conflitos) (porUnit[c.unit] = porUnit[c.unit] || []).push(c);
    const cfg = {};
    for (const [unit, cs] of Object.entries(porUnit)) {
      const d = await api(`/api/custom?unit=${encodeURIComponent(unit)}&pre=1`);
      const troca = new Map(cs.map((c) => [c.host, c.suggest]));
      cfg[unit] = { ports: (d.effective.ports || []).map((p) => (p.opaque || !troca.has(p.host) ? p : { ...p, host: troca.get(p.host) })) };
    }
    S.preCustom[a.id] = { ...(S.preCustom[a.id] || {}), ...cfg };
    $("p-section").hidden = true;
    await run("install");
  };
  section(h("p", { class: "note bad" }, t("portConflict")), h("ul", {}, ...linhas),
    h("div", { class: "row" },
      h("button", { type: "button", onclick: usar }, t("portUse")(conflitos[0].suggest)),
      h("button", { type: "button", class: "ghost", onclick: async () => { S.portaOk[a.id] = true; $("p-section").hidden = true; await run("install"); } }, t("portAnyway")),
      h("button", { type: "button", class: "ghost", onclick: () => { $("p-section").hidden = true; $("p-form").hidden = true; } }, t("cancel"))));
}

async function run(action, file = "") {
  const a = current();
  if (action === "install" && !S.preCustom[a.id] && !S.preUnit[a.id] && !S.portaOk[a.id]) {     // the person's own ports are theirs to have checked
    const conf = await conflitosDePorta(a);
    if (conf.length) { await avisoPorta(a, conf); return; }
  }
  const secrets = {}, vars = {};
  const confirm = ($("p-form").querySelector("[data-confirm]") || {}).value || "";
  for (const i of $("p-form").querySelectorAll("[data-secret]")) if (i.value) secrets[i.dataset.secret] = i.value;
  for (const i of $("p-form").querySelectorAll("[data-var]")) if (i.value) vars[i.dataset.var] = i.value;
  const options = {};
  if (action === "install") for (const i of $("p-form").querySelectorAll("[data-option]")) options[i.dataset.option] = i.value;
  const respostas = action === "install" ? [...$("p-form").querySelectorAll("[data-choice]")].map((i) => ({ unit: i.dataset.choiceUnit || "", key: i.dataset.choice, value: i.value })) : [];
  const trial = action === "install" ? ($("trial") || {}).value || "" : "";
  const trial_purge = !!trial && !!($("trial-purge") || {}).checked;
  $("p-form").hidden = true;
  const custom = action === "install" && S.preCustom[a.id] ? S.preCustom[a.id] : null;
  const unidades = action === "install" && S.preUnit[a.id] ? S.preUnit[a.id] : null;
  const linhas = action === "install" && S.preDrop[a.id] ? S.preDrop[a.id] : null;
  const visual = action === "install" && a.variants && S.preLook[a.id] ? S.preLook[a.id] : null;
  const purge = action === "remove" && !!($("p-form").querySelector("[data-purge]") || {}).checked;
  const iniciar = () => api("/api/run", { app: a.id, action, secrets, vars, file, confirm,
                                       ...(trial ? { trial, trial_purge } : {}), ...(custom ? { custom } : {}),
                                       ...(unidades ? { custom_units: unidades, ack: !!S.preUnitAck[a.id] } : {}),
                                       ...(linhas ? { custom_dropins: linhas, ack_dropin: true } : {}),
                                       ...(visual ? { look: visual } : {}),
                                       ...(purge ? { purge: true } : {}), ...(Object.keys(options).length ? { options } : {}), ...(respostas.length ? { choices: respostas } : {}) });
  await (action === "install" ? installFlow(a, iniciar) : follow(iniciar));
  if (custom) delete S.preCustom[a.id];
  if (unidades) { delete S.preUnit[a.id]; delete S.preUnitAck[a.id]; }
  if (linhas) { delete S.preDrop[a.id]; delete S.preDropAck[a.id]; }
  if (visual) delete S.preLook[a.id];
  if (action === "backup" || action === "restore") showBackups(a);
}

// Updating is one click: it runs right away, with the release notes of what it
// brings shown above the output while it works.
// The services an install of `a` takes along: the owners of the networks it
// needs that are not installed, theirs first.
function needs(a, vistos = new Set()) {
  const saida = [];
  for (const id of a.requires || []) {
    const dono = S.apps.find((x) => x.id === id);
    if (!dono || vistos.has(id)) continue;
    vistos.add(id);
    saida.push(...needs(dono, vistos), dono);
  }
  return saida;
}

// What the terminal would have asked for one service: `manual` secrets and unset [vars]. The manifest's `ask`
// says how: a label, a hint, the kind of input and its limits (the browser checks them; the server checks again).
// The questions of an app's install `choices` come from the manifest in English only; the panel says them in Portuguese when it is the language.
const CHOICE_PT = {
  "Which Windows to install (downloaded on first boot)": "Qual Windows instalar (baixado no primeiro início)",
  "Which ARM64 Windows to install (downloaded on first boot)": "Qual Windows ARM64 instalar (baixado no primeiro início)",
  "Which macOS to install (downloaded on first boot)": "Qual macOS instalar (baixado no primeiro início)",
  "Which OS to install (downloaded on first boot)": "Qual sistema instalar (baixado no primeiro início)",
  "Which ChromeOS Flex channel to track": "Qual canal do ChromeOS Flex acompanhar",
  "Installation language — also sets the region and the keyboard of that language": "Idioma da instalação — define também a região e o teclado desse idioma",
  "Installation language — also sets the region and the keyboard of that language. Older systems (Windows 2000 and before, and some others) exist only in English: the project then downloads the English one":
    "Idioma da instalação — define também a região e o teclado desse idioma. Os sistemas mais antigos (Windows 2000 e anteriores, e alguns outros) existem só em inglês: o projeto então baixa o inglês",
};
const choiceText = (q) => (S.lang === "pt" && CHOICE_PT[q]) || q;
const askText = (v) => (v && typeof v === "object" ? (v[S.lang] || v.en || "") : v || "");
function askInput(id, nome, f, base) {
  const tipo = { password: "password", email: "email", number: "number", url: "url" }[f.type] || (base || "text");
  const num = f.type === "number", at = { id, type: tipo, autocomplete: tipo === "password" ? "new-password" : "off" };
  if (f.placeholder) at.placeholder = askText(f.placeholder);
  if (f.required) at.required = true;
  if (f.min !== undefined) at[num ? "min" : "minlength"] = f.min;
  if (f.max !== undefined) at[num ? "max" : "maxlength"] = f.max;
  if (f.regex) { at.pattern = f.regex; at.title = askText(f.pattern_error) || f.regex; }
  return at;
}
// A typed secret that stops working on its own (app.json `expires`): why it is flagged, and a field to replace it.
// qh checks the new value with the app's own `validate` before storing it, and restarts what uses it.
function secretAlert(a, alertas) {
  const partes = [];
  for (const al of alertas) {
    const s = ((a.asks && a.asks.secrets) || []).find((x) => x.secret === al.secret) || {};
    const f = s.field || {}, nome = askText(f.label) || al.secret, id = `sa-${al.secret}`;
    const campo = h("input", { ...askInput(id, al.secret, { ...f, required: true }, "password") });
    partes.push(h("p", { class: "cust-alert", role: "alert" }, al.refused ? t("secretRefused")(nome) : t("secretExpiring")(nome, al.days_left)),
      h("label", { for: id }, `${nome} — ${t("secretNew")}`), campo,
      h("p", { class: "help" }, s.instruction ? `${plain(s.instruction)} ` : null, t("secretCheck")),
      h("div", { class: "row" }, h("button", { type: "button", onclick: async () => {
        if (!campo.reportValidity()) return;
        const valor = campo.value;
        campo.value = "";            // not left in the page while the job runs
        await follow(() => api("/api/secret", { app: a.id, secret: al.secret, value: valor }));
      } }, t("secretSave"))));
  }
  return partes;
}
function asksFields(x) {
  const campos = [];
  for (const s of x.asks.secrets) {
    const f = s.field || {};
    campos.push(h("label", { for: `s-${s.secret}`, class: f.required && !s.exists ? "req" : "" }, askText(f.label) || s.secret));
    campos.push(h("input", { ...askInput(`s-${s.secret}`, s.secret, { ...f, required: f.required && !s.exists }, "password"), "data-secret": s.secret }));
    campos.push(h("p", { class: "help" }, askText(f.hint) ? `${askText(f.hint)} ` : null, plain(s.instruction) + " — " +
                  (s.exists ? t("exists") : t("secretHint"))));
  }
  for (const v of x.asks.vars.filter((y) => !y.set)) {
    const f = v.field || {};
    campos.push(h("label", { for: `v-${v.name}`, class: f.required ? "req" : "" }, askText(f.label) || v.name));
    campos.push(h("input", { ...askInput(`v-${v.name}`, v.name, f), "data-var": v.name, value: v.default }));
    if (askText(f.hint)) campos.push(h("p", { class: "help" }, askText(f.hint)));
  }
  return campos;
}

// How the service is reached. Choosing applies it at once: the exception is
// saved beside the rule, and the update writes it into the unit.
function accessPicker(a) {
  const atual = a.access.exception || "default";
  const sel = h("select", { "aria-label": t("access") },
    h("option", { value: "default", selected: atual === "default" }, t("followRule")(t("modes")[S.rule] || S.rule)),
    ...["local", "tailnet", "both"].map((m) => h("option", { value: m, selected: atual === m },
      t("modes")[m] + (m === "local" && a.requires_https ? ` ⚠ ${t("httpsNeeded")}` : ""))));
  sel.onchange = () => follow(() => api("/api/run", { app: a.id, action: "access", mode: sel.value }));
  return h("label", { class: "access" }, `${t("access")}: `, sel);
}

async function updateNow(action) {
  const a = current();
  $("p-form").hidden = true;
  if (behind(a).length) showNotes(a);
  else $("p-section").hidden = true;
  const antes = !!($("backup-first") || {}).checked && a.has_data;
  await follow(() => api("/api/run", { app: a.id, action, ...(antes ? { backup_first: true } : {}) }));
  await hintClean();
}

// After an update the old image is still on the disk: say how much, and where to clear it.
async function hintClean() {
  try {
    const r = await api("/api/resources");
    const p = $("p-clean");
    p.hidden = !r.images.length;
    if (r.images.length)
      fill(p, t("cleanHint")(r.images.length, sizeOf(r.reclaimable)), " ",
        h("button", { type: "button", class: "ghost", onclick: () => { $("panel").close(); abrirArmazenamento("imgUnused"); } }, t("cleanOpen")));
  } catch (e) { /* the hint is a courtesy */ }
}

const sizeOf = (b) => b >= 2 ** 30 ? `${(b / 2 ** 30).toFixed(1)} GB` : `${Math.max(1, Math.round(b / 2 ** 20))} MB`;

// A job shown in its own window: what an update of everything, or a rule applied to all, prints. The job
// runs on the server, so closing the window does not stop it: the chip in the top bar brings it back.
async function jobWindow(titulo, start) {
  $("b-title").textContent = titulo;
  visorSaida("b-out").set(`${t("working")}\n`);
  $("bulk").showModal();
  try { await watchJob(titulo, (await start()).job); }
  catch (e) { visorSaida("b-out").add(e.status === 409 ? t("busy") : String(e.message)); await load(); }
}

async function watchJob(titulo, job) {
  const eu = (S.watch = Symbol("watch"));          // reopening starts a new loop and ends the old one
  $("b-title").textContent = titulo;
  visorSaida("b-out").set("");
  if (!$("bulk").open) $("bulk").showModal();
  const prog = jobProgress($("b-progress"));
  prog.reset();
  try {
    let next = 0, st;
    do {
      st = await api(`/api/job/${job}?from=${next}`);
      next = st.next;
      if (S.watch !== eu) { prog.reset(); return; }
      if (st.output) { visorSaida("b-out").add(st.output); prog.feed(st.output); }
      if (st.rc === null) await new Promise((r) => setTimeout(r, 700));
    } while (st.rc === null);
    prog.finish(st.rc);
    visorSaida("b-out").add(`\n${st.rc === 0 ? t("done") : `${t("failed")} (${st.rc}).`}\n`);
  } catch (e) { if (S.watch === eu) visorSaida("b-out").add(String(e.message)); }
  await load();
}

// The chip: shown while something runs on the server, whoever started it and whether or not a window is open.
// The badge at the foot of the page: shown while something runs on the server, whoever started it and whether or not a window is open.
// It says what, on which app, the step it is on and for how long; a click brings the job's window back.
// What a job is doing, in words: "Installing Copyparty", "Applying the access rule". The title of its window and the start of the badge.
function tituloJob(j) {
  const verbo = t("jobVerbs")[j.action] || j.action;
  const dono = j.app === "_host" ? "" : ` ${((S.apps.find((x) => x.id === j.app) || {}).name) || j.app}`;
  return `${verbo}${dono}`;
}

function textoJob(j) {
  // A job over several apps counts the apps ("2/19 actual"), then says what it is doing there; a single one counts its steps.
  const passo = j.apps ? ` · ${j.apps.n}/${j.apps.of} ${((S.apps.find((x) => x.id === j.apps.name) || {}).name) || j.apps.name}${j.step ? ` · ${stepLabel(j.step.text)}` : ""}`
    : j.step ? ` · ${j.step.n}/${j.step.of} ${stepLabel(j.step.text)}` : "";
  const seg = Math.max(0, Math.round(Date.now() / 1000 - j.started));
  const tempo = j.started ? ` · ${seg >= 60 ? `${Math.floor(seg / 60)}min ${seg % 60}s` : `${seg}s`}` : "";
  return `${tituloJob(j)}…${passo}${tempo}`;
}

async function pollJobs(forcar) {
  if (!forcar && streamVivo()) return;           // the stream brings it
  let j = null;
  try { j = (await api("/api/jobs/active")).job; } catch (e) { return; }
  await aplicaJob(j);
}
async function aplicaJob(j) {
  const selo = $("job-badge"), antes = S.activeJob;
  S.activeJob = j ? j.id : null;
  const app0 = S.activeApp, acao0 = S.activeAction;
  S.activeApp = j && j.app ? j.app : null; S.activeAction = j && j.app ? j.action : null;
  if ((S.activeApp !== app0 || S.activeAction !== acao0) && S.view === "store") renderGrid();
  selo.hidden = !j;
  if (j) {
    $("job-badge-text").textContent = textoJob(j);
    selo.onclick = () => { if (S.installJob === j.id && $("install")) $("install").showModal(); else watchJob(tituloJob(j), j.id); };
  } else if (antes) await load();
}

async function openSettings() {
  if (S.view !== "settings") setView("settings");
  await renderSettings();
}

// The time zone the apps run in: one choice here, saved by qh; installs follow it, and "Apply" writes it into the apps already there.
async function tzSection() {
  let z;
  try { z = await api("/api/tz"); } catch (e) { return h("section", {}, h("h3", {}, t("tzTitle")), h("p", { class: "bad" }, String(e.message))); }
  // A list of our own, short and searchable: the 490 names of the database would fill the screen. Empty, it offers a few common ones
  // (and the server's own); typing narrows it ("sao" finds America/Sao_Paulo, "lis" finds Europe/Lisbon), at most 60 shown, scrolling.
  const campo = h("input", { type: "text", value: z.saved || "", placeholder: z.host, role: "combobox", "aria-expanded": "false", spellcheck: "false", autocomplete: "off", "aria-label": t("tzField") });
  const lista = h("ul", { class: "combo-list tz-list", role: "listbox" });
  lista.hidden = true;
  const norm = (x) => x.toLowerCase().replace(/[_/]/g, " ");
  const COMUNS = [z.host, "UTC", "America/Sao_Paulo", "America/Manaus", "America/Fortaleza", "America/New_York", "America/Chicago", "America/Los_Angeles", "America/Mexico_City",
    "America/Argentina/Buenos_Aires", "Europe/Lisbon", "Europe/London", "Europe/Madrid", "Europe/Paris", "Europe/Berlin", "Asia/Tokyo", "Asia/Shanghai", "Asia/Kolkata", "Australia/Sydney"];
  const sugeridos = [...new Set(COMUNS)].filter((n) => z.zones.includes(n));
  const fecha = () => { lista.hidden = true; campo.setAttribute("aria-expanded", "false"); };
  const pintar = (filtrar) => {           // opened by a click or focus: the suggestions; narrowed only by what is being typed
    const q = filtrar ? norm(campo.value.trim()) : "";
    const achados = q ? z.zones.filter((n) => norm(n).includes(q)) : sugeridos;
    const botao = (n) => h("li", { role: "option" }, h("button", { type: "button", onclick: (ev) => { ev.stopPropagation(); campo.value = n; fecha(); } }, n,
      n === z.host ? h("small", { class: "muted" }, ` · ${t("tzHostTag")}`) : null));
    fill(lista, ...(achados.length ? achados.slice(0, 60).map(botao) : [h("li", { class: "tz-none" }, t("tzNoMatch"))]),
      ...(q && achados.length > 60 ? [h("li", { class: "tz-none" }, t("tzMore")(achados.length - 60))] : []),
      ...(!q ? [h("li", { class: "tz-none" }, t("tzType")(z.zones.length))] : []));
  };
  const abre = () => { pintar(false); lista.hidden = false; campo.setAttribute("aria-expanded", "true"); document.addEventListener("click", fecha, { once: true }); };
  campo.addEventListener("focus", abre);
  campo.addEventListener("click", (ev) => { ev.stopPropagation(); if (lista.hidden) abre(); });
  campo.addEventListener("input", () => { pintar(true); lista.hidden = false; campo.setAttribute("aria-expanded", "true"); document.addEventListener("click", fecha, { once: true }); });
  campo.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") fecha();
    else if (ev.key === "Enter") {                                   // Enter takes the first match (or keeps a name that is already exact)
      ev.preventDefault();
      const q = norm(campo.value.trim());
      const exato = z.zones.find((n) => norm(n) === q);
      const primeiro = exato || (q ? z.zones.find((n) => norm(n).includes(q)) : null);
      if (primeiro) campo.value = primeiro;
      fecha();
    }
  });
  const seta = h("button", { type: "button", class: "combo-arrow", "aria-label": t("tzField"), onclick: (ev) => { ev.stopPropagation(); lista.hidden ? abre() : fecha(); } });
  const aviso = h("p", { class: "note" });
  aviso.hidden = true;
  const lido = () => campo.value.trim();
  const valido = () => lido() === "" || z.zones.includes(lido());
  const rodar = async (aplicar) => {
    if (!valido() || (aplicar && !lido())) { aviso.hidden = false; aviso.textContent = t("tzBad"); return; }
    aviso.hidden = true;
    await jobWindow(t("tzRunning"), () => api("/api/tz", { zone: lido(), ...(aplicar ? { apply: true } : {}) }));
    await renderSettings();
  };
  const proprios = z.saved ? z.apps : [];                  // the apps whose env file still carries a TZ of its own
  const nome = (id) => (S.apps.find((a) => a.id === id) || {}).name || id;
  return h("section", {}, h("h3", {}, t("tzTitle")), h("p", { class: "muted" }, t("tzDesc")),
    h("label", { class: "field" }, t("tzField"), h("div", { class: "combo" }, campo, seta, lista)),
    h("div", { class: "row" }, h("span", { class: "muted" }, t("tzHost")(z.host)),
      h("button", { type: "button", class: "link", onclick: () => { campo.value = z.host; fecha(); } }, t("tzUseHost"))),
    h("p", { class: "muted" }, z.saved ? t("tzSaved")(z.saved) : t("tzNone")),
    z.saved ? (proprios.length ? h("p", { class: "note" }, t("tzOwn")(proprios.length, proprios.slice(0, 6).map((a) => nome(a.app)).join(", ")))
      : h("p", { class: "muted" }, t("tzAllSame"))) : null,
    aviso,
    h("div", { class: "row" },
      h("button", { type: "button", onclick: () => rodar(false) }, t("tzSave")),
      h("button", { type: "button", class: "ghost", onclick: () => rodar(true) }, t("tzApply")),
      z.saved ? h("button", { type: "button", class: "link", onclick: async () => { campo.value = ""; await rodar(false); } }, t("tzDrop")) : null));
}

// The registries Podman is logged in to, and a form to log in to another (a private image): host and user only, never a password.
async function registriesSection() {
  const secao = h("section", {}, h("h3", {}, t("regTitle")), h("p", { class: "muted" }, t("regDesc")));
  const lista = h("div", { class: "reg-list" });
  const aviso = h("p", { class: "muted", role: "status" });
  const desenha = (regs) => fill(lista, ...(regs.length ? regs.map((r) => h("div", { class: "cfg-row" },
    h("code", {}, r.host), h("span", { class: "muted" }, r.user),
    h("button", { type: "button", class: "ghost", onclick: async () => {
      try { desenha((await api("/api/registries/logout", { host: r.host })).registries); } catch (e) { aviso.textContent = String(e.message); } } }, t("regLogout"))))
    : [h("p", { class: "muted" }, t("regNone"))]));
  try { desenha((await api("/api/registries")).registries); } catch (e) { desenha([]); }
  const host = h("input", { type: "text", placeholder: "ghcr.io", autocomplete: "off", spellcheck: "false", "aria-label": t("regHost") });
  const user = h("input", { type: "text", autocomplete: "off", spellcheck: "false", "aria-label": t("regUser") });
  const pass = h("input", { type: "password", autocomplete: "new-password", "aria-label": t("regPass") });
  const entrar = h("button", { type: "button", onclick: async () => {
    aviso.textContent = "";
    try {
      const r = await api("/api/registries/login", { host: host.value.trim(), user: user.value.trim(), password: pass.value });
      pass.value = ""; host.value = ""; user.value = "";
      desenha(r.registries); aviso.textContent = t("regDone");
    } catch (e) { aviso.textContent = String(e.message); }
  } }, t("regLogin"));
  secao.append(lista,
    h("div", { class: "cust-two reg-form" },
      h("label", { class: "field" }, h("span", { class: "req" }, t("regHost")), host, h("small", { class: "hint" }, t("regHostHint"))),
      h("label", { class: "field" }, h("span", { class: "req" }, t("regUser")), user)),
    h("label", { class: "field" }, h("span", { class: "req" }, t("regPass")), pass, h("small", { class: "hint" }, t("regPassHint"))),
    h("div", { class: "row" }, entrar), aviso);
  return secao;
}

async function renderSettings() {
  $("s-out").hidden = true;
  let c;
  try { c = await api("/api/settings"); }
  catch (e) { return fill($("s-body"), h("p", { class: "bad" }, String(e.message))); }
  let escolhido = c.access;
  // Step 2 depends on step 1: with no tailnet the only way is the local network; with one, the local-only choice is not on offer.
  const opcoes = {};
  const ordem = ["tailnet", "both", "local"].filter((m) => c.modes.includes(m)).concat(c.modes.filter((m) => !["tailnet", "both", "local"].includes(m)));
  const radios = ordem.map((m) => {
    const entrada = h("input", { type: "radio", name: "access", value: m, checked: m === c.access, onchange: () => { escolhido = m; } });
    const dica = h("div", { class: "muted" });
    const caixa = h("label", { class: "radio" }, entrada, h("div", {}, t("accessOpt")[m] || m, dica));
    opcoes[m] = { entrada, dica, caixa };
    return caixa;
  });
  const ajustaRadios = (modoRede) => {
    const semTailnet = modoRede === "local";
    for (const [m, o] of Object.entries(opcoes)) {
      const ruim = semTailnet ? m !== "local" : m === "local";
      o.caixa.classList.toggle("dis", ruim);
      o.entrada.disabled = ruim;
      o.dica.textContent = m === "local" ? (semTailnet ? t("accessLocalOnly") : t("accessLocalNeedNone")) : t("accessDesc")[m];
    }
    if (semTailnet) escolhido = "local";
    else if (escolhido === "local") escolhido = opcoes.both ? "both" : "tailnet";
    for (const [m, o] of Object.entries(opcoes)) o.entrada.checked = m === escolhido;
  };
  let rede = null;
  try { rede = await networkSection((m) => ajustaRadios(m)); } catch (e) { rede = null; }
  if (rede) ajustaRadios(rede.modo());
  // One Save for both steps: the tailnet first (it may change the rule by itself), then the rule. `aplicar` also brings the installed apps along.
  const rodar = async (aplicar) => {
    const pre = $("s-out");
    pre.hidden = false;
    pre.textContent = `${t("working")}\n`;
    try {
      if (rede && rede.mudou()) {
        const ok = await rede.aplicar(pre);
        if (!ok) { await renderSettings(); $("s-out").hidden = false; $("s-out").textContent = pre.textContent; return; }
      }
      const { job } = await api("/api/settings", { access: escolhido, ...(aplicar ? { apply: true } : {}) });
      let next = 0, st;
      do {
        await new Promise((r) => setTimeout(r, 700));
        st = await api(`/api/job/${job}?from=${next}`);
        next = st.next;
        if (st.output) pre.textContent += st.output;
      } while (st.rc === null);
      pre.textContent += `\n${st.rc === 0 ? t("ruleSaved") : `${t("failed")} (${st.rc}).`}\n`;
    } catch (e) { pre.textContent += e.status === 409 ? t("busy") : String(e.message); }
    const texto = pre.textContent;
    await renderSettings();
    $("s-out").hidden = false;
    $("s-out").textContent = texto;
    await load();
  };
  const todas = [
    h("section", {}, h("h3", {}, t("accessRule")),
      rede ? h("h4", { class: "step" }, t("accessStep1")) : null,
      rede ? rede.el : null,
      rede ? h("h4", { class: "step" }, t("accessStep2")) : null,
      ...radios, c.default ? h("p", { class: "muted" }, t("ruleDefault")) : null,
      c.drift.length ? h("p", { class: "note" }, t("ruleDrift")(c.drift.length, c.drift.slice(0, 6).join(", "))) : null,
      h("div", { class: "row" },
        h("button", { type: "button", onclick: () => rodar(false) }, t("saveRule")),
        h("button", { type: "button", class: "ghost", onclick: () => rodar(true) }, t("applyRule")))),
    await accountSection(),
    await tzSection(),
    await appearanceSection(),
    await alertsSection(),
    podmanSection(),
    await registriesSection(),
    await powerSection(),
    h("p", { class: "muted" }, c.tailnet ? t("tailnetOn") : t("tailnetOff"))];
  // Layout: an index on the left (one entry per card, sticky) and one card per section on the right. The loose tailnet line moves into the first card.
  const nota = todas.pop();
  const cartoes = todas.filter(Boolean);
  cartoes[0].append(nota);
  const colunas = h("div", { class: "set-cards" });
  const indice = h("nav", { class: "set-index", "aria-label": t("settings") || "Configurações" });
  cartoes.forEach((e, i) => {
    e.classList.add("set-card"); e.id = `set-${i}`;
    colunas.append(e);
    const titulo = e.querySelector("h3");
    if (titulo) indice.append(h("a", { href: `#set-${i}`, onclick: (ev) => { ev.preventDefault(); e.scrollIntoView({ behavior: "smooth", block: "start" }); } }, titulo.textContent));
  });
  $("s-body").classList.add("set-layout");
  fill($("s-body"), indice, colunas);
}

// The account of the panel: your name, the password, and the way out. A session opened with the token (the way back in when the password is lost) makes or resets accounts instead.
async function accountSection() {
  let a;
  try { a = await api("/api/account"); } catch (e) { return null; }
  const msg = h("p", { class: "muted", role: "status" });
  const campo = (rotulo, tipo, nome, auto) => [h("label", { for: `ac-${nome}` }, rotulo), h("input", { id: `ac-${nome}`, name: nome, type: tipo, autocomplete: auto, required: true })];
  const val = (f, n) => f.elements[n].value;
  const enviar = (caminho, corpo, ok) => async (ev) => {
    ev.preventDefault();
    const f = ev.target;
    msg.className = "muted";
    if (val(f, "p1") !== val(f, "p2")) { msg.className = "bad"; msg.textContent = t("accMismatch"); return; }
    try { const r = await api(caminho, corpo(f)); msg.textContent = t(ok); f.reset(); return r; }
    catch (e) { msg.className = "bad"; msg.textContent = String(e.message); }
  };
  const form = h("form", { class: "stack", onsubmit: enviar("/api/account/password", (f) => ({ current: val(f, "current"), new: val(f, "p1") }), "accSaved") },
    ...campo(t("accCurrent"), "password", "current", "current-password"), ...campo(t("accNew"), "password", "p1", "new-password"), ...campo(t("accNew2"), "password", "p2", "new-password"),
    h("div", { class: "row" }, h("button", { type: "submit" }, t("accSave"))));
  // The other accounts of this panel: they are all equals (each one runs the panel), so a signed-in account makes them and resets their password or two-factor.
  const outras = h("details", { class: "tfa" }, h("summary", {}, `${t("accOthers")} (${a.users.length})`),
    h("p", { class: "muted" }, a.users.join(", ")),
    h("form", { class: "stack", onsubmit: enviar("/api/account/user", (f) => ({ username: val(f, "username"), password: val(f, "p1") }), "accMade") },
      ...campo(t("accUserName"), "text", "username", "off"), ...campo(t("accNew"), "password", "p1", "new-password"), ...campo(t("accNew2"), "password", "p2", "new-password"),
      h("div", { class: "row" }, h("button", { type: "submit", class: "ghost" }, t("accMake")))),
    h("form", { class: "stack", onsubmit: async (ev) => {
      ev.preventDefault();
      try { await api("/api/account/totp/reset", { username: ev.target.elements.who.value }); msg.className = "muted"; msg.textContent = t("tfaResetDone"); ev.target.reset(); }
      catch (e) { msg.className = "bad"; msg.textContent = String(e.message); }
    } }, h("p", { class: "muted" }, t("tfaReset")), h("label", { for: "ac-who" }, t("accUserName")), h("input", { id: "ac-who", name: "who", type: "text", autocomplete: "off", required: true }),
      h("div", { class: "row" }, h("button", { type: "submit", class: "ghost" }, t("tfaResetBtn")))));
  return h("section", {}, h("h3", {}, t("account")),
    h("p", { class: "muted" }, t("accSignedAs")(a.user)),
    form, msg,
    twoFactorBlock(a), outras,
    h("div", { class: "row" }, h("a", { href: "/logout", class: "button ghost" }, t("accSignOut"))));
}

// The QR code of the otpauth link, drawn from the rows of 0 and 1 the server sends (SVG built node by node: nothing inline, nothing from outside).
function qrSvg(rows) {
  const n = rows.length, q = 4, ns = "http://www.w3.org/2000/svg";
  const mk = (tag, attrs) => { const e = document.createElementNS(ns, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); return e; };
  const svg = mk("svg", { viewBox: `0 0 ${n + 2 * q} ${n + 2 * q}`, width: "220", height: "220", role: "img", "aria-label": "QR code", class: "qr" });
  let d = "";
  rows.forEach((r, y) => { for (let x = 0; x < r.length; x++) if (r[x] === "1") d += `M${x + q} ${y + q}h1v1h-1z`; });
  svg.append(mk("rect", { width: "100%", height: "100%", fill: "#fff" }), mk("path", { d, fill: "#000" }));
  return svg;
}

// Two-factor sign-in (TOTP): turn on (QR code, then a code to prove the app has it, then recovery codes), turn off (password and code),
// or, from a session opened with the token, take it off an account whose phone was lost.
function twoFactorBlock(a) {
  const out = h("div", { class: "tfa" });
  const msg = h("p", { class: "muted", role: "status" });
  const erro = (e) => { msg.className = "bad"; msg.textContent = String(e.message); };
  const campo = (rotulo, nome, tipo, auto) => [h("label", { for: `tf-${nome}` }, rotulo), h("input", { id: `tf-${nome}`, name: nome, type: tipo || "text", autocomplete: auto || "off", required: true })];
  const refaz = () => { api("/api/account").then((x) => fill(out, ...twoFactorParts(x))).catch(erro); };
  function twoFactorParts(x) {
    if (x.totp && x.totp.enabled) {
      return [h("h4", {}, t("tfaTitle")), h("p", { class: "muted" }, t("tfaOn")(x.totp.recovery_left)),
        h("form", { class: "stack", onsubmit: async (ev) => {
          ev.preventDefault();
          const f = ev.target;
          try { await api("/api/account/totp/disable", { password: f.elements.password.value, code: f.elements.code.value }); refaz(); } catch (e) { erro(e); }
        } }, ...campo(t("tfaPassword"), "password", "password", "current-password"), ...campo(t("tfaCode"), "code", "text", "one-time-code"),
          h("div", { class: "row" }, h("button", { type: "submit", class: "danger" }, t("tfaDisableBtn")))), msg];
    }
    return [h("h4", {}, t("tfaTitle")), h("p", { class: "muted" }, t("tfaOff")),
      h("div", { class: "row" }, h("button", { type: "button", onclick: async () => {
        try {
          const b = await api("/api/account/totp/begin", {});
          fill(out, h("h4", {}, t("tfaTitle")), h("p", { class: "muted" }, t("tfaScan")), qrSvg(b.qr), h("p", {}, h("code", { class: "tfa-key" }, b.secret)),
            h("form", { class: "stack", onsubmit: async (ev) => {
              ev.preventDefault();
              try {
                const r = await api("/api/account/totp/enable", { code: ev.target.elements.code.value });
                fill(out, h("h4", {}, t("tfaCodesTitle")), h("p", { class: "note" }, t("tfaCodesNote")), h("pre", { class: "tfa-codes" }, r.codes.join("\n")),
                  h("div", { class: "row" }, h("button", { type: "button", onclick: refaz }, t("tfaDone"))));
              } catch (e) { erro(e); }
            } }, ...campo(t("tfaCode"), "code", "text", "one-time-code"), h("div", { class: "row" }, h("button", { type: "submit" }, t("tfaConfirm")))), msg);
        } catch (e) { erro(e); }
      } }, t("tfaTurnOn"))), msg];
  }
  fill(out, ...twoFactorParts(a));
  return out;
}

// Restart or shut down the machine: each button asks once more, and a restart waits for the panel to answer again.
function podmanSection() {
  if (!S.podman) return null;
  return h("section", {}, h("h3", {}, t("podmanTitle")), h("p", { class: "muted" }, t("podmanLine")(S.podman)),
    S.podmanOutdated ? h("p", { class: "note" }, t("podmanLate")(S.podman, S.podmanRec)) : h("p", { class: "muted" }, t("podmanOk")(S.podmanRec)));
}

async function powerSection() {
  const msg = h("p", { class: "muted" }), linha = h("div", { class: "row" }), agenda = h("div", { class: "row" }), quando = h("p", { class: "muted" });
  const botoes = () => {
    fill(linha,
      h("button", { type: "button", class: "ghost", onclick: () => pergunta("reboot") }, t("powerReboot")),
      h("button", { type: "button", class: "ghost", onclick: () => pergunta("poweroff") }, t("powerOff")));
  };
  const pergunta = (acao) => fill(linha,
    h("button", { type: "button", class: "danger", onclick: () => fazer(acao) }, `${t("powerSure")}: ${t(acao === "reboot" ? "powerReboot" : "powerOff")}`),
    h("button", { type: "button", class: "ghost", onclick: botoes }, t("powerCancel")));
  const fazer = async (acao) => {
    try { await api("/api/power", { action: acao }); }
    catch (e) { msg.textContent = e.status === 409 ? t("busy") : String(e.message); msg.className = "bad"; return botoes(); }
    fill(linha, agenda);
    msg.className = "muted";
    if (acao === "poweroff") { msg.textContent = t("powerOffDone"); return; }
    msg.textContent = t("powerRebooting");
    let caiu = false;                       // reload once it has gone away and come back
    const olhar = async () => {
      try { await api("/api/host"); if (caiu) return location.reload(); } catch (e) { caiu = true; }
      setTimeout(olhar, 4000);
    };
    setTimeout(olhar, 4000);
  };
  // Scheduled: what, and when (a delay, or the next time of day); one at a time, cancellable.
  const mostra = (ag) => {
    if (!ag) { fill(quando); return; }
    const hora = new Date(ag.at * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en-GB", { weekday: "short", hour: "2-digit", minute: "2-digit" });
    fill(quando, t("powerScheduled")(ag.action, hora), " ",
      h("button", { type: "button", class: "ghost", onclick: async () => { await api("/api/power", { action: "cancel" }); mostra(null); } }, t("powerUnschedule")));
  };
  const oque = h("select", { "aria-label": t("powerAction") },
    h("option", { value: "reboot" }, t("powerReboot")), h("option", { value: "poweroff" }, t("powerOff")));
  const espera = h("select", { "aria-label": t("powerLater") },
    ...["15", "60", "240", "at"].map((k) => h("option", { value: k }, t("powerWhen")[k])));
  const hora = h("input", { type: "time", value: "03:30", "aria-label": t("powerWhen").at });
  hora.hidden = true;
  espera.onchange = () => { hora.hidden = espera.value !== "at"; };
  fill(agenda, oque, espera, hora, h("button", { type: "button", onclick: async () => {
    const corpo = { action: oque.value, ...(espera.value === "at" ? { at: hora.value } : { minutes: Number(espera.value) }) };
    try { mostra((await api("/api/power", corpo)).scheduled); msg.textContent = ""; }
    catch (e) { msg.textContent = String(e.message); msg.className = "bad"; }
  } }, t("powerSchedule")));
  botoes();
  try { mostra((await api("/api/power")).scheduled); } catch (e) { /* no schedule shown */ }
  return h("section", {}, h("h3", {}, t("power")), h("p", { class: "muted" }, t("powerDesc")), linha, agenda, quando, msg);
}

// Alerts to an ntfy topic: opt-in; the token is write-only (the server never sends it back).
async function alertsSection() {
  let r;
  try { r = await api("/api/alerts"); } catch (e) { return null; }
  const c = r.config, msg = h("p", { class: "muted" });
  const caixa = (marcada) => h("input", { type: "checkbox", checked: marcada });
  const entrada = (tipo, valor, extra = {}) => h("input", { type: tipo, value: valor ?? "", autocomplete: "off", ...extra });
  const on = caixa(c.enabled), server = entrada("text", c.server), topic = entrada("text", c.topic);
  const token = entrada("password", "", { placeholder: c.has_token ? t("alertTokenSet") : "" });
  const cool = entrada("number", c.cooldown_hours, { min: 1, max: 168 }), disk = entrada("number", c.disk_percent, { min: 50, max: 99 });
  const kinds = Object.fromEntries(r.kinds.map((k) => [k, caixa(c.kinds[k])]));
  const campo = (rotulo, el) => h("label", { class: "field" }, `${rotulo} `, el);
  const corpo = () => ({
    enabled: on.checked, server: server.value.trim(), topic: topic.value.trim(),
    cooldown_hours: Number(cool.value), disk_percent: Number(disk.value),
    kinds: Object.fromEntries(r.kinds.map((k) => [k, kinds[k].checked])),
    ...(token.value ? { token: token.value } : {}),
  });
  const guardar = async () => {
    try { await api("/api/alerts", corpo()); msg.textContent = t("alertSaved"); msg.className = "muted"; return true; }
    catch (e) { msg.textContent = String(e.message); msg.className = "bad"; return false; }
  };
  const testar = async () => {
    if (!(await guardar())) return;
    try { await api("/api/alerts/test", {}); msg.textContent = t("alertTested"); msg.className = "muted"; }
    catch (e) { msg.textContent = String(e.message); msg.className = "bad"; }
  };
  return h("section", {}, h("h3", {}, t("alerts")), h("p", { class: "muted" }, t("alertsDesc")),
    h("label", { class: "check" }, on, ` ${t("alertsOn")}`),
    campo(t("alertServer"), server), campo(t("alertTopic"), topic), campo(t("alertToken"), token),
    campo(t("alertCooldown"), cool), campo(t("alertDisk"), disk),
    ...r.kinds.map((k) => h("label", { class: "check" }, kinds[k], ` ${t("alertKinds")[k]}`)),
    h("div", { class: "row" }, h("button", { type: "button", onclick: guardar }, t("alertSave")),
      h("button", { type: "button", class: "ghost", onclick: testar }, t("alertTest"))), msg);
}

// Kill the container at once, then stop or restart the unit: asked twice, since what was not written is lost.
function forceButton(unit, verbo, rotulo) {
  let pediu = false;
  const b = h("button", { type: "button", class: "ghost force", title: t("forceHint"), onclick: () => {
    if (!pediu) { pediu = true; b.textContent = t("forceSure"); return; }
    unitVerb(unit, verbo);
  } }, t(rotulo));
  return b;
}

const fsTime = (iso) => (iso ? new Date(iso).toLocaleString(S.lang === "pt" ? "pt-BR" : "en-GB") : "—");

// Health: the status, the probe's own settings and what the last runs printed (the answer to "why is it unhealthy").
async function showHealth(unit, resultado = null) {
  if (!resultado) section(h("p", { class: "muted" }, t("checking")));
  let d;
  try { d = await api(`/api/health?unit=${encodeURIComponent(unit)}`); }
  catch (e) { return section(h("p", { class: "bad" }, String(e.message))); }
  const msg = h("p", { class: "muted" }, resultado ? resultado.texto : "");
  if (resultado) msg.className = resultado.rc === 0 ? "ok" : "bad";
  const cfg = d.config || {};
  const rodar = h("button", { type: "button", disabled: !d.running, onclick: async () => {
    rodar.textContent = t("hRunning");
    try {
      const r = await api("/api/health/run", { unit });
      return showHealth(unit, { rc: r.rc, texto: `${t("hResult")(r.rc)} ${r.output || ""}`.trim() });
    } catch (e) { msg.textContent = String(e.message); msg.className = "bad"; rodar.textContent = t("hRun"); }
  } }, t("hRun"));
  const linhas = (d.runs || []).map((r) => h("tr", {}, h("td", {}, fsTime(r.start)), h("td", { class: r.exit === 0 ? "ok" : "bad" }, String(r.exit)), h("td", {}, h("pre", { class: "mini" }, r.output || "—"))));
  const ok = d.status === "healthy" ? "ok" : d.status === "unhealthy" ? "bad" : "muted";
  section(h("h3", {}, `${unit} · ${t("hTab")}`),
    h("p", {}, h("span", { class: `badge ${ok}` }, t("hStatus")[d.status] || d.status), d.streak ? ` ${t("hStreak")(d.streak)}` : "", !d.running ? ` · ${t("hNotRunning")}` : ""),
    cfg.test ? h("p", { class: "muted" }, `${t("hEvery")} ${cfg.interval}s · ${t("hTimeout")} ${cfg.timeout}s · ${cfg.retries} ${t("hRetries")} · ${t("hStartPeriod")} ${cfg.start_period || 0}s`) : null,
    cfg.test ? h("p", {}, h("b", {}, `${t("hCommand")}: `), h("code", {}, cfg.test)) : null,
    cfg.test ? h("p", { class: "muted" }, `${t("hOnFail")}: ${cfg.on_failure || t("hOnFailNone")}`) : null,
    cfg.test ? h("div", { class: "row" }, rodar) : null, msg,
    linhas.length ? h("div", {}, h("h4", {}, t("hRuns")), h("table", { class: "hist" }, h("tr", {}, h("th", {}, t("hStartedAt")), h("th", {}, t("hExit")), h("th", {}, t("hOutput"))), ...linhas))
      : h("p", { class: "muted" }, t("hNoRuns")));
}

// What really runs: the container as Podman has it, variables masked until asked for.
async function showRuntime(unit, reveal = false) {
  section(h("p", { class: "muted" }, t("checking")));
  let d;
  try { d = await api(`/api/runtime?unit=${encodeURIComponent(unit)}${reveal ? "&reveal=1" : ""}`); }
  catch (e) { return section(h("p", { class: "bad" }, e.status === 404 ? t("hNotRunning") : String(e.message))); }
  const linha = (rotulo, v) => (v === null || v === undefined || v === "" ? null : h("tr", {}, h("th", {}, rotulo), h("td", {}, String(v))));
  const L = d.limits || {};
  section(h("h3", {}, `${unit} · ${t("rtTab")}`), h("p", { class: "muted" }, t("rtIntro")),
    h("table", { class: "hist kv" },
      linha(t("rtImage"), d.image), linha(t("rtDigest"), d.digest), linha(t("rtCommand"), d.command), linha(t("rtUser"), d.user), linha(t("rtWorkdir"), d.workdir),
      linha(t("rtCreated"), fsTime(d.created)), linha(t("rtStarted"), fsTime(d.started)), linha(t("rtRestarts"), d.restarts)),
    h("h4", {}, t("rtNetworks")),
    d.networks.length ? h("table", { class: "hist" }, ...d.networks.map((n) => h("tr", {}, h("td", {}, n.name), h("td", {}, n.ip || "—"), h("td", { class: "muted" }, (n.aliases || []).join(", ")))))
      : h("p", { class: "muted" }, "—"),
    h("h4", {}, t("rtPorts")),
    d.ports.length ? h("table", { class: "hist" }, ...d.ports.map((p) => h("tr", {}, h("td", {}, `${p.host_ip}:${p.host}`), h("td", {}, `→ ${p.container}/${p.proto}`)))) : h("p", { class: "muted" }, t("rtNoPorts")),
    h("h4", {}, t("rtMounts")),
    d.mounts.length ? h("table", { class: "hist" }, ...d.mounts.map((m) => h("tr", {}, h("td", {}, m.source || "—"), h("td", {}, `→ ${m.dest}`), h("td", { class: m.rw ? "" : "muted" }, m.rw ? t("rtRW") : t("rtRO"))))) : h("p", { class: "muted" }, "—"),
    h("h4", {}, t("rtLimits")),
    h("table", { class: "hist kv" },
      linha(t("rtReadOnly"), L.read_only ? "✓" : null), linha(t("rtPids"), L.pids), linha(t("rtMemory"), L.memory ? bytes(L.memory) : null),
      linha(t("rtCapsDrop"), (L.cap_drop || []).join(", ")), linha(t("rtCapsAdd"), (L.cap_add || []).join(", ")), linha(t("rtSecurity"), (L.security || []).join(", "))),
    h("h4", {}, t("rtEnv")), h("p", { class: "muted" }, t("rtRevealNote")),
    d.env.length ? h("table", { class: "hist" }, ...d.env.map((e) => h("tr", {}, h("td", {}, e.key), h("td", { class: "muted" }, e.value), h("td", {}, e.secret ? h("span", { class: "badge warn" }, t("rtSecret")) : null)))) : h("p", { class: "muted" }, "—"),
    h("button", { type: "button", class: "ghost", onclick: () => showRuntime(unit, !d.revealed) }, d.revealed ? t("rtHide") : t("rtShow")));
}

async function unitVerb(unit, verb) {
  $("p-form").hidden = true;
  await follow(() => api("/api/unit", { unit, verb }));
}

// The name an instance would get: the pattern the others already follow, one step on. Instances end in a number
// ("casa2" → "casa3"), else the first free number from 2 (`memos` → `memos-2`). It is a suggestion, in the field.
// Only an instance that exists counts: the unrecorded draft of an earlier sheet (listed by the catalog, not installed) does not use a name up.
function suggestInstanceName(a) {
  const reais = S.apps.filter((x) => x.installed || !x.instance_of);
  const ids = new Set(reais.map((x) => x.id));
  const usados = reais.filter((x) => x.instance_of === a.id).map((x) => x.id.slice(a.id.length + 1));
  const alvo = usados.map((n) => /^(.*?)(\d+)$/.exec(n)).filter(Boolean).sort((x, y) => Number(y[2]) - Number(x[2]))[0];
  let prefixo = alvo ? alvo[1] : "", n = alvo ? Number(alvo[2]) + 1 : 2;
  while (ids.has(`${a.id}-${prefixo}${n}`)) n++;
  return `${prefixo}${n}`;
}

// "New custom install" from the store menu: the custom-install sheet of the instance, on its own, with the suggested name
// at the top. The instance's folder is a draft (nothing installed, nothing recorded) so the sheet can read its units;
// the draft goes away if the sheet is closed, and the instance is created only by Install.
async function showInstanceSheet(a) {
  const est = { base: a, nome: suggestInstanceName(a), id: null, manter: false, linha: null };      // the form's own "container name" is the name the person sees
  const aviso = (txt) => {
    fill($("c-body"), h("p", { class: "note" }, txt));
    fill($("c-foot"), h("span", { class: "grow" }), h("button", { type: "button", class: "ghost", onclick: () => $("custom").close() }, t("cancel")));
    if (!$("custom").open) $("custom").showModal();
  };
  const descartar = async (id) => { if (id) { try { await api("/api/instance/discard", { id }); } catch (e) { /* the next qh run drops a stale draft */ } } };
  $("custom").addEventListener("close", () => { if (!est.manter) descartar(est.id); }, { once: true });
  S.current = a.id;
  // The container name written in the form names the instance: what follows the app's own name is the instance's.
  est.prefixo = `${a.main_unit || a.id}-`;
  est.renomear = async (nome) => {
    if (!nome.startsWith(est.prefixo)) return t("instNameHint")(est.prefixo);
    const suf = nome.slice(est.prefixo.length);
    if (!/^[a-z0-9][a-z0-9-]{0,30}$/.test(suf)) return t("instNameBad");
    let r;
    try { r = await api("/api/instance/draft", { app: a.id, name: suf, lang: S.lang }); } catch (e) { return String(e.message); }
    const velho = est.id;
    est.id = r.id; est.nome = suf;
    // The install mode already picked (the Toolbx system) goes with the new name, not back to the default
    const modo = velho && S.opcoes[velho] ? S.opcoes[velho] : null;
    let entrada = r.app;
    if (modo) {
      S.opcoes[r.id] = { ...modo };
      try { entrada = (await api(`/api/catalog-option?app=${encodeURIComponent(r.id)}&lang=${S.lang}&${Object.entries(modo).map(([k, v]) => `option=${encodeURIComponent(`${k}=${v}`)}`).join("&")}`)).app; }
      catch (e) { entrada = r.app; }
    }
    if (velho) { await descartar(velho); delete S.opcoes[velho]; delete S.preCustom[velho]; delete S.preUnit[velho]; delete S.preUnitAck[velho]; delete S.preDrop[velho]; delete S.preDropAck[velho]; }
    await showCustom(entrada, null, true, est);        // the draft's entry comes with the answer: the catalog never lists it
    return null;
  };
  // The server says no to a name that is taken (an instance recorded but not installed, say): go one number up.
  let erro = null, d = null;
  for (let i = 0; i < 20 && !est.id; i++) {
    try { const r = await api("/api/instance/draft", { app: a.id, name: est.nome, lang: S.lang }); est.id = r.id; d = r.app; }
    catch (e) { erro = e; est.nome = est.nome.replace(/(\d+)?$/, (n) => String((Number(n) || 1) + 1)); }
  }
  if (!est.id) { aviso(String(erro && erro.message)); return; }
  await showCustom(d, null, true, est);
}

// -- the progress of a job: the plan, which step is under way and for how long ---------------------------------
// qh prints its plan (`  -> step`), then `[n/N] step` just before it runs each one. This reads that as it arrives and draws the
// steps (done, under way with a clock, waiting, failed) and a bar, so an install or an update is not a spinner and a log.
const STEP_RE = /^\[(\d+)\/(\d+)\] (.+)$/, PLAN_RE = /^ {2}-> (.+)$/, RECEIPT_RE = /^ {6}\((<?[0-9.]+s|[0-9]+min [0-9]+s)\)$/, APP_RE = /^=== \[(\d+)\/(\d+)\] (.+?) ===$/;     // APP_RE: a job over several apps (update everything, apply the rule)

function stepLabel(desc) {
  const casa = (x) => x.replace(/^.*\/\.config\/containers\//, "~/.config/containers/");
  let m;
  if (/^mkdir -p .*\/volumes\//.test(desc)) return t("stMkdirData");
  if (/^mkdir -p .*\/containers\/systemd/.test(desc)) return t("stMkdirUnits");
  if (/^mkdir -p /.test(desc)) return t("stMkdir");
  if (/^cp .*\.container /.test(desc)) return t("stCopyUnit");
  if (/^cp .*(\.env|\.example)/.test(desc)) return t("stCopyEnv");
  if (/^podman secret create/.test(desc)) return t("stSecret");
  if (/^podman unshare chown/.test(desc)) return t("stChown");
  if (/^systemctl --user daemon-reload/.test(desc)) return t("stReload");
  if ((m = /^systemctl --user restart (\S+)/.exec(desc))) return t("stRestart")(m[1]);
  if ((m = /^systemctl --user start (\S+)/.exec(desc))) return t("stStart")(m[1]);
  if ((m = /^systemctl --user (?:stop|mask --now) (\S+)/.exec(desc))) return t("stStop")(m[1]);
  if ((m = /^wait until it is healthy \(up to (\d+)s\)/.exec(desc))) return t("stHealthy")(m[1]);
  if (/^keep the current units/.test(desc)) return t("stKeep");
  if (/^podman pull/.test(desc)) return t("stPull");
  if (/^rm .*\.container/.test(desc)) return t("stRemoveUnit");
  if (/^tar .*(czf|cf)/.test(desc)) return t("stBackup");
  if (/^tar .*x/.test(desc)) return t("stRestore");
  return casa(desc);
}

// Two ways to show it, kept in this browser: the steps with a bar (default), or the terminal, which is the output as it comes.
function jobProgress(host, opcoes = {}) {
  let plano = [], atual = 0, total = 0, falhou = false, fim = null, buf = "", rodando = false, relogio = null;
  let durs = [];                                    // what each finished step took, from the receipt line `qh` prints under it
  let appN = 0, appDe = 0, appNome = "";           // which app of how many, when the job goes over several
  const inicio = Date.now();
  let passoInicio = inicio, tFim = null;
  const seg = (ms) => { const n = Math.max(0, Math.round(ms / 1000)); return n >= 60 ? `${Math.floor(n / 60)}min ${n % 60}s` : `${n}s`; };
  const tempoEl = h("span", { class: "muted" });
  // The steps only: the output itself is shown by the window under them, so a second view of it here would say the same twice.
  const cabeca = (estado) => h("div", { class: "pr-head" }, h("b", {}, estado), tempoEl);
  // The whole run: "App 2 of 5 · name" and a bar that moves with each app and, inside the current one, with its steps.
  const barraApps = () => {
    if (appDe < 2) return null;
    const dentro = fim === 0 ? 1 : total ? Math.max(0, atual - 1) / total : 0;
    const pctA = fim === 0 ? 100 : Math.min(99, Math.round(((appN - 1 + dentro) / appDe) * 100));
    const cheio = h("i", {});
    cheio.style.width = `${pctA}%`;
    return h("div", { class: "pr-apps" }, h("div", { class: "pr-apps-head" }, h("b", {}, fim === 0 ? t("prAppsDone")(appDe) : t("prApp")(appN, appDe, appNome)), h("span", { class: "pr-pct" }, `${pctA}%`)),
      h("div", { class: "bar" }, cheio));
  };
  const desenha = () => {
    host.hidden = !plano.length && !appDe;
    if (!plano.length && !appDe) return;
    const feitos = fim === 0 ? total : Math.max(0, atual - 1);
    const pct = total ? Math.round((feitos / total) * 100) : 0;
    const estado = fim === 0 ? t("prDone") : falhou || (fim !== null && fim !== 0) ? t("prFailed") : t("prStep")(Math.min(atual || 1, total), total);
    tempoEl.textContent = `${t("prElapsed")} ${seg((tFim === null ? Date.now() : tFim) - inicio)}`;
    const cheio = h("i", {});
    const barra = h("div", { class: "bar" }, cheio);
    cheio.style.width = `${pct}%`;                // through the CSSOM: the CSP forbids a style attribute
    const pctEl = opcoes.janela ? h("span", { class: "pr-pct" }, `${pct}%`) : null;
    fill(host, barraApps(), cabeca(estado), opcoes.janela ? h("div", { class: "bar-row" }, barra, pctEl) : barra,
      h("ol", { class: "pr-steps" }, ...plano.map((d, i) => {
        const n = i + 1;
        const ruim = (falhou || (fim !== null && fim !== 0)) && n === atual;
        const feito = fim === 0 || n < atual;
        const agora = !feito && !ruim && n === atual && fim === null;
        return h("li", { class: `pr-step ${ruim ? "bad" : feito ? "done" : agora ? "now" : "wait"}`, title: d },
          h("span", { class: "pr-ico", "aria-hidden": "true" }, ruim ? "✗" : feito ? "✓" : agora ? "▶" : "○"),
          h("span", { class: "pr-txt" }, stepLabel(d)),
          agora ? h("span", { class: "muted pr-time" }, ` ${seg(Date.now() - passoInicio)}`) : feito && durs[i] ? h("span", { class: "muted pr-time" }, ` ${durs[i]}`) : null);
      })));
  };
  const linha = (l) => {
    let m;
    if ((m = APP_RE.exec(l))) {
      appN = Number(m[1]); appDe = Number(m[2]); appNome = m[3];
      plano = []; durs = []; atual = 0; total = 0; falhou = false; rodando = false;        // a new app: its own plan starts fresh
    } else if ((m = PLAN_RE.exec(l))) {
      if (rodando) { plano = []; durs = []; atual = 0; total = 0; falhou = false; rodando = false; }   // a second plan: another app of the same job
      plano.push(m[1]);
    } else if ((m = STEP_RE.exec(l))) {
      rodando = true;
      atual = Number(m[1]); total = Number(m[2]); passoInicio = Date.now();
      if (plano.length !== total) plano = Array.from({ length: total }, (_, i) => plano[i] || (i + 1 === atual ? m[3] : `#${i + 1}`));
      else plano[atual - 1] = plano[atual - 1] || m[3];
    } else if ((m = RECEIPT_RE.exec(l))) {
      if (atual > 0) durs[atual - 1] = m[1];
    } else if (/^(FALHOU em:|FAILED at:)/.test(l)) falhou = true;
    total = Math.max(total, plano.length);
  };
  return {
    feed(texto) {
      buf += texto;
      const partes = buf.split(/\r?\n/);
      buf = partes.pop();
      partes.forEach(linha);
      if (!relogio && plano.length && fim === null) relogio = setInterval(desenha, 1000);
      desenha();
    },
    finish(rc) {
      if (buf) { linha(buf); buf = ""; }
      fim = rc; tFim = Date.now();
      if (rc !== 0 && atual === 0) atual = 1;
      if (relogio) { clearInterval(relogio); relogio = null; }
      desenha();
    },
    reset() { appN = 0; appDe = 0; appNome = ""; plano = []; durs = []; atual = 0; total = 0; falhou = false; fim = null; tFim = null; buf = ""; rodando = false; if (relogio) { clearInterval(relogio); relogio = null; } host.hidden = true; fill(host); },
  };
}

// Installing, in a window of its own: the whole bar with its percentage, every step, and the console under them.
// Closing it ("Continue in the background") does not stop the job: it runs on the server, and the chip in the top bar
// brings the progress back.
async function installFlow(a, start, opcoes = {}) {
  const pronto = $("i-bg");
  $("i-title").textContent = t("installing")(a.name);
  visorSaida("i-out").set("");
  $("i-result").textContent = "";
  $("i-open").hidden = true;
  $("i-custom").hidden = true;
  $("i-custom").textContent = t("customizeInstance");
  $("i-spin").hidden = false;
  pronto.textContent = t("inBackground");
  const prog = jobProgress($("i-progress"), { janela: true });
  prog.reset();
  $("panel").close();
  $("install").showModal();
  const cancelar = $("i-cancel");
  cancelar.textContent = t("cancel");
  cancelar.disabled = false;
  cancelar.hidden = true;
  cancelar.onclick = null;
  const fim = (rc, msg) => {
    cancelar.hidden = true;
    $("i-spin").hidden = true;
    $("i-result").textContent = msg;
    $("i-result").className = rc === 0 ? "ok" : "bad";
    pronto.textContent = t("closeLabel");
  };
  try {
    const { job } = await start();
    S.installJob = job;
    cancelar.hidden = false;
    cancelar.onclick = async () => {
      cancelar.disabled = true;
      cancelar.textContent = t("cancelling");
      try { await api(`/api/job/${job}/cancel`, {}); } catch (e) { cancelar.disabled = false; cancelar.textContent = t("cancel"); }
    };
    let next = 0, st;
    do {
      await new Promise((r) => setTimeout(r, 700));
      st = await api(`/api/job/${job}?from=${next}`);
      next = st.next;
      if (st.output) {
        visorSaida("i-out").add(st.output);
        prog.feed(st.output);
        $("i-spin").hidden = !$("i-progress").hidden;
      }
    } while (st.rc === null);
    prog.finish(st.rc);
    fim(st.rc, st.rc === 0 ? t("done") : st.cancelled ? t("installCancelled") : `${t("failed")} (${st.rc})`);
    await load();
    const b = S.apps.find((x) => x.id === a.id), url = st.rc === 0 && b ? openUrl(b) : null;
    if (url) { $("i-open").href = url; $("i-open").hidden = false; }
    // A new instance that was to be customized: the install is done, so its own Customize opens on the instance (the units now exist).
    if (st.rc === 0 && opcoes.personalizar) {
      const nova = S.apps.find((x) => x.id === opcoes.personalizar);
      if (nova) $("i-custom").onclick = () => { $("install").close(); openPanel(nova.id); showCustom(nova); };
      $("i-custom").hidden = !nova;
    }
  } catch (e) {
    prog.finish(1);
    const msg = e.status === 409 ? t("busy") : String(e.message);
    visorSaida("i-out").add(msg);
    fim(1, msg);
  }
}

async function follow(start) {
  busy(true);
  setStatus("busy", t("working"));
  $("p-log-title").textContent = t("logTitle");
  out(`${t("working")}\n`);
  const prog = jobProgress($("p-progress"));
  prog.reset();
  const dono = S.current;                    // the panel may be closed or reopened on another app meanwhile
  const aqui = () => S.current === dono;
  try {
    const { job } = await start();
    $("p-log").open = true;                           // the output is open while it runs
    let next = 0, st;
    do {
      await new Promise((r) => setTimeout(r, 700));
      st = await api(`/api/job/${job}?from=${next}`);
      next = st.next;
      if (st.output && aqui()) { out(st.output, true); prog.feed(st.output); }
    } while (st.rc === null);
    if (!aqui()) return;
    prog.finish(st.rc);
    out(`\n${st.rc === 0 ? t("done") : `${t("failed")} (${st.rc}).`}\n`, true);
    setStatus(st.rc === 0 ? "ok" : "bad", st.rc === 0 ? t("done") : `${t("failed")} (${st.rc})`);
    if (st.rc !== 0) $("p-log").open = true;
  } catch (e) {
    if (!aqui()) return;
    prog.finish(1);
    out(e.status === 409 ? t("busy") : String(e.message), true);
    setStatus("bad", e.status === 409 ? t("busy") : String(e.message));
  } finally {
    busy(false);
    await load();
  }
}

// Live logs: the unit's last 200 lines, then `journalctl -f` as Server-Sent Events. The filter is
// applied here, to what has arrived (5000 lines kept), so changing it needs no new request.
const LOG_MAX = 5000;
function closeLogs() {
  if (S.logSource) { S.logSource.close(); S.logSource = null; }
  clearTimeout(S.logTimer);
  S.logTimer = null;          // a cleared timer left set would stop every later repaint
  S.logMounted = null;
  clearInterval(S.chartTimer);
  S.chartTimer = null;
  closeConsole();
}

// What a line says about itself, from its words: the level filter works on this. A line that says nothing is "unknown".
const NIVEIS = ["debug", "error", "fatal", "info", "trace", "unknown", "warn"];
const nivelDe = (l) => (/\b(fatal|panic|critical|emerg(ency)?)\b/i.test(l) ? "fatal"
  : /\b(error|erro|err|fail(ed|ure)?|exception|denied)\b/i.test(l) ? "error"
  : /\bwarn(ing)?\b/i.test(l) ? "warn"
  : /\bdebug\b/i.test(l) ? "debug"
  : /\btrace\b/i.test(l) ? "trace"
  : /\b(info|notice)\b/i.test(l) ? "info" : "unknown");

// A menu of boxes: "all", then one box for each option; `marcadas` is the Set of the keys ticked, and `aoMudar` runs after a change.
function menuMulti(rotulo, todosRotulo, opcoes, marcadas, aoMudar) {
  const caixas = new Map();
  const todos = h("input", { type: "checkbox", checked: true });
  const sincroniza = () => { todos.checked = marcadas.size === opcoes.length; };
  todos.addEventListener("change", () => {
    marcadas.clear();
    if (todos.checked) opcoes.forEach(([k]) => marcadas.add(k));
    caixas.forEach((c, k) => { c.checked = marcadas.has(k); });
    aoMudar();
  });
  const itens = opcoes.map(([k, r]) => {
    const c = h("input", { type: "checkbox", checked: marcadas.has(k) });
    c.addEventListener("change", () => { if (c.checked) marcadas.add(k); else marcadas.delete(k); sincroniza(); aoMudar(); });
    caixas.set(k, c);
    return h("label", { class: "check" }, c, ` ${r}`);
  });
  return h("details", { class: "ctl-menu" }, h("summary", {}, rotulo),
    h("div", { class: "ctl-menu-list" }, h("label", { class: "check" }, todos, ` ${todosRotulo}`), h("hr", {}), ...itens));
}
// A menu left open closes with a click anywhere else.
if (typeof document !== "undefined") document.addEventListener("click", (ev) => {
  document.querySelectorAll("details.ctl-menu[open]").forEach((d) => { if (!d.contains(ev.target)) d.open = false; });
});

// The log of one source (an app's unit, "qh-store" or "system") as a toolbar, the lines and a footer.
function logPane(unit, opcoes = {}) {
  const estatico = typeof opcoes.texto === "string";
  const manual = opcoes.manual === true;      // no source: whoever opened it feeds it (a job running on the server)
  // A journal source of an app comes with the priority of each line (stderr is kept as 3): that is what the streams menu filters.
  const comMeta = !estatico && !manual && !String(unit).startsWith("ctr:");
  const linhas = [];                 // {t: the line, p: its priority, when the journal gave one}
  let pausado = false;
  const niveis = new Set(NIVEIS), fluxos = new Set(["stdout", "stderr"]);
  const filtro = h("input", { type: "search", placeholder: t("logFilter"), "aria-label": t("logFilter") });
  const seguir = h("input", { type: "checkbox", checked: !estatico });
  const quebra = h("input", { type: "checkbox", checked: true });
  const estado = h("span", { class: "muted" }, estatico || manual ? "" : t("logConnecting"));
  const total = h("span", { class: "muted" }, "");
  const area = h("pre", { class: "logs" });
  const fluxoDe = (l) => (l.p !== undefined && l.p <= 3 ? "stderr" : "stdout");
  const passa = (l) => niveis.has(nivelDe(l.t)) && (!comMeta || fluxos.has(fluxoDe(l)));
  function pintar() {
    if (pausado) return;
    const f = filtro.value.trim().toLowerCase();
    const vistas = linhas.filter((l) => passa(l) && (!f || l.t.toLowerCase().includes(f)));
    area.textContent = vistas.length ? vistas.map((l) => l.t).join("\n") : (linhas.length ? t("logNoMatch") : "");
    total.textContent = `${vistas.length}/${linhas.length} ${t("logLines")}`;
    if (seguir.checked) area.scrollTop = area.scrollHeight;
  }
  const menuNiveis = menuMulti(t("lvLabel"), t("lvAll"), NIVEIS.map((k) => [k, k.toUpperCase()]), niveis, pintar);
  const menuFluxos = comMeta ? menuMulti(t("stLabel"), t("stAll"), [["stdout", "STDOUT"], ["stderr", "STDERR"]], fluxos, pintar) : null;
  const agendar = () => { if (!S.logTimer) S.logTimer = setTimeout(() => { S.logTimer = null; pintar(); }, 150); };
  filtro.addEventListener("input", pintar);
  seguir.addEventListener("change", pintar);
  quebra.addEventListener("change", () => area.classList.toggle("nowrap", !quebra.checked));
  const engrenagem = h("details", { class: "ctl-menu ctl-menu-right" }, h("summary", { "aria-label": t("logSettings"), title: t("logSettings") }, icone("gear")),
    h("div", { class: "ctl-menu-list" }, h("label", { class: "check" }, quebra, ` ${t("logWrap")}`)));
  const pausa = h("button", { type: "button", class: "ghost", "aria-pressed": "false" }, t("logPause"));
  pausa.addEventListener("click", () => {
    pausado = !pausado;
    pausa.setAttribute("aria-pressed", String(pausado));
    pausa.textContent = pausado ? t("logResume") : t("logPause");
    pintar();
  });
  const limpar = h("button", { type: "button", class: "ghost", onclick: () => { linhas.length = 0; pintar(); } }, t("logClear"));
  const baixar = h("button", { type: "button", class: "ghost", onclick: () => {
    if (typeof Blob === "undefined") return;
    const a = h("a", { href: URL.createObjectURL(new Blob([linhas.map((l) => l.t).join("\n") + "\n"], { type: "text/plain" })), download: `${opcoes.nome || unit}.log` });
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  } }, t("logDownload"));
  const cheia = h("button", { type: "button", class: "ghost", title: t("consoleFull"), "aria-label": t("consoleFull"), onclick: () => {
    const ligada = painel.classList.toggle("log-full");
    cheia.title = cheia.ariaLabel = ligada ? t("consoleFullExit") : t("consoleFull");
  } }, "⛶");
  if (typeof document !== "undefined") document.addEventListener("keydown", function sai(ev) {
    if (!painel.isConnected) { document.removeEventListener("keydown", sai); return; }
    if (ev.key === "Escape" && painel.classList.contains("log-full")) { painel.classList.remove("log-full"); cheia.title = cheia.ariaLabel = t("consoleFull"); }
  });
  if (estatico) { opcoes.texto.split("\n").forEach((l) => linhas.push({ t: l })); pintar(); }
  else if (!manual) {
    const es = new EventSource(`/api/logs/stream?unit=${encodeURIComponent(unit)}${comMeta ? "&meta=1" : ""}`);
    S.logSource = es;
    es.onopen = () => { estado.textContent = t("logLive"); };
    es.onmessage = (ev) => {
      let linha = { t: ev.data };
      if (comMeta) { try { const d = JSON.parse(ev.data); if (d && typeof d.l === "string") linha = { t: d.l, p: d.p }; } catch (e) { /* a plain line */ } }
      linhas.push(linha);
      if (linhas.length > LOG_MAX) linhas.splice(0, linhas.length - LOG_MAX);
      agendar();
    };
    es.onerror = () => {         // the server ended it (journalctl stopped) or the connection dropped
      estado.textContent = t("logEnded");
      es.close();
      if (S.logSource === es) S.logSource = null;
    };
  }
  const painel = h("div", { class: "logpane" },
    h("div", { class: "row logbar" }, filtro, menuFluxos, menuNiveis, engrenagem,
      h("label", { class: "check" }, seguir, ` ${t("logFollow")}`), pausa, limpar, baixar, cheia, estado),
    area, h("div", { class: "logfoot" }, total));
  // What a job prints arrives in chunks that cut lines anywhere: the open line waits for the rest, and a carriage return (a
  // progress line rewriting itself) keeps only what comes after it, as a terminal would show it.
  let aberta = "";
  painel.feed = (texto) => {
    const partes = (aberta + texto).split("\n");
    aberta = partes.pop();
    for (const p of partes) linhas.push({ t: p.slice(p.lastIndexOf("\r") + 1) });
    if (linhas.length > LOG_MAX) linhas.splice(0, linhas.length - LOG_MAX);
    agendar();
  };
  painel.finish = () => { if (aberta) { linhas.push({ t: aberta.slice(aberta.lastIndexOf("\r") + 1) }); aberta = ""; } pintar(); };
  painel.reset = () => { linhas.length = 0; aberta = ""; pintar(); };
  return painel;
}

// The output of a job in the log viewer (filter, levels, pause, download), in the place of a plain <pre>: `visorSaida(id)` is
// its host element's viewer, made on the first use. `.set(text)` replaces the content, `.add(text)` appends.
function visorSaida(id) {
  const caixa = $(id);
  if (!caixa._visor) {
    caixa._visor = logPane("", { manual: true, nome: id });
    fill(caixa, caixa._visor);
  }
  const v = caixa._visor;
  return {
    set(texto) { v.reset(); if (texto) { v.feed(texto); v.finish(); } },
    add(texto) { v.feed(texto); v.finish(); },
  };
}

// The overview of an installed app: the four tiles for all its running containers together, above the description.
function renderCharts(a) {
  const caixa = $("p-charts");
  clearInterval(S.chartTimer); S.chartTimer = null;
  const ativas = gerenciando(a) ? a.units.filter((u) => u.installed).map((u) => u.unit) : [];
  caixa.hidden = !ativas.length;
  if (ativas.length) fill(caixa, miniGraficos(ativas));
}

// CPU, memory and network of one container as four tiles with a line each: read from /api/stats every few seconds while the log is open.
function miniGraficos(unidades) {
  const lista = Array.isArray(unidades) ? unidades : [unidades];
  const N = 60;
  const serie = { cpu: [], mem: [], rx: [], tx: [] };
  const bps = (n) => (n >= 2 ** 20 ? `${(n / 2 ** 20).toFixed(1)} MB/s` : n >= 1024 ? `${(n / 1024).toFixed(1)} KB/s` : `${Math.round(n)} B/s`);
  const defs = [["cpu", t("chCpu"), "#e8a34a", (v) => `${v.toFixed(1)}%`], ["mem", t("chMem"), "#6cb4ff", (v) => mib(v)],
    ["rx", t("chNetIn"), "#38c6c0", bps], ["tx", t("chNetOut"), "#b07cf0", bps]];
  const tiles = defs.map(([k, rotulo]) => ({ k, valor: h("b", {}, "—"), linha: h("span", { class: "spark" }), el: null, rotulo }));
  tiles.forEach((x) => { x.el = h("div", { class: "chart-tile" }, h("small", {}, x.rotulo), x.valor, x.linha); });
  const desenha = () => {
    defs.forEach(([k, , cor, fmt], i) => {
      const v = serie[k], max = Math.max(...v, k === "cpu" ? 1 : 1);
      tiles[i].valor.textContent = v.length ? fmt(v[v.length - 1]) : "—";
      const pts = v.map((y, j) => `${(j / (N - 1)) * 100},${26 - (y / max) * 24}`).join(" ");
      tiles[i].linha.innerHTML = v.length > 1 ? `<svg viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><polyline points="${pts}" fill="none" stroke="${cor}" stroke-width="1.6" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>` : "";
    });
  };
  const ler = async () => {
    try {
      const todas = (await api("/api/stats")).stats || {};
      const rodando = lista.map((u) => todas[u]).filter(Boolean);
      if (rodando.length) {
        for (const k of Object.keys(serie)) { serie[k].push(rodando.reduce((n, x) => n + (Number(x[k]) || 0), 0)); if (serie[k].length > N) serie[k].shift(); }
        desenha();
      }
    } catch (e) { /* the next reading tries again */ }
  };
  clearInterval(S.chartTimer);
  S.chartTimer = setInterval(ler, 3000);
  ler();
  return h("div", { class: "chart-row" }, ...tiles.map((x) => x.el));
}

// The two tabs of an app's window: the log and the console, as CasaOS has them.
// The unit as the catalog knows it, and the app it belongs to.
const unidadeInfo = (unit) => { for (const a of S.apps) { const u = a.units.find((x) => x.unit === unit); if (u) return { a, u }; } return null; };

function unitTabs(unit, ativa) {
  const aba = (k, rotulo, abrir) => h("button", { type: "button", role: "tab", "aria-selected": String(ativa === k), onclick: () => { if (ativa !== k) abrir(unit); } }, rotulo);
  const info = unidadeInfo(unit);
  const banco = info && info.u.db;
  return h("div", { class: "unit-tabs", role: "tablist" }, aba("console", t("console"), showConsole), aba("logs", t("logs"), showLogs),
    banco ? aba("db", t("dbCreds"), showDbCreds) : null, aba("history", t("history"), showHistory));
}

// A read-only field with its copy button, and an eye when it is a secret.
function campoCopiavel(rotulo, valor, secreto = false) {
  const entrada = h("input", { type: secreto ? "password" : "text", readonly: true, value: valor, "aria-label": rotulo });
  const copiar = h("button", { type: "button", class: "ghost", title: t("copy"), onclick: () => navigator.clipboard.writeText(valor).then(() => { copiar.textContent = t("copied"); setTimeout(() => { copiar.textContent = t("copy"); }, 1500); }) }, t("copy"));
  const olho = secreto ? h("button", { type: "button", class: "ghost", onclick: () => { const oculto = entrada.type === "password"; entrada.type = oculto ? "text" : "password"; olho.textContent = oculto ? t("hide") : t("show"); } }, t("show")) : null;
  return h("div", { class: "cred db-cred" }, h("label", {}, rotulo), entrada, olho, copiar);
}

// The dumps of a database: the list, the button to take one while it runs, and the restore that asks for the database name.
async function cartaoDumps(unit, c) {
  let lista = [];
  try { lista = (await api(`/api/dumps?unit=${encodeURIComponent(unit)}`)).dumps || []; } catch (e) { lista = []; }
  const linhas = lista.slice(0, 8).map((x) => {
    const confirma = h("input", { type: "text", placeholder: c.database, autocomplete: "off", "aria-label": t("dumpType") });
    const ir = h("button", { type: "button", class: "danger", disabled: true, onclick: async () => {
      await follow(() => api("/api/db/restore", { unit, file: x.file, confirm: confirma.value.trim() }));
    } }, t("dumpRestoreNow"));
    confirma.addEventListener("input", () => { ir.disabled = confirma.value.trim() !== c.database; });
    const caixa = h("div", { class: "dump-confirm", hidden: true }, h("p", { class: "cust-note" }, t("dumpRestoreNote")(c.database)), confirma, ir);
    return h("div", { class: "dump-row" },
      h("div", { class: "cfg-bk" },
        h("span", {}, new Date(x.date * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en")), h("span", { class: "muted" }, tamanho(x.size)),
        h("a", { class: "button ghost", href: `/api/db/dump/file?unit=${encodeURIComponent(unit)}&file=${encodeURIComponent(x.file)}`, download: x.file }, `⬇ ${t("download")}`),
        h("button", { type: "button", class: "ghost", onclick: () => { caixa.hidden = !caixa.hidden; } }, t("dumpRestore"))), caixa);
  });
  return h("div", { class: "cust-group" }, h("h4", {}, t("dumpTitle")), h("p", { class: "cust-note" }, t("dumpNote")),
    ...(linhas.length ? linhas : [h("p", { class: "muted" }, t("dumpNone"))]),
    h("div", { class: "row" }, h("button", { type: "button", onclick: async () => { await follow(() => api("/api/db/dump", { unit })); showDbCreds(unit); } }, t("dumpNow"))));
}

// How to connect to a database container: user, password, database, the host it has on the app's network, the port and the URL.
async function showDbCreds(unit) {
  closeLogs();
  const info = unidadeInfo(unit);
  let c;
  try { c = await api(`/api/db?unit=${encodeURIComponent(unit)}`); }
  catch (e) { return section(h("h3", {}, unit), unitTabs(unit, "db"), h("p", { class: "note" }, String(e.message))); }
  const redis = c.kind === "redis" || c.kind === "valkey";
  const exporPorta = h("button", { type: "button", class: "ghost", onclick: () => {
    S.preAddPort = { unit, host: c.port, container: c.port };
    abrirPersonalizar(info.a, "acesso", unit);
  } }, t("dbExpose"));
  section(h("h3", {}, unit), unitTabs(unit, "db"),
    callout("info", t("dbInternalNote")),
    h("div", { class: "cust-group" }, h("h4", {}, `${t("dbCreds")} · ${c.kind.toUpperCase()}`),
      ...(redis ? [] : [campoCopiavel(t("dbUser"), c.user), ...(c.database ? [campoCopiavel(t("dbName"), c.database)] : [])]),
      ...(c.password ? [campoCopiavel(t("dbPassword"), c.password, true)] : [h("p", { class: "cust-note" }, t("dbNoPassword"))]),
      campoCopiavel(t("dbHost"), c.host), campoCopiavel(t("dbPort"), String(c.port)),
      campoCopiavel(t("dbUrl"), c.url, !!c.password)),
    h("div", { class: "cust-group" }, h("h4", {}, t("dbExposeTitle")), h("p", { class: "cust-note" }, t("dbExposeNote")), h("div", { class: "row" }, exporPorta)),
    ["postgres", "mariadb", "mysql"].includes(c.kind) ? await cartaoDumps(unit, c) : null);
}

function showLogs(unit) {
  closeLogs();
  section(h("h3", {}, unit), unitTabs(unit, "logs"), miniGraficos(unit), logPane(unit));
}

function showHistory(unit) {
  closeLogs();
  const app = S.apps.find((a) => a.units.some((u) => u.unit === unit));
  section(h("h3", {}, unit), unitTabs(unit, "history"), opsPane(app ? app.id : null, false));
}

// -- Operations (the history of what the panel and `qh` did) and Events (what the containers did), as panes ----------

const quandoDe = (seg) => fsTime(new Date(seg * 1000).toISOString());

// The history, newest first; a click opens the output of that run in the same viewer the logs use. `pagina` adds the app filter.
function opsPane(appId, pagina) {
  const lista = h("div", { class: "ops-list" }), detalhe = h("div", { class: "ops-detail" });
  let filtro = appId;
  const abrir = async (e) => {
    try {
      const d = await api(`/api/history/${encodeURIComponent(e.id)}`);
      fill(detalhe, h("p", { class: "muted" }, `${t("act")[d.action] || d.action} · ${appName(d.app)} · ${t("from")} ${d.from || "?"}`),
        logPane(d.id || e.id, { texto: d.output || "—", nome: `${d.action}-${d.app}` }));
    } catch (err) { fill(detalhe, h("p", { class: "bad" }, String(err.message))); }
  };
  const desenhar = (entries) => {
    const linha = (e) => {
      const tr = h("tr", { tabindex: "0", class: "run" },
        h("td", {}, quandoDe(e.start)),
        !filtro && h("td", {}, appName(e.app)),
        h("td", {}, t("act")[e.action] || e.action, e.unit && e.unit !== e.app ? ` (${e.unit})` : ""),
        h("td", { class: e.rc === 0 ? "ok" : "bad" }, e.rc === 0 ? "✓" : `✗ ${e.rc ?? "?"}${e.rolled_back ? ` ↩ ${t("rolledBack")}` : ""}`),
        h("td", {}, `${Math.max(0, Math.round(e.end - e.start))}s`));
      tr.onclick = () => abrir(e);
      tr.onkeydown = (ev) => { if (ev.key === "Enter") abrir(e); };
      return tr;
    };
    fill(lista, entries.length
      ? h("table", { class: "hist" }, h("tr", {}, h("th", {}, t("when")), !filtro && h("th", {}, "App"), h("th", {}, t("what")), h("th", {}, t("result")), h("th", {}, t("took"))), ...entries.map(linha))
      : vazio(t("noHistory"), t("opsEmptyHelp"), t("goStore"), () => setView("store")));
    rotularTabelas(lista);
  };
  const carregar = async () => {
    fill(detalhe);
    S.opsUltimo = S.opsUltimo || {};
    if (!S.opsUltimo[filtro || ""]) fill(lista, esqueleto(4));
    const chave = filtro || "";
    const antes = S.opsUltimo[chave];
    if (antes) desenhar(antes.entries);                 // the last answer at once; the new one replaces it only if it differs
    try {
      const resp = await api(`/api/history?limit=200${filtro ? `&app=${encodeURIComponent(filtro)}` : ""}`);
      S.opsUltimo[chave] = resp;
      if (!antes || JSON.stringify(antes.entries) !== JSON.stringify(resp.entries)) desenhar(resp.entries);
    } catch (e) { fill(lista, h("p", { class: "note" }, String(e.message))); }
  };
  const apps = [["", t("allApps")], ["_host", t("hostName")], ...installed().map((a) => [a.id, a.name])];
  const sel = h("select", { "aria-label": "App" }, ...apps.map(([v, r]) => h("option", { value: v }, r)));
  sel.value = filtro || "";
  sel.addEventListener("change", () => { filtro = sel.value || null; S.histApp = filtro; carregar(); });
  carregar();
  return h("div", { class: "opspane" }, pagina ? h("div", { class: "row logsrc" }, h("label", {}, "App "), sel) : null, detalhe, lista);
}

// The container events of the last hour, newest first, in the same viewer.
function eventsPane() {
  const corpo = h("div", {}, esqueleto(4));
  let mostrado = null;
  // what the page already knows is shown at once; the answer that follows replaces it only when it says something else
  const pintar = (eventos) => {
    const nome = (e) => { const a = S.apps.find((x) => x.units.some((u) => u.unit === e.unit)); return a ? a.name : e.container; };
    const linhas = (eventos || []).map((e) => `${new Date(e.t * 1000).toLocaleTimeString(S.lang === "pt" ? "pt-BR" : "en-GB")}  ${nome(e)}  ${t("wEv")[e.kind] || e.kind}${e.text ? ` (${e.text})` : ""}`);
    const chave = linhas.join("\n");
    if (chave === mostrado) return;
    mostrado = chave;
    fill(corpo, linhas.length ? logPane("events", { texto: chave, nome: "events" }) : vazio(t("wEventsNone"), t("evEmptyHelp")));
  };
  if (S.events) pintar(S.events);
  api("/api/events").then((r) => { S.events = r.events; pintar(r.events); }).catch((e) => { if (mostrado === null) fill(corpo, h("p", { class: "bad" }, String(e.message))); });
  return h("div", {}, h("p", { class: "muted" }, t("mActivityHint")), corpo);
}

// The Records page: the log of a source, the operations, the events, the server's own console.
function pageTabs(ativa) {
  const aba = (k, rotulo) => h("button", { type: "button", role: "tab", "aria-selected": String(ativa === k),
    onclick: () => { if (ativa !== k) { S.logTab = k; S.logMounted = null; renderLogsPage(); } } }, rotulo);
  return h("div", { class: "unit-tabs", role: "tablist" }, aba("logs", t("tabLogsOnly")), aba("ops", t("opsTab")), aba("events", t("eventsTab")), aba("console", t("consoleServer")));
}

// The log of a source in a window over the page (nothing is navigated away from): the same viewer, live, closed with the window.
function abrirJanelaLogs(fonte, titulo) {
  closeLogs();
  $("lw-title").textContent = titulo || fonte;
  fill($("lw-body"), logPane(fonte));
  $("logwin").showModal();
}

// Open the Records page on a log source (an app's unit, "qh-store", "system" or "ctr:<container>").
function abrirRegistros(fonte) { S.logTab = "logs"; S.logSrc = fonte; S.logMounted = null; setView("logs"); }

function renderLogsPage() {
  if (S.view !== "logs") return;
  const aba = S.logTab || "logs";
  const chave = aba === "logs" ? `logs:${S.logSrc || "qh-store"}` : aba === "ops" ? `ops:${S.histApp || ""}` : aba;
  if (S.logMounted === chave) return;
  closeLogs();
  S.logMounted = chave;
  if (aba === "console") { fill($("logs-page"), pageTabs(aba), consolePane("host")); return; }
  if (aba === "ops") { fill($("logs-page"), pageTabs(aba), opsPane(S.histApp, true)); return; }
  if (aba === "events") { fill($("logs-page"), pageTabs(aba), eventsPane()); return; }
  const fonte = S.logSrc || "qh-store";
  const fontes = () => [["qh-store", t("logPanel")], ["system", t("logSystem")],
    ...installed().flatMap((a) => a.units.filter((u) => u.installed).map((u) => [u.unit, a.units.length > 1 ? `${a.name} · ${u.unit}` : a.name]))];
  const sel = h("select", { "aria-label": t("logSource") });
  // The containers of the host come from Podman, once: the list paints at once, and the select takes them in when they arrive
  // (the stream already open is left alone).
  const pintarOpcoes = () => {
    fill(sel, ...fontes().map(([v, r]) => h("option", { value: v }, r)),
      ...((S.ctrNomes || []).length ? [h("optgroup", { label: t("logContainers") }, ...S.ctrNomes.map((n) => h("option", { value: `ctr:${n}` }, n)))] : []));
    sel.value = fonte;
  };
  if (!S.ctrNomes) {
    S.ctrNomes = [];
    api("/api/containers").then((r) => {
      S.ctrNomes = (r.containers || []).filter((c) => c.origin === "external").map((c) => c.name);
      if (S.logMounted === chave) pintarOpcoes();
    }).catch(() => {});
  }
  pintarOpcoes();
  sel.addEventListener("change", () => { S.logSrc = sel.value; S.logMounted = null; renderLogsPage(); });
  fill($("logs-page"), pageTabs("logs"), h("div", { class: "row logsrc" }, h("label", {}, `${t("logSource")} `), sel), logPane(fonte));
}

// -- console ------------------------------------------------------------------
// A terminal over a WebSocket, with no library: the pty on the server does the line editing, and
// this keeps the screen. It understands what a shell with TERM=dumb sends — \r, \n, backspace, tab
// — and drops the colour and cursor sequences. Full-screen programs (vim, top) are out of reach.

const ANSI = /\x1b\[[0-9;?]*[ -\/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b[@-Z\\-_]/g;
const TERM_LINES = 2000;

function termNew() { return { lines: [""], row: 0, col: 0, pend: "" }; }

function termFeed(term, chunk) {
  let s = term.pend + chunk;
  term.pend = "";
  // An escape sequence cut by the end of a chunk waits for the next one.
  const i = s.lastIndexOf("\x1b");
  if (i >= 0 && i > s.length - 16 && !/^(\x1b\[[0-9;?]*[ -\/]*[@-~]|\x1b\][^\x07]*\x07|\x1b[@-Z\\-_])/.test(s.slice(i))) {
    term.pend = s.slice(i);
    s = s.slice(0, i);
  }
  s = s.replace(ANSI, "");
  const put = (ch) => {
    const l = term.lines[term.row];
    term.lines[term.row] = l.slice(0, term.col).padEnd(term.col, " ") + ch + l.slice(term.col + 1);
    term.col++;
  };
  for (const ch of s) {
    if (ch === "\n") {
      term.row++;
      if (term.row >= term.lines.length) term.lines.push("");
    } else if (ch === "\r") term.col = 0;
    else if (ch === "\b") term.col = Math.max(0, term.col - 1);
    else if (ch === "\t") { do put(" "); while (term.col % 8); }
    else if (ch >= " " && ch !== "\x7f") put(ch);
  }
  if (term.lines.length > TERM_LINES) {
    const cortar = term.lines.length - TERM_LINES;
    term.lines.splice(0, cortar);
    term.row = Math.max(0, term.row - cortar);
  }
  return term;
}

// What a key sends to a terminal, or null when it is not ours (a shortcut of the browser's).
function termKey(ev) {
  const k = ev.key;
  if (ev.ctrlKey && !ev.altKey && !ev.metaKey && k.length === 1 && /[a-z]/i.test(k)) {
    if (k.toLowerCase() === "c" && typeof getSelection === "function" && String(getSelection()).length) return null;   // a copy
    if (k.toLowerCase() === "v") return null;                                                            // a paste
    return String.fromCharCode(k.toUpperCase().charCodeAt(0) - 64);
  }
  if (ev.ctrlKey || ev.metaKey || ev.altKey) return null;
  return { Enter: "\r", Backspace: "\x7f", Tab: "\t", Escape: "\x1b", ArrowUp: "\x1b[A", ArrowDown: "\x1b[B",
           ArrowRight: "\x1b[C", ArrowLeft: "\x1b[D", Home: "\x1b[H", End: "\x1b[F", Delete: "\x1b[3~" }[k]
    ?? (k.length === 1 ? k : null);
}

function closeConsole() {
  if (S.termWs) { try { S.termWs.close(); } catch (e) { /* already gone */ } S.termWs = null; }
  clearTimeout(S.termTimer);
}

function showConsole(unit) {
  closeLogs();
  section(h("h3", {}, unit), unitTabs(unit, "console"), consolePane(unit));
}

// A terminal on a WebSocket: `unit` is an app's unit, or "host" for the server itself.
function consolePane(unit) {
  const term = termNew();
  const tela = h("pre", { class: "term", tabindex: "0", "aria-label": t("console") });
  const estado = h("span", { class: "muted" }, t("logConnecting"));
  const enviar = (d) => { if (S.termWs && S.termWs.readyState === 1) S.termWs.send(JSON.stringify({ t: "in", d })); };
  const pintar = () => {
    S.termTimer = null;
    // The caret: a block over the character under it (or an empty one at the end of the line), so the text itself is unchanged.
    const ls = term.lines, r = Math.min(term.row, ls.length - 1), c = term.col, linha = ls[r];
    const antes = ls.slice(0, r).concat([linha.slice(0, c)]).join("\n");
    const depois = linha.slice(c + 1) + (r < ls.length - 1 ? "\n" + ls.slice(r + 1).join("\n") : "");
    fill(tela, antes, h("span", { class: "cur" }, linha.slice(c, c + 1)), depois);
    tela.scrollTop = tela.scrollHeight;
  };
  tela.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && quadro.classList.contains("term-full")) { ev.preventDefault(); cheia.click(); return; }
    const d = termKey(ev);
    if (d === null || d === undefined) return;
    ev.preventDefault();
    enviar(d);
  });
  tela.addEventListener("paste", (ev) => {
    ev.preventDefault();
    enviar(((ev.clipboardData || {}).getData || (() => ""))("text").replace(/\r?\n/g, "\r"));
  });
  const atalho = (rotulo, d) => h("button", { type: "button", class: "ghost", onclick: () => { enviar(d); tela.focus(); } }, rotulo);
  const shell = S.termShell || "auto";
  const escolha = h("span", { class: "seg shell-pick", role: "group", "aria-label": t("consoleShell") },
    ...[["auto", t("consoleShellAuto")], ["sh", "Sh"], ["bash", "Bash"]].map(([v, r]) =>
      h("button", { type: "button", class: shell === v ? "on" : "", "aria-pressed": String(shell === v),
                    onclick: () => { if (shell !== v) { S.termShell = v; showConsole(unit); } } }, r)));
  const cheia = h("button", { type: "button", class: "ghost", onclick: () => {
    const ligada = quadro.classList.toggle("term-full");
    cheia.textContent = ligada ? t("consoleFullExit") : t("consoleFull");
    tela.focus();
  } }, t("consoleFull"));
  // The commands the app declares (app.json scripts) for this container: a click types the line into the terminal and runs it.
  const dono = S.apps.find((x) => x.units.some((u) => u.unit === unit));
  const scripts = ((dono && dono.scripts) || []).filter((x) => x.unit === unit);
  const botoesScripts = scripts.length ? h("div", { class: "row scripts-row" }, h("span", { class: "muted" }, t("scriptsLabel")),
    ...scripts.map((x) => h("button", { type: "button", class: "ghost", title: x.command, onclick: () => { enviar(`${x.command}\r`); tela.focus(); } }, askText(x.name)))) : null;
  const quadro = h("div", { class: "consolepane" },
    h("div", { class: "row" }, escolha, atalho("Ctrl-C", "\x03"), atalho("Ctrl-D", "\x04"), atalho("Tab", "\t"), cheia, estado),
    botoesScripts, h("p", { class: "help" }, unit === "host" ? t("consoleHostHint") : t("consoleHint")), tela);
  const proto = (typeof location !== "undefined" && location.protocol === "https:") ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${(typeof location !== "undefined" && location.host) || ""}/api/shell?unit=${encodeURIComponent(unit)}&shell=${shell}`);
  S.termWs = ws;
  ws.onopen = () => {
    estado.textContent = t("logLive");
    ws.send(JSON.stringify({ t: "size", c: 100, r: 28 }));
    tela.focus();
    // a command another page asked for (Settings → Network: install Tailscale): typed and run once the shell is up
    if (unit === "host" && S.termPreload) { const c = S.termPreload; S.termPreload = null; setTimeout(() => enviar(`${c}\r`), 400); }
  };
  ws.onmessage = (ev) => { termFeed(term, String(ev.data)); if (!S.termTimer) S.termTimer = setTimeout(pintar, 30); };
  ws.onclose = () => { estado.textContent = t("logEnded"); if (S.termWs === ws) S.termWs = null; pintar(); };
  ws.onerror = () => { estado.textContent = t("consoleFailed"); };
  return quadro;
}

// -- Storage: the disk at a glance (images, volumes, containers) ------------------------------------------------

S.st = { tab: "imgActive", q: "", chart: "images", loaded: false };

async function loadStorage() {
  const st = S.st;
  try {
    // all four at once: the networks (`/api/resources`) no longer wait for the other three
    const [im, vo, co, rec] = await Promise.all([api("/api/images"), api("/api/volumes"), api("/api/containers"),
      api("/api/resources").catch(() => ({ networks: [] }))]);
    const redes = rec.networks || [];
    const novo = JSON.stringify([im.images, vo.volumes, co.containers, redes]);
    const igual = st.loaded && st.json === novo && !st.error;
    st.images = im.images; st.vols = vo.volumes; st.ctrs = co.containers; st.redes = redes; st.error = null; st.json = novo;
    cacheGuardar("storage", { images: st.images, vols: st.vols, ctrs: st.ctrs, redes });
    st.disks = await api("/api/disks").catch(() => st.disks || null);
    if (igual && JSON.stringify(st.disks) === st.disksJson) return;      // the same as what is on the screen
    st.disksJson = JSON.stringify(st.disks);
  } catch (e) { st.error = String(e.message); }
  st.loaded = true;
  renderStorage();
}

async function loadStorageUsage() {
  try { S.st.usage = (await api("/api/usage")).apps; } catch (e) { S.st.usage = []; }
  renderStorage();
}

function abrirArmazenamento(tab) { S.st.tab = tab; setView("storage"); }

const dia = (iso) => (iso ? fsTime(iso).split(",")[0] : "—");
const nomeDoApp = (id) => (S.apps.find((a) => a.id === id) || {}).name || id;

function renderStorage() {
  if (S.view !== "storage") return;
  const st = S.st;
  if (!st.loaded) { fill($("storage-page"), esqueleto(3), esqueleto(6)); return; }
  if (st.error) { fill($("storage-page"), h("p", { class: "bad" }, st.error)); return; }
  const imgAtivas = st.images.filter((i) => !i.removable), imgLivres = st.images.filter((i) => i.removable);
  const volAtivos = st.vols.filter((v) => v.in_use), volLivres = st.vols.filter((v) => !v.in_use);
  const livres = imgLivres.reduce((n, i) => n + i.size, 0);
  const contador = (rotulo, valor, aviso, extra) => h("div", { class: `stg-c ${aviso ? "warn" : ""}`.trim() },
    h("small", {}, rotulo), h("b", {}, String(valor)), extra ? h("span", { class: "muted" }, extra) : null);
  const contadores = h("div", { class: "stg-counters" },
    contador(t("stImages"), st.images.length), contador(t("stImagesUnused"), imgLivres.length, imgLivres.length > 0, livres ? sizeOf(livres) : null),
    contador(t("stVolumes"), st.vols.length), contador(t("stVolumesUnused"), volLivres.length, volLivres.length > 0));

  // The chart: one bar per image, or per app (its data, plus its share of the images it uses).
  let linhas;
  if (st.chart === "apps") {
    const usos = {};
    for (const im of st.images) {
      const apps = [...new Set(im.used_by.map((u) => u.app).filter(Boolean))];
      for (const a of apps) usos[a] = (usos[a] || 0) + im.size / apps.length;
    }
    const dados = {};
    for (const x of st.usage || []) dados[x.app] = x.bytes;
    const ids = [...new Set([...Object.keys(usos), ...Object.keys(dados)])];
    linhas = ids.map((a) => ({ nome: nomeDoApp(a), total: (usos[a] || 0) + (dados[a] || 0), ok: true,
                               detalhe: `${bytes(usos[a] || 0)} + ${bytes(dados[a] || 0)}` })).sort((a, b) => b.total - a.total).slice(0, 18);
  } else {
    linhas = st.images.slice(0, 18).map((im) => ({ nome: im.names[0], total: im.size, ok: !im.removable, detalhe: im.names.length > 1 ? `+${im.names.length - 1}` : "" }));
  }
  const maior = Math.max(1, ...linhas.map((l) => l.total));
  const barraDe = (l) => { const i = h("i", { class: l.ok ? "" : "bad" }); i.style.width = `${Math.max(1, (l.total / maior) * 100)}%`; return h("span", { class: "stg-track" }, i); };
  const modo = (k, rotulo) => h("button", { type: "button", "aria-pressed": String(st.chart === k),
    onclick: () => { st.chart = k; if (k === "apps" && !st.usage) loadStorageUsage(); else renderStorage(); } }, rotulo);
  const grafico = h("section", { class: st.chart === "apps" ? "stg-chart apps" : "stg-chart" },
    h("div", { class: "stg-chart-h" }, h("b", {}, t("stDist")), h("span", { class: "seg", role: "group" }, modo("images", t("stByImage")), modo("apps", t("stByApp"))),
      h("span", { class: "stg-legend" }, h("i", {}), t("stInUse"), h("i", { class: "bad" }), t("stFree"))),
    st.chart === "apps" ? h("p", { class: "muted" }, t("stByAppNote"), " ", h("button", { type: "button", class: "link", onclick: async () => {
      st.usage = null; renderStorage();
      try { st.usage = (await api("/api/usage?refresh=1")).apps; } catch (e) { st.usage = []; }
      renderStorage();
    } }, t("resUsageRefresh"))) : null,
    st.chart === "apps" && !st.usage ? h("p", { class: "muted" }, t("resUsageLoading"))
      : h("div", {}, ...linhas.map((l) => h("div", { class: "stg-row" }, h("span", { class: "stg-name", title: l.nome }, l.nome), barraDe(l),
          h("span", { class: "stg-size" }, h("span", { class: "stg-tot" }, bytes(l.total)), l.detalhe ? h("small", { class: "muted" }, l.detalhe) : null)))));

  // The tabs and the search.
  const abas = [["imgActive", t("stTabImgActive"), imgAtivas.length], ["imgUnused", t("stTabImgUnused"), imgLivres.length],
                ["volActive", t("stTabVolActive"), volAtivos.length], ["volUnused", t("stTabVolUnused"), volLivres.length], ["netUnused", t("stTabNetUnused"), (st.redes || []).length], ["ctrs", t("stTabCtrs"), st.ctrs.length]];
  const barraAbas = h("div", { class: "unit-tabs stg-tabs", role: "tablist" }, ...abas.map(([k, r, n]) =>
    h("button", { type: "button", role: "tab", "aria-selected": String(st.tab === k), onclick: () => { st.tab = k; renderStorage(); } }, r, " ", h("span", { class: "count" }, String(n)))));
  const busca = h("input", { type: "search", placeholder: t("stSearch"), "aria-label": t("stSearch"), value: st.q });
  busca.addEventListener("input", () => { st.q = busca.value; renderTabela(); });
  const quadro = h("div", { class: "stg-table" });
  const semResultado = () => (st.q.trim()
    ? vazio(t("stNone"), t("stNoneSearch"), t("stClearSearch"), () => { st.q = ""; renderStorage(); })
    : vazio(t("stNone"), t("stNoneHelp")));
  const casa = (...campos) => !st.q.trim() || campos.join(" ").toLowerCase().includes(st.q.trim().toLowerCase());

  // Sorting: a click on a header orders the table by it, a second click reverses it. One choice per table, kept while the page is open.
  st.ordem = st.ordem || {};
  const comparar = (a, b) => {
    if (a === b) return 0;
    if (a === null || a === undefined || a === "") return 1;               // what has no value goes last, either way
    if (b === null || b === undefined || b === "") return -1;
    return typeof a === "number" && typeof b === "number" ? a - b : String(a).localeCompare(String(b), S.lang, { numeric: true, sensitivity: "base" });
  };
  const ordenar = (tabela, lista, colunas, padrao) => {
    const o = st.ordem[tabela] || padrao;
    const col = colunas.find((c) => c.k === o.k);
    if (!col) return lista;
    return lista.map((x, i) => [x, i]).sort((x, y) => {
      const va = col.v(x[0]), vb = col.v(y[0]);
      const vazio = (v) => v === null || v === undefined || v === "";
      if (vazio(va) || vazio(vb)) return comparar(va, vb) || x[1] - y[1];     // empty values last, whatever the direction
      return (comparar(va, vb) * (o.dir === "desc" ? -1 : 1)) || x[1] - y[1];
    }).map((x) => x[0]);
  };
  const cabecalho = (tabela, colunas, padrao) => {
    const o = st.ordem[tabela] || padrao;
    return h("tr", {}, ...colunas.map((c) => {
      if (!c.k) return h("th", {});
      const ativa = o.k === c.k;
      const th = h("th", { class: c.num ? "num" : "", "aria-sort": ativa ? (o.dir === "desc" ? "descending" : "ascending") : "none" },
        h("button", { type: "button", class: "sort", title: t("stSortBy")(c.rot), onclick: () => {
          st.ordem[tabela] = ativa ? { k: c.k, dir: o.dir === "desc" ? "asc" : "desc" } : { k: c.k, dir: c.primeiro || "asc" };
          renderTabela();
        } }, c.rot, h("span", { class: "sort-i", "aria-hidden": "true" }, ativa ? (o.dir === "desc" ? " ▼" : " ▲") : "")));
      return th;
    }));
  };
  const estadoImg = (im) => (im.removable ? [t("stFree"), "off"] : im.in_use ? [t("stInUse"), "on"] : [t("stWanted"), "wait"]);
  const pilula = (txt, k) => h("span", { class: `pill ${k}` }, txt);
  // A button that asks twice: the first click only says "Confirm".
  const duplo = (rotulo, acao, classe = "ghost force") => {
    let pediu = false;
    const b = h("button", { type: "button", class: classe }, rotulo);
    b.addEventListener("click", () => { if (!pediu) { pediu = true; b.textContent = t("resSure"); return; } acao(); });
    return b;
  };
  const limpar = (tipo, palavra) => async () => {
    await jobWindow(t("resWorking"), () => api("/api/prune", { kind: tipo, confirm: palavra ? palavra() : undefined }));
    loadStorage();
  };
  const detalheImagem = async (im, cel) => {
    const linhasK = Object.entries(im.labels || {}).map(([k, v]) => h("tr", {}, h("th", {}, k), h("td", {}, v)));
    const topo = h("table", { class: "hist kv" }, h("tr", {}, h("th", {}, "id"), h("td", {}, im.id)), ...linhasK);
    fill(cel, topo, h("p", { class: "muted" }, t("resUsageLoading")));
    try {
      const hs = await api(`/api/images/history?id=${im.id}`);
      fill(cel, topo, h("h4", {}, t("imgHistory")), h("table", { class: "hist" }, ...hs.layers.map((c) => h("tr", {},
        h("td", { class: "muted" }, fsTime(c.created)), h("td", {}, h("code", {}, c.by || "—")), h("td", { class: "num" }, c.size ? bytes(c.size) : "")))));
    } catch (e) { fill(cel, h("p", { class: "bad" }, String(e.message))); }
  };
  const quemUsa = (im) => [...new Set(im.used_by.map((u) => (u.app ? nomeDoApp(u.app) : u.container)))].join(", ");
  const colsImg = () => [{ k: "name", rot: t("stColImage"), v: (im) => im.names[0] }, { k: "id", rot: t("stColId"), v: (im) => im.short },
    { k: "size", rot: t("stColSize"), num: true, primeiro: "desc", v: (im) => im.size }, { k: "created", rot: t("stColCreated"), primeiro: "desc", v: (im) => im.created },
    { k: "used", rot: t("stColUsedBy"), v: quemUsa }, { k: "status", rot: t("stColStatus"), v: (im) => estadoImg(im)[0] }, { v: () => null }];
  const tabelaImagens = (lista) => {
    const padrao = { k: "size", dir: "desc" };
    const vistas = ordenar("img", lista.filter((im) => casa(im.names.join(" "), im.id)), colsImg(), padrao);
    return vistas.length ? h("table", { class: "hist stg" },
      cabecalho("img", colsImg(), padrao),
      ...vistas.flatMap((im) => {
        const quem = [...new Set(im.used_by.map((u) => (u.app ? nomeDoApp(u.app) : u.container)))];
        const [txt, k] = estadoImg(im);
        const cel = h("td", { colspan: "7" });
        const detalhes = h("tr", { hidden: true }, cel);
        let aberto = false;
        const acoes = [h("button", { type: "button", class: "ghost", onclick: () => {
          aberto = !aberto; detalhes.hidden = !aberto;
          if (aberto) detalheImagem(im, cel);
        } }, t("imgDetails"))];
        if (im.removable) acoes.push(duplo(t("imgRemove"), async () => {
          await jobWindow(t("imgRemove"), () => api("/api/images/rm", { id: im.id }));
          loadStorage();
        }));
        return [h("tr", {}, h("td", {}, ...im.names.map((n) => h("div", {}, n))), h("td", {}, h("code", {}, im.short)), h("td", { class: "num" }, bytes(im.size)),
          h("td", {}, dia(im.created)), h("td", {}, quem.length ? quem.join(", ") : h("span", { class: "muted" }, "—")), h("td", {}, pilula(txt, k)),
          h("td", { class: "stg-actions" }, ...acoes)), detalhes];
      })) : semResultado();
  };
  const colsVol = () => [{ k: "name", rot: t("stColName"), v: (v) => v.name }, { k: "driver", rot: t("stColDriver"), v: (v) => v.driver },
    { k: "created", rot: t("stColCreated"), primeiro: "desc", v: (v) => v.created }, { k: "status", rot: t("stColStatus"), v: (v) => (v.in_use ? t("stInUse") : t("stFree")) }];
  const tabelaVolumes = (lista) => {
    const padrao = { k: "name", dir: "asc" };
    const vistos = ordenar("vol", lista.filter((v) => casa(v.name)), colsVol(), padrao);
    return vistos.length ? h("table", { class: "hist stg" },
      cabecalho("vol", colsVol(), padrao),
      ...vistos.map((v) => h("tr", {}, h("td", {}, h("code", {}, v.name)), h("td", {}, v.driver), h("td", {}, dia(v.created)),
        h("td", {}, pilula(v.in_use ? t("stInUse") : t("stFree"), v.in_use ? "on" : "off"))))) : semResultado();
  };
  const appDaUnit = (u) => S.apps.find((a) => a.units.some((x) => x.unit === u));
  const colsCtr = () => [{ k: "name", rot: t("stColName"), v: (c) => c.name }, { k: "image", rot: t("stColImage"), v: (c) => c.image },
    { k: "state", rot: t("stColStatus"), v: (c) => c.state }, { k: "origin", rot: t("stColOrigin"), v: (c) => (c.origin === "qh" ? t("stOriginQh") : t("stOriginExt")) },
    { k: "created", rot: t("stColCreated"), primeiro: "desc", v: (c) => c.created }, { v: () => null }];
  const tabelaContainers = () => {
    const padrao = { k: "origin", dir: "asc" };           // the others first; the sort is stable, so the server's order holds inside each group
    const vistos = st.ctrs.filter((c) => casa(c.name, c.image));
    const ordem = ordenar("ctr", vistos, colsCtr(), padrao);
    const agir = async (c, acao, confirm) => {
      await jobWindow(t({ start: "ctrBtnStart", stop: "ctrBtnStop", remove: "ctrRemove" }[acao]), () => api("/api/containers/action", { name: c.name, action: acao, confirm }));
      loadStorage();
    };
    return h("div", {}, h("p", { class: "muted" }, t("stForeignNote")),
      vistos.length ? h("table", { class: "hist stg" },
        cabecalho("ctr", colsCtr(), padrao),
        ...ordem.flatMap((c) => {
          const dono = c.origin === "qh" ? appDaUnit(c.unit) : null;
          let confirmando = false;
          const campo = h("input", { type: "text", autocomplete: "off", placeholder: t("stTypeName"), "aria-label": t("stTypeName") });
          const rodando = c.state === "running";
          const acoes = [h("button", { type: "button", class: "ghost", onclick: () => abrirJanelaLogs(`ctr:${c.name}`, `${t("logs")} — ${c.name}`) }, t("logs"))];
          const verbo = rodando ? "stop" : "start";
          // A container of the repository is the unit's: starting and stopping go through systemd (a plain `podman stop` would be
          // undone by the restart policy). One of somebody else's is Podman's own.
          acoes.push(h("button", { type: "button", class: "ghost", onclick: async () => {
            if (c.origin === "external") return agir(c, verbo);
            await jobWindow(rodando ? t("ctrBtnStop") : t("ctrBtnStart"), () => api("/api/unit", { unit: c.unit, verb: verbo }));
            loadStorage();
          } }, rodando ? t("ctrBtnStop") : t("ctrBtnStart")));
          if (c.origin === "external") {
            // removing asks for the name, and only a stopped container can go
            const apagar = h("button", { type: "button", class: "ghost force", disabled: rodando, title: rodando ? t("ctrStopFirst") : "", onclick: () => {
              if (rodando) return;
              if (!confirmando) { confirmando = true; campo.hidden = false; apagar.textContent = t("confirm"); return; }
              agir(c, "remove", campo.value);
            } }, t("ctrRemove"));
            campo.hidden = true;
            acoes.push(campo, apagar);
          } else if (dono) {
            // the container is the app's: removing it is removing the app, which has its own confirmation (and what to do with the data)
            acoes.push(h("button", { type: "button", class: "ghost force", title: t("ctrRemoveApp"), onclick: () => { openPanel(dono.id); plan("remove"); } }, `${t("ctrRemove")}…`));
          }
          return [h("tr", {}, h("td", {}, c.name), h("td", {}, h("code", {}, c.image)), h("td", {}, pilula(c.state || "—", rodando ? "on" : "off")),
            h("td", {}, c.origin === "qh"
              ? (dono ? h("button", { type: "button", class: "link", onclick: () => openPanel(dono.id) }, dono.name) : pilula(t("stOriginQh"), "on"))
              : pilula(t("stOriginExt"), "wait")),
            h("td", {}, dia(c.created)), h("td", { class: "stg-actions" }, ...acoes))];
        })) : semResultado());
  };
  const tabelaRedes = () => (st.redes || []).length
    ? h("table", { class: "hist stg" }, cabecalho("net", [{ k: "name", rot: t("stColName"), v: (n) => n.name }], { k: "name", dir: "asc" }),
      ...ordenar("net", st.redes.filter((n) => casa(n.name)), [{ k: "name", v: (n) => n.name }], { k: "name", dir: "asc" }).map((n) => h("tr", {}, h("td", {}, h("code", {}, n.name)))))
    : semResultado();
  // What the tab can clear all at once: the unused images, volumes or networks. A volume is data, so it asks for the word.
  const palavraV = h("input", { type: "text", autocomplete: "off", "aria-label": "volumes", placeholder: "volumes" });
  const apagarVol = duplo(t("stDeleteAll"), limpar("volumes", () => palavraV.value));
  apagarVol.disabled = true;                              // only once the word is typed
  palavraV.addEventListener("input", () => { apagarVol.disabled = palavraV.value.trim() !== "volumes"; });
  const limpeza = () => {
    if (st.tab === "imgUnused" && imgLivres.length)
      return h("div", { class: "stg-clean" }, h("p", {}, t("resImagesNote")(imgLivres.length, sizeOf(livres))),
        duplo(`${t("stDeleteAll")} (${sizeOf(livres)})`, limpar("images")));
    if (st.tab === "volUnused" && volLivres.length)
      return h("div", { class: "stg-clean danger" }, h("p", {}, h("b", {}, icone("alert"), ` ${t("resVolumesTitle")}`), " ", t("resVolumesWarn")),
        h("div", { class: "stg-confirm" }, palavraV, apagarVol));
    if (st.tab === "netUnused" && (st.redes || []).length)
      return h("div", { class: "stg-clean" }, h("p", {}, t("stNetNote")), duplo(t("stDeleteAll"), limpar("networks")));
    return null;
  };
  function renderTabela() {
    fill(quadro, st.tab === "imgActive" ? tabelaImagens(imgAtivas) : st.tab === "imgUnused" ? tabelaImagens(imgLivres)
      : st.tab === "volActive" ? tabelaVolumes(volAtivos) : st.tab === "volUnused" ? tabelaVolumes(volLivres)
      : st.tab === "netUnused" ? tabelaRedes() : tabelaContainers());
    rotularTabelas(quadro);
  }
  renderTabela();
  S.st.painted = true;
  const uso = (m) => {
    if (!m) return h("span", { class: "muted" }, t("stNotMounted"));
    const u = m.total ? (m.used / m.total) * 100 : null;
    return h("div", { class: "dsk-m" }, h("code", {}, m.mount), " ", h("small", { class: "muted" }, m.type),
      u === null ? null : h("div", { class: "bar" + (u > 90 ? " bad" : u > 75 ? " warn" : "") }, h("i", { style: `width:${u.toFixed(0)}%` })),
      u === null ? null : h("small", { class: "muted" }, `${bytes(m.total - m.used)} ${t("stFreeOf")} ${bytes(m.total)}`));
  };
  const dk = st.disks;
  const discos = h("section", { class: "dsk" }, h("h3", {}, t("stDisks")),
    dk && dk.disks.length ? h("div", { class: "dsk-g" }, ...dk.disks.map((d) => h("div", { class: "dsk-c" },
      h("div", { class: "dsk-h" }, h("b", {}, d.name), " ", h("span", { class: "tag" }, d.type.toUpperCase()),
        d.removable ? h("span", { class: "tag" }, t("stRemovable")) : null, d.readonly ? h("span", { class: "tag" }, t("stReadOnly")) : null),
      h("small", { class: "muted" }, [d.vendor, d.model, bytes(d.size)].filter(Boolean).join(" · ")),
      ...(d.mounted ? [uso(d.mounted)] : []),
      ...d.partitions.map((p) => h("div", { class: "dsk-p" }, h("small", {}, `${p.name} · ${bytes(p.size)}`), uso(p.mounted)))))) : h("p", { class: "muted" }, t("stDisksNone")),
    dk && dk.network.length ? h("div", {}, h("h4", {}, t("stNetShares")), ...dk.network.map((n) => h("div", { class: "dsk-p" }, h("small", {}, `${n.source}`), uso(n)))) : null);
  fill($("storage-page"), discos, contadores, grafico, barraAbas, limpeza(), h("div", { class: "row stg-bar" }, busca,
    h("button", { type: "button", class: "ghost", onclick: () => { S.st.loaded = false; renderStorage(); loadStorage(); } }, t("stRefresh"))), quadro);
}

// -- wiring -----------------------------------------------------------------

$("search").addEventListener("input", (e) => { S.search = e.target.value; renderGrid(); });
$("tab-apps").addEventListener("click", () => setView("apps"));
$("tab-store").addEventListener("click", () => setView("store"));
$("tab-metrics").addEventListener("click", () => setView("metrics"));
$("tab-news").addEventListener("click", () => setView("news"));
$("tab-logs").addEventListener("click", () => setView("logs"));
$("tab-storage").addEventListener("click", () => setView("storage"));
$("lang").addEventListener("click", () => {
  S.lang = S.lang === "pt" ? "en" : "pt";
  localStorage.setItem("qh-lang", S.lang);
  S.group = null;
  renderChrome();
  load();
});
$("p-close").addEventListener("click", () => $("panel").close());
$("c-close").addEventListener("click", () => $("custom").close());
$("panel").addEventListener("close", () => { closeLogs(); renderLogsPage(); });
$("files-btn").addEventListener("click", () => openFiles(""));
$("lw-close").addEventListener("click", () => $("logwin").close());
$("logwin").addEventListener("close", () => { closeLogs(); fill($("lw-body")); });      // the stream ends with the window
$("files-page").addEventListener("dragover", (ev) => {
  if (![...((ev.dataTransfer || {}).types || [])].includes("Files")) return;          // a move inside the list is not an upload
  ev.preventDefault(); $("files-page").classList.add("drop");
});
$("files-page").addEventListener("dragleave", () => $("files-page").classList.remove("drop"));
$("files-page").addEventListener("drop", (ev) => {
  ev.preventDefault();
  $("files-page").classList.remove("drop");
  uploadFiles([...((ev.dataTransfer || {}).files || [])]);
});
$("settings-btn").addEventListener("click", openSettings);
$("backups-btn").addEventListener("click", openBackups);

// Every backup of every app in one place: filter by app, download, or start the restore (which opens the app's own confirmation).
async function openBackups() {
  if (S.view !== "backups") setView("backups");
  const corpo = $("b-body");
  let b;
  try { b = await api("/api/backups/all"); } catch (e) { return fill(corpo, h("p", { class: "bad" }, String(e.message))); }
  const apps = [...new Set(b.backups.map((x) => x.app))].sort();
  const filtro = h("select", { "aria-label": t("backupsApp") }, h("option", { value: "" }, t("backupsAll")), ...apps.map((id) => h("option", { value: id }, (S.apps.find((a) => a.id === id) || { name: id }).name)));
  const lista = h("div", { class: "bk-list" });
  const desenha = () => {
    const itens = b.backups.filter((x) => !filtro.value || x.app === filtro.value);
    fill(lista, ...(itens.length ? itens.map((x) => {
      const a = S.apps.find((y) => y.id === x.app);
      return h("div", { class: "bk-row" },
        h("div", { class: "bk-app" }, h("strong", {}, a ? a.name : x.app), h("small", { class: "muted" }, x.file)),
        h("span", { class: "muted" }, new Date(x.date * 1000).toLocaleString(S.lang === "pt" ? "pt-BR" : "en")),
        h("span", { class: "muted" }, tamanho(x.size)),
        h("span", { class: "bk-act" },
          h("a", { class: "button ghost", href: `/api/backup/file?app=${encodeURIComponent(x.app)}&file=${encodeURIComponent(x.file)}`, download: x.file }, `⬇ ${t("download")}`),
          a ? h("button", { type: "button", onclick: async () => { openPanel(a.id); await plan("restore", x.file); } }, t("restoreAction"))
            : h("span", { class: "muted", title: t("backupsNoApp") }, "—")));
    }) : [h("p", { class: "muted" }, t("noBackups"))]));
  };
  filtro.addEventListener("change", desenha);
  fill(corpo, h("div", { class: "bk-bar" }, h("label", {}, t("backupsApp"), " ", filtro), h("span", { class: "muted" }, `${t("backupDir")}: ${b.dir}`)), lista);
  desenha();
}
$("b-close").addEventListener("click", () => $("bulk").close());
$("i-close").addEventListener("click", () => $("install").close());
// A click on the dim area around a window closes it, as a click on the ✕ does. Not the code editor (an edit could be lost), and only when
// the press and the release were both out there, so selecting text and letting go outside does not close it.
for (const id of ["panel", "install", "bulk", "logwin"]) {
  const d = $(id);
  const fora = (ev) => { const r = d.getBoundingClientRect(); return ev.target === d && (ev.clientX < r.left || ev.clientX > r.right || ev.clientY < r.top || ev.clientY > r.bottom); };
  let apertou = false;
  d.addEventListener("mousedown", (ev) => { apertou = fora(ev); });
  d.addEventListener("click", (ev) => { if (apertou && fora(ev)) d.close(); apertou = false; });
}
// In the customization sheet, a click in the empty part of a text field, after its text, puts the caret at the end of the text, wherever
// across the field's height it landed (the top and bottom edges used to send it to the start or to the end, depending on where). A click on
// the text itself puts the caret there, as usual, and a selection (a drag, a double click) is left alone.
let medidor = null;
function fimDoTexto(i) {          // the x, on the page, where the text of a field ends
  const c = getComputedStyle(i);
  medidor = medidor || document.createElement("canvas").getContext("2d");
  medidor.font = c.font || `${c.fontSize} ${c.fontFamily}`;
  const r = i.getBoundingClientRect();
  return r.left + (parseFloat(c.borderLeftWidth) || 0) + (parseFloat(c.paddingLeft) || 0) - (i.scrollLeft || 0) + medidor.measureText(i.value).width;
}
$("custom").addEventListener("mouseup", (ev) => {
  const i = ev.target;
  if (!i || i.tagName !== "INPUT" || !["text", "search", "password"].includes(i.type) || i.selectionStart !== i.selectionEnd) return;
  if (ev.clientX > fimDoTexto(i)) i.setSelectionRange(i.value.length, i.value.length);
});
$("lb-close").addEventListener("click", () => $("lightbox").close());
$("lb-prev").addEventListener("click", () => lightboxGo(-1));
$("lb-next").addEventListener("click", () => lightboxGo(1));
$("lightbox").addEventListener("click", (ev) => { if (ev.target === $("lightbox")) $("lightbox").close(); });   // the empty space around the image
$("lightbox").addEventListener("keydown", (ev) => {
  if (ev.key === "ArrowLeft") { ev.preventDefault(); lightboxGo(-1); }
  else if (ev.key === "ArrowRight") { ev.preventDefault(); lightboxGo(1); }
});
$("i-bg").addEventListener("click", () => $("install").close());
$("recheck").addEventListener("click", () => loadUpdates(true));
renderChrome();
load();
setInterval(pollStats, 10000);

// The host in one line, at the top: load over the CPUs, memory used, hottest sensor, uptime.
// A few file reads on the server; a field the host does not report is simply left out.
const duracao = (seg) => (seg >= 86400 ? `${Math.floor(seg / 86400)} d` : seg >= 3600 ? `${Math.floor(seg / 3600)} h` : `${Math.max(1, Math.floor(seg / 60))} min`);
function hostLine(h) {
  const gb = (b) => (b / 2 ** 30).toFixed(1);
  const up = h.uptime === null ? null : duracao(h.uptime);
  const partes = [
    h.load === null ? null : `${t("hostCpu")} ${Math.round((h.load / h.cpus) * 100)}%`,
    h.mem ? `${t("hostMem")} ${gb(h.mem.used)}/${gb(h.mem.total)} GB` : null,
    h.temp === null ? null : `${h.temp} °C`,
    up ? `${t("hostUp")} ${up}` : null,
  ].filter(Boolean);
  return partes.join(" · ");
}

// -- service widgets -------------------------------------------------------------------------
// Numbers from inside an app (photos in Immich, blocked queries in AdGuard...), read by the server with a
// key typed here and kept there. The tile shows the first two; the panel shows them all.
const compacto = (n) => (n === null || n === undefined ? "—" : Math.abs(n) >= 1e6 ? `${(n / 1e6).toFixed(1)}M` : Math.abs(n) >= 1e4 ? `${Math.round(n / 1e3)}k`
  : Math.abs(n) >= 1e3 ? `${(n / 1e3).toFixed(1)}k` : String(n));
const valorSvc = (x) => (x.kind === "bytes" ? bytes(x.value || 0) : x.kind === "ms" ? `${x.value} ms` : x.kind === "pct" ? `${x.value}%` : compacto(x.value));

function svcLine(a) {
  const ws = (S.svc || {})[a.id] || [];
  const com = ws.find((w) => w.fields && w.fields.length);
  const erro = ws.find((w) => w.error);
  if (!com) return erro ? h("p", { class: "svc-line muted", title: erro.error }, icone("alert")) : null;
  return h("p", { class: "svc-line" }, ...com.fields.slice(0, 2).flatMap((x, i) => [i ? " · " : null,
    h("span", { class: x.level ? `lv-${x.level}` : null }, h("strong", {}, valorSvc(x)), ` ${t("svcField")[x.key] || x.key}`)]).filter(Boolean));
}

function renderSvc(a) {
  const ws = (S.svc || {})[a.id] || [];
  $("p-svc").hidden = !a.installed || !ws.length;
  fill($("p-svc"), ws.length ? h("h3", {}, t("svcTitle")) : null, ...ws.map((w) => h("div", { class: "svc-block" },
    h("div", { class: "svc-head" }, h("strong", {}, t("svcNames")[w.type] || w.type),
      h("button", { type: "button", class: "ghost", onclick: () => svcForm(a, w) }, t("svcSetup"))),
    w.fields ? h("div", { class: "svc-stats" }, ...w.fields.map((x) => h("div", { class: `svc-stat${x.level ? ` lv-${x.level}` : ""}` },
      h("span", { class: "svc-val" }, valorSvc(x)), h("span", { class: "svc-lbl" }, t("svcField")[x.key] || x.key))))
      : w.error ? h("p", { class: "note" }, w.error)
      : h("p", { class: "muted" }, w.url ? t("svcConnect") : t("svcNoUrl")))));
}

function svcForm(a, w) {
  const rotulo = { key: t("svcKey"), user: t("svcUser"), password: t("svcPassword"), slug: t("svcSlug") };
  const campos = w.auth.map((k) => [k, h("input", { type: k === "key" || k === "password" ? "password" : "text", autocomplete: "off",
    placeholder: w.configured && (k === "key" || k === "password") ? t("svcKeyKept") : "", "aria-label": rotulo[k] })]);
  const url = h("input", { type: "text", autocomplete: "off", placeholder: "https://…", "aria-label": t("svcUrl") });
  const aviso = h("p", { class: "muted" });
  const enviar = async (valores) => {
    try { S.svc = (await api("/api/svc/config", { app: a.id, slot: w.slot, values: valores })).apps; renderSvc(a); renderGrid(); $("p-section").hidden = true; }
    catch (e) { aviso.textContent = String(e.message); }
  };
  section(h("h3", {}, `${t("svcSetup")} · ${t("svcNames")[w.type] || w.type}`),
    h("p", { class: "help" }, t("svcHelp")[w.type] || ""),
    ...campos.map(([k, el]) => h("label", { class: "field" }, rotulo[k], el)),
    h("label", { class: "field" }, t("svcUrl"), url),
    h("p", { class: "help" }, t("svcSecure")),
    h("div", { class: "row" },
      h("button", { type: "button", onclick: () => enviar({ ...Object.fromEntries(campos.map(([k, el]) => [k, el.value])), ...(url.value.trim() ? { url: url.value } : {}) }) }, t("svcSave")),
      w.configured ? h("button", { type: "button", class: "danger", onclick: () => enviar({ clear: true }) }, t("svcForget")) : null),
    aviso);
}

async function pollSvc() {
  if (document.hidden || !S.apps.some((a) => a.installed)) return;
  try {
    S.svc = (await api("/api/svc")).apps;
    if (S.view === "apps") renderGrid();
    const a = S.current && current();
    if (a && $("panel").open) renderSvc(a);
  } catch (e) { /* next turn */ }
}

// -- network: Tailscale, Headscale or none ---------------------------------------------------
// The tailnet is part of the project: one choice here, and `qh --network` does the rest (the host's client,
// the Headscale server, tsdproxy). What needs root on the host is only shown, as commands to copy.
// Step 1 of "How the apps are reached": which tailnet the host is on (none, Tailscale or Headscale), with what it needs and where it stands.
// Returns its parts: the pills, the detail, the state, whether the person changed anything, and the call that applies it (appending to `pre`).
async function networkSection(aoMudar) {
  let n;
  try { n = await api("/api/network"); } catch (e) { return null; }
  let modo = n.mode;
  const aviso = h("p", { class: "muted" });
  const nome = h("input", { type: "text", value: n.tailnet || "", placeholder: "casa", autocomplete: "off", "aria-label": t("netTailnet") });
  const url = h("input", { type: "text", value: n.server_url || "", placeholder: "http://192.168.1.10:8093", autocomplete: "off", "aria-label": t("netServer") });
  const detalhe = h("div", { class: "net-detail" });
  const estado = (ok, txt) => h("li", {}, h("span", { class: `dot ${ok === true ? "ok" : ok === false ? "off" : "warn"}` }), txt);
  const ts = n.tailscale, hs = n.headscale, tsd = n.tsdproxy;
  const lista = h("ul", { class: "net-state" },
    estado(ts.installed && ts.active && ts.backend === "Running", `${t("netTs")}: ${!ts.installed ? t("netNotInstalled") : !ts.active ? t("netNotRunning") : [ts.backend, ts.ip, ts.domain].filter(Boolean).join(" · ")}`),
    estado(hs.active, `${t("netHs")}: ${hs.active ? t("netRunning") : hs.installed ? t("netInstalledOnly") : t("netNotInstalled")}`),
    estado(tsd.active, `${t("netTsd")}: ${tsd.active ? t("netRunning") : tsd.installed ? t("netInstalledOnly") : t("netNotInstalled")}${tsd.authkey || !tsd.installed ? "" : ` · ${t("netNoKey")}`}`));
  // On Tailscale the name is the one the account's tailnet already has (read from the host's client): nothing to type, so the field is locked.
  // Headscale is the opposite: the name is the person's choice.
  const detectado = ((ts.domain || "").replace(/\.ts\.net$/, ""));
  const pastasComuns = () => {
    const caixa = h("div", {}), pre = h("pre", { class: "log", hidden: true });
    const carregar = async () => {
      let lista = [];
      try { lista = (await api("/api/vars")).vars; } catch (e) { return; }
      caixa.replaceChildren(...(lista.length ? lista.map((v) => {
        const campo = h("input", { type: "text", value: v.value || "", spellcheck: "false" });
        const copiar = h("input", { type: "checkbox" });
        const ir = h("button", { type: "button", onclick: async () => {
          ir.disabled = true; pre.hidden = false; pre.textContent = "";
          try {
            const { job } = await api("/api/vars", { name: v.name, value: campo.value.trim(), copy: copiar.checked });
            let next = 0, st;
            do {
              await new Promise((r) => setTimeout(r, 900));
              st = await api(`/api/job/${job}?from=${next}`);
              next = st.next;
              if (st.output) pre.textContent += st.output;
            } while (st.rc === null);
            if (st.rc !== 0) pre.textContent += `\n${t("failed")} (${st.rc}).\n`; else carregar();
          } catch (e) { pre.textContent += e.status === 409 ? t("busy") : String(e.message); }
          ir.disabled = false;
        } }, t("varsApply"));
        return h("div", { class: "field" }, h("strong", {}, v.name), h("small", { class: "muted" }, ` — ${t("varsUsed")}: ${v.apps.join(", ")}`),
          h("div", { class: "row" }, campo, h("label", {}, copiar, ` ${t("varsCopy")}`), ir));
      }) : [h("p", { class: "muted" }, t("varsNone"))]));
    };
    carregar();
    return h("div", { class: "note" }, h("strong", {}, t("varsTitle")), h("p", { class: "muted" }, t("varsDesc")), caixa, pre);
  };
  const arrLigar = () => {
    const pre = h("pre", { class: "log", hidden: true });
    const usuario = h("input", { type: "text", autocomplete: "off", placeholder: t("arrLinkUser") });
    const senha = h("input", { type: "password", autocomplete: "new-password", placeholder: t("arrLinkPass") });
    const ir = h("button", { type: "button", onclick: async () => {
      ir.disabled = true; pre.hidden = false; pre.textContent = "";
      try {
        const { job } = await api("/api/arr-link", { user: usuario.value.trim(), password: senha.value });
        senha.value = "";
        let next = 0, st;
        do {
          await new Promise((r) => setTimeout(r, 900));
          st = await api(`/api/job/${job}?from=${next}`);
          next = st.next;
          if (st.output) pre.textContent += st.output;
        } while (st.rc === null);
        if (st.rc !== 0) pre.textContent += `\n${t("failed")} (${st.rc}).\n`;
      } catch (e) { pre.textContent += e.status === 409 ? t("busy") : String(e.message); }
      ir.disabled = false;
    } }, t("arrLinkRun"));
    return h("div", { class: "note" }, h("strong", {}, t("arrLink")), h("p", { class: "muted" }, t("arrLinkDesc")),
      h("div", { class: "row" }, usuario, senha, ir), pre);
  };
  const desenha = () => {
    const travado = modo === "tailscale" && !!detectado;
    nome.readOnly = travado; nome.classList.toggle("locked", travado);
    if (travado) nome.value = detectado;
    // The one-time sudo (`tailscale set --operator`) is only for the panel to sign the host in or change its network. A host already up on
    // the network it is chosen for needs nothing: reading its state works for any user.
    const jaNoar = modo === n.mode && ts.installed && ts.active && ts.backend === "Running";
    const faltaHost = modo !== "local" && !jaNoar && (!ts.installed || !ts.active || !ts.operator);
    const cmds = !ts.installed ? n.commands.install : !ts.active ? n.commands.service : n.commands.operator;
    fill(detalhe, h("p", { class: "muted" }, t("netDesc")[modo]),
      modo === "headscale" ? h("label", { class: "field" }, `${t("netServer")}`, url, h("small", { class: "muted" }, t("netServerHint"))) : null,
      modo !== "local" ? h("label", { class: "field" }, t("netTailnet"), nome, h("small", { class: "muted" }, t("netTailnetHint"))) : null,
      faltaHost ? h("div", { class: "note" }, h("strong", {}, t("netNeed")), h("pre", {}, cmds.join("\n")),
        !ts.installed ? h("div", { class: "row" }, h("button", { type: "button", onclick: () => {
          S.termPreload = n.commands.install[0].split("   #")[0]; S.logTab = "console"; S.logMounted = null; setView("logs"); } }, t("netInstallTs")),
          h("small", { class: "muted" }, t("netInstallTsHint"))) : null) : null,
      arrLigar(), pastasComuns());
  };
  const botoes = ["local", "tailscale", "headscale"].map((m) => {
    const b = h("button", { type: "button", "aria-pressed": String(modo === m), onclick: () => {
      modo = m; for (const x of botoes) x.setAttribute("aria-pressed", String(x === b)); desenha(); if (aoMudar) aoMudar(modo); } }, t("netModes")[m]);
    return b;
  });
  const mudou = () => modo !== n.mode || (modo !== "local" && (nome.value.trim() !== (n.tailnet || "") || (modo === "headscale" && url.value.trim() !== (n.server_url || ""))));
  const aplicar = async (pre) => {
    if (modo !== "local") pre.textContent += `${t("netNowTs")}\n`;
    try {
      const { job } = await api("/api/network", { mode: modo, tailnet: nome.value.trim(), server_url: url.value.trim() });
      let next = 0, st;
      do {
        await new Promise((r) => setTimeout(r, 900));
        st = await api(`/api/job/${job}?from=${next}`);
        next = st.next;
        if (st.output) pre.textContent += st.output;
      } while (st.rc === null);
      pre.textContent += `\n${st.rc === 0 ? t("netDone") : `${t("failed")} (${st.rc}).`}\n`;
      return st.rc === 0;
    } catch (e) { pre.textContent += e.status === 409 ? t("busy") : String(e.message); return false; }
  };
  desenha();
  return { modo: () => modo, mudou, aplicar,
    el: h("div", {}, h("div", { class: "seg", role: "group", "aria-label": t("netTitle") }, ...botoes), detalhe, h("p", { class: "lead-sm" }, t("netState")), lista, aviso) };
}

// -- appearance -----------------------------------------------------------------------------
// Theme, accent, card style, density and a background image: kept on the server (/api/ui), applied as
// data attributes on <html> and CSS variables, so the stylesheet does all the drawing.
const ACCENT_SWATCH = { blue: "#2b59ff", orange: "#c2410c", green: "#15803d", teal: "#0f766e", purple: "#7e22ce", pink: "#be185d", red: "#b91c1c", slate: "#334155" };

const ACCENT_SWATCH_DARK = { blue: "#7b9bff", orange: "#fb923c", green: "#4ade80", teal: "#2dd4bf", purple: "#c084fc", pink: "#f472b6", red: "#f87171", slate: "#cbd5e1" };
// The swatches show the colour the accent really takes in the theme in use (lighter on the dark ones).
function repaintSwatches() {
  const tema = document.documentElement.getAttribute("data-theme");
  const escuro = tema === "dark" || tema === "petroleo" || (tema === "system" && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches);
  for (const b of document.querySelectorAll(".swatch[data-k]")) b.style.background = (escuro ? ACCENT_SWATCH_DARK : ACCENT_SWATCH)[b.getAttribute("data-k")];
}

function applyUi(u) {
  S.ui = u;
  const raiz = document.documentElement;
  raiz.setAttribute("data-theme", u.theme);
  raiz.setAttribute("data-accent", u.accent);
  if (document.querySelectorAll) repaintSwatches();
  raiz.setAttribute("data-card", u.card);
  raiz.setAttribute("data-density", u.density);
  raiz.setAttribute("data-isize", u.icon_size || "medium");
  raiz.setAttribute("data-depth", u.depth || "flat");
  document.body.classList.toggle("has-bg", !!u.background);
  const st = document.body.style;
  if (st.setProperty) {
    if (u.background) st.setProperty("--bg-img", `url("/ui/background?v=${u.bg_version}")`);
    st.setProperty("--bg-blur", `${u.bg_blur}px`);
    st.setProperty("--bg-dim", String(u.bg_dim / 100));
  }
}

async function loadUi() {
  try { applyUi(await api("/api/ui")); } catch (e) { /* the defaults in the stylesheet */ }
}

async function saveUi(mudanca, aviso) {
  applyUi({ ...S.ui, ...mudanca });                   // at once: what you pick is what you see
  try { applyUi(await api("/api/ui", mudanca)); if (aviso) aviso.textContent = t("apSaved"); }
  catch (e) { if (aviso) aviso.textContent = String(e.message); }
}

async function appearanceSection() {
  if (!S.ui) await loadUi();
  if (!S.ui) return null;
  const u = S.ui, aviso = h("p", { class: "muted" });
  const segmento = (chave, rotulos) => {
    const botoesSeg = Object.keys(rotulos).map((v) => {
      const b = h("button", { type: "button", "aria-pressed": String(u[chave] === v),
        onclick: async () => { for (const x of botoesSeg) x.setAttribute("aria-pressed", String(x === b)); await saveUi({ [chave]: v }, aviso); } }, rotulos[v]);
      return b;
    });
    return h("div", { class: "seg", role: "group" }, ...botoesSeg);
  };
  const cores = Object.keys(ACCENT_SWATCH).map((k) => {
    const b = h("button", { type: "button", class: "swatch", title: t("apAccents")[k], "aria-label": t("apAccents")[k], "aria-pressed": String(u.accent === k),
      onclick: async () => { for (const x of cores) x.setAttribute("aria-pressed", String(x === b)); await saveUi({ accent: k }, aviso); } });
    b.setAttribute("data-k", k); b.style.background = ACCENT_SWATCH[k];
    return b;
  });
  setTimeout(repaintSwatches, 0);
  const arquivo = h("input", { type: "file", accept: "image/png,image/jpeg,image/webp", "aria-label": t("apBgPick") });
  arquivo.addEventListener("change", async () => {
    const f = arquivo.files && arquivo.files[0];
    if (!f) return;
    try {
      const r = await fetch("/api/ui/background", { method: "POST", body: f, headers: { "X-QH-Store": "1", "Content-Type": "application/octet-stream" } });
      const d = await r.json();
      if (!r.ok) throw new Error(d.error);
      applyUi(d); aviso.textContent = t("apSaved"); renderSettings();
    } catch (e) { aviso.textContent = String(e.message); }
  });
  const deslize = (chave, max) => {
    const el = h("input", { type: "range", min: 0, max, step: 1, value: u[chave] });
    el.value = String(u[chave]);
    el.addEventListener("input", () => applyUi({ ...S.ui, [chave]: Number(el.value) }));
    el.addEventListener("change", () => saveUi({ [chave]: Number(el.value) }, aviso));
    return el;
  };
  return h("section", {}, h("h3", {}, t("appearance")),
    h("div", { class: "ap-grid" },
      h("label", {}, t("apTheme"), segmento("theme", t("apThemes"))),
      h("label", {}, t("apCard"), segmento("card", t("apCards"))),
      h("label", {}, t("apDensity"), segmento("density", t("apDensities"))),
      h("label", {}, t("apIconSize"), segmento("icon_size", t("apIconSizes"))),
      h("label", {}, t("apDepth"), segmento("depth", t("apDepths")))),
    h("p", { class: "lead-sm" }, t("apAccent")), h("div", { class: "swatches" }, ...cores),
    h("p", { class: "lead-sm" }, t("apBg")),
    h("div", { class: "row" }, arquivo,
      u.background ? h("button", { type: "button", class: "ghost", onclick: async () => {
        const r = await fetch("/api/ui/background", { method: "POST", body: "", headers: { "X-QH-Store": "1" } });
        applyUi(await r.json()); renderSettings(); } }, t("apBgRemove")) : null),
    h("p", { class: "help" }, t("apBgHint")),
    u.background ? h("div", { class: "ap-grid" }, h("label", {}, t("apBgBlur"), deslize("bg_blur", 20)), h("label", {}, t("apBgDim"), deslize("bg_dim", 80))) : null,
    aviso);
}

// -- Files: a file manager for the folders of the apps --------------------------------------------
// The path is "app/volume/sub/dir" (or "@NAME" for a folder of the person's own). The server lists, previews, streams
// downloads and uploads, and makes the changes; it refuses anything outside those folders and any link. Selection,
// copy/cut/paste, rename, new folder and delete (asked twice) happen here; a drop of files uploads them.
S.fsel = new Set();
S.fclip = null;          // {mode: "copy"|"move", paths: [...]}
const fsJoin = (a, b) => (a ? `${a}/${b}` : b);
const fsPost = (body) => api("/api/files/op", body);

S.fview = localStorage.getItem("qh-fview") === "grid" ? "grid" : "list";

async function openFiles(path = "") {
  if (S.view !== "files") setView("files");
  S.fsel = new Set();
  try { S.floc = (await api("/api/files?path=")).entries; } catch (e) { S.floc = []; }     // the places on the left
  await renderFiles(path);
}

// The icon of an entry: an app's own logo at the top, a folder, or a file by what it is.
function fsIcon(e, noTopo) {
  if (noTopo) {
    const a = S.apps.find((x) => x.id === e.name);
    if (a && a.icon) return iconPlate(a, "sm");
  }
  const tipo = e.type === "dir" ? "dir" : e.type === "link" ? "link" : FS_IMAGES.test(e.name) ? "img" : FS_TEXT.test(e.name) ? "txt" : "file";
  return h("span", { class: `fi ${tipo}`, "aria-hidden": "true" });
}

function fsSide(partes) {
  const atual = partes[0] || "";
  const nomeApp = fsName;
  fill($("f-side"), h("h4", {}, t("fPlaces")),
    h("button", { type: "button", "aria-current": String(!atual), onclick: () => openFiles("") }, h("span", { class: "fi dir", "aria-hidden": "true" }), t("filesRoot")),
    ...(S.floc || []).map((e) => h("button", { type: "button", "aria-current": String(atual === e.name), onclick: () => openFiles(e.name) },
      fsIcon(e, true), nomeApp(e.name))));
}

// Writable below the volume level: "app/volume/..." or "@NAME/...", not in the list of apps or of one app's volumes.
const FS_RO = ["@systemd", "@env"];                      // the units and the .env files: to look at, not to change
const fsCanWrite = (partes) => !FS_RO.includes(partes[0]) && (partes.length >= 2 || (partes.length === 1 && partes[0].startsWith("@")));
const fsName = (id) => (id === "@systemd" ? t("filesUnits") : id === "@env" ? t("filesEnv") : (S.apps.find((a) => a.id === id) || {}).name || id);

async function renderFiles(path, msg = "") {
  S.fpath = path;
  $("f-view").hidden = true;
  const partes = path.split("/").filter(Boolean);
  const nomeApp = fsName;
  fill($("f-crumb"), h("button", { type: "button", onclick: () => openFiles("") }, t("filesRoot")),
    ...partes.flatMap((p, i) => [h("span", { class: "sep" }, "/"),
      h("button", { type: "button", onclick: () => openFiles(partes.slice(0, i + 1).join("/")) }, i === 0 && (!p.startsWith("@") || FS_RO.includes(p)) ? nomeApp(p) : p)]));
  let r;
  try { r = await api(`/api/files?path=${encodeURIComponent(path)}`); }
  catch (e) { fill($("f-body"), h("p", { class: "bad" }, e.status === 403 ? t("filesDenied") : String(e.message))); fill($("f-bar")); return; }
  S.flimits = r.limits || null;
  const gravavel = fsCanWrite(partes);
  const quais = r.entries.filter((e) => S.fsel.has(e.name));
  const nSel = quais.length;
  const caminhoDe = (e) => fsJoin(path, e.name);
  const refresca = (m = "") => renderFiles(path, m);
  const erro = (e) => refresca(e.status === 409 && /running/.test(e.message) ? t("fLocked") : e.status === 409 ? t("fExists")
    : e.status === 413 ? t("fTooBig")(bytes(((S.flimits || {}).upload_max) || 0)) : e.status === 507 ? t("fNoSpace") : String(e.message));

  // The bar: what can be done here and with the selection.
  const barra = [];
  const campo = (rotulo, inicial, feito) => {            // an inline question that replaces the bar
    const entrada = h("input", { type: "text", value: inicial, "aria-label": rotulo, autocomplete: "off" });
    const ok = async () => { const v = entrada.value.trim(); if (v) { try { await feito(v); } catch (e) { return erro(e); } } refresca(); };
    entrada.addEventListener("keydown", (ev) => { if (ev.key === "Enter") { ev.preventDefault(); ok(); } else if (ev.key === "Escape") refresca(); });
    fill($("f-bar"), h("label", {}, `${rotulo} `, entrada), h("button", { type: "button", onclick: ok }, t("fOk")),
      h("button", { type: "button", class: "ghost", onclick: () => refresca() }, t("fCancel")));
    return entrada;
  };
  if (gravavel) {
    const escolher = h("input", { type: "file", multiple: true, hidden: true, id: "f-pick" });
    escolher.addEventListener("change", () => uploadFiles([...(escolher.files || [])]));
    barra.push(escolher, h("button", { type: "button", onclick: () => escolher.click() }, t("fUpload")),
      h("button", { type: "button", class: "ghost", onclick: () => campo(t("fName"), "", (v) => fsPost({ op: "mkdir", path, name: v })) }, t("fNewFolder")));
    if (S.fclip)
      barra.push(h("button", { type: "button", class: "ghost", onclick: async () => {
        try { for (const p of S.fclip.paths) await fsPost({ op: S.fclip.mode, path: p, to: path }); if (S.fclip.mode === "move") S.fclip = null; }
        catch (e) { return erro(e); }
        refresca();
      } }, `${t("fPaste")} (${S.fclip.paths.length})`));
  }
  if (nSel) {
    barra.push(h("span", { class: "muted" }, t("fSel")(nSel)),
      h("a", { class: "btn ghost", download: "", href: `/api/files/zip?path=${encodeURIComponent(path)}&${quais.map((e) => `name=${encodeURIComponent(e.name)}`).join("&")}` }, t("fZip")));
    if (gravavel) {
      barra.push(h("button", { type: "button", class: "ghost", onclick: () => { S.fclip = { mode: "copy", paths: quais.map(caminhoDe) }; refresca(); } }, t("fCopy")),
        h("button", { type: "button", class: "ghost", onclick: () => { S.fclip = { mode: "move", paths: quais.map(caminhoDe) }; refresca(); } }, t("fCut")));
      if (nSel === 1) barra.push(h("button", { type: "button", class: "ghost", onclick: () => campo(t("fName"), quais[0].name, (v) => fsPost({ op: "rename", path: caminhoDe(quais[0]), name: v })) }, t("fRename")));
      let pediu = false;
      const apagar = h("button", { type: "button", class: "danger", onclick: () => {
        if (!pediu) { pediu = true; apagar.textContent = t("fSure")(nSel); return; }
        (async () => { try { for (const e of quais) await fsPost({ op: "delete", path: caminhoDe(e) }); } catch (e) { return erro(e); } S.fsel = new Set(); refresca(); })();
      } }, t("fDelete"));
      barra.push(apagar);
    }
  }
  if (r.running && gravavel) barra.push(h("span", { class: "note", title: t("fRunning") }, t("fRunning")));
  if (partes.length) {
    const busca = h("input", { type: "search", class: "fsearch", placeholder: t("fSearch"), "aria-label": t("fSearch"), autocomplete: "off" });
    busca.addEventListener("keydown", (ev) => { if (ev.key === "Enter") { ev.preventDefault(); const v = busca.value.trim(); if (v) searchFiles(path, v); } });
    barra.push(busca);
  }
  if (S.fclip && !gravavel) barra.push(h("span", { class: "muted" }, t("fClip")(S.fclip.paths.length, S.fclip.mode)));
  barra.push(h("button", { type: "button", class: "ghost push", onclick: () => { S.fview = S.fview === "grid" ? "list" : "grid"; localStorage.setItem("qh-fview", S.fview); refresca(); } },
    S.fview === "grid" ? t("fList") : t("fGrid")),
    h("button", { type: "button", class: "ghost", onclick: () => refresca() }, t("fRefresh")));
  fill($("f-bar"), ...barra);

  const todos = h("input", { type: "checkbox", "aria-label": t("fSelectAll"), checked: r.entries.length > 0 && nSel === r.entries.length });
  todos.addEventListener("change", () => { S.fsel = todos.checked ? new Set(r.entries.map((e) => e.name)) : new Set(); refresca(); });
  const topo = !partes.length;
  const caixa = (e) => {
    const c = h("input", { type: "checkbox", "aria-label": e.name, checked: S.fsel.has(e.name) });
    c.addEventListener("change", () => { c.checked ? S.fsel.add(e.name) : S.fsel.delete(e.name); refresca(); });
    return c;
  };
  // Drag: what is picked (the selection if the dragged item is in it) goes into a folder of this list by a move.
  const arraste = (el, e) => {
    if (!gravavel) return el;
    el.draggable = true;
    el.addEventListener("dragstart", (ev) => {
      const nomes = S.fsel.has(e.name) ? quais.map((x) => x.name) : [e.name];
      ev.dataTransfer.setData("application/x-qh-files", JSON.stringify(nomes.map((n) => fsJoin(path, n))));
      ev.dataTransfer.effectAllowed = "move";
    });
    return el;
  };
  const solta = (el, destino) => {
    if (!gravavel) return el;
    const nosso = (ev) => [...((ev.dataTransfer || {}).types || [])].includes("application/x-qh-files");
    el.addEventListener("dragover", (ev) => { if (nosso(ev)) { ev.preventDefault(); ev.stopPropagation(); el.classList.add("dropt"); } });
    el.addEventListener("dragleave", () => el.classList.remove("dropt"));
    el.addEventListener("drop", async (ev) => {
      if (!nosso(ev)) return;
      ev.preventDefault(); ev.stopPropagation(); el.classList.remove("dropt");
      const caminhos = JSON.parse(ev.dataTransfer.getData("application/x-qh-files") || "[]")
        .filter((p) => p !== destino && !destino.startsWith(p + "/") && p.split("/").slice(0, -1).join("/") !== destino);
      if (!caminhos.length) return;
      try { for (const p of caminhos) await fsPost({ op: "move", path: p, to: destino }); } catch (er) { return erro(er); }
      S.fsel = new Set();
      refresca(t("fMoved")(caminhos.length, destino.split("/").pop()));
    });
    return el;
  };
  const alvo = (el, e) => (e.type === "dir" ? solta(arraste(el, e), caminhoDe(e)) : arraste(el, e));
  const nome = (e) => (topo && (!e.name.startsWith("@") || FS_RO.includes(e.name)) ? nomeApp(e.name) : e.name);
  const abrir = (e) => e.type === "dir"
    ? h("button", { type: "button", class: "fname dir", onclick: () => openFiles(fsJoin(path, e.name)) }, fsIcon(e, topo), h("span", { class: "nm" }, nome(e)))
    : e.type === "link"
      ? h("button", { type: "button", class: "fname", disabled: true, title: t("filesLink") }, fsIcon(e), h("span", { class: "nm" }, e.name))
      : h("button", { type: "button", class: "fname", onclick: () => showFile(fsJoin(path, e.name), e, gravavel) }, fsIcon(e), h("span", { class: "nm" }, e.name));
  const dataDe = (e) => (e.mtime ? new Date(e.mtime * 1000).toLocaleDateString(S.lang === "pt" ? "pt-BR" : "en-GB") : "");
  const lista = S.fview === "grid"
    ? h("div", { class: "fgrid" }, ...r.entries.map((e) => alvo(h("div", { class: `fcard${S.fsel.has(e.name) ? " sel" : ""}` },
        gravavel ? h("span", { class: "chk" }, caixa(e)) : null, abrir(e)), e)))
    : h("table", { class: "hist" },
        h("tr", {}, gravavel ? h("th", { class: "chk" }, todos) : null, h("th", {}, t("fColName")), h("th", { class: "num" }, t("fColSize")), h("th", { class: "num" }, t("fColDate"))),
        ...r.entries.map((e) => alvo(h("tr", {}, gravavel ? h("td", { class: "chk" }, caixa(e)) : null, h("td", {}, abrir(e)),
          h("td", { class: "num" }, e.size === null || e.size === undefined ? "" : bytes(e.size)), h("td", { class: "num" }, dataDe(e))), e)));
  fsSide(partes);
  fill($("f-body"),
    h("p", { class: "muted" }, gravavel ? t("filesNote") : FS_RO.includes(partes[0]) ? t("filesRO") : t("fReadHere")),
    msg ? h("p", { class: "note" }, msg) : null,
    r.entries.length ? lista : h("p", { class: "muted" }, partes.length ? t("filesEmpty") : t("filesNone")),
    r.truncated ? h("p", { class: "note" }, t("filesMore")) : null);
}

// A search by name under the folder on screen (at an app's level, across its volumes); a result opens its folder or its file.
async function searchFiles(path, q) {
  let r;
  try { r = await api(`/api/files/search?path=${encodeURIComponent(path)}&q=${encodeURIComponent(q)}`); }
  catch (e) { return renderFiles(path, String(e.message)); }
  fill($("f-bar"), h("button", { type: "button", class: "ghost", onclick: () => renderFiles(path) }, t("filesBack")), h("span", { class: "muted" }, t("fSearchIn")(q)));
  const dataDe = (e) => (e.mtime ? new Date(e.mtime * 1000).toLocaleDateString(S.lang === "pt" ? "pt-BR" : "en-GB") : "");
  const linha = (e) => {
    const cheio = fsJoin(path, e.path);
    const abre = e.type === "dir" ? () => openFiles(cheio) : () => showFile(cheio, e, fsCanWrite(cheio.split("/").filter(Boolean)));
    const botao = e.type === "link"
      ? h("button", { type: "button", class: "fname", disabled: true, title: t("filesLink") }, fsIcon(e), h("span", { class: "nm" }, e.name))
      : h("button", { type: "button", class: `fname${e.type === "dir" ? " dir" : ""}`, onclick: abre }, fsIcon(e), h("span", { class: "nm" }, e.name), h("small", { class: "muted" }, ` ${e.path}`));
    return h("tr", {}, h("td", {}, botao), h("td", { class: "num" }, e.size === null || e.size === undefined ? "" : bytes(e.size)), h("td", { class: "num" }, dataDe(e)));
  };
  fill($("f-body"), r.truncated ? h("p", { class: "note" }, t("fSearchMore")) : null,
    r.entries.length ? h("table", { class: "hist" }, h("tr", {}, h("th", {}, t("fColName")), h("th", { class: "num" }, t("fColSize")), h("th", { class: "num" }, t("fColDate"))), ...r.entries.map(linha))
      : h("p", { class: "muted" }, t("fSearchNone")));
}

// Files sent one after the other into the folder on screen; a name already there is kept, the new one gets (1).
async function uploadFiles(arquivos, path = S.fpath) {
  const partes = (path || "").split("/").filter(Boolean);
  if (!arquivos.length || !fsCanWrite(partes)) return;
  let feitos = 0;
  for (const [i, f] of arquivos.entries()) {
    $("f-state").textContent = t("fSending")(i + 1, arquivos.length, f.name);
    const lim = S.flimits;
    if (lim && f.size > lim.upload_max) { $("f-state").textContent = ""; return renderFiles(path, `${f.name}: ${t("fTooBig")(bytes(lim.upload_max))}`); }
    if (lim && lim.free !== null && lim.free !== undefined && f.size > lim.free) { $("f-state").textContent = ""; return renderFiles(path, `${f.name}: ${t("fNoSpace")}`); }
    try {
      const r = await fetch(`/api/files/upload?path=${encodeURIComponent(path)}&name=${encodeURIComponent(f.name)}`,
        { method: "POST", headers: { "X-QH-Store": "1" }, body: f });
      if (!r.ok) {
        const msg = ((await r.json().catch(() => ({}))).error) || r.status;
        throw new Error(r.status === 413 ? t("fTooBig")(bytes((lim || {}).upload_max || 0)) : r.status === 507 ? t("fNoSpace") : msg);
      }
      feitos += 1;
    } catch (e) { $("f-state").textContent = `${f.name}: ${e.message}`; return renderFiles(path, `${f.name}: ${e.message}`); }
  }
  $("f-state").textContent = "";
  await renderFiles(path, t("fSent")(feitos));
}

const FS_IMAGES = /\.(png|jpe?g|gif|webp|bmp)$/i;
const FS_TEXT = /\.(txt|md|json|ya?ml|toml|ini|conf|cfg|env|log|csv|xml|html?|css|js|py|sh|sql|container|network|service)$/i;
async function showFile(path, e, gravavel) {
  const pasta = path.split("/").slice(0, -1).join("/");
  const url = `/api/files/download?path=${encodeURIComponent(path)}`;
  const baixar = h("a", { class: "btn", href: url, download: e.name }, t("filesDownload"));
  const voltar = h("button", { type: "button", class: "ghost", onclick: () => renderFiles(pasta) }, t("filesBack"));
  fill($("f-bar"));
  fsSide(path.split("/").filter(Boolean));
  const corpo = [h("h3", {}, e.name), h("div", { id: "f-actions" }, baixar, voltar), h("p", { class: "muted" }, bytes(e.size || 0))];
  fill($("f-body"), ...corpo);
  const pre = $("f-view");
  if (FS_IMAGES.test(e.name)) {
    pre.hidden = true;
    $("f-body").append(h("img", { class: "fimg", src: `${url}&inline=1`, alt: e.name }));
    return;
  }
  pre.hidden = false;
  pre.textContent = "";
  try {
    const v = await api(`/api/files/preview?path=${encodeURIComponent(path)}`);
    pre.textContent = v.text;
    if (v.truncated) $("f-body").append(h("p", { class: "note" }, t("filesCut")(bytes(v.text.length))));
    else if (gravavel) {                                      // a whole text file can be edited here and saved over itself
      const area = h("textarea", { id: "f-edit", rows: 16, "aria-label": e.name, spellcheck: false });
      area.value = v.text;
      const salvar = h("button", { type: "button", onclick: async () => {
        const r = await fetch(`/api/files/upload?path=${encodeURIComponent(pasta)}&name=${encodeURIComponent(e.name)}&overwrite=1`,
          { method: "POST", headers: { "X-QH-Store": "1" }, body: area.value });
        $("f-state").textContent = r.ok ? t("fSaved") : String(r.status);
      } }, t("fSave"));
      pre.hidden = true;
      $("f-body").append(area, h("div", { id: "f-actions" }, salvar));
    }
  } catch (err) {
    pre.hidden = true;
    $("f-body").append(h("p", { class: "muted" }, err.status === 415 ? t("filesBinary") : err.status === 403 ? t("filesDenied") : String(err.message)));
  }
}

// -- Quick Launch ---------------------------------------------------------------------------
// Start typing anywhere and a search opens over the page: the installed apps first, then the store's.
// Enter takes the highlighted one (open the app, or its page when it is not installed); the last line
// searches the web. No shortcut to learn: any letter starts it, and "/" opens it empty.
const QL = { sel: 0, itens: [] };

function qlResults(q) {
  const termo = q.trim().toLowerCase();
  if (!termo) return [];
  const casa = (a) => `${a.name} ${a.id}`.toLowerCase();
  const nota = (a) => (casa(a).startsWith(termo) ? 0 : casa(a).includes(termo) ? 1 : 2);
  const achados = S.apps.filter((a) => (!a.instance_of || a.installed) && matches(a, termo))      // an instance that is not installed is not in the store either
    .sort((x, y) => (y.installed - x.installed) || (nota(x) - nota(y)) || x.name.localeCompare(y.name));
  return achados.slice(0, 8).map((a) => {
    const url = a.installed ? openUrl(a) : null;
    return { app: a, rotulo: a.installed ? (url ? t("qlOpen") : t("qlManage")) : t("qlStore"),
      ir: () => { if (url) window.open(url, "_blank", "noopener"); else { if (!a.installed) setView("store"); openPanel(a.id); } } };
  }).concat([{ web: true, rotulo: t("qlWeb")(q.trim()),
    ir: () => window.open(`https://duckduckgo.com/?q=${encodeURIComponent(q.trim())}`, "_blank", "noopener") }]);
}

function qlRender() {
  const campo = $("ql-input");
  QL.itens = qlResults(campo.value);
  QL.sel = Math.min(QL.sel, Math.max(0, QL.itens.length - 1));
  const lista = QL.itens.map((it, i) => h("li", { role: "option", "aria-selected": String(i === QL.sel), class: it.web ? "ql-web" : null,
    onclick: () => { $("ql").close(); if (it.app) touchRecent(it.app.id); it.ir(); } },
    it.web ? h("span", { class: "ico sm ql-g", "aria-hidden": "true" }, "↗")
      : iconPlate(it.app, "xs"),
    h("span", { class: "ql-name" }, it.web ? it.rotulo : it.app.name,
      it.web ? null : h("small", {}, plain(it.app.description[S.lang] || it.app.description.en))),
    it.web ? null : h("span", { class: "ql-act" }, it.rotulo)));
  fill($("ql-list"), ...(QL.itens.length > 1 || !campo.value.trim() ? lista : [h("li", { class: "ql-none" }, t("qlNone")), ...lista]));
}

function quickLaunch(inicial = "") {
  const campo = $("ql-input");
  campo.placeholder = t("qlPlaceholder");
  campo.value = inicial;
  QL.sel = 0;
  qlRender();
  if (!$("ql").open) $("ql").showModal();
  campo.focus();
}

$("ql-input").addEventListener("input", () => { QL.sel = 0; qlRender(); });
$("ql-input").addEventListener("keydown", (ev) => {
  if (ev.key === "ArrowDown" || ev.key === "ArrowUp") {
    ev.preventDefault();
    QL.sel = (QL.sel + (ev.key === "ArrowDown" ? 1 : -1) + QL.itens.length) % Math.max(1, QL.itens.length);
    qlRender();
  } else if (ev.key === "Enter") {
    ev.preventDefault();
    const it = QL.itens[QL.sel];
    if (it) { $("ql").close(); it.ir(); }
  }
});
document.addEventListener("keydown", (ev) => {
  if ((ev.ctrlKey || ev.metaKey) && !ev.altKey && String(ev.key).toLowerCase() === "k") {   // Ctrl+K: the search of the page, or the launcher
    if ([...document.querySelectorAll("dialog")].some((d) => d.open)) return;
    ev.preventDefault();
    if (S.view === "store" && !$("search-box").hidden) { $("search").focus(); $("search").select(); } else quickLaunch("");
    return;
  }
  if (ev.ctrlKey || ev.metaKey || ev.altKey || ev.defaultPrevented) return;
  const alvo = ev.target || {};
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(alvo.tagName || "") || alvo.isContentEditable) return;
  if ([...document.querySelectorAll("dialog")].some((d) => d.open)) return;
  if (ev.key === "/") { ev.preventDefault(); quickLaunch(""); }
  else if (ev.key.length === 1 && /\S/.test(ev.key)) { ev.preventDefault(); quickLaunch(ev.key); }
});

const bytes = (n) => n >= 2 ** 40 ? `${(n / 2 ** 40).toFixed(1)} TB` : n >= 2 ** 30 ? `${(n / 2 ** 30).toFixed(1)} GB`
  : n >= 2 ** 20 ? `${(n / 2 ** 20).toFixed(1)} MB` : `${Math.max(0, Math.round(n / 1024))} KB`;

// Server numbers for the home tiles; the rates need two readings, so the second comes soon after the first.
async function pollPerf() {
  if (document.hidden || streamVivo() || (S.view !== "apps" && S.view !== "metrics")) return;
  try { aplicaHost(await api("/api/host")); } catch (e) { /* next turn */ }
}
function aplicaHost(dados) {
  if (S.view !== "apps" && S.view !== "metrics") return;
  S.hostData = dados;
  cacheGuardar("host", S.hostData);
  pushHist(S.hostData);
  pushMetricas(S.hostData);
  if (S.view === "metrics") renderMetrics();
}

// One Server-Sent Events connection (/api/stream) carries the host numbers, the running job and the per-app numbers, in place of three
// polling loops. The polls above stay as the fallback: they skip a turn only while the stream has spoken in the last 15 s, so a proxy
// that holds the stream back, or a browser without EventSource, changes nothing but the number of requests.
function streamVivo() { return Date.now() - (S.streamAt || 0) < 15000; }
function abreStream() {
  if (S.stream || document.hidden || typeof EventSource === "undefined") return;
  const es = new EventSource("/api/stream");
  S.stream = es;
  const ouve = (nome, fn) => es.addEventListener(nome, (ev) => {
    S.streamAt = Date.now();
    try { fn(JSON.parse(ev.data)); } catch (e) { /* a broken message: the next one */ }
  });
  ouve("host", aplicaHost);
  ouve("jobs", (d) => aplicaJob(d.job));
  ouve("stats", (d) => aplicaStats(d.stats));
  es.onerror = () => { if (es.readyState === EventSource.CLOSED) { S.stream = null; S.streamAt = 0; } };   // refused (a login to redo, say): the polls go on; an open one the browser reconnects by itself
}
function fechaStream() {
  if (S.stream) S.stream.close();
  S.stream = null; S.streamAt = 0;
}
document.addEventListener("visibilitychange", () => { if (document.hidden) fechaStream(); else abreStream(); });

// The navigation starts open and folds to icons; the choice is kept.
document.body.dataset.nav = localStorage.getItem("qh-nav") === "collapsed" ? "collapsed" : "open";
$("nav-toggle").addEventListener("click", () => {
  document.body.dataset.nav = document.body.dataset.nav === "collapsed" ? "open" : "collapsed";
  localStorage.setItem("qh-nav", document.body.dataset.nav);
  renderChrome();
});
loadUi();
setTimeout(pollMonitor, 3000);
setTimeout(pollSvc, 2000);
setInterval(pollSvc, 60000);
setInterval(pollMonitor, 60000);
pollJobs();
setInterval(pollJobs, 2000);
pollPerf().then(() => setTimeout(pollPerf, 1200));
setInterval(pollPerf, 5000);
abreStream();

async function pollHost() {
  try { $("host").textContent = hostLine(await api("/api/host")); } catch (e) { /* the line just stays */ }
}
pollHost();
setInterval(pollHost, 30000);
pollWidgets();
setInterval(pollWidgets, 30000);

// The last session's answers, once everything above is defined (the first paint uses all of it).
restaurar();
