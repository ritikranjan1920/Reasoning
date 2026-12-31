# Suspense Short kit: set up on your own computer

Everything needed to write, animate and render the Shorts. No keys, no video model and no downloaded 3D models are needed.

## 1. Install these once

| Program | Windows | Mac | Linux (Ubuntu) |
|---|---|---|---|
| Node.js 22 or newer | `winget install OpenJS.NodeJS.LTS` | `brew install node` | from nodejs.org |
| Python 3 | `winget install Python.Python.3.13` | `brew install python` | `sudo apt install python3` |
| numpy, pillow | `py -m pip install numpy pillow` | `brew install numpy pillow` | `sudo apt install python3-numpy python3-pil` |
| ffmpeg | `winget install Gyan.FFmpeg` | `brew install ffmpeg` | `sudo apt install ffmpeg` |

Install your graphics card's newest driver too. Then open a **new** terminal in this folder (on Windows use Command Prompt; PowerShell may block `npm`):

```bash
cd lift-short
npm install
npx playwright install chromium
```

## 2. Test the graphics card (under a minute)

```bash
npm run check
```

The first line should name your card, for example `drawing with: ANGLE (NVIDIA, NVIDIA GeForce RTX ...)`. The picture is in `lift-short/check`.

## 3. Make the film

```bash
node make-film.mjs edu --quick      # small, to look at it first
node make-film.mjs edu              # full quality, 1080 x 1920
```

The film is saved in `lift-short/out`. If it stops, run the same command again and it goes on. After changing one shot: `node make-film.mjs edu --redo=13`.

Speed: try `--workers=2`, `3` and `4` and keep the fastest. If the card's memory fills up, use fewer.

## 4. Use it with Claude Code

Open this folder in Claude Code. The two skills in `.claude/skills` load by themselves:

- **suspense-short-script**: "write a script about raat ko gas ki smell"
- **suspense-short-video**: "make the frames", "animate it", "shot 13 theek karo"

To have them in every project, copy both folders to `.claude/skills` in your home folder. New voices need your ElevenLabs connector in Claude, or record in ElevenLabs yourself and put the mp3 files in `voices`.

## GPU: if it says "the processor"

The film still renders, only slowly.

- **Laptop with two cards (Windows):** Settings > System > Display > Graphics, add the Chromium program, choose High performance. Its folder is `%LOCALAPPDATA%\ms-playwright`.
- **Remote desktop or WSL** often hides the card. Run it in a normal Windows terminal.
- **Linux:** check that `nvidia-smi` works and that Vulkan is installed (`sudo apt install libvulkan1`).
- `--gpu=on` stops with a message when no card is found, `--gpu=off` always uses the processor.

A card can draw very slightly different edges than the processor. Do not mix pictures from two computers in one film.

## What is where

- `lift-short/`: engine, shots, voices, sound, film maker (`README.md` explains each file)
- `stories/`: finished scripts, with the YouTube description for the lift story
- `promo/fonts/`: Poppins (SIL Open Font License)
- `.claude/skills/`: the two skills. The folder may be hidden; that is normal.

Before publishing: check that your ElevenLabs plan allows commercial use, and answer YouTube's "made for kids" question honestly.
