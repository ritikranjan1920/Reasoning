---
name: cinematic-reel-director
description: Turns a shared Google Photos album link or a local folder of photos and videos into a cinematic, beat-synced vertical edit - Instagram Reel, YouTube Short, or Instagram Story sequence. Covers media download, quality filtering, visual curation, trend/song/B-roll research, storyline, color grade, captions, FFmpeg rendering, and visual QA. Use whenever the user shares a Google Photos link or media folder and wants a reel, short, story, montage, recap, travel or event edit, or slideshow-style video from their own footage, even if they do not say "reel". Not for generating footage from a text prompt.
compatibility: Requires Python 3.9+, ffmpeg/ffprobe (with libass and zscale), Pillow, numpy, requests; optional pillow-heif (iPhone HEIC photos), librosa, yt-dlp. Needs network access to Google Photos and web search for trend, song and B-roll discovery.
allowed-tools: Bash Read Write Glob Grep WebSearch WebFetch
---

# Cinematic Reel Director

Transform raw photos and videos from a Google Photos link (or local folder) into a cohesive, trend-aware, cinema-grade **Instagram Reel / YouTube Short (9:16)** and/or **Instagram Story sequence**.

This skill combines **cinema storytelling**, **cinematography**, **photography composition**, **trend/audio/B-roll research**, and **beat-synced FFmpeg editing** into one end-to-end director's workflow.

## Workspace Layout

Inputs to pick up from the request: the album URL or local folder, an optional vibe/theme, and the format (reel, story, or both; default reel).

Create one working folder per project, `./reel_project/<project_slug>/`. The commands below use `run` as the slug; substitute your own. Run them from the user's project directory, and keep `reel_project/` out of git, since it holds personal photos.
- `raw_media/` — downloaded Google Photos assets + `media_manifest.json` + `contact_sheet.jpg`
- `broll/` — downloaded complementary B-roll clips
- `audio/` — selected music track + `audio_analysis.json`
- `edl.json` — director's Edit Decision List (storyboard, trims, Ken Burns motion, color grade, captions)
- `output/` — final rendered `reel.mp4`, optional `stories/story_01.mp4...`, `captions.srt`, and `verify_strip.jpg`

---

## Stage 1: Ingest & Technical Triage (Google Photos)

1. Run the ingestion script on the user's shared Google Photos URL (or `--local-dir` if they provided local files):
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/fetch_google_photos.py" "<GOOGLE_PHOTOS_URL>" --out ./reel_project/run/raw_media
   ```
   - If the Google Photos link is private or blocked by login, ask the user to enable **"Anyone with the link"** sharing or export/drop the files into a local folder, then rerun with `--local-dir`.
2. Run automated technical quality scoring to filter out blurry, pocket-shot, severely under/overexposed, or corrupted files:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/analyze_beats_and_media.py" --media-dir ./reel_project/run/raw_media --out ./reel_project/run/raw_media/quality_report.json
   ```
   Scores are a first pass only: video is judged on one frame at 0.5s, and intentional night or silhouette shots get flagged. Look before discarding.
   - Heed any `WARNING` lines from either script (skipped HEIC files, failed downloads, album longer than `--max-items`) and tell the user what is missing.
3. **Visual Curation (Mandatory)**: Open `./reel_project/run/raw_media/contact_sheet.jpg` (using `Read`) and inspect every candidate visually. Do **not** rely solely on filenames or metadata.
   - Discard duplicates, awkward blinks, blurry frames, and visual clutter.
   - Tag the surviving **Hero Assets** by:
     - **Shot Scale**: `wide` (establishing), `medium` (action/subject), `closeup` (emotion/portrait), `insert` (texture/detail)
     - **Energy**: `calm`, `building`, `peak`, `intimate`
     - **Color/Light**: `golden_hour`, `daylight`, `blue_hour`, `night_neon`, `indoor_warm`
     - **Story Role**: `hook`, `world_build`, `turn`, `climax`, `resolve`

---

## Stage 2: Trend, Song & B-Roll Research

Read `references/trends-music-and-broll.md` before executing this stage.

