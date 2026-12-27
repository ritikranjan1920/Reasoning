#!/usr/bin/env python3
"""
analyze_beats_and_media.py — Two-in-one helper for cinematic-reel-director:
1. --media-dir: Scores photos and video keyframes for technical quality (sharpness,
   exposure balance, contrast) to filter out blurry/pocket/blown-out shots.
2. --audio: Detects BPM, beat timestamps, and high-energy drop moments using librosa
   (when installed) or a lightweight FFmpeg + NumPy energy-onset fallback.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}


def score_image_array(gray: np.ndarray) -> Dict[str, Any]:
    """Compute Laplacian variance sharpness, mean exposure, and contrast."""
    # 3x3 discrete Laplacian kernel using pure NumPy (no OpenCV required)
    lap = (
        -4.0 * gray[1:-1, 1:-1]
        + gray[:-2, 1:-1]
        + gray[2:, 1:-1]
        + gray[1:-1, :-2]
        + gray[1:-1, 2:]
    )
    sharpness = float(np.var(lap))
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))

    flags: List[str] = []
    if sharpness < 35.0:
        flags.append("blurry")
    if brightness < 32.0:
        flags.append("underexposed")
    elif brightness > 225.0:
        flags.append("overexposed")
    if contrast < 18.0:
        flags.append("low_contrast")

    # Normalized 0..100 technical score
    sharp_score = min(100.0, (sharpness / 250.0) * 100.0)
    exp_score = max(0.0, 100.0 - abs(brightness - 125.0) * 1.1)
    con_score = min(100.0, (contrast / 65.0) * 100.0)
    overall = round(0.50 * sharp_score + 0.30 * exp_score + 0.20 * con_score, 1)

    return {
        "technical_score": overall,
        "sharpness": round(sharpness, 1),
        "brightness": round(brightness, 1),
        "contrast": round(contrast, 1),
        "flags": flags,
        "keep_recommended": len(flags) == 0 and overall >= 45.0,
    }


def analyze_media_directory(media_dir: Path) -> Dict[str, Any]:
    if Image is None:
        raise RuntimeError("Pillow is required. Install with: pip install pillow")

    results: List[Dict[str, Any]] = []
    for p in sorted(media_dir.iterdir()):
        if not p.is_file() or p.name.startswith("contact_sheet"):
            continue
        ext = p.suffix.lower()
        if ext not in (IMAGE_EXTS | VIDEO_EXTS):
            continue

        sample_path = p
        cleanup = False
        if ext in VIDEO_EXTS:
            tmp = p.with_suffix(".qa_frame.jpg")
            subprocess.run(
                ["ffmpeg", "-y", "-ss", "0.5", "-i", str(p), "-frames:v", "1", "-q:v", "3", str(tmp)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=15,
            )
            if not tmp.exists():
                results.append({"filename": p.name, "path": str(p), "error": "frame_extract_failed"})
                continue
            sample_path = tmp
            cleanup = True

        try:
            with Image.open(sample_path) as im:
                im = ImageOps.exif_transpose(im).convert("L")
                im.thumbnail((640, 640))
                arr = np.asarray(im, dtype=np.float32)
            metrics = score_image_array(arr)
            results.append(
                {
                    "filename": p.name,
                    "path": str(p),
                    "type": "video" if ext in VIDEO_EXTS else "photo",
                    **metrics,
                }
            )
        except Exception as exc:
            results.append({"filename": p.name, "path": str(p), "error": str(exc)})
        finally:
            if cleanup and sample_path.exists():
                sample_path.unlink(missing_ok=True)

    results.sort(key=lambda r: r.get("technical_score", 0.0), reverse=True)
    return {
        "total_analyzed": len(results),
        "recommended_count": sum(1 for r in results if r.get("keep_recommended")),
        "items": results,
    }


def find_drops(rms: np.ndarray, dt: float, beats: List[float], count: int = 5) -> List[float]:
    """Moments where the next 2s are much louder than the previous 2s, at least 4s apart,
    strongest first, snapped to the nearest beat."""
    n = int(2.0 / dt)
    if len(rms) < 2 * n + 1:
        return []
    c = np.concatenate([[0.0], np.cumsum(rms)])
    idx = np.arange(n, len(rms) - n)
    jump = (c[idx + n] - c[idx]) - (c[idx] - c[idx - n])
    floor = 0.25 * float(jump.max())
    drops: List[float] = []
    while len(drops) < count and jump.max() > max(floor, 1e-6):
        i = int(np.argmax(jump))
        t = float(idx[i]) * dt
        jump[max(0, i - 2 * n) : i + 2 * n] = -np.inf
        near = min(beats, key=lambda b: abs(b - t)) if beats else t
        drops.append(round(near if abs(near - t) < 0.3 else t, 2))
    return drops


def analyze_audio_beats(audio_path: Path) -> Dict[str, Any]:
    """Detect BPM, beats, and peak energy drops."""
    try:
        import librosa  # type: ignore

        y, sr = librosa.load(str(audio_path), sr=22050, mono=True)
        duration = round(len(y) / sr, 2)
        tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
        bpm = float(np.atleast_1d(tempo)[0])
        beats = [round(float(t), 3) for t in librosa.frames_to_time(beat_frames, sr=sr)]

        rms = librosa.feature.rms(y=y)[0]
        times = librosa.frames_to_time(np.arange(len(rms)), sr=sr)
        drops = find_drops(rms, float(times[1] - times[0]), beats)

        return {
            "engine": "librosa",
            "audio_path": str(audio_path),
            "duration_sec": duration,
            "bpm": round(bpm, 1),
            "beat_interval_sec": round(60.0 / bpm, 3) if bpm > 0 else 0.5,
            "beats": beats,
            "suggested_drops": drops,
        }
    except ImportError:
        pass

    # NumPy fallback: spectral flux -> tempo by autocorrelation -> best-fitting steady beat grid.
    # A grid (rather than thresholded peaks) keeps beats in quiet intros and breakdowns.
    sr = 16000
    cmd = [
        "ffmpeg",
        "-i",
        str(audio_path),
        "-ac",
        "1",
        "-ar",
        str(sr),
        "-f",
        "f32le",
        "-v",
        "quiet",
        "pipe:1",
    ]
    raw = subprocess.check_output(cmd, timeout=30)
    samples = np.frombuffer(raw, dtype=np.float32)
    duration = round(len(samples) / sr, 2)

    hop, win = 160, 1024  # 10ms steps
    dt = hop / sr
    if duration < 4:
        return {"engine": "ffmpeg_flux_fallback", "audio_path": str(audio_path), "duration_sec": duration,
                "bpm": None, "beat_interval_sec": None, "beats": [], "suggested_drops": []}
    frames = np.lib.stride_tricks.sliding_window_view(samples, win)[::hop]
    hann = np.hanning(win).astype(np.float32)
    mags = np.concatenate([np.log1p(100 * np.abs(np.fft.rfft(frames[i : i + 2000] * hann, axis=1))).astype(np.float32)
                           for i in range(0, len(frames), 2000)])
    flux = np.maximum(0.0, np.diff(mags, axis=0, prepend=mags[:1])).sum(axis=1)
    flux = np.maximum(0.0, flux - np.convolve(flux, np.ones(50) / 50, mode="same"))
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)

    # Tempo 65-180 BPM, mildly favouring ~115 to settle half/double-time ambiguity
    lags = np.arange(int(60 / 180 / dt), int(60 / 65 / dt) + 1)
    ac = np.array([float(np.dot(flux[l:], flux[:-l])) / (len(flux) - l) for l in lags])
    ac *= np.exp(-0.5 * (np.log2(60 / (lags * dt) / 115) / 0.9) ** 2)
    coarse = float(lags[int(np.argmax(ac))])

    # Refine period and phase together, so the grid stays aligned to the end of the track
    env = np.convolve(flux, [0.25, 0.5, 1.0, 0.5, 0.25], mode="same")
    best = (-1.0, coarse, 0.0)
    for period in np.arange(coarse - 1.0, coarse + 1.0, 0.01):
        steps = np.arange(int((len(env) - 1) / period)) * period
        for phase in np.arange(0, period, 1.0):
            score = float(env[(steps + phase).astype(int)].mean())
            if score > best[0]:
                best = (score, period, phase)
    _, period, phase = best
    med_iv = period * dt
    bpm = round(60.0 / med_iv, 1)
    offset = win / 2 / sr
    beats = [round(float(x), 3) for x in np.arange(phase * dt + offset, duration, med_iv)]
    drops = find_drops(rms, dt, beats)

    return {
        "engine": "ffmpeg_flux_fallback",
        "audio_path": str(audio_path),
        "duration_sec": duration,
        "bpm": bpm,
        "beat_interval_sec": round(med_iv, 3),
        "beats": beats,
        "suggested_drops": drops,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Score media quality and/or analyze audio beats.")
    parser.add_argument("--media-dir", type=str, help="Directory of photos/videos to score")
    parser.add_argument("--audio", type=str, help="Audio file (mp3/wav/m4a) for beat & drop analysis")
    parser.add_argument("--out", type=str, required=True, help="Output JSON report path")
    args = parser.parse_args()

    report: Dict[str, Any] = {}
    if args.media_dir:
        report["media_quality"] = analyze_media_directory(Path(args.media_dir).resolve())
    if args.audio:
        report["audio_analysis"] = analyze_audio_beats(Path(args.audio).resolve())
    if not report:
        print("Error: Provide --media-dir and/or --audio.", file=sys.stderr)
        sys.exit(1)

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote analysis report to {out_path}")


if __name__ == "__main__":
    main()
