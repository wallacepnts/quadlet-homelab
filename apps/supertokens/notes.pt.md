Isto é só o núcleo: uma API sem tela. O seu backend (com um SDK do SuperTokens) o chama em `http://127.0.0.1:8237` a partir deste computador, ou em `http://supertokens:3567` a partir de um container na rede `supertokens-net`, mandando a chave da API no cabeçalho `api-key` (o segredo `supertokens-api-key`). Ele é publicado só neste computador; o núcleo não tem chave por padrão e o projeto manda mantê-lo privado.

O core 12 usa endereços `postgresql://`; `postgres://` o derruba no início. O painel (gestão de usuários) é uma peça separada e não é instalado aqui.
