**Sign in** with `admin` and the password the install shows (the panel's login button shows it again).

**Your notes are plain files**: each one is a `.md` in the data folder (`~/.config/containers/volumes/flatnotes/data/`), so you can open, edit or sync that folder with any tool; flatnotes picks the changes up. The search index is rebuilt from the files, so nothing is lost if it is deleted.

**Open or read-only**: to share notes without a login, set `FLATNOTES_AUTH_TYPE` to `read_only` (anyone can read, nobody can edit) in the app's variables.
