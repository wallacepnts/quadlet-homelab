# Design do painel

Como a loja é e por quê. Curto de propósito: as regras que uma mudança precisa manter, e a régua que o `design-audit` cobra.

## Para quem é, e como deve parecer

Uma pessoa cuidando do próprio servidor, muitas vezes pelo celular na tailnet, muitas vezes para consertar algo. O painel é **calmo e simples**: branco ou
escuro, um acento, linhas finas, espaço para respirar. Nada decorativo que não leve informação (os cartões de número grande com um gráfico pequeno ficam porque
são os números). Diz o que acontece em palavras que uma pessoa usaria, e pergunta duas vezes só o que não dá para desfazer.

## Princípios

1. **Um visual, de um lugar só.** Cores, tamanhos, espaços, raios, sombras, camadas e movimento vêm dos tokens em `store/style.css` (`:root`). Um valor fora da escala
   precisa de um motivo.
2. **Legível primeiro.** O texto nunca fica abaixo de 12 px. Todo par de texto e fundo chega a 4,5:1 (3:1 para texto grande e partes de um controle), nos dois temas.
3. **Alcançável.** Um alvo tem pelo menos 24 px (um botão, 32 px onde der); tudo funciona pelo teclado com anel de foco visível; todo controle tem um nome que um leitor de tela
   consegue dizer; o hover só vale para quem tem ponteiro que passa por cima.
4. **Honesto sobre esperar e sobre o vazio.** Uma espera sem dados mostra barras cinzas (esqueleto), não uma linha de palavras. Um lugar vazio diz o que fica nele e o que fazer.
   O que dá para desfazer (parar um app) oferece **Desfazer**; o que não dá (apagar dados) pede o nome.
5. **Movimento discreto.** Curto (120 a 400 ms), ease-out, só o que ajuda; quem pede menos recebe nenhum (`prefers-reduced-motion`).
6. **Um conjunto de ícones.** Traços de 24 px desenhados como máscara (`.i .i-nome`), nunca emoji; eles tomam a cor do texto.
7. **Reto.** Sem cantos arredondados: linhas de 1 px, retângulos para botões, chips, campos, cartões e ícones; o lugar ativo é marcado por uma barra de acento de 3 px; os rótulos de botões
   e chips são capitulares pequenas com um pouco de espaçamento. Um canto se devolve num lugar só (os tokens de raio), não regra por regra.
8. **Funciona em toda largura.** O celular recebe cartões onde havia tabela; o tablet tem a sua faixa (721 a 1024 px); nada rola para o lado, a não ser o que é para rolar.

## Os tokens

| | |
| --- | --- |
| Texto | `--fs-xs` 12, `--fs-sm` 13, `--fs-base` 15, `--fs-lg` 17, `--fs-xl` 22, `--fs-2xl` 35 px (a raiz é 15 px) |
| Espaço | `--s-1` 4, `--s-2` 8, `--s-3` 12, `--s-4` 16, `--s-5` 24, `--s-6` 32, `--s-7` 48, `--s-8` 64 px |
| Raios | todos **0** (`--r-sm --r-md --r-lg --r-pill --r-ico`, `--radius`, `--radius-sm`): o estilo reto. Só os pontos de estado e os spinners continuam redondos (`50%`) |
| Elevação | `--sh-1`, `--sh-2` (menus), `--sh-3` (diálogos); uma linha é `inset 0 0 0 1px var(--line)`, não uma sombra |
| Camadas | `--z-base` 1, `--z-raised` 3, `--z-above` 5, `--z-sticky` 8, `--z-dropdown` 20, `--z-overlay` 40, `--z-toast` 100 |
| Movimento | `--dur-1` 120, `--dur-2` 200, `--dur-3` 400 ms; `--ease` ease-out-quart |
| Cor | `--bg --card --card-2 --fg --muted --line --accent --accent-soft --ok --warn --bad`, claro e escuro; o `--muted` tem 4,5:1 em toda superfície |

## A régua, e como se confere

`node store/test/browser.js <url> <arquivo-do-token> <pasta> design-audit` abre todas as páginas nos dois temas (só leitura) e conta, pelos estilos calculados, os
pares de texto abaixo de 4,5:1 (3:1 se grande), texto abaixo de 12 px, alvos abaixo de 24 px (um checkbox ou radio dentro do seu rótulo conta como o rótulo) e controles sem
nome. **Uma contagem acima de zero reprova a execução** (código de saída 1). Quando reprova, conserte a causa (um token, uma regra), não o teste.

O que ele não vê: o sentido (o texto está claro?), a ordem do foco, a leitura de um leitor de tela e os estados que pedem um clique para aparecer. Esses se olham à mão quando
uma página entra.

## Capas, o tema Petróleo e a Loja

Meus apps mostra cada app como uma capa quadrada: o ícone na própria cor e o nome embaixo (como no Plex), sem nada por cima da imagem. App parado fica cinza. Pousar o mouse na capa por um segundo faz ela crescer com um reflexo de vidro e abre um cartão translúcido ao lado (estado, uso, versão, categoria, Abrir/Parar/personalizar). O título da lista é um seletor de categoria, com o controle de ordem (alfabética, estado, último uso, processador, memória, atualização primeiro); os apps usados recentemente ficam numa fileira rolável. O estado e as atualizações ficam no sino do canto superior direito, não nas capas. O desenho de cada ícone é medido e escalado para a mesma proporção da placa em todas as telas; um ícone em azulejo (quadrado arredondado colorido) preenche a capa na própria cor, e a cor escolhida em Personalizar troca o fundo inteiro.

O tema **Petróleo** (Configurações → Aparência) é um azul-ardósia liso com o acento verde-azulado. A Loja é uma lista de capas quadradas (1, 2 ou 3 por linha), cada uma com um botão Instalar / Instalado / Indisponível do mesmo tamanho no canto inferior direito, um menu "···", até três etiquetas e, depois de um segundo, um cartão com a primeira captura de tela. Uma fileira dos apps mais novos, um filtro (todos, instalados, não instalados) e o mesmo controle de ordem ficam acima dela.

## A tela de instalação personalizada

Uma tela em seções (Obrigatório, quando o app pede um segredo ou um valor; Geral, Acesso, Dados, Recursos, Avançado). Um ponto na aba quer dizer que algo nela mudou (cor de destaque) ou está errado (vermelho); uma barra sob as abas diz o que mudou naquela seção, cada item com um botão que volta ao que era; o rodapé conta as alterações e tem "Restaurar tudo". A checagem do próprio servidor roda um instante depois da última mudança e os erros aparecem no topo da seção a que pertencem. O Instalar espera pelos campos obrigatórios; Ctrl+Enter instala. Um app com containers auxiliares mostra todos como chips ("App", "Banco de dados · postgres", "Cache · redis"…) acima das seções, cada um com um ponto quando algo nele mudou ou está errado; mudar a versão maior de um banco, cache, fila ou índice de busca, ou publicar a porta dele, mostra um aviso; o rodapé conta as alterações por container e pode restaurar o container aberto ou todos. **Exportar** salva as escolhas da tela (imagem e versão, portas, volumes, variáveis, dispositivos, grupos, limites, reinício, permissões, rede, aparência) num `.json`, nunca as senhas escritas em Obrigatório; **Importar** preenche a tela com um arquivo assim (do mesmo app; o que não couber é dito), e as checagens rodam como em qualquer mudança.

## O que este painel não faz

Nada de emoji como ícone, texto com gradiente, vidro como enfeite, movimento com quique ou elástico, acento neon, nem janela modal para o que uma linha de texto diz. Os diálogos
são o `<dialog>` nativo.
