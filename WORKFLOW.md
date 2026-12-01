# Workflow — from topic to finished Short

This is the complete production path for one 40–60 second vertical map Short
(1080×1920). Follow it top to bottom; `SKILL.md` holds the quality rules that
apply at every step.

**Made for Muse AI.** This workflow is designed to be run by Muse (Muse)
using the code in `src/`, but every step also works manually.

## 0. What you must obtain yourself (never bundled here)

This repository contains only the author's own code and text. The following
come from their own sources, under their own licences:

| Need | Source |
|---|---|
| Script method (hook scoring) | [Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill) — the yt-script workflow |
| Satellite imagery | [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9) (Esri, Maxar, Earthstar Geographics) — fetched at build time by `src/stitch_tiles.py` |
| Country boundaries | [Natural Earth](https://www.naturalearthdata.com/) (public domain) or [OpenStreetMap](https://www.openstreetmap.org/) contributors (ODbL) |
| Word timestamps | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT) |
| Sound effects | Your own licensed library. CC0 sources are preferred; the Meta Oculus Audio Pack is CC BY 4.0 and **requires attribution** in the video description when used |
| Fonts | Any font you are licensed to use; the template defaults to system sans-serif so no font file is required |

## 1. Topic and script

1. Pick **one original story topic** — a single named place or event with one
   story turn (a disappearance, a survival feat, an impossible journey, a
   natural mystery, a border oddity). Avoid same-type enumeration topics
   (counts of countries/provinces/islands) unless explicitly ordered.
2. Verify every fact against reliable sources (encyclopedias, official
   statistics, primary references) and keep a `sources.md` per episode.
3. Write the script with the linked yt-script method: draft five hooks, score
   them, and choose one scoring 60 or higher where possible. Then write the
   spoken script with retention beats.
4. Shape the script as a **journey through named places** so the camera always
   has a new place to fly to. Target about 135–145 words for 40–60 seconds at
   a normal speaking pace.
5. Structure: hook in the first line, one retention device carried through the
   middle (a counter, a gauge, a visible state that changes), a comment
   question mid-video, and a direct comment question at the end.

## 2. Voice

1. Record or synthesize narration **one line at a time** with any
   text-to-speech voice you are licensed to use.
2. Keep the pace natural (1×). If a line runs long, shorten the script — do
   not speed the voice up.
3. Normalize every line to the same loudness before assembly (for example
   with FFmpeg `loudnorm` per line), so the voice level never ramps up or
   down across the video.
4. Join the lines with short, consistent gaps and keep a per-line start-time
   list; the scene keys and cues are built from these times.

## 3. Word timings

1. Run faster-whisper over the joined narration to get word-level timestamps
   (`words.json`: each word with start, end, and line index).
2. From `words.json`, build the cue list: every visual event (fill, label,
   counter, route arrival, element appearance) is keyed to the **start time of
   its spoken word**. Nothing appears before or after its word.

## 4. Map data

1. Build the satellite base with `src/stitch_tiles.py`:
   - a world low-zoom stitch (e.g. zoom 4) as the underlay;
   - one or more regional stitches (higher zoom) for the episode's area.
   Tiles are fetched from Esri World Imagery at build time and stitched
   locally; credit "Satellite imagery: Esri World Imagery" in the video
   description.
2. Get boundary polygons from Natural Earth or OpenStreetMap for every
   country/place the script names. Simplify the polygons lightly so the
   scene stays fast, and keep them in your episode config as coordinate
   rings — do not redistribute third-party datasets you are not licensed to
   share.
3. Prepare flag artwork as simple code-drawn shapes (stripes/fields) or your
   own licensed images. Flags are drawn cover-fit inside the country shape,
   never as small corner icons.

## 5. Scene

1. Start from `src/scene-template.html` and fill in its `CFG` block (see
   `examples/scene-config.example.json` for the shape of the data):
   - `stitches` — base images with their lon/lat bounds;
   - `keys` — camera keys `[time, lon, lat, span]`; one key per narration
     beat, arriving at each spoken place exactly on its word;
   - `polys` — boundary rings per country key;
   - `fills` — which country fills/flag-fills at which cue time;
   - `route` — ordered waypoints the route line draws through;
   - `labels` — place labels with their spoken windows (2–3 s each);
   - `elements` — topic element icons `{icon, lon, lat, t0, t1}` shown only
     at their spoken beats (2–3 s each, then gone);
   - `counters` — rolling counters `{label, from, to, t0, t1, lon, lat}`
     counting while their number is spoken.
