**Entrar.** A interface web pede o usuário `admin` e a senha mostrada na instalação. Os dois podem ser trocados nas Configurações do próprio Agent Zero; o que for salvo lá fica na pasta de dados dele e vale mais que os da instalação.

**Primeiro, um modelo.** O Agent Zero não faz nada sem um: em Settings → Agent Settings escolha um provedor e cole a chave de API, ou aponte para um servidor de modelo local (como o Ollama do Open WebUI, pelo endereço dele neste host). Sem isso o chat responde com erro.

**Ele roda código, mas dentro de um Linux próprio.** Tudo o que o agente executa (comandos, Python, um navegador) acontece neste container, e não no seu host. Os arquivos dele ficam em `/a0/usr` (configurações, conversas, memória, projetos), guardados na pasta `usr` do app e incluídos no backup.

**A imagem é grande** (uns 9 GB em disco): a primeira instalação a baixa e o primeiro início leva alguns minutos até o teste de saúde ficar verde.

**As atualizações** vêm da loja, que fixa a imagem. O "Self Update" do próprio Agent Zero muda arquivos dentro do container, e eles se perdem quando ele é recriado.
