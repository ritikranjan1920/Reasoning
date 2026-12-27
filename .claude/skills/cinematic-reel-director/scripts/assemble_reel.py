#!/usr/bin/env python3
"""
assemble_reel.py — Render a cinema-grade 9:16 Instagram Reel / YouTube Short (and optional
Instagram Story cards) from a director-authored edl.json using FFmpeg, then generate a
visual QA verification strip (verify_strip.jpg).
"""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Tuple

COLOR_PRESETS: Dict[str, str] = {
    "warm_cinema": (
        "eq=contrast=1.06:saturation=1.10:brightness=0.01,"
        "colorbalance=rs=0.03:gs=0.01:bs=-0.03:rh=0.04:gh=0.01:bh=-0.02,"
        "vignette=PI/6"
    ),
    "moody_teal": (
        "eq=contrast=1.10:saturation=1.06:brightness=-0.02,"
        "colorbalance=rs=-0.04:gs=0.01:bs=0.05:rh=0.05:gh=0.01:bh=-0.03,"
        "vignette=PI/5"
    ),
    "clean_editorial": (
        "eq=contrast=1.04:saturation=0.95:brightness=0.02,"
        "colorbalance=rs=0.01:gs=0.01:bs=0.01"
    ),
    "vintage_film": (
        "curves=r='0/0.04 0.5/0.52 1/0.96':g='0/0.03 0.5/0.50 1/0.95':b='0/0.06 0.5/0.47 1/0.90',"
        "eq=saturation=0.92,vignette=PI/4.5"
    ),
    "natural": "eq=contrast=1.02:saturation=1.03",
}

CAPTION_STYLES: Dict[str, str] = {
    "editorial_minimal": (
        "FontName=DejaVu Sans,FontSize=14,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H80000000,BorderStyle=1,Outline=1.4,Shadow=1,Alignment=2,MarginL=34,MarginR=54,MarginV=68"
    ),
    "bold_reel": (
        "FontName=DejaVu Sans,FontSize=17,Bold=1,PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,BorderStyle=1,Outline=2.4,Shadow=0,Alignment=2,MarginL=34,MarginR=54,MarginV=78"
    ),
}


TRANSITIONS = {"fade", "fadeblack", "fadewhite", "dissolve", "wipeleft", "wiperight", "smoothleft",
               "smoothright", "smoothup", "smoothdown", "zoomin"}

# iPhones and many Androids record HDR (HLG/PQ); untouched it looks washed out in an SDR reel.
HDR_TRANSFERS = {"arib-std-b67", "smpte2084"}
HDR_TO_SDR = (
    "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
    "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
)


def run_cmd(cmd: List[str]) -> None:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg failed ({proc.returncode}):\n{proc.stderr[-1500:]}")


def crop_expression(w: int, h: int, anchor: str) -> str:
    if anchor == "top":
        return f"crop={w}:{h}:(iw-{w})/2:min(ih-{h}\\,ih*0.10)"
    if anchor == "bottom":
        return f"crop={w}:{h}:(iw-{w})/2:max(0\\,ih-{h}-ih*0.08)"
    if anchor == "left":
        return f"crop={w}:{h}:min(iw-{w}\\,iw*0.10):(ih-{h})/2"
    if anchor == "right":
        return f"crop={w}:{h}:max(0\\,iw-{w}-iw*0.10):(ih-{h})/2"
    if "," in anchor:  # normalized focus point "x,y": 0,0 = top-left, 1,1 = bottom-right
        x, y = (float(v) for v in anchor.split(","))
        return f"crop={w}:{h}:(iw-{w})*{x}:(ih-{h})*{y}"
    return f"crop={w}:{h}"


def validate_edl(edl: Dict[str, Any]) -> None:
    """Report every problem up front, rather than failing (or silently degrading) mid-render."""
    errors: List[str] = []
    if not edl.get("clips"):
        errors.append("no clips")
    for i, c in enumerate(edl.get("clips", [])):
        where = f"clips[{i}]"
        if not Path(c.get("path", "")).is_file():
            errors.append(f"{where}: file not found: {c.get('path')}")
        if c.get("type") not in ("photo", "video"):
            errors.append(f"{where}: type must be photo or video")
        if float(c.get("duration", 0)) <= 0:
            errors.append(f"{where}: duration must be > 0")
        if c.get("dialogue") and (c.get("type") != "video" or abs(float(c.get("speed", 1.0)) - 1.0) >= 0.05):
            errors.append(f"{where}: dialogue needs a video clip at speed 1.0")
        if float(c.get("speed", 1.0)) <= 0:
            errors.append(f"{where}: speed must be > 0")
        t = c.get("transition_out", "cut")
        if t != "cut" and t not in TRANSITIONS:
            errors.append(f"{where}: unknown transition_out '{t}' (use cut or one of {sorted(TRANSITIONS)})")
        a = c.get("crop_anchor", "center")
        if a not in ("center", "top", "bottom", "left", "right"):
            try:
                x, y = (float(v) for v in a.split(","))
                if not (0 <= x <= 1 and 0 <= y <= 1):
                    raise ValueError
            except (ValueError, AttributeError):
                errors.append(f"{where}: crop_anchor '{a}' is not a named anchor or 'x,y' within 0..1")
    if edl.get("color_grade", "warm_cinema") not in COLOR_PRESETS:
        errors.append(f"unknown color_grade (use one of {sorted(COLOR_PRESETS)})")
    for label, val in (("audio.path", edl.get("audio", {}).get("path")),
                       ("captions.srt_path", edl.get("captions", {}).get("srt_path"))):
        if val and not Path(val).is_file():
            errors.append(f"{label}: file not found: {val}")
    if errors:
        sys.exit("Invalid EDL:\n  - " + "\n  - ".join(errors))


