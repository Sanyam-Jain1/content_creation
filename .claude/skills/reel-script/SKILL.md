---
name: reel-script
description: Write, rewrite or punch up a short-form video script and its script.json for this studio's reel engine. Use when the user asks for a script, a hook, a rewrite, tighter pacing, a Hinglish or English voice-over, or when an episode's script.json needs writing or fixing.
---

# Reel script

A script here is a **shot list with words**, not an essay. Every sentence must have something to show. Write it as `script.json` so it can be built straight away. Full field reference: `schema.md`.

## Shape (30–60 s, 110–165 spoken words)

| # | Beat | Time | Job |
| --- | --- | --- | --- |
| 1 | Hook | 0–7 s | A lived scene + the question, on screen from frame 1 (`"header": true`). A second voice helps. |
| 2 | Wrong guess | 7–12 s | Say the obvious answer, then kill it: "Nahi." / "Wrong." with a buzzer and a red ✗. |
| 3–5 | Mechanism | 12–35 s | One step per shot. Each sentence names the thing that appears on screen as it is said. |
| 6 | Twist | 55–65 % | The fact they did not expect. Open with a record scratch (`"kind": "scratch"`). |
| 7 | Takeaway | ~75–88 % | The line people forward: a tip, a warning, a flex fact. |
| 8 | Punchline + end card | last 6–8 s | A joke in a second voice, then a two-word-answer question on the end card. |

## Writing rules

- **One idea per line, 14 words at most.** Short lines give the captions and the art a beat to land on.
- **Say the visual word.** If the screen shows a bank, the line says "bank" at that moment. Then anchor a cue to that word.
- **Concrete over abstract.** "₹10 ki chai" not "a small payment". Names, amounts, places.
- **Spoken, not written.** Read it aloud. Cut "basically", "actually", "so", "in this video". Contractions. Second person.
- **Stakes early.** By second 8 the viewer must know what they will learn and why they care.
- **Numbers must stay true.** Round in the safe direction ("2,000 crore se zyada"), source them in `NOTES.md`, and search before writing them.
- **No filler shot.** If a shot has no cue, no SFX and no change on screen, merge or cut it.
- **Density.** Speech should fill about 85–90 % of the runtime. The linter estimates length at ~2.9 words/s (Hinglish, edge-tts) or ~3.1 (English).

## Hinglish lines

Each line has two forms with **exactly the same number of words**, in the same order:

```json
{"text": "Scan karte hi aapka app ek message bhejta hai NPCI ko.",
 "say":  "Scan करते ही आपका app एक message भेजता है NPCI को।",
 "emph": ["NPCI"]}
```

- `text` is the caption: Hinglish in Latin script, how people type on WhatsApp ("kyun", "nahi", "paisa").
- `say` is what the voice reads: Hindi words in Devanagari, English words left in Latin. The Hindi voices mispronounce romanised Hindi; the `en-IN` voice cannot read Devanagari, so give it Latin in `say`.
- Numbers: spell them in `say` ("दो हज़ार करोड़") and show digits with `show` (`{"do": "2,000", "hazaar": ""}`; an empty string hides a word).
- Use `"_"` placeholder words in `text` with `"show": {"_": ""}` when the spoken form needs more words than the caption ("120 °C" spoken as four words).
- Keep everyday English words English (scan, app, bank, pressure, safety). That is how the audience talks.

## Making it land

- `cues`: name the moments the art reacts to, anchored to a spoken word: `"cues": {"ting": {"word": "ting!"}, "box": {"word": "prapt", "offset": -0.3}}`. Use `occ` for the 2nd occurrence of a word.
- `sfx`: one sound per visual event, quiet under speech (`gain` 0.4–0.7). Library: `what_if/assets/sfx/` plus synth kinds in `what_if/engine/synth.py`.
- `shakeWords`: camera shake on the hit word ("scam", "Nahi.").
- `fx`: `slam` (big word), `counter` (number rolling up), `tag` (small label), anchored the same way.
- `emph`: 1–3 words per line turn red in the captions. Pick the words that carry the meaning.
- Second voices: `"voice": "swara"` (mummy, a machine), `"voice": "en-IN-PrabhatNeural"` (the guy with the punchline), with `rate` and `vpitch` to make them distinct.

## Before handing off

```bash
python3 tools/lint_script.py <series>/episodes/<NN_slug>
```

Fix every ERROR (word-count mismatch, a cue anchored to a word nobody says, an unknown sound, a caption under the platform UI). Read the warnings: a 17-word line or 11 s on one scene is usually a retention hole.

Then self-check against this list, or ask the `script-doctor` agent for a cold read when the user wants a second opinion:

1. Could a stranger tell what the video is about from frame 1 with the sound off?
2. Is the wrong guess killed by second 8?
3. Does every line have a picture?
4. Is the twist a real surprise, sourced, and placed after the halfway mark?
5. Would someone forward this to a specific person? To whom?
6. Does the last line make the first line worth rewatching?

Write `NOTES.md` alongside: hook, beats, facts with sources, caption, hashtags, Shorts title, pinned comment (see `publish-pack`).
