**Entrar.** A interface web pede o administrador (usuário `admin`, senha mostrada na instalação) só nas páginas de administração: impressoras, trabalhos e a fila podem ser vistos sem ele. Abra pelo endereço da tailnet: ele é https, então a senha não viaja em texto puro. Na rede local (`http://<host>:6631`) a senha vai em texto puro.

**Adicionar uma impressora.** Administração → Add Printer, por endereço: `ipp://<impressora>/ipp/print` (impressoras modernas, sem driver) ou `socket://<impressora>:9100` (JetDirect). As impressoras não são encontradas sozinhas: a descoberta precisa de multicast, que o container não tem. Impressoras USB não são repassadas ao container.

**Imprimir dos seus aparelhos.** Aponte para `ipp://<host>:6631/printers/<nome>` (ou o endereço https da tailnet, para os aparelhos que estão nela). A porta é 6631 e não 631 porque o Podman sem root não publica portas abaixo de 1024.

**Drivers.** A imagem traz o CUPS e o cups-filters compilados do código, e nenhum driver de impressora: as impressoras que falam IPP Everywhere / AirPrint funcionam como estão. Para uma que precise de driver (HPLIP, `epson-inkjet-printer-escpr`…), ponha o `.deb` (ou `.ppd`) em `~/.config/containers/volumes/cups/drivers/` e reinicie o `cups`: os `.deb` são instalados a cada início e os `.ppd` entram na lista de drivers. O pacote tem de ser da arquitetura do container. Uma fila com o driver no servidor é compartilhada como IPP, então Windows, Linux e Mac imprimem nela sem driver próprio.

**Qual imagem.** O OpenPrinting não publica imagem do CUPS. Esta é uma versão da comunidade (`jacobalberty/cups`) compilada do código do próprio projeto, com tags que seguem as do CUPS (`v2.4.20`).
