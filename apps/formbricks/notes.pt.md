**Primeiro acesso:** abra o app e crie a conta; a primeira vira a dona. E-mails de verificação e de convite precisam de SMTP: acrescente as linhas `MAIL_FROM` e `SMTP_*` ao `.env` do app, conforme a documentação do projeto.

**Faça backup** do banco; a chave de criptografia é um segredo e deve ser guardada junto (as respostas são cifradas com ela).
