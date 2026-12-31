# sound10.py: the sound of the 5 second test, all made by formula. usage: python3 sound10.py out.wav
import sys, wave, numpy as np
R, S = 48000, 5.0
n = int(R * S); t = np.arange(n) / R; rng = np.random.default_rng(7)
def low(x, hz, k=2):
    f = np.fft.rfft(x); w = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(f / (1 + (w / hz) ** (2 * k)), len(x))
def high(x, hz): return x - low(x, hz)
def put(m, at, x, g=1.0):
    i = int(at * R); j = min(len(m), i + len(x)); m[i:j] += g * x[: j - i]
def env(d, a, r): u = np.arange(int(d * R)) / R; return np.minimum(u / a, 1) * np.exp(-np.maximum(u - a, 0) / r)
m = np.zeros(n); noise = rng.standard_normal(n)
# the tube: mains hum that stutters and dies
on = np.where(t < .2, 1, np.where(t < .27, .1, np.where(t < .4, .85, np.where(t < .47, .05, np.where(t < .56, .5, .5 * np.exp(-(t - .56) * 14))))))
m += .075 * low(on, 200) * (np.sin(2*np.pi*100*t) + .6*np.sin(2*np.pi*200*t) + .35*np.sin(2*np.pi*400*t) + .2*np.sign(np.sin(2*np.pi*100*t)))
for a in (.2, .27, .4, .47, .56): put(m, a, high(rng.standard_normal(2400), 2500) * env(.05, .001, .008), .16)
u = np.arange(int(.9 * R)) / R; put(m, .57, np.sin(2*np.pi*(52*u + 14*(1 - np.exp(-u*9)))) * np.exp(-u*5), .5)            # power down thump
# the room: a deep note that swells, two notes that rub
sw = np.clip((t - .5) / 2.2, 0, 1) ** 1.4
m += sw * .10 * (np.sin(2*np.pi*41.2*t) + .8*np.sin(2*np.pi*43.6*t) + .5*np.sin(2*np.pi*164.8*t + .8*np.sin(2*np.pi*.9*t)) + .4*np.sin(2*np.pi*174.6*t) + .35*np.sin(2*np.pi*82.6*t + .6*np.sin(2*np.pi*.7*t))) + sw * .05 * low(noise, 260)
hi = np.clip((t - 2.9) / 2.1, 0, 1) ** 2; m += hi * .028 * sum(np.sin(2*np.pi*f*t*(1 + .002*np.sin(2*np.pi*5.1*t + i))) for i, f in enumerate((622, 659, 932, 988)))
# cloth and old metal while the hand comes down
def creak(d, f0, f1, seed):
    q = np.random.default_rng(seed); k = int(d * R); u = np.arange(k) / k; f = f0 + (f1 - f0) * u + 18 * low(q.standard_normal(k), 9) * 12; ph = np.cumsum(f) / R; p = (ph % 1 < .08).astype(float); x = np.zeros(k)
    for hz, g in ((610, 1), (1130, .7), (1790, .45), (2600, .25)): r = np.arange(1800) / R; x += g * np.convolve(p, np.sin(2*np.pi*hz*r) * np.exp(-r*190))[:k]
    x *= np.sin(np.pi * u) ** .7; return x / np.abs(x).max()
put(m, .85, creak(.8, 26, 60, 3), .13); put(m, 1.85, creak(.65, 55, 30, 5), .10)
sl = np.exp(-((t - 1.7) / .55) ** 2); m += .05 * sl * low(high(noise, 900), 3600) * (.6 + .4 * np.sin(2*np.pi*6*t))
u = np.arange(int(1.2 * R)) / R; put(m, 2.5, np.sin(2*np.pi*(36*u + 9*(1 - np.exp(-u*7)))) * np.exp(-u*3.2), .55)              # it stops
# a heart that gets faster
b, beat = .95, .82
while b < 4.95:
    u = np.arange(int(.28 * R)) / R
    for o, g in ((0, 1), (.17, .65)): put(m, b + o, (np.sin(2*np.pi*(52*u + 2.2*(1 - np.exp(-u*30)))) + .55*np.sin(2*np.pi*(128*u + 3*(1 - np.exp(-u*40)))) * np.exp(-u*14) + .22*np.sin(2*np.pi*236*u) * np.exp(-u*30)) * np.exp(-u*17) * np.minimum(u/.004, 1), g * (.2 + .05 * b))
    b += beat; beat = max(.5, beat * .9)
# a small room round it
ir = rng.standard_normal(int(.8 * R)) * np.exp(-np.arange(int(.8 * R)) / R * 7); wet = np.fft.irfft(np.fft.rfft(m, 2*n) * np.fft.rfft(low(ir, 2600), 2*n), 2*n)[:n]; wet2 = np.roll(wet, 420)
L = m + .22 * wet / (np.abs(wet).max() + 1e-9); Q = m + .22 * wet2 / (np.abs(wet2).max() + 1e-9); x = np.stack([L, Q], 1); x *= np.minimum((S - t) / .06, 1)[:, None]
x = np.tanh(x * 1.25); x *= .82 / np.abs(x).max()
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype('<i2').tobytes())
