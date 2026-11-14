#!/usr/bin/env python3
"""Burn word-by-word "reel" captions onto any video (talking head, screen recording, gameplay).

    python3 tools/autocaption.py in.mp4 out.mp4                    # transcribe + burn
    python3 tools/autocaption.py in.mp4 out.mp4 --lang hi --text "Hinglish words in Latin script ..."
    python3 tools/autocaption.py in.mp4 out.mp4 --words w.json     # reuse timings from tools/stt.py --json
    python3 tools/autocaption.py in.mp4 out.mp4 --emph paisa,scam --y 0.72 --size 0.05

Style matches the animated reels: Montserrat Black, caps, thick outline, 1-3 words at a time,
the spoken word in yellow, --emph words in red. --text replaces the transcript's words but
keeps its timings (word counts must match, else times are spread by word length).
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "what_if" / "assets" / "fonts"
sys.path.insert(0, str(Path(__file__).resolve().parent))


def probe(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])


def retext(words, text):
    cap = text.split()
    if len(cap) == len(words):
        return [dict(w, text=c) for w, c in zip(words, cap)]
    print(f"! --text has {len(cap)} words, audio has {len(words)}: spreading timings by word length", file=sys.stderr)
    t0, t1 = words[0]["start"], words[-1]["end"]
    wts = [len(re.sub(r"\W", "", c)) + 1 for c in cap]
    tot, acc, out = sum(wts), 0, []
    for c, wt in zip(cap, wts):
        a = t0 + (t1 - t0) * acc / tot
        acc += wt
        out.append({"text": c, "start": a, "end": t0 + (t1 - t0) * acc / tot})
    return out


def chunks(words, max_words=3, max_gap=0.6):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if len(cur) >= max_words or re.search(r"[.,!?;:…।]$", w["text"]) or nxt is None or nxt["start"] - w["end"] > max_gap \
                or (len(cur) >= 2 and len(nxt["text"]) > 8):
            out.append(cur)
            cur = []
    return out


def ts(t):
    t = max(0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02}:{s:05.2f}"


def ass(words, w, h, y=0.74, size=0.048, emph=()):
    fs = int(h * size)
    norm = lambda s: re.sub(r"[^\w']", "", s.lower())
    emph = {norm(e) for e in emph}
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: cap,Montserrat Black,{fs},&H00FFFFFF,&H00221B1D,&H80000000,-1,1,{max(3, fs // 9)},{max(1, fs // 30)},5,40,40,0

[Events]
Format: Layer, Start, End, Style, Text
"""
    ev = []
    for c in chunks(words):
        for i, cw in enumerate(c):  # one event per spoken word: that word is highlighted
            st = cw["start"] if i else c[0]["start"] - 0.05
            en = c[i + 1]["start"] if i + 1 < len(c) else c[-1]["end"] + 0.12
            parts = []
            for j, x in enumerate(c):
                t = x["text"].upper().replace("{", "(").replace("}", ")")
                col = "&H3D4DFF&" if norm(x["text"]) in emph else "&H3FD2FF&" if j == i else "&HFFFFFF&"
                parts.append(f"{{\\c{col}}}{t}")
            popin = "{\\fscx80\\fscy80\\t(0,90,\\fscx100\\fscy100)}" if i == 0 else ""
            ev.append(f"Dialogue: 0,{ts(st)},{ts(en)},cap,{{\\pos({w // 2},{int(h * y)})}}{popin}{' '.join(parts)}")
    return head + "\n".join(ev) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--lang", default="auto")
    ap.add_argument("--model", default="small")
    ap.add_argument("--words", help="JSON from tools/stt.py --json (skips transcription)")
    ap.add_argument("--text", help="caption text to show instead of the transcript (same word order)")
    ap.add_argument("--emph", default="", help="comma-separated words to colour red")
    ap.add_argument("--y", type=float, default=0.74, help="vertical position, 0 top .. 1 bottom")
    ap.add_argument("--size", type=float, default=0.048, help="font size as a fraction of video height")
    a = ap.parse_args()
    if a.words:
        segs = json.load(open(a.words))["segments"]
    else:
        import stt
        segs, _ = stt.transcribe(a.src, a.lang, a.model)
    words = [w for s in segs for w in s["words"] if w["text"]]
    if not words:
        sys.exit("no speech found")
    if a.text:
        words = retext(words, a.text)
    w, h = probe(a.src)
    with tempfile.TemporaryDirectory() as d:
        sub = Path(d) / "cap.ass"
        sub.write_text(ass(words, w, h, a.y, a.size, [e for e in a.emph.split(",") if e]))
        esc = str(sub).replace(":", "\\:")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.src, "-vf", f"ass='{esc}':fontsdir='{FONTS}'",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy",
                        "-movflags", "+faststart", a.dst], check=True)
    print(f"wrote {a.dst} ({len(words)} words, {len(chunks(words))} caption cards)")


if __name__ == "__main__":
    main()
