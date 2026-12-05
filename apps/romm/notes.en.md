**First access: create your account right away.** The first screen is a setup wizard that makes the first user, the administrator; until it is done, anyone who reaches the address can claim it. Then add more users in the administration area.

**The library**: the folder you chose (`ROMM_LIBRARY_DIR`, `~/romm` by default) must hold a `roms` folder with one folder per platform named as RomM expects (`nes`, `snes`, `gba`, `psx`...; see "Folder structure" in the project's docs), and the games go inside. After putting files there, run a scan from the interface.

**Covers and descriptions need a metadata provider.** Hasheous works with no key; for the rest (ScreenScraper, RetroAchievements, SteamGridDB, IGDB) put your keys in the app's variables, uncommenting the lines, and restart. Without any, the games are listed by file name.

**Playing in the browser** (EmulatorJS) works for many consoles with no installation; saves and states are kept per user in the `assets` folder. Your game files are never moved or changed by a scan.

**Your data** is in MariaDB and in the app's `assets`, `config` and `resources` folders; the games stay in your own folder, which the panel's backup does not copy. The backup stops the app and copies the rest.
