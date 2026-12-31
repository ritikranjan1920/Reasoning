# styles.py: words of the security camera, and all looks on one sheet. usage: python3 styles.py folder
import sys, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); D, OUT = sys.argv[1], H + '/frames/styles'; F = lambda s: ImageFont.truetype(H + '/../promo/fonts/Poppins-Bold.ttf', s)
im = Image.open(D + '/2-cctv.jpg'); d = ImageDraw.Draw(im); col = (214, 255, 226)
def t(x, y, s, size, c=col, a='la'): d.text((x + 3, y + 3), s, font=F(size), fill=(0, 20, 10), anchor=a); d.text((x, y), s, font=F(size), fill=c, anchor=a)
t(70, 110, 'CAM 03  •  LIFT', 46); t(70, 172, '31-12  00:07:34', 46); d.ellipse((872, 122, 902, 152), fill=(255, 60, 45)); t(918, 110, 'REC', 46); t(540, 1560, 'AWAAZ:  "Haath do..."', 54, a='ma'); t(540, 1640, '4 log andar.  Haath kiska hai?', 44, (255, 214, 120), 'ma'); im.save(D + '/2-cctv.jpg', quality=95)
S = [('1-sirf-laal', 'SIRF LAAL'), ('2-cctv', 'CCTV'), ('3-chhaya', 'CHHAYA'), ('4-khadiya', 'KHADIYA'), ('5-neon', 'NEON'), ('6-kathputli', 'KATHPUTLI')]
w, h, g, b = 660, 1173, 24, 104; page = Image.new('RGB', (3 * w + 4 * g, 2 * (h + b) + 3 * g), (16, 16, 22)); q = ImageDraw.Draw(page)
for i, (f, n) in enumerate(S):
    p = Image.open(H + '/frames/ink-red/10-haath-do.jpg' if i == 0 else f'{D}/{f}.jpg').convert('RGB'); p.save(f'{OUT}/{f}.jpg', quality=93); x, y = g + (i % 3) * (w + g), g + (i // 3) * (h + b + g); page.paste(p.resize((w, h), Image.LANCZOS), (x, y + b)); q.text((x + 6, y + b / 2), f'{i + 1}', font=F(64), fill=(255, 70, 52), anchor='lm'); q.text((x + 62, y + b / 2), n, font=F(54), fill=(245, 243, 235), anchor='lm')
page.save(OUT + '/all-styles.jpg', quality=92)
