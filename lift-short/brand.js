// brand.js: the channel art of "Kissa 112". node render.mjs --story=brand (banner: --size=2560x1440, photo: --size=1600x1600); the pictures without captions are in clean/
import { THREE, V, toon, put, box, canvasMap, RIM, limb } from './engine/toon.js';
import { person } from './engine/people.js';
import { GLYPH, grille, torch, beam, lantern } from './engine/set.js';
import { spot, night, scared, stranger } from './shots.js';

const led = (c, t, x, y, d, r = 0.47) => { const w = t.length * 4 - 1; for (const lit of [0, 1]) [...t].forEach((ch, n) => [...GLYPH[ch]].forEach((b, i) => { if (+b !== lit) return; const px = x + (n * 4 + (i % 3) - (w - 1) / 2) * d, py = y + (Math.floor(i / 3) - 2) * d; if (lit) { const g = c.createRadialGradient(px, py, 0, px, py, d); g.addColorStop(0, 'rgba(255,40,20,.55)'); g.addColorStop(1, 'rgba(255,40,20,0)'); c.fillStyle = g; c.beginPath(); c.arc(px, py, d, 0, 7); c.fill(); } c.fillStyle = lit ? '#ff3322' : '#3a1210'; c.beginPath(); c.arc(px, py, d * (lit ? r : r * 0.85), 0, 7); c.fill(); if (lit) { c.fillStyle = '#ff8a6a'; c.beginPath(); c.arc(px - d * 0.1, py - d * 0.1, d * r * 0.42, 0, 7); c.fill(); } })); };
const board = (s, w, h, at, draw, px = 1500) => { const g = new THREE.Group(); s.add(g); g.position.set(...at); put(g, box(w + 0.05, h + 0.05, 0.07, 0, 0, -0.02), toon('#c9a24a'), { crease: 1 }); put(g, box(w + 0.015, h + 0.015, 0.02, 0, 0, 0.02), toon('#17100e'), { crease: 1 }); const map = canvasMap(px, Math.round((px * h) / w), draw); put(g, new THREE.PlaneGeometry(w, h).translate(0, 0, 0.0315), toon('#6a6a6a', { map, emissive: '#ffffff', emissiveMap: map, glow: 0.85 }), { line: false, cast: false }); return g; };
const plank = (g, x, y, z, len, a) => { const m = put(g, box(len, 0.13, 0.03), toon('#8a6238'), { crease: 1 }); m.position.set(x, y, z); m.rotation.z = a; };
const wall = (s) => { // the landing outside the lift: panels, the open shaft in the middle, two shut flats
  const back = toon('#4fa39a'), dark = toon('#33777a'), g = new THREE.Group(); s.add(g);
  for (const k of [-1, 1]) { put(g, box(2.6, 3.4, 0.1, k * 2.18, 1.6, -0.75), back, { crease: 1 }); put(g, box(2.6, 0.06, 0.05, k * 2.18, 0.92, -0.69), dark, { crease: 1 }); put(g, box(2.6, 0.9, 0.03, k * 2.18, 0.45, -0.69), dark, { crease: 1 });
    put(g, box(0.86, 2.1, 0.06, k * 1.95, 1.05, -0.68), toon('#5a4030'), { crease: 1 }); put(g, box(0.7, 1.94, 0.04, k * 1.95, 1.0, -0.65), toon('#3a2a24'), { crease: 1 }); plank(g, k * 1.95, 1.35, -0.6, 1.0, 0.5 * k); plank(g, k * 1.95, 1.3, -0.57, 1.0, -0.45 * k); }
  put(g, box(1.9, 0.5, 0.12, 0, 2.55, -0.74), back, { crease: 1 }); put(g, box(1.8, 3.2, 0.02, 0, 1.4, -1.6), toon('#0b0f1c'), { cast: false });
  { const m = canvasMap(400, 200, (c, w, h) => { c.fillStyle = '#c9a24a'; c.fillRect(0, 0, w, h); c.fillStyle = '#241812'; c.font = '800 150px Poppins'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('401', w / 2, h / 2 + 8); }); put(g, new THREE.PlaneGeometry(0.26, 0.13).translate(-1.95, 1.78, -0.62), toon('#ffffff', { map: m }), { crease: 1 }); }
  const q = new THREE.Group(); q.position.set(0, 0, -1.5); q.scale.set(1.22, 1.08, 1); s.add(q); grille(q, 0);
  put(s, new THREE.PlaneGeometry(9, 5).rotateX(-Math.PI / 2).translate(0, 0, 1), toon('#ffffff', { map: canvasMap(1800, 1000, (c, w, h) => { for (let i = 0; i < 18; i++) for (let j = 0; j < 10; j++) { c.fillStyle = (i + j) % 2 ? '#d9c9a4' : '#8d4a3a'; c.fillRect(i * 100, j * 100, 100, 100); } }) }));
};
const happy = { mouth: 'grin', pupil: 1, open: 1.02, brow: [0.35, 0.35] }, HAND = { skin: '#7f98a0', sleeve: '#232838', nail: '#2c2a30', thin: 0.9, long: 1.3 };

