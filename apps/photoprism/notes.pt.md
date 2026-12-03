**Entre** com `admin` e a senha que a instalação mostra (o botão de login do painel mostra de novo). Abra pelo endereço da tailnet; ele precisa de HTTPS para instalar como app e para o envio pelo celular.

**Para colocar suas fotos**, três jeitos:
- *Enviar* pela interface (o botão +), para algumas de cada vez.
- *WebDAV* em `<endereço>/originals/`, com o mesmo usuário e senha: os apps de celular (PhotoSync, Cyberduck, ferramentas no estilo do Syncthing) fazem o backup do rolo da câmera direto nele. Os arquivos novos são indexados sozinhos uns 5 minutos depois.
- *A pasta de importação*: copie um lote para `~/.config/containers/volumes/photoprism/import/` e aperte *Biblioteca → Importar*. Os arquivos são movidos para `originals/` organizados por ano e mês. É o único lugar em que uma cópia simples feita pelo host funciona; os arquivos de `originals/` são do seu usuário, então você também pode copiar para lá e apertar *Biblioteca → Indexar*.

**Suas fotos continuam arquivos comuns** em `originals/`; o PhotoPrism guarda só o índice, as miniaturas e os resultados da IA em `storage/`, que ele sabe refazer. O backup do painel copia os dois, menos o cache de miniaturas.

**A primeira indexação é lenta**: cada foto passa pelas etiquetas e pela detecção de rostos na CPU, um ou dois segundos cada numa máquina pequena, e RAW e vídeo levam mais.
