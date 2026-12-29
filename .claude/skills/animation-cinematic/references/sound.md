# Sound

Synthesising crackle from code sounds like water drops and plastic bricks. Use recordings, or earshot.

1. **Cues from the film.** List events with their frame from `film.py` (ignition, gust, touch, cuts, spark bursts).
2. **Sources, in this order**
   - Real recordings with a CC0 or CC BY licence. Openverse's API allows only about 10 anonymous searches a day: make each one count, stop at the limit. Freesound's robots.txt asks automated tools not to search it; use its API with the user's own key instead. Record author, link and licence for each file.
   - [earshot](https://github.com/Leonxlnx/earshot) (MIT): `pip install git+https://github.com/Leonxlnx/earshot`, then `earshot make "crackling campfire, 20 seconds" -o fire.wav`. Good designs: `match/light` (not `match/strike`), `fire/camp`, `fire/small`, `fire/whoosh`, `night/crickets`, `wind/trees`, `owl/hoot`. Use `fire/large` only below 350 Hz.
3. **Mix.** The `real-sound` skill in the earshot repository has `mix.py` and `qa.py` (they need `pyloudnorm`, `librosa`). Its pools must be named lists. For a simple film, ffmpeg's `adelay`, `volume` and `amix` are enough.
4. **Dynamics.** Quiet scenes want about -19 LUFS, not -14, and a true peak under -1.5 dB. Keep quiet beds quiet.
5. **Listen by model.** With earshot's `listen` extra (about 1.1 GB, needs huggingface.co and us.aws.cdn.hf.co; set `HF_HUB_DISABLE_XET=1`): `earshot rank "striking a match" a.wav b.wav` compares takes, `earshot realness film.wav` flags synthetic sound. Fewer layers usually score better.
6. Tell the user you cannot hear it, and which moment to check.

If a site is blocked, or a limit is reached, say so. Do not work around it.
