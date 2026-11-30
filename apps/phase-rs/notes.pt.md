**Dois endereços.** O cliente web é o `phase-rs` e o servidor multijogador é o `phase-rs-server`, cada um com o seu nome na tailnet. O navegador abre o WebSocket do servidor por conta própria, então o `PHASE_MULTIPLAYER_SERVER_URL` (em Configurar, no cliente web) tem de ter o endereço do servidor na tailnet como `wss://…/ws`; as pessoas jogam de aparelhos na tailnet.

**Primeiro início.** O servidor baixa os dados das cartas (umas 36 mil) no primeiro boot, o que leva um ou dois minutos (o `TimeoutStartSec` comporta); o cliente web só precisa do servidor para o multijogador. As imagens e os símbolos de mana vêm do Scryfall, direto do navegador, por isso nada deles fica guardado aqui.

**Versões.** As duas imagens andam juntas: suba as duas para a mesma release.
