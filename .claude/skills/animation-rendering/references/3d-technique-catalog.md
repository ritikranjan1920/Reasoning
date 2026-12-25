# 3D Technique Catalogue

Sections: Original Ten, Geometry and Environment, Lighting and Shadows, Shaders and Materials, Particles and Simulation, Atmospheric and Optical Effects, Post-Processing, Animation, Beyond the List.

Cost: **L** negligible, **M** noticeable, **H** budget carefully. Shader maths is in `shader-and-material-catalog.md`; budgets are in `rendering-and-performance-guide.md`.

## Original Ten

Preserve these. Consider each one for every 3D scene, then classify it; they are not automatic inclusions.

1. Displacement Mapping
2. Instanced Foliage
3. Image-Based Lighting
4. Soft Shadows
5. Ambient Occlusion
6. Flow Map
7. Soft Particles
8. Height Fog
9. Volumetric Lighting
10. Bloom

Each is described in its section below (Flow Map under Flow Maps).

## Geometry and Environment

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| Procedural Geometry Generation | Build meshes from code: lathes, tubes, boxes, noise | Parametric or asset-free scenes; keep winding and normals consistent, bevel edges to catch light | L |
| Displacement Mapping | A height map moves vertices along normals | Silhouette-level relief: rock, terrain, bark; needs dense meshes and new normals | M |
| Vertex Displacement | Vertex shader moves points by any function | Waves, wind, bending, melting; repeat it in shadow and velocity passes | L–M |
| Instanced Foliage | One plant mesh drawn thousands of times with per-instance transform and tint | Grass, forests; vary scale, hue and rotation, add LOD and culling | M |
| Particle Instancing | One quad or mesh drawn per particle | Any large particle count | L |
| Procedural Texture Generation | Colour, roughness and height from noise and patterns | Seamless variation; fade fine detail with distance to stop shimmer | M |
| Physically Based Rendering (PBR) | Energy-conserving BRDF (GGX) with base colour, metalness, roughness | Default for realism; vary roughness, metalness is nearly always 0 or 1 | M |

## Lighting and Shadows

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| Image-Based Lighting (IBL) | Prefiltered HDR environment gives diffuse and specular ambient | Realistic ambient and reflections; essential for metal and glass | L–M |
| Soft Shadows | Filter the shadow edge: PCF, PCSS, VSM | Natural light; penumbra widens away from contact | M |
| Shadow Mapping | Depth from the light, compared per pixel | Any key light; tune bias against acne and detached shadows, fit the frustum tightly | M |
| Ambient Occlusion | Darken creases: SSAO, HBAO, GTAO, or baked | Grounding; indirect light only, no dark halos | M |
| Volumetric Lighting | March the view ray, adding shadowed in-scattering | Shafts, visible beams; half resolution, jitter plus blur | H |
| Volumetric Shadows | Media dims light through itself and onto others | Thick smoke, clouds; short secondary march to the light | H |
| Height Fog | Density falls exponentially with altitude, integrated analytically | Valleys, forests, scale; tint towards the sun | L |
| Dynamic Point Lighting | Local lights with inverse-square falloff | Fire, lamps; clamp near zero distance, give a finite radius | L–M |
| Flickering Light Animation | Layered noise on intensity, and slightly on position | Fire, faulty lamps; moving position makes shadows live | L |
| Emissive Materials | Surface adds light to its own pixel | Embers, screens; does not light neighbours unless you add a light or GI | L |
| Glow / HDR Emission | Emission above 1.0 kept in float buffers for bloom and exposure | Fire, neon, lava; requires HDR targets | L |

## Shaders and Materials

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| GLSL Vertex Shaders | Transform and deform vertices | Wind, waves, morphs, instancing | L |
| GLSL Fragment Shaders | Shade each pixel | Materials and effects; usually the bottleneck | L–H |
| Procedural Fire Shader | Flame computed from a shape function, warped noise and heat-to-colour mapping | Controllable flame of any size, no assets | M–H |
| Animated Fire Shader | Any fire material moved over time: scrolling noise, flipbook or flow, on cards, meshes or volumes | Fire in motion; the broader family that includes the procedural one | L–H |
| Burn Mask Shader | Distance from a noisy moving front selects raw, scorched, glowing, charred and ash | Burning paper, wood, dissolves; change roughness and relief too | L |
| Material Animation | Animate parameters over time | Wetness, heating, cooling, growth | L |
| Flow Maps | Vector texture steers UVs with two blended phases (the "Flow Map" of the original ten) | Rivers, lava, waterfalls | L |
| UV Distortion | Offset UVs by noise | Shimmer, liquid, less regular textures | L |
| Procedural Noise | Umbrella for value, gradient, cellular and curl noise | Nearly all natural variation; bake to a texture when sampled often | L–M |
| Perlin Noise | Gradient noise on a cubic lattice | 3D fields; easy to make tiling, so good for baking | M |
| Simplex Noise | Gradient noise on tetrahedra | 3D and 4D animation with fewer axis artefacts | M |
| Fractal Brownian Motion (FBM) | Sum of noise octaves | Terrain, smoke, wear; drop octaves with distance | M |
| Domain Warping | Noise offsets noise | Flames, smoke folds, marble | M |

