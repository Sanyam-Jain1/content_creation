---
name: viral-ideas
description: Generate, research and rank short-form video ideas (Reels, Shorts, TikTok) for this studio's series or a new one. Use when the user asks for content ideas, viral ideas, topics, "what should I post", a content calendar or backlog, a new series concept, or hooks for a topic.
---

# Viral ideas

An idea is not a topic. "UPI" is a topic. "Your ₹10 never actually travelled anywhere" is an idea: it has a viewer, a surprise and a first frame. Deliver ideas.

## Method

1. **Fix the lane.** Which series (see `CLAUDE.md`), which viewer, which language. If it is a new lane, write one sentence: *"For [viewer], [format] about [territory], so they feel [payoff]."*
2. **Mine, don't brainstorm cold.** Pull raw material from at least three of these, with WebSearch where facts or freshness matter:
   - Things the viewer does daily without understanding (scan, swipe, whistle, tap, toll, OTP).
   - Common beliefs that are wrong, or right for a surprising reason.
   - Comment sections and "why does..." questions (Quora, Reddit, YouTube comments on big videos in the niche).
   - What already works: outliers in the niche (a video with far more views than that channel's normal). Note the *structure*, not the topic.
   - News with a mechanism behind it (a new rule, a price change, a viral clip people misunderstand).
   - The series' own hits and `IDEAS.md` / README backlog. Sequels and siblings of a winner are the safest bets.
3. **Shape each one** into the five parts below. If you cannot fill one, the idea is not ready.
4. **Score, cut, rank.** Use the rubric. Present the top 5–10, not 30.
5. **Verify the twist.** Search the surprising fact of every idea you present. Drop or reword anything you cannot source. Put the source next to it.

## The five parts of an idea

| Part | Test |
| --- | --- |
| **First frame** | A scene the viewer has lived, drawable in one image. If the first frame is a logo or a talking narrator, rework it. |
| **Hook line** | Under 10 words, on screen at frame 1, readable with the sound off. Uses "you/aap/tum" or a thing they own. See `hooks.md`. |
| **Wrong guess** | What they assume. You will kill it in the first 8 seconds. |
| **Twist** | One fact that makes them say "wait, what?". Sourced. Lands at 55–65 % of the runtime. |
| **Takeaway** | Why they save it or send it to someone ("send this to mummy", a scam warning, a money or safety tip, a flex fact). |

## Rubric (0–2 each, present only 8+/12)

| Criterion | 2 points when |
| --- | --- |
| Relatable | Most of the audience did this in the last week |
| Curiosity gap | The question is obvious, the answer is not |
| Surprise | The twist contradicts the default guess |
| Visual | Every beat can be shown, not just said |
| Share reason | There is a specific person the viewer will send it to |
| Makeable | Fits 30–60 s, facts are verifiable, the kit can draw it |

Instagram has said the signals that matter most are watch time, likes per reach and sends per reach. So rank "share reason" and "curiosity gap" above cleverness.

## Output

For each idea:

```
### <working title>            score 10/12
Hook (on screen): <LINE 1> / <LINE 2>
First frame: <one sentence>
Wrong guess → Twist: <...> → <...>  (source: <url>)
Takeaway: <...>
End-card question: <drives comments>
Series fit: <series> · sibling of <episode, if any>
```

Then: which one to make first and why, in two sentences. If the user wants a calendar, group ideas into runs of 3–4 siblings (same format, escalating) so each post feeds the next.

## Rules

- No idea whose twist depends on a number you have not checked.
- Nothing that needs a real person's likeness, a brand's logo as the subject, medical or financial advice presented as certain, or a recreation of someone else's video.
- Add the survivors to the series backlog (`<series>/README.md` "Next topics" or `IDEAS.md`) when the user accepts them.
- For breadth, the `trend-scout` agent can research one lane in parallel while you shape ideas. Use it when the user asks for research at scale.
