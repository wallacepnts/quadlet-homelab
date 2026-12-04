**The first start downloads the language models**, and the app answers nothing useful until it is done: the container shows healthy at once (the project's own check passes while it boots), but the page and `/languages` only work after the downloads end. With "a few languages" that takes a few minutes; with all of them (the default, about fifty languages) it is around 10 GB and much longer. Follow it in the app's logs (`Downloading model`). The models stay in the volume, so a restart takes seconds.

**Choose the languages at the install**, or later in the app's variables: `LT_LOAD_ONLY` takes language codes separated by commas (`en,pt,es,fr,de`); remove the line to load every language. Restart after changing it. Each language pair takes 70 to 300 MB on disk.

**Other apps use it as an API**: from an app on the same network, `http://libretranslate:5000/translate` takes `{"q": "...", "source": "auto", "target": "pt"}`. There is no key and no limit by default, so anyone who reaches the address can translate; set `LT_CHAR_LIMIT` and `LT_REQ_LIMIT` in the variables to cap it, or turn on API keys with `LT_API_KEYS=true`.

**Quality** is that of the Argos models: good for common pairs through English, rougher for the rest and for long or technical text. For a pair with no direct model it translates through English.
