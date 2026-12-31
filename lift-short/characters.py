# characters.py: the four ways to draw the cast on one sheet. usage: python3 characters.py folder   (folder/0..3 each with cast.png and f.jpg)
import sys, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); D, OUT = sys.argv[1], H + '/frames/characters'; F = lambda s: ImageFont.truetype(H + '/../promo/fonts/Poppins-Bold.ttf', s)
N = [('0', 'ABHI WALA', 'current design'), ('A', 'BADI AANKHEIN', 'bigger heads, big shining eyes'), ('B', 'LAMBE CHEHRE', 'long faces, real noses, heavy eyelids'), ('C', 'GOL-MATOL', 'round, solid black eyes, rosy cheeks')]
h, b, g = 900, 96, 26; cards = []
for i, (k, n, s) in enumerate(N):
    a = Image.open(f'{D}/{i}/cast.png').convert('RGB').crop((140, 60, 1060, 1000)); a = a.resize((round(a.width * h / a.height), h), Image.LANCZOS); f = Image.open(f'{D}/{i}/f.jpg'); f = f.resize((round(f.width * h / f.height), h), Image.LANCZOS)
    c = Image.new('RGB', (a.width + f.width + 12, h + b), (16, 16, 22)); c.paste(a, (0, b)); c.paste(f, (a.width + 12, b)); d = ImageDraw.Draw(c); d.text((6, b / 2), k, font=F(66), fill=(255, 70, 52), anchor='lm'); d.text((74, b / 2), n, font=F(50), fill=(245, 243, 235), anchor='lm'); d.text((c.width - 8, b / 2 + 4), s, font=F(34), fill=(170, 172, 182), anchor='rm'); c.save(f'{OUT}/{k}-{n.lower().replace(" ", "-")}.jpg', quality=93); cards.append(c)
w = cards[0].width; p = Image.new('RGB', (2 * w + 3 * g, 2 * (h + b) + 3 * g), (16, 16, 22)); [p.paste(c, (g + (i % 2) * (w + g), g + (i // 2) * (h + b + g))) for i, c in enumerate(cards)]; p.save(OUT + '/all-characters.jpg', quality=92)
