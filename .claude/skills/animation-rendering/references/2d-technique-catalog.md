# 2D Technique Catalogue

Sections: 2D Animation, 2D Rendering, 2D Lighting and Shadows, 2D Shader Techniques, 2D Particles and Simulations, 2D Post-Processing, 2D Camera and Environment, Beyond the List.

Cost: **L** negligible, **M** noticeable, **H** budget carefully. Shader maths is in `shader-and-material-catalog.md`; motion theory is in `animation-principles.md`.

## 2D Animation

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| Frame-by-Frame Animation | Every drawing is unique | Expressive hand-drawn action; hold drawings "on twos" (12 per second) | L run, H labour |
| Sprite Animation | Swap images over time | Game actors; advance by elapsed time, not by frame count | L |
| Sprite Sheet Animation | Frames packed in one texture, shown by UV or source rect | Many short loops; pad cells to stop bleeding | L |
| Skeletal 2D Animation | Art parts bound to a joint hierarchy and posed | Reusable character motion, blending between clips (Spine, Rive, DragonBones) | L–M |
| Bone-Based Animation | Transforms on parent-child bones, the base of skeletal rigs | Limbs, tails, mechanical arms; put pivots at real joints | L |
| Cutout Animation | Rigid separate parts rotated at pivots | Paper or stylised looks; hide seams with overlaps | L |
| Puppet Animation | Pins on artwork warp the surface between them | Fast organic motion from a single drawing | M |
| Shape Morphing | Interpolate between two outlines | Icons, mouths, logos; match point count and start point or it twists | L |
| Shape Tweening | Tool-generated in-betweens of vector shapes | Simple shape changes; add hints when it collapses | L |
| Path Animation | Move along a curve, or reveal a stroke with dash offset | Arcs, drawing-on lines; use arc length for constant speed | L |
| Vector Animation | Animate resolution-independent shapes | UI, logos, explainers; simplify very dense paths | L–M |
| Mesh Deformation | Triangulated sprite with moved vertices | Bending joints, cloth, breathing | M |
| Inverse Kinematics (2D IK) | Solve joint angles from an end target (two-bone analytic, CCD, FABRIK) | Planted feet, reaching hands; clamp angles to avoid flips | L |
| Procedural Animation | Motion from functions, noise, springs or rules | Idle sway, wind, reactive motion; seed it for repeatability | L |
| Keyframe Animation | Interpolate authored values at set times | Directed, repeatable beats | L |
| Motion Tweening | Automatic in-between of position, scale, rotation, opacity | UI and motion graphics; always choose an easing | L |
| Easing Functions | Remap time: ease-out to enter, ease-in to leave | Almost everything except constant mechanical motion | L |
| Squash and Stretch | Scale along the motion, inverse across it to keep volume | Weight and elasticity; subtle for rigid things | L |
| Anticipation and Follow-Through | A small counter-move before, settling after | Any significant action | L |
| Smear Frames | A stretched or multiplied drawing for 1–2 frames | Very fast stylised action | L |
| Motion Trails | Draw past positions fading out, or a ribbon | Swipes, projectiles; keep shorter than the action | L–M |
| Secondary Animation | Supporting motion driven by the primary (hair, cloth, props) | Makes characters feel alive; must not compete | L |

## 2D Rendering

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| Canvas Rendering | Immediate-mode drawing each frame | Hundreds of dynamic items; size the backing store by devicePixelRatio | M |
| SVG Rendering | Retained vector DOM | Crisp, accessible, few elements; slow in the thousands | L–M |
| Sprite Rendering | Textured quads, ideally batched | Game and particle visuals | L |
| Alpha Compositing | Porter-Duff rules combine layers by coverage | All layering; use premultiplied alpha to avoid dark fringes | L |
| Alpha Blending | `src + dst*(1-a)` (premultiplied) | Smoke, glass, soft edges; order matters | L–M |
| Additive Blending | `src + dst` | Light only: fire, sparks, glow; vanishes on white, clips without HDR | L |
| Multiply Blending | `src * dst` | Shadows, stains, tints | L |
| Screen Blending | `1-(1-a)(1-b)` | Soft glow that cannot clip in LDR | L |
| Masking | Another layer controls visibility | Reveals, wipes | L–M |
| Clipping Paths | Hard geometric clip | Sharp shape reveals; edges may alias | L |
| Alpha Masks | Greyscale texture controls opacity | Soft or textured reveals | L |
| Gradient Rendering | Linear, radial, conic or mesh ramps | Skies, volume, light; dither to hide banding, avoid muddy sRGB mixes | L |
| Procedural Textures | Patterns computed from maths | Infinite variation, no assets | L–M |
| Texture Atlasing | Many images in one texture | Fewer texture binds; pad edges, beware mipmaps | L |
| Signed Distance Fields (SDF) | Store or compute distance to an edge | Crisp shapes, outlines, glows, smooth merges | L |
| Multi-Channel Signed Distance Fields (MSDF) | Three distance channels, median restores corners | Sharp scalable text in GPU renderers | L |
| Anti-Aliasing | Coverage smoothing: `fwidth` + `smoothstep`, MSAA, supersampling | All non-pixel-art edges | L–M |
| Pixel-Perfect Rendering | Integer scale and positions, nearest filtering | Pixel art; render small, scale once | L |
| Dithering | Patterned or noise threshold | Hides gradient banding; retro style | L |
| Color Quantization | Reduce to a limited palette | Retro looks, GIF export | L |
| Palette Ramping | Map brightness through a colour ramp | Fire, toon shading, recolouring | L |
| Outlines and Edge Detection | Offset copies, SDF bands, or Sobel | Readability, toon style, selection | L–M |

