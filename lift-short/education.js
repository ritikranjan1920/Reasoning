// education.js: the frames of stories/lift-education.md. Until the reveal the hand is a kind neighbour: warm light, khaki sleeve, no red look.
import { RIM, THREE, V, toon, put, box, limb, grid, canvasMap, egg, hash } from './engine/toon.js';
import { person, hand, aim } from './engine/people.js';
import { lift, laddoo, phone, torch, beam, lantern } from './engine/set.js';
import { SHOTS as OLD, spot, lamp, night, boxOf, scared, stranger, Q1, Q2 } from './shots.js';

const old = (i) => OLD.find((x) => x.id.startsWith(i)), again = (i, id, more) => ({ ...old(i), look: undefined, card: undefined, ...more, id });
export const FRIEND = { skin: '#d39a6c', sleeve: '#a98d55', nail: '#efc9a8', thin: 1.0, long: 1.05 };
export const friend = (s, pts, dir, palm, kind, side = 1, k = 1.45) => stranger(s, pts, dir, palm, kind, side, k, FRIEND);
export const glad = { open: 1, brow: [0.35, 0.35], mouth: 'grin' };
export const warm = (s, k = 1) => { s.add(new THREE.HemisphereLight('#a9b0cf', '#5a4038', 0.62)); RIM.value.set(0.5, 0.34, 0.16); spot(s, [0.35, 3.0, 2.3], [0.0, 1.1, 0.1], '#ffdfb4', 12 * k, 0.66, { soft: 0.6 }); const f = new THREE.PointLight('#fff0dc', 0.7 * k, 0, 1); f.position.set(0.3, 1.9, 2.2); s.add(f); };
/** the four of them, seen from the gate */
function crew(s, look, f, { arms = {}, light = true, golu = [-0.2, 0, 0.34] } = {}) {
  person(s, 'dadi', { at: [-0.47, 0, -0.22], yaw: 0.35, look, face: f.dadi, ...(arms.dadi || {}) });
  person(s, 'neha', { at: [-0.01, 0, -0.1], yaw: 0.08, look, face: f.neha, ...(arms.neha || {}) });
  person(s, 'golu', { at: golu, yaw: 0.3, look, face: f.golu, ...(arms.golu || (light ? { L: { to: [golu[0] + 0.2, 0.8, golu[2] + 0.15], hand: 'grip', dir: [0.1, 0.8, 0.5], palm: [-0.6, -0.3, 0] } } : {})) });
  if (light && !arms.golu) torch(s, [golu[0] + 0.19, 0.89, golu[2] + 0.2], [0.12, 0.75, 0.5]);
  person(s, 'khanna', { at: [0.5, 0, -0.08], yaw: -0.25, look, face: f.khanna, ...(arms.khanna || {}) });
}
/** the shaft cut open, from the side */
export function cutaway(s, f4, faces, dark) {
  const L = lift(s, { hide: ['right', 'gate'], side: true, f4, lamp: dark ? 0 : 1 }), g = L.building, d = f4 - 1.3; if (dark) { night(s, 1.5); const p = new THREE.PointLight('#ffd9a0', 1.0, 2.5, 1); p.position.set(0.5, 1.2, 0.2); s.add(p); } else { lamp(s, 1.15); s.add(new THREE.HemisphereLight('#4a62b0', '#141226', 0.75)); }
  const stone = toon('#4e5272'), cut = toon('#8a8494'); put(g, box(0.1, 12, 6.8, -1.0, -2, 2), toon('#3b3f5e'), { crease: 1 }); put(g, box(1.95, 12, 0.2, 0, -2, -1.32), stone, { crease: 1 });
  put(g, box(1.9, 0.24, 5, 0, -3.12, 3.55), cut, { crease: 1 }); put(g, box(1.9, 0.2, 5, 0, -0.35, 3.65), cut, { crease: 1 }); put(g, box(1.9, 3, 0.2, 0, -4.7, 1.06), toon('#7a4a3e'), { crease: 1 }); put(g, box(1.9, 0.7, 0.2, 0, -0.7, 1.06), toon('#7a4a3e'), { crease: 1 });
  if (!dark) spot(s, [0.3, 0.75 + d, 1.9], [0, -1.8 + d, 1.7], '#ffc56e', 16, 1.25); spot(s, [1.5, 3.8 + d, 3.8], [-0.3, 1.2 + d, 2.2], '#6f8dff', 14, 0.6);
  for (const [n, y, c] of [['4', 2.35, '#93a8e8'], ['3', -0.35, '#ffd27a']]) put(g, new THREE.PlaneGeometry(0.62, 0.62).rotateY(Math.PI / 2).translate(-0.93, y - 1.3, 1.72), toon('#ffffff', { transparent: true, map: canvasMap(256, 256, (x) => { x.font = '800 230px Poppins'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = c; x.fillText(n, 128, 140); }), emissive: c, glow: 0.18 }), { line: false, cast: false });
  for (const x of [-0.12, 0, 0.12]) put(s, limb([[x, 2.3, 0], [x, 8, 0]], [0.016, 0.016], { n: 4 }), toon('#2a2c34')); put(s, box(1.5, 0.1, 0.16, 0, 2.36, 0), toon('#59616b'), { crease: 1 }); put(s, box(0.08, 14, 0.07, 0, 0, -1.13), toon('#6f7a88'), { crease: 1 });
  if (!faces) return g;
  person(s, 'khanna', { at: [0.25, 0, 0.45], yaw: 0.35, look: [0.9, 1.5, -1.2], face: faces.khanna }); person(s, 'neha', { at: [0.05, 0, -0.1], yaw: 0.7, look: [0.9, 1.4, 0.9], face: faces.neha }); person(s, 'golu', { at: [0.4, 0, -0.25], yaw: 1.0, look: [1.5, 1.0, 0.6], face: faces.golu }); person(s, 'dadi', { at: [-0.05, 0, -0.55], yaw: 0.9, face: faces.dadi });
}
const worry = { ...scared, mouth: 'wavy' };

