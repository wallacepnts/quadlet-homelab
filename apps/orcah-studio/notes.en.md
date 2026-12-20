**First run:** the ML service downloads its models (Whisper, YOLO, DeepFace, embeddings) on the first video it indexes: several GB, kept in the `models` folder. Indexing runs one video at a time and is heavy on CPU; there is no GPU support here.

**AI search (optional):** to let a language model turn questions into searches, set `USE_OLLAMA_MODEL=true` and `OLLAMA_HOST` (the address of an Ollama on your network) in the app's `.env`, or `USE_GEMINI=true` and `GEMINI_API_KEY`. Not tested here.

**Videos folder:** the jobs container mounts it read-write (stitched clips are saved there); the app and the ML service mount it read-only.

**Images are pinned by digest:** the project publishes only `latest`, so an update is a new digest (`qh-updates --bump`).
