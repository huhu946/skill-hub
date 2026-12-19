from pathlib import Path
import argparse
import os
import subprocess
import datetime

ROOT = Path(__file__).resolve().parents[1]
for key in ('HF_HOME', 'TORCH_HOME', 'TORCHINDUCTOR_CACHE_DIR', 'CUDA_CACHE_PATH', 'TEMP', 'TMP'):
    folder = ROOT / 'cache' / key
    folder.mkdir(parents=True, exist_ok=True)
    os.environ[key] = str(folder)
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'

import torch
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageOps
from diffusers import StableVideoDiffusionPipeline


def main():
    parser = argparse.ArgumentParser(description='Local SVD image to video')
    parser.add_argument('image', type=Path)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--motion', type=int, default=30, choices=range(256), metavar='0-255')
    parser.add_argument('--steps', type=int, default=25)
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    if not torch.cuda.is_available():
        raise SystemExit('CUDA unavailable')
    with Image.open(args.image) as source:
        photo = ImageOps.exif_transpose(source).convert('RGB')
    limit = 384 if args.preview else 640
    ratio = limit / max(photo.size)
    width, height = [max(64, round(v * ratio / 8) * 8) for v in photo.size]
    photo = ImageOps.pad(photo, (width, height), method=Image.Resampling.LANCZOS)
    print(torch.cuda.get_device_name(), width, height, flush=True)
    pipe = StableVideoDiffusionPipeline.from_pretrained(
        str(ROOT / 'models' / 'svd'), torch_dtype=torch.float16,
        variant='fp16', local_files_only=True, use_safetensors=True)
    if torch.cuda.mem_get_info()[0] < 4200 * 1024**2:
        print('Low VRAM: sequential CPU offload', flush=True)
        pipe.enable_sequential_cpu_offload()
    else:
        pipe.enable_model_cpu_offload()
    pipe.unet.enable_forward_chunking()
    frames = pipe(photo, width=width, height=height, num_frames=14,
                  num_inference_steps=args.steps, motion_bucket_id=args.motion,
                  decode_chunk_size=2, fps=7, noise_aug_strength=0.005, max_guidance_scale=1.5,
                  generator=torch.Generator(device='cpu').manual_seed(args.seed)).frames[0]
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    output = ROOT / 'outputs' / f'{args.image.stem}-{stamp}.mp4'
    pixels = np.stack([np.asarray(frame) for frame in frames])
    if pixels.std() < 1:
        raise RuntimeError('Empty video frames')
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ffmpeg, '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                    '-s', f'{width}x{height}', '-r', '7', '-i', '-', '-c:v', 'libx264',
                    '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(output)],
                   input=pixels.tobytes(), check=True)
    subprocess.run([ffmpeg, '-v', 'error', '-xerror', '-i', str(output), '-f', 'null', '-'], check=True)
    print(output)


if __name__ == '__main__':
    main()


