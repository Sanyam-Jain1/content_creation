# Content studio

This repo is a short-form video studio run with Claude: ideas, scripts, animated reels, edits of real footage, covers, captions and auto-posting. Page: **WAIT, WHAT?** (`@waitwhattv`, see `brand/BRANDING.md`).

## What lives where

| Path | What |
| --- | --- |
| `what_if/engine/` | The reel engine, shared by every animated series: `build.py` (voice, timing, SFX, score, mix), `render.js` (headless Chromium to MP4), `player.js` (captions, hook header, badge, end card, fx), `kit.js` (cartoon characters and props), `synth.py` (free score + SFX), `voice.py` (ElevenLabs or free edge-tts) |
| `what_if/` | WHAT IF? series (English, science what-ifs). `publish/` posts reels to Instagram + YouTube Shorts from `publish/queue.json` through a GitHub Action |
| `andar_ki_baat/` | ANDAR KI BAAT series (Hinglish, "how everyday Indian things work") |
| `garbo/` | GARBO (true story told in parts, older standalone pipeline) |
| `brand/` | Name, palette, profile picture, caption templates |
| `tools/` | Studio tools: `lint_script.py`, `new_episode.py`, `qa.py`, `stt.py`, `autocaption.py`, `edit.py` |
| `.claude/skills/` | How to do each job well (below) |
| `.claude/agents/` | Reviewers to call for a second opinion: `trend-scout`, `script-doctor`, `reel-critic` |

An episode is `<series>/episodes/<NN_slug>/` with `script.json` (lines, cues, SFX, score), `scenes.js` (the art), `NOTES.md` (caption, hashtags, facts + sources) and `export/` (MP4 + `cover.png`).

## Skills: use the one that fits the job

| Job | Skill |
| --- | --- |
| "Give me ideas", "what should I post", a backlog, a series concept | `viral-ideas` |
| Break down a reference reel or channel someone links | `reference-breakdown` |
| Write or fix a script, hook, or `script.json` | `reel-script` |
| Make an animated reel end to end | `make-reel` |
| Draw or animate scenes (`scenes.js`), covers, motion | `scene-animation` |
| Edit real footage: cut, tighten, reframe to 9:16, captions, music | `video-edit` |
| Check a finished video before it is posted | `reel-qa` |
| Caption, hashtags, title, pinned comment, cover, posting queue | `publish-pack` |

## Commands

```bash
python3 tools/new_episode.py andar_ki_baat 04_fastag --title "..."   # scaffold
python3 tools/lint_script.py andar_ki_baat/episodes/04_fastag          # before any voice or art
cd what_if
python3 engine/build.py ../andar_ki_baat/episodes/04_fastag            # voice + sfx + score + mix (cached)
node engine/render.js ../andar_ki_baat/episodes/04_fastag --stills 1,5,12   # look at frames first
node engine/render.js ../andar_ki_baat/episodes/04_fastag              # full MP4, about 3 min
cd .. && python3 tools/qa.py andar_ki_baat/episodes/04_fastag/export/*.mp4 --stt hi
```

Dependencies: `pip install edge-tts scipy faster-whisper numpy pillow` (plus `elevenlabs` when a key is set), ffmpeg, Node with Playwright.

## House rules

- **Look at it.** Never call a video done from specs alone. Render stills, open the contact sheet, and check what a viewer would see: first frame, caption overlaps, faces covered, text off-screen.
- **Hook on frame 1.** The question is on screen before anyone hears a word. The first shot is something the viewer has lived.
- **Safe zone.** Frame is 1080×1920. Keep anything that must be read inside x 60–1020, y 190–1540. Captions sit at y 1400 (`capY` max 1540): below that the platform's username and caption row covers them. Keep the cover's subject inside the centre 1080×1440 (the grid crop).
- **Facts are checked.** Every number and claim in a script has a source in `NOTES.md`. Prefer a claim that stays true ("2,000 crore se zyada") over one that expires. Search before stating statistics.
- **Original only.** Study references for structure, never copy their name, characters, art, script or audio.
- **Voices.** Free: edge-tts (`madhur`, `swara`, `en-IN-PrabhatNeural`, any `en-*` voice). Premium: ElevenLabs when `ELEVENLABS_API_KEY` is available (`what_if/.env.local`, git-ignored). Hinglish lines carry `text` (Latin caption) and `say` (Devanagari + English as spoken) with the **same word count**.
- **Audio.** Final loudness −14 LUFS. After a build, transcribe the mix: only narration should come back.
- **Cost.** Voice lines, SFX and scores are cached by content hash. Do not delete `voice_cache/` or `assets/`; changing a line re-voices only that line.
- **Never commit** keys or tokens. `build/` folders are git-ignored; `export/` is committed (the publisher reads it).
- **Posting is the user's call.** Adding to `what_if/publish/queue.json` schedules a real public post. Only do it when asked, and say what will be posted when.
