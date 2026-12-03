**First access: the login is `admin` / `admin`.** Change the password right away (top right → the user → *Change password*), and create a user for each person in the house under *Manage users*.

**Language, currency and energy unit** come from the app's variables (`GROCY_DEFAULT_LOCALE`, `GROCY_CURRENCY`, `GROCY_ENERGY_UNIT`), Brazilian Portuguese and BRL by default. Any other setting of Grocy's `config.php` can be set the same way, as `GROCY_<SETTING>`; each user can still pick their own language in *User settings*.

**The barcode scanner uses the phone's camera**, which browsers only allow over HTTPS: open it at the tailnet address, not at the local one.

**Home Assistant**: the Grocy integration (HACS) asks for the address and an API key, made under *Manage API keys*.
