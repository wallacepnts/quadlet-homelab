Recyclarr has no web interface: it reads `recyclarr.yml` in its config folder and syncs once a day (midnight, in your time zone). It does nothing until that file exists.

Create `~/.config/containers/volumes/recyclarr/config/recyclarr.yml` with the address and API key of each app (Settings → General in Sonarr/Radarr), on the same network, by container name:

```yaml
radarr:
  movies:
    base_url: http://radarr:7878
    api_key: PASTE_THE_RADARR_KEY
sonarr:
  series:
    base_url: http://sonarr:8989
    api_key: PASTE_THE_SONARR_KEY
```

Each instance name (`movies`, `series`) must be unique across both apps. Then add the TRaSH templates you want (see the guide at recyclarr.dev). The file is re-read every minute; no restart needed. The container runs as 1000 with a read-only root: `recyclarr.yml` must belong to that user in the folder (`podman unshare chown 1000:1000 …`).
