#!/usr/bin/env python3
"""Fetch and stitch satellite map tiles into one image.

Tiles are downloaded at build time from Esri World Imagery (ArcGIS tile
order is /tile/{z}/{y}/{x}); no imagery is bundled with this repository.
Usage:
    python3 stitch_tiles.py --zoom 4 --out data/world-z4.jpg
    python3 stitch_tiles.py --zoom 7 --x0 60 --x1 71 --y0 40 --y1 51 --out data/region-z7.jpg
"""
import argparse
import io
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

BASE = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile"
HDR = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) map-stitch/1.0"}
TILE = 256


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zoom", type=int, required=True)
    ap.add_argument("--x0", type=int, default=None)
    ap.add_argument("--x1", type=int, default=None)
    ap.add_argument("--y0", type=int, default=None)
    ap.add_argument("--y1", type=int, default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tile-dir", default="data/tiles")
    args = ap.parse_args()

    z = args.zoom
    n = 2 ** z
    x0 = 0 if args.x0 is None else args.x0
    x1 = n - 1 if args.x1 is None else args.x1
    y0 = 0 if args.y0 is None else args.y0
    y1 = n - 1 if args.y1 is None else args.y1

    tdir = Path(args.tile_dir) / f"z{z}"
    tdir.mkdir(parents=True, exist_ok=True)

    def fetch(xy):
        x, y = xy
        p = tdir / f"z{z}_y{y}_x{x}.jpg"
        if p.exists() and p.stat().st_size > 1000:
            return True
        url = f"{BASE}/{z}/{y}/{x}"
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers=HDR)
                data = urllib.request.urlopen(req, timeout=30).read()
                Image.open(io.BytesIO(data)).verify()
                p.write_bytes(data)
                return True
            except Exception:
                if attempt == 2:
                    return False
                time.sleep(1.5)

    jobs = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    with ThreadPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(fetch, jobs))
    print(f"z{z}: {sum(res)}/{len(jobs)} tiles ok")
    if not all(res):
        sys.exit(1)

    w = (x1 - x0 + 1) * TILE
    h = (y1 - y0 + 1) * TILE
    canvas = Image.new("RGB", (w, h))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            canvas.paste(Image.open(tdir / f"z{z}_y{y}_x{x}.jpg"),
                         ((x - x0) * TILE, (y - y0) * TILE))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, quality=90)
    print(f"stitched {w}x{h} -> {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
