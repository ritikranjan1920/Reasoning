// shots.js: the 16 frames of "Aadhi Raat, Lift Do Floor Ke Beech Ruk Gayi". x to the right, y up, z out of the lift door. Metres.
import { LOOK, THREE, V, toon, openPicture, RIM, put, box, limb, hash, canvasMap } from './engine/toon.js';
import { person, hand, aim } from './engine/people.js';
import { lift, sweets, laddoo, phone, torch, beam, helpline, led } from './engine/set.js';

export const spot = (s, from, to, col, power, angle, { soft = 0.35, shadow = true, reach = 0 } = {}) => { const l = new THREE.SpotLight(col, power, reach, angle, soft, 0.9); l.position.set(...from); l.target.position.set(...to); l.castShadow = shadow; l.shadow.mapSize.set(2048, 2048); l.shadow.camera.near = 0.05; l.shadow.bias = -0.0008; l.shadow.normalBias = 0.012; s.add(l, l.target); return l; };
export const lamp = (s, k = 1, col = '#fff0d8') => { spot(s, [0.05, 2.17, 0.12], [0, 0, 0.1], col, 9 * k, 1.35, { soft: 0.2 }); const f = new THREE.PointLight(col, 1.5 * k, 0, 1); f.position.set(0, 1.75, 0.75); s.add(f); s.add(new THREE.HemisphereLight('#bcd6e8', '#8a6a5a', 0.62 * k)); RIM.value.set(0.2, 0.34, 0.4).multiplyScalar(k); };
export const night = (s, k = 1) => { s.add(new THREE.HemisphereLight('#4a62b8', '#241c3a', 0.62 * k)); RIM.value.set(0.16, 0.34, 0.8).multiplyScalar(k); };
const at = (g, o, p, r = [0, 0, 0]) => { o.position.set(...p); o.rotation.set(...r); return o; };
export const boxOf = (s, p, r, flat = 1) => { const g = new THREE.Group(); s.add(g); at(s, g, p, r); sweets(g, { flat }); return g; };
/** the arm that nobody knows: from above or behind, grey and too long */
export const stranger = (s, pts, dir, palm, kind = 'reach', side = 1, k = 1.35, { skin = '#8d9a94', sleeve = '#2a2d3a', nail = '#3d3a33', thin = 0.84, long = 1.3 } = {}) => { const g = new THREE.Group(); g.userData.actor = 1; s.add(g); const n = pts.length, e = V(...pts[n - 1]); put(g, limb([V(...pts[n - 2]).lerp(e, 0.3), e], [0.036, 0.028]), toon(skin, { rim: 1.5 }), { id: 990 }); put(g, limb(pts.slice(0, n - 1).concat([V(...pts[n - 2]).lerp(e, 0.45).toArray()]), [0.075, 0.066, 0.058]), toon(sleeve, { rim: 1.6 })); const h = hand(skin, kind, side, { k, thin, long, nail, id: 990 }); h.position.copy(e); aim(h, dir, palm); g.add(h); return g; };
export const scared = { open: 1.12, size: 1.08, pupil: 0.8, brow: [0.9, -0.5] };
export const Q1 = ['GATE KHOLOGE', 'YA WAIT?'], Q2 = ['GATE', 'WAIT'];

