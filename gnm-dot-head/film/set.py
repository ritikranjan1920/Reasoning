"""The head as path-traced dots. Data comes from motion.npz (GNM vertices per frame) and dots.npz (dot bindings)."""
import bpy, os, numpy as np
from scipy.spatial import cKDTree
from cine.core import ss, flick
D_ = os.environ.get('FILM_DATA', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
G = {}; FPS = 24
W = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1) * 100
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

def material(name, emit=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; L = t.links.new
    def at(n, vec=False): a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = n; return a.outputs['Color' if vec else 'Fac']
    L(at('tint', True), b.inputs['Base Color']); L(at('metal'), b.inputs['Metallic']); L(at('rough'), b.inputs['Roughness'])
    L(at('tint', True), b.inputs['Emission Color']); L(at('glow'), b.inputs['Emission Strength']); b.inputs['Specular IOR Level'].default_value = .35
    return m
def cloud(name, n, mat):
    pc = bpy.data.pointclouds.new(name); pc.resize(n); o = bpy.data.objects.new(name, pc); bpy.context.scene.collection.objects.link(o); pc.materials.append(mat); return pc
def attr(pc, n, kind, v):
    a = pc.attributes.get(n) or pc.attributes.new(n, kind, 'POINT'); a.data.foreach_set({'FLOAT': 'value', 'FLOAT_VECTOR': 'vector', 'FLOAT_COLOR': 'color'}[kind], np.asarray(v, 'f4').ravel())
def rgba(c): return np.c_[c, np.ones(len(c))]
def light(name, pos, tgt, size, col, watts):
    from mathutils import Vector
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; d.color = col; d.energy = watts; o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y'); G[name] = d; return o
def point(name, pos, r, col, watts):
    d = bpy.data.lights.new(name, 'POINT'); d.shadow_soft_size = r; d.color = col; d.energy = watts; o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = pos; G[name] = d

def normals(V, T):
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); n = np.zeros_like(V)
    for k in range(3):
        for a in range(3): n[:, a] += np.bincount(T[:, k], f[:, a], len(V))
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)

