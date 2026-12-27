#!/usr/bin/env python3
"""
fetch_google_photos.py — Download photos & videos from a public shared Google Photos
album URL (photos.app.goo.gl/... or photos.google.com/share/...) or ingest a local
directory, probe metadata, and build a numbered visual contact sheet for curation.
"""

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import requests
except ImportError:
    requests = None

try:
    from PIL import Image, ImageDraw, ImageOps
except ImportError:
    Image = None

try:  # optional: lets Pillow open iPhone HEIC photos
    import pillow_heif

    pillow_heif.register_heif_opener()
except ImportError:
    pass


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".webm", ".mkv"}

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


def parse_google_photos_html(html: str) -> List[Dict[str, Any]]:
    """
    Extract lh3.googleusercontent.com media base URLs from a public Google Photos
    shared album HTML page. Detects video entries when Google Photos metadata flags
    video streams or duration fields near the asset URL.
    """
    # Match canonical Google Photos media URLs inside AF_initDataCallback payloads
    pattern = re.compile(
        r'"(https://lh3\.googleusercontent\.com/pw/[A-Za-z0-9_\-]+)"\s*,\s*(\d+)\s*,\s*(\d+)'
    )
    seen = set()
    items: List[Dict[str, Any]] = []
    for match in pattern.finditer(html):
        base_url, w_str, h_str = match.group(1), match.group(2), match.group(3)
        if base_url in seen:
            continue
        seen.add(base_url)
        # Inspect nearby window in payload to detect video marker
        window = html[match.end() : match.end() + 900]
        is_video = bool(
            re.search(r'"video/|video_url|"m37"|"m22"|"m18"|lh3\.googleusercontent\.com/pw/[^"]+=m\d+', window)
            or '"76647426"' in window
        )
        items.append(
            {
                "base_url": base_url,
                "width": int(w_str),
                "height": int(h_str),
                "is_video_hint": is_video,
            }
        )

    # Fallback broader match if /pw/ format changes
    if not items:
        fallback = re.compile(
            r'"(https://lh3\.googleusercontent\.com/[A-Za-z0-9_\-/]{30,})"'
        )
        for match in fallback.finditer(html):
            base_url = match.group(1).split("=")[0]
            if base_url in seen or "/a/" in base_url:
                continue
            seen.add(base_url)
            items.append(
                {
                    "base_url": base_url,
                    "width": 0,
                    "height": 0,
                    "is_video_hint": False,
                }
            )
    return items


def download_google_photos_album(url: str, out_dir: Path, max_items: int = 80) -> List[Path]:
    if requests is None:
        raise RuntimeError("Missing 'requests'. Install with: pip install requests")

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    resp = session.get(url, allow_redirects=True, timeout=30)
    resp.raise_for_status()

    if "accounts.google.com" in resp.url:
        raise RuntimeError(
            "Google Photos link requires login. Enable 'Anyone with the link' sharing "
            "or download the album locally and rerun with --local-dir."
        )

    items = parse_google_photos_html(resp.text)
    if not items:
        raise RuntimeError(
            "Could not extract media items from the shared link. Confirm the album is "
            "publicly shared or export the files and pass --local-dir."
        )

    downloaded: List[Path] = []
    for idx, item in enumerate(items[:max_items], start=1):
        base = item["base_url"]
        saved_path: Optional[Path] = None

        # Try video stream first if flagged as video
        if item["is_video_hint"]:
            for suffix in ("=dv", "=m37", "=m22", "=m18"):
                try:
                    r = session.get(base + suffix, stream=True, timeout=45)
                    ctype = r.headers.get("Content-Type", "")
                    if r.status_code == 200 and "video" in ctype:
                        saved_path = out_dir / f"VID_{idx:03d}.mp4"
                        with open(saved_path, "wb") as f:
                            for chunk in r.iter_content(chunk_size=131072):
                                if chunk:
                                    f.write(chunk)
                        break
                except Exception:
                    continue

        # Otherwise download high-resolution photo
        if saved_path is None:
            for suffix in ("=d", "=w2160-h2160"):
                try:
                    r = session.get(base + suffix, stream=True, timeout=30)
                    ctype = r.headers.get("Content-Type", "")
                    if r.status_code == 200 and ("image" in ctype or "octet-stream" in ctype):
                        ext = ".heic" if "hei" in ctype else ".png" if "png" in ctype else ".webp" if "webp" in ctype else ".jpg"
                        saved_path = out_dir / f"IMG_{idx:03d}{ext}"
                        with open(saved_path, "wb") as f:
                            for chunk in r.iter_content(chunk_size=65536):
                                if chunk:
                                    f.write(chunk)
                        break
                except Exception:
                    continue

        if saved_path and saved_path.exists() and saved_path.stat().st_size > 1024:
            downloaded.append(saved_path)
        else:
            print(f"WARNING: item {idx} could not be downloaded", file=sys.stderr)

    if len(items) > max_items:
        print(f"WARNING: album page lists {len(items)} items; only the first {max_items} were fetched "
              "(raise --max-items)", file=sys.stderr)
    return downloaded


