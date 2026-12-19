# Local setup

Windows, Python 3.12, and a CUDA-compatible NVIDIA GPU. Install the reusable Skill first; model assets and third-party runtimes are downloaded separately. Run PowerShell 7 in this skill directory. Review the model terms before commercial use.

## Common video and review tools

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install Pillow==13.0.0 numpy==2.2.6 imageio-ffmpeg==0.8.2 opencv-python-headless==4.12.0.88
New-Item -ItemType Directory -Path outputs,cache -Force
```

## LTX-Video (optional image and text to video)

Download the [ComfyUI v0.49.0 source release](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.49.0), extract the source folder to `engine` so that `engine/main.py` exists. Keep the upstream license with the engine. Do not copy your existing original input or output media into a public repository.

```powershell
py -3.12 -m venv .ltx
.\.ltx\Scripts\python.exe -m pip install torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cu128
.\.ltx\Scripts\python.exe -m pip install -r engine\requirements.txt
New-Item -ItemType Directory -Path engine\models\checkpoints,engine\models\text_encoders -Force
```

Download these two separately (about 9.36 GB total). The source model repository and text encoder provide their own license terms.

| File | Save in |
|---|---|
| [ltxv-2b-0.9.8-distilled-fp8.safetensors](https://huggingface.co/Lightricks/LTX-Video/blob/main/ltxv-2b-0.9.8-distilled-fp8.safetensors) | engine/models/checkpoints |
| [t5xxl_fp8_e4m3fn.safetensors](https://huggingface.co/comfyanonymous/flux_text_encoders/blob/main/t5xxl_fp8_e4m3fn.safetensors) | engine/models/text_encoders |

Verify SHA256 using Get-FileHash:

- LTX checkpoint: d6d8fa8ed3a98346787c2503ac80fb5d7cebcf80e356b79a2ba361fbadf97e15
- T5 encoder: 7d330da4816157540d6bb7838bf63a0f02f573fc48ca4d8de34bb0cbfd514f09

Test the GPU and a short clip with an image you own:

```powershell
.\.ltx\Scripts\python.exe -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
.\.venv\Scripts\python.exe scripts\ltx.py "C:\path\to\reference.png" --prompt "Fixed camera, subtle motion, keep the subject consistent." --width 512 --height 288 --frames 25
```

Results appear in outputs. Increase resolution and length after a successful test and visual review. See [local production and review](references/local-production.md) for command usage.

## SVD fallback

To enable the original SVD generator, install the additional dependencies in .venv, download the model, and use the SVD command in SKILL.md.

```powershell
.\.venv\Scripts\python.exe -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu128
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\scripts\download.ps1
```

Review the SVD model license before commercial use. Package versions and model names reflect the existing local configuration. A new GPU must be independently validated; installing the Skill alone does not install GPU drivers or model assets.