export const SHOTS = [
{ id: 'cast', bare: 1, make(s) { lift(s, { hide: ['front', 'gate', 'left', 'right'], building: false, lamp: 0.9 }); lamp(s, 0.8); { const f = new THREE.DirectionalLight('#fff2df', 1.5); f.position.set(-0.8, 1.6, 3); s.add(f); }
  person(s, 'dadi', { at: [-0.6, 0, 0.12], yaw: 0.2, look: [-0.3, 1.2, 3], face: { mouth: 'flat', bend: -0.05, brow: [0.3, 0] } }); person(s, 'neha', { at: [-0.18, 0, 0.0], yaw: 0.05, look: [0, 1.3, 3], face: { mouth: 'talk', mw: 0.9, brow: [0.2, 0.2] } });
  person(s, 'golu', { at: [0.2, 0, 0.3], yaw: -0.1, look: [0.1, 1.2, 3], face: { mouth: 'grin', brow: [0.3, 0.4] }, R: { to: [0.02, 0.98, 0.45], hand: 'open', dir: [-0.2, 1, 0.1], palm: [0, 0, 1] } }); person(s, 'khanna', { at: [0.6, 0, 0.05], yaw: -0.2, look: [0.3, 1.4, 3], face: { mouth: 'grin', mw: 0.8, brow: [-0.3, 0.5] } });
  return { eye: [0, 1.12, 3.75], look: [0, 0.98, 0], fov: 38 }; } },
{ id: '01-lift-ruk-gayi', who: 'Golu', say: 'Didi, lift ruk gayi!', box: Q1, make(s) {
  lift(s, { hide: ['front', 'gate'], building: false, lamp: 0.8 }); lamp(s, 0.95, '#f3f0c0');
  person(s, 'dadi', { at: [-0.5, 0, -0.32], yaw: 0.35, lean: [0.03, 0.05], look: [0.1, 1.9, 1.6], face: { ...scared, mouth: 'o', sweat: 1, iris: [0, 0.5] }, L: { to: [-0.32, 1.0, 0.0], hand: 'claw', dir: [0.3, 0.9, 0.2], palm: [0, 0, -1] }, R: { to: [-0.7, 0.96, -0.6], hand: 'grip' } });
  person(s, 'neha', { at: [0.0, 0, -0.1], yaw: 0.05, lean: [0.02, -0.06], look: [0.3, 2.5, 1.4], face: { ...scared, mouth: 'talk', iris: [0.1, 0.55] }, R: { to: [-0.23, 0.98, 0.3], hand: 'open', dir: [-0.3, -0.4, 0.6], palm: [-0.2, -0.3, -1] }, L: { to: [0.2, 1.02, 0.2], hand: 'open', dir: [0.4, 0.8, 0.4], palm: [0, 0, 1] } });
  person(s, 'golu', { at: [-0.2, 0, 0.42], yaw: 0.5, lean: [0.03, 0.05], look: [-0.05, 1.2, 3], face: { ...scared, mouth: 'scream', iris: [0, 0.1], sweat: 2 }, L: { to: [0.04, 0.8, 0.3], hand: 'grip', dir: [0.5, 0.5, -0.4], palm: [0, 0, -1] } });
  person(s, 'khanna', { at: [0.48, 0, 0.0], yaw: -0.3, lean: [0.0, 0.09], look: [0.0, 2.4, 1.5], face: { ...scared, mouth: 'grit', iris: [-0.1, 0.5] }, L: { to: [0.79, 1.36, 0.1], hand: 'open', dir: [0.2, 1, 0], palm: [1, 0, 0] }, R: { to: [0.32, 0.86, 0.3], hand: 'hold', dir: [0.8, 0.1, 0.4], palm: [0, 1, 0] } }); boxOf(s, [0.42, 0.98, 0.31], [0.12, 0.15, 0.13]);
  return { eye: [0.14, 1.5, 3.7], look: [0.05, 1.2, 0], fov: 43, roll: 0.085, tint: [1.0, 1.0, 0.95], shake: 1 }; } },
{ id: '02-gate-khulta-hai', who: 'Khanna', say: 'Arre, gate khulta hai. Floor toh saamne hi hai!', box: Q1, make(s) {
  lift(s, { hide: ['back'], open: 0.92 }); lamp(s, 0.95); spot(s, [0.5, 3.7, 4.8], [0, 1.3, 1.3], '#7fa0ff', 16, 0.7);
  person(s, 'khanna', { at: [0.22, 0, 0.34], yaw: -0.15, twist: -0.25, look: [-1.5, 1.55, -1.1], face: { mouth: 'grin', brow: [0.3, 0.5], iris: [-0.3, 0] }, R: { to: [-0.14, 1.42, 0.72], hand: 'point', dir: [-0.05, 0.42, 1], palm: [0, -1, 0.3] }, L: { to: [0.44, 0.92, 0.5], hand: 'hold', dir: [-0.8, 0.1, 0.3], palm: [0, 1, 0] } }); boxOf(s, [0.33, 1.03, 0.55], [0, 0.1, 0]);
  person(s, 'neha', { at: [-0.5, 0, -0.28], yaw: 0.7, look: [0.1, 1.6, 1.0], face: { ...scared, mouth: 'wavy', iris: [0.3, 0.1] }, L: { to: [-0.28, 1.12, 0.05], hand: 'open', dir: [0.4, 0.8, 0.4], palm: [0.4, 0, 1] } });
  return { eye: [-0.18, 1.58, -2.05], look: [0.0, 1.36, 1], fov: 46, bloom: 0.3, cut: 3.2 }; } },
{ id: '03-itni-jagah-hai', who: 'Khanna', say: 'Itni jagah hai, nikal jaunga.', box: Q1, make(s) {
  lift(s, { open: 0.95 }); lamp(s, 1.05); s.add(new THREE.HemisphereLight('#4c62a8', '#1c1a30', 0.5)); spot(s, [-0.9, 3.3, 3.2], [0.2, 1.3, 1.0], '#6d8dff', 6, 0.9); const w = new THREE.PointLight('#ffe2b8', 0.8, 2.2, 1); w.position.set(-0.1, 1.95, 1.6); s.add(w);
  person(s, 'khanna', { at: [0.08, 0.24, 0.52], yaw: 0.0, lean: [0.14, 0], look: [0.0, 2.0, 2.4], face: { mouth: 'grin', brow: [0.1, 0.7], iris: [0.5, 0.05] }, L: { to: [0.5, 1.93, 0.9], hand: 'flat', dir: [-0.75, 0.0, 0.6], palm: [0, -1, 0] }, R: { to: [-0.27, 1.355, 1.02], hand: 'flat', dir: [0.35, 0.0, 0.9], palm: [0, -1, 0] } });
  person(s, 'neha', { at: [-0.5, 0.08, -0.1], yaw: 0.45, look: [0.2, 1.6, 1.0], face: { ...scared, mouth: 'talk', sweat: 2, iris: [0.25, 0.05] } });
  return { eye: [-0.06, 2.12, 2.75], look: [0.04, 1.62, 0.5], fov: 43 }; } },
{ id: '04-lift-chal-padi-toh', who: 'Neha', say: 'Aur beech mein lift chal padi toh?', box: Q1, make(s) {
  lift(s, { hide: ['front', 'gate'], building: false }); lamp(s, 0.95);
  person(s, 'dadi', { at: [-0.5, 0, -0.45], yaw: 0.5, look: [0, 1.4, 0.4], face: { ...scared, mouth: 'wavy', iris: [0.3, 0] } });
  person(s, 'neha', { at: [0, 0, 0.1], yaw: 0.22, lean: [0.03, 0], look: [0.24, 1.37, 1.6], roll: -0.05, face: { ...scared, open: 1.05, mouth: 'talk', mw: 0.8, sweat: 4, iris: [0.12, -0.05] } });
  return { eye: [0.05, 1.42, 1.32], look: [0.015, 1.36, 0.1], fov: 40, roll: 0.03 }; } },
{ id: '05-do-floor-ke-beech', who: 'Khanna', say: 'Band lift kaise chalegi?', box: Q1, make(s) {
  const L = lift(s, { hide: ['right', 'gate'], side: true }); lamp(s, 1.15); s.add(new THREE.HemisphereLight('#4a62b0', '#141226', 0.75));
  const stone = toon('#4e5272'), cut = toon('#8a8494'), g = L.building;
  put(g, box(0.1, 12, 6.8, -1.0, -2, 2), toon('#3b3f5e'), { crease: 1 }); put(g, box(1.95, 12, 0.2, 0, -2, -1.32), stone, { crease: 1 });
  put(g, box(1.9, 0.24, 5, 0, -3.12, 3.55), cut, { crease: 1 }); put(g, box(1.9, 0.2, 5, 0, -0.35, 3.65), cut, { crease: 1 }); put(g, box(1.9, 3, 0.2, 0, -4.7, 1.06), toon('#7a4a3e'), { crease: 1 }); put(g, box(1.9, 0.7, 0.2, 0, -0.7, 1.06), toon('#7a4a3e'), { crease: 1 });
  spot(s, [0.3, 0.75, 1.9], [0, -1.8, 1.7], '#ffc56e', 16, 1.25); spot(s, [1.5, 3.8, 3.8], [-0.3, 1.2, 2.2], '#6f8dff', 14, 0.6);
  for (const [n, y, c] of [['4', 2.35, '#93a8e8'], ['3', -0.35, '#ffd27a']]) put(s, new THREE.PlaneGeometry(0.62, 0.62).rotateY(Math.PI / 2).translate(-0.93, y, 1.72), toon('#ffffff', { transparent: true, map: canvasMap(256, 256, (x) => { x.font = '800 230px Poppins'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = c; x.fillText(n, 128, 140); }), emissive: c, glow: 0.18 }), { line: false, cast: false });
  for (const x of [-0.12, 0, 0.12]) put(s, limb([[x, 2.3, 0], [x, 8, 0]], [0.016, 0.016], { n: 4 }), toon('#2a2c34')); put(s, box(1.5, 0.1, 0.16, 0, 2.36, 0), toon('#59616b'), { crease: 1 }); for (const z of [-1.13]) put(s, box(0.08, 14, 0.07, 0, 0, z), toon('#6f7a88'), { crease: 1 });
  person(s, 'khanna', { at: [0.25, 0, 0.45], yaw: 0.35, look: [0.9, 1.5, -1.2], face: { mouth: 'talk', brow: [-0.3, 0.6], iris: [0.3, 0] }, L: { to: [0.62, 1.2, 0.72], hand: 'open', dir: [0.5, 0.6, 0.4], palm: [0, 1, 0.2] } });
  person(s, 'neha', { at: [0.05, 0, -0.1], yaw: 0.7, look: [0.5, 1.4, 1], face: { ...scared, mouth: 'wavy' } }); person(s, 'golu', { at: [0.4, 0, -0.25], yaw: 1.0, look: [1.5, 0.6, 0.6], face: { ...scared, mouth: 'wavy' } }); person(s, 'dadi', { at: [-0.05, 0, -0.55], yaw: 0.9, face: { ...scared, mouth: 'wavy' } });
  return { eye: [6.6, 1.5, 0.75], look: [0, 0.45, 0.5], fov: 50, bloom: 0.4, vignette: 0.75 }; } },
{ id: '06-alarm', who: 'Neha', say: 'Alarm bhi kaam nahi kar raha.', box: Q1, make(s) {
  lift(s, { hide: ['front', 'gate', 'left', 'back'], building: false, sticker: false }); lamp(s, 0.9);
  person(s, 'neha', { at: [0.28, 0, -0.18], yaw: 1.0, lean: [0.05, 0.02], look: [0.78, 1.02, 0.34], face: { ...scared, mouth: 'grit', brow: [0.6, -0.2], iris: [0.35, -0.2], sweat: 2 }, L: { to: [0.69, 0.99, 0.31], hand: 'point', dir: [1, -0.12, 0.08], palm: [0, -1, 0], pole: [0.2, -1, -0.3] } });
  return { eye: [-0.55, 1.32, 1.05], look: [0.6, 1.17, 0.13], fov: 47 }; } },
{ id: '07-dum-ghut-raha', who: 'Dadi', say: 'Beta, mera dum ghut raha hai.', box: Q1, make(s) {
  lift(s, { hide: ['front', 'gate'], building: false }); lamp(s, 0.9);
  person(s, 'dadi', { at: [-0.14, 0, 0.02], yaw: 0.15, lean: [0.08, 0.02], roll: 0.1, look: [0.15, 1.0, 1.4], face: { open: 0.5, brow: [1.3, -1.0], mouth: 'o', mw: 1.15, sweat: 6, iris: [0.1, -0.1] }, L: { to: [0.0, 0.9, 0.24], hand: 'claw', dir: [-0.6, 0.55, 0.0], palm: [0, 0, -1] }, });
  person(s, 'neha', { at: [0.36, 0, 0.0], yaw: -0.55, lean: [0.03, 0], look: [-0.1, 1.2, 0.55], face: { ...scared, open: 0.95, mouth: 'talk', mw: 0.85, iris: [-0.25, -0.2] }, fly: 1, R: { to: [0.06, 0.9, 0.2], hand: 'flat', dir: [-0.8, 0.45, 0.1], palm: [-0.3, -0.4, -1] } });
  return { eye: [0.1, 1.32, 2.0], look: [0.09, 1.17, 0], fov: 41 }; } },
{ id: '08-number-likha-hai', who: 'Golu', say: 'Didi, yahan number likha hai!', box: Q1, make(s) {
  lift(s, { hide: ['front', 'gate', 'left'], building: false, sticker: false }); lamp(s, 0.4, '#d9d8b0'); helpline(s, [0.792, 1.02, -0.16], -Math.PI / 2, 0.46);
  person(s, 'golu', { at: [0.3, 0, -0.52], yaw: 0.55, look: [-0.2, 1.25, 0.9], face: { open: 1.1, mouth: 'grin', brow: [0.5, 0.6], iris: [-0.2, 0.2] }, L: { to: [0.62, 0.86, -0.3], hand: 'point', dir: [0.9, 0.5, 0.45], palm: [0.2, -1, 0.2] }, R: { to: [0.17, 0.72, -0.18], hand: 'grip', dir: [0.75, 0.55, 0.1], palm: [0.3, -0.5, 1] } });
  torch(s, [0.23, 0.76, -0.15], [0.56, 0.27, 0.0]); spot(s, [0.33, 0.81, -0.15], [0.8, 1.02, -0.16], '#fff0c0', 1.7, 0.42, { soft: 0.12, shadow: false }); beam(s, [0.33, 0.81, -0.15], [0.8, 1.02, -0.16], 0.03, 0.2, '#ffe9a8', 0.16);
  return { eye: [-0.55, 1.2, 0.85], look: [0.6, 1.02, -0.27], fov: 49 }; } },
{ id: '09-helpline-call', who: 'Neha', say: 'Lift teen aur chaar ke beech phasi hai. Hum chaar log hain.', box: Q1, make(s) {
  lift(s, { hide: ['front', 'gate'], building: false, lamp: 0.25 }); lamp(s, 0.42, '#ffe6cc'); night(s, 0.7);
  person(s, 'golu', { at: [-0.35, 0, 0.05], yaw: 0.5, look: [0.1, 1.5, 0.4], face: { open: 1.08, mouth: 'flat', brow: [0.8, -0.2], iris: [0.3, 0.4] } });
  person(s, 'khanna', { at: [0.52, 0, -0.42], yaw: -0.4, look: [0.3, 1.5, 1.4], face: { open: 0.7, mouth: 'flat', bend: -0.05, brow: [-0.7, 0.4], iris: [-0.4, 0.1] } });
  const n = person(s, 'neha', { at: [0.05, 0, 0.2], yaw: -0.1, look: [0.25, 1.3, 1.8], roll: 0.07, face: { ...scared, open: 1, mouth: 'talk', brow: [0.7, -0.2], sweat: 2, iris: [0.25, -0.05], shine: 0.2 }, L: { to: [0.3, 1.17, 0.3], hand: 'hold', dir: [-0.12, 0.95, -0.1], palm: [-1, 0, 0.25] } }); phone(s, [0.27, 1.29, 0.3], [-0.08, 1, -0.04], [-1, 0, 0.35]);
  const b = new THREE.PointLight('#8fcfff', 0.3, 1.4, 1.2); b.position.set(0.21, 1.32, 0.45); s.add(b);
  return { eye: [0.16, 1.32, 1.6], look: [0.06, 1.23, 0.1], fov: 42 }; } },
{ id: '10-haath-do', look: 'laal', who: '???', say: 'Haath do. Main kheench leta hoon.', box: Q1, cap: 200, make(s) {
  lift(s, { hide: ['gate'], building: false, lamp: 0 }); night(s, 1.7); spot(s, [0.5, 3.0, 2.6], [0.0, 1.2, 0.1], '#7c9dff', 11, 0.6); const m = new THREE.PointLight('#8fa8ff', 1.1, 0, 1); m.position.set(0.5, 1.7, 2.4); s.add(m);
  person(s, 'dadi', { at: [-0.46, 0, -0.22], yaw: 0.4, look: [0.1, 1.85, 1.2], face: { ...scared, mouth: 'o', sweat: 2, iris: [0.2, 0.5], shine: 0.3 } });
  person(s, 'neha', { at: [-0.02, 0, -0.1], yaw: 0.1, lean: [-0.05, 0], look: [0.12, 1.85, 1.1], face: { ...scared, size: 1.12, pupil: 0.66, mouth: 'o', sweat: 3, iris: [0.05, 0.5], shine: 0.3 }, R: { to: [-0.24, 0.95, 0.26], hand: 'open', dir: [-0.2, -0.3, 0.7], palm: [-0.1, -0.4, -1] } });
  person(s, 'golu', { at: [-0.2, 0, 0.36], yaw: 0.35, look: [0.12, 1.8, 1.1], face: { ...scared, pupil: 0.66, mouth: 'wavy', iris: [0.1, 0.55], sweat: 2, shine: 0.3 }, L: { to: [-0.0, 0.8, 0.5], hand: 'grip', dir: [0.1, 0.8, 0.5], palm: [-0.6, -0.3, 0] } }); torch(s, [-0.01, 0.89, 0.55], [0.12, 0.75, 0.5]);
  person(s, 'khanna', { at: [0.5, 0, -0.08], yaw: -0.25, look: [0.15, 1.85, 1.0], face: { open: 1.1, mouth: 'grin', mw: 0.8, brow: [0.8, 0.6], iris: [-0.2, 0.5], shine: 0.3 } });
  spot(s, [0.02, 1.0, 0.63], [0.15, 1.75, 1.3], '#ffe3a0', 3.4, 0.75, { soft: 0.5 }); const f = new THREE.PointLight('#ffd99a', 0.5, 2.2, 1); f.power = 9; f.position.set(0.0, 1.12, 1.0); s.add(f);
  stranger(s, [[0.62, 2.9, 1.85], [0.42, 2.25, 1.6], [0.17, 1.79, 1.33]], [-0.2, -0.95, -0.2], [-0.25, 0.2, -1], 'reach', 1, 1.9);
  return { eye: [0.03, 1.2, 2.95], look: [0.03, 1.46, 0], fov: 43, bloom: 0.6, vignette: 0.8, sat: 1.15 }; } },
{ id: '11-dabba-pakdo', look: 'laal', who: 'Khanna', say: 'Dekha? Koi aa gaya! Pehle mera dabba pakdo.', box: Q1, cap: 130, make(s) {
  lift(s, { open: 0.95, lamp: 0 }); night(s, 1.1); spot(s, [-0.9, 3.6, 3.4], [0.1, 1.4, 0.9], '#7c9dff', 15, 0.75);
  person(s, 'khanna', { at: [-0.02, 0.24, 0.5], yaw: 0.05, lean: [0.17, 0], look: [0.3, 2.05, 2.0], face: { mouth: 'grin', open: 1.05, brow: [0.5, 0.7], iris: [0.25, 0.35], shine: 0.28 }, L: { to: [0.17, 1.4, 1.1], hand: 'hold', dir: [-0.35, 0.1, 0.9], palm: [-0.9, 0, -0.2] }, R: { to: [-0.19, 1.4, 1.1], hand: 'hold', dir: [0.35, 0.1, 0.9], palm: [0.9, 0, -0.2] } }); boxOf(s, [-0.01, 1.355, 1.32], [0, 0.08, 0]);
  person(s, 'neha', { at: [-0.52, 0.08, -0.05], yaw: 0.6, lean: [0.05, 0], look: [0.0, 1.55, 1.1], face: { ...scared, mouth: 'scream', iris: [0.3, 0], sweat: 3, shine: 0.28 } });
  const w = new THREE.PointLight('#ffd08a', 1.5, 3, 1); w.position.set(-0.3, 1.25, 0.35); s.add(w); const w2 = new THREE.PointLight('#ffd9a0', 0.55, 1.8, 1); w2.position.set(-0.25, 1.9, 1.5); s.add(w2);
  stranger(s, [[1.0, 2.75, 3.0], [0.62, 2.2, 2.3], [0.27, 1.86, 1.74]], [-0.45, -0.6, -0.6], [0.1, -1, 0.4], 'reach', -1, 1.5);
  return { eye: [0.0, 2.15, 3.05], look: [0.02, 1.68, 0.6], fov: 43, bloom: 0.55, vignette: 0.7 }; } },
{ id: '12-uncle-nahi', look: 'laal', who: 'Neha', say: 'Uncle, NAHI!', box: Q1, fx: 'DHADAAM!', fxAt: [470, 600], make(s) {
  lift(s, { hide: ['left', 'postL', 'gate'], f4: 1.985, lamp: 0.6 }); lamp(s, 0.8, '#ffe2c0'); spot(s, [-0.8, 3.8, 3.2], [0.0, 2.0, 1.0], '#7c9dff', 14, 0.6);
  boxOf(s, [-0.62, 2.04, 0.91], [0.0, 1.45, 0.1], 0.6); for (let i = 0; i < 8; i++) laddoo(s, -0.6 + 0.12 * hash(i, 4), 1.93 - 0.05 * i - 0.1 * hash(i, 2), 0.86 - 0.075 * i, 0.034);
  person(s, 'khanna', { at: [0.0, 0, 0.42], yaw: 0.0, lean: [-0.34, 0.0], down: 0.06, look: [-0.3, 2.1, 1.1], face: { ...scared, size: 1.15, pupil: 0.55, mouth: 'scream', iris: [-0.35, 0.4], sweat: 4 }, L: { to: [0.2, 1.5, 0.72], hand: 'open', dir: [0.1, 0.8, 0.6], palm: [0, -0.3, 1] }, R: { to: [-0.32, 1.42, 0.74], hand: 'open', dir: [-0.2, 0.8, 0.6], palm: [0, -0.3, 1] } });
  person(s, 'neha', { at: [-0.16, 0, -0.42], yaw: -0.15, lean: [-0.14, 0], look: [-0.7, 1.6, 0.9], face: { ...scared, mouth: 'scream', brow: [-0.6, 0.4], iris: [-0.1, 0.1], sweat: 2 }, fly: 2, L: { to: [0.0, 1.13, 0.0], hand: 'grip', dir: [0.2, 0.1, 1], palm: [0, -1, 0.2] }, R: { to: [-0.2, 1.0, 0.02], hand: 'grip', dir: [0.1, 0.1, 1], palm: [0, -1, 0.2] } });
  return { eye: [-3.3, 1.15, 0.42], look: [0.0, 1.36, 0.23], fov: 53, roll: -0.03, exposure: 1.1, shake: 2 }; } },
{ id: '13-mera-sar-hota', who: 'Khanna', say: 'Yahan... mera sar hota.', box: Q1, make(s) {
  lift(s, { hide: ['front', 'gate'], building: false, lamp: 0.7 }); lamp(s, 0.72, '#dfe0c8');
  person(s, 'khanna', { at: [0.08, 0, 0.05], yaw: 0, lean: [0.06, 0], look: [0.08, 0.92, 0.75], face: { ...scared, size: 1.1, pupil: 0.55, open: 1.05, mouth: 'wavy', gloom: 0.6, iris: [0, -0.3], sweat: 5 }, L: { to: [0.25, 0.91, 0.32], hand: 'hold', dir: [-0.6, 0.1, 0.5], palm: [-0.3, 1, 0] }, R: { to: [-0.09, 0.91, 0.32], hand: 'hold', dir: [0.6, 0.1, 0.5], palm: [0.3, 1, 0] } }); boxOf(s, [0.08, 0.99, 0.43], [0.35, 0.06, 0.04], 0.4);
  person(s, 'golu', { at: [-0.45, 0, -0.1], yaw: 0.5, look: [-0.1, 0.3, 1], face: { ...scared, mouth: 'o', iris: [0.2, -0.4] } }); person(s, 'dadi', { at: [0.56, 0, -0.42], yaw: -0.5, look: [0.1, 1.0, 0.5], face: { ...scared, mouth: 'wavy', iris: [-0.2, -0.2] } });
  laddoo(s, -0.2, 0.045, 0.78, 0.045); laddoo(s, 0.33, 0.04, 0.66, 0.04); laddoo(s, 0.06, 0.036, 0.55, 0.036);
  return { eye: [-0.04, 0.42, 2.5], look: [0.03, 0.9, 0], fov: 50, tint: [0.94, 0.98, 1.05], exposure: 1.2 }; } },
{ id: '14-gate-band-karo', who: 'Neha', say: 'Gate band karo. Ab koi haath bahar nahi nikalega.', box: Q2, make(s) {
  lift(s, { open: 0.22, building: false, lamp: 0.8 }); lamp(s, 0.95);
  person(s, 'neha', { at: [0.1, 0, 0.34], yaw: 0.12, look: [0.0, 1.35, 2.6], face: { open: 0.88, mouth: 'talk', brow: [-0.75, 0.35], iris: [-0.1, 0] }, L: { to: [0.445, 1.05, 0.72], hand: 'grip', dir: [0.1, 0.35, 0.8], palm: [-0.9, 0, 0.2] } });
  person(s, 'khanna', { at: [-0.45, 0, -0.18], yaw: 0.3, look: [0.1, 1.4, 1], face: { ...scared, mouth: 'wavy', sweat: 3, iris: [0.3, 0] } }); person(s, 'golu', { at: [-0.23, 0, 0.3], yaw: 0.25, look: [0.1, 1.4, 0.9], face: { open: 1.05, mouth: 'flat', brow: [0.5, 0], iris: [0.3, 0.4] } }); person(s, 'dadi', { at: [0.5, 0, -0.3], yaw: -0.2, face: { open: 0.95, mouth: 'flat', brow: [0.6, -0.3] } });
  return { eye: [-0.05, 1.36, 2.85], look: [0.0, 1.16, 0.3], fov: 41 }; } },
{ id: '15-upar-kaun-hai', who: 'Neha', say: 'Aap neeche ho? Toh upar kaun hai?', box: Q2, make(s) {
  lift(s, { hide: ['front', 'gate', 'roof'], building: false, lamp: 0 }); night(s, 0.9); spot(s, [0.05, 2.17, 0.1], [0, 0, 0.0], '#dfe6ea', 5, 1.35, { soft: 0.2 }); const u = new THREE.PointLight('#9fb6ff', 1.6, 0, 1); u.position.set(-0.4, 2.0, 1.7); s.add(u);
  person(s, 'golu', { at: [-0.42, 0, 0.0], yaw: 0.6, look: [0.2, 1.2, 0.5], face: { open: 1, mouth: 'grin', brow: [0.3, 0.3], iris: [0.2, 0.1] } }); person(s, 'dadi', { at: [-0.22, 0, -0.55], yaw: 0.2, face: { shut: 1, mouth: 'flat', bend: -0.06 } }); person(s, 'khanna', { at: [0.5, 0, -0.35], yaw: -0.5, look: [0, 1.4, 0.7], face: { open: 0.85, mouth: 'grin', mw: 0.8, iris: [-0.2, 0] } });
  person(s, 'neha', { at: [0.05, 0, 0.18], yaw: 0.0, lean: [-0.03, 0], look: [0.1, 2.25, 1.35], face: { ...scared, size: 1.14, pupil: 0.55, mouth: 'o', mw: 0.8, brow: [1.1, -0.6], iris: [0.05, 0.45], sweat: 4, shine: 0.25 }, L: { to: [0.3, 1.17, 0.27], hand: 'hold', dir: [-0.12, 0.95, -0.12], palm: [-1, 0, 0.25] } }); phone(s, [0.27, 1.29, 0.27], [-0.08, 1, -0.05], [-1, 0, 0.35]);
  const b = new THREE.PointLight('#8fcfff', 0.2, 1.4, 1.2); b.position.set(0.22, 1.3, 0.42); s.add(b);
  return { eye: [0.12, 2.12, 1.55], look: [0.03, 1.27, 0.08], fov: 41, roll: 0.05, vignette: 0.75 }; } },
{ id: '15b-camera', look: 'cctv', who: 'Mechanic', say: '', box: Q2, note: { clock: '00:07:35', say: 'Camera mein...|haath kahan hai?' }, make(s) {
  lift(s, { hide: ['gate'], building: false, lamp: 0 }); night(s, 1.7); spot(s, [0.5, 3.0, 2.6], [0.0, 1.2, 0.1], '#7c9dff', 11, 0.6); const m = new THREE.PointLight('#8fa8ff', 1.1, 0, 1); m.position.set(0.5, 1.7, 2.4); s.add(m);
  person(s, 'dadi', { at: [-0.46, 0, -0.22], yaw: 0.4, look: [0.1, 2.2, 1.2], face: { ...scared, mouth: 'o', iris: [0.2, 0.5] } }); person(s, 'neha', { at: [-0.02, 0, -0.1], yaw: 0.28, look: [0.62, 1.45, 0.75], face: { ...scared, pupil: 0.64, mouth: 'scream', iris: [0.55, 0.05] } });
  person(s, 'golu', { at: [-0.17, 0, 0.3], yaw: 0.35, look: [0.17, 1.8, 1.1], face: { ...scared, pupil: 0.62, mouth: 'wavy', iris: [0.1, 0.55] }, L: { to: [0, 0.8, 0.5], hand: 'grip', dir: [0.1, 0.8, 0.5], palm: [-0.6, -0.3, 0] } }); torch(s, [-0.01, 0.89, 0.55], [0.12, 0.75, 0.5]);
  person(s, 'khanna', { at: [0.5, 0, -0.08], yaw: -0.25, look: [0.17, 2.1, 0.8], face: { open: 1.1, mouth: 'grin', mw: 0.9, brow: [0.8, 0.6], iris: [-0.2, 0.5] }, R: { to: [0.17, 1.76, 0.28], hand: 'reach', dir: [-0.05, 0.85, 0.5], palm: [0.1, -0.5, 0.9], pole: [-0.5, -0.9, 0.1] } });
  return { eye: [-0.32, 2.42, 2.95], look: [0.06, 1.26, 0.1], fov: 53, vignette: 0.6 }; } },
{ id: '16-haath-do-dobara', look: 'laal', who: '???', say: 'Haath do...', box: Q2, make(s) {
  lift(s, { hide: ['back'], open: 0, f4: 1.8, lamp: 0 }); night(s, 1.2); spot(s, [0.4, 4.3, 4.6], [0.0, 1.9, 1.0], '#86a6ff', 40, 0.6); const f = new THREE.PointLight('#6f8fff', 0.7, 2.5, 1); f.position.set(0, 1.45, 0.1); s.add(f);
  stranger(s, [[0.5, 2.0, 2.1], [0.3, 1.93, 1.55], [0.17, 1.865, 1.12]], [-0.1, -0.12, -1], [0, -1, 0.1], 'claw', 1, 1.7); stranger(s, [[-0.45, 2.0, 2.1], [-0.36, 1.93, 1.6], [-0.24, 1.865, 1.13]], [0.08, -0.1, -1], [0, -1, 0.1], 'claw', -1, 1.7);
  for (const x of [-0.07, 0.04]) put(s, new THREE.SphereGeometry(0.0125, 24, 16).scale(1.25, 0.8, 1), toon(LOOK.noir ? '#ff2a1a' : '#dfe9ff', { emissive: LOOK.noir ? '#ff2010' : '#dce8ff', glow: 1.5 }), { ink: 0, red: 1 }).position.set(x, 1.965, 1.612);
  put(s, new THREE.SphereGeometry(0.17, 40, 30).scale(0.9, 1.1, 0.8).translate(-0.015, 1.95, 1.75), toon('#0b0c15', { rim: 0.9 }), { ink: 0.25 });
  person(s, 'neha', { at: [0.3, 0, -0.35], yaw: 0.1, look: [0, 2.0, 1.2], face: { ...scared } }); person(s, 'golu', { at: [-0.3, 0, -0.12], yaw: 0.1, look: [0, 2.0, 1.2], face: { ...scared } });
  return { eye: [0.0, 1.32, -1.35], look: [0.0, 1.66, 0.9], fov: 42, vignette: 0.8, bloom: 0.6, exposure: 1.7 }; } },
];

