Abra `/register` no endereço da tailnet para criar a primeira conta. Esta é a edição DuckDB: uma instância só (os arquivos dela não podem ser compartilhados com um segundo container), e a versão fica fixa na unit (`v2.1.19-duckdb`) porque o projeto marca as releases por componente (`backend/v2.1.19`), o que o atualizador não consegue acompanhar. Mude à mão quando quiser uma mais nova.

Aponte os seus SDKs para o endereço da tailnet (OTLP/HTTP). Defina o `DUCKDB_MEMORY_LIMIT` no `traceway.env` em cerca de metade do que você quer que este container use.
