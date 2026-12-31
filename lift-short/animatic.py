# animatic.py: the stills of animatic.js in time with the voices. usage: python3 animatic.py folder sound.wav out.mp4
import sys, json, math, subprocess, bisect
from PIL import Image
D, wav, out = sys.argv[1:]; t = json.load(open('voices/timing.json')); W, H, F = 720, 1280, 30
im = [Image.open(f'{D}/L{i:02d}.png').convert('RGB') for i in range(len(t['lines']))]; st = {s['frame']: s['start'] for s in t['shots']}; order = [s['start'] for s in t['shots']] + [t['seconds']]
cut = [st[l['frame']] if i == 0 or t['lines'][i - 1]['frame'] != l['frame'] else l['start'] - .12 for i, l in enumerate(t['lines'])]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(F), '-i', '-', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
for n in range(int(t['seconds'] * F)):
    s = n / F; i = max(bisect.bisect_right(cut, s) - 1, 0); a = bisect.bisect_right(order, s) - 1; k = (s - order[a]) / (order[a + 1] - order[a]); z = 1 + .055 * k; dx = dy = 0
    for at, big, fade in ((0, 26, 5), (t['crash'], 44, 4), (st['19'] + .25, 20, 5), (st['21'] - .25, 14, 6)):
        if s >= at: q = big * math.exp(-(s - at) * fade); dx += q * math.sin((s - at) * 71); dy += q * math.sin((s - at) * 97 + 1)
    w, h = 900 / z / 1.04, 1600 / z / 1.04; x, y = min(max((900 - w) / 2 + dx, 0), 900 - w), min(max((1600 - h) / 2 + dy, 0), 1600 - h); f = im[i].resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))
    if 0 <= s - t['crash'] < .09: f = Image.blend(f, Image.new('RGB', (W, H), (255, 255, 255)), .75)
    p.stdin.write(f.tobytes())
p.stdin.close(); sys.exit(p.wait())
