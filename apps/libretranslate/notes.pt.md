**O primeiro início baixa os modelos de idioma**, e o app não responde nada útil até acabar: o container aparece saudável na hora (a checagem do próprio projeto passa enquanto ele sobe), mas a página e o `/languages` só funcionam depois que os downloads terminam. Com "alguns idiomas" isso leva uns minutos; com todos (o padrão, uns cinquenta idiomas) são cerca de 10 GB e bem mais tempo. Acompanhe pelos logs do app (`Downloading model`). Os modelos ficam no volume, então um reinício leva segundos.

**Escolha os idiomas na instalação**, ou depois nas variáveis do app: o `LT_LOAD_ONLY` recebe códigos de idioma separados por vírgula (`en,pt,es,fr,de`); tire a linha para carregar todos. Reinicie depois de mudar. Cada par de idiomas ocupa de 70 a 300 MB em disco.

**Outros apps o usam como API**: de um app na mesma rede, `http://libretranslate:5000/translate` recebe `{"q": "...", "source": "auto", "target": "pt"}`. Por padrão não há chave nem limite, então qualquer um que chegue ao endereço pode traduzir; defina `LT_CHAR_LIMIT` e `LT_REQ_LIMIT` nas variáveis para limitar, ou ligue as chaves de API com `LT_API_KEYS=true`.

**A qualidade** é a dos modelos do Argos: boa nos pares comuns passando pelo inglês, mais fraca no resto e em textos longos ou técnicos. Para um par sem modelo direto, ele traduz passando pelo inglês.
