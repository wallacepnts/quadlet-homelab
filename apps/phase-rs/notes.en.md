**Two addresses.** The web client is `phase-rs` and the multiplayer server is `phase-rs-server`, each with its own tailnet name. The browser opens the server's WebSocket itself, so `PHASE_MULTIPLAYER_SERVER_URL` (the web client's Configure) must hold the server's tailnet address as `wss://…/ws`; people play from devices on the tailnet.

**First start.** The server downloads the card data (about 36,000 cards) on its first boot, which takes a minute or two (`TimeoutStartSec` allows it); the web client only needs the server for multiplayer. Card images and mana symbols come from Scryfall, straight from the browser, which is why nothing about them is stored here.

**Versions.** The two images move together: bump both to the same release.
