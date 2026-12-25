# Animation Principles

Applies to 2D, 3D, effects and interface motion. Good motion with simple rendering beats the reverse.

Sections: Classic Principles, Motion Craft, Easing Reference, Timing Reference, Motion for Effects, Diagnosing Weak Motion.

## Classic Principles

| Principle | Meaning | In 2D | In 3D | Common mistake |
|---|---|---|---|---|
| Timing and Spacing | Timing is how long; spacing is distance per frame | Drawing count and placement | Curve length and slope | Everything takes the same time |
| Squash and Stretch | Deform along motion, keep volume | Scale or redraw | Non-uniform scale, lattice, morphs | Volume grows or shrinks |
| Anticipation | A counter-move prepares the action | Wind-up pose | Weight shift, camera hint | Actions start from nowhere |
| Staging | Present one idea clearly | Layout and contrast | Camera, light, focus | Several things compete |
| Straight Ahead Action | Animate in order, discovering as you go | Fire, water, wild action | Simulation, procedural | Size and length drift |
| Pose-to-Pose Animation | Key poses first, then in-betweens | Extremes, breakdowns | Blocking in stepped keys, then splines | Mushy motion without breakdowns |
| Follow-Through | Loose parts continue after the body stops | Hair, tails | Springs, bone chains | Everything stops at once |
| Overlapping Action | Parts move at different times | Offset layers by 2–4 frames | Offset joint keys down the chain | Limbs move in unison |
| Slow In and Slow Out | More frames near the extremes | Drawing spacing | Curve tangents | Linear robotic motion |
| Arcs | Living motion follows curves | Drawn arc guides | Track hands, feet and head paths | Straight-line in-betweens |
| Secondary Action | Supports the main action | Finger tap while waiting | Prop or face motion | It steals attention |
| Exaggeration | Push past the literal | Pose and timing | Pose, scale, camera | Even exaggeration, so nothing stands out |
| Solid Drawing | Forms have volume, weight and balance | Construction, perspective | Clean silhouettes, no mirrored "twinned" poses | Flat or unbalanced poses |
| Appeal | Clear, interesting, watchable design | Simple strong shapes | Proportion, material, light | Detail without a focus |

## Motion Craft

**Easing and Interpolation.** Interpolation decides values between keys, easing decides pace. Use monotone or clamped tangents where overshoot would be wrong (burn progress, opacity), springs where it is welcome. Interpolate rotations with quaternions, zoom in log scale, colour in linear or a perceptual space such as OKLab.

**Motion Readability.** The viewer needs time to see: hold a key pose around 6–10 frames, show one main action at a time, contrast fast with still. If a beat cannot be described from a contact sheet, it does not read.

**Visual Hierarchy.** One focus per moment. Rank by contrast, brightness, size, sharpness and movement. A moving object always beats a still one, so quiet the background.

**Composition.** Thirds or a deliberate centre, lead room in the direction of movement, depth from foreground, middle and background. Check the action's extremes stay in frame, along with safe areas for captions and interface.

**Silhouette Clarity.** Fill the subject with black: is the pose still clear? Keep limbs and props off the body outline; separate dark subjects with rim light or a lighter ground.

**Rhythm and Pacing.** Vary long and short beats. Typical shape: setup, anticipation, action, reaction, settle. Leave a beat after the climax, and give loops matching position *and* velocity at the join.

## Easing Reference

| Motion | Easing |
|---|---|
| Enters view | Ease-out (cubic, quint, expo) |
| Leaves view | Ease-in |
| Moves within view | Ease-in-out |
| Falls | Accelerates (quadratic); impact is abrupt |
| Bounces | Alternate parabolas, each lower and shorter |
| Playful arrival | Back or spring, one overshoot |
| Machines, scrolling, constant spin | Linear |
| Explosion | Extreme ease-out: most growth in the first 10% |
| Follow camera | `x += (target-x)*(1-exp(-k*dt))`, independent of frame rate |

## Timing Reference

Starting values; adjust by eye.

| Event | Duration |
|---|---|
| Button or hover feedback | 100–200 ms |
| Panel or modal | 200–400 ms |
| Stagger between items | 30–80 ms |
| Blink | 100–200 ms |
| Human walk cycle | about 1 s for two steps |
| Impact pause (hit stop) | 50–120 ms |
| Impact flash | 1–3 frames |
| Reading a short title | at least 1.5–2 s |

Larger and heavier things start, stop and turn more slowly. Small flames flicker faster than large fires, and drops look miniature or huge depending on fall time: **scale is read from timing**.

## Motion for Effects

- **Fire:** anchored base, fast rise, tips detach, irregular flicker from layered noise, never a sine wave.
- **Smoke:** starts fast and narrow, slows, widens, thins; smooth first, then breaks into turbulence.
- **Water:** gravity-true arcs, breaks into sheets, strands, drops; splash crown is quick, settling is slow.
- **Explosion:** flash, rapid expansion, slowdown, drifting smoke, falling debris.
- **Sparks:** fast, drag quickly, fall, cool from white to red, occasionally bounce.
- **Cloth and hair:** driven from the root, tip lags most.
- **Life at rest:** breathing, blinking, small weight shifts; nothing alive is perfectly still.

## Diagnosing Weak Motion

| Feels | Try |
|---|---|
| Floaty | Shorter hang, sharper contact, contact shadow, faster fall |
| Robotic | Offset parts, add arcs, vary easing |
| Weightless | More anticipation, compression on landing, slower start |
| Mushy | Fewer in-betweens, stronger poses, holds |
| Jittery | Smooth keys, lower noise frequency, fixed timestep |
| Busy | Remove secondary motion, one focus per beat |
| Repetitive | Layer periods that do not divide evenly, seed variation |
