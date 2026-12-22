#!/usr/bin/env python3
"""Styled renderer for the concept videos (5_Cinematic, 6_Hype).

Adds what build.py does not have: Ken Burns zooms, slow motion, punch-in cuts,
dissolve / dip-to-black transitions, colour-grade presets, film grain, vignette.

Shot timing model: each shot's `d` is its slot on the timeline (start-to-start).
A dissolve into the next shot borrows extra frames from the end of this shot, so
shot start times are simply cumulative sums of `d` -> easy to sync to the voice.

Usage:
  python3 promo/build_styled.py SRC_DIR OUT_DIR [--only cinematic,hype] [--plan]
"""
import argparse, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import card, run, W, H, FPS  # noqa: E402
import info_cards  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

GRADES = {
    # warm, soft, filmic
    "cinematic": ("eq=saturation=1.08:contrast=1.06:gamma=0.97,"
                  "colorbalance=rs=0.05:gs=0.01:bs=-0.05:rm=0.04:bm=-0.04:rh=0.03:bh=-0.03,"
                  "vignette=angle=PI/4.2,noise=alls=5:allf=t"),
    # bright, warm, celebratory
    "festive": ("eq=saturation=1.25:contrast=1.08:gamma=1.04,"
                "colorbalance=rs=0.04:bs=-0.03:rh=0.04:bh=-0.04,"
                "unsharp=5:5:0.6,vignette=angle=PI/5"),
    # punchy, saturated, crisp
    "hype": ("eq=saturation=1.32:contrast=1.12:gamma=1.0,"
             "unsharp=5:5:0.8,vignette=angle=PI/5"),
}


def cut_shot(src_dir, tmp, idx, sh, extra, grade):
    clip, start, d = sh["c"], sh["s"], sh["d"]
    xf = sh.get("x", 0.5)
    slow = sh.get("slow", 1.0)          # 1.5 = play 1.5x slower
    z0, z1 = sh.get("zoom", (1.0, 1.0))
    punch = sh.get("punch", False)
    L = d + extra                        # rendered length of this piece
    src_len = L / slow + 0.3
    vertical = clip.upper().startswith("VDP")   # upright 9:16 footage
    sideways = not clip.upper().startswith("8P2A") and not vertical
    vf = ["transpose=2"] if sideways else []
    vf += ([] if vertical else [f"crop=608:1080:(iw-608)*{xf}:0"]) + \
          [f"setpts=(PTS-STARTPTS)*{slow}", f"fps={FPS}", f"scale={W}:{H}:flags=lanczos"]
    Z = f"({z0}+({z1}-{z0})*t/{L:.3f})"
    if punch:
        Z += "+0.14*max(0\\,1-t/0.28)"
    if z0 != 1.0 or z1 != 1.0 or punch:
        vf += [f"scale=w='2*trunc({W/2}*({Z}))':h='2*trunc({H/2}*({Z}))':eval=frame:flags=bicubic",
               f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2"]
    vf += [GRADES[grade], "setsar=1", "format=yuv420p"]
    win = sh.get("win")
    if win is not None:
        # sharp square window (native res) over a blurred, darkened full-frame copy
        rot = "transpose=2," if sideways else ""
        pre = f"{rot}setpts=(PTS-STARTPTS)*{slow},fps={FPS}"
        wz = ""
        if z0 != 1.0 or z1 != 1.0 or punch:
            wz = (f",scale=w='2*trunc(540*({Z}))':h='2*trunc(540*({Z}))':eval=frame:flags=bicubic,"
                  f"crop={W}:{W}:(iw-{W})/2:(ih-{W})/2")
        fc = (f"[0:v]{pre},split=2[a][b];" +
              (f"[a]crop=iw:iw:0:(ih-iw)*{sh.get('y', 0.25)}," if vertical else f"[a]crop=ih:ih:(iw-ih)*{xf}:0,") +
              f"scale={W}:{W}:flags=lanczos{wz},{GRADES[grade]}[w];"
              f"[b]scale=-2:480,crop=270:480,boxblur=10:2,scale={W}:{H},eq=brightness=-0.22:saturation=0.8[bg];"
              f"[bg][w]overlay=0:{win},setsar=1,format=yuv420p[v]")
        vf = None
    elif sh.get("dim"):
        vf.insert(-2, f"boxblur={sh.get('blur', 0)}:1,eq=brightness=-{sh['dim']}" if sh.get("blur")
                  else f"eq=brightness=-{sh['dim']}")
    out = os.path.join(tmp, f"shot_{idx:03d}.mp4")
    vargs = ["-vf", ",".join(vf)] if vf else ["-filter_complex", fc, "-map", "[v]"]
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-t", f"{src_len:.3f}",
         "-i", os.path.join(src_dir, clip), *vargs, "-an",
         "-frames:v", str(round(L * FPS)), "-c:v", "libx264", "-preset", "fast", "-crf", "16", out])
    return out