// ---------------------------------------------------------------- words on the picture
const COL = { Bhaiya: '#8fe0a0', Mechanic: '#9fb7ff', Golu: '#5cc0ff', Khanna: '#ff8a8a', Neha: '#ffc93c', Dadi: '#d3b8ff', '???': '#b8c4c0' };
export function words(c, W, H, o) {
  const k = W / 1080; c.save(); c.scale(k, k); const h = H / k; c.textBaseline = 'middle'; c.lineJoin = 'round';
  const round = (x, y, w, hh, r) => { c.beginPath(); c.roundRect(x, y, w, hh, r); };
  if (o.list) { const w = 800, x = 540 - w / 2, y = 180, hh = 92 * o.list.length + 40; c.shadowColor = 'rgba(0,0,0,.55)'; c.shadowBlur = 30; round(x, y, w, hh, 26); c.fillStyle = '#14100f'; c.fill(); c.shadowColor = 'transparent'; c.lineWidth = 7; c.strokeStyle = '#b9bfc2'; c.stroke(); o.list.forEach((l, i) => { if (i >= (o.listN ?? 9)) return; const ly = y + 66 + i * 92; c.beginPath(); c.arc(x + 62, ly, 31, 0, 7); c.fillStyle = '#d7301f'; c.fill(); c.font = '800 44px Poppins'; c.fillStyle = '#fff'; c.textAlign = 'center'; c.fillText(i + 1, x + 62, ly + 3); c.textAlign = 'left'; c.fillStyle = '#fff'; c.fillText(l, x + 116, ly + 3); c.lineWidth = 12; c.lineCap = 'round'; if (i + 0.6 > (o.listN ?? 9)) return; c.strokeStyle = '#7dff9b'; c.beginPath(); c.moveTo(x + w - 86, ly); c.lineTo(x + w - 69, ly + 18); c.lineTo(x + w - 38, ly - 20); c.stroke(); }); }
  // the question sits on the lift's own floor display
  if (!o.list) {
  const done = o.box.length === 2 && o.box[0] === 'GATE', bw = done ? 640 : 760, bh = 172, x = 540 - bw / 2, y = 190;
  c.shadowColor = 'rgba(0,0,0,.55)'; c.shadowBlur = 30; c.shadowOffsetY = 10; round(x, y, bw, bh, 26); c.fillStyle = '#14100f'; c.fill(); c.shadowColor = 'transparent'; c.lineWidth = 7; c.strokeStyle = '#b9bfc2'; c.stroke();
  round(x + 20, y + 20, 206, bh - 40, 14); c.fillStyle = '#260b09'; c.fill(); led(c, o.floor || '3-4', x + 123, y + bh / 2, 17, '#ff3f2c');
  const tx = x + 256; c.textAlign = 'left';
  if (!done) { c.font = '800 60px Poppins'; c.fillStyle = '#fff'; c.fillText(o.box[0], tx, y + 56); c.fillStyle = LOOK.noir ? '#ff4634' : '#ffc93c'; c.fillText(o.box[1], tx, y + 122); }
  else { c.font = '800 60px Poppins'; c.fillStyle = '#8d8a88'; c.fillText('GATE', tx, y + 56); c.fillStyle = LOOK.noir ? '#fff' : '#7dff9b'; c.fillText('WAIT', tx, y + 122); c.lineWidth = 15; c.lineCap = 'round'; c.strokeStyle = '#ff4b3a'; c.beginPath(); c.moveTo(tx + 262, y + 34); c.lineTo(tx + 304, y + 76); c.moveTo(tx + 304, y + 34); c.lineTo(tx + 262, y + 76); c.stroke(); c.strokeStyle = LOOK.noir ? '#fff' : '#7dff9b'; c.beginPath(); c.moveTo(tx + 258, y + 122); c.lineTo(tx + 276, y + 142); c.lineTo(tx + 312, y + 98); c.stroke(); }
  }
  const y = 190, bh = 172;
  // a lesson, one step at a time, on a strip under the display; or all four, ticked
  if (o.card) { c.save(); const kk = o.cardK ?? 1; c.translate(540, y + bh + 70); c.scale(kk, kk); c.translate(-540, -(y + bh + 70)); c.font = '800 48px Poppins'; const w = c.measureText(o.card[1]).width + 150, cx = 540 - w / 2, cy = y + bh + 24; c.shadowColor = 'rgba(0,0,0,.5)'; c.shadowBlur = 22; round(cx, cy, w, 92, 22); c.fillStyle = '#fff7e2'; c.fill(); c.shadowColor = 'transparent'; c.lineWidth = 6; c.strokeStyle = '#14100f'; c.stroke(); c.beginPath(); c.arc(cx + 56, cy + 46, 31, 0, 7); c.fillStyle = '#d7301f'; c.fill(); c.fillStyle = '#fff'; c.textAlign = 'center'; c.fillText(o.card[0], cx + 56, cy + 49); c.textAlign = 'left'; c.fillStyle = '#17110f'; c.fillText(o.card[1], cx + 106, cy + 49); c.restore(); }
  if (o.fx) { c.save(); c.translate(o.fxAt?.[0] ?? 500, o.fxAt?.[1] ?? 690); c.rotate(-0.13); c.scale(o.fxK ?? 1, o.fxK ?? 1); c.textAlign = 'center'; c.font = '800 138px Poppins'; c.lineWidth = 38; c.strokeStyle = '#1a0a0a'; c.strokeText(o.fx, 0, 0); c.lineWidth = 16; c.strokeStyle = '#fff'; c.strokeText(o.fx, 0, 0); const g = c.createLinearGradient(0, -70, 0, 70); g.addColorStop(0, LOOK.noir ? '#ff4a3a' : '#ffe04a'); g.addColorStop(1, LOOK.noir ? '#c3140c' : '#ff5a2a'); c.fillStyle = g; c.fillText(o.fx, 0, 0); c.restore(); }
  if (o.upto === 0) return c.restore();
  // who speaks, and what
  c.font = '800 66px Poppins'; const lines = []; let l = ''; for (const w of o.say.split(' ')) { if (c.measureText((l + ' ' + w).trim()).width > 860) { lines.push(l); l = w; } else l = (l + ' ' + w).trim(); } lines.push(l);
  const y0 = h - 470 + (o.cap || 0) - (lines.length - 1) * 42; c.textAlign = 'center'; c.font = '800 40px Poppins'; const nw = c.measureText(o.who).width + 52; round(540 - nw / 2, y0 - 112, nw, 60, 30); c.fillStyle = LOOK.noir ? (o.who === '???' ? '#e02a20' : '#f1efe8') : COL[o.who]; c.fill(); c.lineWidth = 6; c.strokeStyle = '#15100f'; c.stroke(); c.fillStyle = '#15100f'; c.fillText(o.who, 540, y0 - 80);
  c.font = '800 66px Poppins'; let n = 0; c.textAlign = 'left'; lines.forEach((t, i) => { let x = 540 - c.measureText(t).width / 2; for (const w of t.split(' ')) { const here = o.upto === undefined || n < o.upto; if (here) { c.lineWidth = 20; c.strokeStyle = '#120c0e'; c.strokeText(w, x, y0 + i * 84); } x += c.measureText(w + ' ').width; n++; } x = 540 - c.measureText(t).width / 2; n -= t.split(' ').length; for (const w of t.split(' ')) { if (o.upto === undefined || n < o.upto) { c.fillStyle = o.upto && n === o.upto - 1 ? (LOOK.noir ? '#ff4634' : '#ffc93c') : '#fff'; c.fillText(w, x, y0 + i * 84); } x += c.measureText(w + ' ').width; n++; } });
  c.restore();
}
/** what the security camera writes on its picture */
export function camera(c, W, H, { clock = '00:07:34', rec = true, say = '' } = {}) {
  const k = W / 1080; c.save(); c.scale(k, k); c.textBaseline = 'middle'; const t = (s, x, y, size, col = '#d6ffe2', a = 'left') => { c.font = `700 ${size}px Poppins`; c.textAlign = a; c.fillStyle = 'rgba(0,20,10,.85)'; c.fillText(s, x + 3, y + 3); c.fillStyle = col; c.fillText(s, x, y); };
  t('CAM 03  •  LIFT', 70, 212, 46); t('31-12  ' + clock, 70, 274, 46); if (rec) { c.fillStyle = '#ff3c2d'; c.beginPath(); c.arc(884, 210, 16, 0, 7); c.fill(); } t('REC', 1010, 212, 46, '#d6ffe2', 'right');
  if (say) { c.textAlign = 'center'; c.lineJoin = 'round'; say.split('|').forEach((l, i, a) => { c.font = '800 66px Poppins'; const y = H / k - 440 + i * 84; c.lineWidth = 20; c.strokeStyle = '#0a1410'; c.strokeText(l, 540, y); c.fillStyle = i === a.length - 1 ? '#ff5a45' : '#fff'; c.fillText(l, 540, y); }); } c.restore();
}
function speed(c, W, H, n) { c.save(); c.translate(W / 2, H * 0.46); for (let i = 0; i < 90; i++) { const a = hash(i, 5) * 6.283, r0 = W * (0.62 + 0.35 * hash(i, 6)), w = 0.006 + 0.014 * hash(i, 7); c.fillStyle = `rgba(255,255,255,${0.16 + 0.3 * hash(i, 8)})`; c.beginPath(); c.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); c.lineTo(Math.cos(a - w) * H, Math.sin(a - w) * H); c.lineTo(Math.cos(a + w) * H, Math.sin(a + w) * H); c.fill(); } c.restore(); }

