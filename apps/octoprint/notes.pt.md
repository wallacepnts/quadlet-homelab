**Primeiro acesso: termine o assistente de configuração logo.** Ele cria o administrador, e até ele terminar qualquer um que alcance o endereço pode tomar a instância. Depois siga-o pelo perfil da impressora e pelos outros passos.

**A impressora**: ligue-a por USB a esta máquina e entregue o dispositivo ao container: acrescente `AddDevice=/dev/ttyACM0` (ou `/dev/ttyUSB0`; o nome aparece no `dmesg` quando você a conecta) nas linhas do Quadlet do próprio app (*Personalizar → Avançado* no painel), reinicie, e escolha-a em *Connection*. O usuário que roda os containers precisa poder usar a porta serial (o grupo `dialout` na maioria dos sistemas).

**A webcam**: entregue o dispositivo dela do mesmo jeito (`AddDevice=/dev/video0`) e tire o comentário de `ENABLE_MJPG_STREAMER` nas variáveis do app; a transmissão fica em `/webcam/?action=stream`.

**Os plugins e as configurações** ficam na pasta `data` do app, que o backup do painel para o app e copia, junto com os seus arquivos G-code e time-lapses.
