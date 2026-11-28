**Abra pelo endereço da tailnet.** O login é por **passkey** (impressão digital, rosto ou PIN do aparelho), que o navegador só aceita em https ou em `localhost`: o endereço `https://opengym.<your-tailnet>.ts.net` funciona, e o `http://<IP>:8145` local, não.

**O primeiro perfil é o administrador.** Crie o seu antes de compartilhar o endereço: o primeiro perfil feito numa instância nova ganha o painel de administração (usuários, códigos de convite, desativar contas). Para deixar o cadastro só por convite depois, acrescente `INVITE_ONLY=1` ao `.env` do app.

**Seus dados** ficam na pasta `data` do app (usuários, passkeys, os treinos de cada pessoa e as fotos dos exercícios próprios) e entram no backup. As imagens e animações dos exercícios vêm dentro da imagem.

**Apps de celular.** Há um app para iPhone e outro para Android; eles se ligam a este servidor em Configurações → Conta → "Parear o app do celular", numa aba do navegador em que você já entrou.

**Idiomas.** O app fala vários, o português do Brasil inclusive, e segue o idioma do navegador.
