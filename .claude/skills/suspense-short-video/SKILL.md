---
name: suspense-short-video
description: Makes the finished animated video of a Hinglish suspense Short from an approved script, in the user's own toon 3D style (Gol-Matol cast, ink lines, three.js, all made by code, no video model). Covers staging the frames, voices, lip sync, sounds, acting, rendering with the graphics card, checking and joining. Use it whenever the user wants frames, a storyboard, a test clip, animation, lip movement, sound effects, a render or a final mp4 for one of these stories, wants to change or redo a shot, add a character or a place, or asks why a render is slow or how to use their GPU, even if they only say "make the frames", "animate it" or "shot 13 theek karo". For writing or checking the script itself use suspense-short-script.
---

# Suspense Short video

From an approved script to a finished 1080x1920 mp4. Everything is drawn by code in `lift-short/`; read `lift-short/README.md` for what each file is.

## The order of work

Each step is cheap compared with the next one, so show the user the result and get a yes before going on. A full render of a wrong pose costs the most.

1. **Script** approved (`stories/<name>.md`; skill suspense-short-script).
2. **Frames.** One still per shot, checked on one sheet. `references/engine.md` has the tools and the framing rules.
3. **Voices.** Ask before spending credits, and say the cost. `references/voices-and-sound.md`.
4. **Sound and timing.** `mix_<name>.py` puts the lines in order, adds the sounds and writes `voices/timing.json`. Pictures, lips and captions all follow that file, so the voices lead and nothing is timed by hand.
5. **Acting.** `film_<name>.js`: every shot is a function of its own time.
6. **Quick film**, small: `node make-film.mjs <name> --quick`. Look at it on sheets, fix, repeat.
7. **Full film**: `node make-film.mjs <name>`. It checks length, black and frozen parts and loudness, and goes on where it stopped.

Changing one shot later: edit it, then `node make-film.mjs <name> --redo=13`. Only that shot is drawn again. If the voices or their timing changed, every shot after the change is out of date: delete the pictures in `out/<name>-<size>`.

## A new story

Copy the folder `lift-short` to a sibling folder named after the story (the fonts are read from `../promo/fonts`). One folder per story, because `voices/timing.json` belongs to one film. Leave out `frames/`, `video/`, `out/` and `node_modules/`, then run `npm install` in it. Keep `engine/` (cast, set, look) and `render.mjs`; replace the voices, `education.js`, `animatic.js` (caption texts), `mix_edu.py` and `film_edu.js`. New places and props go in `engine/set.js`, new people in `CAST` in `engine/people.js`.

## What makes these films work

- **Do not give the secret away in the picture.** While the false helper helps: warm light, friendly hand, normal colours, smiling faces. No red, no grey skin, no scary sound. The viewer has to believe it as much as the family does.
- **Looks are spices.** Colour nearly everywhere. Sirf Laal (`LOOK.noir`, style 3) at the moment of the false climax and after the reveal. CCTV only as a camera angle, in some films, never to give the answer.
- **Flat 401 stays boarded up** behind the scene. The user likes it.
- **People react one after another**, not together: the child first, Khanna Uncle last. A delay of 0.1 to 0.4 s between them is what makes a group feel alive.
- **Something always moves**, but only one thing asks for attention: breath, blinks and small eye moves run by themselves (`ANIM.pose`); the shot adds one clear action and a slow camera.
- **Sounds are round, never sharp.** The user complained about pointed effects. Every effect fades in over a few milliseconds and the effects bus is cut above about 3.4 kHz.
- Characters, scripts and shots are original. Study other channels, never copy them.

## Checking

Do not trust the code, look at the pictures. Draw three moments of every shot (start, middle, end) at 360x640 and put them on one sheet with ffmpeg `tile`. Look for: a face or hand behind the question box or the captions, a head out of the frame, a hand that does not touch what it holds, a jump between two shots, a face with the wrong feeling. For lips, draw 6 neighbouring pictures of a close shot. Then say plainly what was checked and what was not: Claude cannot hear the sound, so ask the user to listen.

## Drawing speed

`render.mjs` tries the graphics card first and prints `drawing with: <card>`. If it prints "the processor", the card is not in use; `START-HERE.md` (in the main folder of the kit, or `lift-short/`) has the fixes. Start with `--workers=2`, then compare 1, 3 and 4 on a short piece: part of each picture is made by the processor, so more workers can help, until the card's memory is full.
