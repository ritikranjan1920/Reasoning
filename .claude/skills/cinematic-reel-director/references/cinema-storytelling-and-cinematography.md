# Cinema Storytelling, Cinematography, Photography & Editing Craft Guide

Reference guide for `cinematic-reel-director`. Load this file during Stage 3 (Storyline) and Stage 4 (Visual Direction & Editing). `reel-playbook.md` takes priority on story structure, hooks and text; the arc below suits montage-led reels.

---

## 1. Storytelling Through Cinema (Short-Form 15–60s)

Great Reels and Stories are **miniature films**, not chronological slideshows. Even a casual trip, dinner, or weekend album has an emotional arc.

### The 5-Beat Micro-Cinema Arc
| Beat | Timing (30s Reel) | Narrative Purpose | Visual Execution |
| :--- | :--- | :--- | :--- |
| **1. Hook (In Medias Res)** | 0.0–2.0s | Earn the pause; create curiosity or immediate mood | Best kinetic motion shot, striking close-up, or bold contrast + 3–6 word text hook |
| **2. World-Building** | 2.0–8.0s | Ground the viewer in time, place, and sensory texture | Wide establishing shot -> tactile insert (coffee steam, train window, footsteps, light) |
| **3. Rising Momentum** | 8.0–17.0s | Build rhythm, stakes, or joy as music layers enter | Medium action shots, human moments, rhythmic cuts accelerating from ~1.8s down to ~0.9s |
| **4. Climax (Beat Drop)** | 17.0–25.0s | Emotional or visual payoff synchronized to the musical drop | Hero golden-hour shot, speed-ramped reveal, or rapid 0.4–0.7s beat-synced photo burst |
| **5. Lingering Resolve** | 25.0–30.0s | Leave a feeling; reward replays with a loop callback | Hold 2.5–3.5s on a calm, resonant shot (sunset silhouette, smile, horizon) that echoes Beat 1 |

### Core Cinema Principles
- **The Kuleshov Effect**: Meaning happens *between* two shots, not inside one. Cutting from a person looking off-frame -> a sweeping landscape creates longing/wonder; cutting from a quiet morning cup -> a chaotic neon street creates contrast.
- **Show, Don't Explain**: Let visual details carry the story. Avoid literal captions like *"Then we went to the beach."* Use a specific personal observation, like *"Simple café plan tha, bill dekh ke personality change ho gayi."*
- **Visual Motifs & Callbacks**: Pair an opening visual motif (e.g., stepping onto a plane, opening curtains, morning shadow) with a closing echo (landing lights, night window, sunset shadow) so the loop feels intentional.
- **Story Sequences (Instagram Stories)**: Treat 3–6 cards as chapters:
  - Card 1: Curiosity / mood setter (clean visual, minimal text)
  - Card 2–4: Escalating moments (mix a 6s clip with a tight 3-photo beat-sync card)
  - Final Card: Punchline, reflection, or interactive prompt space (leave lower third clean for polls/sliders).

---

## 2. Cinematography Principles

### Shot Scale Progression (Avoid Flat Sequencing)
Never stack four wide shots or four identical selfies back-to-back. Vary **shot scale** across consecutive cuts to create cinematic depth:
- **Extreme Wide / Wide (WS)**: Geography, scale, weather, architecture.
- **Medium Shot (MS)**: People interacting with the environment, movement, body language.
- **Close-Up (CU)**: Faces, expressions, eyes — where empathy lives.
- **Insert / Detail (ECU)**: Hands, food texture, reflections, shadows, wheels, water ripples — the secret weapon that makes phone footage feel like a movie.

### Motion Energy & Direction Continuity
- **Match Motion Vectors**: If Clip A pans left-to-right, cut to Clip B moving left-to-right (or a still with `pan_right`) to feel seamless. Reversing direction abruptly creates visual friction—use it only for intentional comedic or dramatic jolts.
- **Static vs. Dynamic Contrast**: Placing a calm, locked-off shot right before a high-motion beat drop amplifies the perceived energy of the drop.
- **Lighting & Color Temperature Continuity**: Group scenes into cohesive lighting blocks (warm indoor -> daylight -> golden hour -> blue hour/night). If you must bridge two different light temperatures, insert a neutral texture/B-roll cutaway (sky, shadows, silhouette) or a 0.3s `fadeblack` breath.

