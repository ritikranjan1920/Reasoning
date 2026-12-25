# Technique Selection Guide

Turn a request into a short, justified technique list. Technique details live in the catalogues.

## Classes

| Class | Test | Audit priority |
|---|---|---|
| ESSENTIAL | Without it, the subject or effect does not read as intended | Essential |
| RECOMMENDED | A viewer would notice the quality difference | Recommended |
| OPTIONAL | Depends on artistic direction or spare budget | Optional |
| NOT APPLICABLE | Invisible, off-style, unsupported, or costs more than it gives | Not applicable |

Give a brief reason for every Essential, and for every exclusion a reader might question. Irrelevant catalogue entries need no row.

## Selection procedure

1. **List what must be seen**, beat by beat ("wood chars behind a moving edge"), not technique names.
2. **Map each to the cheapest technique that achieves it** in this renderer.
3. **Walk these layers and fill the gaps:**

| Layer | Question |
|---|---|
| Form | Does the silhouette read? Enough geometry or drawing detail at closest view? |
| Surface | Do materials respond to light, vary, and change if the story needs it? |
| Light | What is the key light? Do emitters actually light their surroundings? |
| Grounding | Contact shadow or AO where things touch? |
| Primary motion | Clear timing, arcs, anticipation? |
| Secondary motion | What drags, settles, flickers or drifts afterwards? |
| Atmosphere | Does the air matter: haze, dust, smoke, fog? |
| Camera | Is framing motivated? Does focus guide the eye? |
| Finish | Colour management, tone mapping, anti-aliasing, restrained bloom |

4. **Check dependencies** (table below) and capabilities. No float render targets means no true HDR bloom: fake the glow.
5. **Check the budget.** Volumetrics, transparency overdraw and full-resolution post are the usual limits.
6. **Remove anything** that duplicates another technique or that you could not point to in a frame.
7. **Consider techniques outside the catalogue** and look up current practice when the subject is specialised.

## Dependencies and conflicts

| Technique | Needs | Watch for |
|---|---|---|
| Bloom | HDR colour, applied before tone mapping | Washes out contrast if the threshold is too low |
| Tone Mapping | Linear HDR input | Apply once; many engines already do it |
| Soft Particles | Scene depth readable in the particle pass | Cannot sample the depth buffer being written |
| Screen-Space Refraction, Heat Haze | Opaque scene copied to a texture | Bends nothing if the background is empty |
| Depth of Field | Linear depth | Transparent objects write no depth |
| Motion Blur | Velocity buffer or accumulation | Skinned or displaced vertices need previous positions |
| Ambient Occlusion | Depth, normals | Darken indirect light only, never emission |
| Volumetric Lighting | Shadow map for visible shafts | Noise and banding at low step counts |
| Displacement | Dense mesh, recomputed normals | Shadow pass must displace identically |
| Image-Based Lighting | Prefiltered HDR environment | Must agree with the direct lights |
| Temporal effects | Motion vectors, jitter, history rejection | Ghosting behind fast motion |
| Additive vs alpha | Additive for light, alpha for matter | Additive smoke glows; additive on white vanishes |

## By target

| Target | Lean towards | Avoid |
|---|---|---|
| UI, CSS, SVG | Transforms, opacity, easing, paths, masks | Animating layout; big animated filters |
| Canvas 2D | Sprites, cached offscreen canvases, `lighter` compositing | Per-pixel JS each frame at full size |
| PixiJS, Phaser | Batched sprites, atlases, filters on small areas | One filter per sprite |
| WebGL 2 | Fragment effects, instancing, transform feedback | Unbounded ray-march loops |
| WebGPU | Compute particles and fluids, storage buffers | Shipping without a fallback |
| Mobile | Baked light, flipbooks, half-resolution effects | Overdraw, many full-screen passes |
| Offline video | High step counts, supersampling, true motion blur | Cutting quality for real-time limits |

## Worked examples

Starting points, not recipes. Adjust to the shot, style and budget.

### 2D Fire
- **Essential:** Procedural Fire Shader *or* Sprite Sheet / Flipbook Animation (procedural for variation, flipbook for art control or weak GPUs); Procedural Noise with Fractal Brownian Motion and upward-scrolling UV Distortion; hot-to-cool colour ramp with Additive Blending.
- **Recommended:** 2D Particle Systems for sparks and embers; Glow and Bloom; Domain Warping for tongues of flame; light flickering on surroundings.
- **Optional:** Smoke particles; Heat Haze Distortion, only with a detailed background; palette quantization for pixel art.
- **Not applicable:** PBR, shadow maps, volumetric ray marching: there is no scene depth.

