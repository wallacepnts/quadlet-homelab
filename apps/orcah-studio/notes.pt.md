**Primeira execução:** o serviço de ML baixa os modelos (Whisper, YOLO, DeepFace, embeddings) no primeiro vídeo indexado: vários GB, guardados na pasta `models`. A indexação processa um vídeo por vez e pesa em CPU; aqui não há suporte a GPU.

**Busca com IA (opcional):** para um modelo de linguagem transformar perguntas em buscas, defina `USE_OLLAMA_MODEL=true` e `OLLAMA_HOST` (o endereço de um Ollama na sua rede) no `.env` do app, ou `USE_GEMINI=true` e `GEMINI_API_KEY`. Não testado aqui.

**Pasta de vídeos:** o container de jobs a monta com escrita (os clipes colados são salvos ali); o app e o serviço de ML a montam só para leitura.

**Imagens fixadas por digest:** o projeto só publica `latest`, então atualizar é trocar o digest (`qh-updates --bump`).
