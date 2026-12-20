# Parshwa Bheruji Beatz: promo videos

Builds four vertical (1080x1920, 30 fps) promo videos from the raw event clips.

- `timelines.py`: shot lists, text cards and music for each video. Edit this to recut.
- `build.py`: renders them with ffmpeg and Pillow (rotation fix, 9:16 reframe, colour boost, animated text, music bed, optional voiceover with ducking).

```bash
python3 promo/build.py "/path/to/NAKODA DHAM PADAASALI" promo/output
python3 promo/build.py SRC promo/output --only main --vo main=voiceover.wav
```

Without `--vo` the output files end in `_no-vo.mp4`.

## Concept videos (5–7)

```bash
python3 promo/build_styled.py "<clips dir>" promo/output [--only cinematic,hype,info] [--plan]
```

| # | Key | Style | Voice (female, Hinglish) | Music |
|---|-----|-------|--------------------------|-------|
| 5 | cinematic | Saal Ki Pehli Shaam – slow dissolves, Ken Burns, slow-mo, warm film grade | vo/vo_cinematic_paaro_v2_fast.mp3 (names Vicky; v2 read at 1.04x) | music/cinematic_devotional.mp3 |
| 6 | hype | Ye Vibe Dekhi? – punch-in cuts, flashes, 3-2-1 countdown | vo/vo_hype_koyal.mp3 | live crowd audio from 004(1).mp4 |
| 7 | info | Kya Hai Khaas? – framed window layout, label pills, info panels | vo/vo_info_paaro.mp3 | music/info_groove.mp3 |
| 8 | newyear | Happy New Year Bhakti – same story as 5, upbeat celebration tone, festive grade, quick punch cuts | vo/vo_newyear_diljit.mp3 | music/newyear_festive.mp3 |

Shot plans: `timelines_styled.py` (5, 6, 8) and `timelines_info.py` (7). Info overlays are drawn by `info_cards.py`.
All on-screen text and voiceovers are Hinglish.

### Vicky D Parekh footage
Vicky D Parekh (black kurta with white checked pattern, glasses) is not in the Drive clips.
His shots come from the client's concert reel, copied into the clips folder as `VDP.mp4`
(upright 9:16, 720x1280; both renderers handle `VDP*` clips without rotation).
