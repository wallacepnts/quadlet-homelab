**Sign in.** Open the address of the app and sign in with the user `admin` and the password shown at install (it is a generated secret). The administrator and the database are made by the first start, so there is no installer to go through.

**The address.** Nextcloud only answers to the addresses in its list of trusted domains. The install puts the tailnet one there; to open it from the local network too, add that address (with the port) with `podman exec -u www-data nextcloud php occ config:system:set trusted_domains 3 --value=192.168.1.10:8140` (use your own number and address). The tailnet address is https and the local one is http; both work.

**Which database.** SQLite is the default and is enough for one person or a few. For many users or many files, choose PostgreSQL or MariaDB at the install: changing later is possible (`occ db:convert-type`) but takes work.

**Which web server.** Apache is the default. PHP-FPM with nginx is lighter under load, at the cost of one more container; with it the address is served by the nginx container.

**Background jobs** run in their own container (cron), every five minutes. If the admin page warns that the last job was a long time ago, look at `nextcloud-cron`.

**Updates** go one major at a time (Nextcloud does not skip versions): the store asks for `--major` for a jump, and it is safer to update through each major in turn, with a backup before.
