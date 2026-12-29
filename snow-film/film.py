"""After the Storm: a snow-loaded pine lets go of its snow. Units: metres."""
import json, os
import numpy as np, cv2
from cine.core import Cam, Fire, Shot, flick, mix, ss
from cine.comp import Sparks, tex, NOISE, FBM

FPS, W, H = 24, 1920, 804
EXTRA_PASSES = ['sun', 'sky']                       # shot C adds sun_after and sky_after: the tree without its load
unit = lambda v: np.array(v, float) / np.linalg.norm(v)
SUNS = {'A': unit([-.34, 1., .27]), 'B': unit([-.34, 1., .27]), 'C': unit([-.95, .62, .44])}      # direction towards the sun: low and behind; more from the side in C for a rim
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'materials.json')))       # values from physicallybased.info
SUNC = (np.array(D['sun']['color']) * D['sun']['low']).astype('f4'); SKYC = np.array(D['sky']['color'], 'f4') ** 1.4
def fall_drag(size, slow=1.):
    """Drag that gives a snow lump of this diameter its real terminal speed, from the density of fresh snow."""
    return 9.81 * slow / np.sqrt(4 / 3 * size * D['snow']['density'] * 9.81 / (1.25 * .5))

# ---------- shot B: one bough, slow motion ----------
SLOW = .36                                          # film time -> real time
REL = 40                                            # frame the slab lets go
def release(x):  return REL + 9 * (1 - np.clip(x / 1.15, 0, 1))       # from the tip inwards
def spring(f):
    """Upward lift of the tip in metres once unloaded: fast rise, damped swing. Before that, a tremble."""
    t = max(0., (f - REL - 5) / FPS * SLOW); up = .19 * (1 - np.exp(-5.2 * t) * np.cos(2 * np.pi * 2.3 * t)) if t > 0 else 0.
    return up + .0035 * np.sin(f * 1.9) * ss(14, 24, f) * (1 - ss(REL, REL + 6, f))

def camA(f): d = f / 96;  return Cam([.8 - .5 * d, -9.5 + .9 * d, 1.75 + .1 * d], [-.35, 6, 3.35], 30, W, H)
def camB(f): d = f / 108; return Cam([.66 + .05 * d, -1.72 + .10 * d, -.20 + .03 * d], [.60, 0, -.075 + .02 * d], 44, W, H)
def camC(f): d = f / 126; return Cam([2.6 - .25 * d, -3.6, 1.15 + .1 * d], [.45, 6.2, 2.95 - .45 * d], 30, W, H)
SHOTS = {'A': Shot(96, camA, 48, focus=(0, 7, 3), fstop=8., drift=.7, smooth=90),
         'B': Shot(108, camB, focus=(.58, 0, 0), fstop=2.6, animated=True),
         'C': Shot(126, camC, 63, focus=(0, 7, 3), fstop=8., drift=.7, smooth=90)}

# ---------- powder ----------
TREE = np.array([0., 7.2])                          # hero tree, 11 m tall
here = os.path.dirname(os.path.abspath(__file__))
def pieces():
    """Paths of the falling pieces, written by set.py when shot B is built: start, velocity, release frame, size."""
    return np.load(here + '/bough.npz') if os.path.exists(here + '/bough.npz') else None
def slab(c, v, t0, f):
    """Position of piece(s) at frame f: a short slide along the bough, then free fall. Shared with set.py."""
    s = np.maximum(0., (f - t0) / FPS * SLOW); g = np.maximum(s - .03, 0); k = np.minimum(s, .16)
    return c + v * (s * 1.3)[..., None] + np.stack([1.1 * k ** 2, 0 * s, -.5 * 9.81 * g ** 2], -1), s
