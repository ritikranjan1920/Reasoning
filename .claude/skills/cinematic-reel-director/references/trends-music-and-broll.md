# Trend, Music & B-Roll Discovery Playbook

Reference guide for `cinematic-reel-director`. Load this file during Stage 2 (Trend, Song & B-Roll Research).

---

## 1. Researching Live Reels & Shorts Trends

Use `WebSearch` with the current year/month to identify what editing formats and visual hooks are resonating right now for the user's specific niche (travel, lifestyle, aesthetic vlog, friends, food, street photography, events).

### Effective Search Queries
- `"trending Instagram Reels formats" <current year> <niche>`
- `"trending Reels audio" <current month> <current year> aesthetic OR cinematic OR travel`
- `"viral YouTube Shorts editing style" <niche> <current year>`

### Evergreen High-Performing Short-Form Formats
Match one of these proven architectures to the user's footage:
1. **The Cinematic Photo-Dump (Beat-Drop Burst)**: Slow, moody 2–3s video hook -> beat drop triggers crisp `0.4–0.6s` hard-cut photo montage -> calm 2.5s video outro. Best for mixed albums with lots of great stills + a few strong clips.
2. **Mini-Movie Travelogue / "POV" Aesthetic**: Soft acoustic/indie or ambient synth track, 1.5–2.5s lyrical cuts, ambient foley preserved at 20–30% volume, tiny editorial serif captions in the lower-middle safe zone.
3. **Match-Cut Kinetic Montage**: High-BPM track (115–130 BPM), 0.6–1.2s cuts anchored on graphic or motion matches, speed ramps into hero moments. Best for energetic city trips, concerts, sports, or friend groups.
4. **3-Act Micro-Story ("Wait for it" / Before-After)**: Text hook sets up tension or contrast -> quick montage of the journey -> dramatic reveal on the musical climax.
5. **Story-First Multi-Card Narrative (Instagram Stories)**: 4–6 sequential 10–15s cards, each with a cohesive film border or editorial timestamp and a cliffhanger visual lead into the next tap.

---

## 2. Music & Trending Audio Selection

### Matching Music to Footage
| Footage Mood | Ideal Tempo (BPM) | Musical Texture | Best Cut Rhythm |
| :--- | :--- | :--- | :--- |
| Golden hour / romantic / reflective | 75–98 BPM | Indie acoustic, warm piano, lo-fi cinematic | 1.6–2.8s holds, occasional soft fades |
| Travel adventure / upbeat friends | 105–122 BPM | Afro-house, indie pop, funk, upbeat electronic | 0.8–1.5s cuts, 0.4–0.6s burst on drop |
| Urban night / street / fashion | 120–138 BPM | UK garage, synthwave, dark house, phonk-lite | 0.4–1.0s sharp cuts, speed ramps |
| Nature / quiet luxury / architecture | 65–85 BPM | Ambient cello/strings, minimal electronic | 2.0–3.5s holds, J-cut ambient sound |

### Sourcing Audio Cleanly
1. **Royalty-Free / Direct Download (Best for YouTube Shorts & Cross-Posting)**:
   - Search Pixabay Music (`pixabay.com/music/`), FreeSound, Uppbeat (free tier), or YouTube Audio Library for tracks matching the target mood and BPM.
   - Verify license terms and note attribution if required.
2. **Trending Commercial Audio Workflow (Best for Instagram Reels Reach)**:
   - Identify a currently trending Instagram Reels song via `WebSearch`.
   - Note the exact **timestamp of the trending 15–30s snippet** (e.g., `0:42` build -> `0:48` drop).
   - If using `yt-dlp` locally to pull a reference audio file solely for beat-syncing during editing:
     ```bash
     yt-dlp -x --audio-format mp3 --audio-quality 0 -o "./reel_project/run/audio/track.%(ext)s" "<URL>"
     ```
   - **Important Delivery Note**: Always tell the user whether the embedded track is royalty-free or a commercial reference track that should be muted/swapped with Instagram's native audio picker at upload time (giving them the exact `start_sec` sync point!).

---

## 3. Sourcing & Integrating Complementary B-Roll

B-roll should **elevate**, never hijack, the user's personal Google Photos. Keep external B-roll to **10–25% of total runtime** (typically 2–4 short clips of 0.8–1.8s each).

### When to Add B-Roll
- **Opening Establishing Shot**: User's album starts mid-activity with no wide scene-setter (e.g., add a 1.5s vertical aerial or golden-hour street establishing clip).
- **Sensory / Atmospheric Cutaways**: Sunlight through leaves, rain on glass, clouds passing, ocean ripples, coffee pouring, city lights bokeh — creates cinematic breathing room.
- **Transition Bridges**: Motion-blur light leaks, film-burn flashes, or passing-train/car foreground wipes to bridge two unrelated locations or times of day.

### Where to Find High-Quality Free Vertical B-Roll
Search via `WebSearch` / `WebFetch` (or API if the user has keys in env):
- **Pexels Videos** (`pexels.com/videos/` — filter by vertical/portrait orientation)
- **Pixabay Videos** (`pixabay.com/videos/`)
- **Coverr** (`coverr.co`)
- **Mixkit** (`mixkit.co/free-stock-video/`)

### Visual Matching Checklist for B-Roll
Before adding a B-roll clip to `edl.json`, verify:
1. **Lighting & Time of Day Match**: Don't splice bright midday stock footage into a moody dusk album.
2. **Color Palette Harmony**: Match dominant hues (warm amber, muted greens, cool blues).
3. **Texture Parity**: Apply the same `color_grade` and `film_grain` preset in `assemble_reel.py` so crisp 4K stock clips blend seamlessly with smartphone photos and videos.
