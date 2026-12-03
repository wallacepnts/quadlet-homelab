**In Prowlarr**: *Settings → Indexers → Indexer Proxies → + → FlareSolverr*, host `http://flaresolverr:8191`, and a tag (for example `flaresolverr`). Then give that tag to each indexer that fails with a Cloudflare error. Indexers without the tag do not go through it, which keeps them fast.

**Each request starts a Chrome**: it takes a few seconds and around 300 MB of memory while it runs.