def powderB(t, g):
    q = pieces(); f = t * FPS; n = (.35 + .5 * g.noise(t, 0, 6) + .4 * g.noise(t, 1, 10)).clip(0, 1.2); p, s = slab(q['c'], q['v'], q['t'], f)
    a = ss(0, .02, s) * (1 - ss(.10, .42, s)) * np.clip(q['r'] / .03, .35, 1.) * .9; o = g.blobs(p + [0, 0, .012], q['r'] * (.55 + 1.6 * s), a)
    up = ss(REL + 6, REL + 9, f) * (1 - ss(REL + 14, REL + 24, f)); x = np.linspace(.1, 1.12, 26); w = (x + .45) / 1.62                 # dust shaken off as the bough springs up
    o = np.maximum(o, g.blobs(np.stack([x, .05 * np.sin(x * 40), .02 - .1 * w ** 2 + spring(f) * w ** 2], 1), np.full(26, .022), up * .55 * (.5 + .5 * np.sin(x * 53))))
    return o * (.35 + .65 * n)
def front(f): return 7.2 - 6.6 * ss(2, 84, f)      # height the avalanche has reached in shot C
_r = np.random.default_rng(31); N = 230; Z0 = _r.uniform(.9, 8.4, N); A0 = _r.uniform(np.pi * .80, np.pi * 2.20, N); Q0 = np.clip((10.4 - Z0) * .30, .3, 2.6) * _r.uniform(.45, 1., N)
LOAD = np.stack([TREE[0] + Q0 * np.cos(A0), TREE[1] + Q0 * np.sin(A0), Z0], 1); LV = np.stack([_r.normal(0, .25, N) + .35 * np.cos(A0), _r.normal(0, .2, N) + .35 * np.sin(A0), 0 * Z0], 1); LR = _r.uniform(.09, .24, N) * np.clip((11 - Z0) / 7, .5, 1.1)
_f = np.arange(0, 126, .25); LT = np.array([(_f[np.argmax(q)] if q.any() else 999.) for q in (front(_f) <= z + _r.normal(0, .35) for z in Z0)]) + _r.uniform(-3, 7, N)                 # each load goes when the slide from above reaches it
def loads(f): s = np.maximum(0., (f - LT) / FPS); return LOAD + LV * s[:, None] + np.stack([0 * s, 0 * s, -.5 * 9.81 * .62 * s ** 2], 1), s
def powderC(t, g):
    f = t * FPS; p, s = loads(f); n = (.35 + .55 * g.noise(t, 0, 5) + .4 * g.noise(t, 1, 9)).clip(0, 1.2)
    return g.blobs(p, LR * (.8 + .9 * s), ss(0, .05, s) * (1 - ss(.35, .85, s)) * .95 * (p[:, 2] > .05)) * (.3 + .7 * n)
zero = lambda t, g: np.zeros(g.n, 'f4')
FIRES = {'bough': Fire(n=(112, 90, 180), dx=.0085, org=(-.12, -.38, -.78), frames=108, source=zero, smoke_source=powderB, buoy=1.27, lift=-.60, confine=.55, substeps=3, smoke_decay=.75,
                       drag=.5, noise=(5., 2.), force=lambda t, g, T: (.05 * flick(t, 3, .4) + .02, .04 * flick(t, 6, .4), 0.)),
         'cascade': Fire(n=(224, 120, 176), dx=.041, org=(-3.5, 4.2, -.2), frames=126, source=zero, smoke_source=powderC, buoy=9.8, lift=-.30, confine=.62, substeps=3, smoke_decay=.24,
                         drag=.7, noise=(7., 3.), force=lambda t, g, T: (.14 + .22 * flick(t, 3, .3), -.06, 0.))}

# ---------- compositing ----------
def crystals(seed, n, box, size):
    """Ice crystals already hanging in the air, drifting."""
    lo, hi = np.array(box, float)
    def spawn(f, r, sub):
        m = r.poisson(n / sub); return r.uniform(lo, hi, (m, 3)), r.normal(0, .05, (m, 3)) + [.06, 0, -.10], r.uniform(1.5, 4., m), r.uniform(*size, m)
    return spawn
