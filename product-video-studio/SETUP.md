# Local setup

The GPU generation script uses Python 3.12, an NVIDIA CUDA-compatible GPU, and a locally downloaded Stable Video Diffusion model.

Run from the skill directory in PowerShell 7:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu128
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\scripts\download.ps1
New-Item -ItemType Directory -Path outputs -Force
```

Review the downloaded model license before use, particularly commercial use. Then run the generation command described in SKILL.md. These installation commands reproduce the current package versions but have not been tested on a fresh computer.
