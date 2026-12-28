# Animation Rendering Audit

## Project

| Field | Value |
|---|---|
| Subject | A match is struck, lights a tinder nest, and becomes a campfire in a forest camp |
| Visual style | Photoreal, night, warm fire against cool moonlight |
| Classification | 3D: path-traced sets and simulated volumes seen through a camera |
| Rendering technology | Blender 5.3 Cycles, own fluid solver and compositor in Python |
| Duration, size, frame rate | 19.8 s, 1920×1080 (2.39:1 letterbox), 24 fps |
| Target hardware and frame budget | Offline, 4 CPU cores |
| Last updated | 2026-12-26 |

## Animation stages

| Time | Stage | What must read clearly |
|---|---|---|
| 0–5.5 s | Strike | Scrape, sparks, flare, steady flame |
| 5.5–9.8 s | Tinder | Touch, spreading glow, first flames |
| 9.8–12.8 s | Blaze | Flames wrapping logs |
| 12.8–19.8 s | Reveal | Camp lit by the fire, stars, fade |

## Techniques

| Technique | Dimension | Priority | Status | Implementation | Evidence |
|---|---|---|---|---|---|
| Fluid simulation of fire | 3D | Essential | Tested | `firesim.py` run | All shots |
| Volumetric fire with depth occlusion | 3D | Essential | Tested | `comp.py` march | Logs in front of flames, C and D |
| Path-traced materials and geometry | 3D | Essential | Tested | `scene.py` | Full-size stills |
| Burn mask and char | 3D | Essential | Tested | `scene.py` match_objects, `comp.py` frame (B) | B frames 40–103, A 57–130 |
| Flickering light, moving shadows | 3D | Essential | Tested | one plate per light, `layout.py` flick | Consecutive D frames |
| Emissive embers | 3D | Essential | Tested | ember plates | C and D |
| Tone mapping and grade | Cross-dimensional | Essential | Tested | `comp.py` grade | All stills |
| Sparks | 3D | Recommended | Tested | `comp.py` Sparks | A 26, D 60 |
| Depth of field | 3D | Recommended | Tested | Cycles camera | A, B |
| Motion blur | 3D | Recommended | Tested | Cycles in A up to frame 75; spark streaks | A 26 |
| Parallax camera moves | Cross-dimensional | Recommended | Tested | `comp.py` warpmap, smoothed disparity | C 5/65, D 0/120 |
| Mist, stars, fire halo | 3D | Recommended | Tested | `comp.py` frame (D) | D stills |
| Bloom | Cross-dimensional | Recommended | Implemented | `comp.py` bloom | No on/off comparison |
| Heat haze | Cross-dimensional | Optional | Implemented | `comp.py` haze | No on/off comparison |

## Intentionally excluded

| Technique | Reason |
|---|---|
| Ray-marched light scattering in air | Halo and mist give the look at a fraction of the cost |
| Hand holding the match | A weak hand would break realism; framing keeps it out of shot |

## Visual validation log

| Round | Inspected | Worst flaw found | Change made | Result |
|---|---|---|---|---|
| 1 | Set tests | Fire pit too narrow, wide shot too far | New layout | Fixed |
| 2 | Tinder fire | Wall of flame, then mushroom plumes | Separate jets, standing updraft | Fixed |
| 3 | D 75 | Camp too dark, sparks too thick | Distance-based lift, finer sparks | Fixed |
| 4 | C 5, 50 | Tearing around logs | Smoothed disparity, smaller move | Fixed |
| 5 | B 40–103 | Glow on twigs and match | Tighter burn mask | Fixed |
| 6 | A 31–108 | Flare and flame looked drawn | Fluid simulation | Fixed |
| 7 | B 0–39, all frames by frame difference | None serious | – | No pops at the join |

Audio: not heard by a person here. Checked with earshot's listening model and real-sound's QA: 9 of 9 cues in sync, -19 LUFS, -2.0 dBFS peak, 0.97 likelihood of being real sound.

## Performance

| Measure | Value | How and where measured |
|---|---|---|
| Cycles plate | 1.5–5 min | 4 cores, often shared |
| Match frames | 13–28 s | same |
| Composite | 2–4 s per frame | same |

## Final summary

- **Selected and implemented:** 14 techniques; 12 confirmed in rendered output, 2 not isolated.
- **Incomplete:** none.
- **Visual quality issues:** the small flame in shot B is a drawn shape, not simulated; shot A is rendered at 60–67% size and enlarged; from frame 76 its set is rendered every third frame and blended; the campfire is established by a cut, not shown growing from the tinder.
- **Physically adjusted:** firelight is lifted with distance so the camp reads.
- **Recommended improvements:** simulate the match flame in shot B, add a short shot of kindling catching.
