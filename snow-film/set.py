"""The forest (shots A, C) and the loaded bough (shot B)."""
import numpy as np, json, os, math
import bpy
from mathutils import Vector, noise as mn
MATS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'materials.json')))
B = {}

def snow_mat(k, name='snow', size=1., scatter=0.):
    """Colour, roughness and IOR come from materials.json."""
    d = MATS['snow']; m = k.Mat(name); s = 1 / size; v = m.coord((s, s, s)); a, b, c = m.noise(v, 6, 6, .6), m.noise(v, 60, 5, .65), m.noise(v, 380, 2, .6)
    col = tuple(d['color']); m.base(m.blend(m.ramp(a, [(.3, 0.), (.7, 1.)]), tuple(x * .96 for x in col), col), d['roughness'], .5); m.b.inputs['IOR'].default_value = d['ior']
    m.bump(m.math('ADD', m.math('ADD', m.math('MULTIPLY', a, .8), m.math('MULTIPLY', b, .30)), m.math('MULTIPLY', c, .10)), .05 * size, .9)
    if scatter: m.translucent(1., tuple(d['scatter']), scatter)
    return m

def spruce(k, H, green, snow, load=1., keep=lambda z: True, seed=0):
    """Spruce with drooping boughs and a pillow of snow on each one. Returns meshes (needles, snow)."""
    r = np.random.default_rng(seed); V, F, tn, SV, SF = [], [], [], [], []; z = H * .07; nv = ns = 0
    while z < H * .985:
        fr = 1 - z / H; L0 = .16 + .30 * H * fr ** .85 * .92; nb = int(6 + 6 * fr); a0 = r.uniform(0, 6.28)
        for b in range(nb):
            zb = z + r.uniform(-.14, .14) * min(1, 3 * fr); a = a0 + 6.283 * b / nb + r.uniform(-.4, .4); L = L0 * r.uniform(.6, 1.15); on = keep(z); d = np.array([np.cos(a), np.sin(a), 0]); sd = np.array([-np.sin(a), np.cos(a), 0]); dr = r.uniform(.42, .62) if on else r.uniform(.24, .36)
            ld = load if on else .42
            curve = lambda t: np.array([0, 0, zb])[None] + d[None] * (L * t)[:, None] + np.array([0, 0, 1.])[None] * (-dr * L * t + .20 * L * t * t)[:, None]
            m = int(9 + L * 20); t = (np.arange(m) + .5) / m; P = np.repeat(curve(t), 2, 0); sg = np.tile([-1, 1], m); T = np.repeat(t, 2); tl = (.12 + .36 * L * .42 * (1 - T)) * r.uniform(.75, 1.2, 2 * m)
            dd = d[None] * r.uniform(.5, .9, (2 * m, 1)) + sd[None] * (sg * r.uniform(.6, 1., 2 * m))[:, None]; dd[:, 2] = r.uniform(-.55, -.10, 2 * m); dd /= np.linalg.norm(dd, axis=1)[:, None]
            u = np.cross(dd, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1)[:, None]; u[:, 2] += r.uniform(-.7, .7, 2 * m); w = r.uniform(.013, .026, 2 * m)[:, None]
            Q = np.stack([P - u * w, P + u * w, P + dd * tl[:, None] + u * w * .15, P + dd * tl[:, None] - u * w * .15], 1).reshape(-1, 3); V.append(Q); F.append(np.arange(8 * m).reshape(-1, 4) + nv); nv += 8 * m; tn.append(np.repeat(np.clip(T * .7 + r.uniform(0, .3, 2 * m), 0, 1), 4))
            if L > .22 and r.random() < (.80 * load if on else .34):                     # snow pillow: a closed, lumpy lens lying on the bough
                nu, nw = max(9, int(L * 17)), 13; tt = np.linspace(.10, r.uniform(.93, 1.03), nu); C = curve(tt); env = np.sin(np.pi * np.clip((tt - tt[0]) / (tt[-1] - tt[0]), 0, 1)) ** .42
                hw = (.05 + .105 * L * (1 - .55 * tt)) * env * r.uniform(.8, 1.15) * (1 if on else .7); th = (.075 + .060 * L * (1 - .4 * tt)) * env * ld; s = np.linspace(-1, 1, nw); dome = np.sqrt(np.clip(1 - s ** 2, 0, 1)); sx = r.uniform(0, 99)
                gu, gw = L / nu, .22 * L / nw; N1 = np.array([[mn.noise(Vector((i * gu * 3.6, j * gw * 3.6, sx))) for j in range(nw)] for i in range(nu)]); N2 = np.array([[mn.noise(Vector((i * gu * 11, j * gw * 11, sx + 9))) for j in range(nw)] for i in range(nu)])
                clump = np.clip(1 + 1.15 * np.array([mn.noise(Vector((i * gu * 4.5, 0, sx + 30))) for i in range(nu)]), .22, 1.7); hw = hw * (.55 + .45 * clump); th = th * clump          # piles and thin places along the bough
                X = hw[:, None] * s[None] * (1 + .45 * N1 + .22 * N2); top = th[:, None] * dome[None] ** .5 * (1 + .38 * N1 + .42 * N2); sag = -.30 * hw[:, None] * s[None] ** 2
                Vt = C[:, None] + sd[None, None] * X[..., None] + np.array([0, 0, 1.]) * (top + sag + .012)[..., None]; Vb = C[:, None] + sd[None, None] * X[..., None] * .96 + np.array([0, 0, 1.]) * (sag - .018 * dome[None])[..., None]
                i, j = np.arange(nu - 1)[:, None] * nw, np.arange(nw - 1)[None]; q = np.stack([i + j, i + nw + j, i + nw + j + 1, i + j + 1], -1).reshape(-1, 4); n = nu * nw; SV += [Vt.reshape(-1, 3), Vb.reshape(-1, 3)]; SF += [q[:, ::-1] + ns, q + n + ns]; ns += 2 * n
        z += .15 + .24 * fr
    tv, tf = k.tube([(0, 0, 0), (0, 0, H * .5), (0, 0, H)], [.014 * H, .008 * H, .01], 12); V.append(tv); F.append(tf + nv); tn.append(np.zeros(len(tv)))
    return k.mesh('spruce', np.concatenate(V), np.concatenate(F), green, False, {'tone': np.concatenate(tn)}), (k.mesh('load', np.concatenate(SV), np.concatenate(SF), snow, True) if SV else None)