def ingest_local_dir(local_dir: Path, out_dir: Path, max_items: int = 120) -> List[Path]:
    files = sorted(
        [
            p
            for p in local_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in (IMAGE_EXTS | VIDEO_EXTS)
        ]
    )[:max_items]
    copied: List[Path] = []
    for idx, src in enumerate(files, start=1):
        prefix = "VID" if src.suffix.lower() in VIDEO_EXTS else "IMG"
        dst = out_dir / f"{prefix}_{idx:03d}{src.suffix.lower()}"
        if src.resolve() != dst.resolve():
            shutil.copy2(src, dst)
        copied.append(dst)
    return copied


def convert_heic(files: List[Path]) -> List[Path]:
    """Convert HEIC to JPEG (the other scripts and FFmpeg can't rely on HEIC); report failures."""
    out: List[Path] = []
    for p in files:
        if p.suffix.lower() not in (".heic", ".heif"):
            out.append(p)
            continue
        try:
            jpg = p.with_suffix(".jpg")
            with Image.open(p) as im:
                im.convert("RGB").save(jpg, quality=95, exif=im.getexif())
            p.unlink()  # our own working copy; the original is untouched
            out.append(jpg)
        except Exception:
            print(f"WARNING: skipped {p.name}: HEIC needs 'pip install pillow-heif'", file=sys.stderr)
    return out


def normalize_timestamp(raw: str, offset: str = "") -> str:
    """EXIF ('2025:03:01 09:00:00' + '+05:30') and video (ISO UTC) times -> comparable ISO UTC."""
    try:
        dt = datetime(*(int(n) for n in re.findall(r"\d+", raw)[:6]))
        if offset.strip():
            tz = datetime.strptime(offset.strip(), "%z").tzinfo
            dt = dt.replace(tzinfo=tz).astimezone(timezone.utc)
        return dt.strftime("%Y-%m-%dT%H:%M:%S")
    except (ValueError, TypeError):
        return ""


def ffprobe_media(path: Path) -> Dict[str, Any]:
    cmd = [
        "ffprobe",
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=15)
        data = json.loads(out.decode("utf-8", errors="ignore"))
    except Exception:
        return {}

    vstream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    astream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    w = int(vstream.get("width") or 0)
    h = int(vstream.get("height") or 0)

    # Check rotation metadata
    rot = 0
    for sd in vstream.get("side_data_list", []):
        if "rotation" in sd:
            rot = abs(int(sd["rotation"]))
    if rot in (90, 270):
        w, h = h, w

    fps = 0.0
    r_fps = vstream.get("avg_frame_rate") or vstream.get("r_frame_rate") or "0/1"
    if "/" in r_fps:
        num, den = r_fps.split("/", 1)
        if float(den) > 0:
            fps = round(float(num) / float(den), 2)

    dur = float(data.get("format", {}).get("duration") or vstream.get("duration") or 0.0)
    creation = (
        data.get("format", {}).get("tags", {}).get("creation_time")
        or vstream.get("tags", {}).get("creation_time")
        or ""
    )
    return {
        "width": w,
        "height": h,
        "orientation": "portrait" if h >= w else "landscape",
        "duration_sec": round(dur, 2),
        "fps": fps,
        "has_audio": astream is not None,
        "captured_at": normalize_timestamp(creation),
    }


