---
name: publish-pack
description: Write the post package for a reel or short - caption, hashtags, YouTube Shorts title and description, pinned or first comment, cover choice - and schedule it in this repo's auto-posting queue. Use when the user asks for a caption, hashtags, a title, a description, posting times, a content calendar entry, or to queue, schedule or publish a video.
---

# Publish pack

Lives in the episode's `NOTES.md`. Queueing is a separate, explicit step.

## Caption (Instagram / TikTok)

Only about the first 125 characters show before "more", so line 1 is a second hook, not a summary.

```
<Line 1: the question or the twist, with one emoji. Must make sense alone.>

<Lines 2–3: the payoff in plain words. One fact they can repeat.>

<Call to action tied to the share reason: "Save karo, family ko bhejo 🙏" / "What would you do? 👇">

#5–8 hashtags
```

- Write in the video's language (Hinglish video → Hinglish caption).
- One call to action. "Send this to someone who..." beats "like and follow".
- Hashtags: 2 broad (`#howitworks #animation`), 3–4 topic (`#upi #npci #upiscam`), 1–2 series or language (`#hinglish #andarkibaat`). No banned or irrelevant tags, no wall of 30.
- Never promise what the video does not deliver.

## YouTube Shorts

- **Title** ≤ 60 characters, the hook question plus `#shorts` and one topic tag: `UPI se paisa 2 second mein kaise pahunchta hai? #shorts #upi`.
- **Description**: two sentences restating the payoff with searchable words, then sources.

## First / pinned comment

One of: the safety tip restated, a question that is easy to answer, or a pointer to the sibling episode. It should start a thread, not repeat the caption.

## Cover

`export/cover.png`: the hook frame with the title visible, subject inside the centre 1080×1440. 2–4 words must be readable at grid size (about 1/8 scale). See `scene-animation` for making one.

## NOTES.md template

```markdown
# EP04: <title>
**Hook:** ...
**Beats:** ...
**Facts:** <claim> (source: <url>, checked <date>)
**Caption**
<the caption block>
- Shorts title: `...`
- Pinned comment: `...`
```

## Scheduling (only when asked)

`what_if/publish/queue.json` is read hourly by `.github/workflows/publish-reels.yml` and posts **publicly** to Instagram Reels and YouTube Shorts. Entries:

```json
{"id": "akb01", "post_at": "2026-11-20 13:30", "approved": true,
 "file": "andar_ki_baat/episodes/01_upi/export/upi_kaise_chalta.mp4",
 "cover": "andar_ki_baat/episodes/01_upi/export/cover.png",
 "instagram": {"caption": "...", "first_comment": "..."},
 "youtube": {"title": "...", "description": "...", "tags": ["upi", "shorts"]}}
```

- Times are in `config.timezone` (currently UTC; 13:30 UTC = 19:00 IST). Indian audience: 18:00–21:30 IST on weekdays, late morning on Sundays, as a starting point; adjust from the account's own insights.
- The file must be committed and pushed to `config.branch`, since the Action downloads it from GitHub.
- Dry run before committing: `python3 what_if/publish/publish.py plan`.
- Set `"approved": false` to stage a post without releasing it.
- Tell the user exactly what will go out and when, and get a yes, before `approved: true` lands on the publishing branch. A different-language series may belong on a different account: ask rather than assume.
- Cadence: a run of 3–4 sibling episodes two days apart beats one-off posts. Same file to every platform on the same day.

## After posting

Ask for (or read, if an analytics connector is available) the 48-hour numbers: views, average watch time or retention, likes, sends, saves, comments, follows. Compare within the series, then feed back: the hook of the best one becomes the template, the drop-off second of the worst one shows which beat to cut. Record it in the series `README.md`.