def drift(k, x, y): return .32 * k.fractal(x * .16, y * .16, 3.) + .07 * k.fractal(x * .7, y * .7, 8.) + .012 * k.fractal(x * 3., y * 3., 1.)
def forest(k, film, shot, after):
    r = np.random.default_rng(4); d = MATS['bark']; g = k.toned('needles', [(0, tuple(x * .22 for x in d['color'])), (.35, (.012, .026, .013)), (1, (.040, .070, .034))], .6); sn = snow_mat(k)
    k.terrain(lambda x, y: drift(k, x, y), sn, 90., 420)
    T = [spruce(k, h, g, sn, 1., seed=i) for i, h in enumerate((11., 8.5, 10., 6.5, 12.5))]
    def put(m, x, y, rot, s=1.):
        for o in m:
            if o: k.obj(o, (x, y, drift(k, x, y) - .12), (0, 0, rot), s)
    hero = spruce(k, 11., g, sn, 1.12, seed=77) if not after else spruce(k, 11., g, sn, 1.12, keep=lambda z: False, seed=77)
    put(hero, *film.TREE, .4)
    pts = [tuple(film.TREE)]
    for x, y, i, s in ((-5.6, 9.5, 1, 1.), (4.9, 10.5, 2, 1.), (-9.5, 6.5, 4, .9), (8.8, 7.5, 0, .95), (-3.4, 4.9, 3, .33), (3.3, 5.2, 3, .27), (6.2, 3.8, 3, .40)): put(T[i], x, y, r.uniform(0, 6), s); pts.append((x, y))
    for _ in range(1500):
        x, y = r.uniform(-38, 38), r.uniform(12, 62); sx = film.SUNS['A'][0] / film.SUNS['A'][1] * (y + 8) + .5
        if abs(x - sx) < 1.0 + .035 * y or any((x - a) ** 2 + (y - b) ** 2 < (2.3 + .02 * y) ** 2 for a, b in pts): continue      # keep a gap where the sun looks through
        pts.append((x, y)); put(T[r.integers(5)], x, y, r.uniform(0, 6.28), r.uniform(.75, 1.25))
        if len(pts) > 95: break
    R = k.rocks(sn, 3, 5)                                                    # buried shrubs and stones
    for _ in range(26):
        x, y = r.uniform(-9, 9), r.uniform(-4, 11); s = r.uniform(.12, .42)
        if math.hypot(x - film.TREE[0], y - film.TREE[1]) > 1: k.obj(R[r.integers(3)], (x, y, drift(k, x, y) - .15 * s), (0, 0, r.uniform(0, 6)), (s * 1.3, s, s * .55))