### 3D Burning Matchstick
- **Essential:** Procedural Geometry (or a model) with enough segments to bend; PBR Materials; Burn Mask Shader driving raw, scorched, glowing and charred zones; Animated Fire Shader or Volumetric Fire; Dynamic Point Lighting with Flickering Light Animation; Emissive Materials; Tone Mapping.
- **Recommended:** Vertex Displacement for shrinking and curling; GPU Particle Systems for ignition sparks; smoke, strongest after extinction; Soft Particles; Shadow Mapping; Ambient Occlusion; Bloom; Depth of Field; Heat Haze Distortion.
- **Optional:** Volumetric Lighting; Motion Blur; Fluid Simulation, since procedural noise usually suffices at this scale.
- **Not applicable:** Instanced Foliage, Height Fog, Skeletal Animation.
- **Common misses:** the flame must light the wood; char needs relief, not just black; keep a dim key light so smoke stays visible after the flame dies.

### Waterfall
- **Essential:** Flow Maps or scrolling layered noise on the sheet; GPU Particle Systems for spray; Foam Generation at edges and impact; Mist Particles with Soft Particles.
- **Recommended:** Screen-Space Refraction and Fresnel on the pool; Ambient Occlusion and wet, darker rocks; Volumetric Lighting through mist.
- **Optional:** Fluid Simulation: hero shots or offline only.
- **Not applicable:** Burn or emissive effects; Skeletal Animation.

### 2D Character Animation
- **Essential:** Skeletal / Bone-Based Animation (or frame-by-frame for a hand-drawn look); Keyframe Animation with pose-to-pose planning; Easing Functions; clear silhouettes.
- **Recommended:** 2D Inverse Kinematics for planted feet and hands; Mesh Deformation at joints; Squash and Stretch; Secondary Animation on hair and cloth; Contact Shadows.
- **Optional:** Shape Morphing for mouths and eyes; Motion Trails and Smear Frames for fast action.
- **Not applicable:** Volumetrics and most post-processing.

### 3D Forest
- **Essential:** Instanced Foliage with LOD and culling; Procedural Terrain with Displacement Mapping; Image-Based Lighting plus a sun; Soft Shadows (cascaded); Wind Animation in the vertex shader.
- **Recommended:** Ambient Occlusion; Height Fog; Volumetric Lighting; translucent leaves; colour and scale variation per instance.
- **Optional:** Drifting dust or pollen; Depth of Field.
- **Not applicable:** Fire, burn masks, refraction, unless the story needs them.

### Explosion
- **Essential:** Fast attack and slow decay in timing; Particle Systems for debris and sparks; Smoke Simulation (flipbook or volume); Emissive Materials cooling from white to orange to black; a brief strong light flash.
- **Recommended:** Procedural Noise for turbulence; Shockwave Distortion; Bloom; Motion Blur; camera shake.
- **Optional:** Volumetric Simulation for hero or offline shots; ground scorch decal.
- **Not applicable:** Slow easing on the initial blast; it removes the impact.

### 2D Character in a 3D Environment
- **Essential:** 2D Skeletal or Sprite Sheet Animation; Billboard Rendering (usually upright, Y-axis only); Depth-Based Compositing with alpha testing so the set can hide the character; Contact Shadows or a shadow proxy; matched light colour.
- **Recommended:** 3D Normal Maps for 2D Sprites with 3D Lighting on 2D Objects; feet locked to ground; shared fog and colour grade; Easing Functions and Secondary Animation.
- **Optional:** Rim light; Depth of Field, using the sprite's depth; parallax foreground cards.
- **Not applicable:** full PBR on the character; camera orbits that reveal the flat card, unless several view angles are drawn.

## Selection summary format

```
Classification: 3D (realistic object, moving camera) | Three.js, already in the project
Essential:      Animated Fire Shader (subject), Burn Mask Shader (story), ...
Recommended:    Soft Particles (smoke crosses the stick), ...
Optional:       Volumetric Lighting (if budget allows)
Excluded:       Fluid Simulation (noise reads the same at this size), ...
Pass order:     shadow > opaque > AO > transparent > post
```
