# Rendering and Performance Guide

Sections: Method, Frame Budget, CPU Rendering, GPU Rendering, Draw Calls Instancing and Batching, Textures and Atlasing, Shader Optimization, Particle Optimization, LOD Systems, Culling, Render Targets, Post-Processing, Shadows, Volumetric Rendering, Memory Management, Frame-Rate Stability, Quality Profiles, Offline Rendering.

## Method

1. Measure on the target device. A software renderer or headless browser proves correctness, not speed.
2. Find the limit. Halve the resolution: much faster means **pixel bound** (shaders, overdraw, post). No change means **CPU or vertex bound** (draw calls, scripts, geometry).
3. Change one thing, measure again, and look at the picture again.

Tools: browser performance panel, Spector.js, `renderer.info` in Three.js, `EXT_disjoint_timer_query_webgl2` or WebGPU timestamp queries where available, RenderDoc, engine profilers.

## Frame Budget

| Target | Whole frame | Realistic rendering share |
|---|---|---|
| 30 fps | 33.3 ms | about 25 ms |
| 60 fps | 16.7 ms | about 12 ms |
| 90 fps (VR) | 11.1 ms | about 9 ms |
| 120 fps | 8.3 ms | about 6 ms |

## CPU Rendering

- CSS and SVG: animate `transform` and `opacity`; avoid properties that trigger layout; use `will-change` sparingly.
- Canvas 2D: cache static or complex drawings offscreen, redraw only changed regions, batch by style, avoid `shadowBlur` and `getImageData` in the loop.
- Move heavy work to a Worker (`OffscreenCanvas`) and use typed arrays.
- Trade-off: simple and compatible, but cost grows with area and object count.

## GPU Rendering

- Upload once and update little. Avoid reading back (`readPixels`), which stalls.
- Group by pipeline, then material, then mesh. Draw opaque objects roughly front to back, transparent back to front.
- Static scenes: bake lighting, freeze matrices, render on demand rather than constantly.

## Draw Calls Instancing and Batching

| Method | Use | Trade-off |
|---|---|---|
| Draw-call reduction | Merge static meshes sharing a material | Lose per-object culling and movement |
| Instancing | Many copies of one mesh | Same geometry; culled as a group unless you split it |
| Batching | Different meshes, shared material (sprite batches, `BatchedMesh`, multi-draw) | Needs atlases or texture arrays |
| Indirect drawing | GPU decides what to draw | WebGPU or engines; more complexity |

Rough guide for the browser: hundreds of draw calls are comfortable, thousands need justification.

## Textures and Atlasing

- Texture atlasing cuts binds; pad cells by several pixels for mipmaps. Texture arrays avoid bleeding and allow tiling.
- Use GPU-compressed formats (KTX2/Basis in the browser): much less memory than PNG or JPEG, which expand to full size on the GPU.
- Match texture resolution to on-screen size. Mipmaps improve both speed and stability.

## Shader Optimization

- Move work from pixel to vertex, from per-frame to precomputed, from shader to texture.
- Bake noise; reduce octaves with distance; exit loops early.
- Limit dependent texture reads and `discard`, which can disable early depth testing.
- Prefer a few specialised variants to one giant branching shader, but avoid dozens that stall on first use: compile ahead.
- Trade-off: baked noise tiles and uses memory, computed noise is unlimited but slower.

## Particle Optimization

- Overdraw is the cost, not count: 200 screen-filling puffs are worse than 20,000 sparks.
- Fewer, better puffs (flipbooks); trim empty sprite corners; fade out and drop particles near the camera.
- Render soft effects at half or quarter resolution, then upsample with depth awareness.
- Simulate on the GPU beyond roughly 10,000. Additive needs no sorting; sort alpha per system or coarsely.

## LOD Systems

- Swap meshes by projected size, not raw distance; cross-fade or dither, with hysteresis, to avoid popping.
- Extend LOD to shaders, animation rate, shadows and particle counts. Use impostors at the far end.

## Culling

- Frustum culling (check bounds: displaced or skinned meshes need expanded ones), distance culling for small objects, occlusion culling for dense interiors, back-face culling for closed meshes.
- Split large instanced fields into chunks so each can be culled.

## Render Targets

Bytes = width × height × bytes per pixel × samples. RGBA16F at 1920×1080 is about 16.6 MB, and 4× MSAA multiplies that by four.

- Pack data, share targets between passes, choose R11G11B10F where alpha is not needed.
- Cap device pixel ratio (1.5–2 is usually plenty). Resize only when needed and dispose of old targets.
- On mobile tile-based GPUs, avoid switching targets back and forth and clear or discard attachments.

## Post-Processing

- Merge simple passes (tone map, grade, vignette, grain) into one shader.
- Bloom: downsample chain, start at half resolution. AO and depth of field: half resolution with depth-aware upsampling.
- Order of removal under pressure: motion blur, depth of field, high AO samples, bloom levels. Keep tone mapping.

## Shadows

- Fit the light frustum tightly before raising resolution. Use cascades for sunlight over long distances.
- Update static shadows once; refresh distant ones less often. Limit the number of shadow-casting lights; a point light costs up to six views.
- Bake or fake contact shadows when nothing moves.

## Volumetric Rendering

- March only inside tight bounds and stop at scene depth or when transmittance is nearly zero.
- Half resolution or lower, jittered start, blur or temporal accumulation. Sample a baked 3D noise texture.
- Start around 16 steps for light shafts, 32–64 for a hero volume. Skip secondary light marching where a height gradient will do.
- Cheaper substitutes: flipbooks, stacked soft cards, analytic height fog.

## Memory Management

- Dispose of geometries, materials, textures and targets explicitly; garbage collection does not free GPU memory promptly.
- Pool particles and temporary vectors; allocate nothing per frame.
- Handle context or device loss in long-running pages. Watch totals: mobile browsers may kill tabs at a few hundred MB.

## Frame-Rate Stability

- Even frames matter more than a high average: track the slowest 1%, not only the mean.
- Fixed simulation step with interpolation; clamp large time gaps after a hidden tab.
- Precompile shaders and upload textures before the action starts; spread heavy work over frames.
- Adaptive resolution: lower scale after sustained slow frames, raise it cautiously, avoid oscillation.
- Pause when hidden or off screen.

## Quality Profiles

Example starting points; tune per project.

| Setting | Low | Medium | High | Ultra |
|---|---|---|---|---|
| Pixel ratio cap | 1 | 1.25 | 1.5 | 2 |
| Particles | 25% | 50% | 100% | 200% |
| Shadows | Blob or none | 1024, basic filter | 2048, soft | 4096, contact hardening |
| AO | Off or baked | Half res, 8 samples | Half res, 16 | Full res |
| Volumetrics | Cards or flipbook | Quarter res, 16 steps | Half res, 32 | Full res, 64 |
| Bloom | 3 levels | 5 | 6 | 7 |
| Depth of field, motion blur | Off | Off | On | High samples |
| Anti-aliasing | FXAA | FXAA or 2× | 4× or temporal | Temporal or supersampled |

Lower settings must keep the story: a Low fire still flickers and still lights the scene.

## Offline Rendering

- Render from exact times (`frame / fps`), never the wall clock. Particle state must be reproducible from the start time.
- Split the frame range across processes; check joins between ranges for jumps.
- Do a small, low-resolution pass over the whole timeline first to catch timing faults cheaply.
- Encode `yuv420p` for wide playback; dark gradients need higher bitrate and light grain.