# ---------- the bough ----------
def twigs(r):
    """List of polylines: main stem along x, side shoots, second order shoots."""
    t = np.linspace(0, 1, 40); main = np.stack([-.45 + 1.62 * t, .02 * np.sin(5 * t), .02 - .02 * t - .13 * np.clip(t - .25, 0, 1) ** 1.6], 1); out = [(main, .0085 * (1 - .75 * t) + .001)]
    for i, u in enumerate(np.linspace(.20, .97, 25)):
        p = main[int(u * 39)]; sg = 1 if i % 2 else -1; L = (.34 * (1 - .72 * max(u - .25, 0)) + .03) * r.uniform(.8, 1.15); a = np.radians(r.uniform(42, 58)) * sg; q = np.linspace(0, 1, 22); d = np.array([np.cos(a), np.sin(a)])
        s = np.concatenate([p[None, :2] + d[None] * (L * q)[:, None], (p[2] - .05 * L * q - .22 * L * q ** 2 + r.uniform(-.01, .02) * q)[:, None]], 1); out.append((s, .0030 * (1 - .7 * q) + .0006))
        for j, w in enumerate(np.linspace(.30, .92, 6)):
            o = s[int(w * 21)]; b = a + np.radians(r.uniform(35, 55)) * (1 if j % 2 else -1); l = L * .38 * (1 - .5 * w) * r.uniform(.8, 1.2); e = np.linspace(0, 1, 9); out.append((np.stack([o[0] + np.cos(b) * l * e, o[1] + np.sin(b) * l * e, o[2] - .16 * l * e - .2 * l * e ** 2], 1), .0016 * (1 - .6 * e) + .0004))
    return out
def needles(tw, r, per_m=1500):
    P, D = [], []
    for p, _ in tw[1:] + [(tw[0][0][10:], 0)]:
        seg = np.linalg.norm(np.diff(p, axis=0), axis=1); L = seg.sum(); n = int(L * per_m); c = np.concatenate([[0], np.cumsum(seg)]) / L; u = r.uniform(0, 1, n); q = np.stack([np.interp(u, c, p[:, i]) for i in range(3)], 1); T = np.stack([np.interp(u, c, np.gradient(p[:, i])) for i in range(3)], 1); T /= np.linalg.norm(T, axis=1)[:, None]
        v = r.normal(size=(n, 3)); v -= (v * T).sum(1)[:, None] * T; v /= np.linalg.norm(v, axis=1)[:, None]; P.append(q); d = T * r.uniform(.55, .95, (n, 1)) + v; D.append(d / np.linalg.norm(d, axis=1)[:, None])
    P, D = np.concatenate(P), np.concatenate(D); n = len(P); l = r.uniform(.010, .019, n)[:, None]; A = np.cross(D, [0, 0, 1.]); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9; Bn = np.cross(D, A); rad = .00055
    ring = [A * np.cos(a) + Bn * np.sin(a) for a in (0, 2.094, 4.189)]; V = np.stack([P + x * rad for x in ring] + [P + D * l + x * rad * .25 for x in ring], 1).reshape(-1, 3); o = np.arange(n)[:, None, None] * 6; F = (o + np.array([[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])[None]).reshape(-1, 4)
    return V, F, np.repeat(r.uniform(0, 1, n), 6)
def pillow(tw, r):
    """Signed distance grid of the snow resting on the bough: smooth union of flattened blobs, roughened."""
    h = .0052; lo, hi = np.array([-.42, -.30, -.26]), np.array([1.24, .30, .17]); n = np.ceil((hi - lo) / h).astype(int); ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]; D = np.full(n, .2, 'f4'); k = .016
    for ti, (p, _) in enumerate(tw):
        big = r.uniform(.75, 1.2)                                  # some shoots carry more than others, some are bare
        if ti and r.random() < .16: continue
        for c in (p[::2] if ti == 0 else p[:int(len(p) * .80)][::3 if len(p) > 9 else 4]):
            if r.random() < .10: continue
            edge = 1 - .60 * min(abs(c[1]) / .28, 1); a = (r.uniform(.026, .043) * edge + .005) * big; b = (r.uniform(.024, .046) * edge + .004) * big; q = c + [r.normal(0, .006), r.normal(0, .006), b * .62]
            s = [slice(max(int((q[i] - lo[i] - .12) / h), 0), min(int((q[i] - lo[i] + .12) / h), n[i])) for i in range(3)]
            if any(x.stop <= x.start for x in s): continue
            X, Y, Z = np.meshgrid(*[ax[i][s[i]] for i in range(3)], indexing='ij'); zz = Z - q[2]; d = (np.sqrt(((X - q[0]) / a) ** 2 + ((Y - q[1]) / a) ** 2 + (zz / np.where(zz > 0, b, b * .45)) ** 2) - 1) * min(a, b)
            m = D[s[0], s[1], s[2]]; e = np.clip(k - np.abs(m - d), 0, None) / k; D[s[0], s[1], s[2]] = np.minimum(m, d) - e * e * k * .25
    from scipy.ndimage import gaussian_filter
    N = sum(gaussian_filter(r.normal(size=n).astype('f4'), g) * w * g ** 1.5 * 6.5 for g, w in ((9, .0052), (4, .0030), (1.5, .0015)))
    return gaussian_filter(D, .8) + N, lo, h
