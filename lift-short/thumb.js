// thumb.js: the cover of the lift Short. node render.mjs --story=thumb (tall: --size=1080x1920, wide: --size=1920x1080), then python3 thumb.py folder
import { THREE, RIM } from './engine/toon.js';
import { person } from './engine/people.js';
import { lift, grille } from './engine/set.js';
import { spot, lamp, night, scared, boxOf } from './shots.js';
const scene = (s, wide) => { const x = wide ? 0.0 : 0;
  lift(s, { hide: ['gate', 'front'], building: false, lamp: 0.7, sticker: false }); lamp(s, 0.55, '#dff0ea'); spot(s, [0.5, 1.9, 3.6], [0.15, 1.2, 0.2], '#fff0d8', 16, 0.5, { soft: 0.7, shadow: false }); const r = new THREE.PointLight('#ff4a2a', 0.8, 2.2, 1); r.position.set(-0.7, 1.0, 1.2); s.add(r);
  const o = 0.66, gx = -0.72 + 1.44 + (0.3 - 1.44) * o + 0.02; grille(s, o);
  person(s, 'khanna', { at: [-0.36 + x, 0, 0.12], yaw: 0.2, lean: [0.06, 0], look: [0.1, 1.45, 2.2], face: { mouth: 'grin', open: 1.05, brow: [0.4, 0.6], iris: [0.3, 0] }, L: { to: [gx, 1.12, 0.74], hand: 'grip', dir: [0.1, 0.35, 0.8], palm: [-0.9, 0, 0.2] } });
  person(s, 'neha', { at: [wide ? 0.44 : 0.36, 0.05, 0.0], yaw: -0.2, look: [0.05, 1.3, 1.6], face: { ...scared, mouth: 'scream', pupil: 0.6, brow: [0.8, -0.4], sweat: 3, iris: [-0.35, -0.1] }, R: { to: [0.16, 1.2, 0.5], hand: 'open', dir: [-0.5, 0.8, 0.3], palm: [-0.4, 0, 1] } });
  person(s, 'golu', { at: [0.2, -0.05, 0.46], yaw: 0.0, look: [0.1, 1.2, 3], face: { ...scared, mouth: 'o', pupil: 0.55, sweat: 2, iris: [0, 0.1] } }); };
export const SHOTS = [
  { id: 'tall', bare: 1, make: (s) => { scene(s, 0); return { eye: [0.03, 1.12, 3.0], look: [0.03, 1.27, 0], fov: 36, bloom: 0.4, vignette: 0.7 }; } },
  { id: 'wide', bare: 1, make: (s) => { scene(s, 1); return { eye: [0.1, 1.25, 3.0], look: [0.5, 1.27, 0], fov: 22.5, bloom: 0.4, vignette: 0.7 }; } },
];
