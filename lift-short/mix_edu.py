# mix_edu.py: puts the recorded lines in story order, adds the sounds, and writes the timing that pictures and captions follow.
# usage: python3 mix_edu.py out.wav   (also writes voices/timing.json)
import sys, json, wave, subprocess, numpy as np
R = 48000; rng = np.random.default_rng(5)
# who, file, from, to, frame, pause before, louder/softer dB, effect
L = [('Golu','golu',.11,2.12,'01',.7,0,''),('Khanna','khanna',0,3.1,'02',.35,0,''),('Neha','neha',.14,3.3,'03',.2,0,''),('Neha','neha',3.31,4.65,'04',.2,0,''),('Neha','neha',4.76,6.42,'05',1.0,0,''),
 ('Dadi','dadi',.35,3.5,'06',.2,0,''),('Neha','neha',6.63,9.52,'06',.1,0,''),('Golu','golu',2.38,4.05,'07',.4,0,''),('Neha','neha',9.59,12.72,'08',.65,0,''),('Mechanic','mechanic',0,2.58,'08',.3,0,'phone'),
 ('Bhaiya','bhaiya1',.22,3.55,'09',1.2,0,'above'),('Bhaiya','bhaiya2',.14,2.42,'10',.7,0,'above'),('Dadi','dadi',3.71,6.42,'10',.3,0,''),('Golu','golu',4.31,6.5,'11',.3,0,''),('Bhaiya','bhaiya2',2.46,6.4,'11',.2,0,'above'),
 ('Khanna','khanna',3.42,5.15,'12',.3,1,''),('Neha','neha',12.79,13.95,'13',.25,3,''),('Khanna','khanna',5.35,6.92,'14',1.6,-3,''),('Neha','neha',14.3,16.64,'15',.8,0,''),('Bhaiya','bhaiya2',6.55,8.5,'16',.3,0,'above'),
 ('Mechanic','mechanic',2.6,6.2,'17',.75,0,'phone'),('Neha','neha',16.7,19.7,'17',.25,0,''),('Mechanic','mechanic',6.6,11.07,'18',.35,0,'phone'),('Golu','golu',6.7,8.8,'19',1.5,-1,''),('Golu','golu',9.02,11.07,'20',.9,-3,''),('Bhaiya','bhaiya2',8.78,10.76,'21',1.5,0,'close')]
LEAD = {'05':.85,'09':.95,'10':.5,'14':.75,'17':.5,'19':1.15,'20':.55,'21':1.25}  # seconds of picture before the first word
WORDS = {k: [[w, float(a), float(b)] for w, a, b in (x.split() for x in v.split('|'))] for k, v in json.load(open('voices/words.json', encoding='utf-8')).items()}
raw = {}
def load(f):
    if f not in raw: raw[f] = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'voices/{f}.mp3','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout, np.float32).astype(float)
    return raw[f]
