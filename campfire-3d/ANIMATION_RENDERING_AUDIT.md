# Animation Rendering Audit

## Project

| Field | Value |
|---|---|
| Subject | A lit match falls into a prepared campfire and sets it alight; the camera pulls back to reveal the camp |
| Visual style | Realistic, night, warm firelight against blue moonlight |
| Classification | 3D: geometry and volumes seen through a moving camera |
| Rendering technology | Raw WebGL 2, no libraries, all assets procedural (same engine as `match-3d`) |
| Duration, size, frame rate | 13 s, 1920×1080, 30 fps with motion blur |
| Target hardware and frame budget | Video rendered offline; live page adapts its resolution |
| Last updated | 2026-12-26 |

## Animation stages

| Time | Stage | What must read clearly |
|---|---|---|
| 0–2.4 s | Slow-motion fall | A burning match, tumbling, camera riding down with it |
| 2.4–4.4 s | Landing and catch | Small bounce, sparks, straw glowing outward from the match head |
| 4.4–8 s | Fire builds | Tongues catch one after another, logs char, camera pulls back |
| 8–13 s | Full campfire | Tent, pines, stars and seats lit by the fire; spark burst at 8.6 s; fade out |

## Techniques

| Technique | Dimension | Priority | Status | Implementation | Evidence |
|---|---|---|---|---|---|
| Procedural geometry | 3D | Essential | Tested | `geometry.js` buildScene | Stills at every beat |
| Volumetric ray-marched fire, 7 tongues plus match | 3D | Essential | Tested | `shaders.js` volFS, `main.js` TONGUES | 4.9, 6.2, 7.6, 11.5 s |
| Spreading burn mask, char and collapse | 3D | Essential | Tested | scene and deform chunks, `spread`/`logs` keys | 2.65–5.0 s strip |
| Flickering fire light with shadow map | 3D | Essential | Tested | `stateAt`, shadow pass, sceneFS | Tent and stones, 7–12 s |
| Emissive coals | 3D | Essential | Tested | sceneFS | 6.2 and 11.5 s |
| PBR materials with procedural relief | 3D | Essential | Tested | sceneFS `height`, `bump` | Full-size crops, 2.75 and 3.4 s |
| Rigid-body match motion | 3D | Essential | Tested | `main.js` matchPose | Consecutive frames 66–89 |
| Keyframed camera | Cross-dimensional | Essential | Tested | `main.js` KEYS | Low-res pass of all 390 frames |
| HDR and tone mapping | Cross-dimensional | Essential | Tested | finalFS | All stills |
| GPU sparks and embers | 3D | Recommended | Tested | simVS, partVS | 2.75, 4.2, 7 s |
| Lit smoke with soft particles | 3D | Recommended | Tested | simVS, partFS | 4.8, 12 s |
| Depth of field | 3D | Recommended | Tested | dofFS | 1.3 s |
| Motion blur | 3D | Recommended | Tested | mblurFS | Log tops passing at 1.4 s |
| Ambient occlusion | 3D | Recommended | Implemented | aoFS | Buffer not viewed in this project |
| Bloom | Cross-dimensional | Recommended | Implemented | downFS, upFS | No on/off comparison made |
| Heat haze | Cross-dimensional | Recommended | Implemented | dofFS | No on/off comparison made |
| Wind on grass and trees | 3D | Optional | Implemented | deform chunk | Not isolated in a comparison |

## Intentionally excluded

| Technique | Reason |
|---|---|
| Fluid simulation | Noise-driven fire reads the same at this scale for far less cost |
| Ray-marched smoke | A wide, thin column suits lit particles |
| Image-based lighting | The fire is the main light |

## Visual validation log

| Round | Times inspected | Worst flaw found | Change made | Result |
|---|---|---|---|---|
| 1 | 10 stills | Blocky relief from screen-space differencing; trees and sky lost | Height function sampled per pixel; brighter night sky, smaller trees | Fixed |
| 2 | 10 stills | Fire bases purple; match unburnt inside the fire | Blue zone limited to the match; match now chars and sinks | Fixed |
| 3 | 4 full-size stills | Fire body a flat yellow cone | Rising fibre structure with dark gaps | Fixed |
| 4 | 4 stills, all 390 frames at low resolution | First tinder flame floated beside the match head | Flame and burn front anchored at the head | Fixed |

Final video: 390 frames at 1920×1080, no frame-difference spikes, including where the three render parts join (frames 130 and 260); 6 frames inspected.

Not verifiable in this environment: real GPU speed, how the audio sounds.

## Performance

| Measure | Value | How and where measured |
|---|---|---|
| Frame time | 5–10 s at 1920×1080 | Software renderer, offline; says nothing about a real GPU |
| Particles | 860 | `main.js` constants |
| Quality profiles | Adaptive resolution in live playback | Not tested on a GPU |

## Final summary

- **Selected and implemented:** 17 techniques, all running; 13 confirmed by looking at rendered output, 4 not isolated.
- **Incomplete:** none.
- **Visual quality issues:** bark is somewhat stylised in the closest shots; smoke puffs are soft and simple.
- **Performance issues:** live speed on real hardware unknown.
- **Recommended improvements:** finer bark cracks, a closing camera move into the coals.
