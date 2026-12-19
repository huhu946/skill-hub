from pathlib import Path
import argparse, json, os, socket, subprocess, sys, time, uuid
from urllib.request import urlopen
from PIL import Image, ImageOps
import imageio_ffmpeg

root = Path(__file__).resolve().parents[1]
engine = root / "engine"
parser = argparse.ArgumentParser()
parser.add_argument("image", type=Path)
parser.add_argument("--prompt", required=True)
parser.add_argument("--seed", type=int, default=42)
parser.add_argument("--frames", type=int, default=73)
parser.add_argument("--width", type=int, default=960)
parser.add_argument("--height", type=int, default=544)
parser.add_argument("--anchor-every", type=int, default=0)
args = parser.parse_args()
if args.frames < 9 or args.frames % 8 != 1 or any(v < 128 or v % 32 for v in (args.width,args.height)):
    parser.error("Use 8n+1 frames and dimensions divisible by 32")
engine_python = root / ".ltx/Scripts/python.exe"
required = [
    engine_python, engine / "main.py",
    engine / "models/checkpoints/ltxv-2b-0.9.8-distilled-fp8.safetensors",
    engine / "models/text_encoders/t5xxl_fp8_e4m3fn.safetensors",
]
missing = [str(path) for path in required if not path.is_file()]
if missing:
    parser.error("Install LTX dependencies as described in SETUP.md: " + ", ".join(missing))
(root / "cache").mkdir(exist_ok=True)
job = uuid.uuid4().hex[:12]
out = root / "outputs" / job
out.mkdir(parents=True)
inputs = engine / "input"
inputs.mkdir(parents=True, exist_ok=True)
photo = ImageOps.exif_transpose(Image.open(args.image)).convert("RGB")
if photo.height > photo.width and args.width > args.height:
    args.width, args.height = args.height, args.width
photo.save(inputs / (job + ".png"))
graph = json.loads((root / "scripts/ltx.json").read_text(encoding="utf-8-sig"))
graph["3"]["inputs"]["text"] = args.prompt
graph["4"]["inputs"]["text"] = "deformation, duplicate parts, flicker, camera shake, blur"
graph["5"]["inputs"]["image"] = job + ".png"
graph["6"]["inputs"].update(width=args.width, height=args.height, length=args.frames)
graph["10"]["inputs"]["noise_seed"] = args.seed
graph["13"]["inputs"]["filename_prefix"] = job
if args.anchor_every:
    if args.anchor_every < 8 or args.anchor_every % 8 or args.anchor_every >= args.frames:
        parser.error("Anchor interval must be a positive multiple of 8 shorter than the clip")
    previous = "6"
    for index, frame in enumerate(range(args.anchor_every, args.frames, args.anchor_every), 14):
        key = str(index)
        graph[key] = {"class_type": "LTXVAddGuide", "inputs": {
            "positive": [previous, 0], "negative": [previous, 1],
            "vae": ["1", 2], "latent": [previous, 2], "image": ["5", 0],
            "frame_idx": frame, "strength": 1.0}}
        previous = key
    graph["7"]["inputs"].update(positive=[previous, 0], negative=[previous, 1])
    graph["10"]["inputs"]["latent_image"] = [previous, 2]
    graph["crop"] = {"class_type":"LTXVCropGuides","inputs":{
        "positive":["7",0],"negative":["7",1],"latent":["10",0]}}
    graph["11"]["inputs"]["samples"] = ["crop",2]
workflow = out / "workflow.json"
workflow.write_text(json.dumps(graph,indent=2),encoding="utf-8")
with socket.socket() as sock:
    sock.bind(("127.0.0.1",0))
    port = sock.getsockname()[1]
url = f"http://127.0.0.1:{port}"
env = dict(os.environ, HF_HUB_OFFLINE="1",
           HF_HOME=str(root/"cache/HF_HOME"), TORCH_HOME=str(root/"cache/TORCH_HOME"),
           TEMP=str(root/"cache"), TMP=str(root/"cache"), PYTHONUTF8="1")
env.pop("PYTHONPATH", None)
engine_command = [
    str(engine_python), "-B", "main.py", "--offline", "--disable-dynamic-vram",
    "--disable-all-custom-nodes", "--listen", "127.0.0.1", "--port", str(port),
]
if (engine / "local-web").is_dir():
    engine_command += ["--front-end-root", str(engine / "local-web")]
print(out,flush=True)
with (out/"engine.log").open("w") as log:
    server = subprocess.Popen(engine_command,
        cwd=engine,env=env,stdout=log,stderr=subprocess.STDOUT)
    try:
        for _ in range(180):
            if server.poll() is not None:
                raise RuntimeError(f"See {out}/engine.log")
            try:
                with urlopen(url+"/system_stats",timeout=2) as response:
                    (out/"device.json").write_bytes(response.read())
                break
            except OSError:
                time.sleep(1)
        else:
            raise TimeoutError("Engine startup timed out")
        subprocess.run([sys.executable,str(root/"scripts/comfy_render.py"),"--server",url,
                        "--workflow",str(workflow),"--out",str(out)],check=True)
        videos = list(out.glob("*.mp4"))
        if not videos:
            raise RuntimeError("Missing MP4")
        for video in videos:
            count, seconds = imageio_ffmpeg.count_frames_and_secs(str(video))
            if count != args.frames or abs(seconds - count / 24) > 0.06:
                raise RuntimeError(f"Unexpected frame count or duration: {count}, {seconds}")
    finally:
        server.terminate()
        server.wait()
