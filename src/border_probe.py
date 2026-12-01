#!/usr/bin/env python3
"""Full-bleed QA probe: flag frames whose border matches the background.

Extracts frames every --step seconds from a video and checks whether the
border pixels match the scene background colour. A frame is a violation
when more than --threshold (default 8%) of sampled border pixels match,
which usually means the map does not fill the frame (empty bands).

Usage:
    python3 border_probe.py --video final.mp4 [--step 0.75]
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image


def probe(video, step, threshold):
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", video,
             "-vf", f"fps=1/{step}", f"{td}/p%04d.png"], check=True)
        frames = sorted(Path(td).glob("p*.png"))
        if not frames:
            print("no frames extracted")
            return 1
        bad = []
        for i, f in enumerate(frames):
            img = Image.open(f).convert("RGB")
            w, h = img.size
            px = img.load()
            # Background estimate: the corner pixel colour.
            bg = px[2, 2]
            border = []
            for x in range(0, w, 8):
                border.append(px[x, 2])
                border.append(px[x, h - 3])
            for y in range(0, h, 8):
                border.append(px[2, y])
                border.append(px[w - 3, y])
            match = sum(1 for c in border
                        if sum(abs(a - b) for a, b in zip(c, bg)) < 24)
            frac = match / len(border)
            if frac > threshold:
                bad.append((round(i * step, 2), round(frac, 3)))
        print(f"probed {len(frames)} frames, {len(bad)} violations")
        for t, frac in bad:
            print(f"  t={t}s border-match={frac}")
        return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--step", type=float, default=0.75)
    ap.add_argument("--threshold", type=float, default=0.08)
    args = ap.parse_args()
    sys.exit(probe(args.video, args.step, args.threshold))


if __name__ == "__main__":
    main()
