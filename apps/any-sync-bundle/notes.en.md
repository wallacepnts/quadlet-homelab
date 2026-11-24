The first start writes `client-config.yml` into the data volume: that is what points an Anytype client here instead of at the company's cloud. Import it in the app, following [Anytype's instructions](https://doc.anytype.io/anytype-docs/advanced/data-and-security/self-hosting/self-hosted#how-to-switch-to-a-self-hosted-network).

```bash
cat ~/.config/containers/volumes/any-sync-bundle/data/client-config.yml
```

Back up `bundle-config.yml`, next to it: it carries the private keys, and losing it means losing the network.

**Modes.** In a custom install, "How to install" chooses how it runs, on the first install only: **all-in-one** (the default: MongoDB and Redis inside the bundle), **MongoDB and Redis in their own containers** (the `-minimal` image of the same release, for a large library; pick the **MongoDB 4.4** variant if your CPU has no AVX, since MongoDB 5.0 and later need it), or **files in S3 storage** (a MinIO container; its key is generated). The two extra modes follow upstream's `compose.external.yml` and `compose.s3.yml`, and each piece was run on a host (the databases, Redis, MinIO and the bundle against them), but not the whole install end to end: try them with a small library first.
