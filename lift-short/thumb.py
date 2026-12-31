# thumb.py: puts the big words on the cover. usage: python3 thumb.py folder-with-tall.png-and-wide.png out-folder
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, O = sys.argv[1:]; font = lambda s: ImageFont.truetype('../promo/fonts/Poppins-ExtraBold.ttf', s)
def word(im, t, cx, y, width, col, tilt=0, limit=999):
    s = 40
    while font(s + 4).getlength(t) < width and s < limit: s += 4
    f = font(s); b = f.getbbox(t, stroke_width=s // 9); w, h = b[2] - b[0] + 80, b[3] - b[1] + 80; L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L); p = (40 - b[0], 40 - b[1])
    d.text(p, t, font=f, fill=col, stroke_width=s // 9, stroke_fill=(18, 10, 12)); L = L.rotate(tilt, Image.BICUBIC, expand=True); sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 190), mask=L.getchannel('A')); sh = sh.filter(ImageFilter.GaussianBlur(10))
    x = int(cx - L.width / 2); im.paste(sh, (x + 6, y - 40 + 12), sh); im.paste(L, (x, y - 40), L); return y + h - 80
def dark(im, box, vertical, a0, a1):
    x, y, X, Y = box; m = Image.linear_gradient('L') if vertical else Image.linear_gradient('L').rotate(90); m = m.resize((X - x, Y - y)).point(lambda v: int(a0 + (a1 - a0) * v / 255)); im.paste((10, 8, 16), (x, y), m)
W, R, Y = (255, 246, 226), (255, 52, 36), (255, 204, 48)
im = Image.open(D + '/tall.png').convert('RGB'); k = im.width // 1080; dark(im, (0, 0, 1080 * k, 760 * k), 1, 215, 0); y = word(im, 'GATE', 540 * k, 190 * k, 560 * k, W, 2); y = word(im, 'KHOLOGE?', 540 * k, y - 6 * k, 960 * k, R, 2); word(im, 'YA WAIT?', 545 * k, 1490 * k, 900 * k, Y, 2); im.save(O + f'/lift-thumbnail-tall-{im.width}x{im.height}.jpg', quality=94, subsampling=0)
im = Image.open(D + '/wide.png').convert('RGB'); dark(im, (900, 0, 1920, 1080), 0, 0, 250); y = word(im, 'GATE', 1512, 200, 560, W, 2); y = word(im, 'KHOLOGE?', 1512, y + 4, 720, R, 2); word(im, 'YA WAIT?', 1512, y + 44, 690, Y, 2); im.resize((1280, 720), Image.LANCZOS).save(O + '/lift-thumbnail-wide-1280x720.jpg', quality=94, subsampling=0)
