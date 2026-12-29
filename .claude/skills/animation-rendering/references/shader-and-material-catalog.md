# Shader and Material Catalogue

Sections: Shader Stages, Languages and Tools, Noise Functions, Textures and Coordinates, Surface Detail, Optical Materials, Material Blending and Dissolves, Distortion, Fire and Smoke Recipe, Custom Post-Processing Shaders, Choosing by Environment, Debugging.

## Shader Stages

**Vertex Shaders** run once per vertex and output clip position plus values interpolated to pixels. Use them for wind, waves, skinning, morphs and billboards. They are cheap compared with pixel work. If positions move, recompute normals (analytic derivative, or displace two neighbours and take a cross product) and repeat the deformation in shadow, depth and velocity passes.

**Fragment Shaders** run per covered pixel, including hidden ones when overdraw occurs. Use them for materials, procedural texture and post-processing. Cost is roughly pixels × overdraw × instructions, so resolution is the strongest lever.

**Compute Shaders** run on arbitrary data without rasterising. Use them for particles, fluids, culling, histograms and wide blurs. Available in WebGPU and desktop engines, not in WebGL. WebGL 2 alternatives: transform feedback for particles, ping-pong float textures for grids.

## Languages and Tools

**GLSL**: WebGL and OpenGL. WebGL 2 uses `#version 300 es` (first line, nothing before it), `in/out` and `texture()`. WebGL 1 uses `attribute/varying` and `texture2D()`. Declare `highp` when accumulating time or marching rays; mobile `mediump` breaks noise hashes.

**WGSL**: WebGPU. Explicit types and bind groups, `@vertex`, `@fragment` and `@compute` entry points. Uniform struct members follow alignment rules (a `vec3f` occupies 16-byte alignment). Clip-space depth is 0..1, not -1..1. `textureSample` must be called in uniform control flow; use `textureSampleLevel` inside loops and branches.

**Shader Graphs**: node editors in Unity, Unreal, Blender and Houdini, and code-based node systems such as Three.js TSL, which targets both WGSL and GLSL. Good for artist iteration and portability. Drop to code for loops, ray marching and precise optimization.

**Procedural Shaders** compute appearance from position and time: resolution independent, tiny, endlessly varied. They cost more per pixel and alias at distance, so fade high frequencies using `fwidth`, or bake to a texture.

## Noise Functions

| Function | Character | Use |
|---|---|---|
| Hash / white | Uncorrelated | Seeds, dither, per-instance variation |
| Value noise | Blocky softness | Cheap flicker, camera drift |
| Perlin Noise | Smooth gradient, slight axis alignment | Tiling 3D textures, general use |
| Simplex Noise | Smooth, more isotropic | Animated 3D/4D fields |
| Fractal Brownian Motion (FBM) | Multi-scale detail | Terrain, clouds, smoke |
| Ridged `1-abs(n)` | Sharp creases | Cracks, lightning, mountains |
| Cellular / Voronoi | Cells, borders | Scales, embers, caustics |
| Curl noise | Divergence-free vectors | Particle and smoke advection |
| Blue or interleaved gradient noise | Well-spread error | Ray-march, shadow and AO jitter |

```glsl
float fbm(vec3 p){ float s=0., a=.5; for(int i=0;i<4;i++){ s+=a*noise(p); p=p*2.03+17.; a*=.5; } return s; }
float warped(vec3 p){ vec3 q=vec3(fbm(p), fbm(p+5.2), fbm(p+9.7)); return fbm(p + 1.5*q); }  // Domain Warping
```

Offset each octave so features do not line up. `fract(sin())` hashes differ between GPUs and fail at low precision; prefer integer hashes where exact repeatability matters. If noise is sampled inside a march, bake a tiling 3D texture (64³ RGBA16F works well).

## Textures and Coordinates

**Texture Sampling**: use mipmaps plus anisotropic filtering for surfaces, nearest for pixel art and data. Mark colour textures as sRGB; normal, roughness and height maps are linear. Sampling with computed UV jumps causes seams: use explicit gradients or a fixed LOD.

**UV Mapping**: planar, cylindrical, box or unwrapped. For procedural or displaced shapes without good UVs, use object-space 3D noise or triplanar mapping. Keep texel density even. Anchor patterns to object space, or they swim as the object deforms.

## Surface Detail

| Technique | Changes | Silhouette | Choose when |
|---|---|---|---|
| Bump Mapping | Normal, from a height value's derivatives | No | Procedural height, no tangents available |
| Normal Mapping | Normal, from a texture | No | Baked detail on real-time meshes |
| Parallax occlusion | Apparent depth, by marching height | No | Bricks, cobbles at grazing angles |
| Displacement Mapping | Actual vertices | Yes | Close-ups, outlines, terrain |

Combine them: displacement for large forms, normals for medium, roughness variation for fine. Tangent-space convention matters: if bumps look inverted, flip the green channel (OpenGL vs DirectX).

## Optical Materials

**Fresnel Effects**: reflectance rises at grazing angles. Schlick: `F = F0 + (1-F0)*pow(1-dot(V,H),5)`, with F0 about 0.04 for non-metals and the base colour for metals. Outside PBR it is also a cheap rim or shield glow using `dot(N,V)`.

**Reflection**: environment map (cheap, always on), box-projected probes (interiors), planar re-render (flat mirrors, water), screen-space (detailed but loses off-screen content), ray tracing (accurate, costly). Fade between them.