1. **Trend Research**: Use `WebSearch` to check current Instagram Reels & YouTube Shorts pacing, visual hooks, and storytelling formats matching the footage's subject (travel, street photography, lifestyle, friends/event, nature, food, milestone).
2. **Song Discovery**: Search for 2–3 trending or mood-matched tracks that fit the footage's emotional arc and pacing:
   - Identify target **BPM**, **intro/build duration**, and **beat drop timestamp**.
   - Prefer clean, download-ready royalty-free / Creative Commons tracks (Pixabay Music, FreeSound, YouTube Audio Library) or fetch a reference audio track via `yt-dlp` when the user plans to swap to native Instagram audio upon upload.
   - Always note copyright/native-audio-swap guidance if using commercial music.
3. **Complementary B-Roll Discovery**: Identify **story gaps** in the user's Google Photos (e.g., missing establishing shot, missing transition breather, missing atmospheric texture like clouds, rain, city lights, or ocean waves).
   - Search Pexels, Pixabay, Coverr, or archival sources for 2–5 high-aesthetic vertical (or crop-friendly 4K) B-roll clips that **match the color temperature and grain** of the user's footage.
   - Save chosen B-roll clips into `./reel_project/run/broll/`. Keep user media as **75–85%+** of total screen time so the reel stays personal and authentic.

---

## Stage 3: Cinematic Storyline & Visual Direction

Read `references/cinema-storytelling-and-cinematography.md` before designing the cut.

Never assemble a flat chronological slideshow. Build a **cinema micro-story**:

1. **Choose the Narrative Structure** (match to footage + format):
   - **Reel / Short (18–45s sweet spot)**:
     - **0.0–2.0s — The Visual Hook**: Start *in medias res* with the highest-intrigue frame (motion, contrast, human emotion, or unexpected detail) paired with a crisp 3–7 word on-screen hook.
     - **2.0–10.0s — World-Building (Setup)**: Wide establishing shot -> atmospheric insert -> medium subject shot. Let the viewer feel the place/mood.
     - **10.0–22.0s — Rising Momentum / Montage**: Accelerate cut cadence as music builds. Alternate shot scales (wide -> close-up -> detail) and match motion direction. Use the **Kuleshov effect** so juxtaposed stills and clips imply emotion.
     - **Beat Drop — Climax Sequence**: Land the most visually stunning hero video or rapid 0.4–0.8s beat-synced photo burst right on the musical drop.
     - **Final 2.5–4.0s — Lingering Resolution**: Slow down. Hold a meaningful closing shot with a visual callback to the opening hook (enabling a seamless loop back to 0:00).
   - **Instagram Story Sequence (3–6 cards, 8–15s each)**:
     - Design each card as a mini-chapter with a clear visual focal point, breathing room for native IG stickers/text, and a cliffhanger or curiosity bridge into the next tap.

2. **Director's Pitch Gate (Unless User Asked for Full Auto)**:
   Present a concise plan before rendering:
   - **Storyline & Vibe** (1–2 sentences + chosen trend format)
   - **Song Choice** (title, vibe, BPM, drop timestamp)
   - **Selected Hero Shots + B-Roll** (ordered beat list)
   - **Color Grade & Typography Style**
   Wait for a quick go-ahead or adjustments if the user wants creative control; proceed directly to rendering if they asked to build it end-to-end immediately.

---

## Stage 4: Photography, Cinematography & Beat-Sync Prep

