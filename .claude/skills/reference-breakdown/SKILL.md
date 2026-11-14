---
name: reference-breakdown
description: Analyse a reference video, reel or channel the user links (Instagram, YouTube, TikTok) and turn it into a reusable format for this studio. Use when the user shares a link and says "make something like this", "why did this go viral", "study this channel", or asks for a competitor or format analysis.
---

# Reference breakdown

Goal: learn the **structure** that makes the reference work, then build something original on it. Never reuse its name, characters, artwork, exact script, voice or audio.

## Get the material

1. Fetch the page (the `web-fetch` agent or WebFetch). Instagram: if `/reels/<id>/` returns a login stub, try `/p/<id>/` and `/reel/<id>/`. Collect: account, caption, hashtags, series name and episode number, likes, comments, post date, top comments.
2. If the video file is available locally, run `python3 tools/qa.py <file> --n 18 --stt auto` and open the contact sheet: you get the shot rhythm, the on-screen text and the transcript.
3. If only the page text is available, say so. State which parts of the analysis are read from the page and which are inferred. Do not describe visuals you have not seen.
4. Look at 5–10 other posts from the account when you can: which got far more engagement than the rest, and what do those share?

## What to extract

| Layer | Questions |
| --- | --- |
| Promise | What does the first frame and first line promise? Who is it for? |
| Structure | Beat by beat with timestamps: hook, wrong guess, mechanism, twist, takeaway, ending. Where is the twist as a % of runtime? |
| Retention devices | Captions style, cuts per 10 s, zooms, counters, a second voice, a running gag, a countdown, a question held open |
| Share reason | Who would a viewer send this to, and why? What are the comments actually about? |
| Packaging | Cover, title text, series badge, caption first line, hashtags, call to action |
| Numbers | Likes vs. that account's usual, comments per like (high = debate or utility), saves or shares if shown |

## Deliver

1. **The format in one paragraph**, named by its structure ("daily-life mystery → mechanism → safety tip").
2. **A beat sheet template** with timings that a script can be poured into.
3. **What we keep, what we change.** Our own name, characters, art, voice, examples.
4. **Three topic ideas** in that format (hand to `viral-ideas` for shaping and fact checks).
5. If the user wants it built: continue with `reel-script`, then `make-reel`.

Save a useful breakdown as `<series>/REFERENCES.md` so the next episode starts from it.