**Refraction**: offset the captured opaque scene by the view-space normal, scaled by thickness; blur by roughness; tint by distance travelled (Beer-Lambert `exp(-absorption*distance)`). Index of refraction: water 1.33, glass about 1.5, diamond 2.42. In Three.js, `MeshPhysicalMaterial` offers `transmission`, `thickness`, `ior` and `attenuationColor`.

**Emission**: add after lighting, in HDR (values above 1). Drive it with a mask and animate with temperature. Hot colours run dark red, orange, yellow, white; exceeding 1 in all channels is what makes a core look white. Add a real light if surroundings should react.

**Transparency**: choose by need.

| Method | Good for | Problem |
|---|---|---|
| Alpha test | Leaves, sprites | Hard edges; use alpha-to-coverage |
| Alpha blend | Smoke, glass | Needs sorting, writes no depth |
| Premultiplied blend | Mixing additive and alpha in one pass | Content must be premultiplied |
| Dithered | Fades with depth writes | Needs temporal filtering |
| Order-independent | Many overlaps | Extra targets |

## Material Blending and Dissolves

**Material Blending**: mix by mask, height (the higher material wins near the border, better than a straight mix), slope, vertex colour or distance. Blend base, roughness and normal together; blend normals properly rather than averaging and forgetting to normalise.

**Dissolve Shaders**: compare noise with a threshold.

```glsl
float m = noise(p*4.) + bias - progress;             // m < 0 is gone
if (m < 0.) discard;
float edge = 1. - smoothstep(0., .08, m);
color += edge * vec3(4., 1.2, .2);                   // HDR rim
```

**Burn mask**: use distance from a moving front plus noise, then separate zones: raw, scorched (darker, before the front), glowing line (thin, pulsing), char (black, cracked normals, varied roughness), ash (grey, rough). Real burning darkens *ahead* of the glow.

## Distortion

**Distortion Shaders** offset sampling coordinates: `uv += (noise.xy)*strength*mask`. Noise must be centred on zero or the image drifts. Mask to the affected area and fade at screen edges. Variants: heat haze (rising noise), ripples (damped radial wave along the direction from the centre), shockwave (thin expanding ring), glass (from normals), lens (radial polynomial). Distort the scene *before* drawing the thing that causes it, so a flame is not bent by its own haze.

## Fire and Smoke Recipe

1. Shape: height `v` from 0 to 1, width profile such as `pow(v,.45)*pow(1.-v,.8)`; interior value `d = 1 - radius/width`.
2. Warp: offset horizontally with upward-scrolling noise, growing with `v`, so the base stays anchored.
3. Erode the tip with a second faster noise so tongues break away.
4. Colour by heat, which depends on `d` and falls with height; a thin blue zone at the base for clean fuel.
5. Volume: march front to back, `color += T*emission*dt; T *= exp(-density*dt)`; stop when `T` is near 0; jitter the start; clip at scene depth.
6. Smoke: low emission, visible by scattered light, so give it a rim or key light. Thin wisps are folded sheets, not blobs.

## Custom Post-Processing Shaders

Pass order: `resolve AA > AO > refraction and haze > depth of field > motion blur > bloom > exposure and tone mapping > grade > vignette, grain > display encoding`.

- A single triangle covering the screen beats a two-triangle quad.
- Never read and write the same texture; ping-pong between two.
- Work in linear half-float until tone mapping. In WebGL 2, rendering to float formats needs `EXT_color_buffer_float`.
- Encode to sRGB exactly once. Double encoding looks washed out; none looks too dark.
- Add small dither at the end to prevent banding in dark gradients.

## Choosing by Environment

| Environment | Approach |
|---|---|
| CSS / SVG | Blend modes, masks, `filter`, `feTurbulence` + `feDisplacementMap` on small areas |
| Canvas 2D | Pre-render to offscreen canvases; `globalCompositeOperation`; move to WebGL for per-pixel work |
| PixiJS, Phaser | Built-in filters or custom fragment shaders; check the version, since shader APIs changed between major releases |
| Three.js with WebGLRenderer | Standard/Physical materials; `onBeforeCompile` for small changes; `ShaderMaterial` for effects; `EffectComposer` ending in `OutputPass` |
| Three.js with WebGPURenderer | TSL node materials; GLSL `ShaderMaterial` and `onBeforeCompile` are not supported there |
| Babylon.js | PBR material, node material, `ShaderMaterial`, rendering pipelines |
| Raw WebGL 2 | GLSL 3.00, MRT, transform feedback |
| WebGPU | WGSL, compute, storage buffers, render bundles |
| Unity | URP or HDRP Shader Graph, VFX Graph; match the project's pipeline |
| Unreal | Material editor, Niagara; Lumen and Nanite when hardware allows |
| Blender | EEVEE for speed, Cycles for accuracy; shader and geometry nodes |
| Houdini | Pyro, FLIP and Vellum simulation, exported as VDB, flipbooks or VAT |

APIs change: check the installed version and its documentation before relying on any of these.

## Debugging

- Output one quantity as colour: normals `n*.5+.5`, UVs, depth, masks, NaNs in magenta.
- Half of a mesh black: inverted winding or normals.
- Black screen: read the compile and link logs, then check framebuffer completeness.
- Sparkling pixels: clamp specular, guard `normalize(0)`, `pow` of negatives and division by zero.
- Stripes in shadows: raise normal bias. Shadows detached: lower it.
- Banding in volumes: jitter, more steps, or a blur.