def probe_video(src: Path) -> Dict[str, Any]:
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(src)],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
    ).stdout
    data = json.loads(out or "{}")
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    return {
        "duration": float(v.get("duration") or data.get("format", {}).get("duration") or 0.0),
        "has_audio": any(s.get("codec_type") == "audio" for s in streams),
        "hdr": v.get("color_transfer") in HDR_TRANSFERS,
    }


def render_clip_segment(
    clip: Dict[str, Any],
    out_mp4: Path,
    frames: int,
    w: int,
    h: int,
    fps: int,
    look: str,
) -> None:
    """Render exactly `frames` graded, silent frames. Clip ambience is mixed separately."""
    src = str(Path(clip["path"]).resolve())
    anchor = clip.get("crop_anchor", "center")
    encode = ["-frames:v", str(frames), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
              "-threads", "2", str(out_mp4)]

    if clip["type"] == "photo":
        # Ken Burns spans the whole segment; zoompan expands the single input frame to `frames`.
        center = "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        kb = {
            "zoom_out": f"z='1.08-0.08*on/{frames}':{center}",
            "pan_right": f"z='1.08':x='(iw-iw/zoom)*on/{frames}':y='ih/2-(ih/zoom/2)'",
            "pan_left": f"z='1.08':x='(iw-iw/zoom)*(1-on/{frames})':y='ih/2-(ih/zoom/2)'",
        }.get(clip.get("ken_burns", "zoom_in"), f"z='1.0+0.08*on/{frames}':{center}")
        vf = (
            f"scale={w * 2}:{h * 2}:force_original_aspect_ratio=increase,"
            f"{crop_expression(w * 2, h * 2, anchor)},"
            f"zoompan={kb}:d={frames}:s={w}x{h}:fps={fps},{look}"
        )
        run_cmd(["ffmpeg", "-y", "-i", src, "-vf", vf, *encode])
        return

    speed = float(clip.get("speed", 1.0))
    start = float(clip.get("start", 0.0))
    read_dur = frames / fps * speed
    info = probe_video(Path(src))
    if start >= info["duration"]:
        raise RuntimeError(f"{src}: start {start}s is past the end of the clip ({info['duration']:.2f}s)")
    need = float(clip["duration"]) * speed
    if info["duration"] - start < need - 0.05:
        print(f"WARNING: {src}: needs {need:.2f}s from {start}s but only {info['duration'] - start:.2f}s "
              "exists; the last frame will freeze. Shorten it or move start.", file=sys.stderr)
    # tpad covers a short source or a transition tail running past its end.
    vf = (
        f"setpts=(PTS-STARTPTS)/{speed:.5f},fps={fps},"
        f"{HDR_TO_SDR if info['hdr'] else ''}"
        f"scale={w}:{h}:force_original_aspect_ratio=increase,{crop_expression(w, h, anchor)},"
        f"tpad=stop_mode=clone:stop={frames},{look}"
    )
    run_cmd(["ffmpeg", "-y", "-ss", f"{start:.3f}", "-t", f"{read_dur:.3f}", "-i", src, "-vf", vf, *encode])


def build_video_graph(clips: List[Dict[str, Any]], starts: List[int], fps: int) -> Tuple[str, str]:
    """Hard cuts become concat; transitions become xfade starting exactly on the planned cut point."""
    groups: List[List[int]] = [[0]]
    for i in range(1, len(clips)):
        if clips[i - 1].get("transition_out", "cut") == "cut":
            groups[-1].append(i)
        else:
            groups.append([i])
    parts = []
    for g, members in enumerate(groups):
        pads = "".join(f"[{i}:v]" for i in members)
        parts.append(f"{pads}concat=n={len(members)}:v=1:a=0,fps={fps},settb=1/{fps}[g{g}]")
    cur = "g0"
    for g in range(1, len(groups)):
        first = groups[g][0]
        prev = clips[first - 1]
        t = transition_frames(prev, clips[first], fps) / fps
        parts.append(
            f"[{cur}][g{g}]xfade=transition={prev['transition_out']}:duration={t:.4f}:"
            f"offset={starts[first] / fps:.4f}[x{g}]"
        )
        cur = f"x{g}"
    return ";".join(parts), cur