def surface(k, D, lo, h, mat, name):
    from skimage.measure import marching_cubes
    if D.min() > -h or D.max() < h: return None
    V, F, _, _ = marching_cubes(np.pad(D, 1, constant_values=.05), 0.); return k.mesh(name, V * h + lo - h, F[:, ::-1], mat, True) if len(F) > 24 else None

def bough(k, film):
    r = np.random.default_rng(12); tw = twigs(r); sn = snow_mat(k, 'snowB', .30, MATS['snow']['scale']); d = MATS['bark']; bk = k.Mat('twig'); v = bk.coord((1, 1, 1)); n = bk.noise(v, 90, 6); bk.base(bk.blend(n, tuple(x * .45 for x in d['color']), tuple(d['color'])), d['roughness'], .3); bk.bump(n, .004, .9)
    g = k.toned('needleB', [(0, (.020, .046, .020)), (.7, (.050, .095, .038)), (1, (.11, .13, .045))], .42); g.b.inputs['Transmission Weight'].default_value = 0.
    stems = k.mesh('stems', *k.join([k.tube(p, q, 9) for p, q in tw]), bk); V, F, tone = needles(tw, r); nd = k.mesh('needlesB', V, F, g, True, {'tone': tone}); k.obj(stems); k.obj(nd)
    D, lo, h = pillow(tw, r); X = lo[0] + np.arange(D.shape[0]) * h
    stay = D.copy(); stay[X > .02] += .5; grain = D + .012 + .010 * np.sign(r.normal(size=D.shape)) * 0
    whole = surface(k, D, lo, h, sn, 'slab'); B['whole'] = k.obj(whole)
    from scipy.ndimage import gaussian_filter
    left = surface(k, np.where(X[:, None, None] > .86, .05, 0) + np.where(X[:, None, None] < .02, D, D + .027 + .009 * np.clip(gaussian_filter(r.normal(size=D.shape).astype('f4'), 1.6) * 9, -1, 1.5)), lo, h, sn, 'leftover'); B['left'] = k.obj(left) if left else None       # thin caps that hold on
    inside = np.argwhere(D[X > .0] < -.008); off = int(np.sum(X <= .0)); seeds = inside[r.choice(len(inside), 150, replace=False)] + [off, 0, 0]; G = np.stack(np.meshgrid(*[np.arange(s) for s in D.shape], indexing='ij'), -1).astype('f4')
    from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter
    W = np.stack([sum(gaussian_filter(r.normal(size=D.shape).astype('f4'), g) * w for g, w in ((3., 38.), (1.2, 7.))) for _ in range(3)], -1).reshape(-1, 3)      # ragged breaks
    dd, ii = cKDTree(seeds).query(G.reshape(-1, 3) + W, k=2, workers=-1); gap = ((dd[:, 1] - dd[:, 0]) * .5 * h).reshape(D.shape); own = ii[:, 0].reshape(D.shape); ch = []
    for i, s in enumerate(seeds):
        w = np.argwhere(own == i)
        if len(w) < 30: continue
        a, b = np.maximum(w.min(0) - 2, 0), w.max(0) + 3; sl = tuple(slice(x, y) for x, y in zip(a, b)); q = np.where(own[sl] == i, np.maximum(D[sl], -gap[sl] + .0002), gap[sl] + .0002).astype('f4'); q[X[a[0]:b[0]] < .02] = .05
        m = surface(k, gaussian_filter(q, .45), lo + a * h, h, sn, 'chunk'); sz = (b - a).mean() * h * .5
        if not m: continue
        co = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3); c = co.mean(0); m.vertices.foreach_set('co', (co - c).ravel()); m.update(); o = k.obj(m, c); o.rotation_mode = 'XYZ'
        ch.append(dict(o=o, r=sz, c=c, t=film.release(c[0]) + r.uniform(-1.5, 2.5), v=np.array([.10 + r.normal(0, .05), np.sign(c[1]) * r.uniform(.02, .14), r.uniform(-.05, .06)]), w=r.normal(0, 2.6, 3), out=.35 + .9 * r.random()))
    for q in ch:
        for f in range(film.REL - 6, 112):
            p, s = film.slab(q['c'], q['v'], np.float64(q['t']), f); q['o'].location = p; q['o'].rotation_euler = q['w'] * float(s) * 1.2; q['o'].keyframe_insert('location', frame=f); q['o'].keyframe_insert('rotation_euler', frame=f)
    np.savez(film.here + '/bough.npz', **{n: np.array([q[n] for q in ch]) for n in ('c', 'v', 't', 'r')})            # film.py makes the powder trail behind these
    B['chunks'] = ch; B['bend'] = []
    for o in [x for x in bpy.context.scene.objects if x.data and x.data.name.split('.')[0] in ('stems', 'needlesB', 'leftover')]:
        co = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', co); B['bend'].append((o.data, co.reshape(-1, 3)))
    # background: the same forest, far out of focus
    gg = k.toned('needles', [(0, (.02, .015, .01)), (.35, (.012, .026, .013)), (1, (.040, .070, .034))], .6); s2 = snow_mat(k); T = [spruce(k, h_, gg, s2, .55, seed=i) for i, h_ in enumerate((11., 8.5, 10.))]
    for x, y, i, s in ((-4.4, 9, 0, 1.), (5.2, 9.5, 1, 1.1), (1.2, 11, 2, 1.1), (-1.2, 14, 0, 1.2), (3.2, 15, 1, 1.4), (-8.5, 15, 1, 1.2), (9.5, 17, 0, 1.), (-1.5, 21, 0, 1.1), (4.7, 23, 1, 1.2), (-6, 24, 2, 1.2), (12, 25, 2, 1.2)):
        for m in T[i]: k.obj(m, (x, y, -4.6), (0, 0, x), s)
    k.obj(k.mesh('ground', [(-60, 2, -4.6), (60, 2, -4.6), (60, 90, -4.0), (-60, 90, -4.0)], [(0, 1, 2, 3)], k.soil('far', 4.)))
