// films.js: moving shots. The set and the lamps are built once; people are built again for every picture, as a pure function of time.
import { THREE, V, toon, openPicture, RIM, lerp, clamp, smooth, hash } from './engine/toon.js';
import { person, HANDS } from './engine/people.js';
import { lift, torch } from './engine/set.js';
import { words, stranger } from './shots.js';

const FPS = 30, mix = (a, b, k) => a.map((x, i) => lerp(x, b[i], k));
/** values at seconds, soft between them */
const keys = (list) => (t) => { let i = 0; while (i < list.length - 2 && t > list[i + 1][0]) i++; const [a, x] = list[i], [b, y] = list[i + 1], k = smooth(a, b, t); return Array.isArray(x) ? mix(x, y, k) : lerp(x, y, k); };
const wob = (t, seed, speed = 1) => { const s = t * speed + seed * 17.3, i = Math.floor(s), k = s - i, u = k * k * (3 - 2 * k); return lerp(hash(i, seed), hash(i + 1, seed), u) * 2 - 1; };
const blink = (t, list) => { let o = 1; for (const b of list) o = Math.min(o, clamp(Math.abs(t - b) / 0.075 - 0.15, 0, 1)); return o; };
const finger = (a, b, k) => { const [x, y, z] = HANDS[a], [p, q, r] = HANDS[b]; return [mix(x, p, k), lerp(y, q, k), lerp(z, r, k)]; };

