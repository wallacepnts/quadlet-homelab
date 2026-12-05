**There is no sign-in**: the API on port 11435 (and `ollama` on the tailnet) is open to whoever reaches it, so keep it to the tailnet. Models are downloaded on demand: open the app's terminal in the panel and run `ollama pull llama3.2` (or call `/api/pull`), then `ollama run llama3.2`. Chat interfaces point at `http://ollama:11434` (or the tailnet address); the OpenAI-compatible endpoint is `/v1`.

**CPU or GPU** is chosen at the custom install and kept. The default is the CPU; with an NVIDIA GPU, choose it there (it needs the NVIDIA Container Toolkit on the host, as ComfyUI does) and the model loads on the GPU when it fits in its memory.

**Models take a lot of room** (a few GB each) in the app's data folder, and the panel's backup stops the app and copies all of it.

**It clashes with Open WebUI**, whose own Ollama has the same name: install one or the other, or tell Open WebUI to use this one.

**Bonsai (PrismML, ternary models in 2 bits)** run in Ollama from the official `Q2_0` GGUF, not from the demo's own llama.cpp fork. Do not use `ollama pull hf.co/prism-ml/<repo>:Q2_0`: the tag matches by substring and fetches the fork's `PQ2_0` file, which Ollama cannot read (`unsupported tensor "token_embd.weight" size overflows`). Download the file by name and import it: put `Ternary-Bonsai-2-4B-Q2_0.gguf` (from `huggingface.co/prism-ml/Ternary-Bonsai-2-4B-gguf`) in the app's data folder, write a `Modelfile` with `FROM /data/<file>.gguf`, and run `ollama create bonsai2-4b -f /data/Modelfile` in the app's terminal. On a 4 GB GPU the 2B (0.55 GB) and the 4B (1.2 GB) fit entirely and run well; the 9B (2.6 GB) splits between GPU and CPU and is slow; the 27B (6 to 8 GB) does not fit. They are reasoning models: they think before answering, so give them a generous output limit.
