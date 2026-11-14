---
name: video-edit
description: Edit real footage into a short-form video with this repo's ffmpeg tools - cut clips, remove silences, reframe to 9:16, add word-by-word captions, a hook title, music, and export to platform specs. Use when the user provides a video or recording (talking head, podcast, screen recording, gameplay, long video to clip) and wants it edited, captioned, shortened, repurposed into Reels or Shorts, or cleaned up.
---

# Video edit

Tools live in `tools/`. Each command writes a new file, so every step can be checked and redone. Work in the scratchpad; put only the final file where the user asked.

## First: look and listen

```bash
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact IN.mp4
python3 tools/stt.py IN.mp4 --lang auto --json words.json      # transcript with times: this is your edit map
python3 tools/qa.py IN.mp4 --n 18 --sheet in.png               # contact sheet: open it to see framing and scene changes
```

Read the transcript before cutting. Decide the story: the hook sentence, the payoff, what goes.

## The standard pass (talking head → reel)

```bash
python3 tools/edit.py clip IN.mp4 a.mp4 --start 12.5 --end 58      # 1 pick the segment (frame-accurate)
python3 tools/edit.py tighten a.mp4 b.mp4                          # 2 cut dead air (default: pauses > 0.45 s below -35 dB)
python3 tools/edit.py reframe b.mp4 c.mp4 --mode crop --x 0.5      # 3 to 1080x1920 (crop) or --mode blur (keep whole picture)
python3 tools/autocaption.py c.mp4 d.mp4 --lang en --emph money,free   # 4 word-by-word captions
python3 tools/edit.py hook d.mp4 e.mp4 --text "LINE ONE|THE QUESTION?" --dur 3   # 5 title for the first 3 s
python3 tools/edit.py music e.mp4 f.mp4 --track bed.mp3 --gain 0.15    # 6 optional bed, ducked under speech
python3 tools/edit.py finish f.mp4 OUT.mp4                         # 7 30 fps, H.264/AAC, -14 LUFS, faststart
python3 tools/qa.py OUT.mp4 --stt en                               # 8 check, then open the sheet
```

Order matters: tighten **before** captions (captions are timed to the audio), reframe **before** captions (their size follows the frame), `finish` last.

## Choosing the cut

- **Start on the strongest sentence**, not at the beginning. Search the transcript for a claim, a number, a question or a conflict; open there and let context follow.
- A clip must stand alone: no "as I said earlier", no dangling "it".
- Target 20–45 s for a clip from a long video; cut anything that restates.
- Finding several clips in a long recording: list candidate ranges from the transcript as `start–end: one-line pitch: why it hooks`, let the user pick (or take the top three), then run the pass on each.
- Jump cuts on the same framing are fine in this format. Hide a rough one by reframing alternate segments slightly tighter (`reframe --mode crop` on a scaled copy) or by putting b-roll or a caption pop over it.

## Options worth knowing

| Need | Command |
| --- | --- |
| Speaker is off-centre | `reframe --mode crop --x 0.3` (0 = left edge, 1 = right edge) |
| Screen recording or wide shot where edges matter | `reframe --mode blur` |
| Pauses still feel long / words clipped | `tighten --min 0.3` / `tighten --pad 0.15`; noisy room: `--db -28` |
| Faster delivery | `edit.py speed IN OUT --x 1.1` (keep ≤ 1.2 for speech) |
| Hinglish captions in Latin script | `stt.py --lang hi --json w.json`, write the Latin text, then `autocaption.py ... --words w.json --text "..."` (same word order; counts should match) |
| Fix a misheard word | Edit it in `w.json`, then `autocaption.py --words w.json` |
| Captions lower / higher / bigger | `--y 0.74` (fraction of height; stay ≤ 0.80), `--size 0.048` |
| Stitch an intro, clips, an outro | `edit.py join OUT a.mp4 b.mp4 c.mp4` |
| Music | Use only tracks the user owns or royalty-free ones. A bed can be generated: `what_if/engine/synth.py` `compose()` (see `reel-script/schema.md` for moods) |

Anything beyond these (speed ramps, split screen, picture-in-picture, zoom punches on a word, b-roll overlays, colour) is plain ffmpeg: write the filter graph, keep the same encode settings as `tools/edit.py` (`libx264 -crf 20 -pix_fmt yuv420p`, AAC 48 kHz), and add a subcommand to `edit.py` if it will be reused.

## Mixing animation into footage

The reel engine can render an explainer insert (a diagram, a counter, a title card) as its own short episode; `edit.py join` cuts it between footage segments. Use this when a talking-head clip needs "show, don't tell" for 3–6 s.

## Limits to state honestly

- You cannot hear. Judge audio by transcript, loudness numbers and silence detection, and ask the user to listen once before posting.
- Auto-reframe is a fixed crop, not face tracking. For a moving subject, cut the clip into segments and set `--x` per segment.
- Whisper mishears names and Hinglish. Always read the transcript before burning captions.
