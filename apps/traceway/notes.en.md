Open `/register` on the tailnet address to make the first account. This is the DuckDB edition: one instance only (its files cannot be shared with a second container), and the version is fixed in the unit (`v2.1.19-duckdb`) because the project tags its releases per component (`backend/v2.1.19`), which the updater cannot follow. Change it by hand when you want a newer one.

Point your SDKs at the tailnet address (OTLP/HTTP). Set `DUCKDB_MEMORY_LIMIT` in `traceway.env` to about half of what you want this container to use.
