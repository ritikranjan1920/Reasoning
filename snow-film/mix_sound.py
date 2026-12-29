"""Soundtrack from the film's own timing. python mix_sound.py SOUNDS_DIR OUT.wav  (sounds: earshot renders, see README)"""
import sys, os, numpy as np, soundfile as sf, glob
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.claude/skills/animation-cinematic/scripts'), os.path.dirname(os.path.abspath(__file__))]
import film as F
R = 48000; D, OUT = sys.argv[1:3]; A, B, C = [F.SHOTS[k].frames / F.FPS for k in 'ABC']; T = A + B + C; N = int(T * R); t = np.arange(N) / R; r = np.random.default_rng(6); mix = np.zeros((N, 2)); wet = np.zeros((N, 2))
def load(n):
    x, s = sf.read(f'{D}/{n}.wav', always_2d=True); x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]; return x if s == R else resample_poly(x, R, s)
def filt(x, lo=None, hi=None):
    for f, k in ((lo, 'high'), (hi, 'low')):
        if f: x = sosfilt(butter(2, f, k, fs=R, output='sos'), x, axis=0)
    return x
def slow(x, k): n = int(len(x) / k); i = np.linspace(0, len(x) - 1, n); return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)          # tape-style: longer and deeper
def put(x, at, db, pan=0., room=.0):
    g = 10 ** (db / 20) * np.array([np.sqrt(.5 * (1 - pan)), np.sqrt(.5 * (1 + pan))]) * 1.41; i = int(at * R); x = x[max(-i, 0):]; i = max(i, 0); n = min(len(x), N - i)
    if n > 0: mix[i:i + n] += x[:n] * g; wet[i:i + n] += x[:n] * g * room
def bed(x, pts, db): x = np.tile(x, (int(N / len(x)) + 1, 1))[:N]; mix[:] += x * 10 ** (db / 20) * (10 ** (np.interp(t, *zip(*pts)) / 20))[:, None]
pw = [load(f'pw_{i}') for i in range(1, 9)]; sack = [load(f'sack_{i}') for i in range(1, 7)]; air = [load(f'air_{i}') for i in (1, 2, 3)]
bed(filt(load('trees'), 120, 4500), [(0, -30), (.8, 0), (A, 0), (A + .1, -5), (A + B, -5), (A + B + .1, 0), (T - 1, 0), (T, -40)], 0); bed(filt(load('wind'), 80, 2500), [(0, -30), (1, 0), (T - 1.2, 0), (T, -40)], 5)
put(filt(load('raven'), 500, 3200), 1.55, -15, -.55, 1.2)
q = np.load(F.here + '/bough.npz'); rel = A + float(q['t'].min()) / F.FPS                     # the slab lets go
for k in range(4): put(filt(slow(pw[k], .75), 300), A + (18 + 6 * k + r.uniform(-1, 1)) / F.FPS, -25 + 2 * k, r.uniform(-.2, .4))                       # first creaks in the snow
put(filt(load('twig'), 200, 5000), rel - .10, -19, .3); x = np.argsort(q['t'])
for j, i in enumerate(x[::8]): put(filt(slow(pw[j % 8], r.uniform(.45, .62)), 70, 6500), A + q['t'][i] / F.FPS - .15, -13 + 20 * np.log10(np.clip(q['r'][i] / .03, .4, 1.3)), float(np.clip(q['c'][i, 0] - .6, -.6, .6)), .15)
put(filt(slow(sack[0], .5), 30, 420), rel + .18, -13, .1, .25); put(filt(slow(air[0], .7), 150, 5000), rel + .05, -15); hs = filt(load('hiss'), 1500, 9000)
def swell(at, rise, hold, fall, db, src): n = int((rise + hold + fall) * R); e = np.interp(np.arange(n) / R, [0, rise, rise + hold, rise + hold + fall], [0, 1, 1, 0]) ** 1.5; put(src[:n] * e[:, None], at, db)
swell(rel + .1, .35, .4, 1.8, -7, hs)                                                         # grains hissing past
c0 = A + B; go = np.sort(np.where(F.LT < 120)[0]); go = go[np.argsort(F.LT[go])]
for j, i in enumerate(go):
    at = c0 + F.LT[i] / F.FPS; pan = float(np.clip((F.LOAD[i, 0] - F.TREE[0]) / 3, -.7, .7)); size = F.LR[i] / .2
    if j % 2 == 0: put(filt(slow(pw[j % 8], r.uniform(.6, .9)), 120, 5500), at, -11 + 14 * np.log10(size), pan, .3)
    if j % 5 == 0: put(filt(slow(sack[j % 6], r.uniform(.5, .75)), 45, 900), at + .45 + F.Z0[i] * .06, -19 + 14 * np.log10(size), pan * .7, .35)          # landing
swell(c0 + .1, 1.3, 1.5, 1.8, -1, filt(load('hiss')[::-1], 700, 7000)); put(filt(slow(air[1], .45), 60, 1800), c0 + .5, -9); put(filt(slow(air[2], .4), 60, 1500), c0 + 1.7, -10)
n = int(1.4 * R); ir = r.normal(size=(n, 2)) * np.exp(-np.arange(n) / R * 4.5)[:, None]; ir = filt(ir, 200, 3500); ir /= np.sqrt((ir ** 2).sum(0)); mix += .35 * np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
mix *= np.interp(t, [0, .5, T - .7, T], [0, 1, 1, 0])[:, None]
import pyloudnorm as pl
mix *= 10 ** ((-21 - pl.Meter(R).integrated_loudness(mix)) / 20); pk = .70; mix = np.where(np.abs(mix) > pk * .7, np.sign(mix) * (pk * .7 + pk * .3 * np.tanh((np.abs(mix) - pk * .7) / (pk * .3))), mix); sf.write(OUT, mix, R, subtype='PCM_24'); print(round(T, 2), 's', round(pl.Meter(R).integrated_loudness(mix), 1), 'LUFS')
