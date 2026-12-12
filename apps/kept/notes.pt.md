Abra a página pelo endereço da tailnet e crie a primeira conta: ela é a administradora. Os apps de celular e a extensão do navegador (servidor 1.9.10 ou mais novo) precisam do endereço na raiz de um host, não dentro de um caminho.

O compose do próprio projeto liga o `KEPT_CORS_ALLOW_ALL`; aqui ele fica desligado (veja o `kept.env`). Ligue o `KEPT_ALLOW_RESTORE=1` só enquanto restaura um backup.
