**Primeiro acesso.** Abra o Nuvio pela loja: esse endereço é o painel da conta, e o mesmo endereço é a **URL do servidor** (Backend URL) que você dá a cada app Nuvio; os apps compatíveis leem o resto em `/.well-known/nuvio`, e outras versões embutem a URL e uma chave na compilação (veja a documentação do projeto). Crie sua conta no painel ou no app. A confirmação por e-mail está desligada, então não há e-mail para esperar.

**Precisa de HTTPS.** Os apps só aceitam um servidor com certificado confiável, então use o endereço da tailnet (o que a loja abre), não a porta `http` local. Apps fora da tailnet não alcançam o endereço, a menos que entrem nela.

**O cadastro é aberto** para quem alcança o endereço. Numa tailnet são só os seus aparelhos; não exponha este endereço na internet.

**O que roda.** Dez containers, um projeto (uma stack Supabase): o gateway, o painel da conta, o gateway da API (Kong), autenticação, a API REST, o armazenamento de arquivos, o proxy de imagens, as funções de borda (login pela TV, exclusão de conta), o banco e uma unit de configuração. A de configuração aplica as atualizações do banco do projeto e envia o catálogo de avatares a cada início; repetir não faz mal.

**Fora:** o Studio (uma tela de administração do banco) e o Realtime. Dá para somar depois, se algum app pedir.

**Atualizações.** As imagens são fixadas; o projeto não publica versões, então o painel é fixado por digest. Uma versão nova dos arquivos do projeto chega com uma versão nova deste app.

**O backup** para a stack, então há alguns segundos fora do ar. Os dados são a pasta do banco e a do armazenamento, nos volumes do app.

**E-mail.** O e-mail de redefinição de senha não funciona: não há servidor de e-mail configurado, como no setup self-hosted do próprio projeto.

**Painel do banco.** Uma opção de instalação acrescenta o pgweb, uma página web para ler o banco, atrás de um usuário (`nuvio`) e de uma senha (o secret `nuvio-pgweb-password`, no Podman), num endereço próprio da tailnet. Ele é só leitura de propósito.
