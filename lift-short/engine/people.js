// people.js: our own cast. A person is built fresh for one pose: body, arms that reach a place (IK), hands with fingers, a head with a drawn face.
import { LOOK, THREE, V, lerp, clamp, smooth, hash, toon, canvasMap, grid, ball, egg, limb, strip, put, newId } from './toon.js';

const S = 1400;
/** a film may bend a pose before it is built: breath, blinks, speech */
export const ANIM = { pose: null };
const HEADS = new Map(), MAPS = new Map(), same = (k, f) => { if (!LOOK.film) return f(); k += LOOK.noir ? 'n' : ''; if (!MAPS.has(k)) { const t = f(); t.userData = { keep: 1 }; MAPS.set(k, t); } return MAPS.get(k); };
export const drop = (root) => root.traverse((m) => { if (!m.isMesh || m.userData.keep) return; m.geometry.dispose(); [m.material].flat().forEach((q) => { for (const t of [q.map, q.emissiveMap]) if (t && !t.userData.keep) t.dispose(); if (!q.userData.keep) q.dispose(); }); });
// ---------------------------------------------------------------- the face: x, y from -1 to 1 over the front of the head
function drawFace(c, skin, f, look, only) {
  const ink = '#24120f', shade = (hex, k) => '#' + new THREE.Color(hex).multiplyScalar(k).getHexString();
  if (!only) { c.fillStyle = skin; c.fillRect(0, 0, S, S); } else { c.fillStyle = '#000'; c.fillRect(0, 0, S, S); }
  c.save(); c.translate(S / 2, S / 2); c.scale(S / 2, -S / 2); c.lineCap = c.lineJoin = 'round';
  const line = (w, col = ink) => { c.lineWidth = w; c.strokeStyle = col; };
  const ell = (x, y, rx, ry, a = 0) => { c.beginPath(); c.ellipse(x, y, rx, ry, a, 0, Math.PI * 2); };
  const taper = (pts, w0, w1, col) => { // a brow or a crease that gets thinner
    const n = 40, q = (t) => { const [a, b, d] = pts, u = 1 - t; return [u * u * a[0] + 2 * u * t * b[0] + t * t * d[0], u * u * a[1] + 2 * u * t * b[1] + t * t * d[1]]; };
    c.fillStyle = col; for (let i = 0; i <= n; i++) { const [x, y] = q(i / n), w = lerp(w0, w1, i / n) * (0.55 + 0.45 * Math.sin(Math.PI * clamp(i / n * 0.9 + 0.1))); ell(x, y, w, w); c.fill(); } };
  const ex = look.eyeX ?? 0.34, ey = look.eyeY ?? 0.06, k = (look.eye ?? 1) * (f.size ?? 1), rx = 0.205 * k, ry = 0.25 * k;
  if (!only) {
    if (look.blush) for (const s of [-1, 1]) { const g = c.createRadialGradient(s * 0.5, -0.24, 0, s * 0.5, -0.24, 0.24); g.addColorStop(0, look.blush); g.addColorStop(1, look.blush.slice(0, 7) + '00'); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); }
    if (look.spots) for (const s of [-1, 1]) { c.fillStyle = 'rgba(232,84,66,.42)'; ell(s * 0.56, -0.2, 0.15, 0.12); c.fill(); }
    if (look.old) { for (const s of [-1, 1]) { taper([[s * 0.17, -0.2], [s * 0.35, -0.3], [s * 0.36, -0.47]], 0.011, 0.004, shade(skin, 0.55)); taper([[s * 0.2, -0.21], [s * 0.36, -0.29], [s * 0.52, -0.2]], 0.009, 0.004, shade(skin, 0.6));
        taper([[s * 0.62, 0.1], [s * 0.7, 0.14], [s * 0.76, 0.22]], 0.009, 0.003, shade(skin, 0.6)); taper([[s * 0.62, 0.03], [s * 0.7, 0.0], [s * 0.76, -0.05]], 0.009, 0.003, shade(skin, 0.6)); }
      for (const y of [0.53, 0.62]) taper([[-0.24, y], [0, y + 0.03], [0.24, y]], 0.007, 0.007, shade(skin, 0.68)); }
    if (look.beard) { c.fillStyle = look.beard; ell(0, -0.62, 0.62, 0.36); c.fill(); }
  }
  for (const s of [-1, 1]) {
    const o = f.open ?? 1, x = s * ex, top = ry * o, low = ry * 0.86;
    const eye = () => { c.beginPath(); c.moveTo(x - rx, ey - 0.01); c.bezierCurveTo(x - rx, ey + top * 1.3, x + rx, ey + top * 1.3, x + rx, ey - 0.01); c.bezierCurveTo(x + rx * 0.98, ey - low * 1.25, x - rx * 0.98, ey - low * 1.25, x - rx, ey - 0.01); c.closePath(); };
    if (f.shut) { if (!only) { line(0.03); c.beginPath(); c.moveTo(x - rx, ey); c.quadraticCurveTo(x, ey - 0.13, x + rx, ey); c.stroke(); } continue; }
    if (look.bead) { if (only) continue; const [dx, dy] = f.iris || [0, 0]; let px = x + dx * 0.05, py = ey + dy * 0.07, w = 0.105 * k, hh = 0.165 * k * Math.min(o, 1.15); 
      const fear = clamp((0.98 - (f.pupil ?? 1)) * 3.2) * clamp(o); if (fear > 0.02) { ell(x, ey + 0.01, 0.105 * k + 0.105 * fear, (0.13 * k + 0.125 * fear) * Math.min(o, 1.1)); c.fillStyle = '#fffdf6'; c.fill(); line(0.026, '#2a1510'); c.stroke(); } // black eyes turn white with fear
      const sm = 1 - 0.36 * fear; w *= sm; hh *= sm; px += dx * 0.05 * fear; py += dy * 0.055 * fear; c.fillStyle = '#1b0f0d'; ell(px, py, w, hh); c.fill(); c.fillStyle = '#fff'; ell(px + w * (0.28 + dx * 0.3), py + hh * (0.38 + dy * 0.25), w * 0.36, hh * 0.27); c.fill(); ell(px - w * 0.36, py - hh * 0.42, w * 0.16, hh * 0.12); c.fill();
      const [bi, bo] = f.brow || [0, 0], by = ey + 0.31 * (look.browY ?? 1); taper([[x - s * 0.13, by + bi * 0.12], [x, by + 0.05 + (bi + bo) * 0.05], [x + s * 0.16, by - 0.02 + bo * 0.12]], look.brow, look.brow * 0.7, look.browCol || '#2a1712'); continue; }
    eye(); c.save(); c.clip(); c.fillStyle = only ? '#8f949c' : '#fdfbf6'; c.fillRect(x - 0.4, ey - 0.4, 0.8, 0.8);
    if (!only) { c.fillStyle = 'rgba(120,110,160,.28)'; ell(x, ey + top * 1.02, rx * 1.2, ry * 0.36); c.fill(); }
    const [dx, dy] = f.iris || [0, 0], ir = 0.108 * k * (f.pupil ?? 1) * (look.irisK ?? 1), ix = x + dx * rx * 0.62, iy = ey + dy * ry * 0.6;
    if (!only) { c.fillStyle = look.iris || '#5b3218'; ell(ix, iy, ir, ir * 1.1); c.fill(); line(0.014); c.stroke(); }
    c.fillStyle = only ? '#000' : '#150a08'; if (only) { ell(ix, iy, ir, ir * 1.1); c.fill(); } else { ell(ix, iy, ir * 0.6, ir * 0.68); c.fill(); }
    c.fillStyle = '#fff'; ell(ix + ir * 0.36, iy + ir * 0.44, ir * 0.3, ir * 0.34); c.fill(); ell(ix - ir * 0.4, iy - ir * 0.42, ir * 0.14, ir * 0.15); c.fill(); if (look.sparkle && !only) { c.fillStyle = 'rgba(255,190,110,.55)'; ell(ix, iy - ir * 0.62, ir * 0.55, ir * 0.24); c.fill(); }
    if (look.lid && !only) { c.fillStyle = shade(skin, 0.86); c.fillRect(x - 0.4, ey + top * (0.42 + 0.3 * clamp((f.size ?? 1) - 1, 0, 0.2) * 5), 0.8, 0.5); line(0.014, shade(skin, 0.45)); c.beginPath(); c.moveTo(x - 0.4, ey + top * (0.42 + 0.3 * clamp((f.size ?? 1) - 1, 0, 0.2) * 5)); c.lineTo(x + 0.4, ey + top * (0.42 + 0.3 * clamp((f.size ?? 1) - 1, 0, 0.2) * 5)); c.stroke(); }
    c.restore();
    if (only) continue;
    eye(); line(0.018); c.stroke();
    line(0.034); c.beginPath(); c.moveTo(x - rx, ey - 0.01); c.bezierCurveTo(x - rx, ey + top * 1.3, x + rx, ey + top * 1.3, x + rx, ey - 0.01); c.stroke();
    if (look.lash) { line(0.022); for (const [a, b] of [[0.98, 0.0], [0.86, 0.45]]) { c.beginPath(); c.moveTo(x + s * rx * a, ey + top * b); c.lineTo(x + s * (rx * a + 0.075), ey + top * b + 0.055); c.stroke(); } }
    if (o < 0.8) taper([[x - rx * 0.9, ey + top * 1.12], [x, ey + top * 1.75], [x + rx * 0.9, ey + top * 1.12]], 0.007, 0.007, shade(skin, 0.6));
    const [bi, bo] = f.brow || [0, 0], by = ey + 0.335 * (look.browY ?? 1) + 0.03 * (o - 1);
    taper([[x - s * rx * 0.95, by + bi * 0.12], [x, by + 0.055 + (bi + bo) * 0.05], [x + s * rx * 1.1, by - 0.02 + bo * 0.12]], look.brow ?? 0.026, (look.brow ?? 0.026) * 0.55, look.browCol || '#2a1712');
  }
  if (!only) {
    c.fillStyle = shade(skin, 0.62); // under the nose
    if (!LOOK.people) for (const s of [-1, 1]) { ell(s * 0.052, -0.19, 0.017, 0.011, s * 0.3); c.fill(); }
    const m = f.mouth || 'flat', my = (look.mouthY ?? -0.46) + (f.my || 0), mw = f.mw ?? 1, lip = (!LOOK.noir && look.lip) || shade(skin, 0.6);
    const hole = (path, teeth, tongue) => { c.save(); path(); c.fillStyle = LOOK.noir ? '#1c1a1a' : '#4a1016'; c.fill(); c.clip(); if (tongue) { c.fillStyle = LOOK.noir ? '#8a8484' : '#c9545a'; ell(0, my + tongue, 0.14 * mw, 0.075); c.fill(); } if (teeth) { c.fillStyle = '#fffaf0'; c.fillRect(-0.4, my + teeth, 0.8, 0.3); if (look.gap) { c.fillStyle = '#4a1016'; c.fillRect(0.015, my + teeth - 0.02, 0.05, 0.3); } } c.restore(); path(); line(0.024, look.lip ? lip : ink); c.stroke(); };
    if (f.v) { const { w, h, c: up } = f.v, x = 0.155 * w * mw, o = 0.27 * h, cy = my + 0.045 * up; if (h < 0.09) { line(0.026); c.beginPath(); c.moveTo(-x, cy); c.quadraticCurveTo(0, my - 0.035 * up + 0.004, x, cy); c.stroke(); } else hole(() => { c.beginPath(); c.moveTo(-x, cy); c.bezierCurveTo(-x * 0.7, cy + o * 0.42 - 0.03 * up, x * 0.7, cy + o * 0.42 - 0.03 * up, x, cy); c.bezierCurveTo(x * 0.98, cy - o * 0.95, -x * 0.98, cy - o * 0.95, -x, cy); c.closePath(); }, o * 0.14, h > 0.35 ? -o * 0.72 : 0); }
    else if (m === 'flat') { line(0.026); c.beginPath(); c.moveTo(-0.13 * mw, my); c.quadraticCurveTo(0, my + (f.bend ?? 0.02), 0.13 * mw, my); c.stroke(); }
    if (!f.v && m === 'wavy') { line(0.026); c.beginPath(); c.moveTo(-0.17 * mw, my - 0.02); c.bezierCurveTo(-0.1, my + 0.07, -0.05, my + 0.05, 0, my - 0.005); c.bezierCurveTo(0.05, my - 0.05, 0.1, my + 0.02, 0.17 * mw, my - 0.02); c.stroke(); }
    if (!f.v && m === 'o') hole(() => ell(0, my, 0.095 * mw, 0.12), 0.075, -0.09);
    if (!f.v && m === 'talk') hole(() => { c.beginPath(); c.moveTo(-0.17 * mw, my + 0.045); c.quadraticCurveTo(0, my + 0.085, 0.17 * mw, my + 0.045); c.quadraticCurveTo(0.12, my - 0.13, 0, my - 0.13); c.quadraticCurveTo(-0.12, my - 0.13, -0.17 * mw, my + 0.045); c.closePath(); }, 0.012, -0.13);
    if (!f.v && m === 'scream') hole(() => { c.beginPath(); c.moveTo(-0.17 * mw, my + 0.03); c.bezierCurveTo(-0.16, my + 0.18, 0.16, my + 0.18, 0.17 * mw, my + 0.03); c.bezierCurveTo(0.21, my - 0.24, -0.21, my - 0.24, -0.17 * mw, my + 0.03); c.closePath(); }, 0.085, -0.17);
    if (!f.v && m === 'grin') hole(() => { c.beginPath(); c.moveTo(-0.26 * mw, my + 0.07); c.quadraticCurveTo(0, my + 0.0, 0.26 * mw, my + 0.07); c.quadraticCurveTo(0.17, my - 0.16, 0, my - 0.16); c.quadraticCurveTo(-0.17, my - 0.16, -0.26 * mw, my + 0.07); c.closePath(); }, -0.045, -0.15);
    if (!f.v && m === 'grit') hole(() => { c.beginPath(); c.moveTo(-0.2 * mw, my - 0.05); c.quadraticCurveTo(0, my + 0.12, 0.2 * mw, my - 0.05); c.quadraticCurveTo(0, my - 0.11, -0.2 * mw, my - 0.05); c.closePath(); }, -0.2, 0), line(0.012), [-0.1, 0, 0.1].forEach((x) => { c.beginPath(); c.moveTo(x, my + 0.03); c.lineTo(x, my - 0.075); c.stroke(); });
    if (look.bindi) { c.fillStyle = look.bindi; ell(0, 0.47, 0.042, 0.045); c.fill(); line(0.008, '#5a0d12'); c.stroke(); }
    const drop = (x, y, r) => { c.beginPath(); c.moveTo(x, y + r * 1.9); c.bezierCurveTo(x + r * 0.3, y + r, x + r, y + r * 0.4, x + r, y - r * 0.1); c.arc(x, y - r * 0.1, r, 0, -Math.PI, true); c.bezierCurveTo(x - r, y + r * 0.4, x - r * 0.3, y + r, x, y + r * 1.9); c.fillStyle = '#d9f0ff'; c.fill(); line(0.009, '#6d94b5'); c.stroke(); c.fillStyle = '#fff'; ell(x - r * 0.3, y - r * 0.1, r * 0.25, r * 0.36); c.fill(); };
    [[0.66, 0.3, 0.045], [-0.69, 0.12, 0.05], [0.6, -0.16, 0.036], [-0.58, 0.42, 0.036], [0.36, 0.56, 0.034], [-0.62, -0.26, 0.034]].slice(0, f.sweat || 0).forEach((a) => drop(...a));
    if (f.gloom) { c.fillStyle = `rgba(50,40,110,${f.gloom})`; const g = c.createLinearGradient(0, 0.75, 0, -0.1); g.addColorStop(0, `rgba(46,36,110,${f.gloom})`); g.addColorStop(1, 'rgba(46,36,110,0)'); c.fillStyle = g; c.fillRect(-1, -1, 2, 2); line(0.009, 'rgba(40,24,70,.55)'); for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(-0.3 + i * 0.12, 0.72); c.lineTo(-0.3 + i * 0.12, 0.5 - 0.06 * (i % 2)); c.stroke(); } }
  }
  c.restore();
}

