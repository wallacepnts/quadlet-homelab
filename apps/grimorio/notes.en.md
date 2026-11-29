**First start.** It downloads the card data (about 11 MB) into the app's folder the first time, a few seconds. After that it asks *who's playing*: each person makes a profile, with decks, tests, tournaments and ratings of their own. For a single user, set `GRIMORIO_OWNER` in the settings of the app (Configure) and the profiles go away.

**What works here.** The Coliseum (watch Forge play your deck), tournaments, leagues, draft and sealed, and the rooms and the Tavern for friends. Playing at Forge's classic window in the browser (noVNC) is not in the image: it needs the install from source.

**Memory.** A Forge game takes up to about 1 GB (a 1 against 1 reached 937 MB when tried here) and a four-player table more, so the container is limited to 4 GB. Run a few games at a time, not ten.

**Licence.** PolyForm Noncommercial: free for personal use, not for a business.

**Updates.** The project releases several times a day. A new version makes a copy of the database to `backups/` in the app's folder before it opens it. The image of a release can take a little while to appear after the release is announced; if an update says the image does not exist, try again later.
