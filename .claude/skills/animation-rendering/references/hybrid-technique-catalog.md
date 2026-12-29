# Hybrid 2D + 3D Technique Catalogue

Read with the relevant sections of the 2D and 3D catalogues. Hybrid work fails at the seams, so shared depth, light, scale and colour come before extra effects.

Sections: Techniques, Integration Contract, Choosing an Approach, Pass Order, Common Failures.

## Techniques

| Technique | How it works | Use when / watch for | Cost |
|---|---|---|---|
| 2.5D Rendering | 3D scene with restricted camera or movement, or flat layers placed in 3D space | Side-scrollers, dioramas; keep the camera within the angles the art supports | L–M |
| 2D Sprites in 3D Environments | Textured quads placed in world space, depth tested | Stylised characters and props; alpha test so they write depth | L |
| Billboard Rendering | Rotate the quad to the camera: spherical (all axes) or cylindrical (upright) | Spherical for glows and puffs, cylindrical for characters and trees | L |
| Sprite Impostors | Pre-rendered views of a 3D object, chosen or blended by view angle (octahedral) | Distant trees and crowds; store normals and depth for relighting | L |
| Camera-Facing Particles | Instanced billboards, optionally stretched along velocity | Smoke, sparks, magic; add soft depth fading | L–M |
| 3D Lighting on 2D Objects | Use scene lights on sprites through normals or a simple ramp | Makes the character belong; at minimum match key colour and direction | M |
| 2D Effects in 3D Scenes | Flipbooks, drawn effects or decals in the world | Stylised explosions, impact lines; match frame rate on purpose | L |
| 3D Normal Maps for 2D Sprites | Hand-painted, generated or baked normals per frame | Dynamic lights over flat art; flip X when mirroring the sprite | L |
| 2D Overlays on 3D Scenes | UI, titles or drawn accents composited last | HUDs, annotations; normally after tone mapping so colours stay exact | L |
| Depth-Based Compositing | Compare or store depth so layers hide each other correctly | Whenever sprites and geometry overlap | L–M |
| Multi-Pass Rendering | Separate passes for depth, geometry, sprites and effects | Different resolution, style or post per group | M |
| Layered Compositing | Combine rendered layers in a set order with masks | Style separation, film-like control; premultiply everywhere | M |
| Screen-Space Effects | Shared outline, fog, grain, bloom or colour grade over everything | Strongest cheap unifier of mixed sources | M |
| Volumetric Effects Combined with 2D Sprites | March volumes against depth that includes sprites, or slot sprites into fog by depth | Characters inside fog, light shafts behind them | H |
| 3D Geometry with 2D Texture Animation | Flipbooks, scrolling or canvas textures on meshes | Screens, stylised water, painted fire, faces on 3D heads | L |

## Integration Contract

Settle these before building either half:

1. **Scale:** character height in world units; pixels per unit at the usual camera distance.
2. **Pivot:** the sprite origin at the feet, resting on the ground plane.
3. **Perspective:** the art's drawn eye level matches camera height; limit pitch and orbit.
4. **Light:** key direction, key colour and ambient colour shared by both.
5. **Depth:** which sprites write depth (alpha test or alpha-to-coverage) and which only read it.
6. **Frame rate:** animating the sprite on twos in a 60 fps world is a valid style, but its position must still move smoothly.
7. **Colour:** sprite textures decoded from sRGB, both halves through the same tone mapping, or the sprite deliberately excluded.
8. **Texel density:** similar sharpness on sprite and environment.

## Choosing an Approach

| Situation | Approach |
|---|---|
| Fixed or gently moving camera | One upright billboard, normal-mapped if lights move |
| Camera orbits | 4–8 drawn directions, or an impostor; otherwise model it in 3D |
| Character casts a shadow | Alpha-tested quad turned to the light in the shadow pass, or a simple proxy; at least a blob contact shadow |
| Must pass behind and in front of objects | World-space quad with depth test, never a flat overlay |
| Skeletal 2D (Spine, Rive) in 3D | Runtime mesh drawn in the scene, or rendered to a transparent texture on a quad |
| Flat graphic look throughout | Unlit sprites plus toon-shaded set with shared outline and palette |

## Pass Order

`shadow > opaque 3D > alpha-tested sprites (write depth) > AO and lighting resolve > transparent sprites and particles, back to front > volumetrics > post > tone mapping > UI overlays`

Exclude flat sprites from screen-space ambient occlusion if the quad's rectangle causes dark halos.

## Common Failures

| Symptom | Likely cause |
|---|---|
| Character floats or slides | Pivot not at the feet, no contact shadow, stride not matched to speed |
| Pasted-on look | Light, black level, grain or sharpness differ from the set |
| Dark or white fringe | Straight alpha filtered or blended as premultiplied, or the reverse |
| Sprite vanishes or flickers behind particles | Transparent sort order, or missing depth write |
| Sprite squashes from above | Cylindrical billboard with too much camera pitch |
| Lighting flips when it turns | Normal X not mirrored with the sprite |
| Feet cut into the ground | Billboard tilted; keep it upright or bias depth slightly |
