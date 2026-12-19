"""Compare decoded video frames against a locked baseline, independently of generation."""
import argparse
import json
from pathlib import Path
import subprocess
import cv2
import imageio_ffmpeg
import numpy as np


def soundtrack(path):
    return subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error",
        "-i", str(path), "-map", "0:a?", "-c", "copy", "-f", "hash", "-"])


def inspect(args):
    rules = json.loads(args.rules.read_text(encoding="utf-8-sig"))
    original, edit = [cv2.VideoCapture(str(path)) for path in (args.original,args.edit)]
    if not all(c.isOpened() for c in (original,edit)):
        raise ValueError("Cannot open both clips")
    if any(original.get(k) != edit.get(k) for k in (3,4,5)):
        raise ValueError("Geometry, frame rate or duration changed")
    problems = []
    if args.lock_audio and soundtrack(args.original) != soundtrack(args.edit):
        problems.append("Audio changed")
    count = 0
    previous = None
    metrics = []
    while True:
        ok, a = original.read()
        valid, b = edit.read()
        if not ok or not valid:
            if ok != valid or (original.get(7)>0 and count != int(original.get(7))) or not count:
                problems.append("Incomplete decode")
            break
        delta = cv2.cvtColor(cv2.absdiff(a,b),cv2.COLOR_BGR2GRAY)
        for start,end,x,y,w,h in rules["allow"]:
            if start <= count < end:
                if min(x,y)<0 or min(w,h)<=0 or x+w>a.shape[1] or y+h>a.shape[0]:
                    raise ValueError("Invalid edit rectangle")
                delta[y:y+h,x:x+w]=0
        peak = float(cv2.blur(delta,(16,16)).max())
        if peak > rules["max_block_difference"]:
            problems.append([count,"protected region changed",peak])
        gray = cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
        motion = None if previous is None else float(cv2.absdiff(gray,previous).mean())
        if motion is not None and motion < .04:
            problems.append([count,"inspect freeze"])
        metrics.append([count,round(peak,2),motion])
        previous = gray
        count += 1
    result = dict(frames=count, status="REWORK" if problems else "VISUAL_REVIEW_REQUIRED",
                  issues=problems, frame_block_difference_motion=metrics)
    args.report.write_text(json.dumps(result),encoding="utf-8")
    print(result["status"],count,len(problems))
    return int(bool(problems))


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    for key in ("original","edit","rules","report"):
        p.add_argument(key,type=Path)
    p.add_argument("--lock-audio",action="store_true")
    raise SystemExit(inspect(p.parse_args()))
