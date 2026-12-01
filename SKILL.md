# Map Animation Shorts — a Muse skill

**This skill is made for Muse AI.** It is a Muse skill: Muse reads these rules and follows them while producing each video with the code in `src/`.

## Approve one original topic before production

- Get the hook, the middle, and the ending approved before rendering any frames.
- Build one original single topic that has not been covered to death.
- Do not use a "most" countdown format unless explicitly ordered.
- When asked for ideas, offer a small slate across many story categories with a score for each topic and one clear pick — never a slate from one narrow category alone.
- Treat categories as story mechanisms rather than geography alone: two topics in different places still count as the same type when both only enumerate a group.
- Do not offer enumeration topics built from counts of countries, provinces, islands, emirates, or regions, and do not offer repeated flag-fill collections, unless explicitly ordered.
- Give every slate item one named place or event and one story turn, such as a disappearance, a survival feat, an impossible journey, a natural mystery, or a border oddity.
- Write every script with a hook-scoring method (score five hooks before choosing one) and aim for a chosen hook score of 60 or higher.
- Show the central change visibly on screen in the first few seconds.
- Carry one retention device through the middle, such as a draining gauge, a counting figure, or a visible state that changes over time.
- End with a direct question that invites a comment.
- Start fast: the hook at once, the camera already moving from frame one.
- Write the script as a journey through named places so the camera always has a new place to fly to as the narration moves.

## Build the flat map grammar

- Fill the whole frame with a flat satellite map and fly the camera over it with continuous movement. No 3D globe, no slideshow of hard cuts.
- Use real satellite imagery for the named place and real boundaries (OpenStreetMap or Natural Earth); never substitute a generic or random place.
- Keep distant country-level framing as the default and zoom moderately so the map look stays intact and elements never crowd into one small area.
- Build with a canvas-2D layered stitch engine: a world low-zoom stitch as underlay plus regional stitches on top; render frames with Playwright/Chromium.
- Reframe on every narration line with a fast eased snap reframe; keep no near-static hold longer than about 5 seconds.
- Keep micro-drift always on (span × 0.012) and clamp spans so the view stays inside the world stitch with no empty bands at the frame edges.
- Swing spans widely between lines; add marching markers, a moving subject, counters, staggered fills, and route pulses.
- Fill the subject country at 80% opacity clipped exactly inside its polygon, with no spill outside its shape.
- Cover-fit the country flag to the whole country shape in the same clip at alpha about 0.8; never shrink the flag to a small corner icon.
- Use a clean flag fill only — never trace the border with racing or jittery dashed lines.
- Give secondary countries only a muted white fill at 0.16 plus a pin.
- Place counters and labels beside a filled area, never on top of it.
- Add topic element icons (emoji-type elements for the spoken object — a volcano, a ship, a house) only when the narration needs them: each element appears big and clear exactly on its spoken word, stays 2–3 seconds, then leaves; never keep elements on screen constantly.
- Spread elements out across the frame with no clutter; show one element moment at a time beside the spoken place, never covering a flag fill.
- Keep every vehicle, route, and moving subject moving for the whole beat it belongs to.
- Show only one text element on screen at a time; show a place label only while its name is spoken (2–3 seconds), then remove it.
- Place captions low on the frame, timed word by word to word timestamps, so a caption never appears before or after its speech.
- Use clean white text with no box behind it and no glow; use no glow on the map.
- Keep caption text apostrophe-free for FFmpeg drawtext rendering, add `expansion=none`, and shave one frame off the end of each chained caption window (the `between()` test is inclusive).
- Give every element clear motion (pop in on its word, gentle float, fade out) and keep route markers travelling while a route beat plays.
- Make every spoken event visibly happen on the map at the moment it is spoken.
- Plan a big scene change about every 4 seconds and check the middle of the video for a dead stretch.

## Open with a hook in the first seconds

- Fill the subject region or country visibly from frame one or within the first seconds.
- Open with a true drone-shot zoom descending toward the subject while the camera is already travelling.
- Let any opening clouds pass away as the zoom descends; never leave clouds hanging after the descent.
- Land the first flag fill inside the first seconds.
- Change the place on screen as the narration changes place during the opening; never hold one place for the first 12 seconds while the narration moves on.

## Keep voice pace and sound real

- Run narration at normal 1× pace; trim the script to about 135–145 words for a 40–60 second video (about 150 words per minute).
- Normalise every narration line to one loudness target before assembly and use `normalize=0` on every FFmpeg `amix` (the default causes a loudness ramp).
- Place a distinct real collected sound file at the exact visual event it belongs to, frame by frame — never generic synthesized sounds.
- Prefer CC0 sound files; treat the Meta Oculus Audio Pack as CC BY 4.0 and add its credit line to the video description when any Oculus file is used.
- Keep the voice dominant; measure final loudness near −14 LUFS with per-line spread of about 1.5 dB or less.

## Prove sync before delivery

- Build a cue list from word timestamps before the final render: one entry per spoken place, country, number, and event.
- Extract the frame at the exact spoken-word timestamp for every cue and verify the fill, label, element arrival, camera framing, and counter on that exact frame — never on a nearby frame.
- Record each cue's frame offset; any cue landing more than one frame from its spoken word fails and needs a fix and recheck.
- Check consecutive frames across every beat: element, vehicle, route-marker, and camera positions must keep changing.
- Audit the first 12 seconds separately: region fill, drone zoom, passing clouds, first flag fill, and place changes must all land while the opening narration plays.
- Probe frames across the whole timeline about every 0.75 seconds and flag any frame where more than 8% of sampled border pixels match the scene background colour.
- Treat spot-frame checks as insufficient proof of full-bleed framing or sync.
- Check caption strips taken from the final MP4, not just a clean render return code; check mid-window frames for real overlaps and boundary frames separately for the one-frame double-draw artifact.
- Preview every scene at phone size before delivery.
- Fix any failed check, re-render, and repeat the exact-frame checks for the affected cues.
- Claim sync was checked only after the exact-frame cue checks pass; name any cue that still fails.
- Render the master at 1080×1920 high quality; label any light encode as a preview only.
