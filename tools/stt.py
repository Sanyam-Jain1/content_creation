#!/usr/bin/env python3
"""Speech-to-text with word timings (faster-whisper, runs on CPU, no API key).

    python3 tools/stt.py clip.mp4                       # print the transcript with times
    python3 tools/stt.py clip.mp4 --lang hi --json w.json --srt out.srt

--lang: en, hi, ... or auto. Hindi comes back in Devanagari; for Hinglish captions
write the Latin text yourself and keep the timings (see tools/autocaption.py --text).
Uses: QA a finished mix (only narration should come back), captions for any video,
finding the best moments in a long recording.
"""
import argparse
import json
import subprocess
import sys

import numpy as np


def load_audio(path, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def transcribe(path, lang="auto", model="small"):
    """-> (segments, language). segments: [{start, end, text, words: [{text, start, end}]}]"""
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, info = m.transcribe(load_audio(path), language=None if lang == "auto" else lang, word_timestamps=True)
    out = []
    for s in segs:
        words = [{"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for w in (s.words or [])]
        out.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(), "words": words})
    return out, info.language


def srt_time(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02}:{int(m):02}:{int(s):02},{int(round((s % 1) * 1000)):03}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("media")
    ap.add_argument("--lang", default="auto")
    ap.add_argument("--model", default="small", help="tiny | base | small | medium (slower, better)")
    ap.add_argument("--json", help="write segments + word timings here")
    ap.add_argument("--srt", help="write an .srt here")
    a = ap.parse_args()
    segs, lang = transcribe(a.media, a.lang, a.model)
    for s in segs:
        print(f"{s['start']:7.2f} {s['end']:7.2f}  {s['text']}")
    print(f"[language: {lang}, {sum(len(s['words']) for s in segs)} words]", file=sys.stderr)
    if a.json:
        json.dump({"language": lang, "segments": segs}, open(a.json, "w"), ensure_ascii=False, indent=1)
    if a.srt:
        with open(a.srt, "w") as f:
            for i, s in enumerate(segs, 1):
                f.write(f"{i}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['text']}\n\n")


if __name__ == "__main__":
    main()
