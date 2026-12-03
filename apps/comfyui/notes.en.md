**No model comes with it.** Open *Manager → Model Manager* to download one, or put a `.safetensors` file in the `models/checkpoints` folder (the panel's Files tab, or `~/.config/containers/volumes/comfyui/models/` on the host) and press `R` in the interface to reload the list. Then *Workflow → Browse Templates* has ready-made graphs.

**The NVIDIA GPU needs the host prepared once**, before the install (the CPU mode needs nothing):
```bash
sudo zypper ar https://nvidia.github.io/libnvidia-container/stable/rpm/nvidia-container-toolkit.repo
sudo zypper --gpg-auto-import-keys install -y nvidia-container-toolkit
sudo nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml
sudo setsebool -P container_use_devices on
```
The last line lets containers use the GPU under SELinux (without it: `Permission denied` on `/dev/nvidia0`). Run the `cdi generate` line again after a driver update. The image is built on CUDA 12.6: it runs on GTX 10xx up to RTX 40. An RTX 50 needs the CUDA 12.8 build.

**VRAM decides what fits.** With 4 GB, SD 1.5 runs well and SDXL runs slowly (ComfyUI moves what does not fit to the RAM; if a run still stops on `out of memory`, add `--lowvram` to the `Exec=` line in the app's own lines); Flux and video models want 12 GB or more. On the CPU, one SD 1.5 image takes minutes.

**Custom nodes** installed through the Manager run code on the server with your user's rights: install only nodes you trust. Their Python requirements live inside the container, which is made anew at each start, so every start reinstalls them: the more nodes, the slower it comes up.

**The backup leaves out `models/`**, which can be tens of gigabytes and can be downloaded again. Workflows (`user/`), custom nodes, inputs and outputs are kept.
