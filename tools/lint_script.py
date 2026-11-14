#!/usr/bin/env python3
"""Lint an episode's script.json BEFORE spending time on voices and art.

    python3 tools/lint_script.py andar_ki_baat/episodes/01_upi
    python3 tools/lint_script.py what_if/episodes/03_ten_x_smaller

Checks: text/say word counts match, cue/sfx/fx/emph/show words exist in the shot's lines,
every scene exists in scenes.js, sound kinds are available, hook fits the header,
estimated length and pacing (words per shot, shots without a visual cue).
Exit code 1 on errors (warnings do not fail).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "what_if" / "engine"))
norm = lambda s: re.sub(r"[^\w']", "", s.lower())
TAG = re.compile(r"\[[^\]]*\]\s*")


def main(ep):
    ep = Path(ep).resolve()
    s = json.loads((ep / "script.json").read_text())
    errs, warns = [], []
    scenes = (ep / "scenes.js").read_text() if (ep / "scenes.js").exists() else None
    m = re.search(r"Scenes\s*=\s*\{([^}]*)\}", scenes) if scenes else None
    exported = {k.split(":")[0].strip() for k in m.group(1).split(",")} if m else set()
    if scenes and not m:
        scenes = None  # unusual export; skip the scene-name check
    try:
        import synth
        synth_kinds = set(synth.SFX)
    except Exception:
        synth_kinds = set()
    lib = {p.stem for d in (ROOT / "what_if/assets/sfx", ep.parent.parent / "assets/sfx") if d.exists() for p in d.iterdir()}
    kinds = lib | synth_kinds | set(s.get("sfx", {})) | {"whoosh"}
    wps = 2.9 if s.get("voice", {}).get("engine") == "edge" else 3.1  # words per second after tempo, measured on past episodes
    total_words, est = 0, 0.0
    for sh in s["shots"]:
        sid = sh["id"]
        words = []
        for L in sh.get("lines", []):
            cap = TAG.sub("", L["text"]).split()
            if "say" in L and len(L["say"].split()) != len(cap):
                errs.append(f"{sid}: text has {len(cap)} words, say has {len(L['say'].split())}: {L['text']!r}")
            for e in L.get("emph", []):
                if norm(e) not in {norm(w) for w in cap}:
                    warns.append(f"{sid}: emph {e!r} is not a word of {L['text']!r}")
            for k in L.get("show", {}):
                if k not in cap:
                    warns.append(f"{sid}: show key {k!r} is not an exact word of {L['text']!r}")
            if len(cap) > 16:
                warns.append(f"{sid}: {len(cap)}-word line; split it (one idea per line, <= 14 words)")
            words += cap
        nw = {}
        for w in words:
            nw[norm(w)] = nw.get(norm(w), 0) + 1
        refs = [(k, v) for k, v in sh.get("cues", {}).items()] + [("sfx", e) for e in sh.get("sfx", [])] + [("fx", e) for e in sh.get("fx", [])] \
            + [("shake", {"word": w, "occ": o}) for w, o in sh.get("shakeWords", [])]
        for name, e in refs:
            if "word" in e and nw.get(norm(e["word"]), 0) < e.get("occ", 1):
                errs.append(f"{sid}: {name} anchors to word {e['word']!r} #{e.get('occ', 1)}, not spoken in this shot")
        for e in sh.get("sfx", []):
            if e["kind"] not in kinds:
                errs.append(f"{sid}: sfx kind {e['kind']!r} has no file, synth or prompt")
        if scenes is not None and sh["scene"] not in exported:
            errs.append(f"{sid}: scene {sh['scene']!r} is not exported by scenes.js")
        if sh.get("capY", 1400) > 1540:
            errs.append(f"{sid}: capY {sh['capY']} is under the platform UI (username + caption row); keep captions at y <= 1540")
        if sh.get("lines") and not sh.get("cues"):
            warns.append(f"{sid}: no cues, so nothing on screen is timed to the voice")
        d = len(words) / wps + sh.get("lead", 0.05) + sh.get("tail", 0.2) + 0.12 * max(0, len(sh.get("lines", [])) - 1)
        if d > 9.5 and sh is not s["shots"][-1]:
            warns.append(f"{sid}: about {d:.0f}s on one scene; add a second visual beat or split the shot")
        est += max(d, sh.get("minDur", 0))
        total_words += len(words)
    hook = s.get("hook", {})
    for k in ("line1", "line2"):
        if len(hook.get(k, "")) > 24:
            warns.append(f"hook.{k} is {len(hook[k])} chars; over ~22 it shrinks and stops reading at a glance")
    first = s["shots"][0]
    if not first.get("header"):
        warns.append("first shot has no header: the question is not on screen at frame 1")
    if s.get("endCard", {}).get("shot") not in {x["id"] for x in s["shots"]}:
        warns.append("endCard.shot does not name a shot")
    if not 28 <= est <= 62:
        warns.append(f"estimated length {est:.0f}s; the sweet spot is 30-60s")
    print(f"{ep.name}: {len(s['shots'])} shots, {total_words} words, about {est:.0f}s")
    for e in errs:
        print("  ERROR", e)
    for w in warns:
        print("  warn ", w)
    if not errs and not warns:
        print("  clean")
    return 1 if errs else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
