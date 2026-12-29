"""The Last Candle: 6 s. A candle flickers, a draught takes it, smoke curls up in moonlight. Units: centimetres."""
import numpy as np
from cine.core import Cam, Fire, Light, Shot, flick, mix, ss

FPS, W, H = 24, 1920, 804                       # 2.39:1, letterboxed by finish.py
FLUTTER, GUST, OUT = 30, 54, 59                 # first shiver, the draught, flame gone (frames)
WICK = np.array([0., 0., 6.45])                 # where the flame sits

def cam(f):                                     # slow push in
    d = f / 144; return Cam([.6 * d, -31 + 3 * d, 10.2 - .4 * d], [2.4, 0, 7.9 + .5 * d], 60, W, H)

SHOTS = {'A': Shot(frames=144, cam=cam, plate_frame=72, focus=tuple(WICK), fstop=.22, drift=.6, smooth=70,
                   lights=[Light('flame', tuple(WICK + [0, -.15, 1.2]), .45, 420., (1., .50, .19))])}

def gust(f):
    """Air speed push, 0..1."""
    return .16 * ss(FLUTTER, FLUTTER + 4, f) * (1 - ss(FLUTTER + 5, FLUTTER + 14, f)) + ss(GUST, GUST + 5, f) * (1 - ss(OUT + 1, OUT + 6, f))
def source(t, g):
    f = t * FPS; r = np.sqrt((g.X - WICK[0]) ** 2 + (g.Y - WICK[1]) ** 2 + ((g.Z - WICK[2] - .05) * .7) ** 2)
    return np.clip((.235 - r) / (2.5 * g.dx) + .5, 0, 1) * (1 + .08 * flick(t, 4, .8)) * (1 - ss(GUST + 1, OUT, f))
def smoke(t, g):                                # the wick keeps smouldering
    f = t * FPS; r = np.sqrt((g.X - WICK[0]) ** 2 + (g.Y - WICK[1]) ** 2 + (g.Z - WICK[2] - .1) ** 2)
    return np.clip((.13 - r) / (2 * g.dx) + .5, 0, 1) * 1.1 * ss(OUT + 3, OUT + 9, f)
def force(t, g, T):
    f = t * FPS; return (330 * gust(f) + 7 * flick(t, 3, .5), 5 * flick(t, 8, .4), 0.)

FIRES = {'candle': Fire(n=(176, 100, 132), dx=.045, org=(-2.4, -2.25, 5.7), frames=144, prerun=16, source=source, smoke_source=smoke, force=force,
                        drag=3.5, burn=17., buoy=520., confine=.06, substeps=4, smoke=.03, smoke_decay=.22)}

def compose(c, f):
    haze = c.begin(f) and None
    lum = c.brightness('candle', f); glow = ss(GUST, OUT, f) * (1 - ss(OUT + 8, 130, f))      # wick ember brightens, then dies
    im = c.mix(flame=.85 * lum ** .8 * (1 + .07 * flick(c.t, 1)), moon=.8, ember=.15 + 1.1 * glow)
    im = c.to_view(im, haze)
    im = c.fire(im, 'candle', f, gain=8.5, smoke=4.5, close=True, cover=.3, lit=(.5 * lum, .2 * lum, .06 * lum), amb=(.050, .070, .115))
    im += c.glow(WICK + [0, 0, -.05], .22, (.008, .035, .13)) * lum                          # blue foot of the flame
    return c.grade(im, ss(0, 8, f) * (1 - ss(128, 143, f)))