export const SHOTS = [
again('01', '01-lift-ruk-gayi', {}),
again('02', '02-gate-khol-ke', { say: 'Do floor ke beech phas gaye. Gate khol ke nikalte hain.' }),
{ id: '03-ruki-hai-band-nahi', who: 'Neha', say: 'Nahi uncle! Lift ruki hai, band nahi hui.', box: Q1, card: ['1', 'GATE MAT KHOLO'], make(s) {
  lift(s, { hide: ['back'], open: 0.92 }); lamp(s, 0.95); spot(s, [0.5, 3.7, 4.8], [0, 1.3, 1.3], '#7fa0ff', 16, 0.7); const f = new THREE.PointLight('#fff0d8', 0.9, 0, 1); f.position.set(-0.3, 1.6, -1.4); s.add(f);
  person(s, 'neha', { at: [-0.08, 0, 0.5], yaw: Math.PI + 0.15, look: [0.25, 1.4, -1.0], face: { open: 1, brow: [-0.75, 0.3], mouth: 'talk', iris: [0, 0] }, L: { to: [-0.6, 1.22, 0.62], hand: 'open', dir: [-0.7, 0.6, 0], palm: [0, 0, -1] }, R: { to: [0.52, 1.2, 0.56], hand: 'open', dir: [0.6, 0.7, -0.1], palm: [0, 0, -1] } });
  person(s, 'khanna', { at: [0.5, 0, -0.42], yaw: -0.45, look: [-0.2, 1.45, 0.6], face: { mouth: 'flat', brow: [-0.3, 0.6] }, R: { to: [0.28, 1.1, -0.02], hand: 'open', dir: [-0.3, 0.8, 0.5], palm: [0, 1, 0.3] } });
  person(s, 'golu', { at: [-0.62, 0, -0.55], yaw: 0.5, look: [0, 1.3, 0.5], face: worry });
  return { eye: [0.0, 1.55, -2.2], look: [-0.03, 1.35, 1], fov: 46, bloom: 0.3, cut: 3.2 }; } },
{ id: '04-kabhi-bhi-chal-sakti', who: 'Neha', say: 'Kabhi bhi chal sakti hai.', box: Q1, make(s) { cutaway(s, 1.3, { khanna: { mouth: 'flat', brow: [-0.3, 0.5] }, neha: { mouth: 'talk', brow: [0.4, 0] }, golu: worry, dadi: worry }); return { eye: [6.6, 1.5, 0.75], look: [0, 0.45, 0.5], fov: 50, bloom: 0.4, vignette: 0.75, marks: 1 }; } },
again('06', '05-alarm', {}),
{ ...again('07', '06-hawa-aati-hai', { who: 'Neha', say: 'Lift mein hawa aati hai, Dadi. Baith jaiye.', card: ['2', 'HAWA AATI HAI, SHAANT RAHO'] }), breeze: 1 },
again('08', '07-helpline-number', { say: 'Didi, helpline number!' }),
again('09', '08-kaunsa-floor', { say: 'Lift teen aur chaar ke beech hai. Chaar log hain.', card: ['3', 'KAUNSA FLOOR, KITNE LOG'] }),
{ id: '09-ghabrao-mat', who: 'Bhaiya', say: 'Arre, ghabrao mat. Main yahin upar rehta hoon.', box: Q1, make(s) {
  lift(s, { hide: ['gate'], building: false, lamp: 0 }); warm(s, 0.85); beam(s, [0.35, 2.55, 1.7], [0.0, 0.7, 0.2], 0.1, 0.75, '#ffb95e', 0.16);
  const h = { open: 1.05, brow: [0.8, 0.2], iris: [0.1, 0.55] }; crew(s, [0.25, 2.3, 1.6], { dadi: { ...h, mouth: 'o' }, neha: { ...h, mouth: 'o', mw: 0.8 }, golu: { ...h, mouth: 'grin' }, khanna: { ...h, mouth: 'grin', mw: 0.8 } });
  return { eye: [0.03, 1.2, 2.95], look: [0.03, 1.46, 0], fov: 43, bloom: 0.6, vignette: 0.75 }; } },
{ id: '10-haath-do', who: 'Bhaiya', say: 'Haath do, sabko nikaal deta hoon.', box: Q1, cap: 200, make(s) {
  lift(s, { hide: ['gate'], building: false, lamp: 0 }); warm(s, 1); friend(s, [[0.62, 2.9, 1.85], [0.42, 2.2, 1.6], [0.17, 1.74, 1.33]], [-0.2, -0.95, -0.2], [-0.25, 0.2, -1], 'open', 1, 1.75);
  const h = { ...glad, iris: [0.1, 0.5] }; crew(s, [0.15, 1.8, 1.15], { dadi: { ...h, brow: [0.8, 0.2] }, neha: { ...h, mw: 0.8 }, golu: h, khanna: { ...h, mw: 0.9 } }, { arms: { dadi: { L: { to: [-0.37, 0.98, 0.06], hand: 'flat', dir: [0, 1, 0.1], palm: [-1, 0, 0] }, R: { to: [-0.41, 0.98, 0.06], hand: 'flat', dir: [0, 1, 0.1], palm: [1, 0, 0] } } } });
  return { eye: [0.03, 1.2, 2.95], look: [0.03, 1.46, 0], fov: 43, bloom: 0.6, vignette: 0.7 }; } },
{ id: '11-chai-peene-aana', who: 'Bhaiya', say: 'Chaar sau ek. Kabhi chai peene aana, beta.', box: Q1, cap: 190, make(s) {
  lift(s, { hide: ['gate'], building: false, lamp: 0 }); warm(s, 1); friend(s, [[0.68, 2.7, 1.5], [0.47, 2.2, 1.2], [0.25, 1.83, 0.95]], [-0.45, -0.85, -0.1], [-0.2, 0.15, 1], 'open', -1, 1.55);
  person(s, 'dadi', { at: [-0.5, 0, -0.4], yaw: 0.4, look: [0.3, 1.8, 0.8], face: { ...glad, iris: [0.2, 0.4] } }); person(s, 'neha', { at: [0.4, 0, -0.35], yaw: -0.25, look: [0.1, 1.75, 0.95], face: { ...glad, mw: 0.8, iris: [-0.2, 0.4] } }); person(s, 'khanna', { at: [-0.12, 0, -0.52], yaw: 0.1, look: [0.3, 1.8, 0.9], face: { ...glad, iris: [0.2, 0.4] } });
  person(s, 'golu', { at: [-0.08, 0, 0.45], yaw: 0.25, look: [0.36, 1.85, 0.95], face: { ...glad, iris: [0.2, 0.5], brow: [0.5, 0.6] }, R: { to: [-0.3, 1.13, 0.55], hand: 'open', dir: [-0.25, 1, 0.1], palm: [0.2, 0, 1] }, L: { to: [0.11, 0.8, 0.6], hand: 'grip', dir: [0.15, 0.8, 0.3], palm: [-0.6, -0.3, 0] } }); torch(s, [0.1, 0.89, 0.64], [0.25, 0.8, 0.2]);
  return { eye: [-0.08, 1.2, 2.7], look: [0.02, 1.42, 0.1], fov: 44, bloom: 0.6, vignette: 0.7 }; } },
{ id: '12-pehle-main', who: 'Khanna', say: 'Pehle main! Yeh dabba pakdo.', box: Q1, cap: 150, make(s) {
  lift(s, { open: 0.95, lamp: 0 }); night(s, 1.0); const w = new THREE.PointLight('#ffe6c4', 0.9, 3, 1); w.position.set(-0.3, 1.3, 0.35); s.add(w); lantern(s, [-0.27, 1.44, 1.36], 1.35, 0.7); const w2 = new THREE.PointLight('#fff0dc', 1.1, 3, 1); w2.position.set(0.1, 2.1, 2.2); s.add(w2);
  person(s, 'khanna', { at: [0.02, 0.24, 0.5], yaw: 0.05, lean: [0.17, 0], look: [0.3, 2.05, 2.0], face: { mouth: 'grin', open: 1.05, brow: [0.5, 0.7], iris: [0.25, 0.35], shine: 0.2 }, L: { to: [0.21, 1.4, 1.1], hand: 'hold', dir: [-0.35, 0.1, 0.9], palm: [-0.9, 0, -0.2] }, R: { to: [-0.15, 1.4, 1.1], hand: 'hold', dir: [0.35, 0.1, 0.9], palm: [0.9, 0, -0.2] } }); boxOf(s, [0.03, 1.355, 1.32], [0, 0.08, 0]);
  person(s, 'neha', { at: [-0.5, 0.08, -0.05], yaw: 0.6, look: [0.0, 1.55, 1.1], face: { open: 1.05, brow: [0.7, -0.2], mouth: 'o', iris: [0.3, 0] } });
  friend(s, [[0.9, 2.65, 2.9], [0.58, 2.2, 2.2], [0.27, 1.88, 1.7]], [-0.5, -0.45, -0.7], [0.35, -0.9, 0.2], 'open', 1, 1.35);
  return { eye: [0.0, 2.15, 3.05], look: [0.02, 1.68, 0.6], fov: 43, bloom: 0.5, vignette: 0.65 }; } },
again('12', '13-uncle-ruko', { say: 'Uncle, RUKO!', look: 'laal' }),
again('13', '14-mera-sar-hota', { say: 'Yahan mera sar hota.' }),
{ id: '15-wait-karenge', who: 'Neha', say: 'Bhaiya, hum mechanic ka wait karenge.', box: Q2, make(s) {
  lift(s, { open: 0.12, building: false, lamp: 0.7 }); lamp(s, 0.95);
  person(s, 'neha', { at: [0.1, 0, 0.34], yaw: 0.12, look: [0.12, 1.75, 2.2], face: { open: 1, mouth: 'talk', brow: [0.45, 0.25], iris: [0, 0.4] }, L: { to: [0.56, 1.05, 0.72], hand: 'grip', dir: [0.1, 0.35, 0.8], palm: [-0.9, 0, 0.2] } });
  person(s, 'khanna', { at: [-0.45, 0, -0.18], yaw: 0.3, look: [0.1, 1.4, 1], face: { ...scared, mouth: 'wavy', sweat: 3, iris: [0.3, 0] } }); person(s, 'golu', { at: [-0.23, 0, 0.3], yaw: 0.25, look: [0.12, 1.7, 1.6], face: { mouth: 'flat', bend: -0.03, brow: [0.5, 0.2], iris: [0.2, 0.4] } }); person(s, 'dadi', { at: [0.5, 0, -0.3], yaw: -0.2, face: { mouth: 'flat', bend: -0.04, brow: [0.6, 0] } });
  return { eye: [-0.05, 1.36, 2.85], look: [0.0, 1.16, 0.3], fov: 41 }; } },
{ id: '16-main-yahin-hoon', who: 'Bhaiya', say: 'Theek hai beta. Main yahin hoon.', box: Q2, make(s) {
  lift(s, { hide: ['back'], open: 0, f4: 1.6, lamp: 0.5 }); lamp(s, 0.55); lantern(s, [-0.36, 1.77, 1.3], 1.5, 1.5); spot(s, [-0.3, 2.9, 3.4], [0, 1.9, 1.2], '#ffc77a', 14, 0.6); friend(s, [[0.75, 2.0, 2.4], [0.45, 1.86, 1.75], [0.22, 1.78, 1.28]], [-0.12, 0.85, -0.35], [-0.1, 0.35, -1], 'open', -1, 1.55);
  person(s, 'neha', { at: [0.42, 0, -0.35], yaw: 0.0, look: [0.1, 1.9, 1.2], face: {} }); person(s, 'golu', { at: [-0.3, 0, -0.2], yaw: 0.1, look: [0.1, 1.9, 1.2], face: {}, R: { to: [-0.52, 1.12, 0.0], hand: 'open', dir: [-0.2, 1, 0], palm: [0, 0, 1] } });
  return { eye: [0.0, 1.36, -1.55], look: [0.0, 1.55, 0.9], fov: 44, vignette: 0.7, bloom: 0.6 }; } },
{ id: '17-power-band', who: 'Mechanic', say: 'Pehle power band, phir gate. Ab lift nahi hilegi.', list: ['GATE MAT KHOLO', 'SHAANT RAHO', 'FLOOR AUR LOG BATAO', 'MECHANIC NIKALEGA'], cap: 60, make(s) {
  lift(s, { hide: ['gate'], building: false, lamp: 0 }); warm(s, 1.05);
  const h = { ...glad, iris: [0, 0] }; person(s, 'dadi', { at: [-0.47, 0, -0.3], yaw: 0.4, look: [0.1, 1.4, 0.9], face: { ...h, brow: [0.7, 0.2] } }); person(s, 'khanna', { at: [0.52, 0, -0.25], yaw: -0.4, look: [0.05, 1.4, 0.9], face: { ...h, mw: 0.85 } }); person(s, 'golu', { at: [-0.25, 0, 0.28], yaw: 0.5, look: [0.15, 1.35, 0.6], face: { ...h, iris: [0.2, 0.3] } });
  person(s, 'neha', { at: [0.08, 0, 0.12], yaw: -0.05, look: [0.2, 1.35, 2], roll: 0.05, face: { ...h, mw: 0.85, iris: [0.15, 0] }, L: { to: [0.33, 1.17, 0.22], hand: 'hold', dir: [-0.12, 0.95, -0.1], palm: [-1, 0, 0.25] } }); phone(s, [0.3, 1.29, 0.22], [-0.08, 1, -0.04], [-1, 0, 0.35]);
  return { eye: [0.03, 1.3, 2.75], look: [0.05, 1.42, 0], fov: 45, bloom: 0.5, vignette: 0.65 }; } },
{ id: '18-chautha-floor-band', who: 'Mechanic', say: '401? Madam, chautha floor toh chhe mahine se band hai.', box: Q2, make(s) {
  lift(s, { hide: ['front', 'gate'], building: false, lamp: 0 }); night(s, 1.1); spot(s, [0.35, 3.0, 2.0], [0.0, 1.2, 0.1], '#ffc77a', 6, 0.6, { soft: 0.6 }); const b = new THREE.PointLight('#8fcfff', 0.45, 1.6, 1.2); b.position.set(0.24, 1.3, 0.62); s.add(b); const f = new THREE.PointLight('#c9d4ff', 0.8, 0, 1); f.position.set(-0.4, 1.5, 1.8); s.add(f);
  person(s, 'dadi', { at: [-0.47, 0, -0.35], yaw: 0.4, look: [0.0, 1.4, 0.8], face: { ...glad, brow: [0.6, 0.2] } }); person(s, 'khanna', { at: [0.52, 0, -0.35], yaw: -0.4, look: [0, 1.4, 0.8], face: { ...glad, mw: 0.8 } });
  person(s, 'neha', { at: [0.04, 0, 0.18], yaw: 0.0, look: [0.02, 1.36, 2.5], face: { ...scared, pupil: 0.6, open: 1.1, mouth: 'flat', bend: -0.02, brow: [1.0, -0.4], iris: [0.0, 0.0], sweat: 3, shine: 0.2 }, L: { to: [0.3, 1.17, 0.29], hand: 'hold', dir: [-0.12, 0.95, -0.12], palm: [-1, 0, 0.25] } }); phone(s, [0.27, 1.29, 0.29], [-0.08, 1, -0.05], [-1, 0, 0.35]);
  return { eye: [0.05, 1.36, 1.72], look: [0.04, 1.36, 0.1], fov: 40, roll: -0.04, vignette: 0.85 }; } },
{ id: '19-power-band-hai-na', look: 'laal', who: 'Golu', say: 'Didi... power band hai na?', box: Q2, cap: 170, floor: '4', make(s) {
  lift(s, { hide: ['front', 'gate', 'left', 'back'], building: false, sticker: false, floor: '4', lamp: 0 }); night(s, 1.6); spot(s, [-0.4, 2.2, 1.6], [0.7, 1.2, 0.2], '#c9d8ff', 7, 0.7); const r = new THREE.PointLight('#ff4a35', 0.5, 0.9, 1); r.position.set(0.62, 1.42, 0.34); s.add(r);
  person(s, 'golu', { at: [0.22, 0, 0.02], yaw: 0.5, look: [-0.6, 1.3, 1.15], face: { ...scared, pupil: 0.6, mouth: 'talk', iris: [-0.2, 0.15], sweat: 2 }, L: { to: [0.6, 1.12, 0.33], hand: 'point', dir: [0.7, 0.75, 0], palm: [0, -0.6, 0.6] } }); person(s, 'neha', { at: [0.1, 0, -0.52], yaw: 0.6, look: [0.78, 1.42, 0.34], face: { ...scared, pupil: 0.62, mouth: 'o', iris: [0.4, 0.1] } });
  return { eye: [-0.62, 1.28, 1.25], look: [0.54, 1.18, 0.09], fov: 51, vignette: 0.7 }; } },
{ id: '20-upar-kyun', look: 'laal', who: 'Golu', say: 'Toh lift upar kyun ja rahi hai?', box: Q2, floor: '4', up: 1, make(s) { const f = { ...scared, pupil: 0.6, mouth: 'o' }; cutaway(s, 0.62, { khanna: f, neha: f, golu: { ...f, mouth: 'talk' }, dadi: f }, true); return { eye: [6.6, 1.5, 0.75], look: [0, 0.6, 0.5], fov: 50, vignette: 0.6, exposure: 1.25, up: 1 }; } },
{ id: '21-chai-ban-gayi', look: 'laal', who: 'Bhaiya', say: 'Aa gaye? Chai ban gayi hai.', box: Q2, floor: '4', make(s) {
  lift(s, { hide: ['back'], open: 0.72, f4: 0, lamp: 0, floor: '4', planks: false }); night(s, 0.9);
  put(s, new THREE.PlaneGeometry(0.95, 2.05).rotateY(Math.PI).translate(0, 1.03, 5.33), toon('#fff1cf', { emissive: '#fff1cf', glow: 1.5 }), { cast: false }); spot(s, [0, 1.9, 5.2], [0, 0.9, 1.2], '#ffe0a8', 40, 0.55); const rim = new THREE.PointLight('#ffe9c4', 0.9, 2.2, 1); rim.position.set(0.55, 1.9, 1.95); s.add(rim);
  const cloth = toon('#4a4232', { rim: 1.8 }), dark = toon('#1c1814', { rim: 1.8 }); // a man in the doorway: a shape, a tray, no face
  put(s, grid(48, 30, (u, v) => { const a = u * Math.PI * 2, y = 0.05 + 1.27 * v, w = v > 0.9 ? 0.2 * (1 - (v - 0.9) * 7) : 0.19 + 0.03 * Math.sin(v * 5); return V(-Math.sin(a) * w + 0.1, y, -Math.cos(a) * w * 0.62 + 1.62); }), cloth); put(s, egg(0.15, 0.185, 0.15).translate(0.1, 1.5, 1.6), dark); put(s, egg(0.165, 0.07, 0.165).translate(0.1, 1.62, 1.6), cloth); put(s, new THREE.CylinderGeometry(0.17, 0.17, 0.014, 36).translate(0.1, 1.585, 1.54), cloth);
  put(s, limb([[0.28, 1.2, 1.6], [0.42, 1.0, 1.4], [0.24, 0.98, 1.12]], [0.06, 0.055, 0.045]), cloth); put(s, limb([[-0.08, 1.2, 1.6], [-0.3, 1.08, 1.35], [-0.28, 1.12, 1.02]], [0.06, 0.055, 0.045]), cloth); const h = hand('#8d9a94', 'grip', 1, { k: 1.25, thin: 0.9, long: 1.25, nail: '#3d3a33' }); h.position.set(-0.28, 1.13, 1.0); aim(h, [0, 0.35, -1], [-1, 0, 0]); s.add(h); const h2 = hand('#8d9a94', 'hold', -1, { k: 1.25, thin: 0.9, long: 1.25, nail: '#3d3a33' }); h2.position.set(0.24, 0.96, 1.1); aim(h2, [-0.5, 0, -1], [0, 1, 0]); s.add(h2);
  put(s, new THREE.CylinderGeometry(0.17, 0.155, 0.018, 40).translate(0.14, 1.02, 0.98), toon('#c9ced0'), { crease: 1 }); for (const [x, z] of [[0.06, 0.95], [0.2, 0.93], [0.13, 1.05]]) { put(s, new THREE.CylinderGeometry(0.036, 0.029, 0.075, 28).translate(x, 1.068, z), toon('#d8281c'), { crease: 1, red: 1 }); put(s, limb([[x, 1.12, z], [x + 0.02, 1.19, z], [x - 0.012, 1.26, z], [x + 0.014, 1.33, z]], [0.007, 0.012, 0.009, 0.002], { round: 8 }), toon('#e8e6de', { transparent: true, opacity: 0.55 }), { line: false, cast: false }); }
  person(s, 'neha', { at: [0.55, 0, -0.35], yaw: -0.1, look: [0.1, 1.5, 1.6], face: scared }); person(s, 'golu', { at: [-0.42, 0, -0.2], yaw: 0.3, look: [0.1, 1.5, 1.6], face: scared }); person(s, 'khanna', { at: [-0.62, 0, 0.3], yaw: 0.5, look: [0.1, 1.5, 1.6], face: scared });
  return { eye: [0.02, 1.32, -1.85], look: [0.03, 1.22, 1], fov: 44, vignette: 0.75, bloom: 0.7 }; } },
];
