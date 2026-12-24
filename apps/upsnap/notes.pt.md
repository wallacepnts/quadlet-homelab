**Primeiro acesso**: abra `http://<endereço desta máquina>:8457` e entre com a conta mostrada nesta página. Cadastre cada aparelho com IP, MAC e máscara de rede. O Wake-on-LAN precisa estar ligado na máquina, em geral na BIOS e na placa de rede.

**Ele usa a rede do host**, então o proxy de sempre da tailnet não o encontra. Para abrir pela tailnet, descomente a entrada `upsnap` no `lists.yaml` do tsdproxy e ponha nela o endereço desta máquina no Tailscale. Para acessar de outro aparelho da rede, abra a 8457/tcp no firewall.

**O que o rootless muda**: a varredura de rede e o acompanhamento de IP não funcionam, então cadastre os aparelhos à mão. Ligar, pingar e testar portas funcionam.
