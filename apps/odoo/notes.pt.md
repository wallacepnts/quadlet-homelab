**Primeiro acesso: crie o banco logo.** A primeira tela é o gerenciador de bancos: ele pede a **senha mestra** (nas *Credenciais* do painel), o nome do banco e o e-mail e a senha da administradora. Escolha o idioma e o país, deixe os dados de demonstração desligados, e espere: a primeira criação leva alguns minutos. Até ela terminar, qualquer um que alcance o endereço pode tentar a página da senha mestra.

**A senha mestra** protege criar, copiar e apagar bancos; ela está no arquivo que o app lê (`odoo.conf`, um secret) e não é a senha da administradora. Guarde-a à parte.

**Os aplicativos** (CRM, faturamento, estoque...) se instalam pelo menu *Apps*; módulos próprios ou de terceiros vão na pasta `addons` do app (reinicie o app depois de acrescentar um).

**Ele exige PostgreSQL 16 ou mais novo** (esta instalação tem o 17), mais do que a documentação da própria imagem diz. **O e-mail** precisa de um servidor de saída definido nas configurações. **Os seus dados** estão no PostgreSQL (os bancos) e na pasta `data` (o armazenamento de arquivos). O backup do painel para o app e copia os dois.
