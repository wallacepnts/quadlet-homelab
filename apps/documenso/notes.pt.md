**Configure o e-mail antes de tudo:** edite as linhas `NEXT_PRIVATE_SMTP_*` do `.env` e reinicie. As contas são confirmadas por e-mail, e os pedidos de assinatura vão por e-mail. Depois de criar as suas contas, ponha `NEXT_PUBLIC_DISABLE_SIGNUP=true`.

Os documentos são selados com um **certificado autoassinado** gerado na instalação: os leitores de PDF mostram a assinatura como de emissor desconhecido. Quem está fora da sua tailnet não abre o link de assinatura, a menos que o servidor seja publicado para essas pessoas.
