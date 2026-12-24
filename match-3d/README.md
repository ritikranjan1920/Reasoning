# Burning Match 3D

A 10-second real-time 3D animation in plain WebGL 2. It uses no libraries, models or image files.

- `index.html`: open in a browser with WebGL 2. Click to replay.
- `burning-match-3d.mp4`: the rendered video, with sound.
- `geometry.js`: mesh generation. `shaders.js`: all GLSL. `main.js`: keyframes, simulation and frame order.

Keys **1–7** show the working buffers: final image, normals, depth, ambient occlusion, fire/smoke/light volumes, bloom, motion vectors.

## Where each technique is

| # | Technique | Where | What it does here |
|---|---|---|---|
| 1 | Procedural geometry | `geometry.js` | Matches, box, tray, table and lamps |
| 2 | Physically based rendering | `brdf` | Cook-Torrance GGX on every surface |
| 3 | Vertex shaders | `sceneVS`, `shadowVS`, `partVS`, `simVS` | Scene, shadow, particle drawing and physics |
| 4 | Fragment shaders | `sceneFS` and all passes | Materials and post-processing |
| 5 | Procedural fire | `flame` in `volFS` | Flame shape, colour and blue base |
| 6 | Volumetric ray marching | `volFS` | 44 steps for fire, 64 for smoke, 14 for light |
| 7 | 3D Perlin noise | `bakeFS` | Baked to a tiling 64³ texture |
| 8 | Simplex noise | `simplex` | Smoke warping and particle wind |
| 9 | FBM | `fbm`, `bakeFS` | Wood, char, haze and smoke detail |
| 10 | Domain warping | `flame`, `smokeD` | Noise displaced by noise |
| 11 | UV distortion | `wood`, sleeve material | Wandering grain, slightly uneven print |
| 12 | Procedural textures | `sceneFS` | Wood, card, label, striker, table |
| 13 | Burn mask | `sceneFS`, `mat<1.5` | Raw, toasted, glowing, charred, ash |
| 14 | Vertex displacement | `deform` | Stick shrinks, twists, curls; head blisters |
| 15 | GPU particle system | `simVS` | Transform feedback, state stays on the GPU |
| 16 | Particle instancing | `partVS` | One quad drawn per particle instance |
| 17 | Particle physics | `simVS` | Gravity, drag, buoyancy, table bounce |
| 18 | Particle turbulence | `curl` | Curl-noise wind |
| 19 | Particle lifetime | `partVS` | Size, colour and opacity over age |
| 20 | Smoke particles | `simVS`, kind 2 | Loose puffs around the main plume |
| 21 | Volumetric smoke | `smokeD` | Folding, twisting smoke sheet |
| 22 | Emissive materials | `em` in `sceneFS` | Burn line, char cracks, head embers |
| 23 | Additive blending | `renderFrame`, kind 0 | Sparks and embers |
| 24 | Alpha blending | `renderFrame`, kind 1 | Smoke, premultiplied |
| 25 | Dynamic point light | `sceneFS`, `stateAt` | Follows the flame; nearest point on its axis |
| 26 | Flicker | `s.flick` in `stateAt` | Layered noise, rougher as it dies |
| 27 | Heat haze | `dofFS` | Rising shimmer above the flame |
| 28 | Screen-space refraction | `dofFS` | Haze bends the rendered scene behind it |
| 29 | Volumetric lighting | `volFS` | Flame light scattered in shadowed air |
| 30 | Soft particles | `partFS` | Fade near surfaces using scene depth |
| 31 | Shadow mapping | `shadow` | 1536² depth map, 12-tap soft filter |
| 32 | Ambient occlusion | `aoFS`, `resolveFS` | Screen-space, depth-aware blur |
| 33 | Bloom | `downFS`, `upFS` | Up to seven-level blur pyramid |
| 34 | Tone mapping | `aces` | ACES fit |
| 35 | Depth of field | `dofFS` | Lamps become bokeh discs |
| 36 | Motion blur | `mblurFS` | Per-pixel velocity buffer |
| 37 | Temporal animation | `stateAt(t)` | The whole scene is driven by time |
| 38 | Keyframe animation | `KEYS`, `key` | Smooth curves for camera, flame, burn, exposure |
| 39 | Procedural animation | `stateAt` | Sway, flicker and handheld camera drift |
| 40 | Frame buffer post-processing | `renderFrame` | HDR chain, 4× multisampled geometry pass |

To change timing, edit `KEYS` at the top of `main.js`.
