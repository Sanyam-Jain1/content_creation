---
name: reel-qa
description: Review a finished short-form video before it is posted - platform specs, loudness, first-frame hook, caption safe zones, pacing, pronunciation and factual claims. Use after rendering or editing any reel or short, when the user asks "is this ready", "check this video", "review my reel", or before adding anything to the posting queue.
---

# Reel QA

Two halves: what a machine can measure, and what only looking can catch. Do both. Report findings as a list with timestamps, worst first, then fix what is yours to fix.

## 1. Measure

```bash
python3 tools/qa.py <video.mp4> --stt hi      # or --stt en / auto; exit code 1 = a hard check failed
```

| Check | Pass |
| --- | --- |
| Size / fps / codec | 1080×1920, 30 fps (up to 60), H.264 yuv420p, AAC |
| Loudness | −14 LUFS ±1.5, true peak ≤ −1 dBFS (`tools/edit.py finish` fixes it) |
| Duration | 20–62 s for this studio's formats; under 90 s for Reels |
| Black / frozen / silent stretches | None, unless it is a deliberate beat |
| Transcript | Matches the script. Only narration comes back: sung words mean the music has vocals. Wrong words often mean a mispronunciation (fix the `say` spelling, or the English word's casing) |

## 2. Look (open the contact sheet, then extra frames where needed)

`qa.py` writes `<video>.sheet.png` with frames at 0, 0.5, 1.5, 3 s and evenly after. Add `--times` for the cue moments of each shot.

1. **Frame 0–1 s.** Is the question on screen? Is there a recognisable scene, not a blank background or a logo? Would this frame stop a thumb?
2. **Safe zone.** Nothing that must be read outside x 60–1020, y 190–1540. Captions not under the platform's bottom UI, hook title not under the top bar.
3. **Overlaps.** Captions over faces, labels over captions, two labels touching, text clipped by the frame edge.
4. **Legibility at phone size.** The sheet thumbnails are about a quarter scale: any label you cannot read there is too small or too thin.
5. **Pacing.** Scan the row of frames: do neighbouring frames differ? A run of near-identical frames is a dead spot (add a beat, a zoom or a cut).
6. **Logic.** Things face and move the right way, counts and amounts on screen match the words, the right character has the right expression.
7. **Ending.** End card readable, asks an easy question, and the last frame can loop into the first.

## 3. Content

- Every number and claim: in `NOTES.md` with a source, and still true today (search fast-moving stats again before posting).
- Nothing copied from a reference: names, characters, lines, audio.
- Advice that could hurt if wrong (money, health, safety, legal) is worded carefully and matches the source.
- AI-made realistic content: follow the platform's labelling rules. Cartoon animation with a synthetic voice does not show real people or events, but keep `youtube_synthetic_disclosure` in `what_if/publish/queue.json` accurate if that changes.

## Report format

```
READY / NOT READY
1. [0:03] Caption "PRAPT HUE" covers the shopkeeper's face → move the bubble (fixed, re-rendered)
2. [0:41] On-screen "2,000" but voice says "do hazaar crore" → fine (show map), no action
Not checked: how the voice sounds (cannot hear) → listen once before posting
```

Be explicit about what you could not check. For an independent pass on something you made yourself, the `reel-critic` agent reviews the file cold when the user asks for a second opinion.
