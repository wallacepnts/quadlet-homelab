**Primeiro acesso: entre com `admin@admin.com` e a senha `password`, e troque as duas na hora** (canto superior direito → *Editar perfil*): até você fazer isso, qualquer um que chegue ao endereço entra como administrador. Crie um usuário para cada pessoa em *Configurações → Usuários* e desligue o cadastro público ali.

**O endereço importa**: o `APP_URL` nas variáveis do app tem de ser o que você digita no navegador (o da tailnet, por padrão), porque o BookStack monta todos os links e endereços de imagem a partir dele. Se você o mudar depois, rode `podman exec -it bookstack php /app/www/artisan bookstack:update-url <antigo> <novo>` para as páginas guardadas o acompanharem.

**Envios e imagens** ficam na pasta de configuração do app (`www/uploads`, `www/files`), e as páginas no MariaDB. O backup do painel para o app e copia os dois.

**Organize como uma biblioteca**: uma prateleira para um tema, um livro para um assunto, capítulos dentro do livro, depois as páginas. A busca cobre todos.