## 2D Lighting and Shadows

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| 2D Dynamic Lighting | Accumulate lights in a buffer, multiply with the scene | Night scenes, moving lights | M |
| Normal Map-Based 2D Lighting | Per-pixel normals on sprites with N·L | Volume on flat art; rotate normals with the sprite | M |
| 2D Ambient Occlusion | Darken corners and overlaps (painted, or blurred occluder mask) | Layer separation, tile corners | L–M |
| 2D Shadow Mapping | Per-light 1D polar distance map | Many occluders with GPU lights | M |
| Soft Shadows | Blur growing with distance from the occluder | Natural light; larger source, softer edge | M |
| Contact Shadows | Dark soft ellipse where an object meets ground | Nearly every grounded object; shrink and fade as it lifts | L |
| Radial Lighting | Radial falloff sprite or function | Lamps, spotlights, vignettes of light | L |
| Point Light Effects | Positioned light with falloff and flicker | Fire, torches, explosions | L–M |
| Gradient-Based Lighting | Painted ramps suggest light direction | Vector and UI art; keep one direction | L |
| Light Masks | Texture shapes the light (gobo) | Window or leaf patterns | L |
| Light Occlusion | Occluder shapes cut the light (visibility polygon) | Line of sight, dramatic shadows | M |
| Screen-Space Lighting | Light computed from the rendered image, such as radial light shafts | Shafts and glow without scene data; fails off screen | M |

## 2D Shader Techniques

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| GLSL Fragment Shaders | A program colours each pixel | Any procedural or full-screen effect | L–H |
| Procedural Shaders | Image built from functions, no textures | Backgrounds, fire, patterns | M |
| UV Distortion | Offset texture coordinates before sampling | Wobble, haze, flow; fade the offset at edges | L |
| Displacement Mapping | A map's value moves pixels (SVG `feDisplacementMap`, Pixi filter) | Ripples, glass, cloth | L–M |
| Flow Maps | A vector texture drives UVs, blending two phases | Rivers, energy, hair; two phases hide the reset | L |
| Normal Mapping | A normal texture bends lighting | Relief on flat art; needs a light | L |
| Procedural Noise | Smooth pseudo-randomness | Base of most natural effects | L–M |
| Perlin Noise | Gradient noise on a square lattice | General organic variation; output is roughly -1..1 | L |
| Simplex Noise | Gradient noise on triangles, fewer directional artefacts | Animated or higher-dimensional noise | L |
| Fractal Brownian Motion (FBM) | Sum octaves with rising frequency and falling amplitude | Clouds, smoke, fire; 3–5 octaves is usually enough | M |
| Domain Warping | Use noise to offset another noise's input | Swirls, marble, flame tongues | M |
| Dissolve Effects | Noise compared with a moving threshold | Appear or disappear | L |
| Burn Effects | Dissolve plus scorched band and glowing edge | Paper, wood, transitions | L |
| Liquid Shaders | Metaballs, smooth minimum, or height plus highlights | Blobs, filling containers | M |
| Water Distortion | Layered noise offsets plus tint and highlights | Water surfaces, underwater | M |
| Ripple Effects | Damped radial sine, or wave-equation buffer | Drops, touch feedback | L–M |
| Heat Haze Distortion | Rising noise offsets what is behind, masked near heat | Fire, engines; needs background detail | L |
| Chromatic Aberration | Sample R, G and B at slightly different radii | Lens feel, impacts; keep it tiny | L |
| Screen-Space Refraction | Offset the rendered background by a normal | Glass, lenses, drops | M |