1. **Beat & Energy Analysis**: Run beat detection on the selected music track:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/analyze_beats_and_media.py" --audio ./reel_project/run/audio/track.mp3 --out ./reel_project/run/audio/audio_analysis.json
   ```
   Cut on entries in `beats`; `suggested_drops` lists the biggest energy jumps, strongest first. Beat times are relative to the whole track, so subtract `audio.start_sec` to get reel time. If `bpm` looks like half or double the felt tempo, use every beat or every other beat accordingly.
2. **Cinematography & Photography Rules** (apply when authoring `edl.json`):
   - **9:16 Safe-Zone Framing**: Keep faces, eyes, and key text inside the center safe zone (avoid top 220px, bottom 420px, right 150px on 1080×1920). Use `crop_anchor` (`center`, `top`, `left`, `right`, or a normalized `"x,y"` position such as `"0.3,0.5"`, where `0,0` is top-left and `1,1` bottom-right) per shot so heads or horizons are never awkwardly sliced.
   - **Still Photos -> Cinema**: Never leave a still photo static. Assign intentional, subtle **Ken Burns motion** (`zoom_in`, `zoom_out`, `pan_left`, `pan_right`) that follows the photo's leading lines or gaze direction. Keep still durations between `0.5s` (beat-drop burst) and `2.4s` (emotional hold).
   - **Color & Lighting Cohesion**: Sequence shots to avoid jarring temperature whiplash (e.g., daylight -> neon -> daylight) unless motivated by a match cut or beat drop. Apply one unified color grade preset (`warm_cinema`, `moody_teal`, `clean_editorial`, `vintage_film`, `natural`) across both user media and B-roll.
   - **Transition Discipline**: Default to **hard cuts on the beat** (80%+ of edits). Use `transition_out` with `fade`, `fadeblack`, `dissolve`, `wipeleft`, `smoothleft`, or `zoomin` (length `transition_sec`, default 0.25) sparingly, only at act boundaries or motivated motion matches. A transition begins on the cut point and does not change the total length, so beat timing holds.

---

## Stage 5: Build EDL & Render with FFmpeg

Consult `references/ffmpeg-editing-cookbook.md` if you need custom FFmpeg filtergraphs beyond `assemble_reel.py`.

1. Write `./reel_project/run/edl.json` following this schema:
   ```json
   {
     "project_name": "monsoon_in_jaipur",
     "resolution": [1080, 1920],
     "fps": 30,
     "color_grade": "warm_cinema",
     "film_grain": 6,
     "audio": {
       "path": "./reel_project/run/audio/track.mp3",
       "start_sec": 12.4,
       "fade_in_sec": 0.8,
       "fade_out_sec": 1.5,
       "music_volume": 0.92,
       "keep_clip_audio": true,
       "clip_audio_volume": 0.25
     },
     "captions": {
       "srt_path": "./reel_project/run/output/captions.srt",
       "style": "editorial_minimal"
     },
     "clips": [
       {
         "path": "./reel_project/run/raw_media/VID_001.mp4",
         "type": "video",
         "start": 1.2,
         "duration": 2.1,
         "speed": 1.0,
         "crop_anchor": "center",
         "transition_out": "cut",
         "role": "hook"
       },
       {
         "path": "./reel_project/run/raw_media/IMG_014.jpg",
         "type": "photo",
         "duration": 1.4,
         "ken_burns": "zoom_in",
         "crop_anchor": "top",
         "transition_out": "cut",
         "role": "world_build"
       }
     ]
   }
   ```
2. Author `./reel_project/run/output/captions.srt` with minimal, high-impact poetic or story-driven text (3–6 words per beat, timed to narrative turns, never cluttering the frame).
3. Render a **draft** first (half resolution, much faster), check it as in Stage 6, and fix the EDL until it is right:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/assemble_reel.py" --draft \
     --edl ./reel_project/run/edl.json \
     --output ./reel_project/run/output/draft.mp4
   ```
   The script lists every EDL mistake before rendering. `duration` is always time on the reel; with `speed` 0.5 a 2s shot reads 1s of source. Clips with changed speed lose their own audio.
4. Render the master Reel (and optional Story cards):
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/assemble_reel.py" \
     --edl ./reel_project/run/edl.json \
     --output ./reel_project/run/output/reel.mp4 \
     --stories-dir ./reel_project/run/output/stories \
     --story-duration 15
   ```

---

## Stage 6: Director's Visual QA & Delivery

1. **Inspect `verify_strip.jpg`** (generated automatically by `assemble_reel.py`: the middle frame of every clip, in order) using `Read`, for the draft and again for the final:
   - Check every frame for bad vertical crops (cut-off faces/subjects), caption collisions with Reels/Shorts UI safe zones, exposure/color mismatches between user clips and B-roll, or black frames.
   - If any defect appears, adjust `crop_anchor`, `start`, `duration`, or `color_grade` in `edl.json` and re-render.
2. **Deliver the Final Package**:
   - Paths to `reel.mp4` (and `stories/` if generated)
   - Brief Director's Notes (story arc, chosen song + exact audio sync point for native Instagram audio swap if applicable)
   - Ready-to-post **Hook / Caption**, **3–5 targeted hashtags**, and **cover frame timestamp** recommendation.