// ---------------------------------------------------------------- hands
export const HANDS = { // how far each finger bends (thumb last), and how far they spread
  open: [[0.25, 0.2, 0.22, 0.3], 0.35, 0.16], relax: [[0.6, 0.65, 0.7, 0.8], 0.5, 0.05], grip: [[1.35, 1.4, 1.4, 1.4], 1.0, 0.0], point: [[0.06, 1.55, 1.6, 1.6], 1.1, 0.0], hold: [[0.95, 1.0, 1.0, 1.05], 0.75, 0.04], reach: [[0.42, 0.34, 0.4, 0.5], 0.25, 0.2], flat: [[0.05, 0.04, 0.05, 0.08], 0.2, 0.06], claw: [[0.85, 0.8, 0.85, 0.95], 0.6, 0.14] };
/** hand at the wrist: +y to the fingers, +z out of the palm; side 1 = right hand */
export function hand(skin, kind = 'relax', side = 1, { k = 1, thin = 1, nail = null, long = 1, id } = {}) {
  const g = new THREE.Group(), m = toon(skin), [bend, thumb, spread] = Array.isArray(kind) ? kind : HANDS[kind];
  put(g, ball((d) => V(d.x * 0.041 * (1 + 0.12 * d.y), 0.045 + d.y * 0.05, d.z * 0.019 - 0.002), 28, 18), m, { id: id ?? newId() });
  const finger = (base, dir, len, r, b, axis) => {
    const pts = [base.clone()], w = dir.clone(); let p = base.clone();
    [0.42, 0.33, 0.25].forEach((q, i) => { w.applyAxisAngle(axis, b * (i ? 0.95 : 0.7)); p = p.clone().addScaledVector(w, len * q); pts.push(p); });
    put(g, limb(pts, [r * 1.08, r, r * 0.94, r * 0.82], { n: 14, round: 12 }), m);
    if (nail) { const back = V().crossVectors(axis, w).multiplyScalar(-1), n = put(g, egg(r * 0.62, r * 0.95, r * 0.3), toon(nail), { ink: 0.6 }); n.position.copy(p).addScaledVector(back, r * 0.62); n.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(axis, w, V().crossVectors(axis, w))); }
  };
  [0, 1, 2, 3].forEach((i) => { const x = side * (-0.0285 + i * 0.019), a = side * (i - 1.5) * spread; finger(V(x, 0.078 + [0, 0.008, 0.005, -0.006][i], 0), V(Math.sin(a), Math.cos(a), 0), [0.068, 0.078, 0.072, 0.056][i] * long, 0.0112 * thin, bend[i], V(1, 0, 0)); });
  finger(V(-side * 0.034, 0.03, 0.004), V(-side * 0.72, 0.66, 0.24).normalize(), 0.062 * long, 0.0128 * thin, thumb * 0.62, V(0.35, side * 0.95, 0).normalize().multiplyScalar(1));
  g.scale.setScalar(k);
  return g;
}
export const aim = (obj, dir, palm) => { const y = V(...dir).normalize(), z = V(...palm); z.addScaledVector(y, -z.dot(y)).normalize(); obj.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(V().crossVectors(y, z), y, z)); return obj; };

