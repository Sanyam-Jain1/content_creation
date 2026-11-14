# script.json reference

```jsonc
{
  "slug": "upi_kaise_chalta",              // export file name
  "title": "UPI se paisa 2 second mein kaise pahunchta hai?",
  "fps": 30,
  "tempo": 1.0,                            // extra speed-up after TTS (1.12 for ElevenLabs "Brian", 1.0 for edge-tts with a rate)
  "voice": {"engine": "edge", "name": "madhur", "rate": "+14%"},   // omit for ElevenLabs
  "hook": {"line1": "UPI SE PAISA", "line2": "2 SECOND MEIN KAISE?", "pulse": "do"},  // pulse = cue name in shot 1 that pops line 2
  "badge": "ANDAR KI BAAT · 01",           // small series tag, top left, after the hook shot
  "endCard": {"shot": "end", "cue": "end", "title": "SAVE KARO, FAMILY KO BHEJO", "sub": "AGLA TOPIC? COMMENT KARO ↓"},
  "score": {"engine": "synth", "bpm": 108, "key": "D", "seed": 7,
            "sections": {"A": {"mood": "curious", "level": 1}, "B": {"mood": "bright", "level": 2}}},
  // or ElevenLabs music: "score": {"A": "prompt...", "B": "prompt..."}  and  "sfx": {"kind": ["prompt", seconds]}
  "shots": [
    {
      "id": "hook", "scene": "stall",      // scene = function name exported by scenes.js
      "music": "A",                        // score section for this shot
      "header": true,                      // show the hook title (first shot only)
      "lead": 0.15, "tail": 0.2,           // silence before the first line / after the last (seconds)
      "minDur": 0,                         // force a minimum shot length
      "flash": false, "whoosh": false,     // disable the cut flash / the automatic whoosh into this shot
      "punch": false,                      // disable the camera punch-in on alternate lines
      "capY": 1400,                        // caption baseline; never above 1540. "nocap": true hides captions
      "musicGain": 0,                      // 0 = dead-silent beat
      "step": 2, "mode": "rain",           // any extra keys are passed to the scene function as shot.<key>
      "cues": {"ting": {"word": "ting!"}, "box": {"word": "prapt", "offset": -0.3}, "late": {"at": 4.2}},
      "sfx": [{"kind": "chime", "word": "ting!", "gain": 0.8}, {"kind": "flame", "at": 0.0, "gain": 0.4}],
      "fx": [{"word": "do", "type": "counter", "from": 1, "to": 2000, "count": 1.4, "y": 640, "size": 190, "label": "CRORE+ HAR MAHINE", "commas": true},
             {"word": "scam", "type": "slam", "text": "SCAM!", "color": "#ff4d3d", "y": 700, "rot": -8},
             {"at": 1.0, "type": "tag", "text": "NPCI", "x": 540, "y": 600, "dur": 2}],
      "shakeWords": [["Nahi.", 1]],        // [word, occurrence]
      "lines": [
        {"text": "Chai ke dus rupaye, scan kiya, aur ting!",
         "say": "चाय के दस रुपये, scan किया, और टिंग!",
         "emph": ["ting!"], "show": {"dus": "₹10"},
         "gap": 0.15,                      // pause before this line (not the first)
         "voice": "swara", "rate": "+0%", "vpitch": "+25Hz",   // per-line voice override (edge)
         "pitch": 1.45}                    // post-processing pitch (tiny / helium voice)
      ]
    }
  ]
}
```

## Anchors

`{"word": "bank", "occ": 2, "offset": -0.1}` = 0.1 s before the second time "bank" is spoken in this shot. Matching ignores case and punctuation. `{"at": 1.5}` = seconds from the shot start. Cue times reach the scene as `shot.cues.<name>` (seconds into the shot).

## Voices

| Name | Engine | Use |
| --- | --- | --- |
| `madhur` | edge, hi-IN male | Hinglish narrator. Reads Devanagari + Latin English |
| `swara` | edge, hi-IN female | Mummy, a machine voice (add `vpitch`) |
| `en-IN-PrabhatNeural` | edge, Indian English male | Punchlines in Latin-script Hinglish; English narration |
| `en-IN-NeerjaNeural`, any `en-US-*` / `en-GB-*` | edge | English series without a key |
| Brian (default) | ElevenLabs `eleven_v3` | WHAT IF? narrator. Needs `ELEVENLABS_API_KEY`. Supports `[whispers]` style tags |

## Score moods (synth)

`bright` (I–V–vi–IV), `curious` (vi–IV–I–V), `tense` (i–♭VI–♭VII–v), `warm` (I–vi–IV–V). `level` 0 = pad + pluck, 1 = + tabla and hats, 2 = full groove. Change `seed`, `key` and `bpm` per episode so episodes do not sound identical.

## Sound kinds available without a key

Library (`what_if/assets/sfx/`): alarm, battery, big_gasp, birds, blackout, boing, bone_crack, bus, buzzer, calculator, cash, crickets, crowd_gasp, ding, door_rip, drawer, freeze, gasp, grunt, heartbeat, hospital, impact, jar, meow, munch, phone_tap, plate, pop, purr, rain, rewind, riser, run, scratch, shiver, shop, shrink, sigh, siren, slide_whistle, slowmo, sparkle, spill, squeeze, stamp, stomach, strain, tennis, thud, tick, tiptoe, tv, unfreeze, whoosh, wind, wind_cold, wood_smash, xray.

Synth (`what_if/engine/synth.py`): cooker_whistle, steam_hiss, boil, flame, chime, train_clack, train_horn, gravel, thunk. Add a new one as a small function in `synth.py` and register it in `SFX`.
