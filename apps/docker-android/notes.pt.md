**Isto é um emulador que você controla pelo terminal, não uma página no navegador.** Com o container saudável (o primeiro início leva cerca de um minuto), nesta máquina:

```
adb connect 127.0.0.1:5555
scrcpy
```

O `scrcpy` mostra a tela e recebe mouse e teclado; `adb shell`, `adb install app.apk` e `adb exec-out screencap -p > foto.png` funcionam como num celular. É o Android 13 com as Google APIs (sem Play Store) e tela de Pixel de 1080×1920.

- **Só esta máquina alcança.** A porta do ADB é publicada em `127.0.0.1`, porque a imagem pula a autenticação do ADB por padrão. De outro computador use um túnel SSH (`ssh -L 5555:127.0.0.1:5555 <esta máquina>`) e conecte no seu próprio `127.0.0.1:5555`.
- **Precisa de `/dev/kvm`** e, medido, de uns 5,4 GB de RAM em repouso (a instalação pede 4 GB; mude `MEMORY` e `CORES` nas configurações). A imagem ocupa **11 GB** de disco, fora os dados do emulador.
- **As suas mudanças ficam** no volume de dados entre reinícios. Parar é lento (o emulador ignora o sinal de parada, então é morto depois do tempo limite); a unit limpa o travamento que ele deixa.
- **O SELinux está desligado neste container.** O emulador cai sob o confinamento (veja as notas de endurecimento); as outras proteções estão ligadas.
- Outras versões do Android e a imagem com Play Store são outras tags da mesma imagem; o projeto não tem tela web — para ver no navegador, olhe o `budtmo/docker-android`.