def gearset(d, pr, T, ti, B):
    """Real meshing gears made of dots, seated in the bay. Returns points and base positions in head space (metres)."""
    S = (d['C'][T[ti]] * B[..., None]).sum(1); uv = (lambda c: c[:, :2] / c[:, 2:] * pr['F'][4] + 512)((pr['VV'][4][T[ti]] * B[..., None]).sum(1)); q = S[d['recess']]; c = q.mean(0); w = np.linalg.svd(q - c, full_matrices=False)[2][2]; w *= np.sign(-w[0]); e1 = np.cross(w, [0, 1., 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(w, e1)
    at = lambda x, y: S[np.argsort(np.hypot(uv[:, 0] - x, uv[:, 1] - y) + 1e4 * (S[:, 0] > -.045))[:40]].mean(0); steel, brass = (.34, .36, .39), (.72, .42, .13); pit = .00125; out = []
    big, bra = at(541, 364), at(490, 381); flat = lambda v: v - w * (v @ w); u = flat(bra - big); u /= np.linalg.norm(u); bra2 = big + u * (18 + 12) * pit / 2 * 1.07 + w * ((bra - big) @ w) * .5
    def mate(p, z, tgt): v = flat(tgt - p); v /= np.linalg.norm(v); return v
    up = mate(bra2, 12, at(492, 335)); sm = bra2 + up * (12 + 9) * pit / 2 * 1.07; lo = mate(big, 18, at(534, 415)); lw = big + lo * (18 + 8) * pit / 2 * 1.07
    for c0, z, col, sg, lift in ((big, 18, steel, 1, 0), (bra2, 12, brass, -1, .0002), (sm, 9, steel, 1, 0), (lw, 8, brass, -1, 0)):
        R = z * pit / 2; m = np.arange(-R * 1.25, R * 1.25, .00042); X, Y = np.meshgrid(m, m); X = X + (np.arange(len(m)) % 2)[:, None] * .00021; rr, th = np.hypot(X, Y), np.arctan2(Y, X)
        tooth = .5 + .5 * np.tanh(3.2 * np.sin(z * th)); edge = R * .90 + tooth * pit * .95; k = max(3, z // 4); hole = (np.abs(rr - R * .52) < R * .17) & (np.cos(k * th) > -.35) if z > 10 else rr < 0; body = (rr < edge) & ~hole & (rr > R * .10)
        h = np.where(rr < R * .28, .0011, np.where(rr > R * .74, .0007, .0003)); P = []; 
        for lay in range(4): P.append(np.stack([X, Y, h - lay * .0004], -1)[body & (h - lay * .0004 > -.0009)])
        P = np.concatenate(P); out.append((c0 + w * (lift - .0012), P, z, sg, np.tile(col, (len(P), 1)) * (1 - .35 * (P[:, 2:] < .0003))))
    return out, np.stack([e1, e2, w])
def spin(f):
    """Gears in head space at time f."""
    film = G['film']; t = max(f - film.GEARS, 0) / FPS if G['shot'] == 'A' else f / FPS + 3; a = 1.1 * (t - .35 * (1 - np.exp(-t / .35))); o = []
    for c0, P, z, sg, _ in G['gearset']:
        th = sg * a * 18 / z + (np.pi / z if sg < 0 else 0); q = P @ np.array([[np.cos(th), np.sin(th), 0], [-np.sin(th), np.cos(th), 0], [0, 0, 1]]); o.append(c0 + q @ G['ax'])
    return np.concatenate(o)

def build(kit, film, shot, pass_):
    d = np.load(D_ + '/dots.npz'); m = np.load(D_ + '/motion.npz'); pr = np.load(D_ + '/props_pts.npz'); G.update(film=film, shot=shot, V=m['V' + shot], M=m['M' + shot]); rng = np.random.default_rng(3)
    T, ti, B = d['tri'], d['ti'], d['B'].astype('f4'); G.update(T=T, I=T[ti], B=B, depth=d['depth'].astype('f4') * 100); n = len(ti); k3 = d['PK'] != 3
    G['gearset'], G['ax'] = gearset(d, pr, T, ti, B); gs = spin(0); G['Pg'] = d['PX'][k3]; G['P0'] = np.vstack([G['Pg'], gs]); ng = len(gs); PKx = np.r_[d['PK'][k3], np.full(ng, 5)]; np_ = len(PKx); G['n'], G['np'] = n, np_
    base = surface(G['V'][0]); allp = np.vstack([base, W(G['P0'])])
    # size: each dot nearly touches its neighbours
    r = np.r_[cKDTree(base).query(base, k=5)[0][:, 1:].mean(1), cKDTree(allp[n:]).query(allp[n:], k=5)[0][:, 1:].mean(1)] * .5; r = np.clip(r, .012, .062); G['r'] = r.astype('f4')
    c = np.vstack([d['col'], d['PC'][k3], np.zeros((ng, 3))]) / 255; sat = np.ptp(c, axis=1); bay = np.r_[d['depth'] != 0, np.zeros(np_, bool)]
    glasses = np.r_[np.zeros(n, bool), PKx == 1]; c = lin(c) * np.where(glasses, .55, 1.25)[:, None]
    gear = np.r_[np.zeros(n, bool), PKx == 5]; c[gear] = np.concatenate([x[4] for x in G['gearset']])
    # the drawn glasses left dark strokes on the cheeks: lift them to the skin around them
    q = d['C'][T[ti]]; q = (q * B[..., None]).sum(1); ck = np.where((q[:, 1] > .255) & (q[:, 1] < .297) & (np.abs(q[:, 0]) > .010) & (np.abs(q[:, 0]) < .062) & (q[:, 2] > .075) & (d['kind'] == 0))[0]
    lum = c[:n] @ [.3, .59, .11]; nb = cKDTree(q[ck]).query(q[ck], k=400)[1]; tgt = np.percentile(lum[ck][nb], 60, axis=1); bad = lum[ck] < .72 * tgt; o_ = np.argsort(lum[ck][nb[bad]], 1)[:, 240 + rng.integers(-60, 60)]; c[ck[bad]] = c[ck[nb[bad][np.arange(bad.sum()), o_]]]
    c[:n][d['depth'] != 0] = (c[:n][d['depth'] != 0] * (1.5 if shot == 'A' else 1.)).clip(0, .9)
    metal = np.where(bay, .45, 0.); rough = np.where(bay, .34, np.where(glasses, .30, .50)); rough[n:][PKx == 2] = .22
    metal[gear] = .7; rough[gear] = .30; r[gear] = .023
    uv = (lambda X_: X_[:, :2] / X_[:, 2:] * pr['F'][4] + 512)((pr['VV'][4][T[ti]] * B[..., None]).sum(1)); hide = np.zeros(n, bool)
    for x, y, q_ in ((541, 364, 31), (490, 381, 23), (489, 343, 13)): c[:n][(np.hypot(uv[:, 0] - x, uv[:, 1] - y) < q_) & d['recess']] *= .22
    hide |= (d['kind'] == 2) & (np.abs(d['col'] - [118, 48, 44]).max(1) < 2); r[:n][hide] = 0
    if shot == 'A': r[glasses] = 0
    if shot == 'B': r[:n][d['kind'] > 0] = 0      # eyes and mouth are shut: keep what is inside from glowing through
    G['r'] = r
    eye = np.r_[d['kind'] == 1, np.zeros(np_, bool)]; rough[eye] = .15
    pc_ = surface(np.load(D_ + '/motion.npz')['VC'][70]); tint_ok = np.linalg.norm(pc_ - film.EYE, axis=1) < .62; gold = eye & (allp[:, 0] > 0) & (c[:, 0] > 2.0 * c[:, 2]) & (c[:, 0] > .06) & (np.r_[tint_ok, np.zeros(np_, bool)]); G['gold'] = gold
    pc = G['pc'] = cloud('dots', n + np_, material('dot')); attr(pc, 'radius', 'FLOAT', r); attr(pc, 'tint', 'FLOAT_COLOR', rgba(c.clip(0, 1))); attr(pc, 'metal', 'FLOAT', metal); attr(pc, 'rough', 'FLOAT', rough); attr(pc, 'glow', 'FLOAT', r * 0)
    G['inset'] = np.full((len(G['V'][0]), 1), .07); G['inset'][np.unique(T[ti[d['recess']]])] = .85; G['inset'][np.unique(T[ti[bay[:n]]])] = .85
    # dark body under the dots, so nothing shows through the gaps
    occ = d['occ']; G['body'] = kit.mesh('body', G['V'][0], T[occ], None); bm = bpy.data.materials.new('body'); bm.use_nodes = True; q = bm.node_tree; pb = q.nodes['Principled BSDF']
    vc = np.zeros((len(G['V'][0]), 3)); w = np.zeros(len(vc))
    for k in range(3): np.add.at(vc, T[ti][:, k], c[:n] * B[:, k:k + 1]); np.add.at(w, T[ti][:, k], B[:, k])
    vc = vc / np.maximum(w, 1e-6)[:, None] * .22; attr(G['body'], 'tint', 'FLOAT_COLOR', rgba(vc.clip(0, 1))); a = q.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'tint'; q.links.new(a.outputs['Color'], pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = .8
    s = q.nodes.new('ShaderNodeAttribute'); s.attribute_name = 'solid'; tr = q.nodes.new('ShaderNodeBsdfTransparent'); mx = q.nodes.new('ShaderNodeMixShader'); q.links.new(s.outputs['Fac'], mx.inputs[0]); q.links.new(tr.outputs[0], mx.inputs[1]); q.links.new(pb.outputs[0], mx.inputs[2]); q.links.new(mx.outputs[0], q.nodes['Material Output'].inputs[0])
    attr(G['body'], 'solid', 'FLOAT', np.ones(len(vc))); G['body'].materials.append(bm); kit.obj(G['body'])
    # assembly: when each dot lands (from the neck up, a little ragged) and where it comes from
    arrive = lambda P, r_: film.BUILD + 16 + 46 * ((P[:, 2] - 7) / 34).clip(0, 1) + r_
    G['t1'] = arrive(allp, rng.gamma(2., 3.2, n + np_)).clip(0, film.BUILT); G['t1'][n:] = np.where(glasses[n:], film.BUILT - 12 + rng.uniform(0, 10, np_), film.BUILT - 8 + rng.uniform(0, 7, np_)); G['tb'] = arrive(G['V'][0], 13.)
    G['dur'] = rng.uniform(26, 44, n + np_); G['ph'] = rng.uniform(0, 2 * np.pi, (n + np_, 3)); G['out'] = np.c_[rng.uniform(.5, 1.9, n + np_), rng.normal(0, 5, n + np_), rng.uniform(1.0, 2.6, n + np_)]
    # stray dots in the air: depth in front of and behind the head
    N = 900; dust = cloud('dust', N, bpy.data.materials['dot']); G['dust'] = dust; G['dp'] = np.c_[rng.uniform(-34, 34, N), rng.uniform(-42, 34, N), rng.uniform(4, 54, N)]; keep = np.hypot(G['dp'][:, 0], G['dp'][:, 1]) > 14; G['dp'][~keep, 2] = -50; G['dq'] = rng.uniform(0, 6.28, (N, 3))
    attr(dust, 'radius', 'FLOAT', rng.uniform(.02, .05, N)); cc = c[rng.integers(0, n, N)]; attr(dust, 'tint', 'FLOAT_COLOR', rgba(cc.clip(0, 1))); attr(dust, 'metal', 'FLOAT', np.zeros(N)); attr(dust, 'rough', 'FLOAT', np.full(N, .5)); attr(dust, 'glow', 'FLOAT', np.zeros(N))
    kit.world((.05, .10, .13), .05)
    if shot == 'A':
        point('lamp', tuple(film.BAY + film.AX * 1.5 + [0, -.5, .9]), .35, (1., .50, .19), 0.); light('rim', (-10, 45, 60), (-4, 0, 34), 25, (.30, .62, .85), 11000); light('front', (-30, -50, 45), (-6, -8, 30), 18, (.35, .60, .75), 700)
    else:
        light('key', (-38, -42, 58), (0, -4, 28), 20, (1., .82, .64), 0.); light('rim', (46, 38, 50), (0, 0, 28), 26, (.22, .60, .85), 22000); light('fill', (50, -48, 26), (0, 0, 26), 40, (.25, .48, .60), 3000)

def surface(V):
    T, I, B = G['T'], G['I'], G['B']; N = normals(V, T); G['N'] = N; q = (N[I] * B[..., None]).sum(1); return (V[I] * B[..., None]).sum(1) - q * G['depth'][:, None]

def points(f):
    """Where every dot is at frame f (may be fractional)."""
    film, shot = G['film'], G['shot']; F = len(G['V']); a = int(np.clip(np.floor(f), 0, F - 1)); b = min(a + 1, F - 1); u = min(max(f - a, 0), 1)
    P = surface(G['V'][a] * (1 - u) + G['V'][b] * u)
    M = G['M'][a] * (1 - u) + G['M'][b] * u; X = np.vstack([P, W(np.vstack([G['Pg'], spin(f)]) @ M[:, :3].T + M[:, 3])])
    if shot == 'B':
        k = np.clip((G['t1'] - f) / G['dur'], 0, 1.6); e = k * k * (3 - 2 * np.minimum(k, 1.)); e = np.where(k > 1, 1 + (k - 1) * .55, e)     # 0 = in place
        o, ph = G['out'], G['ph']; th = e * o[:, 2]; r = 1 + e * o[:, 0]; x, y = X[:, 0], X[:, 1]
        X = np.c_[(x * np.cos(th) - y * np.sin(th)) * r, (x * np.sin(th) + y * np.cos(th)) * r, X[:, 2] - e * (6 + o[:, 1])]
        t = f / FPS; X += (e * 2.4)[:, None] * np.sin(X[:, [1, 2, 0]] * .16 + t * .9 + ph * .35) + (e * .8)[:, None] * np.sin(ph + t * 1.3)
    return X

def animate(shot, f):
    film = G['film']; pc = G['pc']; X = points(f); v = (points(f + .5) - points(f - .5)) * FPS
    attr(pc, 'position', 'FLOAT_VECTOR', X); attr(pc, 'velocity', 'FLOAT_VECTOR', v)
    surface(G['V'][f]); b = G['body']; b.vertices.foreach_set('co', (G['V'][f] - G['N'] * G['inset']).astype('f4').ravel())
    if shot == 'B': attr(b, 'solid', 'FLOAT', ss(0, 6, f - G['tb']))
    b.update(); t = f / FPS; q = G['dq']; attr(G['dust'], 'position', 'FLOAT_VECTOR', G['dp'] + 1.4 * np.sin(q + t * .5 * (1 + q * .1)) + [0, 0, .35 * t])
    if shot == 'A': G['lamp'].energy = 330 * film.lamp(f)
    if shot == 'B': G['key'].energy = 26000 * (.32 + .68 * ss(20, 80, f)); g = np.zeros(len(X)); k = f - G['t1']; attr(pc, 'glow', 'FLOAT', (.10 * (k < 0) + .55 * np.exp(-(k / 3.) ** 2)) * (k < 9))
    if shot == 'C': G['key'].energy = 26000 * (1 + .012 * flick(t, 2, .4)); attr(pc, 'glow', 'FLOAT', G['gold'] * 1.25 * film.gold(f))
    pc.update_tag(); G['dust'].update_tag()