const FILMS = {
  10: { seconds: 5, box: ['GATE KHOLOGE', 'YA WAIT?'], who: '???', say: 'Haath do. Main kheench leta hoon.', cap: 200, says: [2.75, 2.98, 3.35, 3.6, 3.9, 4.12],
    set(s) {
      const g = lift(s, { hide: ['gate'], building: false, lamp: 1 }).car, L = {}; g.traverse((m) => { if (m.material?.emissiveIntensity > 1.5) L.tube = m.material; });
      const spot = (from, col, a, soft) => { const l = new THREE.SpotLight(col, 0, 0, a, soft, 0.9); l.position.set(...from); l.castShadow = true; l.shadow.mapSize.set(2048, 2048); l.shadow.camera.near = 0.05; l.shadow.bias = -0.0008; l.shadow.normalBias = 0.012; s.add(l, l.target); return l; };
      L.lamp = spot([0.05, 2.17, 0.12], '#fff0d8', 1.35, 0.2); L.lamp.target.position.set(0, 0, 0.1); L.moon = spot([0.5, 3.0, 2.6], '#7c9dff', 0.6, 0.35); L.moon.target.position.set(0, 1.2, 0.1); L.torch = spot([0, 1, 0.6], '#ffe3a0', 0.75, 0.5);
      L.warm = new THREE.HemisphereLight('#bcd6e8', '#8a6a5a', 0); L.cold = new THREE.HemisphereLight('#4a62b8', '#241c3a', 0); L.fill = new THREE.PointLight('#8fa8ff', 0, 0, 1); L.fill.position.set(0.5, 1.7, 2.4); L.near = new THREE.PointLight('#ffd99a', 0, 2.2, 1); L.front = new THREE.PointLight('#fff0d8', 0, 0, 1); L.front.position.set(0, 1.75, 0.75); s.add(L.warm, L.cold, L.fill, L.near, L.front); return L;
    },
    act(s, t, L) {
      // the tube dies: on, off, on, gone
      const on = t < 0.2 ? 1 : t < 0.27 ? 0.12 : t < 0.4 ? 0.85 : t < 0.47 ? 0.05 : t < 0.56 ? 0.5 : 0.5 * Math.exp(-(t - 0.56) * 14), dark = 1 - Math.min(on, 1);
      L.tube.emissiveIntensity = 2.2 * on; L.lamp.intensity = 9 * on; L.front.intensity = 1.5 * on; L.warm.intensity = 0.62 * on; L.cold.intensity = 1.05 * dark; L.fill.intensity = 1.1 * dark; L.moon.intensity = 11 * dark * smooth(0.45, 1.2, t);
      RIM.value.set(0.2, 0.34, 0.4).multiplyScalar(on).add(new THREE.Color(0.26, 0.56, 1.3).multiplyScalar(dark));
      const up = (a, b = a + 0.45) => smooth(a, b, t), shake = (n, k) => k * wob(t, n, 13), air = (n) => 0.012 * Math.sin(t * 3.4 + n);
      // the hand: out of the dark above, slowly, then it waits and asks
      const drop = 1.35 * (1 - smooth(0.85, 2.55, t)) + 0.03 * Math.sin(t * 2.1) + 0.035 * Math.exp(-Math.max(t - 2.5, 0) * 3) * Math.sin(Math.max(t - 2.5, 0) * 9), call = Math.max(0, Math.sin((t - 2.75) * 4.6)) * smooth(2.7, 2.9, t) * (1 - smooth(4.2, 4.6, t)), sway = 0.025 * Math.sin(t * 1.7);
      const f = finger('reach', 'hold', 0.62 * call); f[0] = f[0].map((b, i) => b + 0.13 * Math.sin(t * 3.1 + i * 1.1)); const hp = [0.17 + sway, 1.79 + drop, 1.33];
      if (t > 0.8) stranger(s, [[0.62, 2.9 + drop, 1.85], [0.42 + sway * 0.5, 2.25 + drop, 1.6], hp], [-0.2 + sway, -0.95, -0.2 - 0.12 * call], [-0.25, 0.2, -1], f, 1, 1.9);
      const eyes = [hp[0], Math.min(hp[1], 2.35) - 0.02, 1.15];
      // Golu sees it first and moves back against Neha; the torch follows his eyes
      const g1 = up(0.72, 1.05), gl = mix([-0.5 + 0.5 * smooth(0.1, 0.5, t), 1.0, 1.7], eyes, g1), th = [0.0 + shake(3, 0.006), 0.8 + shake(4, 0.008) + 0.0 * g1, 0.5];
      person(s, 'golu', { at: [-0.2 + 0.03 * up(1.1, 1.5), 0, 0.36 - 0.06 * up(1.1, 1.5)], yaw: 0.35, lean: [-0.05 * up(1.1, 1.5) + shake(5, 0.004), shake(6, 0.004)], look: gl, face: { open: 1.12 * blink(t, [0.3, 3.35]), shut: blink(t, [0.3, 3.35]) < 0.12, size: 1.08 + 0.06 * g1, pupil: lerp(0.95, 0.62, g1), brow: [0.9, -0.5], mouth: t < 1.05 ? 'flat' : t < 1.9 ? 'o' : 'wavy', iris: [lerp(-0.25, 0.1, g1), lerp(0, 0.55, g1)], sweat: t > 1.4 ? 3 : 2, shine: 0.3 * dark + 0.1 }, L: { to: th, hand: 'grip', dir: mix([0.1, 0.3, 0.9], [0.1, 0.8, 0.5], g1), palm: [-0.6, -0.3, 0] } });
      const td = mix([0.05, 0.05, 0.95], [0.12, 0.75, 0.5], g1), tp = [th[0] - 0.01, th[1] + 0.09, th[2] + 0.05], tk = t < 0.6 ? 0.15 : 1 - 0.35 * (hash(Math.floor(t * 15), 9) > 0.86 ? 1 : 0); torch(s, tp, td); L.torch.position.set(tp[0] + td[0] * 0.13, tp[1] + td[1] * 0.13, tp[2] + td[2] * 0.13); L.torch.target.position.set(tp[0] + td[0] * 2, tp[1] + td[1] * 2, tp[2] + td[2] * 2); L.torch.intensity = 3.4 * tk; L.near.position.set(0, 1.12, 1.0); L.near.intensity = 0.72 * tk * dark;
      // Neha looks for the light, then sees the hand; at the end she sees what Khanna is doing
      const n1 = up(0.95, 1.3), n2 = up(4.05, 4.35), nl = mix(mix([0.5 * Math.sin(t * 5), 1.5 + 0.5 * smooth(0.1, 0.4, t), 1.6], eyes, n1), [0.62, 1.45, 0.75], n2), nb = blink(t, [0.52, 2.2, 4.02]);
      person(s, 'neha', { at: [-0.02, 0, -0.1], yaw: 0.1 + 0.18 * n2, lean: [-0.02 - 0.06 * up(1.25, 1.6) + air(1), 0.0], look: nl, face: { open: 1.12 * nb, shut: nb < 0.12, size: 1.05 + 0.08 * n1, pupil: lerp(0.95, 0.64, n1), mouth: t < 1.2 ? 'flat' : t < 4.15 ? 'o' : 'scream', mw: t < 4.15 ? 0.85 + 0.2 * n1 : 0.8, brow: [0.9, -0.5], iris: mix(mix([0.2 * Math.sin(t * 5), 0.2], [0.05, 0.5], n1), [0.55, 0.05], n2), sweat: t > 2 ? 3 : 1, shine: 0.3 * dark + 0.1 }, R: { to: mix([-0.25, 0.8, 0.12], [-0.24, 0.95, 0.24], up(1.3, 1.7)), hand: 'open', dir: [-0.2, -0.3, 0.7], palm: [-0.1, -0.4, -1] } });
      const d1 = up(1.2, 1.6), db = blink(t, [0.75, 2.9]);
      person(s, 'dadi', { at: [-0.46, 0, -0.22], yaw: 0.4, lean: [0.02 + air(2), 0.03 * d1], look: mix([-0.2, 1.1, 1.5], eyes, d1), face: { open: 1.1 * db, shut: db < 0.12, pupil: lerp(0.95, 0.75, d1), mouth: t < 1.5 ? 'wavy' : 'o', brow: [0.9, -0.6], iris: [0.2, lerp(-0.1, 0.5, d1)], sweat: 2, shine: 0.3 * dark + 0.1 } });
      // Khanna is afraid for a moment, understands it as help, and reaches up
      const k1 = up(1.4, 1.75), k2 = up(2.95, 3.3), k3 = smooth(3.35, 4.75, t), kb = blink(t, [0.6, 2.75]), hang = [0.237, 0.66, -0.085], mid = [0.2, 1.0, 0.42], high = [0.21, 1.47, 0.72 ];
      const hand = mix(mix(hang, mid, k3), mix(mid, high, k3), k3);
      person(s, 'khanna', { at: [0.5, 0, -0.08], yaw: -0.25, lean: [0.09 * k3 + air(3), 0.03 * k2 - 0.05 * k3], look: mix([0.3, 1.9, 1.4], eyes, k1), face: { open: 1.1 * kb, shut: kb < 0.12, size: 1 + 0.05 * k1 * (1 - k2), pupil: lerp(1, 0.75, k1 * (1 - k2)), mouth: t < 1.6 ? 'flat' : t < 3.08 ? 'o' : 'grin', bend: -0.04, mw: t < 3.08 ? 0.9 : 0.65 + 0.25 * k2, brow: mix([-0.3, 0.2], [0.8, 0.6], Math.max(k1, k2)), iris: [-0.2, lerp(0.1, 0.5, k1)], shine: 0.3 * dark + 0.1 }, R: { to: hand, hand: finger('relax', 'reach', k3), dir: mix([0.05, -1, 0.1], [-0.05, 0.85, 0.5], smooth(0.1, 0.6, k3)), palm: mix([0.9, 0, 0.3], [0.1, -0.5, 0.9], k3), pole: [-0.5, -0.9, 0.1] } });
      const push = smooth(0, 5, t); return { eye: [0.03 + 0.012 * wob(t, 21, 1.3), lerp(1.26, 1.17, push) + 0.008 * wob(t, 22, 1.3), lerp(3.2, 2.82, push)], look: [0.03, lerp(1.36, 1.47, smooth(0.6, 2.6, t)), 0], fov: 43, bloom: 0.6, vignette: lerp(0.55, 0.8, dark), sat: 1.15 };
    } },
};

export function open(id, canvas, W, H, SS) {
  const F = FILMS[id], draw = openPicture(canvas, W, H, SS), s = new THREE.Scene(), L = F.set(s), stay = new Set(s.children), flat = document.createElement('canvas'); flat.width = W; flat.height = H; const c = flat.getContext('2d'), cam = new THREE.PerspectiveCamera(40, W / H, 0.03, 60);
  window.frame = (n, look = {}) => {
    const t = n / FPS, v = { ...F.act(s, t, L), ...look }; cam.fov = v.fov; cam.position.set(...v.eye); cam.lookAt(...v.look); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); draw(s, cam, v); c.drawImage(canvas, 0, 0); if (!look.bare) words(c, W, H, { ...F, upto: F.says.filter((x) => t >= x).length });
    for (const o of [...s.children]) if (!stay.has(o)) { s.remove(o); o.traverse((m) => { if (m.isMesh) { m.geometry.dispose(); [m.material].flat().forEach((q) => { q.map?.dispose(); q.emissiveMap?.dispose(); q.dispose(); }); } }); }
    return flat.toDataURL('image/jpeg', 0.95);
  };
  return F.seconds * FPS;
}
