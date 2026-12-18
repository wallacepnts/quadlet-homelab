O Configarr não tem interface web e faz o mesmo trabalho do Recyclarr (uma alternativa: instale um, não os dois nos mesmos apps). Ele lê `config.yml` e `secrets.yml` de `~/.config/containers/volumes/configarr/config/`, roda quando o container sobe e depois uma vez por dia. Não faz nada até o `config.yml` existir (ele olha a cada minuto), e a pasta tem de ser do seu usuário.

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

Coloque as chaves (Configurações → Geral em cada app) no `secrets.yml` como `SONARR_API_KEY: ...` e `RADARR_API_KEY: ...`. Os nomes de instância têm de ser únicos entre os apps. Para aplicar uma mudança na hora, reinicie o app; os repositórios do TRaSH são clonados na primeira execução (precisa de internet) e guardados em `repos`.
