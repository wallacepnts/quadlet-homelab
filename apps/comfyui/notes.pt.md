**Nenhum modelo vem junto.** Abra *Manager → Model Manager* para baixar um, ou coloque um arquivo `.safetensors` na pasta `models/checkpoints` (a aba Arquivos do painel, ou `~/.config/containers/volumes/comfyui/models/` no host) e aperte `R` na interface para recarregar a lista. Depois, *Workflow → Browse Templates* tem grafos prontos.

**A GPU NVIDIA precisa do host preparado uma vez**, antes da instalação (o modo CPU não precisa de nada):
```bash
sudo zypper ar https://nvidia.github.io/libnvidia-container/stable/rpm/nvidia-container-toolkit.repo
sudo zypper --gpg-auto-import-keys install -y nvidia-container-toolkit
sudo nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml
sudo setsebool -P container_use_devices on
```
A última linha deixa os containers usarem a GPU com o SELinux (sem ela: `Permission denied` em `/dev/nvidia0`). Rode a linha do `cdi generate` de novo depois de atualizar o driver. A imagem é feita sobre CUDA 12.6: roda de GTX 10xx a RTX 40. Uma RTX 50 precisa da build CUDA 12.8.

**A VRAM decide o que cabe.** Com 4 GB, o SD 1.5 roda bem e o SDXL roda devagar (o ComfyUI joga para a RAM o que não cabe; se uma geração ainda parar em `out of memory`, acrescente `--lowvram` à linha `Exec=` nas linhas próprias do app); Flux e modelos de vídeo pedem 12 GB ou mais. Na CPU, uma imagem do SD 1.5 leva minutos.

**Nós extras** instalados pelo Manager rodam código no servidor com os direitos do seu usuário: instale só os que você confia. As dependências Python deles ficam dentro do container, que é recriado a cada início, então todo início as reinstala: quanto mais nós, mais demora para subir.

**O backup deixa `models/` de fora**, que pode ter dezenas de gigabytes e se baixa de novo. Os workflows (`user/`), os nós extras, as entradas e as saídas são guardados.
