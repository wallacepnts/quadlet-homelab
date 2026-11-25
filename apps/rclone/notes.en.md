Since rclone 1.76 the web interface is `rclone gui`, a page that talks to the API on its own port (5573). The first time you open it, the login asks three things:

- **API address:** the same address you opened, with `:5573` at the end (`https://rclone.<your-tailnet>.ts.net:5573` on the tailnet, `http://<host-ip>:5573` on the local network);
- **User:** `admin`;
- **Password:** the one the install showed (the `rclone-password` secret).

The API only answers with that user and password. Your remotes stay in `~/.config/rclone/rclone.conf`.