def crumbs(f, r, sub):
    """Small lumps and grains that come off with the slab."""
    x = r.uniform(.03, 1.12, 20); x = x[np.abs(release(x) + 3 - f) < 5]; x = x[:max(1, int(len(x) * .8))] if len(x) else x; n = len(x)
    pre = r.poisson(.55 / sub) if 16 < f < REL else 0; x = np.concatenate([x, r.uniform(.3, 1.1, pre)]); n = len(x)
    return np.stack([x, r.normal(0, .10, n), r.uniform(-.06, .02, n)], 1), np.stack([r.normal(.02, .07, n), r.normal(0, .08, n), r.normal(-.05, .10, n)], 1), r.uniform(1.2, 2.6, n), .00025 + .0010 * r.random(n) ** 3
def lumps(f, r, sub):
    """Clods and grains thrown off by the loads while they fall."""
    p, s_ = loads(f); on = np.where((s_ > 0) & (s_ < .5) & (p[:, 2] > .2))[0]; n = r.poisson(len(on) * 1.1 / sub); i = r.choice(on, n) if n else np.zeros(0, int)
    return p[i] + r.normal(0, .12, (n, 3)), LV[i] + r.normal(0, .45, (n, 3)) + np.stack([0 * s_[i], 0 * s_[i], -4. * s_[i]], 1), r.uniform(.5, 1.5, n), .002 + .015 * r.random(n) ** 3

