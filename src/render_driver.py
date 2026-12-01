#!/usr/bin/env python3
"""Playwright frame driver for map-animation scenes.

The scene page must expose:
    window.__ready === true      (when assets are loaded)
    window.__render(t) -> data URL of the frame at time t (seconds)

Modes:
    spots  render a few probe frames listed in the scene config
    full   render every frame at --fps for --duration seconds

Usage:
    python3 render_driver.py --scene-url http://localhost:8931/scene.html \
        --mode full --duration 50 --fps 30 --out frames/
"""
import argparse
import base64
import json
import time
from pathlib import Path

from playwright.sync_api import sync_playwright


def save(data_url, path):
    raw = base64.b64decode(data_url.split(",", 1)[1])
    path.write_bytes(raw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scene-url", required=True)
    ap.add_argument("--mode", choices=["spots", "full"], default="full")
    ap.add_argument("--duration", type=float, default=50.0)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--config", default=None,
                    help="scene-config.json with spot_times for spots mode")
    ap.add_argument("--out", default="frames")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    spots = []
    if args.config:
        cfg = json.loads(Path(args.config).read_text())
        spots = cfg.get("spot_times", [])

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=[
            "--use-angle=swiftshader-webgl", "--enable-unsafe-swiftshader",
            "--disable-gpu-sandbox", "--no-sandbox"])
        page = browser.new_page(viewport={"width": args.width,
                                          "height": args.height})
        page.on("console", lambda m: print("CONSOLE:", m.type, m.text[:200],
                                           flush=True))
        page.on("pageerror", lambda e: print("PAGEERROR:", str(e)[:300],
                                             flush=True))
        page.goto(args.scene_url, wait_until="load")
        page.wait_for_function("window.__ready === true", timeout=120000)
        print("scene ready", flush=True)

        if args.mode == "spots":
            for t in spots:
                data = page.evaluate(f"window.__render({t})")
                f = out / f"spot_t{t}.jpg"
                save(data, f)
                print("SPOT", f, flush=True)
        else:
            total = round(args.duration * args.fps)
            t_start = time.time()
            for i in range(total):
                t = i / args.fps
                data = page.evaluate(f"window.__render({t})")
                save(data, out / f"f{i:04d}.jpg")
                if (i + 1) % 120 == 0:
                    el = time.time() - t_start
                    print(f"frame {i + 1}/{total} ({el:.0f}s elapsed, "
                          f"{el / (i + 1):.2f}s/frame)", flush=True)
            print("ALL FRAMES DONE", total, flush=True)
        browser.close()


if __name__ == "__main__":
    main()