2. Camera behaviour is built into the template: eased reframes between keys,
   a slow push-in during holds, and a constant micro-drift (span × 0.012) so
   the frame never sits still. Keep spans wide enough that elements never
   crowd; clamp the view inside the world stitch so no empty bands appear.
3. Elements appear **beside** the spoken place (never covering a flag fill),
   big and clear, spread out with no clutter, and leave after 2–3 seconds;
   route markers keep travelling while the route beat plays.
4. One text element at a time; plain white text, no boxes, no glow. Labels
   appear only while their place is spoken, then leave.

## 6. Render frames

1. Serve the scene folder over local HTTP and render with the driver:

   ```bash
   python3 src/render_driver.py --scene-url http://localhost:8931/scene.html --duration 50 --out frames/
   ```

   The driver waits for `window.__ready`, then calls `window.__render(t)`
   for each frame at 30 fps and saves PNG frames.
2. Render a few spot frames first and eyeball them (framing, fill shape,
   element placement) before committing to the full render.

## 7. Captions

1. Generate the caption filter from `words.json`:

   ```bash
   python3 src/make_captions.py --words words.json --out captions.ffilter
   ```

2. The generator enforces two hard rules:
   - **Apostrophe-free text** — apostrophes break FFmpeg `drawtext` parsing,
     so they are removed from caption text (write "do not", not "don't",
     in the script where possible).
   - **One frame shaved off every chained window end** — `between()` is
     inclusive, so without the shave two captions double-draw for one frame
     at every boundary.
3. Captions sit low in the frame, word by word, plain white, no box, no glow.

## 8. Sound

1. Use **real recorded sound effects** from your licensed library — never
   synthesized tones. Prefer CC0; if you use Meta Oculus Audio Pack sounds
   (CC BY 4.0), put the attribution in the video description.
2. Cue every sound to a visible event: a fill landing, a counter ticking, a
   route arriving, an element popping in. Layer several quiet sounds per beat
   rather than one loud one.
3. Mix with FFmpeg `amix` using `normalize=0` (the default normalization
   progressively attenuates earlier inputs and makes the voice ramp).
4. Master to about **−14 LUFS** integrated, true peak at or below −1 dBTP,
   with per-line voice loudness spread within ~1.5 dB.

## 9. Assembly

1. Assemble with `src/assemble.py` — it encodes the frames to 1080×1920
   video, burns in the caption filter, mixes narration and SFX with
   `amix normalize=0`, and masters the audio to about −14 LUFS:

   ```bash
   python3 src/assemble.py --frames frames/ --lines-dir lines/ \
     --sfx sfx-mix.wav --captions captions.ffilter --out final.mp4
   ```

   With `--lines-dir`, each narration line is loudness-normalized before
   joining (section 2); generate your word timings from the joined file
   (`--keep-joined`) so cue times match. With `--narration`, pass an
   already-joined WAV instead.
2. Export a high-quality 1080×1920 master. A light encode is only a chat
   preview, never the final file.

A complete worked example of the data this workflow consumes — script,
camera keys, word-timed cues, counters, and elements — is in
`examples/coober-pedy/`.

## 10. QA — all of it, every time

1. **Exact-word sync:** extract a frame from the *final* MP4 at each cue
   word's exact start time. The fill/label/arrival must already be visible;
   an offset of more than 1–2 frames is a fail — fix and re-render.
2. **Place-change audit:** extract a frame every ~2 seconds across the whole
   timeline. Every frame must show a visibly different place or framing than
   the previous one; internal motion on one view is not enough.
3. **First-12-seconds audit:** the opening must already carry hook events —
   region fill or first flag fill within the first seconds, camera travelling,
   no single place held longer than ~3 seconds.
4. **Border probe:** `python3 src/border_probe.py --video final.mp4` — flags
   any frame whose border matches the scene background (empty bands). Visually
   confirm flagged frames are full-bleed ocean, not empty edges.
5. **Motion density:** no near-static stretch longer than ~1.5 s anywhere.
6. **Captions:** check caption strips from the final MP4 (a clean FFmpeg exit
   code does not prove the text drew correctly), including mid-window frames
   for overlaps.
7. **Audio:** integrated loudness ≈ −14 LUFS, true peak ≤ −1 dBTP, no silence
   gaps over ~0.8 s, even voice level from first line to last.
8. **Phone-size preview:** view the master at phone size; text and elements
   must stay large and readable.

## 11. Publish pack

For each episode keep an upload pack next to the master: title, description
(with the Esri imagery credit and any CC BY sound attribution), hashtags, and
a pinned comment question. Publish only when the channel owner says so.