## Particles and Simulation

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| GPU Particle Systems | State updated by compute, transform feedback or ping-pong textures | Thousands to millions | M |
| Particle Physics | Gravity, drag, collision, bounce | Sparks, debris; fixed timestep, scale gravity to scene units | L–M |
| Particle Turbulence | Curl-noise acceleration | Embers, smoke, snow | M |
| Particle Lifetime Animation | Size, colour, opacity curves over age | Always; fade in as well as out | L |
| Smoke Particle Simulation | Rising, expanding, slowing, lit sprites | General smoke; few large soft puffs beat many hard ones | M |
| Volumetric Smoke Rendering | Ray-march density with absorption and scattering | Hero smoke, thin curling wisps | H |
| Volumetric Fire Simulation | March emission from a procedural or simulated temperature field | Hero flames seen from moving cameras | H |
| Flipbook Animation | Pre-simulated frames on cards; blend frames, ideally with motion vectors | Best value for explosions and fire in games | L |
| Soft Particles | Fade where a particle nears scene depth | Whenever sprites cross geometry | L |
| Additive Blending | Adds light, order independent | Fire, sparks | L |
| Alpha Blending | Covers what is behind; draw back to front | Smoke, dust; premultiply | M |
| Fluid Simulation | Solve flow on a grid, with particles, or hybrid (FLIP) | Interaction or hero water and smoke; often imitated with noise | H |
| Turbulence Simulation | Vorticity confinement or procedural swirl added to flow | Restores detail lost at coarse resolution | M–H |
| Buoyancy Simulation | Upward force from temperature, fading as it cools | Fire, smoke, mushroom clouds | L |

## Atmospheric and Optical Effects

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| Heat Haze Distortion | Rising noise offsets the scene behind a hot area | Fire, engines, roads; invisible on empty backgrounds | L |
| Screen-Space Refraction | Sample the opaque scene with offsets from the normal | Glass, water, ice; reject samples in front of the surface | M |
| Soft Particle Depth Fading | The depth comparison behind Soft Particles: `saturate((sceneDepth - particleDepth) / range)` | Same uses; also fog cards and beams; compare linear depths | L |
| Volumetric Scattering | Phase function (often Henyey-Greenstein) sets how media glows towards the light | Backlit smoke, clouds, god rays | H |
| Atmospheric Fog | Distance-based colour blend or sky-aware aerial perspective | Depth cues, hiding the far edge | L |
| Depth-Based Effects | Use depth for fog, outlines, intersections, foam | Shorelines, shields, scans | L |

## Post-Processing

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| Bloom | Multi-scale blur of bright HDR pixels, added back | Emissive scenes; if everything glows, reduce it | M |
| Tone Mapping | Map HDR to display range: ACES, AgX, Khronos PBR Neutral, Reinhard | Every HDR scene; apply once, after bloom | L |
| Depth of Field | Blur by circle of confusion | Macro scale, focus; prevent sharp foreground bleeding, use enough samples | M–H |
| Motion Blur | Blur along a velocity buffer, or accumulate sub-frames | Fast motion, film feel; 180° shutter is a natural start | M |
| Framebuffer Post-Processing | Render to textures, then run screen passes | Base of this section; merge passes when possible | L–M |
| Temporal Variation | Change noise, grain and jitter per frame, vary effects over time | Hides banding and repetition; loops need matching ends | L |
| HDR Rendering | Light in linear float buffers | Any scene with bright and dark regions | M |

## Animation

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| Keyframe Animation | Interpolated authored values, quaternions for rotation | Cameras, props, story beats; avoid overshoot unless wanted | L |
| Procedural Animation | Springs, noise, IK, rules | Secondary motion, reactions, idles | L |
| Vertex Animation | Per-vertex motion from shader or baked texture (VAT) | Crowds, cloth, destruction playback | L–M |
| Skeletal Animation | Skinned mesh driven by bones | Characters; watch volume loss at twists | M |
| Morph Target Animation | Blend between stored vertex sets | Faces, corrective shapes | M |
| Shader-Based Animation | Motion computed from time in the shader | Large counts, no CPU cost; precision drops at large time values, so wrap time | L |

## Beyond the List

| Technique | Use |
|---|---|
| Wind Animation | Trunk sway plus branch and leaf flutter, phased by world position |
| Procedural Terrain | FBM or ridged noise, erosion, slope and height material blending |
| Foam Generation | Foam from depth difference, wave crests or flow speed |
| Mist Particles | Large, faint, slow soft particles near falling water |
| Shockwave Distortion | Expanding refractive ring, 0.2–0.5 s |
| Subsurface Scattering, translucency | Skin, wax, leaves |
| Screen-space or ray-traced reflections | Wet floors, polished surfaces |
| Temporal anti-aliasing, upscaling | Stable edges, cheaper pixels |
| Order-independent transparency | Overlapping transparent surfaces |
| Decals | Scorch marks, wetness, footprints |
| Global illumination: probes, screen-space, path tracing | Colour bounce between surfaces |
| Cloth, hair and soft-body simulation | Garments, creatures |
| Toon and other non-photorealistic shading | Stylised work: ramps, outlines, hatching |
| Gaussian splatting | Captured real scenes |

New methods appear often: search current documentation when the subject is specialised.