// ---------------------------------------------------------------- the cast
const cloth = (draw, w = 1024, h = 1024) => canvasMap(w, h, draw);
export const CAST = {
  neha: { skin: '#dfa273', tall: 1.0, hipY: 0.76, sh: 0.155, neck: 0.05, R: 0.186, head: { w: 1, h: 1.13, jaw: 0.24, cheek: 0.05 }, limb: [0.25, 0.23], sleeve: '#e2a11f', long: 0.62,
    face: { lash: 1, blush: '#d8604a55', lip: '#a63c3c', iris: '#5a2f16', bindi: '#a3122a', mouthY: -0.47 },
    body: [[0.42, 0.215, 0.15], [0.62, 0.185, 0.135], [0.8, 0.142, 0.108], [0.95, 0.158, 0.118], [1.07, 0.158, 0.105], [1.135, 0.12, 0.08], [1.165, 0.052, 0.05]],
    map: () => cloth((c, w, h) => { c.fillStyle = '#e2a11f'; c.fillRect(0, 0, w, h); for (let j = 0; j < 17; j++) for (let i = 0; i < 26; i++) { const x = (i + (j % 2) / 2) * w / 26, y = j * h / 17 + 26; c.fillStyle = LOOK.noir ? '#6e6450' : '#b5451f'; for (let k = 0; k < 4; k++) { c.beginPath(); c.ellipse(x + Math.cos(k * 1.571) * 6, y + Math.sin(k * 1.571) * 8, 4.2, 5.6, 0, 0, 7); c.fill(); } }
      const hem = LOOK.noir ? '#4a4538' : '#8c2f1a'; c.fillStyle = hem; c.fillRect(0, h - 46, w, 46); c.fillStyle = '#f5cf6a'; c.fillRect(0, h - 54, w, 8); c.fillStyle = hem; c.beginPath(); c.moveTo(w / 2 - 26, 40); c.lineTo(w / 2 + 26, 40); c.lineTo(w / 2 + 12, 300); c.lineTo(w / 2 - 12, 300); c.fill(); c.fillStyle = '#f5cf6a'; for (let i = 0; i < 4; i++) { c.beginPath(); c.arc(w / 2, 130 + i * 44, 7, 0, 7); c.fill(); } }), legs: '#f3ead6', shoe: '#7a4b2a' },
  golu: { skin: '#d99865', tall: 0.74, hipY: 0.5, sh: 0.118, neck: 0.036, R: 0.178, head: { w: 1.05, h: 1.03, jaw: 0.1, cheek: 0.13 }, limb: [0.165, 0.155], sleeve: '#2f7fc4', long: 0.42,
    face: { eye: 1.12, eyeY: 0.0, blush: '#e0604a66', gap: 1, mouthY: -0.48, brow: 0.024, browY: 1.05 },
    body: [[0.4, 0.14, 0.11], [0.5, 0.14, 0.112], [0.62, 0.134, 0.108], [0.72, 0.128, 0.098], [0.79, 0.118, 0.085], [0.835, 0.085, 0.065], [0.855, 0.042, 0.042]],
    map: () => cloth((c, w, h) => { c.fillStyle = '#2f7fc4'; c.fillRect(0, 0, w, h); c.fillStyle = '#f7f2e2'; c.fillRect(0, h * 0.42, w, h * 0.13); c.fillStyle = '#f2c230'; c.fillRect(0, h * 0.58, w, h * 0.05); c.fillStyle = LOOK.noir ? '#444' : '#d8402f'; c.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 22 : 52; c.lineTo(w / 2 + Math.cos(a) * r * 0.9, h * 0.485 + Math.sin(a) * r); } c.fill(); }), legs: '#40352f', shorts: 1, shoe: '#d8402f' },
  dadi: { skin: '#d19a70', tall: 0.9, hipY: 0.66, sh: 0.15, neck: 0.045, R: 0.18, head: { w: 1.03, h: 1.06, jaw: 0.12, cheek: 0.09 }, limb: [0.22, 0.2], sleeve: '#7b2f4e', long: 0.5,
    face: { old: 1, eye: 0.88, brow: 0.021, browCol: '#a9a29c', iris: '#4a2e1e', mouthY: -0.49, lip: '#95564a' },
    body: [[0.1, 0.24, 0.19], [0.4, 0.215, 0.175], [0.66, 0.19, 0.155], [0.82, 0.165, 0.14], [0.93, 0.155, 0.12], [1.0, 0.115, 0.085], [1.03, 0.05, 0.05]],
    map: () => cloth((c, w, h) => { c.fillStyle = '#b9a5dc'; c.fillRect(0, 0, w, h); c.fillStyle = '#8f78bd'; for (let j = 0; j < 13; j++) for (let i = 0; i < 18; i++) { c.beginPath(); c.arc((i + (j % 2) / 2) * w / 18, j * h / 13, 6, 0, 7); c.fill(); } c.fillStyle = '#6b2c56'; c.fillRect(0, h - 70, w, 70); c.fillStyle = '#f0c860'; c.fillRect(0, h - 82, w, 9); }), shoe: '#5a3a28' },
  khanna: { skin: '#d79b6b', tall: 1.03, hipY: 0.76, sh: 0.2, neck: 0.066, R: 0.19, head: { w: 1.06, h: 1.08, jaw: -0.04, cheek: 0.13 }, limb: [0.25, 0.23], sleeve: '#cfe3ee', long: 0.95,
    face: { eye: 0.9, eyeY: 0.07, brow: 0.042, iris: '#3f2615', mouthY: -0.54, blush: '#d0604a44', beard: '#6d4a3a30' },
    body: [[0.66, 0.21, 0.18], [0.74, 0.232, 0.225], [0.86, 0.232, 0.232], [0.98, 0.21, 0.185], [1.08, 0.195, 0.14], [1.15, 0.14, 0.095], [1.185, 0.068, 0.065]],
    map: () => cloth((c, w, h) => { c.fillStyle = '#8e2430'; c.fillRect(0, 0, w, h); c.strokeStyle = '#7a1c28'; c.lineWidth = 5; for (let i = 0; i < 90; i++) { c.beginPath(); c.moveTo(i * w / 90, 0); c.lineTo(i * w / 90, h); c.stroke(); } const d = (y) => { c.beginPath(); for (let i = 0; i <= 28; i++) c.lineTo(i * w / 28, y + (i % 2 ? -20 : 20)); c.strokeStyle = '#e9c46a'; c.lineWidth = 9; c.stroke(); }; d(h * 0.55); d(h * 0.63);
      c.fillStyle = '#6d1822'; c.fillRect(0, h - 60, w, 60); c.fillStyle = '#dbeaf3'; c.beginPath(); c.moveTo(w / 2 - 105, 0); c.lineTo(w / 2 + 105, 0); c.lineTo(w / 2, 390); c.fill(); c.strokeStyle = '#6d1822'; c.lineWidth = 20; c.beginPath(); c.moveTo(w / 2 - 112, 0); c.lineTo(w / 2, 398); c.lineTo(w / 2 + 112, 0); c.stroke(); c.fillStyle = '#7f98a8'; for (const y of [130, 215, 295]) { c.beginPath(); c.arc(w / 2, y, 7, 0, 7); c.fill(); } }), legs: '#4c4a55', shoe: '#2a1c18' },
};

