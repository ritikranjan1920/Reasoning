# FFmpeg Vertical Cinema & Editing Cookbook

Reference guide for `cinematic-reel-director`. Use when customizing beyond `scripts/assemble_reel.py` or debugging FFmpeg filtergraphs.

---

## 1. Instagram Reels & YouTube Shorts Technical Spec
- **Resolution**: `1080x1920` (9:16 vertical)
- **Frame Rate**: `30 fps` (cinematic/universal) or `60 fps` (high-motion)
- **Video Codec**: `libx264`, `-profile:v high`, `-level 4.2`, `-pix_fmt yuv420p`, `-crf 18` (visually lossless upload master), `-movflags +faststart`
- **Audio Codec**: `aac`, `48000 Hz`, stereo, `192k`, loudness normalized to `-14 LUFS` (`loudnorm=I=-14:TP=-1.5:LRA=11`)
- **UI Safe Zone (1080x1920)**:
  - Top margin: `220px`
  - Bottom margin: `420px`
  - Left margin: `60px`
  - Right margin: `150px`

---

## 2. Smart 9:16 Center/Anchor Crop (No Stretching)
Scale to cover `1080x1920`, then crop with an anchor (`center`, `top` for portraits, `left`/`right` for off-center subjects):
```bash
# Center crop
scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920

# Top-weighted crop (preserves faces/headroom)
scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)/2:min(ih-1920\,ih*0.12)
```

---

## 3. Anti-Jitter Ken Burns on Still Photos
`zoompan` jitters on low-res inputs unless you supersample first (e.g., scale to `2160` width before `zoompan`):
```bash
# Smooth 1.00x -> 1.08x zoom-in over 2.0s at 30fps (60 frames)
scale=2160:-1,zoompan=z='min(1.08,1+0.00133*on)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=60:s=1080x1920:fps=30
```

---

## 4. Filmic Color Grade Presets
Append to the video filterchain before encoding:
- **Warm Cinema (Golden / Travel)**:
  `eq=contrast=1.06:saturation=1.10:brightness=0.01,colorbalance=rs=0.03:gs=0.01:bs=-0.03:rh=0.04:gh=0.01:bh=-0.02,noise=alls=6:allf=t+u,vignette=PI/6`
- **Moody Teal & Orange (Night / Urban)**:
  `eq=contrast=1.10:saturation=1.06:brightness=-0.02,colorbalance=rs=-0.04:gs=0.01:bs=0.05:rh=0.05:gh=0.01:bh=-0.03,noise=alls=7:allf=t+u,vignette=PI/5`
- **Clean Editorial (Lifestyle / Minimal)**:
  `eq=contrast=1.04:saturation=0.95:brightness=0.02,colorbalance=rs=0.01:gs=0.01:bs=0.01,noise=alls=3:allf=t+u`
- **Vintage 35mm Film (Nostalgic / Photo Dump)**:
  `curves=r='0/0.04 0.5/0.52 1/0.96':g='0/0.03 0.5/0.50 1/0.95':b='0/0.06 0.5/0.47 1/0.90',eq=saturation=0.92,noise=alls=10:allf=t+u,vignette=PI/4.5`

---

## 5. Speed Ramping (Smooth Slow-Mo or Fast-Forward)
```bash
# 0.5x dramatic slow-motion (best on 60fps source clips)
setpts=2.0*PTS

# 1.6x energetic speed-up
setpts=0.625*PTS
```
When changing video speed, either mute the clip audio or apply matching `atempo` (`atempo=0.5` or `atempo=1.6`).

---

## 6. Beat-Synced `xfade` Transition
For a `0.25s` smooth transition between two normalized clips (`30fps`, same `1080x1920` size, `clip1` length `2.4s`):
```bash
[0:v][1:v]xfade=transition=fadeblack:duration=0.25:offset=2.15[vout]
```
Recommended transitions: `fade`, `fadeblack`, `smoothleft`, `smoothright`, `wipeleft`, `zoomin`.

---

## 7. Safe-Zone Editorial Captions (ASS / SRT)
Keep subtitles in the lower-middle safe zone (`MarginV=460` on a `1920` height canvas, or `MarginV=75` on default `288` PlayResY):
```bash
subtitles='captions.srt':force_style='FontName=Helvetica Neue,FontSize=15,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,BorderStyle=1,Outline=1.5,Shadow=1,Alignment=2,MarginV=68'
```
For high-impact bold Reels captions (centered upper-lower third):
```bash
subtitles='captions.srt':force_style='FontName=Arial Black,FontSize=17,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2.5,Shadow=0,Alignment=2,MarginV=80'
```

---

## 8. Audio Mixing, Ducking & Loudness Normalization
Mix music track (trimmed to `start_sec`) with optional subtle original clip ambience:
```bash
ffmpeg -i video_with_ambience.mp4 -ss 12.4 -i track.mp3 \
  -filter_complex "[0:a]volume=0.25[amb];[1:a]afade=t=in:st=0:d=0.8,afade=t=out:st=26.5:d=1.5,volume=0.92[mus];[amb][mus]amix=inputs=2:duration=shortest:dropout_transition=2,loudnorm=I=-14:TP=-1.5:LRA=11[aout]" \
  -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 192k -shortest final_reel.mp4
```
