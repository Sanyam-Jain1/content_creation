# Kit cheat sheet (`what_if/engine/kit.js`)

```js
const K = root.Kit;
const { W, H, INK, C, clamp, lerp, ease, easeOut, easeIn, back, hash, p, rad, R, ink, g, shade,
        limb, circ, face, head, person, sidePerson, mini, phone, crack, burst, speedLines,
        vignette, halftone, rays, text } = K;
```

## Helpers

| Call | Returns |
| --- | --- |
| `R(x, y, w, h, fill, extra)` | rect |
| `circ(x, y, r, fill, extra)` | circle |
| `ink(w = 8)` | outline attributes: `stroke="#1d1b22" stroke-width=w` with round joins. Put inside a tag: `<path d="..." fill="#fff" ${ink(6)}/>` |
| `g(transform, inner, extra)` | group |
| `text(x, y, str, size, fill, {font, weight, stroke, strokeCol, anchor, extra})` | cartoon text (Luckiest Guy, outlined). `stroke: 0` for no outline. Montserrat: `{font: "'Montserrat',sans-serif", weight: 900}` |
| `limb([[x,y],...], width, colour)` | outlined tube through points (arms, hoses, cables) |
| `shade(hex, amt)` | lighter (+) or darker (−) colour |
| `burst(x, y, r, n, col, rot)` | starburst |
| `rays(cx, cy, col1, col2, rot, n)` | full-frame sunburst background |
| `halftone(id, col, opacity, size)` | full-frame dot texture (unique `id` per use) |
| `vignette(id, strength)` | dark corners |
| `speedLines(t, col, opacity, n)` | motion streaks |
| `crack(x, y, r, seed, progress)` | crack lines |
| `hash(n)` | stable pseudo-random 0..1 (use instead of `Math.random`, which would flicker) |
| `clamp, lerp, ease, easeIn, easeOut, back(t)` | easing; `back` overshoots |
| `p(t, start, dur)` | progress 0..1 of `t` through a window |

`C`: `C.yellow, C.red, C.white, C.cream, C.skin[0..5], C.shirts[0..9], C.hair[0..5]`.

## Characters

```js
const P = person({ x: 540, y: 1300, s: 1, skin: C.skin[1], shirt: '#2ec4b6', pants: '#2f3b55',
                   hair: 'short', hairColor: '#1d1b22', expr: 'happy', armL: [20, 10], armR: [95, 80] });
s += P.svg;            // P.hands.l / P.hands.r = hand positions in the person's local space (multiply by s, add x,y)
```

- `x, y` = feet. Height ≈ 430 × `s`. Head centre at `y − 350·s`, radius 78·s.
- `expr`: neutral, happy, shock, worried, determined, focus, pain, relaxed, sleep, strain.
- `hair`: tuft, short, long, bun, curly, cap.
- `armL` / `armR`: `[upperDeg, foreDeg]` from straight down, positive = outward/up. `[95, 80]` points sideways, `[150, 170]` raised, `[12, -55]` hands in front (holding something).
- `legs`: stand, tiptoe, sit. Extras: `blink` 0..1, `look: [x, y]`, `glasses`, `sweat`, `blush`, `pj`, `sleeve: 'short'`, `rot`, `extra` (SVG appended in local space).
- `sidePerson({x, y, s, mode: 'walk'|'run'|'tiptoe', phase: st * 10, lean})` walks or runs facing right.
- `mini(x, y, s, seed, {t})` tiny crowd person; loop it for crowds.
- `face(hx, hy, r, {expr, look, blink})` puts a face on any object (a cooker, a coin, a stone).
- `phone(w, h, {screen, time, notes, back})` centred at 0,0: wrap in `g('translate(...) rotate(...)')`.

## Engine overlays you get for free (`player.js`)

Hook header (shot with `"header": true`), series badge, word-by-word captions, `fx` slams / counters / tags, cut flash, camera punch-in on alternate lines, shake on `shakeWords`, end card, film grain. Do not redraw these in scenes. To draw a persistent HUD over every shot, export `__overlay: (t, shot, ctx) => svg` in `root.Scenes`.

## Props already drawn (copy and adapt)

| Prop | Where |
| --- | --- |
| QR code, QR standee, payment soundbox, chai glass, kettle, bank building, currency note, stopwatch, speech bubble, mascot "cop", envelope packet | `andar_ki_baat/episodes/01_upi/scenes.js` |
| Pressure cooker (cutaway, steam, whistle), gas stove + flame, thermometer, gauge, kitchen wall, mountains | `andar_ki_baat/episodes/02_pressure_cooker/scenes.js` |
| Train engine + coaches, track side view, cross-section with stones, rain | `andar_ki_baat/episodes/03_railway_gitti/scenes.js` |
| Cat, skyscraper, sock drawer, room interiors, x-ray, hospital | `what_if/episodes/*/scenes.js` |
