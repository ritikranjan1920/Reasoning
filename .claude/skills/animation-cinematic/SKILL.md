---
name: animation-cinematic
description: Make photoreal, film-like 3D animations and short films with Blender, from an idea to a finished MP4 with sound - path-traced sets, simulated fire, smoke and snow powder, moving firelight, sparks, embers, burning and charring, moonlit nights, macro close-ups, depth of field, camera moves, film grade. Use whenever the user asks for a cinematic, realistic or movie-quality animation, a Blender animation or render, a short film, trailer shot, title shot or product shot, or a scene with fire, flames, candles, matches, torches, campfires, embers, smoke, mist, falling snow, powder, forests, winter or night scenes, even if they only say "make an animation of ..." and want it to look real. Also use to change, re-render or extend a film made with it. Not for flat motion graphics, UI, charts, SVG, CSS or browser animations that must run live; use animation-rendering for those.
---

# Animation Cinematic

Turns an idea into a rendered film on an ordinary CPU. The approach: path-trace each set **once per light** in Blender, simulate fire in 3D, and combine them per frame in Python. Flicker, exposure, burn and colour then change in seconds instead of re-rendering for an hour, which is what makes several rounds of improvement affordable. Quality comes from those rounds.

`S` below is this skill's `scripts/` folder. Never write project files into the skill.

## Workflow

### 1. Treatment
Turn the request into 1-5 shots with times and one sentence each: what must read, where the light comes from, how the camera moves. Prefer 4-20 s in total. Show the user the short table and continue without waiting, unless a choice would change the whole film.

Choose framings that avoid what looks fake: keep hands, faces and people out of frame or in silhouette, hide a hard transition behind a cut, let darkness hide unfinished edges.

### 2. Set up
```bash
bash S/setup.sh VENV                      # Blender 5 as a Python module, numba, OpenCV, OpenEXR
cp -r <skill>/templates/candle PROJECT    # a complete working film: read it, then replace its content
```
A film is two files:
- `film.py`: `FPS`, `SHOTS`, `FIRES` and `compose(c, f)`, which returns the finished frame.
- `set.py`: `build(kit, film, shot, pass_)` makes the objects; optional `moon(kit, shot)`; `animate(shot, f)` for moving objects.

`references/api.md` lists every option and helper. Read it before writing the two files.

### 3. Preview everything small, and look
```bash
P=VENV/bin/python
$P S/render.py    PROJECT OUT/lo SHOT all --scale .4 --spp 16
$P S/simulate.py  PROJECT OUT/simlo FIRE --scale .55
$P S/composite.py PROJECT OUT/lo OUT/simlo OUT/f0 SHOT --step 16 --sheet OUT/sheet.png
```
This takes a minute or two per shot. Open the sheet, name the single worst flaw, fix it, repeat. Expect 3-6 rounds. Do not start a full render to find out whether something looks right.

When a flame, warp or light looks wrong, look it up in `references/lessons.md` before experimenting: most first tries fail in ways already solved there.

### 4. Full render
Only when every shot's preview is right. Run it in the background; finished files are skipped, so the same command resumes after an interruption.
```bash
$P S/render.py    PROJECT OUT/r SHOT all --scale 1 --spp 48
$P S/simulate.py  PROJECT OUT/sim FIRE
$P S/composite.py PROJECT OUT/r OUT/sim OUT/f SHOT
```
Time one plate first and tell the user an honest estimate. If a plate takes more than about 3 minutes, lower `--spp` to 28 and `--scale` to .8: the denoiser, depth of field and film grain hide it.

After changing `set.py` or a light, delete that shot's old plates, or they will be reused. A finer simulation grid changes the flame's shape a little, so check the sheet again.

### 5. Sound
Read `references/sound.md`. Take cue times from `film.py`, never by eye.

### 6. Finish and check
```bash
$P S/finish.py PROJECT OUT/f film.mp4 --sound soundtrack.wav
```
It checks for missing frames and motion pops, letterboxes, encodes, and counts the frames in the result. Look at a contact sheet of the final file and at one full-size frame per shot. Report what was made, what you checked, and what is still imperfect; say plainly that you cannot hear the audio.

If the `animation-rendering` skill is available and the user wants a written audit, its template works for these films.

## Choosing plates or real frames

| The thing that moves | Use |
|---|---|
| Fire, smoke, sparks, light, burn, camera drift | Plates: one render per light, everything else in `compose` |
| Falling powder, mist, dust | Plates plus a simulation with negative `lift`; render a second set of plates (`sun_after`, `depth_after`) if the fall uncovers something |
| A solid object (a match being struck, a door, breaking snow) | `Shot(animated=True)` and `render.py ... frames`; read them in `compose` |
| An object that arrives and then stays still | Animated frames for the arrival, then plates; cross-fade over 6 frames, with the **same camera and light positions** |

Real frames cost 10-60 s each, plates a few minutes per shot. Keep animated spans short.

## What makes it look like film

- One motivated light source against a dim cool one. Fire is warm (1, .42, .13), night is blue. Let most of the frame be dark.
- Light must react: drive the plates with `c.brightness(fire, f)` and `flick()`, each light with its own seed, so shadows shift.
- Depth: something soft in front or behind, focus on the subject, mist or falloff on far things.
- Daylight: put a low sun behind the subject, sky light at about half its strength, haze that grows with distance, and light shafts.
- For real materials, take colour, roughness and IOR from https://physicallybased.info (CC0; the data is at https://api.physicallybased.info/materials and /lightsources) and keep them in a `materials.json` with their source.
- Small slow camera moves. A drift of a few per cent is enough.
- Sparks finer and fewer than feels right; bloom gentle; `grade()` once, last.
- Anticipation and aftermath: a shiver before the gust, smoke after the flame.

## Limits to tell the user

Fire, smoke, mist, falling snow and powder, and still sets are strong. Water, cloth, hair, characters and crowds are not covered by this engine and would be new work in Blender. A 6 s shot takes roughly 15-30 minutes on 4 CPU cores and a 20 s film a few hours; a GPU helps only the Blender part.
