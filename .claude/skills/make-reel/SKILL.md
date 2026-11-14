---
name: make-reel
description: Produce a finished animated reel end to end with this repo's engine, from a topic or script to a checked 1080x1920 MP4 with cover and post copy. Use when the user asks to make, build, render or produce a reel, short, animated video or new episode, or says "make a video about X".
---

# Make a reel

The whole pipeline, in order. Do not skip the two look-at-it gates: they are where bad reels get caught.

## 0. Decide

- Topic not chosen, or vague → run `viral-ideas` first and pick with the user, or pick the top-scoring one if they said "you choose".
- Series: `andar_ki_baat` (Hinglish explainers), `what_if` (English what-ifs), or a new folder `<series>/episodes/` for a new format. A new series needs a name, a badge text and an entry in `CLAUDE.md`.
- Verify the facts now (WebSearch). A wrong fact costs a full re-render.

## 1. Scaffold and script

```bash
python3 tools/new_episode.py <series> <NN_slug> --title "..." [--lang en]
```

Write `script.json` with the `reel-script` skill. Then:

```bash
python3 tools/lint_script.py <series>/episodes/<NN_slug>      # zero ERRORs before going on
```

## 2. Build audio and timing

```bash
cd what_if && python3 engine/build.py ../<series>/episodes/<NN_slug>
```

Prints each shot's start, end and cue times. Check: total 30–62 s, speech about 85–90 %, every cue has a sensible time (a cue at 0.0 or 99 means its anchor word was not found). If it runs long, cut a shot or a line; do not just speed up the voice past `+20%`.

## 3. Draw the scenes

Write `scenes.js` with the `scene-animation` skill: one function per shot, driven by the cue times from step 2.

## 4. Gate one: stills

```bash
node engine/render.js ../<series>/episodes/<NN_slug> --stills 1.0,4.5,9.0,...   # 2 per shot: mid-shot and just after the last cue
```

Stills land in `build/still_<t>.png`. **Open them** (make a contact sheet if there are many). Fix before rendering:

- Captions overlapping art, labels or faces → move the art, or set `capY` (max 1540) for that shot.
- Text clipped at the frame edge, or outside x 60–1020 / y 190–1540.
- A character hidden behind a prop, facing the wrong way, or the wrong expression for the line.
- Two emphasised caption words touching; a hook line that shrank too small.
- Anything that moves backwards (vehicles lead with the front).

Rebuild (`build.py`) after any `script.json` change, since `capY`, cues and timings live in the timeline.

## 5. Render

```bash
node engine/render.js ../<series>/episodes/<NN_slug>       # ~3 min per minute of video; run in the background
```

Output: `export/<slug>.mp4`. Render the cover from the strongest hook frame:

```bash
node engine/render.js ../<series>/episodes/<NN_slug> --stills 4.2 && mv ../<series>/episodes/<NN_slug>/build/still_4.2.png ../<series>/episodes/<NN_slug>/export/cover.png
```

## 6. Gate two: QA

Run the `reel-qa` skill (`python3 tools/qa.py <mp4> --stt hi|en`). Fix and re-render what it finds.

## 7. Package and hand over

- `NOTES.md` complete (`publish-pack`): caption, hashtags, Shorts title, pinned comment, facts with sources.
- Update the series `README.md` episode table.
- Send the MP4 to the user. Say plainly what you checked, and anything you could not check (you cannot hear the voice: say the transcript matched, and ask them to listen once).
- Commit `script.json`, `scenes.js`, `NOTES.md`, `export/`, the episode's `assets/` and new `voice_cache/` files. Never `build/`.
- Do **not** add it to `what_if/publish/queue.json` unless asked: that schedules a public post.

## Batch work

Several episodes: write and lint all scripts first, build audio for all, then draw. Render in the background one or two at a time (each render uses a full CPU core and a Chromium instance) while you work on the next episode's art.

## When something breaks

| Symptom | Cause / fix |
| --- | --- |
| `No audio was received` (edge-tts) | A voice was given text it cannot read: Devanagari to an `en-*` voice, or an empty `say`. |
| `certificate verify failed` (edge-tts) | Behind the cloud proxy; `voice.py` already points certifi at `/root/.ccr/ca-bundle.crt`. Check `SSL_CERT_FILE`. |
| `word anchor ... not found` | The cue's word is not in that shot's `text`, or needs `occ`. The linter catches this. |
| Captions out of sync by a word | `text` and `say` word counts differ. |
| Blank or black frame | A scene function threw. Run `--stills` and read `page errors`. |
| ElevenLabs errors | No key in this environment: switch the script to `"voice": {"engine": "edge"}` and `"score": {"engine": "synth"}`. |
