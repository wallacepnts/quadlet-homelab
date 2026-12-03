**No Prowlarr**: *Settings → Indexers → Indexer Proxies → + → FlareSolverr*, host `http://flaresolverr:8191`, e uma etiqueta (por exemplo `flaresolverr`). Depois dê essa etiqueta a cada indexador que falha com erro do Cloudflare. Os indexadores sem a etiqueta não passam por ele, o que os mantém rápidos.

**Cada requisição abre um Chrome**: leva alguns segundos e uns 300 MB de memória enquanto roda.
