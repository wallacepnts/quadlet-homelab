Dois proxies, os dois escutando só nesta máquina (não na rede):

- **SOCKS5:** `127.0.0.1:9050` (use `socks5h://` para os nomes também serem resolvidos pelo Tor);
- **HTTP:** `127.0.0.1:8134`.

Outro container da rede `tsdproxy-net` os alcança pelo nome: `tor:9050` e `tor:8118`. Aponte um navegador ou um baixador para um deles para sair pelo Tor. O primeiro início leva cerca de um minuto para montar um circuito.

O Tor esconde de onde você vem, não o que você envia: um site em que você entra ainda sabe quem você é.
