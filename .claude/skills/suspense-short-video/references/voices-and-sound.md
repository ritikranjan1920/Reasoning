# Voices and sound

## Voices (ElevenLabs, approved by the user for this series)
Model `eleven_v4`. The voice IDs, so the cast sounds the same in every episode:

| Who | voice_id |
|---|---|
| Neha | `chukYvUyqh3PKCrehYWY` |
| Golu | `BFNscmhmWcKCrLj7X2Qw` |
| Dadi | `wSMP2ehaozb5I36yi8vg` |
| Khanna Uncle | `BvX59mLs4GpuKSyN8qUJ` |
| Mechanic | `VyOoqdI3mQKU0Vp6J6PT` |
| Bhaiya (flat 401) | `MWmDy2GOQ4R0aRmLf6xN` |

- Write the lines in **Devanagari**, with a feeling in front in English: `[scared]`, `[warmly]`, `[whispers]`, `[calm]`, `[urgent]`. Captions stay in Hinglish.
- Put all lines of one person in **one** recording, with an empty line between them: one voice, one mood, fewer credits. The lift story was about 1,000 characters, 1,021 credits.
- Recording costs credits: say the price and wait for a yes. Never record again because a script word changed without asking.
- Save the files as `voices/<who>.mp3`. Is the plan allowed for commercial use? The user should check it before publishing.

## Word times
`voices/words.json` holds, for every file, `word start end|word start end|...` in seconds of that file. ElevenLabs gives these times with the recording. Without them, a local Whisper with word timestamps works, but check the first and last word of every line by looking at the loudness. Words must be in Devanagari: the lips are read from the letters.

## The mix
Copy `mix_edu.py` to `mix_<name>.py`. The list `L` is the whole film in order: who, file, from, to, shot, pause before, louder or softer in dB, effect (`phone`, `above` for the shaft, `close` for a near voice). `LEAD` gives a shot more seconds of picture before its first word, for action without speech. Running it writes the sound and `voices/timing.json`.

- Sounds are made with numpy: `thump` (deep hit), `hit` (noise), `clang` (metal), `ring` (phone), pad, drone, heartbeat.
- **Keep them soft.** Every sound fades in over 7 ms, the top is cut at about 3.4 kHz, metal is tuned below about 600 Hz except the lift bell. A sound that is felt as sharp has a sudden start above 2.5 kHz: lower the last number of `hit(...)` before lowering its volume.
- The warm pad plays while the helper helps and is taken away at the reveal. That silence is the scare, so do not fill it.
- Music and effects step back while somebody speaks. Final loudness is -14 LUFS, set when the film is joined.
