**Entre** com `admin` e a senha que a instalação mostra (o botão de login do painel mostra de novo).

**Suas notas são arquivos simples**: cada uma é um `.md` na pasta de dados (`~/.config/containers/volumes/flatnotes/data/`), então você pode abrir, editar ou sincronizar essa pasta com qualquer ferramenta; o flatnotes pega as mudanças. O índice de busca é refeito a partir dos arquivos, então nada se perde se ele for apagado.

**Aberto ou só leitura**: para compartilhar notas sem login, ponha `FLATNOTES_AUTH_TYPE` em `read_only` (qualquer um lê, ninguém edita) nas variáveis do app.