---

## 3. Photography Craft in Vertical Cinema (9:16)

### Ruthless Curation (The 10-to-1 Rule)
A 25-second reel only needs **12 to 22 hero assets**. From a 100-photo Google Photos album, cut 80% ruthlessly:
- Prefer **emotion and light** over technical perfection (a slightly grainy candid laugh beats a stiff, sharp posed photo).
- Eliminate redundant angles of the same scene unless you are deliberately building a **0.25s–0.4s stop-motion burst**.
- Check horizons (tilt feels amateur unless stylized) and highlights (avoid blown-out white skies when a better exposed frame exists).

### Composition & 9:16 Vertical Framing
Most Google Photos are 4:3, 3:2, or 16:9. When cropping to `1080x1920` (9:16):
- **Rule of Thirds & Eye-Line**: Place subjects' eyes near the upper-third line (`y ≈ 30–38%`), never dead-center with huge empty headroom.
- **Leading Lines**: Anchor the crop so roads, railings, shorelines, or architecture draw the eye toward the subject.
- **Safe-Zone Discipline**: Instagram Reels and YouTube Shorts cover the screen edges with UI chrome:
  - **Top 220px**: Camera/back icons and status bar.
  - **Bottom 420px**: Username, caption, audio ticker, progress bar.
  - **Right 150px (lower half)**: Like, comment, share, remix buttons.
  - Keep faces, primary focal points, and all burned-in text strictly inside `x: 70..910`, `y: 250..1450`.

### Bringing Still Photos to Life
- **Intentional Ken Burns**: Match pan/zoom to the image's geometry:
  - Landscapes / horizons -> slow `pan_right` or `pan_left` (3–6% drift)
  - Portraits / emotional focal points -> slow `zoom_in` (1.00x -> 1.07x)
  - Architecture / reveal moments -> slow `zoom_out` (1.08x -> 1.00x)
- **Rhythmic Photo Bursts**: On fast percussive beats, cut 4–6 related stills at `0.35s–0.55s` each with zero crossfade for an editorial film-contact-sheet energy.

---

## 4. Editing Craft & Rhythm

### Adapted Rule of Six (Priority Order for Every Cut)
1. **Emotion** — Does this cut deepen the feeling?
2. **Story** — Does it advance the moment or contrast?
3. **Rhythm** — Does it land cleanly on the musical pulse or breath?
4. **Eye-Trace** — Does the viewer's eye land naturally near the next shot's focal point?
5. **Spatial Continuity** — Do lighting, color, and motion direction feel coherent?
6. **Technical Polish** — Clean framing, grain consistency, smooth audio levels.

### Cutting Techniques That Elevate Amateur Footage
- **Cut on Action**: Trim the dead 0.5s before movement starts and the dead 0.5s after it stops. Enter a clip *during* motion (a door opening, a step, a head turn, a pour) and exit mid-motion.
- **Match Cuts**:
  - *Graphic Match*: Round sun -> round coffee cup -> round Ferris wheel.
  - *Color Match*: Deep blue ocean -> deep blue jacket -> blue-hour sky.
  - *Motion Match*: Walking out of frame right -> train entering from left.
- **J-Cuts & L-Cuts (Audio Bridges)**: Let ambient sound from the next clip (waves, laughter, city hum, espresso machine) bleed in `0.4–0.8s` *before* the visual cut (J-cut), or let the previous clip's sound trail slightly into the next shot (L-cut). This instantly makes edits feel theatrical.
- **Transition Restraint**:
  - **80–90% Hard Cuts** timed to downbeats or snare hits.
  - **10–20% Motivated Transitions** (`fadeblack` for time passage, `smoothleft`/`wipeleft` for whip-pan motion, `fade` for dreamy slow sequences). Never spam flashy transitions on every cut.
- **Color & Texture Unification**: Phone photos, phone videos, and stock B-roll come from different sensors. Applying one consistent subtle color grade + light film grain (`grain=5..8`) glues disparate sources into a single cinematic world.
