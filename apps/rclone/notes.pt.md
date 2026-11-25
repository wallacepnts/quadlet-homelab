Desde o rclone 1.76 a interface web é o `rclone gui`, uma página que conversa com a API numa porta própria (5573). Na primeira vez que você abre, o login pede três coisas:

- **Endereço da API:** o mesmo endereço que você abriu, com `:5573` no fim (`https://rclone.<your-tailnet>.ts.net:5573` na tailnet, `http://<ip-do-host>:5573` na rede local);
- **Usuário:** `admin`;
- **Senha:** a que a instalação mostrou (o secret `rclone-password`).

A API só responde com esse usuário e senha. Seus remotes continuam em `~/.config/rclone/rclone.conf`.
