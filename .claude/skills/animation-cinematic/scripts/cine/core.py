"""Cameras, timing helpers and the declarations a film.py is made of. No Blender or numba needed here."""
import importlib.util, os, sys
from dataclasses import dataclass, field
import numpy as np

def ss(a, b, x):
    """Smoothstep 0..1 between a and b."""
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
def flick(t, seed=0, rate=1.):
    """Smooth layered flicker, roughly -1..1. Deterministic, so light, fire and comp can share it."""
    s = 0
    for i, (f, a) in enumerate([(1.3, .35), (2.9, .3), (5.3, .22), (8.7, .13)]):
        s = s + a * np.sin(2 * np.pi * f * rate * t + seed * 7.1 + i * 2.3 + 1.7 * np.sin(t * f * .9 * rate + seed + i))
    return s

class Cam:
    """Pinhole camera, z up, 36 mm sensor width. fpx = focal length in pixels."""
    def __init__(s, pos, tgt, lens, w=1920, h=804):
        s.pos, s.tgt, s.lens, s.w, s.h = np.array(pos, float), np.array(tgt, float), float(lens), w, h
        f = s.tgt - s.pos; s.f = f / np.linalg.norm(f)
        r = np.cross(s.f, [0, 0, 1]); s.r = r / np.linalg.norm(r); s.u = np.cross(s.r, s.f); s.fpx = s.lens / 36 * w
    def project(s, p):
        """World point(s) -> x px, y px, depth."""
        d = np.asarray(p, float) - s.pos; z = d @ s.f; zz = np.maximum(z, 1e-6)
        return s.w / 2 + s.fpx * (d @ s.r) / zz, s.h / 2 - s.fpx * (d @ s.u) / zz, z
    def plate(s, margin):
        """Same view on a wider canvas: spare picture for camera moves."""
        return Cam(s.pos, s.tgt, s.lens / margin, int(s.w * margin) // 2 * 2, int(s.h * margin) // 2 * 2)

@dataclass
class Light:
    name: str; pos: tuple; radius: float; watts: float = 40.; color: tuple = (1., .42, .13)

@dataclass
class Shot:
    """cam(f) is the planned move. The set is rendered once, from plate_frame; drift scales how much of the move is used.
    animated=True renders real Blender frames instead (for objects that move)."""
    frames: int; cam: object; plate_frame: int = 0; lights: list = field(default_factory=list)
    focus: tuple = None; fstop: float = 2.8; drift: float = .4; margin: float = 1.10; smooth: float = 55.; animated: bool = False
    def plate_cam(s): return s.cam(s.plate_frame).plate(s.margin)
    def view(s, f):
        if s.animated: return s.cam(f)
        a, b = s.cam(s.plate_frame), s.cam(f); k = s.drift
        return Cam(a.pos + k * (b.pos - a.pos), a.tgt + k * (b.tgt - a.tgt), a.lens * 1.03, a.w, a.h)

@dataclass
class Fire:
    """One simulated fire. Lengths, speeds and buoy are in the film's units (buoy = units/s^2).
    source(t, g) -> heat 0..1.6 on the grid g (X, Y, Z, R arrays, g.noise(t, 0|1), g.dx).
    burn (heat lost per second, number or function of t) sets the height: height ~ rise speed / burn."""
    n: tuple; dx: float; org: tuple; frames: int; source: object
    burn: object = 3.; buoy: float = 9.; confine: float = .3; substeps: int = 3; prerun: int = 0
    force: object = None        # force(t, g, T) -> (ax, ay, az) accelerations, or None
    smoke: float = .3; smoke_source: object = None; smoke_decay: float = .55
    lift: float = .35           # how strongly smoke itself rises, as a fraction of buoy; negative = heavy, falling powder or mist
    drag: float = 0.            # sideways air drag per second: how fast a gust dies
    updraft: tuple = None       # (speed, radius, z_from): standing flow, stops mushroom-shaped starts
    logs: list = field(default_factory=list)   # capsules (p, q, radius) the flow goes around
    noise: tuple = (4., 2.)     # source noise feature sizes, in cells
    seed: int = 3

def load_film(project):
    """Import film.py from the project folder."""
    p = os.path.join(os.path.abspath(project), 'film.py'); sys.path.insert(0, os.path.dirname(p))
    sp = importlib.util.spec_from_file_location('film', p); m = importlib.util.module_from_spec(sp); sys.modules['film'] = m; sp.loader.exec_module(m); return m
