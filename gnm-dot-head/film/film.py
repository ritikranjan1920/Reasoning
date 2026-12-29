"""Wake: 13 s. A dormant machine head made of dots starts up. Units: centimetres, z up, the face looks towards -y."""
import numpy as np
from cine.core import Cam, Shot, flick, mix, ss
from cine.comp import Sparks
FPS, W, H = 24, 1920, 804
EXTRA_PASSES = []
BAY = np.array([-6.9, -7.6, 31.0])              # gear bay, on the head's own right
AX = np.array([-.95, -.28, .12])                # outward from the bay
LAMP, GEARS = 14, 26                            # A: light stutters on, gears engage (frames)
BUILD, BUILT = 6, 92                            # B: dots start to arrive, last one lands
OPEN, GOLD, SMILE = 26, 39, 72                  # C: lids part, golden eye lights, smile
EYE = np.array([2.9, -11.1, 30.0])

def camA(f):
    d = ss(-20, 95, f); return Cam(BAY + AX * (18.5 - 4.5 * d) + mix([1.5, -5.0, 4.2], [.5, -1.6, 2.4], d), BAY + mix([0, -.3, 1.3], [0, -.1, .9], d), 66, W, H)
def camB(f):
    d = ss(-10, 118, f); a = np.radians(-132 + 64 * d); r = 92 - 24 * d
    return Cam([r * np.cos(a) , r * np.sin(a) , 27 + 4 * d], [0, 0, 26.5 + 1.2 * d], 36, W, H)
def camC(f):
    d = ss(-10, 128, f); return Cam(mix([13, -49, 30.0], [5, -42, 29.8], d), mix([.8, -4, 28.2], [.4, -4, 27.3], d), 41, W, H)

SHOTS = {'A': Shot(frames=84, cam=camA, focus=tuple(BAY + [0, 0, 0]), fstop=.28, animated=True),
         'B': Shot(frames=108, cam=camB, focus=(0, -4, 28), fstop=.35, animated=True),
         'C': Shot(frames=120, cam=camC, focus=(0, -10, 30), fstop=.45, animated=True)}

def lamp(f):
    """The bay light: two stutters, then steady with a small unrest."""
    s = max(.55 * (LAMP <= f < LAMP + 2), .8 * (LAMP + 5 <= f < LAMP + 7), ss(LAMP + 10, LAMP + 15, f)); return s * (1 + .10 * flick(f / FPS, 3, 1.2))
def gold(f): return max(.5 * (GOLD <= f < GOLD + 2), ss(GOLD + 4, GOLD + 12, f)) * (1 - ss(87, 90, f) + ss(93, 98, f)) * (1 + .05 * flick(f / FPS, 5, .6))

def sparks():
    hits = {GEARS: 5, GEARS + 2: 4, 47: 3, 66: 2}
    def spawn(f, r, sub):
        n = hits.get(int(f), 0) if f == int(f) else 0
        return BAY + [-.6, .0, 1.6] + r.normal(0, .12, (n, 3)), r.normal(0, 1, (n, 3)) * [6, 9, 6] + [-10, -6, 9], r.uniform(.2, .65, n), r.uniform(.003, .008, n)
    return Sparks(84, spawn, FPS, rise=-60, drag=1.2, turb=6, freq=1.5, seed=4)

def compose(c, f):
    c.begin(f); im = c.real()
    if c.name == 'A':
        im = im + c.store.setdefault('sp', sparks()).draw(f, c.cam, None, 1.6) + c.glow(BAY + [0, 0, 1.5] + [-.6, 0, 0], 3.0, (.016, .007, .002)) * lamp(f); e = 1.15 * ss(0, 12, f)
    if c.name == 'B': e = 1.1 * ss(0, 8, f)
    if c.name == 'C': im = im + c.glow(np.asarray(c.film.EYE), .9, (.050, .025, .007)) * gold(f); e = 1.1 * (1 - ss(108, 119, f))
    return c.grade(im, e, bloom=1.2)
