#!/usr/bin/env python3
"""Assemble a finished map Short from rendered frames and mixed audio.

Inputs:
    --frames DIR        frame sequence from render_driver.py (f0000.jpg ...)
    --narration FILE    joined narration WAV (lines already joined), OR
    --lines-dir DIR     folder of per-line WAVs (line01.wav, line02.wav ...);
                        each line is loudness-normalized with FFmpeg loudnorm
                        and then joined, so the voice level stays even
    --sfx FILE          optional pre-mixed sound-effects WAV
    --captions FILE     optional .ffilter from make_captions.py
    --out FILE          output MP4 (1080x1920, ~-14 LUFS)

Audio rules enforced here (see WORKFLOW.md sections 2, 8, 9):
    * every narration line normalized to the same loudness before joining
      (--lines-dir mode), so the voice never ramps up or down;
    * narration and SFX combined with amix normalize=0 (the default
      normalization progressively attenuates earlier inputs);
    * final master loudnorm to -14 LUFS integrated, true peak -1 dBTP.

Note: if you use --lines-dir, generate your word timings (words.json) from
the joined narration this script produces (--keep-joined), because the
per-line gaps set the cue times.

Example:
    python3 src/assemble.py --frames frames/ --lines-dir lines/ \
        --sfx sfx-mix.wav --captions captions.ffilter --out final.mp4
"""

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path


def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def frame_pattern(frames_dir: Path) -> str:
    for ext in ("jpg", "jpeg", "png"):
        if (frames_dir / f"f0000.{ext}").exists():
            return str(frames_dir / f"f%04d.{ext}")
    print(f"no f0000.jpg/png found in {frames_dir}", file=sys.stderr)
    raise SystemExit(1)


def join_lines(lines_dir: Path, work: Path, gap: float) -> Path:
    """Normalize each line with loudnorm, then join with fixed gaps."""
    lines = sorted(lines_dir.glob("line*.wav")) or sorted(lines_dir.glob("*.wav"))
    if not lines:
        print(f"no .wav lines found in {lines_dir}", file=sys.stderr)
        raise SystemExit(1)
    normalized = []
    for i, line in enumerate(lines):
        out = work / f"norm{i:02d}.wav"
        run(["ffmpeg", "-y", "-i", line,
             "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
             "-ar", "48000", out])
        normalized.append(out)
    listing = work / "concat.txt"
    entries = []
    for i, f in enumerate(normalized):
        entries.append(f"file '{f}'")
        if gap > 0 and i + 1 < len(normalized):
            silence = work / f"gap{i:02d}.wav"
            run(["ffmpeg", "-y", "-f", "lavfi",
                 "-i", "anullsrc=r=48000:cl=stereo",
                 "-t", str(gap), silence])
            entries.append(f"file '{silence}'")
    listing.write_text("\n".join(entries) + "\n", encoding="utf-8")
    joined = work / "narration_joined.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listing,
         "-c", "copy", joined])
    return joined


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frames", required=True, help="frames directory")
    ap.add_argument("--narration", default=None, help="joined narration WAV")
    ap.add_argument("--lines-dir", default=None,
                    help="per-line WAVs to normalize and join instead")
    ap.add_argument("--gap", type=float, default=0.15,
                    help="silence between lines in --lines-dir mode (s)")
    ap.add_argument("--keep-joined", default=None,
                    help="also save the joined narration to this path")
    ap.add_argument("--sfx", default=None, help="pre-mixed SFX WAV (optional)")
    ap.add_argument("--captions", default=None,
                    help=".ffilter file from make_captions.py (optional)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--out", required=True, help="output MP4")
    args = ap.parse_args()

    if bool(args.narration) == bool(args.lines_dir):
        print("give exactly one of --narration or --lines-dir", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        narration = (Path(args.narration) if args.narration
                     else join_lines(Path(args.lines_dir), work, args.gap))
        if args.keep_joined and args.lines_dir:
            run(["ffmpeg", "-y", "-i", narration, "-c", "copy",
                 args.keep_joined])

        # Video chain: exact 1080x1920, then the caption drawtext chain.
        vf = "scale=1080:1920:force_original_aspect_ratio=decrease," \
             "pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1"
        if args.captions:
            chain = Path(args.captions).read_text(encoding="utf-8").strip()
            chain = chain.replace("\n", "")
            vf = vf + "," + chain

        # Audio chain: amix with normalize=0, then master loudnorm.
        inputs = ["-framerate", str(args.fps), "-i",
                  frame_pattern(Path(args.frames)), "-i", narration]
        if args.sfx:
            inputs += ["-i", args.sfx]
            af = ("[1:a][2:a]amix=inputs=2:normalize=0:duration=first,"
                  "loudnorm=I=-14:TP=-1:LRA=11[a]")
        else:
            af = "[1:a]loudnorm=I=-14:TP=-1:LRA=11[a]"

        run(["ffmpeg", "-y", *inputs,
             "-filter_complex", f"[0:v]{vf}[v];{af}",
             "-map", "[v]", "-map", "[a]",
             "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
             "-pix_fmt", "yuv420p", "-r", str(args.fps),
             "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
             "-shortest", args.out])
    print("wrote", args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
