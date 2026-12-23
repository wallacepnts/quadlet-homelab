O primeiro acesso abre um assistente: crie o administrador ali logo, antes que outra pessoa chegue à página. A imagem vem com `APP_DEBUG=true`, que mostra detalhes de erro aos visitantes: desligue no painel de administração (Config) antes de abrir a página ao público.

O aplicativo e os seus dados ficam juntos em `~/.config/containers/volumes/linkstack/htdocs/`, copiados da imagem no primeiro início. Por isso **as versões novas são instaladas pelo próprio LinkStack** (o aviso de atualização no painel de administração); atualizar o app nesta loja muda o PHP e o Apache, não o LinkStack.

Quem visita precisa alcançar o seu servidor: só na tailnet, a página aparece apenas nos seus aparelhos.
