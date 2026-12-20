# Parshwa Bheruji Beatz: promo videos

Builds four vertical (1080x1920, 30 fps) promo videos from the raw event clips.

- `timelines.py`: shot lists, text cards and music for each video. Edit this to recut.
- `build.py`: renders them with ffmpeg and Pillow (rotation fix, 9:16 reframe, colour boost, animated text, music bed, optional voiceover with ducking).

```bash
python3 promo/build.py "/path/to/NAKODA DHAM PADAASALI" promo/output
python3 promo/build.py SRC promo/output --only main --vo main=voiceover.wav
```

Without `--vo` the output files end in `_no-vo.mp4`.
