**Primeiro início.** Ele baixa os dados das cartas (uns 11 MB) para a pasta do app na primeira vez, alguns segundos. Depois pergunta *quem está jogando*: cada pessoa faz um perfil, com decks, testes, torneios e rankings próprios. Para um usuário só, defina `GRIMORIO_OWNER` nas configurações do app (Configurar) e os perfis somem.

**O que funciona aqui.** O Coliseu (ver o Forge jogar o seu deck), torneios, ligas, draft e sealed, e as salas e a Taverna para os amigos. Jogar na janela clássica do Forge dentro do navegador (noVNC) não está na imagem: pede a instalação a partir do código-fonte.

**Memória.** Uma partida do Forge usa até uns 1 GB (um 1 contra 1 chegou a 937 MB num teste daqui) e uma mesa de quatro jogadores mais, então o container é limitado a 4 GB. Rode poucas partidas por vez, não dez.

**Licença.** PolyForm Noncommercial: grátis para uso pessoal, não para uma empresa.

**Atualizações.** O projeto lança várias versões por dia. Uma versão nova copia o banco para `backups/` na pasta do app antes de abri-lo. A imagem de uma versão pode demorar um pouco a aparecer depois de ela ser anunciada; se uma atualização disser que a imagem não existe, tente de novo mais tarde.
