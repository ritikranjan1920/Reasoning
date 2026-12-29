# Wake

A 13 s film of the dot head starting up, made with the `animation-cinematic` skill
(on branch `claude/determined-goldberg-eahg7i`) and Blender. 1920x1080, 24 fps, letterboxed 2.39:1.

- `wake.mp4` and `wake_full.mp4` (higher bitrate) are the film; videos are kept out of git.
- `motion.py`: face motion from GNM (eyes, closed-lip smile, head turn, breathing) -> `motion.npz`. Run in the GNM environment:
  `python motion.py <folder with dots.npz and refined.npz from ../pipeline> motion.npz`
- `film.py`, `set.py`: shots, cameras, lights, gears and the swarm. `set.py` reads `motion.npz`, `dots.npz`
  and `props_pts.npz` from the folder above it, or from `FILM_DATA`.
- `sound/mix.py`: soundtrack from [earshot](https://github.com/Leonxlnx/earshot) renders, timed from `film.py`.

Render with the skill's `render.py <this folder> out A|B|C frames`, then `composite.py` and `finish.py`. About 70 minutes on 4 CPU cores.
