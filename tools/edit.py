#!/usr/bin/env python3
"""Everyday short-form edits with ffmpeg. Every command writes a new file.

    python3 tools/edit.py clip IN OUT --start 12.5 --end 41         # frame-accurate cut
    python3 tools/edit.py tighten IN OUT [--db -35] [--min 0.45] [--pad 0.08]   # remove silences / dead air
    python3 tools/edit.py reframe IN OUT [--mode blur|crop] [--x 0.5]          # any shape -> 1080x1920
    python3 tools/edit.py speed IN OUT --x 1.15                      # faster, pitch kept
    python3 tools/edit.py hook IN OUT --text "LINE ONE|LINE TWO" [--dur 3]     # on-screen hook title
    python3 tools/edit.py music IN OUT --track bed.mp3 [--gain 0.18]           # music bed, ducked under speech
    python3 tools/edit.py join OUT a.mp4 b.mp4 ...                   # concatenate (re-encodes to one format)
    python3 tools/edit.py finish IN OUT                              # 1080x1920, 30 fps, H.264/AAC, -14 LUFS, faststart

Typical talking-head pass: clip -> tighten -> reframe -> autocaption.py -> hook -> finish.
"""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT_FUN = ROOT / "what_if" / "assets" / "fonts" / "LuckiestGuy-Regular.ttf"
V = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p"]
A = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"]


def run(args, **kw):
    return subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + [str(a) for a in args], check=True, **kw)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout.strip())


def has_audio(p):
    return bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(p)],
                               capture_output=True, text=True).stdout.strip())


def clip(a):
    run(["-ss", a.start, "-to", a.end, "-i", a.src] + V + A + ["-movflags", "+faststart", a.dst])


def silences(src, db, mn):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", f"silencedetect=noise={db}dB:d={mn}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en + [dur(src)] * (len(st) - len(en))))


def tighten(a):
    total = dur(a.src)
    keep, t = [], 0.0
    for s, e in silences(a.src, a.db, a.min):
        if s + a.pad > t:
            keep.append((t, min(total, s + a.pad)))
        t = max(t, e - a.pad)
    if t < total:
        keep.append((t, total))
    keep = [(s, e) for s, e in keep if e - s > 0.05]
    if not keep:
        sys.exit("nothing but silence at this threshold; raise --db (e.g. -45)")
    sel = "+".join(f"between(t,{s:.3f},{e:.3f})" for s, e in keep)
    run(["-i", a.src, "-vf", f"select='{sel}',setpts=N/FRAME_RATE/TB", "-af", f"aselect='{sel}',asetpts=N/SR/TB"] + V + A + [a.dst])
    print(f"kept {len(keep)} segments: {total:.1f}s -> {dur(a.dst):.1f}s")


def reframe(a):
    if a.mode == "crop":  # fill the frame, crop the overflow; --x picks the horizontal centre (0 left .. 1 right)
        vf = f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)*{a.x}:(ih-1920)/2,setsar=1"
        run(["-i", a.src, "-vf", vf] + V + ["-c:a", "copy", a.dst])
    else:  # whole picture centred over a blurred, zoomed copy of itself
        fc = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:4,eq=brightness=-0.08[bg];"
              "[b]scale=1080:1920:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v]")
        run(["-i", a.src, "-filter_complex", fc, "-map", "[v]", "-map", "0:a?"] + V + ["-c:a", "copy", a.dst])


def speed(a):
    x = float(a.x)
    run(["-i", a.src, "-vf", f"setpts=PTS/{x}", "-af", f"atempo={x}"] + V + A + [a.dst])


def size(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])


def hook(a):
    lines = a.text.split("|")
    w, h = size(a.src)
    with tempfile.TemporaryDirectory() as d:
        parts, y0, step = [], int(h * 0.105), int(h * 0.062)
        for i, ln in enumerate(lines):
            f = Path(d) / f"l{i}.txt"
            f.write_text(ln)
            fs = int(h * (0.04 if i == 0 else 0.052))
            fs = min(fs, int(fs * w * 0.8 / max(1, len(ln) * fs * 0.56)))  # shrink long lines to fit the box
            col = "white" if i == 0 else "0xffd23f"
            parts.append(f"drawtext=fontfile='{FONT_FUN}':textfile='{f}':fontsize={fs}:fontcolor={col}:borderw={max(2, h // 240)}:bordercolor=0x1d1b22"
                         f":x=(w-text_w)/2:y={y0 + i * step + (step - fs) // 2}:enable='lt(t,{a.dur})'")
        box = f"drawbox=x={int(w * 0.06)}:y={y0 - h // 80}:w={int(w * 0.88)}:h={step * len(lines) + h // 40}:color=0x1d1b22@0.88:t=fill:enable='lt(t,{a.dur})'"
        run(["-i", a.src, "-vf", ",".join([box] + parts)] + V + ["-c:a", "copy", a.dst])


def music(a):
    d = dur(a.src)
    fc = (f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{d},volume={a.gain},afade=t=out:st={max(0, d - 1.2):.2f}:d=1.2[m];"
          "[m][0:a]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[duck];[0:a][duck]amix=inputs=2:normalize=0[a]")
    run(["-i", a.src, "-i", a.track, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy"] + A + [a.dst])


def join(a):
    n = len(a.parts)
    ins = sum((["-i", p] for p in a.parts), [])
    norm = "".join(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v{i}];"
                   f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(n))
    fc = norm + "".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
    run(ins + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]"] + V + A + ["-movflags", "+faststart", a.dst])


def finish(a):
    vf = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30"
    au = ["-af", "loudnorm=I=-14:TP=-1.0:LRA=11"] + A if has_audio(a.src) else ["-an"]
    run(["-i", a.src, "-vf", vf] + V + au + ["-movflags", "+faststart", a.dst])
    print(f"wrote {a.dst} ({dur(a.dst):.1f}s)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)

    def cmd(name, fn, *extra, io=True):
        p = sp.add_parser(name)
        if io:
            p.add_argument("src")
            p.add_argument("dst")
        for args, kw in extra:
            p.add_argument(*args, **kw)
        p.set_defaults(fn=fn)

    cmd("clip", clip, (["--start"], dict(required=True)), (["--end"], dict(required=True)))
    cmd("tighten", tighten, (["--db"], dict(type=float, default=-35)), (["--min"], dict(type=float, default=0.45)), (["--pad"], dict(type=float, default=0.08)))
    cmd("reframe", reframe, (["--mode"], dict(choices=["blur", "crop"], default="blur")), (["--x"], dict(type=float, default=0.5)))
    cmd("speed", speed, (["--x"], dict(required=True)))
    cmd("hook", hook, (["--text"], dict(required=True)), (["--dur"], dict(type=float, default=3.0)))
    cmd("music", music, (["--track"], dict(required=True)), (["--gain"], dict(type=float, default=0.18)))
    cmd("join", join, (["dst"], {}), (["parts"], dict(nargs="+")), io=False)
    cmd("finish", finish)
    a = ap.parse_args()
    try:
        a.fn(a)
    except subprocess.CalledProcessError as e:
        sys.exit(f"{a.cmd} failed (ffmpeg exit {e.returncode}); the ffmpeg message is above")


if __name__ == "__main__":
    main()
