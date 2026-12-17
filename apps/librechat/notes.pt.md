**Primeiro acesso: crie a sua conta logo.** A primeira conta que se cadastra é a administradora, e o cadastro é aberto (o e-mail não é verificado). Quando as contas que você quer existirem, defina `ALLOW_REGISTRATION=false` nas variáveis do app e reinicie.

**Os provedores de IA precisam de chaves.** As variáveis vêm como `user_provided`, então o chat pede a cada pessoa a chave dela; para usar uma chave da OpenAI ou da Anthropic para todos, digite-a nos campos de chave da página do app (fica guardada como secret do podman); a do Google segue em `GOOGLE_KEY`, nas variáveis do app. Outros provedores e endpoints próprios (Ollama, qualquer servidor compatível com a OpenAI) são acrescentados como a documentação do projeto mostra, em variáveis do `.env` ou num `librechat.yaml` (o app registra que não achou um; ele é opcional).

**É a pilha inteira do compose do projeto**: o app, o MongoDB, o Meilisearch (a busca das suas conversas), um PostgreSQL com pgvector e a RAG API, que lê os arquivos que você anexa, e o painel de administração (`librechat-admin` na tailnet, entrando com uma administradora do app). A RAG API aqui é a imagem "lite": ela não gera embeddings nesta máquina, pede a um provedor, então digite a sua chave da OpenAI para arquivos anexados na página do app (ou escolha outro provedor como a documentação dela diz).

**O endereço importa**: `DOMAIN_CLIENT` e `DOMAIN_SERVER` nas variáveis do app têm de ser o que você digita no navegador (o da tailnet por padrão). O painel de administração guarda uma cópia própria (`VITE_API_BASE_URL`), então troque nos dois.

**Ele recusa o `curl` e ferramentas parecidas** como cliente (é preciso um User-Agent de navegador), o que só importa se você escrever scripts contra a API dele.

**Os seus dados**: conversas no MongoDB, vetores no PostgreSQL, envios e imagens geradas nas pastas do app. O backup do painel para o app e copia todos eles.
