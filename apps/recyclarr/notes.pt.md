O Recyclarr não tem interface web: ele lê o `recyclarr.yml` da pasta de configuração e sincroniza uma vez por dia (meia-noite, no seu fuso). Não faz nada até esse arquivo existir.

Crie `~/.config/containers/volumes/recyclarr/config/recyclarr.yml` com o endereço e a chave de API de cada app (Configurações → Geral no Sonarr/Radarr), pela mesma rede, pelo nome do container:

```yaml
radarr:
  movies:
    base_url: http://radarr:7878
    api_key: COLE_A_CHAVE_DO_RADARR
sonarr:
  series:
    base_url: http://sonarr:8989
    api_key: COLE_A_CHAVE_DO_SONARR
```

O nome de cada instância (`movies`, `series`) tem de ser único entre os dois apps. Depois acrescente os modelos do TRaSH que quiser (guia em recyclarr.dev). O arquivo é relido a cada minuto; não precisa reiniciar. O container roda como 1000 com a raiz somente leitura: o `recyclarr.yml` tem de ser desse usuário na pasta (`podman unshare chown 1000:1000 …`).
