# Matchstick to Campfire (Blender)

A 19.8-second film, 2.39:1 inside 1920×1080, 24 fps. No downloaded models, textures or footage.

| Time | Shot | Beat |
|---|---|---|
| 0–5.5 s | A, strike | Macro: match dragged on the striker, sparks, white-hot flare, steady flame, char creeping along the wood |
| 5.5–9.8 s | B, tinder | Match touches dry grass; a glowing ring spreads, straw chars, small flames rise |
| 9.8–12.8 s | C, blaze | Low angle: flames wrap the logs, embers glow in the bark |
| 12.8–19.8 s | D, reveal | Slow pull back: tent, pines, mist, stars, spark bursts, fade to black |

## Files

- `layout.py`: timing, cameras, placement, flicker. Change the film here.
- `scene.py`: builds the sets in Blender and renders them with Cycles, one plate per light.
- `firesim.py`: 3D fluid solver for the `match`, `tinder` and `camp` fires.
- `comp.py`: mixes light plates, ray-marches the fire against scene depth, adds burn spread, sparks, haze, stars, bloom and grade.
- `audio/`: sound design, sources and finished soundtrack; `cues.py` takes its timing from `layout.py`.
- `render_all.sh`, `finish.sh`: Blender queue, then final encode.

## Rebuild

    python -m venv v && v/bin/pip install bpy numba scipy opencv-python-headless OpenEXR
    ./render_all.sh $PWD/v/bin/python $PWD/out/plates
    v/bin/python firesim.py out/sim match 103 .8; v/bin/python firesim.py out/sim tinder 74 .8; v/bin/python firesim.py out/sim camp
    for s in "A 0 132" "B 0 104" "C 0 72" "D 0 168"; do v/bin/python comp.py out/plates out/sim out/frames $s; done
    ./finish.sh v/bin/python out/frames out match-to-campfire.mp4

`bpy` needs the Python version its wheel was built for (3.13 here).