def animate(shot, f):
    fl = B['film']; up = fl.spring(f); gone = f >= fl.REL - 2
    for me, co in B['bend']:
        q = co.copy(); s = np.clip((co[:, 0] + .45) / 1.62, 0, 1.1); q[:, 2] += up * s ** 2; q[:, 0] -= .12 * up * s ** 2; me.vertices.foreach_set('co', q.ravel()); me.update()
    B['whole'].hide_render = gone; B['left'].hide_render = not gone; B['whole'].location.z = fl.spring(f) * .45 if not gone else 0
    for q in B['chunks']: q['o'].hide_render = not gone or q['o'].location.z < -1.1

def sun(k, film, strength, shot):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.angle = math.radians(MATS['sun']['angle']); l.color = (1, 1, 1); k.obj(l).rotation_euler = Vector(-film.SUNS[shot]).to_track_quat('-Z', 'Y').to_euler(); return l
def build(k, film, shot, pass_):
    B['film'] = film
    if shot == 'B':
        bough(k, film); sun(k, film, 9., shot).color = tuple(film.SUNC); k.world((.40, .56, .92), .30); k.area('rim', (-2.2, 3.2, 1.6), (.5, 0, 0), 60, .8, (1, .70, .42)); return
    forest(k, film, shot, pass_.endswith('_after'))
    if pass_.startswith('sun'): sun(k, film, 5.5, shot)
    if pass_.startswith('sky'): k.world((1, 1, 1), .5)
