---
name: scene-animation
description: Design and animate the visuals of a reel in this repo's SVG cartoon engine (scenes.js), including characters, props, diagrams, motion, covers and thumbnails. Use when writing or fixing scenes.js, when the user asks for better animation, visuals, design, a new character or prop, a cover, or says a video looks static, cluttered or cheap.
---

# Scene animation

Each shot is one function in `<episode>/scenes.js`: `(st, shot, ctx) => svgString`, where `st` is seconds since the shot started. The engine calls it for every frame (30 fps) and layers the hook header, badge, captions, fx and end card on top. There is no timeline editor: **motion is a function of `st` and the cue times**. Kit reference: `kit.md`.

## Design rules

1. **One idea per frame.** One focal object, large (300–700 px), centred between y 500 and y 1250. If two things matter, show them one after the other.
2. **Show the sentence.** The object named in the line appears when the word is spoken: `if (st > cue(shot, 'bank')) ...`. Nothing important should be on screen before it is mentioned, except the setting.
3. **Something changes every 1.5–3 s.** A pop-in, a label, a zoom, a state change, a packet moving. A shot with one static picture and five seconds of talk is a retention hole.
4. **Enter with a pop, never a fade.** `pop(st, at)` (overshoot scale) for objects and labels; slams for big words; counters for numbers.
5. **Flat, bold, outlined.** Solid fills, `ink(6..9)` outlines, no gradients on objects, 4–6 colours per scene. Backgrounds are a single colour plus one texture (`halftone`, `rays`, a dot grid, tiles).
6. **Colour carries meaning.** Yellow `#ffd23f` = attention, red `#ff4d3d` = wrong / danger / minus, green `#2fbf71` = right / safe / plus, ink `#1d1b22` = outlines and tags. Give each episode its own background palette and change the background on every shot so cuts read as cuts.
7. **Text on art is a label, not a sentence.** 1–3 words, caps, ≥ 34 px, on a tag or with a thick stroke. The captions carry the sentences.
8. **Characters act.** Change `expr` with the line (neutral → shock → happy), point an arm at the thing, blink. Indian everyday cast: skin `C.skin[1..3]`, simple clothes, one identifying detail (bindi, mustache, cap).
9. **Diagrams build up.** Reveal nodes and arrows one cue at a time, dim what is not being discussed (`opacity 0.35`), and move a packet along the active path.
10. **Leave room.** Frame is 1080×1920. Readable zone: x 60–1020, y 190–1540. The hook header covers y 190–440 in shot 1, the badge sits at y 236–294 afterwards, captions occupy y ≈ 1310–1420 (at `capY` 1400). Keep labels out of the caption band, or move the band with `capY` (max 1540).

## Motion recipes

```js
const cue = (shot, k, d = 99) => (shot.cues && shot.cues[k] != null ? shot.cues[k] : d);
const pop = (st, at, d = 0.28) => back(clamp((st - at) / d, 0, 1));           // 0 → overshoot → 1
const cam = (z, cx, cy, inner) => `<g transform="translate(540,960) scale(${z}) translate(${-cx},${-cy})">${inner}</g>`;

// appear on a word
if (st > t) s += g(`translate(${x},${y}) scale(${pop(st, t)})`, thing);
// move A → B over 0.6 s starting at a cue
const k = ease(clamp((st - t) / 0.6, 0, 1)); const px = lerp(ax, bx, k), py = lerp(ay, by, k);
// idle life: bob, wobble, blink
const bob = Math.sin(st * 2) * 10; const blink = st % 3 < 0.12 ? 1 : 0;
// impact wobble that dies out
const wob = Math.sin((st - t) * 30) * 8 * Math.exp(-(st - t) * 3);
// push-in on the key moment
return cam(lerp(1, 1.6, ease(clamp((st - t) / 0.8, 0, 1))), 540, 900, s);
// looped particles (steam, rain, bubbles): phase from time + a per-particle hash
const ph = (st * 1.2 + hash(i)) % 1; s += circ(x0 + hash(i + 2) * w, y0 - ph * h, 8, '#fff', `opacity="${1 - ph}"`);
// stamp / slam
s += g(`translate(540,900) rotate(-14) scale(${lerp(2.4, 1, easeOut(clamp((st - t) / 0.18, 0, 1)))})`, stampSvg);
```

Use `shot.step`, `shot.mode` or any custom key from `script.json` to reuse one scene function across several shots (a diagram that advances, a cross-section in three states).

## Workflow

1. Read the build output for cue names and times. Sketch each shot in one comment line: setting, focal object, what happens at each cue.
2. Write props as small functions that take `(x, y, scale, options)` and return SVG, anchored at their base. Reuse them across shots.
3. Render stills at two times per shot and **look** (see `make-reel` gate one). Fix overlaps and anything unreadable at phone size: view the still at 25–30 % scale; if a label cannot be read, it is too small.
4. Performance: a frame is re-built 30 times a second. Cache heavy static geometry (hundreds of stones) in a module-level object keyed by its parameters.

## Covers and thumbnails

The cover is a still from the hook shot, chosen so that: one face or object is clear, the hook title is fully visible, and the subject sits inside the centre 1080×1440 (Instagram grid crop). 2–4 words of title, never the whole question. Render it with `--stills <t>` and save as `export/cover.png`. If no frame works as a cover, change the hook scene until one does: the cover should be a real frame, so the first second of the video matches the thumbnail people tapped.

## Common faults

| Fault | Fix |
| --- | --- |
| Character hidden behind a counter or prop | Draw order: later strings paint on top. Feet `y` must sit above the prop's top edge |
| Vehicle looks like it reverses | The front (engine) must lead in the direction of travel |
| Label clipped at the frame edge | Estimate tag width ≈ chars × size × 0.66 + 50 and keep it inside x 60–1020 |
| Captions collide with a label | Move the label above y 1280, or set `capY` for the shot |
| ₹ renders in a different font | Luckiest Guy has no ₹; it falls back to Montserrat. Use `font: FONT, weight: 900` for money labels |
| Emoji look different across machines | Avoid emoji for meaning-critical marks; draw ✓ ✗ as paths or use plain characters |