/** the same people drawn in another way */
export function styled(who) {
  const c = CAST[who], m = LOOK.people; if (!m) return c;
  const s = { ...c, head: { ...c.head }, face: { ...c.face } }, f = s.face, h = s.head, fat = (k) => (s.body = c.body.map(([y, x, z], i) => [y, i > 4 ? x : x * k, i > 4 ? z : z * k]));
  if (m === 1) { // big heads, big shining eyes low on the face, almost no nose
    s.R = c.R * 1.17; h.w *= 1.05; h.h *= 0.95; h.cheek += 0.07; h.jaw = Math.max(h.jaw, 0.08); s.neck *= 0.82; s.handK = 1.12; s.nose = 0.62; s.noseY = -0.24; fat(1.04);
    Object.assign(f, { eye: (f.eye ?? 1) * 1.2, eyeX: 0.375, eyeY: -0.08, irisK: 1.55, browY: 1.02, mouthY: (f.mouthY ?? -0.46) - 0.09, blush: '#f0604a88', sparkle: 1 });
  }
  if (m === 2) { // long faces, real noses, heavy eyelids: a newspaper cartoon
    s.R = c.R * 0.98; h.w *= { neha: 0.86, golu: 0.93, dadi: 0.9, khanna: 0.9 }[who]; h.h *= { neha: 1.16, golu: 1.08, dadi: 1.1, khanna: 1.2 }[who]; h.jaw = { neha: 0.34, golu: 0.12, dadi: 0.3, khanna: -0.1 }[who]; h.cheek = { neha: 0.02, golu: 0.12, dadi: 0.05, khanna: 0.06 }[who];
    s.nose = { neha: 1.05, golu: 1.12, dadi: 1.12, khanna: 1.3 }[who]; s.noseLong = { neha: 1.25, golu: 0.95, dadi: 1.0, khanna: 1.05 }[who]; s.noseY = -0.15; s.noseTint = 0.6; s.neck *= 0.86; s.thin = 0.88; fat({ neha: 0.93, golu: 1, dadi: 0.94, khanna: 1.02 }[who]);
    Object.assign(f, { eye: (f.eye ?? 1) * 0.86, eyeX: 0.265, eyeY: 0.12, lid: 1, browY: 1.22, mouthY: (f.mouthY ?? -0.46) - 0.05, irisK: 0.86 });
  }
  if (m === 3) { // round and simple: solid eyes without white, rosy cheeks and nose, a thick warm line
    s.R = c.R * 1.05; h.w *= 1.05; h.h *= 1.0; h.cheek *= 0.75; h.jaw *= 0.4; s.neck *= 0.95; s.nose = 1.12; s.noseY = -0.14; s.noseTint = 1.6; s.handK = 1.08; fat(1.08);
    Object.assign(f, { bead: 1, eyeX: 0.31, eyeY: 0.04, eye: (f.eye ?? 1) * 0.9, browY: 0.98, brow: (f.brow ?? 0.026) * 1.35, spots: 1, mouthY: (f.mouthY ?? -0.46) + 0.03 });
  }
  return s;
}
const headAt = (o) => (d) => { let x = d.x * o.w, y = d.y * o.h, z = d.z * 0.96; if (d.y < 0) x *= 1 - o.jaw * Math.pow(-d.y, 1.4); x += Math.sign(d.x) * o.cheek * Math.abs(d.x) * Math.exp(-(((d.y + 0.32) / 0.34) ** 2)); return V(x, y, z); };

