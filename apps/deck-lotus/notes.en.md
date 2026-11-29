**First start.** The first start downloads the card data from MTGJSON (about 165 MB) and builds the card database, which takes three to four minutes: the container shows as starting until it is done, and the app takes about 550 MB of disk afterwards. The data is refreshed by itself, weekly.

**Signing in.** The user is `admin` and the password is the generated one (the store's **Login** shows it). Other people make their own accounts on the sign-in page; each one has their own decks, collection and price watches.

**Optional.** Prices, the cart optimizer and the deck validator come from Mana Pool: put your account's e-mail and an API token in the settings of the app (Configure), both of them, or those parts stay off. Price alerts need an ntfy topic there as well.

**One thing to know.** The app writes the admin password into its own log on the first start, so that line stays in the log (Logs) until it is cleared.

**Updates.** The project publishes no versions, only the `main` image, so the image is pinned by its digest and a new one is a change of the digest in the repository.
