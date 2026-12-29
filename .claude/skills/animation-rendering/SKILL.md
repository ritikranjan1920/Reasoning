---
name: animation-rendering
description: Expert workflow, technique catalogues and quality control for animation, graphics and rendering work in 2D, 3D or hybrid. Use whenever the user asks to create, modify, optimize, fix or review an animation, motion graphics, visual effects (VFX), procedural or character animation, fire, smoke, water, explosions, particles, shaders, materials, lighting, rendering, animated environments or backgrounds, interactive or real-time graphics, or wants something to look more realistic, smoother or more polished. Covers CSS, SVG, Canvas 2D, WebGL, WebGPU, GLSL, WGSL, Three.js, PixiJS, Phaser, Babylon.js, React animation, Blender, Unity, Unreal and Houdini. Use it even when the user names no technique and does not mention this skill, including edits to an existing animation that affect its look, materials, lighting, effects, motion or performance.
---

# Animation, Graphics and Rendering

Goal: a visually polished, technically sound animation, not just code that runs. The work is finished when the *rendered output* matches the intent, or when you have said plainly what still falls short.

Paths below are relative to this skill's folder. That folder is read-only reference material: never write project files or audits into it.

## References: read only what the task needs

| When | File | Condition |
|---|---|---|
| Phase 2 | `references/technique-selection-guide.md` | Every new animation |
| Phase 2 | `references/2d-technique-catalog.md` | 2D or hybrid |
| Phase 2 | `references/3d-technique-catalog.md` | 3D or hybrid |
| Phase 2 | `references/hybrid-technique-catalog.md` | 2D and 3D elements share a frame |
| Phase 2 or 4 | `references/animation-principles.md` | Characters, motion graphics, or motion that feels wrong |
| Phase 3 | `templates/animation-rendering-audit.md` | Creating the project audit |
| Phase 4 | `references/shader-and-material-catalog.md` | Writing shaders, noise or materials |
| Phase 5 | `references/visual-quality-checklist.md` | Frames exist to inspect; read Common plus your dimension |
| Phase 6 | `references/rendering-and-performance-guide.md` | Optimizing, or a tight real-time target |

**Open each file when its phase starts, not in advance.** During planning, leave the checklist and performance guide closed: the selection guide already covers budget and dependencies. In catalogues, run `grep -n '^## ' <file>` first and read only the sections that apply.

## Scale the process to the request

- **New animation or major visual change:** all seven phases.
- **Small edit** (timing, colour, one effect): inspect, then look the effect up in the catalogue before editing, for example `grep -in 'smoke' references/3d-technique-catalog.md references/shader-and-material-catalog.md`. This step is required even when the fix seems obvious. Change it, render the affected frames before and after, and update the matching audit rows. If the project has no audit, do not create one for a small edit; mention it only if useful.
- **Review only:** phases 1, 2 and 5, then report findings. Do not change code unless asked. Put the audit in your reply unless the user wants the file.
- **Optimization:** measure first, then phase 6, then re-check visually that nothing important was lost.

## Phase 1: Understand

Inspect the project before proposing anything: package files, engine or scene files, shaders, existing render loop, assets and any existing `ANIMATION_RENDERING_AUDIT.md`. Establish:

- Subject, visual style, animation stages (beats with times), duration, aspect ratio, output (live page, video, game, asset).
- **Dimension:**
  - *2D*: flat composition; sprites, vectors, or a fullscreen fragment shader with no scene depth.
  - *3D*: geometry or volumes seen through a camera with depth.
  - *Hybrid*: both in one frame, sharing depth, light or camera.
  - If unstated: a realistic physical object or environment defaults to 3D; logos, UI, icons, infographics and flat or cartoon styles default to 2D. The project's existing stack overrides both defaults.
- Rendering technology and target hardware, plus the frame budget (16.7 ms at 60 fps; offline renders have no such limit).

**Keep the existing stack.** Add or replace a renderer only for a concrete technical reason, and state it. For a new browser 3D project with no stated technology: Three.js by default; raw WebGL 2 when a single dependency-free file or a custom pipeline matters; WebGPU when compute-heavy simulation is needed, with a fallback.

Decide reasonable things yourself. Ask only when the answer changes the whole direction and cannot be inferred.

## Phase 2: Plan