function buildHead(who, spec, face) {
  if (!LOOK.film) return makeHead(who, spec, face);
  const k = who + LOOK.people + (LOOK.noir ? 'n' : '') , f = JSON.stringify(face); let h = HEADS.get(k);
  if (!h) { h = { g: makeHead(who, spec, face), f }; h.g.traverse((m) => { if (m.isMesh) { m.userData.keep = 1; [m.material].flat().forEach((q) => { q.userData.keep = 1; for (const t of [q.map, q.emissiveMap]) if (t) t.userData.keep = 1; }); } }); h.m = h.g.children[0].material; HEADS.set(k, h); }
  else if (h.f !== f) { h.f = f; for (const [t, only] of [[h.m.map, false], [h.m.emissiveMap, true]]) { const c = t.image.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); drawFace(c, spec.skin, face, spec.face, only); t.needsUpdate = true; } h.m.emissiveIntensity = face.shine ?? 0.12; }
  h.g.rotation.set(0, 0, 0); return h.g;
}
function makeHead(who, spec, face) {
  const g = new THREE.Group(), R = spec.R, at = headAt(spec.head), skin = spec.skin;
  const fmap = canvasMap(S, S, (c) => drawFace(c, skin, face, spec.face)), glow = canvasMap(S, S, (c) => drawFace(c, skin, face, spec.face, true));
  const geo = ball((d) => at(d).multiplyScalar(R), 96, 64), uv = geo.attributes.uv, p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const u = uv.getX(i), v = uv.getY(i), a = u * Math.PI * 2, b = v * Math.PI, d = V(-Math.sin(a) * Math.sin(b), -Math.cos(b), -Math.cos(a) * Math.sin(b)); let x = d.x, y = d.y; if (d.z < 0) { const l = Math.hypot(x, y) || 1e-3; x = x / l * 0.985; y = y / l * 0.985; } uv.setXY(i, 0.5 + x / 2, 0.5 + y / 2); }
  const id = newId(), mskin = toon(skin);
  put(g, geo, toon('#ffffff', { map: fmap, emissive: '#ffffff', emissiveMap: glow, glow: face.shine ?? 0.12 }), { id });
  const nose = put(g, who === 'khanna' ? egg(0.036, 0.034, 0.036) : who === 'dadi' ? egg(0.027, 0.036, 0.034) : egg(0.021, 0.029, 0.027), spec.noseTint ? toon('#' + new THREE.Color(skin).lerp(new THREE.Color('#d8452f'), 0.2 * spec.noseTint).getHexString()) : mskin, { id: spec.noseTint ? newId() : id, ink: 0.7 });
  nose.scale.set(spec.nose || 1, (spec.nose || 1) * (spec.noseLong || 1), spec.nose || 1);
  nose.position.set(0, (spec.noseY ?? -0.105) * R, R * 0.95);
  for (const s of [-1, 1]) { const e = put(g, egg(0.022, 0.04, 0.03), mskin); e.position.set(s * R * (spec.head.w + 0.02), -0.02 * R, -0.01); e.rotation.y = s * 0.35; const i = put(g, egg(0.012, 0.024, 0.014), toon('#' + new THREE.Color(skin).multiplyScalar(0.7).getHexString()), { ink: 0.5 }); i.position.set(s * R * (spec.head.w + 0.085), -0.02 * R, 0.008); }
  // hair: a second skin that rises out of the head where there is hair
  const shell = (mask, col, thick = 0.1, tex = true, step = 0.05) => { const m = tex ? canvasMap(1024, 512, (c, w, h) => { c.fillStyle = col; c.fillRect(0, 0, w, h); const dark = '#' + new THREE.Color(col).multiplyScalar(0.55).getHexString(), light = '#' + new THREE.Color(col).multiplyScalar(1.7).getHexString(); for (let i = 0; i < 130; i++) { const x = hash(i, 3) * w; c.strokeStyle = i % 5 ? dark : light; c.lineWidth = 1 + 2.5 * hash(i, 4); c.beginPath(); const y = hash(i, 5) * h * 0.7; c.moveTo(x, y); c.lineTo(x + (hash(i, 6) - 0.5) * 20, y + h * (0.12 + 0.3 * hash(i, 7))); c.stroke(); } }) : null;
    return put(g, ball((d) => { const k = smooth(-step, step, mask(d)); return at(d).multiplyScalar(R * (lerp(0.95, 1 + thick, k) + 0.006 * k * Math.sin(Math.atan2(d.x, d.y + 0.2) * 26))); }, 160, 100), toon(m ? '#ffffff' : col, { map: m, rim: 1.4 })); };
  const at3 = (x, y, z) => at(V(x, y, z).normalize()).multiplyScalar(R);
  if (who === 'neha') {
    const col = '#33201d'; shell((d) => (d.z > 0 ? d.y - (0.69 - 0.78 * Math.pow(Math.abs(d.x), 1.5)) + 0.35 * (1 - d.z) * (Math.abs(d.x) > 0.5 ? 1 : 0) : 0.62 + d.y * 0.8), col, 0.1);
    for (const s of [-1, 1]) put(g, limb([at3(s * 0.1, 0.78, 0.6).multiplyScalar(1.05), at3(s * 0.62, 0.55, 0.66).multiplyScalar(1.07), at3(s * 0.9, 0.05, 0.45).multiplyScalar(1.09), at3(s * 0.94, -0.42, 0.36).multiplyScalar(1.07), at3(s * 0.8, -0.72, 0.4).multiplyScalar(1.08)], [0.006, 0.022, 0.018, 0.011, 0.003], { squash: [[s, 0, 0.4], 0.6] }), toon(col, { rim: 1.4 }));
    const swing = spec.swing || 0; put(g, limb([V(0, 0.02, -R * 0.95), V(0.03 + swing * 0.3, -0.12, -R * 1.25), V(0.07 + swing, -0.27, -R * 1.02), V(0.1 + swing * 1.4, -0.42, -R * 0.85)], [0.05, 0.052, 0.042, 0.014]), toon(col, { rim: 1.4 }));
    put(g, new THREE.TorusGeometry(0.046, 0.013, 10, 24), toon('#1f8f8a')).position.set(0.004, 0.005, -R * 1.02);
    for (const s of [-1, 1]) put(g, egg(0.011, 0.02, 0.011), toon('#f0c94c'), { ink: 0.6 }).position.set(s * R * (spec.head.w + 0.07), -0.052, 0.012);
  }
  if (who === 'golu') {
    const col = '#241a1a'; shell((d) => (d.z > 0 ? d.y - (0.56 + 0.07 * Math.sin(d.x * 9 + 1) - 0.3 * d.x * d.x) + 0.3 * smooth(0.65, 0.95, Math.abs(d.x)) * (1 - d.z) : 0.3 + d.y), col, 0.12);
    for (let i = 0; i < 13; i++) { const a = -1.15 + i * 0.19, x = Math.sin(a), b = at3(x * 0.85, 0.82 - 0.2 * Math.abs(x), 0.5 - 0.25 * (i % 2)); put(g, limb([b.clone().multiplyScalar(0.98), b.clone().multiplyScalar(1.13).add(V(0.012, 0.008, 0.02)), b.clone().multiplyScalar(1.17).add(V(0.036 + 0.02 * hash(i), 0.022 * hash(i, 2) - 0.004, 0.036))], [0.028, 0.02, 0.003], { n: 10 }), toon(col, { rim: 1.4 }), { id: 900 }); }
  }
  if (who === 'dadi') {
    shell((d) => (d.z > 0 ? d.y - (0.66 - 0.66 * Math.pow(Math.abs(d.x), 1.6)) : 0.5), '#cfcbc8', 0.07);
    // the end of the saree over the head
    const veil = canvasMap(1024, 512, (c, w, h) => { c.fillStyle = '#b9a5dc'; c.fillRect(0, 0, w, h); c.fillStyle = '#8f78bd'; for (let j = 0; j < 9; j++) for (let i = 0; i < 26; i++) { c.beginPath(); c.arc((i + (j % 2) / 2) * w / 26, j * h / 9, 5, 0, 7); c.fill(); } });
    const edge = (d) => (d.y > -0.15 ? 0.3 : 0.3 - 0.4 * (-0.15 - d.y)) - 0.2 * Math.max(d.y, 0);
    put(g, ball((d) => { const k = smooth(-0.03, 0.03, -(d.z - edge(d) - 0.12 * smooth(0.4, 1, d.y))); const q = at(d).multiplyScalar(R * lerp(0.9, 1.17, k)); if (d.y < -0.2) { q.x *= 1 + 0.35 * (-0.2 - d.y) * k; q.y *= 1 + 0.25 * k * (-0.2 - d.y); } return q; }, 160, 100), toon('#ffffff', { map: veil }));
    const rim = []; for (let i = 0; i <= 14; i++) { const a = lerp(-2.45, 2.45, i / 14), y = Math.cos(a), x = Math.sin(a), z = edge(V(0, y, 0)) + 0.12 * smooth(0.4, 1, y), r = Math.sqrt(Math.max(1 - z * z, 0)); rim.push(at(V(x * r, y * r, z)).multiplyScalar(R * 1.165)); if (y < -0.2) rim[i].x *= 1.12; }
    put(g, limb(rim, [0.012, 0.0135, 0.012], { n: 70, round: 10 }), toon('#6b2c56'));
    // round glasses
    for (const s of [-1, 1]) { const t = put(g, new THREE.TorusGeometry(0.0485 * (R / 0.18) * (LOOK.people === 1 ? 1.16 : LOOK.people === 2 ? 0.86 : 1), 0.0045, 10, 40), toon('#5b4632'), { ink: 0.5 }); t.position.set(s * (LOOK.people ? (spec.face.eyeX * spec.head.w * R) : 0.063), LOOK.people ? spec.face.eyeY * spec.head.h * R - 0.003 : 0.006, R * (LOOK.people === 1 ? 0.965 : 0.985)); t.rotation.y = s * 0.3; put(g, limb([V(s * (LOOK.people ? spec.face.eyeX * spec.head.w * R + 0.045 * R / 0.18 : 0.109), LOOK.people ? spec.face.eyeY * spec.head.h * R : 0.012, R * 0.84), V(s * R * spec.head.w * 1.02, 0.012, 0.02)], [0.004, 0.004]), toon('#5b4632'), { ink: 0.5 }); }
    put(g, limb([V(-0.016, 0.014 + (LOOK.people ? spec.face.eyeY * spec.head.h * R - 0.006 : 0), R * 1.02), V(0, 0.02 + (LOOK.people ? spec.face.eyeY * spec.head.h * R - 0.006 : 0), R * 1.05), V(0.016, 0.014 + (LOOK.people ? spec.face.eyeY * spec.head.h * R - 0.006 : 0), R * 1.02)], [0.004, 0.004, 0.004]), toon('#5b4632'), { ink: 0.5 });
  }
  if (who === 'khanna') {
    const col = '#3a3130'; shell((d) => { const low = lerp(-0.5, -0.08, smooth(-0.35, 0.3, d.z)); return Math.min(0.36 + 0.1 * Math.abs(d.x) - d.y, d.y - low, 0.26 - d.z); }, col, 0.09);
    for (const [x, k] of [[-0.2, 1], [0, 1.1], [0.22, 0.9]]) put(g, limb([at3(x - 0.5, 0.75, 0.1).multiplyScalar(1.01), at3(x * 0.6, 0.98, 0.16).multiplyScalar(1.05), at3(x + 0.5, 0.75, 0.2).multiplyScalar(1.015)], [0.003, 0.006 * k, 0.002], { round: 8 }), toon(col));
    for (const s of [-1, 1]) put(g, limb([V(s * 0.002, -0.053, R * 1.0), V(s * 0.038, -0.066, R * 0.99), V(s * 0.078, -0.073, R * 0.87), V(s * 0.1, -0.05, R * 0.77)], [0.013, 0.019, 0.013, 0.003], { squash: [[0, 0, 1], 0.6] }), toon('#2c2322', { rim: 1.2 }), { id: 901 }).position.set(0, [0, -0.036, -0.034, -0.006][LOOK.people], [0, 0.002, 0.006, 0.004][LOOK.people]);
  }
  return g;
}

