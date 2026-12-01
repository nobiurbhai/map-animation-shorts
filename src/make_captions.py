#!/usr/bin/env python3
"""Generate an FFmpeg drawtext caption filter from word timings.

Input:  words.json — a list of {"w": word, "s": start, "e": end, "line": n}
        (for example from a faster-whisper pass over the narration).
Output: a filter file with one drawtext per caption chunk, ready to pass to
        ffmpeg -filter_complex_script or to splice into a filter graph.

Two hard rules are enforced here:

1. Apostrophe-free text. An apostrophe inside a drawtext text='...' value
   breaks FFmpeg filtergraph parsing, so apostrophes are removed from the
   caption text. Prefer writing the script without contractions ("do not",
   not "don't") so the captions match the speech.

2. One frame shaved off every chained window end. FFmpeg's between() is
   inclusive, so when one caption ends exactly where the next begins, both
   draw for a single frame. Each window end is reduced by 1/fps to prevent
   the double-draw.
"""

import argparse
import json
import sys

FRAME_SHAVE = 1.0 / 30.0  # one frame at 30 fps


def clean(text: str) -> str:
    text = text.replace("'", "").replace("’", "")
    text = text.replace("\\", " ").replace(":", " ").replace("%", "%%")
    return " ".join(text.split())


def esc(text: str) -> str:
    assert "'" not in text, "caption text must be apostrophe-free"
    return text.replace("'", "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--words", required=True, help="words.json from your timing pass")
    ap.add_argument("--out", required=True, help="output .ffilter file")
    ap.add_argument("--chunk", type=int, default=4, help="words per caption chunk")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--fontsize", type=int, default=46)
    ap.add_argument("--y", type=int, default=1660, help="caption baseline y (1080x1920)")
    ap.add_argument("--fontfile", default="", help="optional font file path you are licensed to use")
    args = ap.parse_args()

    with open(args.words, encoding="utf-8") as f:
        words = json.load(f)
    if not words:
        print("no words in input", file=sys.stderr)
        return 1

    shave = 1.0 / args.fps
    chunks = []
    current_line = None
    group = []
    for w in words:
        if w.get("line") != current_line or len(group) >= args.chunk:
            if group:
                chunks.append(group)
            group = []
            current_line = w.get("line")
        group.append(w)
    if group:
        chunks.append(group)

    font = f"fontfile={args.fontfile}:" if args.fontfile else ""
    filters = []
    for i, group in enumerate(chunks):
        text = esc(clean(" ".join(w["w"] for w in group)))
        start = float(group[0]["s"])
        end = float(group[-1]["e"])
        if i + 1 < len(chunks):
            end = min(end, float(chunks[i + 1][0]["s"]))
        end = max(start + 0.01, end - shave)
        filters.append(
            f"drawtext={font}text='{text}':expansion=none:fontsize={args.fontsize}:"
            f"fontcolor=white:borderw=2:bordercolor=black@0.55:"
            f"x=(w-text_w)/2:y={args.y}:enable='between(t,{start:.3f},{end:.3f})'"
        )

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(",\n".join(filters) + "\n")
    print(f"wrote {len(filters)} caption chunks to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
