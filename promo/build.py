#!/usr/bin/env python3
"""Build the Parshwa Bheruji Beatz promo videos (9:16) from the raw event clips.

Usage:
  python3 promo/build.py SRC_DIR OUT_DIR [--only main,teaser,...] [--vo NAME=path.wav ...]

Raw clips are landscape footage saved sideways (1080x1920 container); they are
rotated back (transpose=2), reframed to a 9:16 crop and upscaled to 1080x1920.
"""
import argparse, os, subprocess, sys, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
W, H, FPS = 1080, 1920, 30

GOLD = (255, 205, 60)
SAFFRON = (255, 140, 26)
WHITE = (255, 255, 255)
CREAM = (255, 240, 210)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)[:2000]); print(r.stderr[-3000:]); sys.exit(1)


# ---------------------------------------------------------------- text cards
def card(path, lines, y, band=True, align="center"):
    """lines: list of (text, fontfile, size, color). y = top of text block (px)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    meas = ImageDraw.Draw(img)
    gap = 14
    sizes = []
    for t, f, s, c in lines:
        fo = font(f, s)
        b = meas.textbbox((0, 0), t, font=fo, stroke_width=0)
        sizes.append((fo, b))
    total = sum(b[3] - b[1] for _, b in sizes) + gap * (len(lines) - 1)
    if band:  # soft dark gradient behind the text block for readability
        g = Image.new("L", (1, H), 0)
        top, bot = y - 170, y + total + 170
        for yy in range(H):
            if top <= yy <= bot:
                d = min(yy - top, bot - yy) / 170.0
                g.putpixel((0, yy), int(170 * min(1.0, d)))
        shade = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        shade.putalpha(g.resize((W, H)))
        img = Image.alpha_composite(img, shade)
    # glow layer + crisp layer
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    crisp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dg, dc = ImageDraw.Draw(glow), ImageDraw.Draw(crisp)
    cy = y
    for (t, f, s, c), (fo, b) in zip(lines, sizes):
        tw = b[2] - b[0]
        x = (W - tw) // 2 - b[0] if align == "center" else 70 - b[0]
        dg.text((x, cy - b[1]), t, font=fo, fill=(0, 0, 0, 255), stroke_width=10, stroke_fill=(0, 0, 0, 255))
        dc.text((x + 4, cy - b[1] + 5), t, font=fo, fill=(0, 0, 0, 160))
        dc.text((x, cy - b[1]), t, font=fo, fill=c + (255,), stroke_width=3, stroke_fill=(40, 10, 0, 255))
        cy += (b[3] - b[1]) + gap
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    img = Image.alpha_composite(img, glow)
    img = Image.alpha_composite(img, crisp)
    img.save(path)


# ---------------------------------------------------------------- shots
def cut_shot(src_dir, tmp, idx, clip, start, dur, xf=0.5, zoom=1.0):
    src = os.path.join(src_dir, clip)
    out = os.path.join(tmp, f"shot_{idx:03d}.mp4")
    sideways = not clip.upper().startswith("8P2A")
    cw = int(608 / zoom) // 2 * 2
    ch = int(1080 / zoom) // 2 * 2
    vf = []
    if sideways:
        vf.append("transpose=2")
    x = f"(iw-{cw})*{xf}"
    if clip.upper().startswith("VDP"):   # upright 9:16 footage (Vicky D Parekh concert reel)
        vf = [f"crop=iw/{zoom}:ih/{zoom}", f"scale={W}:{H}:flags=lanczos", f"fps={FPS}",
              "eq=saturation=1.1:contrast=1.03", "unsharp=5:5:0.6", "setsar=1", "format=yuv420p"]
    else:
        vf += [f"crop={cw}:{ch}:{x}:(ih-{ch})/2", f"scale={W}:{H}:flags=lanczos", f"fps={FPS}",
               "eq=saturation=1.18:contrast=1.05:gamma=1.02", "unsharp=5:5:0.6", "setsar=1", "format=yuv420p"]
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-t", f"{dur:.3f}", "-i", src,
         "-vf", ",".join(vf), "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "16", out])
    return out


def build(name, spec, src_dir, out_dir, vo=None):
    tmp = os.path.join(out_dir, f"_tmp_{name}")
    os.makedirs(tmp, exist_ok=True)
    shots = spec["shots"]
    total = sum(s[2] for s in shots)
    files = [cut_shot(src_dir, tmp, i, *s) for i, s in enumerate(shots)]
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in files)
    base = os.path.join(tmp, "base.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

    # text cards
    inputs = ["-i", base]
    fc, last = [], "[0:v]"
    for k, (t0, t1, lines, y) in enumerate(spec["cards"]):
        p = os.path.join(tmp, f"card_{k}.png")
        card(p, lines, y)
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{total:.3f}", "-i", p]
        fc.append(f"[{k+1}:v]format=rgba,fade=t=in:st={t0}:d=0.25:alpha=1,"
                  f"fade=t=out:st={t1-0.25:.3f}:d=0.25:alpha=1[c{k}]")
        fc.append(f"{last}[c{k}]overlay=x=0:y='if(lt(t,{t0}+0.35),70*(1-(t-{t0})/0.35),0)':"
                  f"enable='between(t,{t0},{t1})'[v{k}]")
        last = f"[v{k}]"
    # white flashes on big beats
    for j, ft in enumerate(spec.get("flashes", [])):
        fc.append(f"{last}drawbox=c=white@0.75:t=fill:enable='between(t,{ft},{ft+0.067})',"
                  f"drawbox=c=white@0.35:t=fill:enable='between(t,{ft+0.067},{ft+0.15})'[f{j}]")
        last = f"[f{j}]"
    # fade from/to black
    fc.append(f"{last}fade=t=in:st=0:d=0.4,fade=t=out:st={total-0.6:.3f}:d=0.6,format=yuv420p[vout]")

    # audio: music bed (+ optional voiceover with ducking)
    mclip, mstart = spec["music"]
    ai = len(spec["cards"]) + 1
    inputs += ["-ss", str(mstart), "-t", f"{total:.3f}", "-i", os.path.join(src_dir, mclip)]
    if vo:
        inputs += ["-i", vo]
        vd = spec.get("vo_delay", 0.6)
        fc.append(f"[{ai}:a]aresample=48000,volume=1.0[mus]")
        fc.append(f"[{ai+1}:a]aresample=48000,adelay={int(vd*1000)}|{int(vd*1000)},apad,"
                  f"atrim=0:{total:.3f},asplit=2[vo1][vo2]")
        fc.append("[mus][vo1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck]")
        fc.append(f"[duck][vo2]amix=inputs=2:duration=first:weights='0.55 1.6':normalize=0,"
                  f"afade=t=in:d=0.5,afade=t=out:st={total-1.0:.3f}:d=1.0,"
                  "loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    else:
        fc.append(f"[{ai}:a]aresample=48000,afade=t=in:d=0.5,afade=t=out:st={total-1.0:.3f}:d=1.0,"
                  "loudnorm=I=-14:TP=-1.5:LRA=11[aout]")

    out = os.path.join(out_dir, spec["out"] + ("" if vo else "_no-vo") + ".mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc),
         "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", "-t", f"{total:.3f}", out])
    shutil.rmtree(tmp)
    print(f"{name}: {total:.1f}s -> {out}")


def make_vo(spec, master, tmp, total):
    """Cut the listed (src_start, src_end, place_at) segments from the master voiceover."""
    segs = spec["vo_segments"]
    fc, labels = [], []
    for i, (a, b, at) in enumerate(segs):
        d = b - a
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,"
                  f"afade=t=in:d=0.02,afade=t=out:st={max(0, d-0.06):.3f}:d=0.06,"
                  f"adelay={int(at*1000)}|{int(at*1000)}[s{i}]")
        labels.append(f"[s{i}]")
    fc.append("".join(labels) + f"amix=inputs={len(segs)}:normalize=0:duration=longest,apad,atrim=0:{total:.3f}[vo]")
    out = os.path.join(tmp, "vo.wav")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", master, "-filter_complex", ";".join(fc),
         "-map", "[vo]", "-ac", "2", out])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--only", default="")
    ap.add_argument("--vo", action="append", default=[], help="name=path.wav")
    ap.add_argument("--vo-master", help="full voiceover; cut per video using vo_segments")
    a = ap.parse_args()
    sys.path.insert(0, HERE)
    from timelines import VIDEOS
    vos = dict(v.split("=", 1) for v in a.vo)
    a.out = os.path.abspath(a.out); a.src = os.path.abspath(a.src)
    os.makedirs(a.out, exist_ok=True)
    for name, spec in VIDEOS.items():
        if a.only and name not in a.only.split(","):
            continue
        vo = vos.get(name)
        if not vo and a.vo_master and spec.get("vo_segments"):
            tmp = os.path.join(a.out, f"_vo_{name}"); os.makedirs(tmp, exist_ok=True)
            vo = make_vo(spec, os.path.abspath(a.vo_master), tmp, sum(x[2] for x in spec["shots"]))
            spec = dict(spec, vo_delay=0.0)
        build(name, spec, a.src, a.out, vo)


if __name__ == "__main__":
    main()