export function start(canvas, W, H, SS, list = SHOTS) {
  const draw = openPicture(canvas, W, H, SS), flat = document.createElement('canvas'); flat.width = W; flat.height = H; const c = flat.getContext('2d');
  const all = LOOK.noir;
  return (id) => {
    const s = new THREE.Scene(), o = list.find((x) => x.id === id); LOOK.noir = all || o.look === 'laal'; const v = o.make(s), cam = new THREE.PerspectiveCamera(v.fov, W / H, 0.03, 60);
    cam.position.set(...v.eye); cam.lookAt(...v.look); cam.rotateZ(v.roll || 0); cam.updateMatrixWorld(); draw(s, cam, { ...v, style: o.look === 'cctv' ? 4 : LOOK.noir ? 3 : 0 });
    c.drawImage(canvas, 0, 0); if (v.shake === 2) speed(c, W, H);
    if (v.up) { c.save(); for (let i = 0; i < 26; i++) { const x = W * (0.40 + 0.58 * hash(i, 5)), y = H * (0.60 + 0.34 * hash(i, 6)), l = H * (0.05 + 0.13 * hash(i, 7)), g = c.createLinearGradient(0, y, 0, y + l); g.addColorStop(0, 'rgba(255,255,255,.75)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(x, y, W * 0.0045, l); } c.restore(); }
    if (v.marks) { const k = W / 1080, x = 745 * k, y = 1265 * k; c.save(); c.translate(x, y); c.scale(k, k); c.beginPath(); for (const [a, b] of [[0, -105], [58, -42], [22, -42], [22, 42], [58, 42], [0, 105], [-58, 42], [-22, 42], [-22, -42], [-58, -42]]) c.lineTo(a, b); c.closePath(); c.lineJoin = 'round'; c.lineWidth = 22; c.strokeStyle = '#17110f'; c.stroke(); c.fillStyle = '#ffc93c'; c.fill(); c.restore(); }
    if (o.breeze) { const k = W / 1080; c.save(); c.scale(k, k); c.lineCap = 'round'; for (const [x, y, w, q] of [[30, 590, 260, 1], [90, 530, 170, 0.8], [330, 640, 190, 0.7], [760, 1040, 200, 0.7]]) { c.strokeStyle = `rgba(255,255,255,${0.75 * q})`; c.lineWidth = 9 * q; c.beginPath(); c.moveTo(x, y); c.bezierCurveTo(x + w * 0.35, y - 34, x + w * 0.6, y + 34, x + w, y - 6); c.bezierCurveTo(x + w + 60, y - 30, x + w + 48, y - 84, x + w + 12, y - 62); c.stroke(); } c.restore(); } const clean = flat.toDataURL('image/png'); if (o.note) camera(c, W, H, o.note); else if (!o.bare) words(c, W, H, o, v); const full = flat.toDataURL('image/png');
    s.traverse((m) => { if (m.isMesh) { m.geometry.dispose(); [m.material].flat().forEach((q) => { q.map?.dispose(); q.emissiveMap?.dispose(); q.dispose(); }); } if (m.isLight) m.dispose?.(); }); return { clean, full };
  };
}
