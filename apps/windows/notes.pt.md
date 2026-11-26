**ISO própria.** Escolha "My own ISO" em "Which Windows" e depois o arquivo no seu computador: o painel o envia para a pasta storage da instância (`~/.config/containers/volumes/windows-custom/storage/custom.iso`) antes da instalação começar, e o projeto o usa e ignora o `VERSION`. Espere aparecer "Enviada" antes de instalar. Prefere um endereço? Em vez disso, ponha `VERSION=https://…/arquivo.iso` nas variáveis do app.

Sistemas anteriores ao XP só se instalam sozinhos com as imagens do próprio projeto; com a sua ISO o instalador pode pedir os passos à mão, pelo navegador.
