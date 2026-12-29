#!/usr/bin/env python3
"""composite.py PROJECT PLATES SIM OUT SHOT [--range A B] [--step N] [--sheet FILE.png] [--fire-only FIRE:GAIN]
Writes SHOT_0000.png ... ; --sheet also makes one contact sheet to look at. --fire-only previews a sim without plates."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for a in ('project', 'plates', 'sim', 'out', 'shot'): ap.add_argument(a)
ap.add_argument('--range', type=int, nargs=2); ap.add_argument('--step', type=int, default=1); ap.add_argument('--sheet'); ap.add_argument('--fire-only'); a = ap.parse_args()
import cv2, numpy as np
from cine import core, comp
film = core.load_film(a.project); os.makedirs(a.out, exist_ok=True); x = comp.Ctx(film, a.shot, a.plates, a.sim); lo, hi = a.range or (0, x.shot.frames); ims = []
for f in range(lo, min(hi, x.shot.frames), a.step):
    if a.fire_only: n, g = a.fire_only.split(':'); x.depth0 = None; x.begin(f); im = x.grade(x.fire(np.zeros((x.H, x.W, 3), 'f4'), n, f, float(g), close=True))
    else: im = film.compose(x, f)
    if not np.isfinite(im).all(): sys.exit(f'{a.shot} frame {f}: not-a-number pixels')
    o = (im[..., ::-1]*255+.5).astype('u1'); cv2.imwrite(f'{a.out}/{a.shot}_{f:04d}.png', o, [cv2.IMWRITE_PNG_COMPRESSION, 2])
    if a.sheet: ims.append(cv2.resize(o, (960, int(960*x.H/x.W)), interpolation=cv2.INTER_AREA))
if 'off' in x.store: print(f"WARNING: from frame {x.store['off']} the move leaves the plate (smeared border): lower Shot.drift or raise Shot.margin")
if ims:
    if len(ims) % 2: ims.append(ims[-1]*0)
    cv2.imwrite(a.sheet, np.vstack([np.hstack(ims[i:i+2]) for i in range(0, len(ims), 2)]))
print('done', a.shot, lo, hi)