def probe_image(path: Path) -> Dict[str, Any]:
    meta: Dict[str, Any] = {
        "width": 0,
        "height": 0,
        "orientation": "unknown",
        "duration_sec": 0.0,
        "fps": 0.0,
        "has_audio": False,
        "captured_at": "",
    }
    if Image is None:
        return meta
    try:
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im)
            w, h = im.size
            meta["width"] = w
            meta["height"] = h
            meta["orientation"] = "portrait" if h >= w else "landscape"
            exif = im.getexif()
            sub = exif.get_ifd(0x8769)  # DateTimeOriginal lives in the Exif sub-IFD
            raw = sub.get(0x9003) or exif.get(0x0132) or ""
            meta["captured_at"] = normalize_timestamp(str(raw), str(sub.get(0x9011) or ""))
    except Exception:
        pass
    return meta


def extract_thumbnail(path: Path, is_video: bool, size: Tuple[int, int] = (240, 320)) -> Optional["Image.Image"]:
    if Image is None:
        return None
    if is_video:
        tmp = path.with_suffix(".thumb.jpg")
        try:
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss",
                    "0.5",
                    "-i",
                    str(path),
                    "-frames:v",
                    "1",
                    "-q:v",
                    "3",
                    str(tmp),
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=15,
            )
            if tmp.exists():
                with Image.open(tmp) as im:
                    thumb = ImageOps.fit(im.convert("RGB"), size)
                tmp.unlink(missing_ok=True)
                return thumb
        except Exception:
            tmp.unlink(missing_ok=True)
            return None
        return None
    else:
        try:
            with Image.open(path) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                return ImageOps.fit(im, size)
        except Exception:
            return None


def build_contact_sheet(manifest: List[Dict[str, Any]], out_path: Path, cols: int = 5) -> None:
    if Image is None or not manifest:
        return
    cell_w, cell_h, pad, label_h = 240, 320, 14, 34
    rows = math.ceil(len(manifest) / cols)
    sheet = Image.new("RGB", (cols * (cell_w + pad) + pad, rows * (cell_h + label_h + pad) + pad), (18, 18, 22))
    draw = ImageDraw.Draw(sheet)

    for idx, entry in enumerate(manifest):
        r, c = divmod(idx, cols)
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + label_h + pad)
        thumb = extract_thumbnail(Path(entry["path"]), entry["type"] == "video", (cell_w, cell_h))
        if thumb is not None:
            sheet.paste(thumb, (x, y))
        else:
            draw.rectangle([x, y, x + cell_w, y + cell_h], fill=(45, 45, 52))
        tag = f"#{idx + 1:02d} {entry['filename']}"
        if entry["type"] == "video":
            tag += f" ({entry['duration_sec']}s)"
        draw.text((x + 4, y + cell_h + 6), tag[:34], fill=(235, 235, 240))

    sheet.save(out_path, quality=88)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest Google Photos album or local folder for reel creation.")
    parser.add_argument("source", nargs="?", help="Public Google Photos share URL")
    parser.add_argument("--local-dir", type=str, help="Local directory of photos/videos (fallback or direct mode)")
    parser.add_argument("--out", type=str, required=True, help="Output directory for downloaded assets & manifest")
    parser.add_argument("--max-items", type=int, default=80, help="Maximum assets to download/ingest")
    args = parser.parse_args()

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.local_dir:
        files = ingest_local_dir(Path(args.local_dir).resolve(), out_dir, args.max_items)
    elif args.source:
        files = download_google_photos_album(args.source, out_dir, args.max_items)
    else:
        print("Error: Provide either a Google Photos share URL or --local-dir.", file=sys.stderr)
        sys.exit(1)

    files = convert_heic(files)
    manifest: List[Dict[str, Any]] = []
    for p in files:
        is_video = p.suffix.lower() in VIDEO_EXTS
        meta = ffprobe_media(p) if is_video else probe_image(p)
        manifest.append(
            {
                "filename": p.name,
                "path": str(p),
                "type": "video" if is_video else "photo",
                **meta,
            }
        )

    # Sort chronologically when timestamps exist, otherwise preserve filename order
    manifest.sort(key=lambda m: (m.get("captured_at") or "9999", m["filename"]))

    manifest_path = out_dir / "media_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    contact_sheet_path = out_dir / "contact_sheet.jpg"
    build_contact_sheet(manifest, contact_sheet_path)

    print(
        json.dumps(
            {
                "count": len(manifest),
                "photos": sum(1 for m in manifest if m["type"] == "photo"),
                "videos": sum(1 for m in manifest if m["type"] == "video"),
                "manifest": str(manifest_path),
                "contact_sheet": str(contact_sheet_path),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
