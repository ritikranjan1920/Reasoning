# The engine

Everything is a pure function of time. Never use `Math.random()` or the clock: the same picture number must always give the same picture, or a render that is continued or shared between workers will flicker. For chance use `hash(i, n)`, for a slow drift `wob(t, seed, speed)`.

## Files
- `engine/toon.js`: `toon(color, opts)` paint, `put(group, geo, mat, {id, crease, ink, cast, line, red})`, shapes `box ball egg limb strip grid`, `LOOK`, `RIM`, `openPicture(canvas, W, H, SS)` which returns `draw(scene, camera, look)`. Units are metres. Anything with `red: 1` stays red in Sirf Laal.
- `engine/people.js`: `CAST`, `person(scene, who, pose)`, `hand(skin, kind, side, opts)`, `aim(hand, dir, palm)`, `HANDS`.
- `engine/set.js`: `lift(scene, {hide, open, f4, lamp, floor, planks, building})`, `grille`, `helpline`, `laddoo`, `phone`, `torch`, `beam`, `lantern`.
- `shots.js`: lights `lamp spot night`, `boxOf`, `scared`, `stranger`, and `words()` for the question box, captions and lesson cards.
- `education.js`: staging of the 21 stills. `film_edu.js`: their acting.

## A pose
```js
person(s, 'neha', {
  at: [x, 0, z], yaw, lean: [forward, side], twist, down,
  look: [x, y, z],            // a point in the world; turns the head
  nod: [up/down, left/right, tilt],
  face: { mouth: 'flat|wavy|o|talk|scream|grin|grit', mw, bend, brow: [inner, outer], iris: [x, y], open, pupil, sweat },
  L: { to: [x, y, z], hand: 'open|relax|grip|point|hold|reach|flat|claw', dir, palm, pole }, R: {...},
});
```
`to`, `dir` and `palm` are in world coordinates. `pupil` under about 0.98 makes the solid black eyes open white with fear, so keep it at 1 while people feel safe. `hand` also takes `[bend[4], thumb, spread]`, which is how one hand shape blends into another (`fingers('open', 'hold', k)`).

## A film shot
```js
'13': (s, A) => {
  A.once('set', () => lift(s, {...}));      // built one time, kept for the whole shot
  A.once('light', () => lamp(s, 0.95));     // lights too
  A.dim('light', k);                        // brightness of those lights, 0 to 1
  person(s, 'neha', {...});                 // people are built again for every picture
  return look(A, eyeStart, eyeEnd, lookStart, lookEnd, fovStart, fovEnd, { bloom, vignette, jolt, style, fx });
}
```
`A.t` seconds in this shot, `A.d` its length, `A.T` seconds in the film, `A.k(a, b)` 0 to 1 between two times, `A.at(line, word)` when a spoken word starts in this shot (use it to time a gesture to a word), `A.temp(s)` a group for things rebuilt each picture. Move something kept with `A.once` by setting its position; do not build it again.

Breath, blinks, small eye moves and lips are added by `ANIM.pose` for everybody. Lips come from `voices/words.json`: each Hindi letter gives a mouth shape and the loudness of the voice gives the opening.

## Framing for a phone
- The question box covers the top 18%, captions sit around 70%, and YouTube's buttons cover the right edge low down. Faces and the important action belong between 25% and 65% of the height.
- Two or three heads fit across a vertical frame. Put short people in front.
- Camera moves are slow (5 to 10% closer over a shot). Shake only for a hit, and let it die in under a second.
- Hide the wall between camera and people with `hide: ['front', 'gate']`.

## Drawing
```bash
node render.mjs 03,17 --story=education --size=360x640 --out=check   # stills
node render.mjs --film=edu --from=300 --to=360 --every=10 --size=360x640 --out=check
```
`--looks=file.json` draws chosen pictures: `[["name", pictureNumber, {}], ...]`. `--film=NAME` runs `film_NAME.js`. `--gpu=on|off|auto`. Pictures that are already in the folder are skipped, so empty the folder after changing a shot.