## 2D Particles and Simulations

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| 2D Particle Systems | Emit, update, draw and recycle many small items | Fire, dust, magic; pool objects | L–M |
| GPU Particle Systems | State in textures or buffers updated on the GPU | Above roughly 10,000 particles | M |
| Particle Instancing | One quad drawn many times with per-instance data | Any large count | L |
| Particle Turbulence | Curl noise as a velocity field | Smoke, embers, magic; curl keeps flow from clumping | M |
| Particle Lifetime Animation | Curves over age for size, colour, opacity | Always; never let particles pop | L |
| Particle Trails | Ribbon or fading history per particle | Sparks, fireworks | M |
| Sprite-Based Particles | Textured quads, varied rotation and size | Leaves, smoke puffs | L |
| Flipbook Animation | Particle plays a sheet of simulated frames; blend between frames | Rich smoke or fire cheaply | L |
| Fluid-Inspired 2D Animation | Stable-fluids grid, or noise imitating it | Ink, smoke, interactive swirls | M–H |
| Procedural Smoke | FBM and domain warp, rising and thinning | Stylised or background smoke; alpha, not additive | M |
| Procedural Fire | Noise scrolled up, shaped by a mask, mapped to a ramp | 2D flames; taper to the top, brightest near the base | M |
| Animated Water | Scrolling layers, sine surface, foam line | Side-view or top-down water | L–M |
| Sparks and Embers | Fast additive streaks with gravity; slow drifting glows | Fire, metal, explosions | L |
| Dust and Debris | Faint drifting motes; ballistic chunks | Atmosphere, impacts | L |
| Rain and Snow Simulation | Streaks along velocity; swaying flakes; depth layers | Weather; add splashes or settling | L–M |
| Soft Particles | Fade opacity near a layer boundary or painted depth | Avoids hard cuts where smoke meets objects | L |

## 2D Post-Processing

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| Bloom | Extract bright areas, blur at several sizes, add back | Emissive subjects; threshold it, keep it restrained | M |
| Glow | Blurred or SDF halo on chosen objects | Neon, UI focus; cheaper than bloom | L–M |
| Gaussian Blur | Separable weighted average | Softening, base of glow; downsample for big radii | M |
| Motion Blur | Average along movement, or accumulate sub-frames | Fast motion, video export | M |
| Radial Blur | Samples along lines to a centre | Zooms, impacts, light shafts | M |
| Directional Blur | Blur along one axis | Speed, wipes | M |
| Depth of Field Simulation | Blur layers by assigned depth | Focus in layered scenes | M |
| Color Grading | Curves or LUT over the final image | Mood and unity; last colour step | L |
| Vignette | Darken towards the edges | Focus; subtle | L |
| Film Grain | Animated fine noise | Texture, hides banding | L |
| Noise Overlay | Static or slow texture layer | Paper or print feel | L |
| Chromatic Aberration | As a full-screen pass; see 2D Shader Techniques | Brief accents rather than constant use | L |
| Screen Distortion | Full-screen UV warp | Shockwaves, CRT, transitions | L |
| Framebuffer Post-Processing | Render to a texture, then process it | Base of every effect here | L–M |
| Temporal Effects | Reuse earlier frames: trails, feedback, echo | Trails, dream looks; clear on scene cuts | M |
| Tone Mapping | Compress HDR to display range | Whenever light adds up beyond 1 | L |

## 2D Camera and Environment

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| Parallax Scrolling | Layers move at speeds set by depth | Depth in side views | L |
| Multi-Layer Parallax | Several layers plus haze, scale and tint by depth | Rich environments; lighten far layers | L–M |
| Camera Tracking | Camera moves along an authored path | Cinematics | L |
| Camera Follow | Smoothed target with dead zone and look-ahead | Games; make smoothing frame-rate independent | L |
| Camera Shake | Decaying noise offset and slight roll | Impacts; short, and reduced for accessibility | L |
| Camera Zoom | Scale around a focus point | Emphasis; ease in log scale | L |
| Camera Rotation | Rotate the view | Disorientation, dynamism; overscan the corners | L |
| Screen-Space Effects | Effects tied to the view, not the world | Weather on lens, overlays | L–M |
| Tilemap Rendering | Grid of atlas tiles, drawn in chunks | Large game levels; draw only what is visible | L |
| Layer-Based Rendering | Groups drawn in order, each with own effects | Organisation; cache static layers | L |
| Depth Sorting | Sort by a depth value, often the feet's Y | Top-down and isometric views | L |
| Z-Ordering | Explicit front-to-back order | UI, fixed layers | L |
| Infinite Scrolling | Wrap or recycle repeated segments | Runners, loops; hide the repeat with odd-length layers | L |
| Procedural Background Generation | Noise and rules build skies, hills, cities | Endless or varied scenes | L–M |

## Beyond the List

Consider these too, and look for newer options: Verlet cloth and ropes; spring physics for UI; reaction-diffusion; Voronoi cells; halftone and hatching; boiling line (re-drawn wobble); audio-reactive motion; Lottie and Rive runtimes; CSS scroll-driven animations and the View Transitions API (check browser support); 2D radiance cascades for global light.
