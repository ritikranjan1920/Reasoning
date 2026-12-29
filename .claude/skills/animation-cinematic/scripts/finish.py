#!/usr/bin/env python3
"""finish.py PROJECT FRAMES OUT.mp4 [--sound FILE] [--check]
Joins all shots in film.SHOTS order, letterboxes to 16:9, adds sound, then verifies the file. --check only looks for missing frames and motion pops."""
import argparse, os, subprocess, sys, tempfile, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for a in ('project', 'frames', 'out'): ap.add_argument(a)
ap.add_argument('--sound'); ap.add_argument('--check', action='store_true'); a = ap.parse_args()
import cv2, numpy as np
from cine import core
film = core.load_film(a.project); L = [f'{os.path.abspath(a.frames)}/{s}_{f:04d}.png' for s, h in film.SHOTS.items() for f in range(h.frames)]; miss = [p for p in L if not os.path.exists(p)]
if miss: sys.exit(f'{len(miss)} of {len(L)} frames missing, first: {miss[0]}')
i = 0
for s, h in film.SHOTS.items():
    g = [cv2.resize(cv2.imread(p, 0), (320, 134), interpolation=cv2.INTER_AREA).astype(float) for p in L[i:i+h.frames]]; d = np.array([abs(x-y).mean() for x, y in zip(g, g[1:])]); i += h.frames
    # a pop is one frame that differs far more than its neighbours
    m = np.array([np.median(np.delete(d[max(k-4, 0):k+5], min(k, 4))) for k in range(len(d))]) if len(d) > 2 else d; bad = [int(k)+1 for k in np.where(d > 3*m+1.5)[0]]
    print(f'{s}: {h.frames} frames, mean change {d.mean():.2f}, max {d.max():.2f} at {int(d.argmax())+1}' + (f'  possible pops at frames {bad}: look at them' if bad else ''))
if a.check: sys.exit()
c = next(iter(film.SHOTS.values())).cam(0); H = c.w*9//16//2*2; pad = f'pad={c.w}:{H}:0:{(H-c.h)//2}:black,' if H > c.h else ''
with tempfile.TemporaryDirectory() as t:
    for k, p in enumerate(L): os.symlink(p, f'{t}/{k:06d}.png')
    snd = ['-i', a.sound] if a.sound else []; au = ['-map', '1:a', '-c:a', 'aac', '-b:a', '256k'] if a.sound else []
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(film.FPS), '-i', f'{t}/%06d.png', *snd, '-map', '0:v', *au, '-vf', pad+'format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', a.out], check=True)
r = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-show_entries', 'stream=codec_type,width,height,nb_read_frames,duration', '-of', 'json', a.out], capture_output=True, text=True).stdout); v = next(s for s in r['streams'] if s['codec_type'] == 'video')
print(a.out, v['width'], 'x', v['height'], v['nb_read_frames'], 'frames', v['duration'], 's', '+ sound' if a.sound else 'silent'); sys.exit(int(v['nb_read_frames']) != len(L))
