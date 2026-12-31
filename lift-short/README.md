# Aadhi Raat, Lift Do Floor Ke Beech Ruk Gayi

Vertical (1080x1920) animated Short in toon 3D. Characters, lift and hand are all made by code (three.js); no video model and no downloaded 3D models.

- `SCRIPT.md`: the 1 minute script
- `shots.js`: the 16 frames (who stands where, camera, light, caption). Edit this to change a frame.
- `engine/people.js`: the cast (Neha, Golu, Dadi, Khanna Uncle), faces, hands, poses
- `engine/set.js`: the lift, the building, props
- `engine/toon.js`: cel shading, ink lines, final grade
- `frames/`: with captions, `frames/clean/`: without, `frames/storyboard.jpg`: all on one sheet
- `frames/ink-red/`: the "sirf laal" look: ink black and white, red only on danger and clues. Draw it with `--noir=1`. `panels.py` makes the split-panel page.
- `frames/styles/`: six looks of the same moment (`all-styles.jpg`). `styles.py` makes the sheet; the looks are in `STYLE` in `engine/toon.js`.
- `frames/characters/`: four ways to draw the same cast. Draw any frame with `--people=1`, `2` or `3` (designs A, B, C).
- `frames/gol-matol/`: **the chosen version**: Gol-Matol cast, with the red and camera looks on suspense shots only (now the default when you render).
- `frames/education/`: **the current story**, 21 frames of `../stories/lift-education.md`. Staged in `education.js`; draw with `node render.mjs --story=education`.
- `voices/`: the recorded Hindi lines; `mix_edu.py` mixes them with the sounds and writes `voices/timing.json`. `animatic.js` + `animatic.py` make `video/lift-voice-draft.mp4`.
- `video/lift-beech-mein-ruk-gayi.mp4`: **the finished film**.
- `thumb.js` + `thumb.py`: the thumbnails of the lift Short (`../channel-art/lift-short/`).
- `brand.js`: banner and profile photo of the channel Kissa 112 (`../channel-art/`).
- `film_edu.js`: the acting of all 21 shots, with lips that follow `voices/words.json`. Draw it with `node render.mjs --film=edu --from=0 --to=2438 --out=folder` (it goes on where it stopped).

```bash
npm install
node render.mjs                        # all frames as PNG
node render.mjs 10,12 --size=540x960   # some frames, small
```
`node make-film.mjs edu` makes the whole film in `out/` (sound, pictures, joining, checks). Setup on a new computer, graphics card: `START-HERE.md`. The Poppins fonts are read from `../promo/fonts`.
