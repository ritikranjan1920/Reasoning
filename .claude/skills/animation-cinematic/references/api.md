# API

Contents: film.py, Fire, compose context, Sparks, kit geometry, kit materials, kit lights, units

`from cine.core import Cam, Fire, Light, Shot, flick, mix, ss` · `from cine.comp import Sparks, tex, NOISE, FBM`

## film.py

- `ss(a, b, x)` smoothstep 0..1; `mix(p, q, t)`; `flick(t_seconds, seed, rate)` about -1..1.
- `Cam(pos, target, lens_mm, w, h)`; z is up; `.project(points)` gives x, y, depth. Visible width = distance x 36 / lens.
- `Light(name, pos, radius, watts, color)`: one plate each. Radius softens shadows: about the flame's own size.
- `Shot(frames, cam, plate_frame, lights, focus, fstop, drift=.4, margin=1.10, smooth=55, animated=False)`
  - `cam(f)` is the planned move. The plate is taken at `plate_frame` (use the middle frame); `drift` is how much of the move is used.
  - `margin` is spare picture around the plate. `composite.py` warns when a move leaves it.
  - `smooth` (px): blur of the depth that drives parallax. Raise it if straight edges bend, lower the drift if objects ripple.
  - `fstop` depends on units: about 1.4-2.8 in metres, .1-.3 when 1 unit is 1 cm.
- Plates per shot: `depth`, one per light, then `EXTRA_PASSES` (default `['moon', 'ember']`).

## Fire

`Fire(n=(nz, ny, nx), dx, org=(x0, y0, z0), frames, source, burn, buoy, confine, substeps, prerun, force, smoke, smoke_source, smoke_decay, lift, drag, updraft, logs, noise, seed)`

`source(t, g)` returns heat on the grid: `g.X g.Y g.Z g.R` (distance from the z axis), `g.dx`, `g.noise(t, 0|1, rate)`. `g.skin(logs)` is a thin shell on log capsules: cache it, multiply by noise and add it to the bed so flames wrap the wood. Give edges about 2.5 cells of softness: `np.clip((radius - r) / (2.5*g.dx) + .5, 0, 1)`.

Starting points that worked:

| Fire | units | dx | grid nz,ny,nx | burn | buoy | confine | substeps | notes |
|---|---|---|---|---|---|---|---|---|
| candle | cm | .045 | 176,100,132 | 17 | 520 | .06 | 4 | source radius .235 |
| match flame | cm | .030 | 132,84,150 | 18.5 | 520 | .05 | 4 | source follows the head, stretches along the char |
| ignition flare | cm | .030 | same | 10 | 520 | .12 | 4 | heat up to 1.6, radius x2, outward force about 1500 near the head |
| straw, tinder | m | .0023 | 144,144,144 | 7.6 | 12 | .45 | 2 | about 30 small sources, each igniting in turn; updraft (.42, .12, .03) |
| campfire | m | .0095 | 208,116,116 | 1.75 | 8 | .36 | 3 | bed plus skin of the logs, times noise; logs as capsules |

Falling powder (metres, real time): `source` returning zeros, `smoke_source` built with `g.blobs(centers, radii, amounts)` on each falling piece, `buoy=9.8, lift=-.3, confine=.6, smoke_decay=.25, drag=.7`. For slow motion at speed k, multiply gravity by k squared.

Height is about rise speed / `burn`: too tall, raise `burn`; too short, lower it. `prerun` lets the fire settle before frame 0. Memory and time grow with nz x ny x nx; stay under about 4 million cells.

## compose(c, f)

Start with `c.begin(f)`, finish with `return c.grade(im, exposure)`. Between them everything is linear light.

- `c.mix(flame=.8, moon=.5, ember=.4)` weighted sum of plates (plate size); `c.plate('moon')` one plate.
- `c.real()` the real Blender frame of an animated shot (view size, so no `to_view`); frames skipped with `--step` are blended.
- `c.points()` world position per plate pixel: burn masks (`distance < radius(t)` plus noise), fog by depth, lifting far areas.
- `c.to_view(im, haze)` plate to this frame's camera. Do all plate work before it, all view work after it.
- `c.haze(base, width, height, px)` heat shimmer offsets; 1.5-3 px is plenty.
- `c.brightness(fire, i)` flame volume, about 1 at its fullest.
- `c.fire(im, name, i, gain, smoke, close, ramp, lit, amb, cover)`: `gain` about 4 / flame thickness in units (candle 8.5, campfire 6-12, tinder 45); `close=True` for close-ups; `cover=.3` stops things showing through a bright flame; `lit` and `amb` colour the smoke by the fire and by the night. For powder in daylight: `gain=0, lit=(0,0,0), amb=(1.1,1.,.92), shade=1.3, cut=.05`, `smoke` about 3-4.
- `c.use_depth('depth_after', mask)` lets powder and sparks meet a second depth plate where the set has changed.
- `c.glow(point, radius, colour)`; `c.t`, `c.cam`, `c.depth`, `c.XX`, `c.YY`, `c.W`, `c.H`; `c.store` dict to cache things between frames.
- `tex(FBM, x, y)` and `tex(NOISE[0..4], x, y)`: tiling noise in pixels, about -2..2, for mist, burn edges and embers.

Custom passes: list them in `EXTRA_PASSES`; `build()` sees the name and adds that light itself. Any name starting with `depth` is rendered as distances.

Changing a surface over time (burning): render the light plates twice, with a second pass name such as `flame_burnt` that `build()` recognises, and blend them with a growing mask; add a thin glowing line where the mask's edge is. A pass with a custom name must place its own light in `build()`.

## Sparks

`Sparks(frames, spawn, fps, rise, drag, turb, freq, floor, sub, seed, warm)`, then `im += sp.draw(f, c.cam, c.depth, gain, color)` (`color` for snow, dust or rain; embers without it). Build it once and keep it in `c.store`. `spawn(f, rng, sub)` returns positions, velocities, lifetimes (s) and radii. Radii: about .001-.002 m at a campfire. `warm=50` starts with sparks already in the air.

## kit (set.py)

Geometry: `obj(mesh, loc, rot, scale)` (reuse a mesh to instance it) · `mesh(name, V, F, mat)` · `lathe(profile, n, wobble)` · `tube(points, radii, n)` · `box(...)` · `log(p, q, r, bark, cut)` · `rocks(mat)` · `grass(mat)` · `pines(mat)` · `terrain(height_fn, mat, size)` · `join(parts)` · `fractal(x, y, z)` · `kit.rng`.

Materials: `wood(name, size, dark, light)` · `bark(name, size, char=(inner, outer))` · `cut_wood` · `stone` · `soil` · `cloth(name, size, a, b)` · `wax(name, size)` · `toned(name, kit.GRASS | kit.PINE | kit.STRAW)`. `size` is the object's rough size in scene units; textures scale with it.
Own materials: `m = kit.Mat('x')`, then `m.noise`, `m.cells`, `m.ramp`, `m.blend`, `m.math`, `m.bump`, `m.displace`, and `m.base(colour, rough, spec, metal)`. `m.emit(colour, strength)` only glows in the `ember` plate.

Lights: `point`, `area`, `moon(...)`, `world(colour, strength)`. Lights in `SHOTS` are added for you.

## Units

Pick units so the subject is 1-100 units: centimetres for macro, metres for places. Light power scales with distance squared, buoyancy with length (9 in metres is about 500-900 in centimetres).
