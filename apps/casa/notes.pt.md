**Roda num motor Podman só dele.** O CasaOS precisa de um motor de containers para instalar os apps da loja dele, e o jeito do projeto é o socket do host, que o deixaria controlar todos os containers do seu usuário. Aqui o socket é o do `casa-engine.service` (armazenamento próprio em `~/.local/share/casa-engine`), e o container do CasaOS roda nesse motor também: **o que você instala pela loja dele (ou por um compose colado) vive ali**, fora do seu `podman ps`, sem Quadlet, sem tag fixada e sem o endurecimento deste repositório. Para os apps deste repositório use a loja (`qh-store`) ou o `qh`.

- **Os apps publicam as próprias portas no host** (como a `8210`), fora da tabela de portas deste repositório e da tailnet. Confira que não batem.
- **Nem todo app da loja roda rootless**: alguns declaram `user: 1000:1000` numa imagem que quer root (o do Excalidraw falha com `mkdir() "/var/cache/nginx/client_temp" failed`). Alguns testados (Memos, um compose com Whoami) funcionaram.
- A pasta de dados (`/DATA`) tem um rótulo SELinux compartilhado (`:z`), para os apps que ele sobe poderem escrever nela.

Ele não tem endereço na tailnet (o container não está na rede da tailnet): abra o endereço do host na porta 8129. O `qh` mostra o login. Ao remover, o motor para junto com os apps; o que eles instalaram fica em `~/.local/share/casa-engine` e na pasta de dados até você apagar.