def daylight(c, im, sky_mask, depth):
    """Sky, haze between the trees and light shafts from the sun, in plate space."""
    SUN = SUNS[c.name]; cam = c.cam0; yy, xx = np.mgrid[0:cam.h, 0:cam.w].astype('f4'); sx, sy, _ = cam.project(cam.pos + SUN * 1000); r = np.hypot(xx - sx, yy - sy) / cam.w; up = np.clip((cam.h * .75 - yy) / cam.h, 0, 1)
    sky = (np.array([.26, .36, .56], 'f4') * (1 - .60 * up)[..., None] + np.array([1.25, .79, .42], 'f4') * np.exp(-r * 4.6)[..., None] + np.array([9., 6.6, 4.], 'f4') * np.exp(-(r / .020) ** 2)[..., None])
    m = sky_mask[..., None]; d = np.minimum(depth, 120); fog = 1 - np.exp(-np.clip(d - 13, 0, 200) / 42); fog = cv2.GaussianBlur(fog, (0, 0), 1.1); fc = np.array([.17, .24, .37], 'f4') + np.array([.90, .60, .36], 'f4') * np.exp(-r * 3.6)[..., None]
    im = im * (1 - .82 * fog[..., None]) + fc * fog[..., None] * .62; im = im * (1 - m) + sky * m
    q = cv2.resize(sky * m, (cam.w // 4, cam.h // 4), interpolation=cv2.INTER_AREA); o = q.copy(); n = 40; mx, my = np.meshgrid(np.arange(cam.w // 4, dtype='f4'), np.arange(cam.h // 4, dtype='f4')); a = np.zeros_like(q)
    for i in range(n):                                              # shafts: smear the visible sky away from the sun
        k = 1 - .75 * i / n; a += cv2.remap(o, (sx / 4 + (mx - sx / 4) * k).astype('f4'), (sy / 4 + (my - sy / 4) * k).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (.955 ** i)
    a = cv2.resize(cv2.GaussianBlur(a / 18, (0, 0), 2), (cam.w, cam.h), interpolation=cv2.INTER_CUBIC); return im + np.maximum(a, 0) * np.array([1., .80, .56], 'f4') * .17 * np.exp(-r * 1.2)[..., None]
def forest(c, f):
    st = c.store
    if 'sky' not in st:
        st['sky'] = cv2.GaussianBlur((c.depth0 > 300).astype('f4'), (0, 0), 1.1); p = c.points(); q = tex(NOISE[4], p[..., 0] * 900 + p[..., 2] * 300, p[..., 1] * 900 + p[..., 2] * 700); st['glint'] = np.clip(q - 2.35, 0, 1) * (c.depth0 < 40); st['ph'] = tex(NOISE[3], p[..., 0] * 400, p[..., 1] * 400 + p[..., 2] * 300)
    after = 0.; sk, dep = st['sky'], c.depth0
    if c.name == 'C':
        z = c.points()[..., 2]; after = ss(-.2, .5, z - front(f) - .15)[..., None].astype('f4') * float(ss(3, 10, f)); c.use_depth('depth_after', after[..., 0])
        if 'sky2' not in st: st['sky2'] = cv2.GaussianBlur((c._p['depth_after'] > 300).astype('f4'), (0, 0), 1.1)
        a = after[..., 0]; sk = sk * (1 - a) + st['sky2'] * a; dep = np.where(a > .5, c._p['depth_after'], c.depth0)
    pl = lambda n: c.plate(n) if c.name != 'C' else c.plate(n) * (1 - after) + c.plate(n + '_after') * after
    sun = pl('sun'); im = sun * SUNC * 1.35 + pl('sky') * SKYC * .95
    if 'tint' not in st: a = 13. / D['ice']['abbe']; st['tint'] = (1 + a * 2 * np.sin(st['ph'][..., None] * 5 + np.array([0, 2.1, 4.2]))).astype('f4')     # ice splits light only slightly
    im = im + (st['glint'] * np.clip(np.sin(st['ph'] * 9 + f * .16), 0, 1) ** 3)[..., None] * st['tint'] * sun * SUNC * 14
    return c.to_view(daylight(c, im, sk, dep))
LIGHT = dict(amb=(1.12, 1.00, .92), lit=(0., 0., 0.))
def neutral(im, k=1.12, m=.97):
    """Takes the violet out of shaded snow: green never far below red and blue."""
    im[..., 1] = np.maximum(im[..., 1], .5 * (im[..., 0] + np.minimum(im[..., 0] * k, im[..., 2])) * m); return im
def compose(c, f):
    c.begin(f); st = c.store
    if c.name == 'B':
        if 'cr' not in st: st['cr'] = Sparks(108, crumbs, FPS, rise=-9.81 * SLOW ** 2, drag=fall_drag(.004, SLOW), turb=.05, freq=9., seed=5); st['ice'] = Sparks(108, crystals(8, 2.2, ([-.4, -.5, -.6], [1.6, 1.2, .7]), (.0003, .0008)), FPS, rise=-.02, drag=.3, turb=.05, freq=6., seed=9, warm=60)
        im = c.real(); im = c.fire(im, 'bough', f, 0., smoke=4.2, close=True, shade=1.2, cut=.10, **LIGHT)
        g = st['cr'].draw(f, c.cam, None, 1.1, (1.0, .92, .84)); im += .45 * g + .75 * cv2.GaussianBlur(g, (0, 0), 1.7) + st['ice'].draw(f, c.cam, None, 1.6, (1.4, 1.1, .8))
        im = neutral(im, 1.25, 1.)
        return c.grade(im, 1.22, bloom=1.3)
    if 'ice' not in st: st['ice'] = Sparks(c.shot.frames, crystals(4, 9., ([-7, -7, .2], [7, 6, 7]), (.0010, .0028)), FPS, rise=-.02, drag=.3, turb=.12, freq=1.5, seed=3, warm=70)
    im = neutral(forest(c, f))
    if c.name == 'C':
        if 'lu' not in st: st['lu'] = Sparks(126, lumps, FPS, rise=-9.81, drag=fall_drag(.016), turb=.6, freq=2., floor=.05, seed=8)
        im = c.fire(im, 'cascade', f, 0., smoke=3.4, shade=1.3, cut=.045, **LIGHT) + st['lu'].draw(f, c.cam, c.depth, .8, (1.05, .90, .75))
    im += st['ice'].draw(f, c.cam, c.depth, 1.5, (1.5, 1.15, .8))
    e = ss(0, 14, f) if c.name == 'A' else 1 - ss(104, 125, f); return c.grade(im, .95 * e, bloom=1.25)
