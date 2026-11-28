**Primeiro acesso.** O instalador web abre sozinho: o banco já vem preenchido, então siga os passos e crie o administrador (usuário e senha à sua escolha; nada é criado por você). Abra pelo endereço da tailnet, que é https.

**Adicionando aparelhos.** Em Devices → Add Device, informe o endereço e a comunidade SNMP (ou o usuário v3) de cada aparelho, que precisa aceitar SNMP desta máquina. O dispatcher (um container à parte) faz as consultas, e um aparelho mostra dados alguns minutos depois de adicionado. O ping ICMP é permitido (`NET_RAW`).

**Syslog e traps são opcionais.** Se você os escolheu na instalação, o receptor de syslog escuta na porta **5514** e o de traps SNMP na **5162**: o host não publica a 514 nem a 162, então aponte os aparelhos para essas portas (a maioria deixa configurar).

**E-mail.** Não há um container de retransmissão de e-mail: configure o seu servidor SMTP em Settings → Alerting → Mail, para os alertas serem enviados.

**As atualizações** movem a imagem do app e a do dispatcher juntas; o banco é o MariaDB 12.3 e fica onde está.
