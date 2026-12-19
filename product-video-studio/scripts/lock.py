"""Restore protected pixels on a lossless review master with the original audio."""
import json
from pathlib import Path
import argparse
import subprocess
import cv2
import imageio_ffmpeg

parser=argparse.ArgumentParser()
for name in ("original","candidate","rules","master"):
    parser.add_argument(name,type=Path)
args=parser.parse_args()
if args.master.suffix.lower() != ".mkv" or args.master.exists():
    parser.error("Select a new .mkv path")
rules=json.loads(args.rules.read_text(encoding="utf-8-sig"))
base,edit=[cv2.VideoCapture(str(p)) for p in (args.original,args.candidate)]
if not base.isOpened() or not edit.isOpened() or any(base.get(k)!=edit.get(k) for k in (3,4,5,7)):
    raise ValueError("Input format mismatch")
width,height=int(base.get(3)),int(base.get(4))
temp=args.master.with_suffix(".partial.mkv")
cmd=[imageio_ffmpeg.get_ffmpeg_exe(),"-v","error","-n","-f","rawvideo","-pix_fmt","bgr24",
     "-s",f"{width}x{height}","-r",str(base.get(5)),"-i","-","-i",str(args.original),
     "-map","0:v","-map","1:a?","-c:v","ffv1","-pix_fmt","bgr0","-c:a","copy",str(temp)]
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
    for frame in range(int(base.get(7))):
        ok,a=base.read()
        valid,b=edit.read()
        if not ok or not valid:
            raise ValueError("Incomplete decode")
        for start,end,x,y,w,h in rules["allow"]:
            if start<=frame<end:
                if min(x,y)<0 or min(w,h)<=0 or x+w>width or y+h>height:
                    raise ValueError("Invalid edit rectangle")
                a[y:y+h,x:x+w]=b[y:y+h,x:x+w]
        encoder.stdin.write(a.tobytes())
if encoder.returncode:
    raise RuntimeError("Encoding failed")
temp.rename(args.master)
