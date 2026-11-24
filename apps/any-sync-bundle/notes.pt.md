O primeiro início grava `client-config.yml` no volume de dados: é ele que aponta o cliente do Anytype para cá em vez de para a nuvem da empresa. Importe-o no app, seguindo as [instruções do Anytype](https://doc.anytype.io/anytype-docs/advanced/data-and-security/self-hosting/self-hosted#how-to-switch-to-a-self-hosted-network).

```bash
cat ~/.config/containers/volumes/any-sync-bundle/data/client-config.yml
```

Guarde uma cópia do `bundle-config.yml`, ao lado dele: tem as chaves privadas, e perdê-lo é perder a rede.

**Modos.** Na instalação personalizada, "Como instalar" escolhe como roda, só na primeira instalação: **tudo em um** (o padrão: MongoDB e Redis dentro do bundle), **MongoDB e Redis em containers próprios** (a imagem `-minimal` da mesma versão, para uma biblioteca grande; escolha a variante **MongoDB 4.4** se a sua CPU não tem AVX, pois o MongoDB 5.0 em diante exige) ou **arquivos em armazenamento S3** (um container MinIO; a chave é gerada). Os dois modos extras seguem o `compose.external.yml` e o `compose.s3.yml` do projeto e cada peça foi rodada num host (os bancos, o Redis, o MinIO e o bundle contra eles), mas não a instalação inteira de ponta a ponta: teste com uma biblioteca pequena antes.
