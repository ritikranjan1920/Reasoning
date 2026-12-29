#!/usr/bin/env python3
"""simulate.py PROJECT OUT FIRE [--scale .6] [--frames N]   run one fire from film.FIRES. Look at it with composite.py --fire-only."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(description=__doc__)
for a in ('project', 'out', 'fire'): ap.add_argument(a)
ap.add_argument('--scale', type=float, default=1.); ap.add_argument('--frames', type=int); a = ap.parse_args()
from cine import core, fire
film = core.load_film(a.project); fire.simulate(film.FIRES[a.fire], a.fire, a.out, film.FPS, a.scale, a.frames)
