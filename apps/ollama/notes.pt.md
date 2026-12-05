**Não há login**: a API na porta 11435 (e `ollama` na tailnet) está aberta a quem a alcançar, então mantenha-a na tailnet. Os modelos são baixados sob demanda: abra o terminal do app no painel e rode `ollama pull llama3.2` (ou chame `/api/pull`), depois `ollama run llama3.2`. As interfaces de chat apontam para `http://ollama:11434` (ou o endereço da tailnet); o endpoint compatível com a OpenAI é `/v1`.

**CPU ou GPU** é escolhido na instalação personalizada e mantido. O padrão é a CPU; com uma GPU NVIDIA, escolha-a ali (ela precisa do NVIDIA Container Toolkit no host, como o ComfyUI) e o modelo carrega na GPU quando cabe na memória dela.

**Os modelos ocupam bastante espaço** (alguns GB cada) na pasta de dados do app, e o backup do painel para o app e copia tudo.

**Ele colide com o Open WebUI**, cujo Ollama próprio tem o mesmo nome: instale um ou o outro, ou diga ao Open WebUI para usar este.

**Bonsai (PrismML, modelos ternários em 2 bits)** rodam no Ollama a partir do GGUF `Q2_0` oficial, não do fork de llama.cpp do demo deles. Não use `ollama pull hf.co/prism-ml/<repo>:Q2_0`: a tag casa por substring e baixa o arquivo `PQ2_0` do fork, que o Ollama não consegue ler (`unsupported tensor "token_embd.weight" size overflows`). Baixe o arquivo pelo nome e importe: ponha o `Ternary-Bonsai-2-4B-Q2_0.gguf` (de `huggingface.co/prism-ml/Ternary-Bonsai-2-4B-gguf`) na pasta de dados do app, escreva um `Modelfile` com `FROM /data/<arquivo>.gguf` e rode `ollama create bonsai2-4b -f /data/Modelfile` no terminal do app. Numa GPU de 4 GB o 2B (0,55 GB) e o 4B (1,2 GB) cabem inteiros e rodam bem; o 9B (2,6 GB) se divide entre GPU e CPU e fica lento; o 27B (6 a 8 GB) não cabe. São modelos de raciocínio: pensam antes de responder, então dê a eles um limite de saída generoso.
