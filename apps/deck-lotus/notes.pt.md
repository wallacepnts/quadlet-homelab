**Primeiro início.** O primeiro início baixa os dados das cartas do MTGJSON (uns 165 MB) e monta o banco de cartas, o que leva de três a quatro minutos: o container fica como iniciando até acabar, e depois o app ocupa uns 550 MB de disco. Os dados se atualizam sozinhos, toda semana.

**Entrar.** O usuário é `admin` e a senha é a gerada (o **Login** da loja a mostra). As outras pessoas criam a própria conta na tela de entrada; cada uma tem seus decks, sua coleção e seus alertas de preço.

**Opcional.** Os preços, o otimizador de carrinho e o validador de deck vêm da Mana Pool: ponha o e-mail da sua conta e um token de API nas configurações do app (Configurar), os dois, ou essas partes ficam desligadas. Os alertas de preço também pedem um tópico do ntfy ali.

**Uma coisa para saber.** O app escreve a senha do admin no próprio log no primeiro início, então essa linha fica no log (Registros) até ser limpa.

**Atualizações.** O projeto não publica versões, só a imagem `main`, então a imagem é fixada pelo digest e uma nova é uma troca do digest no repositório.
