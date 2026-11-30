**Primeiro acesso.** A primeira conta que você criar é a dona da organização, então faça-a logo depois da instalação. O cadastro por senha está ligado; desligue (`ENABLE_PASSWORD_AUTH`, em Configurar) só depois de configurar um provedor de SSO, senão ninguém consegue entrar.

**O endereço.** Abra pelo endereço da tailnet (https): a API só responde a esse nome e o cookie de login pertence a ele, então a porta `http` local não entra. O app web e a API dividem o nome, com a API em `/service`.

**Suas chaves.** Os segredos são cifrados no navegador com chaves derivadas da sua conta: anote o **kit de recuperação** que o Phase mostra no cadastro. Sem ele, esquecer a senha significa que os segredos cifrados não podem mais ser lidos. As chaves do próprio servidor (`phase-secret-key`, `phase-server-secret`) entram no backup da loja; guarde-as junto.

**CLI e SDKs.** Aponte-os para este servidor (`PHASE_HOST` com o endereço da tailnet) e use um token de conta de serviço; os tokens de serviço antigos não funcionam mais.

**Atualizações.** O app web, a API e o worker andam juntos pelas releases do projeto; a loja mostra uma nova e atualiza os três. As migrações do banco rodam quando a API sobe.
