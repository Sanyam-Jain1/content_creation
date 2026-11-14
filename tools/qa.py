#!/usr/bin/env python3
"""Pre-post check for a finished reel: specs, loudness, dead spots, and a contact sheet to LOOK at.

    python3 tools/qa.py reel.mp4                      # specs + checks + sheet next to the file
    python3 tools/qa.py reel.mp4 --times 0,1.5,3,10   # sheet at exact seconds
    python3 tools/qa.py reel.mp4 --stt hi             # also transcribe (catches mispronunciations, music vocals)
    python3 tools/qa.py reel.mp4 --sheet out.png --n 18

Exit code 1 if a hard check fails. Always open the sheet: specs cannot tell you that a
caption covers a face or that the first frame is boring.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def sh(args):
    return subprocess.run(args, capture_output=True, text=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--times", help="comma-separated seconds for the sheet")
    ap.add_argument("--n", type=int, default=12, help="frames on the sheet when --times is not given")
    ap.add_argument("--sheet", help="where to write the contact sheet (default: <video>.sheet.png)")
    ap.add_argument("--stt", help="language for a transcript check (en, hi, auto)")
    a = ap.parse_args()
    v = Path(a.video)
    info = json.loads(sh(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(v)]).stdout)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    au = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    num, den = map(int, vs["r_frame_rate"].split("/"))
    fps = num / den
    log = sh(["ffmpeg", "-hide_banner", "-i", str(v), "-vf", "blackdetect=d=0.3:pix_th=0.08,freezedetect=n=-55dB:d=2.5",
              "-af", "ebur128=peak=true,silencedetect=noise=-45dB:d=1.2", "-f", "null", "-"]).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)
    black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)
    freeze = re.findall(r"freeze_start: ([\d.]+)", log)
    quiet = re.findall(r"silence_start: ([\d.]+)", log)

    rows, bad = [], False

    def check(name, value, ok, hard=True):
        nonlocal bad
        rows.append(f"  {'ok ' if ok else 'FAIL' if hard else 'warn'} {name:<12} {value}")
        bad |= (not ok) and hard

    check("size", f"{vs['width']}x{vs['height']}", (vs["width"], vs["height"]) == (1080, 1920))
    check("fps", f"{fps:.2f}", 29.9 <= fps <= 60.1)
    check("video", vs["codec_name"] + " " + vs.get("pix_fmt", ""), vs["codec_name"] == "h264" and vs.get("pix_fmt") == "yuv420p")
    check("audio", f"{au['codec_name']} {au['sample_rate']} Hz" if au else "none", bool(au) and au["codec_name"] == "aac")
    check("duration", f"{dur:.1f}s", 5 <= dur <= 90, hard=False)
    if lufs:
        check("loudness", f"{lufs[-1]} LUFS (target -14)", -16 <= float(lufs[-1]) <= -12.5)
    if peak:
        check("true peak", f"{peak[-1]} dBFS", float(peak[-1]) <= -0.5, hard=False)
    check("black", ", ".join(f"{float(s):.1f}-{float(e):.1f}s" for s, e in black) or "none", not black, hard=False)
    check("frozen >2.5s", ", ".join(f"{float(s):.1f}s" for s in freeze) or "none", not freeze, hard=False)
    check("silent >1.2s", ", ".join(f"{float(s):.1f}s" for s in quiet) or "none", not [q for q in quiet if float(q) < dur - 3], hard=False)
    check("size on disk", f"{v.stat().st_size / 1e6:.1f} MB", v.stat().st_size < 100e6, hard=False)
    print(f"{v.name}")
    print("\n".join(rows))

    times = [float(t) for t in a.times.split(",")] if a.times else [0.0, 0.5, 1.5, 3.0] + [dur * (i + 1) / (a.n - 3) for i in range(a.n - 4)]
    times = [min(t, dur - 0.05) for t in times]
    tw, th = 270, 480
    cols = min(6, len(times))
    sheet = Image.new("RGB", (cols * tw, ((len(times) + cols - 1) // cols) * th), "white")
    for i, t in enumerate(times):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(v), "-frames:v", "1", "-vf", f"scale={tw}:{th}:force_original_aspect_ratio=decrease,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        if len(raw) != tw * th * 3:
            continue
        im = Image.frombytes("RGB", (tw, th), raw)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 62, 16], fill="black")
        d.text((3, 2), f"{t:.1f}s", fill="white")
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    out = Path(a.sheet) if a.sheet else v.with_suffix(".sheet.png")
    sheet.save(out)
    print(f"  sheet        {out}  (open it: first frame, caption overlaps, safe zones)")
    if a.stt:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import stt
        segs, lang = stt.transcribe(v, a.stt)
        print(f"  transcript ({lang}):")
        for s in segs:
            print(f"    {s['start']:6.1f}  {s['text']}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
