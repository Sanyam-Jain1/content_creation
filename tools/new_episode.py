#!/usr/bin/env python3
"""Scaffold a new animated episode that builds and renders straight away.

    python3 tools/new_episode.py andar_ki_baat 04_fastag --title "FASTag: gaadi rukti kyun nahi?"
    python3 tools/new_episode.py what_if 04_no_sleep --title "What if you never slept?" --lang en

Creates <series>/episodes/<NN_slug>/ with script.json (free edge-tts voice + synth score),
scenes.js (one placeholder scene per shot) and NOTES.md. Then:

    python3 tools/lint_script.py <series>/episodes/<NN_slug>
    cd what_if && python3 engine/build.py ../<series>/episodes/<NN_slug> && node engine/render.js ../<series>/episodes/<NN_slug> --stills 1,5
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BEATS = [("hook", "A", "The relatable scene + the question."), ("wrong", "A", "The obvious guess, killed fast."),
         ("how1", "B", "Mechanism, step 1."), ("how2", "B", "Mechanism, step 2."), ("twist", "C", "The surprising fact (55-65% in)."),
         ("use", "C", "The takeaway people save or forward."), ("end", "D", "Punchline on a second voice, then the end card.")]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("series")
    ap.add_argument("name", help="NN_slug, e.g. 04_fastag")
    ap.add_argument("--title", required=True)
    ap.add_argument("--lang", choices=["hinglish", "en"], default="hinglish")
    a = ap.parse_args()
    if not re.fullmatch(r"\d\d_[a-z0-9_]+", a.name):
        sys.exit("name must look like 04_fastag")
    ep = ROOT / a.series / "episodes" / a.name
    if ep.exists():
        sys.exit(f"{ep} already exists")
    ep.mkdir(parents=True)
    num, slug = a.name[:2], a.name[3:]
    hin = a.lang == "hinglish"
    badge = {"andar_ki_baat": "ANDAR KI BAAT", "what_if": "WHAT IF?"}.get(a.series, a.series.upper().replace("_", " "))
    shots = []
    for i, (sid, music, note) in enumerate(BEATS):
        line = {"text": "Yahan apni line likho." if hin else "Write this line here.", "emph": []}
        if hin:
            line["say"] = "यहाँ अपनी line लिखो।"
        sh = {"id": sid, "scene": sid, "music": music, "_beat": note, "lead": 0.05, "tail": 0.3,
              "cues": {"a": {"word": "line"}}, "sfx": [{"kind": "pop", "word": "line", "gain": 0.5}], "lines": [line]}
        if i == 0:
            sh.update(header=True, lead=0.15, flash=False)
        if sid == "end":
            sh.update(tail=2.4, cues={"a": {"word": "line"}, "end": {"word": "line", "offset": 0.6}})
        shots.append(sh)
    script = {
        "slug": slug, "title": a.title, "fps": 30, "tempo": 1.0,
        "voice": {"engine": "edge", "name": "madhur" if hin else "en-IN-PrabhatNeural", "rate": "+16%" if hin else "+8%"},
        "hook": {"line1": "LINE ONE (WHITE)", "line2": "THE QUESTION?", "pulse": "a"},
        "badge": f"{badge} · {num}",
        "endCard": {"shot": "end", "cue": "end", "title": "AGLA TOPIC AAP BATAO" if hin else "WHAT SHOULD WE DO NEXT?", "sub": "COMMENT KARO ↓" if hin else "TELL ME IN THE COMMENTS ↓"},
        "score": {"engine": "synth", "bpm": 106, "key": "D", "seed": int(num),
                  "sections": {"A": {"mood": "curious", "level": 1}, "B": {"mood": "bright", "level": 2}, "C": {"mood": "tense", "level": 1}, "D": {"mood": "warm", "level": 1}}},
        "shots": shots,
    }
    (ep / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=1) + "\n")
    cols = ["#ff9f43", "#8fd3ff", "#1f2a44", "#20283d", "#3d2350", "#fff3dc", "#ffcf8f"]
    fns = "\n".join(
        f"  // {note}\n  function {sid}(st, shot) {{\n    const a = cue(shot, 'a', 1);\n    let s = R(0, 0, W, H, '{cols[i]}');\n"
        f"    s += person({{ x: 540, y: 1300, expr: st > a ? 'happy' : 'neutral' }}).svg;\n"
        f"    if (st > a) s += text(540, 640, '{sid.upper()}', 110 * pop(st, a), '#fff');\n    return s;\n  }}\n"
        for i, (sid, _, note) in enumerate(BEATS))
    (ep / "scenes.js").write_text(f"""// {badge} {num}: "{a.title}" scene art. One function per shot: (st = seconds into the shot, shot, ctx) -> SVG string.
(function (root) {{
  'use strict';
  const K = root.Kit;
  const {{ W, H, INK, C, clamp, lerp, ease, easeOut, easeIn, back, hash, p, rad, R, ink, g, shade, limb, circ, person, sidePerson, mini, phone, burst, vignette, halftone, rays, text }} = K;
  const cue = (shot, k, d = 99) => (shot.cues && shot.cues[k] != null ? shot.cues[k] : d);
  const pop = (st, at, d = 0.28) => back(clamp((st - at) / d, 0, 1));
  const cam = (z, cx, cy, inner) => `<g transform="translate(540,960) scale(${{z}}) translate(${{-cx}},${{-cy}})">${{inner}}</g>`;

{fns}
  root.Scenes = {{ {', '.join(sid for sid, _, _ in BEATS)} }};
}})(window);
""")
    (ep / "NOTES.md").write_text(f"# EP{num}: {a.title}\n\n**Hook:**\n\n**Beats:**\n\n**Facts (with sources):**\n\n**Caption**\n```\n\n```\n- Shorts title:\n- Pinned comment:\n")
    print(f"created {ep.relative_to(ROOT)}  (script.json, scenes.js, NOTES.md)")


if __name__ == "__main__":
    main()
