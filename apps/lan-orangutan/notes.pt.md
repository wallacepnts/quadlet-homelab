**Primeiro acesso**: abra `http://<endereço desta máquina>:8291` e entre com a senha mostrada nesta página. A primeira varredura começa sozinha e se repete a cada 5 minutos.

**Ele usa a rede do host**, então qualquer aparelho da sua LAN alcança a página (e precisa da senha), e o proxy da tailnet de sempre não o acha. Para abri-lo na tailnet, descomente a entrada `lan-orangutan` no `lists.yaml` do tsdproxy e ponha nela o endereço tailscale desta máquina. Para acessar de outro aparelho da LAN, libere 8291/tcp no firewall.

**O que muda sem root**: o nmap varre sem socket bruto, conectando em portas comuns. Um aparelho que não responda em nenhuma delas e não tenha conversado com esta máquina pode ficar de fora.
