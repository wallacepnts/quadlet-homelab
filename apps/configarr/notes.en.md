Configarr has no web interface and does the same job as Recyclarr (an alternative: install one, not both on the same apps). It reads `config.yml` and `secrets.yml` from `~/.config/containers/volumes/configarr/config/`, runs when the container starts and then once a day. It does nothing until `config.yml` exists (it looks every minute), and the folder must belong to your user.

```yaml
sonarr:
  series:
    base_url: http://sonarr:8989
    api_key: !secret SONARR_API_KEY
    quality_definition:
      type: series
    include:
      - template: sonarr-quality-definition-series
      - template: sonarr-v4-quality-profile-web-1080p
      - template: sonarr-v4-custom-formats-web-1080p
radarr:
  movies:
    base_url: http://radarr:7878
    api_key: !secret RADARR_API_KEY
    quality_definition:
      type: movie
```

Put the keys (Settings → General in each app) in `secrets.yml` as `SONARR_API_KEY: ...` and `RADARR_API_KEY: ...`. Instance names must be unique across the apps. To apply a change right away, restart the app; the TRaSH repositories are cloned on the first run (needs internet) and cached in `repos`.
