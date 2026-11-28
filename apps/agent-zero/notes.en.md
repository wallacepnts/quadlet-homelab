**Sign in.** The web interface asks for the user `admin` and the password shown at install. Both can be changed in Agent Zero's own Settings; what is saved there lives in its data folder and wins over the install values.

**A model first.** Agent Zero does nothing without one: in Settings → Agent Settings choose a provider and paste its API key, or point it at a local model server (such as the Ollama of Open WebUI, by its address on this host). Without it the chat answers with an error.

**It runs code, but inside its own Linux.** Everything the agent executes (commands, Python, a browser) happens in this container, not on your host. Its files are in `/a0/usr` (settings, chats, memory, projects), kept in the app's `usr` folder and included in the backup.

**The image is large** (about 9 GB on disk): the first install downloads it and the first start takes a few minutes before the health check turns green.

**Updates** come from the store, which pins the image. Agent Zero's own "Self Update" changes files inside the container, and they are lost when it is recreated.
