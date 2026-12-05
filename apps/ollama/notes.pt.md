**Não há login**: a API na porta 11435 (e `ollama` na tailnet) está aberta a quem a alcançar, então mantenha-a na tailnet. Os modelos são baixados sob demanda: abra o terminal do app no painel e rode `ollama pull llama3.2` (ou chame `/api/pull`), depois `ollama run llama3.2`. As interfaces de chat apontam para `http://ollama:11434` (ou o endereço da tailnet); o endpoint compatível com a OpenAI é `/v1`.

**CPU ou GPU** é escolhido na instalação personalizada e mantido. O padrão é a CPU; com uma GPU NVIDIA, escolha-a ali (ela precisa do NVIDIA Container Toolkit no host, como o ComfyUI) e o modelo carrega na GPU quando cabe na memória dela.

**Os modelos ocupam bastante espaço** (alguns GB cada) na pasta de dados do app, e o backup do painel para o app e copia tudo.

**Ele colide com o Open WebUI**, cujo Ollama próprio tem o mesmo nome: instale um ou o outro, ou diga ao Open WebUI para usar este.
