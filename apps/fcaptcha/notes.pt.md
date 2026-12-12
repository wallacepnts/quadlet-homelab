O script do widget e a API são servidos neste endereço; aponte as suas páginas para `https://fcaptcha.<your-tailnet>.ts.net` (`data-endpoint`) e o seu backend para `/turnstile/v0/siteverify` ou `/recaptcha/api/siteverify` no lugar dos do provedor. Os dois segredos foram gerados na instalação: trocar o `fcaptcha-secret` invalida os tokens já emitidos.

Quem está fora da tailnet não alcança um endereço da tailnet: para um site público, ponha o servidor atrás do seu próprio proxy público e defina `FCAPTCHA_ALLOWED_HOSTNAMES`.
