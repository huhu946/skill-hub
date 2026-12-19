"""Simulate a moving intake over a measured or estimated surface, in mm and seconds."""
import argparse
import json
from pathlib import Path
import numpy as np


def simulate(scene):
    points = np.asarray(scene["particles"], dtype=float)
    waypoints = np.asarray(scene["lip"], dtype=float)
    fps = scene["fps"]
    radius = scene["radius"]
    if points.ndim != 2 or points.shape[1] != 3 or np.any(np.diff(waypoints[:, 0]) <= 0):
        raise ValueError("Expected XYZ particles and increasing [frame,x,y,z] lip samples")
    width, depth = scene["opening"]
    velocity = np.zeros_like(points)
    active = np.ones(len(points), dtype=bool)
    dt = 1 / (fps * 12)
    frames = []
    for frame in range(scene["frames"]):
        for step in range(12):
            time = max(0, frame - 1 + (step + 1) / 12)
            lip = np.array([np.interp(time, waypoints[:, 0], axis) for axis in waypoints[:, 1:].T])
            # Rigid ground at z=0. The inlet is above the contact lip.
            lip[2] = max(0, lip[2])
            inlet = lip + [0, 0, scene["height"]]
            delta = inlet - points
            near = (np.abs(delta[:, 0]) <= width/2) & (np.abs(delta[:, 1]) <= depth/2)
            near &= active & (lip[2] <= scene["max_gap"])
            acceleration = np.zeros_like(points)
            acceleration[:, 2] = -9810
            acceleration[near] += delta[near] * scene["attraction"]
            velocity[active] += acceleration[active] * dt
            velocity *= np.exp(-dt * 20)
            points[active] += velocity[active] * dt
            ground = points[:, 2] <= radius
            points[ground, 2] = radius
            velocity[ground] = 0
            captured = near & (points[:, 2] >= inlet[2] - radius)
            active[captured] = False
        frames.append(dict(lip=lip.tolist(), xyz=points.tolist(), active=active.tolist()))
    return frames


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("scene", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    scene = json.loads(args.scene.read_text(encoding="utf-8-sig"))
    frames = simulate(scene)
    args.output.write_text(json.dumps(frames), encoding="utf-8")
    print("frames", len(frames), "remaining", sum(frames[-1]["active"]))
