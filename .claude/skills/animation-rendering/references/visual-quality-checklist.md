# Visual Quality Checklist

Use on **rendered frames**, not source code. Read the common section plus the one for your dimension. Record failures in the project audit; skip lines that do not apply.

Sections: How to Inspect, Common, 2D, 3D, Hybrid, Fire Smoke and Particles, Defects and Likely Causes, Sign-Off.

## How to Inspect

1. Contact sheet: one frame per beat, including the first, last and peak action.
2. One or more frames at full resolution, zoomed at edges, contacts and bright areas.
3. Strip of consecutive frames during fast motion, plus frame differences across the timeline.
4. Squint or shrink to thumbnail size: does the subject still read?
5. Greyscale view: do values separate subject from background?
6. Several sizes or aspect ratios if it is responsive.

## Common

**Animation**
- [ ] Every requested stage exists and is recognisable
- [ ] Timing varies; important poses hold long enough to read
- [ ] Easing suits each move; no accidental linear motion
- [ ] Anticipation, overlap and settle where the subject has weight
- [ ] No pops, stalls, jitter or sliding contacts
- [ ] Loop joins match in position, velocity and brightness
- [ ] Same speed at different frame rates

**Composition**
- [ ] One clear focus at each moment
- [ ] Clear silhouette against the background
- [ ] Nothing important cropped at the extremes of motion
- [ ] Camera movement motivated and smooth
- [ ] Balanced negative space, lead room in the direction of travel

**Colour and finish**
- [ ] Blacks not crushed, highlights not clipped to flat patches unintentionally
- [ ] Limited, coherent palette; consistent colour temperature
- [ ] No visible banding in gradients
- [ ] Bloom, grain, vignette and aberration support rather than announce themselves
- [ ] Matches the requested style, judged against the user's words

## 2D

- [ ] **Sprite and vector quality:** sharp at output size, no stretched pixels, clean curves
- [ ] **Animation timing:** frame holds and tweens intentional, no uneven playback
- [ ] **Shape consistency:** volumes, line weight and proportions stay stable; morphs do not twist
- [ ] **Layer ordering:** correct overlaps throughout, including during movement
- [ ] **Transparency:** no dark or light fringes, no double-dark overlaps when a group fades
- [ ] **Lighting and shading:** one consistent direction; contact shadows present
- [ ] **Particle effects:** varied, fade in and out, no visible sprite edges
- [ ] **Camera movement:** parallax ratios plausible, no exposed layer ends or seams
- [ ] **Compositing:** blend modes appropriate, masks line up
- [ ] **Anti-aliasing and pixel quality:** smooth edges, or exact pixels for pixel art; correct on high-density screens

## 3D

- [ ] **Geometry and topology:** smooth silhouettes, bevelled edges, no cracks, no faceting or inverted faces
- [ ] **PBR materials:** believable response, varied roughness, no plastic look
- [ ] **Textures and UVs:** correct scale, no stretching, seams, swimming or shimmer
- [ ] **Lighting and reflections:** clear key light, emitters light nearby surfaces, reflections agree with the scene
- [ ] **Shadow quality:** no acne, detachment, blockiness or edge cut-off; penumbra plausible
- [ ] **Ambient occlusion:** grounds objects without halos or dirt, does not darken emission
- [ ] **Simulation quality:** scale, speed and gravity plausible, no explosions of the solver or tunnelling
- [ ] **Particle effects:** soft at intersections, correctly sorted, lit when they should be
- [ ] **Volumetric effects:** no banding, slicing or screen-door noise; stop at geometry
- [ ] **Camera, depth of field and motion blur:** focus on the subject, smooth blur discs, natural shutter, no smeared stills

## Hybrid

- [ ] **2D and 3D integration:** elements look as if they share one place
- [ ] **Depth consistency:** correct occlusion both in front and behind
- [ ] **Layer compositing:** clean alpha edges, no rectangular quad artefacts
- [ ] **Lighting compatibility:** direction, colour and black level match
- [ ] **Perspective:** eye level, scale and ground contact agree with the camera
- [ ] **Particle integration:** particles pass around both kinds of object properly
- [ ] **Camera consistency:** billboards never reveal their flatness or pop
- [ ] **Visual continuity:** sharpness, grain, outline and grading shared

## Fire Smoke and Particles

- [ ] Flame anchored at the fuel, tapering, irregular; not a wobbling teardrop
- [ ] Colour varies with heat and is not a flat orange or pure white shape
- [ ] Surroundings receive flickering light
- [ ] Fuel changes: scorch, glow, char, shrink
- [ ] Smoke rises, widens and thins, and is lit; no hanging blobs
- [ ] Sparks thin and streaked, cool over life, obey gravity
- [ ] The ending is designed: dying flame, embers, lingering smoke

## Defects and Likely Causes

| Seen in the frame | Check first |
|---|---|
| Objects partly or wholly black | Inverted normals or winding, missing light, NaN |
| Everything washed out | Bloom threshold too low, haze too strong, double sRGB encoding |
| Too dark, heavy contrast | Missing sRGB encoding, no ambient or fill |
| Dotted or petal pattern in blur discs | Too few depth-of-field samples for the radius |
| Crosshatch or dither pattern | Ray-march jitter without blur |
| Rings in fog or sky | 8-bit target or missing dither |
| Tiny bright sparkles | Unclamped specular on bumpy normals |
| Dark outlines around objects | AO radius too large, straight vs premultiplied alpha |
| Smoke cut by a hard line | No soft-particle fade |
| Glowing smoke | Additive where alpha belongs |
| Texture slides over a deforming object | Pattern in world space rather than object space |
| Stair-stepped bright edges | Anti-aliasing resolved before tone mapping |
| Effect missing | Drawn but overwritten, wrong pass order, disabled by a capability |
| Scale feels wrong | Motion speed, blur size, texture scale, bevel width |

## Sign-Off

Only mark a technique *Tested* if you can point to the frame that shows it. State what was not checked: real GPU speed, other browsers, audio, colour on other displays.
