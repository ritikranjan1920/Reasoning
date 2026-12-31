# panels.py: puts five camera views of one moment on a page with slanted gutters. usage: python3 panels.py folder out.jpg
import sys
from PIL import Image, ImageDraw, ImageFont
D, W, H = sys.argv[1], 1080, 1920
F = lambda s: ImageFont.truetype(__file__.rsplit('/', 1)[0] + '/../promo/fonts/Poppins-ExtraBold.ttf', s)
page = Image.new('RGB', (W, H), (238, 237, 229))
def panel(name, poly, box, src):  # poly: corners on the page, box: where the picture goes, src: part of the picture
    im = Image.open(f'{D}/{name}.jpg').crop(src).resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
    lay = Image.new('RGB', (W, H)); lay.paste(im, box[:2]); m = Image.new('L', (W * 2, H * 2)); ImageDraw.Draw(m).polygon([(x * 2, y * 2) for x, y in poly], fill=255)
    page.paste(lay, (0, 0), m.resize((W, H), Image.LANCZOS)); ImageDraw.Draw(page).line(poly + poly[:2], fill=(12, 12, 16), width=9, joint='curve')
g = 22
panel('p1', [(g, g), (W - g, g), (W - g, 800), (g, 880)], (0, 0, W, 890), (0, 470, 1080, 1360))
panel('p2', [(g, 906), (350, 882), (320, 1262), (g, 1284)], (0, 870, 360, 1290), (150, 400, 910, 1287))
panel('p3', [(374, 880), (716, 855), (688, 1236), (344, 1260)], (340, 850, 720, 1270), (180, 560, 900, 1356))
panel('p4', [(740, 853), (W - g, 829), (W - g, 1211), (712, 1234)], (706, 822, 1066, 1242), (170, 480, 930, 1367))
panel('p5', [(g, 1310), (W - g, 1238), (W - g, H - g), (g, H - g)], (0, 1230, W, H), (0, 690, 1080, 1380))
d = ImageDraw.Draw(page)
def say(txt, x, y, size, red=False):
    f = F(size); w = d.textlength(txt, font=f); p = size // 3; d.rounded_rectangle((x - p, y - p // 2, x + w + p, y + size * 1.28 + p // 2), 14, fill=(214, 34, 26) if red else (250, 249, 243), outline=(12, 12, 16), width=6); d.text((x, y), txt, font=f, fill=(255, 255, 255) if red else (12, 12, 16))
say('HAATH DO.', 66, 74, 74, True); say('Koi aa gaya!', 72, 1772, 62)
page.save(sys.argv[2], quality=94)
