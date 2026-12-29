"""The table, the candle and its dish. build() runs once per plate; moon() lights the 'moon' plate."""
import numpy as np

def build(kit, film, shot, pass_):
    k = kit
    k.box(-40, 40, -14, 40, -3, 0, k.wood('table', 30, dark=(.035, .018, .009), light=(.13, .070, .033)), .3)
    wax = k.wax('wax', 4.8)
    body = [(.01, 0), (2.2, 0), (2.3, .15), (2.25, 2), (2.2, 4), (2.18, 5.6), (2.12, 5.95), (1.95, 6.08), (1.75, 6.0), (1.45, 5.72), (.9, 5.55), (.3, 5.52), (.01, 5.52)]
    p = np.array(body); t = np.linspace(0, len(p) - 1, 160); prof = np.stack([np.interp(t, range(len(p)), p[:, i]) for i in (0, 1)], 1)
    V, F = k.lathe(prof, 240, .035, 3.); ang = np.arctan2(V[:, 1], V[:, 0]); r = np.hypot(V[:, 0], V[:, 1]); push = np.zeros(len(V))
    for a, z0, w in ((3.9, 2.6, .20), (4.45, 4.6, .13), (4.95, 3.7, .17), (5.6, 1.2, .23), (3.2, 4.4, .15)):       # drips are part of the body: wax glows through one mesh only
        d = np.abs((ang - a + np.pi) % (2 * np.pi) - np.pi) * 2.2; zz = V[:, 2]; bead = np.exp(-((zz - z0) / (w * 1.3)) ** 2)
        push = np.maximum(push, .8 * w * np.sqrt(np.clip(1 - (d / (w * (.8 + .5 * bead))) ** 2, 0, 1)) * (.6 + .6 * bead) * np.clip((zz - z0) / w + 1, 0, 1) * (zz < 6.02) * (r > 1.9))
    V[:, :2] *= (1 + push / np.maximum(r, .01))[:, None]; k.obj(k.mesh('candle', V, F, wax), (0, 0, .35))
    m = k.Mat('wick'); z = m.xyz(m.world())[2]; m.base((.010, .008, .007), .95, .1); m.emit((1, .16, .02), m.math('MULTIPLY', m.ramp(m.math('SUBTRACT', z, 6.33), [(0, 0.), (.17, 1.)]), 16.))
    s = np.linspace(0, 1, 14); k.obj(k.mesh('wick', *k.tube(np.stack([.10 * s ** 2, 0 * s, 5.75 + .78 * s], 1), .075 * (1 - .35 * s), 12), m))
    b = k.Mat('brass'); n = b.noise(b.coord((1, 1, 1)), .9, 6); b.base(b.blend(n, (.30, .17, .055), (.62, .40, .14)), b.ramp(n, [(.3, .26), (.7, .50)]), .5, 1.); b.bump(b.noise(b.coord(), 7, 5), .02, .3)
    k.obj(k.mesh('dish', *k.lathe([(.01, .12), (3.6, .12), (4.6, .35), (5.2, .95), (5.32, 1.0), (5.38, .92), (4.8, .2), (3.7, 0), (.01, 0)], 128), b))
    cover, paper = k.cloth('cover', 6, (.035, .012, .010), (.075, .022, .017)), k.Mat('paper').base((.52, .44, .31), .9, .1)                  # books behind
    for i, (w, h, a) in enumerate(((13, 2.4, .10), (11.5, 1.9, -.12), (10, 2.1, .2))):
        z = sum((2.5, 2.0, 2.2)[:i]); objs = [k.box(-w / 2, w / 2, -4.2, 4.2, z, z + .22, cover, .06), k.box(-w / 2, w / 2, -4.2, 4.2, z + h - .22, z + h, cover, .06), k.box(-w / 2 + .3, w / 2 - .3, -3.9, 4.0, z + .2, z + h - .2, paper)]
        for o in objs: o.location = (13.5, 9, 0); o.rotation_euler = (0, 0, a)

def moon(kit, shot):
    """Cold window light from behind right: rims the candle and shows the smoke."""
    kit.world((.10, .17, .36), .035); kit.area('window', (26, 34, 30), (0, 0, 5), 9000, 12, (.45, .62, 1.)); kit.area('fill', (-30, -20, 22), (0, 0, 4), 500, 20, (.45, .60, 1.))
