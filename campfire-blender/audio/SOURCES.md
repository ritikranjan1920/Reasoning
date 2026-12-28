# Sound sources

No music and no downloaded recordings. Every file in `assets/` was rendered by
[earshot](https://github.com/Leonxlnx/earshot) (MIT), whose realistic designs are modelled on public-domain recordings:

| File | earshot sound | Used for |
|---|---|---|
| `match_light_5`, `match_light_2` | `match/light` | scratch on the striker, match lighting |
| `fire_whoosh_5`, `fire_whoosh_2` | `fire/whoosh` | fireball, cut to the blaze |
| `fire_small_1` | `fire/small` | flame on the match |
| `fire_camp_1`, `fire_camp_2` | `fire/camp` | tinder, blaze, campfire, spark pops |
| `fire_large_1` | `fire/large` | low rumble only |
| `night_crickets_1`, `wind_trees_1`, `owl_2` | `night/crickets`, `wind/trees`, `owl/hoot` | the night |

`sounddesign.json` is mixed with the `real-sound` skill from the same repository (`mix.py`, checked with `qa.py`).
That skill asks for downloaded recordings; Openverse's anonymous daily search limit was used up when this was made,
so earshot renders stand in for them. Swap a file in `assets/`, keep its name, and mix again to use a real recording.

    python cues.py
    python -I <real-sound>/scripts/mix.py --root . --design audio/sounddesign.json --cues out/cues.json
    ffmpeg -i out/audio/soundtrack.wav audio/soundtrack.flac
