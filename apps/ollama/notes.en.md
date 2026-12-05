**There is no sign-in**: the API on port 11435 (and `ollama` on the tailnet) is open to whoever reaches it, so keep it to the tailnet. Models are downloaded on demand: open the app's terminal in the panel and run `ollama pull llama3.2` (or call `/api/pull`), then `ollama run llama3.2`. Chat interfaces point at `http://ollama:11434` (or the tailnet address); the OpenAI-compatible endpoint is `/v1`.

**CPU or GPU** is chosen at the custom install and kept. The default is the CPU; with an NVIDIA GPU, choose it there (it needs the NVIDIA Container Toolkit on the host, as ComfyUI does) and the model loads on the GPU when it fits in its memory.

**Models take a lot of room** (a few GB each) in the app's data folder, and the panel's backup stops the app and copies all of it.

**It clashes with Open WebUI**, whose own Ollama has the same name: install one or the other, or tell Open WebUI to use this one.
