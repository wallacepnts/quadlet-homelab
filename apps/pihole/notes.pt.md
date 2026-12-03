**Abra em `/admin/`**: o endereço sozinho responde 404. Entre com a senha que a instalação mostra (o botão de login do painel mostra de novo).

**O DNS está na porta 5336 do host**, e não na 53: um container rootless não consegue abrir uma porta abaixo de 1024. Aparelhos e roteadores só usam a porta 53, então escolha um caminho:
- liberar para o usuário: `sudo sysctl -w net.ipv4.ip_unprivileged_port_start=53` (e deixar permanente em `/etc/sysctl.d/`), depois trocar o `PublishPort` da unit para `53:5353` nas linhas próprias do app; ou
- redirecionar a 53 para a 5336 no firewall do host (nftables ou firewalld).

Os outros apps da rede da tailnet já podem usá-lo, como `pihole` na porta `5353`.

**Não o exponha à internet**: ele responde a qualquer endereço que chegue à porta (um resolvedor aberto pode ser usado em ataques). Mantenha só na sua rede local e na sua tailnet.

**O primeiro início leva cerca de um minuto**: ele baixa a lista de bloqueio (uns 80 mil domínios) e a refaz toda semana sozinho. Acrescente listas, libere ou negue domínios e agrupe aparelhos na interface web.
