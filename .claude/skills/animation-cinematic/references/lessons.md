# Lessons: symptom, cause, fix

Each of these cost at least one round on a real film.

## Fire and smoke

| You see | Cause | Fix |
|---|---|---|
| Mushroom caps on new flames | Heat switched on suddenly in still air | Ramp the source over about a third of a second and set `updraft` |
| Puffs and blobs, not tongues | Source noise changes too fast for the scale | Lower the noise rate (about 1 Hz for small flames), less `confine` |
| One solid wall of fire | One big source | Many small sources, each with its own ignition time and flicker |
| Straight columns that hide the subject | `burn` too low, sources too wide | Higher `burn`, thinner sources, more `confine`, a little sideways force |
| Flat, pale yellow shape | `gain` too high | Lower `gain`; colour should run from yellow centre to orange edge |
| Flame looks drawn | Painted shape instead of simulation | Simulate it, even a match |
| Blocky streaks in close-up | Voxels visible | `close=True`, smaller `dx` |
| Flame dies for no reason | Grid-scale ripple, or a helper variable overwriting a mask | The engine filters ripple; check your own names |
| Beads in fast smoke | Gust moves farther than the source per substep | Weaker gust, start smoke after it, more substeps |
| Wind never stops | No drag in the box | `drag=2..4` |
| Falling powder is a flat fog bank | Emitted as one band | Emit from each falling piece with `g.blobs`, use `cut` and `shade` |
| Powder stops in a straight line | It reached the side of the grid | Wider grid, weaker wind: a steady force keeps accelerating |
| Outlines of things that are gone show in the powder | Old depth plate | `c.use_depth` with a depth plate of the changed set |
| Hard foot under a flame | Source is a cut cylinder | Hide it behind geometry or thin the heat near its base |

## Light and picture

| You see | Cause | Fix |
|---|---|---|
| Logs burnt out but the place is black | Light falls with distance squared | Multiply the fire plates by a gentle rise with distance (up to x4-7 far away), as a bounce card would |
| Ripples or torn edges in a camera move | Warping by raw depth | The engine smooths it: raise `smooth`, lower `drift` |
| Smeared border | Move leaves the plate | Lower `drift`, raise `margin` |
| Jump when real frames meet plates | Different camera or light | Use `shot.plate_cam()` for both, cross-fade 6 frames |
| Sparks like drawn dashes | Too thick and long | Radius down, half-frame shutter (built in), fewer |
| Glow on things that should not burn | Burn mask by distance only | Limit it to the object's own region |
| Dark patches on wax or skin | Separate meshes break the inner glow | Make it one mesh |
| Snow on branches looks like felt or tents | Pads too thin, too smooth, too regular | Lumpy, uneven piles with bare gaps, blunt edges, branches at irregular heights |
| Snow turns violet in close-up | Scattering depth too large | A few millimetres; keep the colour ratio, shrink the scale |
| Broken snow looks like pebbles | Smooth cell walls | Warp the cells with noise, many sizes, little smoothing |
| Embers look like cracked tiles | Regular cell pattern | Distort the pattern with noise and break it up with a second one |

## Time

- A dense set (grass, straw, needles) costs 5-10x a simple one. Test one plate before promising a time.
- Rendering and simulating at once on the same cores makes both slow. Queue them.
- For nearly still animated spans, render every third frame and blend; simulate the fire on every frame.
- Resolution .8 with 28 samples looks the same as 1.0 with 64 behind depth of field and grain.
- A waiting command can time out while the render is fine: check the files, not the waiter.
