**Primeiro acesso: crie a sua conta logo.** A primeira conta que se cadastra vira a administradora do sistema; até ela existir, qualquer um que alcance o endereço pode tomar o servidor. Depois crie a equipe e convide as pessoas.

**O endereço importa**: `MM_SERVICESETTINGS_SITEURL` nas variáveis do app tem de ser o que você digita no navegador (o da tailnet por padrão); os apps de celular e os links dos e-mails o usam.

**Qual edição**: por padrão a imagem `enterprise-edition`, que é a que o compose do projeto usa e roda com os recursos de código aberto e sem licença. A instalação personalizada pode escolher a imagem `team-edition`, só com o código aberto. A escolha é mantida.

**As chamadas** (voz e vídeo) precisam de portas extras que não são abertas aqui, então só funcionam onde o relay do plugin pode ser alcançado. **O e-mail** fica desligado até você definir um servidor SMTP no console do sistema.

**Os seus dados** estão no PostgreSQL e na pasta `data` (arquivos), mais a configuração e os plugins. O backup do painel para o app e copia tudo.
