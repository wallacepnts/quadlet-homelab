**First access: create the admin account right away.** Until it exists, the setup page is open to whoever reaches the address first.

**Then connect the media server** under *Settings → Media servers*: for the Jellyfin of this homelab, the address is `http://jellyfin:8096` (they share the tsdproxy network) and the key is an API key made in Jellyfin's dashboard (*API Keys*). Invitation links use Wizarr's own address, so send the tailnet one to people on your tailnet, or publish it (a Funnel) for people outside.
