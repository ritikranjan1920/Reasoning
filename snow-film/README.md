# After the Storm

13.75 seconds, 1920×1080 (2.39:1), 24 fps. A snow-loaded spruce forest at dawn; one bough lets go in slow motion, then a whole tree.
Made with the `animation-cinematic` skill (`.claude/skills/animation-cinematic`).

- `film.py`: shots, powder simulation, compositing. `set.py`: forest, bough and breaking snow. `bough.npz`: paths of the falling pieces, written by `set.py`.
- `materials.json`: snow, ice, sun and clear-sky values from [physicallybased.info](https://physicallybased.info) (CC0). Bark and needle colours, the extra reddening of the low sun and the scattering depth scale are our own.
- `mix_sound.py`: soundtrack from the film's own timing. All sounds are [earshot](https://github.com/Leonxlnx/earshot) renders: `step/powder` ×8 (`pw_1`…), `drop/sack` ×6 (`sack_1`…), `fall/air` ×3 (`air_1`…), `wind/trees`, `wind/mountain` (`wind`), `rain/leaves` (`hiss`), `twigs/snap` (`twig`), `crow/caw` (`raven`). No music.

Extra passes to render besides the usual ones: `C depth_after`, `C sun_after`, `C sky_after`; shot B is rendered as `frames`.