1. Read the selection guide and the applicable catalogue sections.
2. Classify the candidates: **ESSENTIAL**, **RECOMMENDED**, **OPTIONAL**, **NOT APPLICABLE**, with a short reason for each important choice *and* each notable exclusion.
3. Look past the user's words: which missing effect would most improve this? Grounding (contact shadow, AO), light interaction, secondary motion and tone mapping are the usual gaps.
4. Note dependencies (soft particles need scene depth, bloom needs HDR, motion blur needs velocity) and pass order.
5. The catalogues are a floor, not a limit. If a better or newer technique fits, use it. Check current documentation whenever an API, version or browser capability is uncertain.

Show the user a short selection summary, then continue without waiting for approval unless they asked to approve it.

## Phase 3: Audit

Copy `templates/animation-rendering-audit.md` to `ANIMATION_RENDERING_AUDIT.md` in the **project** (the animation's own folder if the repository holds several projects). If one exists, update it. Fill in one row per relevant technique, using exactly these columns:

`| Technique | Dimension | Priority | Status | Implementation | Evidence |`

- Dimension: 2D, 3D, Hybrid, Cross-dimensional
- Priority: Essential, Recommended, Optional, Not applicable
- Status: Not evaluated, Planned, In progress, Implemented, Tested, Needs improvement, Not applicable

**Status must be earned.**
- *Implemented* means code that executes and affects the output. Name the file and function. A variable name, comment, import or unused function does not count.
- *Tested* means you saw its effect in rendered output. Evidence names what you looked at, such as "frame at 1.2 s" or "on/off comparison".

## Phase 4: Implement

- Keep geometry, animation, materials, shaders, particles, lighting and post-processing separable. In a tiny project that can mean clear sections in one file.
- Drive everything from one time value. A deterministic `renderAt(t)` makes any frame inspectable and offline video export exact. Step simulations at a fixed timestep.
- Put art-directable values (timing keys, colours, intensities, counts) in one place.
- Get large things right first: composition, silhouette, timing, main light. Detail and post-processing come after.
- Use the GPU where it clearly pays; avoid needless draw calls, passes and dependencies.
- Provide a fallback or clear message where a needed feature may be missing, and respect `prefers-reduced-motion` in web UI.

## Phase 5: Validate visually

Code inspection is not visual validation. Render and look:

1. Run it. Check for console, shader-compile and framebuffer errors.
2. Capture stills at every beat, including the first and last frames and the fastest action. For web work use a headless browser and a contact sheet; for engines or Blender, render frames.
3. **Open and look at the images**, at least one at full output resolution.
4. Check motion too: consecutive frames in a strip, or frame-to-frame difference values to find pops and stalls. Stills cannot prove smoothness.
5. Go through the matching checklist section. Compare against the request, then name the worst visible flaw.
6. Fix that flaw, re-render, repeat. Expect several rounds; the first render is rarely good enough. Stop when remaining flaws are minor and stated.
7. To confirm a subtle effect works, toggle it or view its buffer.

If you cannot render or view output here, say so explicitly, leave statuses at *Implemented*, and tell the user what to check. Never claim realism, smoothness or correctness you have not observed. Sound you cannot hear and hardware you cannot test are limitations to state.

## Phase 6: Optimize

Measure frame time before changing anything, then use the performance guide. Review draw calls, CPU and GPU time, particle counts, shader cost, overdraw, transparency sorting, texture and render-target memory, volumetrics, shadows and post passes. Offer Low, Medium, High and Ultra profiles or adaptive resolution when hardware varies. Cut what viewers will not notice first. A software renderer's frame time says nothing about a real GPU.

## Phase 7: Final audit

Update the project audit so it matches reality, and complete its summary: evaluated, selected, implemented, visually tested, incomplete, intentionally excluded, visual issues, performance issues, recommended improvements.

Then report briefly: what was made, where it is, what was verified and how, and what remains imperfect.

## Standing rules

- Review the applicable catalogue for every animation, even when no effects were requested. Never assume every technique is relevant.
- Never add an effect just to raise the count. If the user supplies a long technique list, implement what they ask for and say where an item does little.
- Effects interact: exposure changes bloom, fog hides shadows, transparency breaks depth of field. Re-check neighbours after each change.
- For photorealism, prefer physically plausible light, materials, scale and motion. For stylised work, prefer consistency with the style.
- Keep explanations short and spend the effort on the result.
