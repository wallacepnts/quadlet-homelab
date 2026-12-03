**First access: sign in with `admin@admin.com` and the password `password`, then change both right away** (top right → *Edit Profile*): until you do, anyone who reaches the address can sign in as the administrator. Create a user for each person under *Settings → Users*, and turn off public registration there.

**The address matters**: `APP_URL` in the app's variables must be the one you type in the browser (the tailnet one by default), because BookStack builds every link and image address from it. If you change it later, run `podman exec -it bookstack php /app/www/artisan bookstack:update-url <old> <new>` so the stored pages follow.

**Uploads and images** live in the app's config folder (`www/uploads`, `www/files`), and the pages in MariaDB. The panel's backup stops the app and copies both.

**Organise it as a library**: a shelf for a theme, a book for a subject, chapters inside a book, then pages. Search covers all of them.
