**Primeiro acesso**: abra `http://<endereço desta máquina>:8581` (o endereço da LAN; não há nome na tailnet, veja abaixo) e o assistente pede para criar o administrador. Depois instale os plugins dos seus dispositivos e pareie a ponte lendo o QR code com o app Casa (*Adicionar Acessório*).

**Ele usa a rede do host**, o que o HomeKit exige, então o proxy da tailnet de sempre não o encontra. Para abrir a interface na tailnet, tire o comentário da entrada `homebridge` no `lists.yaml` do tsdproxy e ponha nela o endereço tailscale desta máquina.

**O firewall**: o iPhone precisa alcançar a ponte. Abra a 8581/tcp (a interface), a 5353/udp (mDNS) e a porta da própria ponte; ela é aleatória a cada início até você fixá-la com `bridge.port` na configuração (*Config* na interface), então fixe-a primeiro.

**mDNS**: a imagem roda o próprio Avahi e esta máquina já tem um, então o log avisa de duas pilhas de mDNS. Se o app Casa não achar a ponte, ou a perder, veja o guia do projeto para `ENABLE_AVAHI=0` com os sockets do Avahi do host.

**Os seus dados** (configuração, plugins, pareamentos) estão na pasta `data` do app; perder os pareamentos é parear de novo. O backup do painel para o app e a copia.
