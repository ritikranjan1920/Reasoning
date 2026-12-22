"""Info-style overlay designer (gold frame, label pills, panels) for build_styled.py.

A card spec is a dict {"els": [element, ...]}; each element is a dict with "k" (kind):
  frame                       thin gold inset border with corner diamonds
  rules  y0, y1               gold hairlines above / below the footage window
  shade  y0, y1, a            dark vertical gradient band for readability
  pill   text, y, color       rounded label pill ("red", "green", "gold") with gold outline
  kicker text, y              small letter-spaced gold caps
  head   text, y, size, font  big gold-gradient headline (Cinzel by default)
  sub    text, y, size, color plain text line (Poppins SemiBold)
  panel  y, h, label, main, sub     dark rounded box with gold outline
  divider y                   short gold line with a diamond in the middle
All y values are the vertical CENTRE of the element in px (1080x1920 canvas).
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
GOLD = (226, 178, 84)
GOLD_LT = (255, 228, 150)
GOLD_DK = (196, 132, 40)
WHITE = (255, 255, 255)
CREAM = (250, 236, 205)
PILLS = {"red": (150, 22, 30), "green": (22, 120, 58), "gold": (120, 80, 20),
         "dark": (40, 14, 14)}


def F(name, size):
    return ImageFont.truetype(os.path.join(HERE, "fonts", name), size)


def _spaced(draw, text, font, spacing):
    """width of text drawn with extra letter spacing"""
    return sum(draw.textlength(ch, font=font) for ch in text) + spacing * (len(text) - 1)


def _draw_spaced(draw, cx, cy, text, font, spacing, fill, stroke=0, sfill=None):
    w = _spaced(draw, text, font, spacing)
    x = cx - w / 2
    for ch in text:
        draw.text((x, cy), ch, font=font, fill=fill, anchor="lm",
                  stroke_width=stroke, stroke_fill=sfill)
        x += draw.textlength(ch, font=font) + spacing
    return w


def _shadow(img, layer, radius=10, alpha=200):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(radius))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: min(255, v * alpha // 255 * 2)))
    img.alpha_composite(sh)
    img.alpha_composite(layer)


def _gold_text(img, cx, cy, text, font, spacing=4):
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    w = _draw_spaced(md, cx, cy, text, font, spacing, 255)
    box = mask.getbbox()
    if not box:
        return
    grad = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    y0, y1 = box[1], box[3]
    for y in range(y0, y1 + 1):
        f = (y - y0) / max(1, y1 - y0)
        c = tuple(int(GOLD_LT[i] + (GOLD_DK[i] - GOLD_LT[i]) * f) for i in range(3))
        gd.line([(0, y), (W, y)], fill=c + (255,))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    layer.paste(grad, (0, 0), mask)
    # thin dark outline for crispness
    ol = Image.new("RGBA", img.size, (0, 0, 0, 0))
    _draw_spaced(ImageDraw.Draw(ol), cx, cy, text, font, spacing, (60, 30, 5, 255),
                 stroke=3, sfill=(60, 30, 5, 255))
    _shadow(img, ol, 14, 230)
    img.alpha_composite(layer)


def _rrect(img, box, r, fill, outline=GOLD, width=3):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)
    _shadow(img, layer, 12, 150)


def render(path, spec):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for e in spec["els"]:
        k = e["k"]
        d = ImageDraw.Draw(img)
        if k == "shade":
            y0, y1, a = e["y0"], e["y1"], e.get("a", 200)
            band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            bd = ImageDraw.Draw(band)
            ramp = e.get("ramp", 120)
            for y in range(max(0, y0), min(H, y1)):
                f = min(1.0, (y - y0) / ramp, (y1 - y) / ramp)
                bd.line([(0, y), (W, y)], fill=(12, 4, 2, int(a * f)))
            img.alpha_composite(band)
        elif k == "frame":
            m = e.get("m", 34)
            d.rectangle([m, m, W - m, H - m], outline=GOLD + (200,), width=2)
            for (x, y) in [(m, m), (W - m, m), (m, H - m), (W - m, H - m)]:
                d.polygon([(x, y - 9), (x + 9, y), (x, y + 9), (x - 9, y)], fill=GOLD_LT)
        elif k == "rules":
            for y in (e["y0"], e["y1"]):
                d.rectangle([0, y - 2, W, y + 1], fill=GOLD + (230,))
        elif k == "divider":
            y, hw = e["y"], e.get("w", 210)
            d.line([(W / 2 - hw, y), (W / 2 - 16, y)], fill=GOLD, width=2)
            d.line([(W / 2 + 16, y), (W / 2 + hw, y)], fill=GOLD, width=2)
            d.polygon([(W / 2, y - 8), (W / 2 + 8, y), (W / 2, y + 8), (W / 2 - 8, y)], fill=GOLD_LT)
        elif k == "pill":
            fo = F(e.get("font", "Poppins-Bold.ttf"), e.get("size", 30))
            sp = e.get("spacing", 5)
            tw = _spaced(d, e["text"], fo, sp)
            ph = e.get("h", int(e.get("size", 30) * 1.9))
            px = e.get("pad", 44)
            y = e["y"]
            box = [W / 2 - tw / 2 - px, y - ph / 2, W / 2 + tw / 2 + px, y + ph / 2]
            _rrect(img, box, ph / 2, PILLS[e.get("color", "red")] + (255,), GOLD, 3)
            _draw_spaced(ImageDraw.Draw(img), W / 2, y + 1, e["text"], fo, sp, e.get("fill", WHITE))
        elif k == "kicker":
            fo = F(e.get("font", "Poppins-SemiBold.ttf"), e.get("size", 34))
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            _draw_spaced(ImageDraw.Draw(lay), W / 2, e["y"], e["text"], fo, e.get("spacing", 6),
                         e.get("fill", GOLD_LT))
            _shadow(img, lay, 8, 220)
        elif k == "head":
            fo = F(e.get("font", "CinzelDecorative-Bold.ttf"), e.get("size", 96))
            _gold_text(img, W / 2, e["y"], e["text"], fo, e.get("spacing", 4))
        elif k == "sub":
            fo = F(e.get("font", "Poppins-SemiBold.ttf"), e.get("size", 42))
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            _draw_spaced(ImageDraw.Draw(lay), W / 2, e["y"], e["text"], fo, e.get("spacing", 1),
                         e.get("fill", WHITE))
            _shadow(img, lay, 8, 230)
        elif k == "panel":
            y, h, pw = e["y"], e.get("h", 210), e.get("w", 860)
            _rrect(img, [W / 2 - pw / 2, y - h / 2, W / 2 + pw / 2, y + h / 2], 26,
                   (34, 12, 12, 225), GOLD, 3)
            dd = ImageDraw.Draw(img)
            rows = [(e.get("label"), "Poppins-SemiBold.ttf", 28, GOLD, 7),
                    (e.get("main"), e.get("main_font", "CinzelDecorative-Bold.ttf"),
                     e.get("main_size", 62), WHITE, 3),
                    (e.get("sub"), "Poppins-SemiBold.ttf", e.get("sub_size", 34), CREAM, 2)]
            rows = [r for r in rows if r[0]]
            hs = [r[2] * 1.25 for r in rows]
            cy = y - sum(hs) / 2
            for (t, f, s, c, sp), hh in zip(rows, hs):
                _draw_spaced(dd, W / 2, cy + hh / 2, t, F(f, s), sp, c)
                cy += hh
    img.save(path)


def render_popup(path, e):
    """browser-style URL popup, saved cropped (animated by build_styled with a pop-in scale).
    e: url, label (above url), button"""
    pw, ph, pad = 900, 400, 40
    img = Image.new("RGBA", (pw + 2 * pad, ph + 2 * pad), (0, 0, 0, 0))
    W0 = img.size[0]
    x0, y0, x1, y1 = pad, pad, pad + pw, pad + ph
    card = Image.new("RGBA", img.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([x0, y0, x1, y1], 34, fill=(255, 252, 245, 255), outline=GOLD, width=4)
    _shadow(img, card, 18, 200)
    d = ImageDraw.Draw(img)
    # browser bar
    bh = 78
    d.rounded_rectangle([x0 + 4, y0 + 4, x1 - 4, y0 + bh], 30, fill=(238, 230, 214, 255))
    d.rectangle([x0 + 4, y0 + bh - 30, x1 - 4, y0 + bh], fill=(238, 230, 214, 255))
    for i, c in enumerate([(236, 94, 84), (244, 190, 60), (98, 196, 86)]):
        cx = x0 + 42 + i * 34
        d.ellipse([cx - 11, y0 + 41 - 11, cx + 11, y0 + 41 + 11], fill=c)
    ab = [x0 + 160, y0 + 18, x1 - 30, y0 + 64]
    d.rounded_rectangle(ab, 23, fill=(255, 255, 255, 255))
    # padlock
    lx, ly = ab[0] + 30, y0 + 44
    d.rounded_rectangle([lx - 10, ly - 4, lx + 10, ly + 12], 3, fill=(22, 120, 58))
    d.arc([lx - 7, ly - 16, lx + 7, ly + 2], 180, 360, fill=(22, 120, 58), width=3)
    d.text((lx + 24, ly + 3), "https://" + e["url"], font=F("Poppins-SemiBold.ttf", 26),
           fill=(70, 60, 50), anchor="lm")
    cx = W0 / 2
    if e.get("label"):
        _draw_spaced(d, cx, y0 + bh + 52, e["label"], F("Poppins-Bold.ttf", 30), 5, (150, 22, 30))
    fo = F("Poppins-ExtraBold.ttf", 84)
    tw = d.textlength(e["url"], font=fo)
    d.text((cx, y0 + bh + 140), e["url"], font=fo, fill=(60, 22, 10), anchor="mm")
    d.line([(cx - tw / 2, y0 + bh + 192), (cx + tw / 2, y0 + bh + 192)], fill=GOLD, width=4)
    # button
    bf = F("Poppins-Bold.ttf", 34)
    bt = e.get("button", "REGISTER NOW")
    bw = _spaced(d, bt, bf, 3) + 150
    by = y1 - 62
    _rrect(img, [cx - bw / 2, by - 36, cx + bw / 2, by + 36], 36, (150, 22, 30, 255), GOLD, 3)
    d = ImageDraw.Draw(img)
    _draw_spaced(d, cx - 22, by + 1, bt, bf, 3, WHITE)
    ax = cx + bw / 2 - 52
    d.polygon([(ax - 10, by - 14), (ax + 12, by), (ax - 10, by + 14)], fill=WHITE)
    img.save(path)


if __name__ == "__main__":   # quick visual test
    import sys
    from timelines_info import info
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for i, (_, _, spec, _) in enumerate(info["cards"]):
        render(os.path.join(out, f"c{i:02d}.png"), spec)