export const SHOTS = [
  { id: 'banner', bare: 1, make: (s) => {
    wall(s); night(s, 1.15); spot(s, [0.3, 3.2, 4.2], [0, 1.1, 0], '#ffe2b8', 26, 0.62, { soft: 0.7 }); const f = new THREE.PointLight('#ff7a4a', 0.7, 2.4, 1); f.position.set(0, 1.3, 0.75); s.add(f);
    board(s, 1.4, 0.54, [0, 1.25, 0.3], (c, w, h) => { c.fillStyle = '#160b0a'; c.fillRect(0, 0, w, h); c.textBaseline = 'middle'; c.textAlign = 'left'; c.font = '800 266px Poppins'; c.fillStyle = '#fff4dc'; c.fillText('KISSA', 40, h * 0.4); led(c, '112', 1200, h * 0.375, 51); c.textAlign = 'center'; c.font = '700 82px Poppins'; c.fillStyle = '#ffc93c'; c.fillText('Suspense kahaniyan. Asli safety.', w / 2, h * 0.83); });
    for (const x of [-0.55, 0.55]) put(s, limb([[x, 1.58, 0.28], [x, 3.2, 0.28]], [0.012, 0.012]), toon('#3a3f46'));
    stranger(s, [[0.42, 2.9, 0.2], [0.22, 2.3, 0.36], [0.09, 1.775, 0.42]], [-0.04, -1, -0.1], [0, -0.1, -1], [[0.12, 0.05, 0.08, 0.18], 0.1, 0.42], 1, 1.7, HAND);
    person(s, 'khanna', { at: [-1.18, 0.085, 0.0], yaw: 0.2, look: [0.2, 1.4, 3], face: happy });
    person(s, 'dadi', { at: [-0.94, -0.15, 0.42], yaw: 0.2, look: [0.2, 1.35, 4], face: happy });
    person(s, 'neha', { at: [1.17, 0.03, 0.0], yaw: -0.2, look: [-0.2, 1.4, 3], face: { ...happy, mw: 0.85 } });
    person(s, 'golu', { at: [0.93, 0.0, 0.45], yaw: -0.2, look: [0.15, 1.75, 1.5], face: { ...scared, pupil: 0.55, mouth: 'o', iris: [-0.45, 0.45], sweat: 2 } });
    return { eye: [0, 1.32, 7.2], look: [0, 1.3, 0], fov: 20.5, bloom: 0.45, vignette: 0.45 }; } },
  { id: 'photo', bare: 1, make: (s) => { // the sign fills the lower part, so that the name stays inside YouTube's circle
    put(s, box(5, 5, 0.1, 0, 1.3, -0.9), toon('#4fb3a6'), { crease: 1 }); for (const x of [-0.36, 0.36]) put(s, box(0.012, 5, 0.02, x, 1.3, -0.84), toon('#2f7f7c')); night(s, 1.3); spot(s, [0.5, 1.7, 3.4], [0, 1.0, 0], '#ffe6c0', 20, 0.6, { soft: 0.7 }); const f = new THREE.PointLight('#ff6a3a', 0.5, 1.2, 1); f.position.set(0, 0.8, 0.9); s.add(f);
    board(s, 1.0, 0.46, [0, 0.645, 0.36], (c, w, h) => { c.fillStyle = '#160b0a'; c.fillRect(0, 0, w, h); c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = '800 205px Poppins'; c.fillStyle = '#fff4dc'; c.fillText('KISSA', w / 2, h * 0.195); led(c, '112', w / 2, h * 0.525, 46, 0.52); });
    person(s, 'golu', { at: [0, 0, 0.1], yaw: 0, roll: -0.05, look: [0.45, 1.5, 1.6], face: { ...scared, pupil: 0.6, mouth: 'o', my: 0.04, iris: [0.35, 0.4] }, L: { to: [0.29, 0.885, 0.4], hand: 'grip', dir: [0, 0.3, 1], palm: [0, -1, 0.2] }, R: { to: [-0.29, 0.885, 0.4], hand: 'grip', dir: [0, 0.3, 1], palm: [0, -1, 0.2] } });
    stranger(s, [[0.75, 1.75, 0.1], [0.5, 1.45, 0.25], [0.3, 1.27, 0.36]], [-0.75, -0.6, 0.1], [0.3, -0.5, -0.6], [[0.25, 0.12, 0.15, 0.3], 0.15, 0.4], 1, 1.15, HAND);
    return { eye: [0, 0.92, 4], look: [0, 0.895, 0], fov: 12.9, bloom: 0.45, vignette: 0.4 }; } },
];
