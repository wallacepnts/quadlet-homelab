**ISO própria.** Escolha "My own ISO" em "Which Windows". O primeiro início dá erro até o arquivo estar lá: copie a sua ISO para `~/.config/containers/volumes/windows-custom/storage/custom.iso` (a pasta é `windows-custom`, a menos que você tenha renomeado a instância) e reinicie o app. O projeto passa a usá-la e ignora o `VERSION`. Prefere um endereço? Em vez disso, ponha `VERSION=https://…/arquivo.iso` nas variáveis do app.

Sistemas anteriores ao XP só se instalam sozinhos com as imagens do próprio projeto; com a sua ISO o instalador pode pedir os passos à mão, pelo navegador.
