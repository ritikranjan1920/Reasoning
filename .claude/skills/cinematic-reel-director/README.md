# Cinematic Reel Director — Claude Code Skill

A Claude Code skill that turns a shared **Google Photos album link** (or local folder of photos & videos) into cinema-grade, trend-aware **Instagram Reels**, **YouTube Shorts**, and **Instagram Stories**.

## What It Does
1. **Ingests & Triages Google Photos**: Downloads shared album photos and videos, extracts EXIF/ffprobe metadata, scores technical quality (sharpness, exposure, contrast), and builds a visual contact sheet for curation.
2. **Researches Trends, Music & B-Roll**: Uses Claude Code's web tools to find live Reels/Shorts formats, mood-matched songs, and complementary royalty-free B-roll.
3. **Directs a Cinema Micro-Story**: Applies cinema storytelling (5-beat arc, Kuleshov effect, visual hooks), cinematography (shot scale progression, motion continuity), and photography (9:16 safe-zone framing, directional Ken Burns).
4. **Edits & Renders via FFmpeg**: Detects audio BPM/beats/drops, builds a beat-synced `edl.json`, applies unified filmic color grading + grain + captions + `-14 LUFS` loudness normalization, renders `reel.mp4` (and optional 15s Story cards), and runs visual QA on a verification strip.

## Installation in Claude Code

### Personal (available in all projects)
```bash
mkdir -p ~/.claude/skills
unzip cinematic-reel-director-claude-skill.zip -d ~/.claude/skills/
```
Verify the main file sits at `~/.claude/skills/cinematic-reel-director/SKILL.md`.

### Project-Local (checked into one repo)
```bash
mkdir -p .claude/skills
unzip cinematic-reel-director-claude-skill.zip -d .claude/skills/
```

## Dependencies
- **Required**: `python3` (3.9+), `ffmpeg` & `ffprobe`, Python packages: `pip install requests pillow numpy`
- **Optional (Recommended)**: `yt-dlp` (reference audio / archival clips), `pillow-heif` (iPhone HEIC photos), `librosa` (advanced beat tracking)

## Your Playbook
`references/reel-playbook.md` holds the creative rules (reel types, hooks, voice, CTAs, captions) and takes priority over the other references. Edit it to change how reels are written.

## Usage Examples in Claude Code
```text
/cinematic-reel-director write a Hinglish POV script about family marriage questions at a Jaipur wedding
```
```text
/cinematic-reel-director https://photos.app.goo.gl/yourAlbumLink moody travelogue reel
```
```text
/cinematic-reel-director https://photos.app.goo.gl/yourAlbumLink upbeat weekend with friends, make both a 25s reel and 4 Instagram stories
```
```text
/cinematic-reel-director ./my_trip_photos quiet luxury aesthetic, find a trending indie track and fill missing establishing shots with B-roll
```
