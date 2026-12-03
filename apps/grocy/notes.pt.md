**Primeiro acesso: o login é `admin` / `admin`.** Troque a senha na hora (canto superior direito → o usuário → *Alterar senha*) e crie um usuário para cada pessoa da casa em *Gerenciar usuários*.

**Idioma, moeda e unidade de energia** vêm das variáveis do app (`GROCY_DEFAULT_LOCALE`, `GROCY_CURRENCY`, `GROCY_ENERGY_UNIT`), português do Brasil e BRL por padrão. Qualquer outra configuração do `config.php` do Grocy se define do mesmo jeito, como `GROCY_<CONFIGURAÇÃO>`; cada usuário ainda pode escolher o próprio idioma em *Configurações do usuário*.

**O leitor de código de barras usa a câmera do celular**, que os navegadores só liberam em HTTPS: abra pelo endereço da tailnet, não pelo local.

**Home Assistant**: a integração do Grocy (HACS) pede o endereço e uma chave de API, criada em *Gerenciar chaves de API*.