/** pose: { at: [x,y,z], yaw, lean: [forward, side], twist, look: [x,y,z] or turn: [yaw,pitch,roll], face, L: {to, dir, palm, hand, pole}, R: {...} } places are in the world */
export function person(scene, who, pose) {
  if (ANIM.pose) pose = ANIM.pose(who, pose);
  const spec = { ...styled(who), swing: pose.swing || 0 }, g = new THREE.Group();
  g.userData.actor = 1; g.position.set(...(pose.at || [0, 0, 0])); g.rotation.y = pose.yaw || 0; scene.add(g); g.updateMatrixWorld(true);
  const B = spec.body, y0 = B[0][0], y1 = B[B.length - 1][0], [lf, ls] = pose.lean || [0, 0], drop = pose.down || 0;
  const bend = (y) => { const k = clamp((y - spec.hipY * 0.8) / (y1 - spec.hipY * 0.8), 0, 1.2); return V(ls * k * k, y - drop * smooth(0, spec.hipY, y) - 0.35 * (lf * lf + ls * ls) * k * k, lf * k * k); };
  const col = (k) => new THREE.CatmullRomCurve3(B.map((b) => V(b[0], b[1], b[2]))).getPoint(k), tw = pose.twist || 0;
  const surf = (u, v, out = 1) => { const b = col(v), a = u * Math.PI * 2, c = bend(b.x), w = tw * v, x = -Math.sin(a) * b.y * out, z = -Math.cos(a) * b.z * out; return V(x * Math.cos(w) + z * Math.sin(w), 0, -x * Math.sin(w) + z * Math.cos(w)).add(c); };
  put(g, grid(72, 60, (u, v) => surf(u, v)), toon('#ffffff', { map: same('body' + who, spec.map), side: THREE.DoubleSide }), { red: who === 'khanna' ? 1 : 0 });
  // legs
  if (spec.legs) for (const s of [-1, 1]) { const x = s * spec.sh * 0.52, k = spec.hipY - drop; put(g, limb([V(x * 0.8, k - 0.05, 0), V(x * 1.1, k * 0.52, 0.02 + drop * 0.6), V(x * 1.1, 0.07, 0)], who === 'khanna' ? [0.1, 0.082, 0.075] : who === 'golu' ? [0.066, 0.05, 0.04] : [0.05, 0.06, 0.042]), toon(spec.shorts ? spec.skin : spec.legs)); if (spec.shorts) put(g, limb([V(x, k + 0.02, 0), V(x * 1.12, k * 0.56, 0.02)], [0.074, 0.078]), toon(spec.legs)); }
  for (const s of [-1, 1]) { const f = put(g, ball((d) => V(d.x * 0.046, Math.max(d.y, -0.6) * 0.045, d.z * 0.092), 32, 20), toon(LOOK.noir ? '#2a2a2a' : spec.shoe)); f.position.set(s * spec.sh * 0.6, 0.03, 0.045); f.rotation.y = s * 0.2; }
  // neck and head
  const neck = bend(y1), hc = neck.clone().add(V(ls * 0.12, spec.R * spec.head.h * 0.86, 0.012 + lf * 0.2));
  put(g, limb([neck.clone().add(V(0, -0.05, -0.005)), neck.clone().add(V(0, 0.03, 0)), hc.clone().add(V(0, -spec.R * 0.5, -0.02))], [spec.neck, spec.neck * 0.92, spec.neck * 0.92]), toon(spec.skin));
  const head = buildHead(who, spec, pose.face || {}); head.position.copy(hc); g.add(head);
  if (pose.look) { const p = g.worldToLocal(V(...pose.look)).sub(hc), yaw = Math.atan2(p.x, p.z), pitch = -Math.atan2(p.y, Math.hypot(p.x, p.z)); head.rotation.set(clamp(pitch, -0.75, 0.75), clamp(yaw, -1.35, 1.35), pose.roll || 0, 'YXZ'); } else { const [a, b, c] = pose.turn || [0, 0, 0]; head.rotation.set(b, a, c, 'YXZ'); }
  if (pose.nod) { head.rotation.x += pose.nod[0]; head.rotation.y += pose.nod[1]; head.rotation.z += pose.nod[2]; }
  // arms
  const [l1, l2] = spec.limb, long = who === 'khanna' || who === 'dadi' ? 1 : 1;
  for (const [name, s] of [['L', 1], ['R', -1]]) {
    const a = pose[name] || {}, w = tw * 0.9, sx = s * spec.sh * 0.93, top = bend(B[4][0] + 0.02), sh = V(sx * Math.cos(w), 0, -sx * Math.sin(w)).add(top);
    let to = a.to ? g.worldToLocal(V(...a.to)) : sh.clone().add(V(s * 0.07, -(l1 + l2) * 0.93, 0.05)); const line = to.clone().sub(sh), d = Math.max(line.length(), 1e-3), k = Math.max(1, d / ((l1 + l2) * 0.985)), A = l1 * k, C = l2 * k, dn = line.clone().divideScalar(d);
    const m = (A * A - C * C + d * d) / (2 * d), hgt = Math.sqrt(Math.max(A * A - m * m, 0)), pole = V(...(a.pole || [s * 0.7, -0.7, -0.35])); pole.addScaledVector(dn, -pole.dot(dn)).normalize();
    const el = sh.clone().addScaledVector(dn, m).addScaledVector(pole, hgt), r = (spec.limb[0] < 0.2 ? 0.031 : who === 'khanna' ? 0.05 : 0.036) * (spec.thin || 1);
    const armId = newId(), inn = sh.clone().add(V(-s * 0.05, -0.02, 0)), P = (t) => (t < 0.5 ? sh.clone().lerp(el, t * 2) : el.clone().lerp(to, t * 2 - 1));
    put(g, limb([sh, P(0.25), P(0.44), P(0.56), P(0.75), to], [r, r * 0.95, r * 0.88, r * 0.82, r * 0.72, r * 0.62], { n: 40 }), toon(spec.skin), { id: armId });
    const e = who === 'neha' ? 0.74 : who === 'golu' ? 0.38 : who === 'dadi' ? 0.42 : 0.92, sl = [inn, sh, P(e * 0.35), P(Math.min(e * 0.7, 0.5)), P(e)], sr = r * 1.42;
    put(g, limb(sl, [sr * 0.9, sr * 1.08, sr, sr * 0.95, sr * (who === 'khanna' ? 0.8 : 1.0)], { n: 40 }), toon(spec.sleeve));
    if (who === 'khanna') put(g, limb([P(e - 0.04), P(e + 0.02)], [sr * 0.86, sr * 0.86], { n: 6 }), toon('#a9c6d6'));
    if (who === 'dadi') for (const q of [0.83, 0.88]) { const b = put(g, new THREE.TorusGeometry(r * 0.86, 0.006, 8, 28), toon(q > 0.85 ? '#d3343c' : '#f0c94c'), { ink: 0.5 }); b.position.copy(P(q)); b.quaternion.setFromUnitVectors(V(0, 0, 1), to.clone().sub(el).normalize()); }
    const h = hand(spec.skin, a.hand || 'relax', -s, { id: armId, k: (who === 'golu' ? 0.86 : who === 'khanna' ? 1.16 : 1) * (spec.handK || 1) }), fore = to.clone().sub(el).normalize(), un = (q) => V(...q).applyQuaternion(g.quaternion.clone().invert()).toArray();
    h.position.copy(to).addScaledVector(a.dir ? V(...un(a.dir)).normalize() : fore, -0.004); aim(h, a.dir ? un(a.dir) : fore.toArray(), a.palm ? un(a.palm) : [-s * 0.9, 0, 0.3]); g.add(h);
  }
  // things that lie on the body
  const sash = (path, wide, out, mat) => { const c = new THREE.CatmullRomCurve3(path.map(([u, v]) => V(u, v, 0))); put(g, grid(10, 60, (s, t) => { const p = c.getPoint(t), T = c.getTangent(t), n = V(-T.y, T.x, 0).multiplyScalar((s - 0.5) * wide); const q = surf(p.x + n.x * 0.55, clamp(p.y + n.y, 0.02, 0.985), out + 0.02 * Math.sin(s * 15)); return q; }, { wrap: false }), mat); };
  if (who === 'neha') { const teal = toon('#1f8f8a', { side: THREE.DoubleSide, map: null }); sash([[0.3, 0.955], [0.37, 0.9], [0.5, 0.77], [0.63, 0.9], [0.7, 0.955]], 0.12, 1.2, teal); for (const s of [-1, 1]) { const t = bend(1.1), k = 0.05 * (pose.fly || 0); put(g, strip([[[s * 0.085, t.y + 0.055, t.z + 0.045], [0.075, -0.03, 0.03]], [[s * 0.115, t.y + 0.05, t.z - 0.06], [0.1, -0.03 * s, 0.02]], [[s * 0.14, t.y - 0.08, t.z - 0.14], [0.12, 0, 0.0]], [[s * 0.15 + k * s, 0.8, -0.155 - k], [0.13, 0, 0]], [[s * 0.17 + 2 * k * s, 0.5, -0.2 - 2 * k], [0.15, 0, 0]]], 30, 10, 0.007), teal); } }
  if (who === 'dadi') { const shawl = same('shawl', () => canvasMap(256, 1024, (c, w, h) => { c.fillStyle = '#7b2f4e'; c.fillRect(0, 0, w, h); c.fillStyle = '#c98a3a'; for (let i = 0; i < 26; i++) { c.save(); c.translate(w / 2, i * h / 26 + 20); c.rotate(Math.PI / 4); c.fillRect(-9, -9, 18, 18); c.restore(); } c.fillRect(6, 0, 10, h); c.fillRect(w - 16, 0, 10, h); })); sash([[0.2, 0.42], [0.27, 0.7], [0.36, 0.88], [0.44, 0.7], [0.56, 0.5], [0.7, 0.36]], 0.24, 1.1, toon('#ffffff', { map: shawl, side: THREE.DoubleSide })); }
  if (who === 'khanna') for (const s of [-1, 1]) { const n = bend(1.17); put(g, strip([[[s * 0.012, n.y - 0.035, n.z + 0.085], [0.012, -0.03, 0.0]], [[s * 0.055, n.y + 0.012, n.z + 0.07], [0.03, -0.05, 0.02]], [[s * 0.088, n.y + 0.015, n.z + 0.0], [0.03, -0.05, 0.0]]], 16, 6), toon('#e9f3f9', { side: THREE.DoubleSide })); }
  g.updateMatrixWorld(true);
  return { group: g, head };
}
