# Sample episode — Coober Pedy

A complete worked example for the Map Animation Shorts skill: the town in
South Australia where about half the residents live underground to escape
the desert heat. It shows how a finished episode's data is shaped — script,
camera journey, word-timed cues, counters, and topic elements — with no
imagery or audio bundled.

**Made for Muse AI.** This sample is part of a Muse skill; Muse can
rebuild this episode end to end from these files, or use them as the pattern
for a new topic.

## What is here

- `script.md` — the 14-line spoken script with its hook score and
  retention beats.
- `scene-config.json` — the episode data: one camera key per narration
  beat, the Australia flag-fill cue, the Adelaide → Coober Pedy route,
  temperature counters (50 °C surface, steady 24 °C underground), place
  labels with their spoken windows, and element cues (sun, house, church,
  pickaxe, opal gem) keyed to their spoken words.

## How to run it

Follow `../../WORKFLOW.md` with this sample's data:

1. Verify the facts and write/confirm the script (already done here).
2. Record the narration line by line with your own licensed voice, keeping
   a natural 1× pace, and normalize each line to the same loudness.
3. Get word timings with faster-whisper and re-key every cue in
   `scene-config.json` to your voice's exact word start times (the times
   shipped here match the reference production's voice).
4. Fetch the satellite stitches and boundary polygons from the sources in
   the Credits below; build the scene from `../../src/scene-template.html`
   using this config's camera keys, fills, route, labels, elements, and
   counters.
5. Render frames, generate captions, mix your licensed sound effects, and
   assemble the final MP4 (see the workflow's assembly step).
6. Run the full QA pass, including exact-word-frame sync checks.

## Credits

Everything in this sample folder is the author's own writing and data.
The episode's external sources are credited and linked here; none of their
material is included in this repository:

- Facts verified against [Wikipedia — Coober Pedy](https://en.wikipedia.org/wiki/Coober_Pedy),
  [Britannica — Coober Pedy](https://www.britannica.com/place/Coober-Pedy),
  and [Frommer's — Coober Pedy](https://www.frommers.com/destinations/coober-pedy/).
- Satellite imagery: [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)
  (Esri, Maxar, Earthstar Geographics) — fetched at build time, never bundled.
- Country boundaries: [Natural Earth](https://www.naturalearthdata.com/) and
  [OpenStreetMap](https://www.openstreetmap.org/) contributors.
- Script method: the yt-script hook-scoring workflow from
  [Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill).
- Sound effects: use your own licensed library. The Meta Oculus Audio Pack
  is CC BY 4.0 and requires attribution in the video description when used.