def transition_frames(clip: Dict[str, Any], nxt: Dict[str, Any], fps: int) -> int:
    """Transition length, capped at half the incoming clip so it can never swallow it."""
    if clip.get("transition_out", "cut") == "cut":
        return 0
    want = float(clip.get("transition_sec", 0.25))
    return max(1, round(min(want, float(nxt["duration"]) / 2) * fps))


def generate_verify_strip(video_path: Path, out_jpg: Path, starts: List[int], cols: int = 6) -> None:
    """Tile the middle frame of every clip (evenly thinned past 36), in playback order."""
    mids = [(a + b) // 2 for a, b in zip(starts, starts[1:])]
    if len(mids) > 36:
        mids = [mids[int(i * len(mids) / 36)] for i in range(36)]
    pick = "+".join(f"eq(n\\,{m})" for m in mids)
    run_cmd([
        "ffmpeg", "-y", "-i", str(video_path),
        "-vf", f"select={pick},scale=270:-2,tile={min(cols, len(mids))}x{math.ceil(len(mids) / cols)}",
        "-frames:v", "1", "-q:v", "3", str(out_jpg),
    ])


def slice_stories(master_mp4: Path, stories_dir: Path, card_sec: int, total_sec: float) -> List[str]:
    stories_dir.mkdir(parents=True, exist_ok=True)
    n_cards = max(1, math.ceil(total_sec / card_sec))
    paths: List[str] = []
    for i in range(n_cards):
        st = i * card_sec
        out_card = stories_dir / f"story_{i + 1:02d}.mp4"
        run_cmd([
            "ffmpeg", "-y",
            "-ss", f"{st:.2f}", "-t", f"{card_sec:.2f}", "-i", str(master_mp4),
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            str(out_card),
        ])
        paths.append(str(out_card))
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Assemble vertical Reel/Short and Story cards from edl.json.")
    parser.add_argument("--edl", required=True, help="Path to edl.json")
    parser.add_argument("--output", required=True, help="Output master reel MP4 path")
    parser.add_argument("--stories-dir", default=None, help="Optional directory to slice Instagram Story cards")
    parser.add_argument("--story-duration", type=int, default=15, help="Story card duration in seconds (default: 15)")
    parser.add_argument("--draft", action="store_true",
                        help="Half-resolution, fast encode for checking framing and timing before the final render")
    args = parser.parse_args()

    edl = json.loads(Path(args.edl).read_text(encoding="utf-8"))
    validate_edl(edl)
    w, h = edl.get("resolution", [1080, 1920])
    if args.draft:
        w, h = w // 4 * 2, h // 4 * 2
    fps = int(edl.get("fps", 30))
    grade_name = edl.get("color_grade", "warm_cinema")
    grain = int(edl.get("film_grain", 5))
    look = COLOR_PRESETS[grade_name] + (f",noise=alls={grain}:allf=t+u" if grain > 0 else "")
    look += ",setsar=1,format=yuv420p"
    audio_cfg = edl.get("audio", {})
    keep_clip_audio = bool(audio_cfg.get("keep_clip_audio", False))

    out_mp4 = Path(args.output).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    # Snap cumulative cut points (not individual durations) to frames, so a run of 0.51s beats
    # never drifts off the music.
    clips = edl["clips"]
    starts, t = [0], 0.0
    for clip in clips:
        t += float(clip["duration"])
        starts.append(max(starts[-1] + 1, round(t * fps)))
    total_dur = starts[-1] / fps

    with tempfile.TemporaryDirectory(prefix="reel_build_") as tmp_str:
        tmp = Path(tmp_str)
        segs = [tmp / f"seg_{i:03d}.mp4" for i in range(len(clips))]

        def render(i: int) -> None:
            tail = transition_frames(clips[i], clips[i + 1], fps) if i + 1 < len(clips) else 0
            render_clip_segment(clips[i], segs[i], starts[i + 1] - starts[i] + tail, w, h, fps, look)

        with ThreadPoolExecutor(max_workers=max(1, min(4, (os.cpu_count() or 2) // 2))) as pool:
            list(pool.map(render, range(len(clips))))

        cmd = ["ffmpeg", "-y"]
        for seg in segs:
            cmd += ["-i", str(seg)]
        n_inputs = len(segs)
        graph, vlabel = build_video_graph(clips, starts, fps)

        cap_cfg = edl.get("captions", {})
        if cap_cfg.get("srt_path"):
            style_str = CAPTION_STYLES.get(cap_cfg.get("style", "editorial_minimal"), CAPTION_STYLES["editorial_minimal"])
            # Copy SRT into tmp to avoid path escaping issues in ffmpeg subtitles filter
            local_srt = tmp / "caps.srt"
            shutil.copy2(cap_cfg["srt_path"], local_srt)
            graph += f";[{vlabel}]subtitles='{local_srt}':force_style='{style_str}'[vcap]"
            vlabel = "vcap"

        # Audio: silence bed + music + each clip's ambience placed at its cut point.
        cmd += ["-f", "lavfi", "-t", f"{total_dur:.4f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
        mix = [f"[{n_inputs}:a]"]
        n_inputs += 1
        to_stereo = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"
        if audio_cfg.get("path"):
            m_start = float(audio_cfg.get("start_sec", 0.0))
            fade_in = float(audio_cfg.get("fade_in_sec", 0.6))
            fade_out = float(audio_cfg.get("fade_out_sec", 1.2))
            music = Path(audio_cfg["path"]).resolve()
            left = float(json.loads(subprocess.run(
                ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", str(music)],
                stdout=subprocess.PIPE, text=True).stdout)["format"]["duration"]) - m_start
            if left < total_dur - 0.05:
                print(f"WARNING: music has only {max(left, 0):.1f}s after start_sec for a {total_dur:.1f}s reel; "
                      "the end will be silent.", file=sys.stderr)
            cmd += ["-ss", f"{m_start:.3f}", "-t", f"{total_dur:.4f}", "-i", str(music)]
            # Dip the music under dialogue, with short ramps so the change is not a jolt
            duck = float(audio_cfg.get("dialogue_music_volume", 0.15))
            dips = "".join(
                f"*(1-{1 - duck:.3f}*clip(min((t-{starts[i] / fps:.3f})/0.15+1\\,({starts[i + 1] / fps:.3f}-t)/0.15+1)\\,0\\,1))"
                for i, c in enumerate(clips) if c.get("dialogue")
            )
            graph += (
                f";[{n_inputs}:a]{to_stereo},afade=t=in:st=0:d={fade_in},"
                f"afade=t=out:st={max(0.0, total_dur - fade_out):.3f}:d={fade_out},"
                f"volume={float(audio_cfg.get('music_volume', 0.92))}{dips}:eval=frame[mus]"
            )
            mix.append("[mus]")
            n_inputs += 1
        if keep_clip_audio or any(c.get("dialogue") for c in clips):
            for i, clip in enumerate(clips):
                if not (keep_clip_audio or clip.get("dialogue")):
                    continue
                # Speed-changed clips stay silent: pitch-shifted ambience sounds like a mistake.
                if clip["type"] != "video" or abs(float(clip.get("speed", 1.0)) - 1.0) >= 0.05:
                    continue
                if not probe_video(Path(clip["path"]))["has_audio"]:
                    if clip.get("dialogue"):
                        print(f"WARNING: clips[{i}] is marked dialogue but has no audio track", file=sys.stderr)
                    continue
                ambience = 1.0 if clip.get("dialogue") else float(audio_cfg.get("clip_audio_volume", 0.25))
                d = (starts[i + 1] - starts[i]) / fps
                cmd += ["-ss", f"{float(clip.get('start', 0.0)):.3f}", "-t", f"{d:.4f}", "-vn",
                        "-i", str(Path(clip["path"]).resolve())]
                graph += (
                    f";[{n_inputs}:a:0]{to_stereo},afade=t=in:d=0.03,"
                    f"afade=t=out:st={max(0.0, d - 0.03):.3f}:d=0.03,"
                    f"volume={float(clip.get('audio_volume', ambience))},"
                    f"adelay={round(starts[i] / fps * 1000)}:all=1[amb{i}]"
                )
                mix.append(f"[amb{i}]")
                n_inputs += 1
        graph += f";{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0"
        graph += ",loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]" if len(mix) > 1 else "[aout]"

        # Single final encode: transitions, captions and audio together.
        run_cmd(cmd + [
            "-filter_complex", graph, "-map", f"[{vlabel}]", "-map", "[aout]",
            "-frames:v", str(starts[-1]), "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast" if args.draft else "fast",
            "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            str(out_mp4),
        ])

    verify_jpg = out_mp4.parent / "verify_strip.jpg"
    generate_verify_strip(out_mp4, verify_jpg, starts)

    story_files: List[str] = []
    if args.stories_dir:
        story_files = slice_stories(out_mp4, Path(args.stories_dir).resolve(), args.story_duration, total_dur)

    print(
        json.dumps(
            {
                "output_reel": str(out_mp4),
                "duration_sec": round(total_dur, 2),
                "verify_strip": str(verify_jpg),
                "stories": story_files,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