def plan(spec):
    t, rows = 0.0, []
    for sh in spec["shots"]:
        rows.append((round(t, 2), sh["c"], sh["s"], sh["d"]))
        t += sh["d"]
    return rows, t


def build(name, spec, src_dir, out_dir):
    tmp = os.path.join(out_dir, f"_tmp_{name}")
    os.makedirs(tmp, exist_ok=True)
    shots = spec["shots"]
    _, total = plan(spec)
    grade = spec["grade"]
    files = []
    for i, sh in enumerate(shots):
        nxt = shots[i + 1] if i + 1 < len(shots) else None
        extra = nxt["t"][1] if nxt and nxt.get("t", ("cut", 0))[0] != "cut" else 0.0
        files.append(cut_shot(src_dir, tmp, i, sh, extra, grade))

    # join with cuts / dissolves
    inputs, fc = [], []
    for f in files:
        inputs += ["-i", f]
    # one common timebase for every shot and join (concat and xfade differ otherwise)
    for i in range(len(files)):
        fc.append(f"[{i}:v]settb=1/{FPS},setpts=N[s{i}]")
    cur, t = "[s0]", shots[0]["d"]
    for i in range(1, len(shots)):
        kind, td = shots[i].get("t", ("cut", 0))
        lab = f"[j{i}]"
        if kind == "cut":
            fc.append(f"{cur}[s{i}]concat=n=2:v=1:a=0,settb=1/{FPS}{lab}")
        else:
            tr = {"fade": "fade", "black": "fadeblack", "white": "fadewhite"}[kind]
            fc.append(f"{cur}[s{i}]xfade=transition={tr}:duration={td}:offset={t:.3f},settb=1/{FPS}{lab}")
        cur, t = lab, t + shots[i]["d"]

    n = len(files)
    extra_inputs = []
    for k, (t0, t1, lines, y) in enumerate(spec["cards"]):
        p = os.path.join(tmp, f"card_{k}.png")
        if isinstance(lines, dict):
            info_cards.render(p, lines)
        else:
            card(p, lines, y, band=spec.get("band", True))
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{total:.3f}", "-i", p]
        fi = spec.get("card_fade", 0.25)
        fc.append(f"[{n+k}:v]format=rgba,fade=t=in:st={t0}:d={fi}:alpha=1,"
                  f"fade=t=out:st={t1-fi:.3f}:d={fi}:alpha=1[c{k}]")
        slide = spec.get("card_slide", 70)
        fc.append(f"{cur}[c{k}]overlay=x=0:y='if(lt(t,{t0}+0.35),{slide}*(1-(t-{t0})/0.35),0)':"
                  f"enable='between(t,{t0},{t1})'[o{k}]")
        cur = f"[o{k}]"
        pop = lines.get("popup") if isinstance(lines, dict) else None
        if pop:   # browser-style URL popup with a springy pop-in
            pp = os.path.join(tmp, f"popup_{k}.png")
            info_cards.render_popup(pp, pop)
            extra_inputs.append(pp)
            pi = n + len(spec["cards"]) + len(extra_inputs) - 1
            p0 = pop["t"]
            sc = (f"if(lt(t,{p0}),0.5,if(lt(t,{p0}+0.22),0.5+0.62*(t-{p0})/0.22,"
                  f"if(lt(t,{p0}+0.4),1.12-0.12*(t-{p0}-0.22)/0.18,1)))")
            fc.append(f"[{pi}:v]format=rgba,scale=w='trunc(iw*{sc}/2)*2':h=-2:eval=frame,"
                      f"fade=t=in:st={p0}:d=0.12:alpha=1,fade=t=out:st={t1-fi:.3f}:d={fi}:alpha=1[pp{k}]")
            fc.append(f"{cur}[pp{k}]overlay=x='(W-w)/2':y='{pop['cy']}-h/2':eval=frame:"
                      f"enable='between(t,{p0},{t1})'[op{k}]")
            cur = f"[op{k}]"
    for pp in extra_inputs:   # popup inputs come after all card inputs
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{total:.3f}", "-i", pp]
    for j, ft in enumerate(spec.get("flashes", [])):
        fc.append(f"{cur}drawbox=c=white@0.8:t=fill:enable='between(t,{ft},{ft+0.067})',"
                  f"drawbox=c=white@0.35:t=fill:enable='between(t,{ft+0.067},{ft+0.15})'[f{j}]")
        cur = f"[f{j}]"
    fc.append(f"{cur}fade=t=in:st=0:d={spec.get('fade_in', 0.4)},"
              f"fade=t=out:st={total-0.8:.3f}:d=0.8,format=yuv420p[vout]")

    # audio: music + voiceover (ducked)
    ai = n + len(spec["cards"]) + len(extra_inputs)
    mfile, mstart = spec["music"]
    mpath = mfile if os.path.isabs(mfile) else (os.path.join(HERE, mfile) if mfile.startswith("music/")
                                               else os.path.join(src_dir, mfile))
    inputs += ["-ss", str(mstart), "-t", f"{total:.3f}", "-i", mpath, "-i", os.path.join(HERE, spec["vo"])]
    vd = int(spec["vo_delay"] * 1000)
    thr, ratio, mw, vw = spec.get("duck", (0.03, 8, 0.55, 1.6))
    fc.append(f"[{ai}:a]aresample=48000,apad,atrim=0:{total:.3f}[mus]")
    fc.append(f"[{ai+1}:a]aresample=48000,adelay={vd}|{vd},apad,atrim=0:{total:.3f},asplit=2[v1][v2]")
    fc.append(f"[mus][v1]sidechaincompress=threshold={thr}:ratio={ratio}:attack=20:release=500[duck]")
    fc.append(f"[duck][v2]amix=inputs=2:duration=first:weights='{mw} {vw}':normalize=0,"
              f"afade=t=in:d=0.3,afade=t=out:st={total-1.2:.3f}:d=1.2,"
              "loudnorm=I=-14:TP=-1.5:LRA=11[aout]")

    out = os.path.join(out_dir, spec["out"] + ".mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc),
         "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", "-t", f"{total:.3f}", out])
    shutil.rmtree(tmp)
    print(f"{name}: {total:.1f}s -> {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--only", default="")
    ap.add_argument("--plan", action="store_true")
    a = ap.parse_args()
    from timelines_styled import VIDEOS
    from timelines_info import VIDEOS as INFO
    VIDEOS = {**VIDEOS, **INFO}
    a.src, a.out = os.path.abspath(a.src), os.path.abspath(a.out)
    os.makedirs(a.out, exist_ok=True)
    for name, spec in VIDEOS.items():
        if a.only and name not in a.only.split(","):
            continue
        if a.plan:
            rows, total = plan(spec)
            print(f"== {name} ({total:.1f}s)")
            for r in rows:
                print("  ", r)
            continue
        build(name, spec, a.src, a.out)


if __name__ == "__main__":
    main()
