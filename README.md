# Map Animation Shorts

A Muse skill and pipeline for producing vertical (9:16) animated map explainer Shorts — a flat satellite map filling the frame, a travelling camera, country fills and flag fills that land exactly on the spoken word, word-by-word captions, and real sound effects cued to visible events.

**Made for Muse AI.** This repository is a [Muse](https://muse.ai) skill: install it as a Muse skill and Muse will follow the production rules in `SKILL.md` while using the code in `src/` to render each episode.

## What it does

- Turns one original story topic into a 40–60 second vertical map video (1080×1920).
- Flies a camera over a real satellite map so the framing changes with every narration line — the script is written as a journey through named places.
- Fills the subject country inside its exact border and cover-fits its flag to the whole shape, landing on the exact spoken word.
- Adds topic element icons only at their spoken beats — big, clear, and gone after 2–3 seconds — so every spoken event visibly happens on the map.
- Times captions word by word and verifies sync on the exact spoken-word frame before delivery.
- Runs a full-timeline QA pass: border probe, motion-density check, caption-strip check, loudness check.

## How to use

### As a Muse skill (recommended)

1. Clone this repository into your Muse skills directory.
2. Ask Muse for a map Short on a topic. Muse reads `SKILL.md`, scores hooks, writes the script as a journey, builds the scene, renders frames, mixes audio, and runs QA.

### Manually

Follow **[WORKFLOW.md](WORKFLOW.md)** — the complete step-by-step path from
topic to finished Short. In short:

1. Fetch satellite tiles for your region and stitch them:
   `python3 src/stitch_tiles.py --zoom 4 --out data/world-z4.jpg`
2. Copy `src/scene-template.html`, fill in its `CFG` block (camera keys,
   boundary polygons, fills, route, labels, element and counter cues — see
   `examples/scene-config.example.json` for the data shape). The template
   exposes `window.__ready` and `window.__render(t)`.
3. Render frames with the driver:
   `python3 src/render_driver.py --scene-url http://localhost:8931/scene.html --duration 50 --out frames/`
4. Generate captions from your word timings:
   `python3 src/make_captions.py --words words.json --out captions.ffilter`
5. Assemble frames, narration, captions, and sound effects, then run the
   QA probe:
   `python3 src/assemble.py --frames frames/ --lines-dir lines/ --sfx sfx-mix.wav --captions captions.ffilter --out final.mp4`
   `python3 src/border_probe.py --video final.mp4`

A complete worked example lives in
[`examples/coober-pedy/`](examples/coober-pedy/) — script, scene config with
camera keys and word-timed cues, and its own credits.

## Repository contents

- `SKILL.md` — the production rules Muse follows for every episode.
- `WORKFLOW.md` — the full step-by-step production workflow, including QA.
- `src/scene-template.html` — generic canvas scene: eased travelling camera
  with micro-drift, country/flag fills clipped to exact borders, route
  drawing with travelling route markers, spoken-window labels, element and
  counter cue hooks.
- `src/stitch_tiles.py` — fetches and stitches satellite tiles at build time.
- `src/render_driver.py` — renders scene frames with Playwright/Chromium.
- `src/make_captions.py` — builds the word-by-word caption filter
  (apostrophe-free, frame-shaved windows).
- `src/assemble.py` — final assembly: frames + narration + captions + SFX
  to a 1080×1920 MP4 at about −14 LUFS (per-line loudness normalization,
  `amix normalize=0`).
- `src/border_probe.py` — full-timeline QA probe for empty frame edges.
- `examples/scene-config.example.json` — example scene/camera/cue data shape.
- `examples/coober-pedy/` — a complete sample episode: script, scene
  config, and credits.

## Requirements

- Node.js (for scene tooling)
- Python 3 with [Playwright](https://playwright.dev/python/) (Chromium) and Pillow
- FFmpeg
- A text-to-speech voice of your choice, plus word-level timestamps for
  caption sync (for example [faster-whisper](https://github.com/SYSTRAN/faster-whisper))

## Credits

This repository contains only the author's own code and rules. The following third-party assets are **not included** and must be obtained from their sources under their own licences:

- Satellite imagery: [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) (Esri, Maxar, Earthstar Geographics) — tiles are fetched at build time by `src/stitch_tiles.py`, never bundled here.
- Country boundaries: [Natural Earth](https://www.naturalearthdata.com/) and [OpenStreetMap](https://www.openstreetmap.org/) contributors.
- Script method: the yt-script hook-scoring workflow from [Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill).
- Sound effects: use your own licensed library. Note that the Meta Oculus Audio Pack is CC BY 4.0 and requires attribution when used.

## Author

Nobiur Bhai — contact: nobiurrahman58@gmail.com