def low(x, hz, k=2): f = np.fft.rfft(x); w = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(f / (1 + (w / hz) ** (2 * k)), len(x))
high = lambda x, hz, k=2: x - low(x, hz, k)
def room(x, sec, wet, tone=3000): n = int(sec * R); ir = low(rng.standard_normal(n), tone) * np.exp(-np.arange(n) / R * 6 / sec); y = np.fft.irfft(np.fft.rfft(x, len(x) + n) * np.fft.rfft(ir, len(x) + n), len(x) + n); y *= np.abs(x).max() / (np.abs(y).max() + 1e-9); z = np.concatenate([x, np.zeros(n)]); return z + wet * y[: len(z)]
t, lines, shots = 0.0, [], []
for who, f, a, b, fr, gap, db, fx in L:
    x = load(f)[int(a * R): int(b * R)].copy(); n = int(.012 * R); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); loud = np.abs(x) > .02; x *= .105 / np.sqrt((x[loud] ** 2).mean()) * 10 ** (db / 20)
    br = high(x, 4000); el = np.sqrt(np.convolve(br ** 2, np.ones(480) / 480, 'same')); x = x - br * (1 - np.minimum(1, .016 / (el + 1e-9)))   # soft s and ch
    if fx == 'phone': x = high(low(x, 3200, 3), 380, 3); x = np.tanh(x * 3.2) * .16
    if fx == 'above': x = room(x, .5, .22)
    if fx == 'close': x = low(x, 9000) + .5 * low(x, 260); x = room(x, 1.1, .3, 1800)
    if not shots or shots[-1]['frame'] != fr: shots.append({'frame': fr, 'start': round(max(t + gap - LEAD.get(fr, min(.35, gap * .6)), 0), 3) if shots else 0})
    e = np.sqrt(np.convolve(x[: int((b - a) * R)] ** 2, np.ones(1920) / 1920, 'same'))[:: R // 30]; e = np.clip(e / (np.percentile(e, 92) + 1e-9), 0, 1.15)
    t += gap; lines.append({'env': [round(float(q), 2) for q in e], 'words': [[w, round(t + c - a, 3), round(t + d - a, 3)] for w, c, d in WORDS[f] if c >= a - .02 and d <= b + .1], 'who': who, 'start': round(t, 3), 'end': round(t + b - a, 3), 'file': f, 'from': a, 'frame': fr, 'fx': fx, 'x': x}); t += b - a
total = t + .9; N = int(total * R); T = np.arange(N) / R; m = np.zeros(N); v = np.zeros(N)
def put(at, x, g=1.0, to=None):
    if to is None: q = min(int(.007 * R), len(x)); x = x.copy(); x[:q] *= np.sin(np.linspace(0, np.pi / 2, q)) ** 2
    to = m if to is None else to; i = max(int(at * R), 0); j = min(N, i + len(x)); to[i:j] += g * x[: j - i]
for l in lines: put(l['start'], l.pop('x'), 1, v)
S = {s['frame']: s['start'] for s in shots}; E = lambda i: lines[i]['end']; U = lambda d: np.arange(int(d * R)) / R
thump = lambda f=58, d=.7, k=6: (np.sin(2*np.pi*(f*U(d) + 12*(1 - np.exp(-U(d)*12)))) + .5*np.sin(2*np.pi*f*2.7*U(d)) * np.exp(-U(d)*9)) * np.exp(-U(d)*k)
hit = lambda d, k, lo, hi: high(low(rng.standard_normal(int(d * R)), hi), lo) * np.exp(-U(d) * k)
clang = lambda fs, d, k: sum(np.sin(2*np.pi*f*U(d) + i) * np.exp(-U(d) * k * (1 + .3 * i)) for i, f in enumerate(fs)) / len(fs)
def ring(d=.5): return .5 * (np.sin(2*np.pi*425*U(d)) * (1 + .6 * np.sin(2*np.pi*25*U(d)))) * np.minimum(U(d) / .01, 1) * np.minimum((d - U(d)) / .02, 1)
env = lambda a, b, up=.5, dn=.5: np.clip((T - a) / up, 0, 1) * np.clip((b - T) / dn, 0, 1)
# start: the jerk; the tube hums until the light goes
put(0.02, thump(52, .8, 5), .42); put(.02, clang((233, 349, 523), .7, 7), .07); put(.05, hit(.5, 9, 120, 1300), .10); dark = S['09']; hum = np.sin(2*np.pi*100*T) + .5*np.sin(2*np.pi*200*T) + .25*np.sin(2*np.pi*400*T); m += .011 * hum * (env(0, dark, .1, .05) + env(E(16) + .5, S['17'], .1, .1))
put(S['02'] + .02, hit(.75, 3.5, 300, 1900), .10); put(S['02'] + .62, clang((392, 587), .4, 11), .05)
for i in range(3): put(S['05'] + .12 + .24 * i, hit(.05, 70, 300, 1800), .16); put(S['05'] + .12 + .24 * i, thump(150, .09, 34), .16)
put(S['08'] + .02, ring(.38), .055); put(S['17'] - .28, ring(.4), .06); put(S['17'] + .22, ring(.2), .035)
for a in (dark, dark + .13, dark + .22): put(a, hit(.07, 50, 500, 2600), .09)
put(dark + .25, thump(46, .9, 5), .34)
c = E(16) + .03; put(c, thump(40, 1.7, 2.8), .62); put(c, hit(1.0, 5, 50, 1500), .36); put(c, clang((147, 220, 311, 466), 1.4, 3.6), .20)
for i in range(7): put(c + .35 + .17 * i + .05 * rng.random(), thump(210 + 30 * rng.random(), .09, 38), .10 * .86 ** i)     # laddoos
put(S['15'] + .1, hit(.6, 4, 300, 1900), .10); put(S['15'] + .52, clang((311, 466), .5, 9), .07)
# warm pad while he helps; it is taken away at the reveal
pad = sum(np.sin(2*np.pi*f*T*(1 + .0012*np.sin(2*np.pi*.31*T + i))) for i, f in enumerate((196, 246.9, 293.7, 392))) / 4; m += .030 * pad * (env(dark + .6, S['13'], 1.5, .3) + env(S['16'], E(21) + .1, 1.2, .25))
drone = np.sin(2*np.pi*55*T) + .7*np.sin(2*np.pi*58.3*T) + .45*np.sin(2*np.pi*110*T + .7*np.sin(2*np.pi*.6*T)) + .4*np.sin(2*np.pi*164.8*T) + .4*np.sin(2*np.pi*174.6*T); m += .022 * drone * env(.3, dark, 2, .6) + .055 * drone * np.clip((T - E(21)) / 9, 0, 1) ** 1.3 * np.clip((E(24) + .5 - T) / .15, 0, 1)
r = S['19']; put(r - .02, hit(.08, 40, 400, 2200), .08); put(r + .3, thump(44, 1.1, 4), .5); put(r + .32, clang((174, 261, 392), 1.0, 5), .11)
mot = np.clip((T - S['20'] + .3) / 2.5, 0, 1) * np.clip((S['21'] - .25 - T) / .08, 0, 1); ph = np.cumsum(62 + 30 * mot) / R; m += .075 * mot * (np.sin(2*np.pi*ph) + .6*np.sin(2*np.pi*2.02*ph) + .25*np.sin(2*np.pi*3*ph)) + .05 * mot * low(rng.standard_normal(N), 900)
put(S['21'] - .25, thump(50, .7, 6), .5); put(S['21'] - .23, clang((1047, 1319), 1.5, 2.6), .07); put(S['21'] + .15, hit(1.2, 2.2, 260, 1700), .11)
b, gap = r + .9, .86
while b < E(24) + .1:
    for o, g in ((0, 1), (.17, .65)): put(b + o, thump(56, .25, 15) + .5 * thump(128, .25, 22), .24 * g)
    b += gap; gap = max(.55, gap * .93)
# the sounds step back while somebody speaks
sp = low((np.abs(v) > .012).astype(float), 5, 1); m *= 1 - .45 * np.clip(sp * 1.6, 0, 1)
raw_m = m; m = low(m, 3400, 1); m = np.tanh(m * 1.7) / 1.7; mix = v * 1.0 + m; out = np.stack([mix + .10 * np.roll(m, 310), mix + .10 * np.roll(m, -290)], 1); cut = np.clip((total - T) / .03, 0, 1); out *= cut[:, None]; out = np.tanh(out * 1.5); out *= .84 / np.abs(out).max()
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((out * 32767).astype('<i2').tobytes())
json.dump({'seconds': round(total, 3), 'crash': round(c, 3), 'shots': shots, 'lines': lines}, open('voices/timing.json', 'w'), indent=1); print(f'{total:.1f} s, reveal at {S["18"]:.1f} s = {100 * S["18"] / total:.0f}%'); print([(s['frame'], round(s['start'], 1)) for s in shots])
