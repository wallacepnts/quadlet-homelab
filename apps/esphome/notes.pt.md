**Criar um dispositivo**: abra o painel, *New device*, e siga o assistente; o firmware é compilado aqui e instalado pelo seu navegador por USB (ligue a placa ao computador de onde você navega) ou pelo ar, nos dispositivos que já rodam ESPHome. As suas configurações são os arquivos YAML da pasta `config` do app, que você também pode editar do host.

**O status online usa ping**: o container não enxerga o mDNS da LAN, então um dispositivo só aparece online se responder ao IP dele. Dê a cada dispositivo um endereço fixo (ou uma reserva no DHCP) e defina `use_address` na configuração dele, em vez de depender de `nome.local`. O Home Assistant acha os dispositivos sozinho, pela rede dele.

**Sem login por padrão**: quem alcançar o endereço lê a senha do seu Wi-Fi e as chaves dos seus dispositivos, então mantenha-o na tailnet, ou defina `USERNAME` e `PASSWORD` nas variáveis do app.

**A primeira compilação baixa a toolchain** (algumas centenas de MB para cada família de chip) na pasta `cache`; as seguintes são bem mais rápidas. O backup do painel para o app e copia as configurações, os arquivos de compilação e o cache.
