// toon.js: cel shading, ink lines, soft contact shadows and the final grade. Everything is geometry made by code.
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
export { THREE };
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const lerp = (a, b, k) => a + (b - a) * k;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
export const hash = (n, s = 0) => { const x = Math.sin(n * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };

// ---------------------------------------------------------------- materials
const ramp = (() => {
  const n = 128, d = new Uint8Array(n * 4);
  for (let i = 0; i < n; i++) {
    const x = i / (n - 1), v = 0.16 + 0.44 * smooth(0.5, 0.53, x) + 0.4 * smooth(0.72, 0.76, x);
    d.set([v * 255, v * 255, v * 255, 255], i * 4);
  }
  const t = new THREE.DataTexture(d, n, 1);
  t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
  return t;
})();
export const LOOK = { noir: false, people: 3, film: false }; // people: 0 first design, 1 to 3 other ways to draw the same cast
export const LINE = { value: new THREE.Color(0.012, 0.006, 0.012) }; // // in the ink look red belongs to danger only: other red things turn grey
export const RIM = { value: new THREE.Color(0, 0, 0) };
const KEPT = new Map();
/** in a film a plain paint is made once */
export function toon(color, o = {}) { if (!LOOK.film || o.map || o.emissive || o.emissiveMap || o.transparent) return paint(color, o); const k = color + '|' + (o.side || 0) + '|' + (o.rim ?? 1); if (!KEPT.has(k)) { const m = paint(color, o); m.userData.keep = 1; KEPT.set(k, m); } return KEPT.get(k); }
function paint(color, { map = null, side = THREE.FrontSide, emissive = null, glow = 1, emissiveMap = null, rim = 1, ...more } = {}) {
  const m = new THREE.MeshToonMaterial({ color, map, side, gradientMap: ramp, ...more });
  if (emissive) { m.emissive = new THREE.Color(emissive); m.emissiveIntensity = glow; m.emissiveMap = emissiveMap; }
  m.onBeforeCompile = (s) => {
    s.uniforms.uRim = RIM; s.uniforms.uRimK = { value: rim };
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uRim; uniform float uRimK;')
      .replace('#include <opaque_fragment>', `float edge = 1.0 - max(dot(normal, normalize(vViewPosition)), 0.0);
        outgoingLight += uRim * uRimK * smoothstep(0.62, 0.7, edge) * smoothstep(-0.25, 0.4, normal.y + 0.3 * normal.x) * (0.25 + diffuseColor.rgb);
        #include <opaque_fragment>`);
  };
  return m;
}
export function canvasMap(w, h, draw, repeat) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); }
  return t;
}

// ---------------------------------------------------------------- shapes
/** a skin over (u, v); u goes round when wrap is on */
export function grid(nu, nv, at, { wrap = true } = {}) {
  const pos = [], uv = [], ix = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const p = at(i / nu, j / nv); pos.push(p.x, p.y, p.z); uv.push(i / nu, j / nv); }
  const W = nu + 1;
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * W + i; ix.push(a, a + 1, a + W, a + 1, a + W + 1, a + W); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(ix);
  g.computeVertexNormals();
  if (wrap) {
    const n = g.attributes.normal, P = g.attributes.position;
    let out = 0;
    for (let j = 0; j <= nv; j++) {
      const c = V(); for (let i = 0; i < nu; i++) c.add(V().fromBufferAttribute(P, j * W + i)); c.divideScalar(nu);
      for (let i = 0; i < nu; i++) out += V().fromBufferAttribute(n, j * W + i).dot(V().fromBufferAttribute(P, j * W + i).sub(c));
    }
    if (out < 0) { for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 1]] = [ix[i + 1], ix[i]]; g.setIndex(ix); g.computeVertexNormals(); }
    const N = g.attributes.normal;
    for (let j = 0; j <= nv; j++) {
      const a = V().fromBufferAttribute(N, j * W).add(V().fromBufferAttribute(N, j * W + nu)).normalize();
      N.setXYZ(j * W, a.x, a.y, a.z); N.setXYZ(j * W + nu, a.x, a.y, a.z);
    }
    for (const j of [0, nv]) { // a pole: all points lie together
      if (V().fromBufferAttribute(P, j * W).distanceTo(V().fromBufferAttribute(P, j * W + (nu >> 1))) > 1e-5) continue;
      const s = V(); for (let i = 0; i <= nu; i++) s.add(V().fromBufferAttribute(N, (j ? j - 1 : 1) * W + i)); s.normalize();
      for (let i = 0; i <= nu; i++) N.setXYZ(j * W + i, s.x, s.y, s.z);
    }
  }
  return g;
}
export const ball = (at, nu = 64, nv = 40) => grid(nu, nv, (u, v) => { const a = u * Math.PI * 2, b = v * Math.PI; return at(V(-Math.sin(a) * Math.sin(b), -Math.cos(b), -Math.cos(a) * Math.sin(b))); });
export const egg = (x, y, z) => ball((d) => d.multiply(V(x, y, z)), 40, 24);
/** a round limb through points; radii one per point; flat = [axis, factor] squeezes it */
export function limb(points, radii, { n = 28, round = 18, squash = null, caps = true } = {}) {
  const c = new THREE.CatmullRomCurve3(points.map((p) => (p.isVector3 ? p : V(...p))), false, 'centripetal'), F = c.computeFrenetFrames(n, false), rows = [];
  // frames that do not twist
  let nrm = F.normals[0].clone(), last = F.tangents[0].clone();
  const r = (t) => { const s = t * (radii.length - 1), i = Math.min(radii.length - 2, Math.floor(s)), k = s - i; return lerp(radii[i], radii[i + 1], k * k * (3 - 2 * k)); };
  const mid = [];
  for (let i = 0; i <= n; i++) {
    const T = F.tangents[i], q = new THREE.Quaternion().setFromUnitVectors(last, T);
    nrm = nrm.clone().applyQuaternion(q); last = T.clone();
    mid.push([c.getPoint(i / n), T, nrm, V().crossVectors(T, nrm), r(i / n)]);
  }
  const C = caps ? 5 : 0;
  for (let k = 0; k < C; k++) { const [p, T, N, B, R] = mid[0], a = (k / C) * Math.PI / 2; rows.push([p.clone().addScaledVector(T, -R * Math.cos(a)), N, B, R * Math.sin(a) + 1e-6]); }
  mid.forEach(([p, , N, B, R]) => rows.push([p, N, B, R]));
  for (let k = C - 1; k >= 0; k--) { const [p, T, N, B, R] = mid[n], a = (k / C) * Math.PI / 2; rows.push([p.clone().addScaledVector(T, R * Math.cos(a)), N, B, R * Math.sin(a) + 1e-6]); }
  return grid(round, rows.length - 1, (u, v) => {
    const [p, N, B, R] = rows[Math.round(v * (rows.length - 1))], a = u * Math.PI * 2, o = V().addScaledVector(N, Math.cos(a) * R).addScaledVector(B, Math.sin(a) * R);
    if (squash) { const ax = V(...squash[0]).normalize(); o.addScaledVector(ax, o.dot(ax) * (squash[1] - 1)); }
    return o.add(p);
  });
}
/** cloth: a strip along points with a side direction and a width for each */
export const strip = (rows, n = 24, m = 8, wave = 0) => {
  const P = new THREE.CatmullRomCurve3(rows.map((r) => V(...r[0]))), S = new THREE.CatmullRomCurve3(rows.map((r) => V(...r[1])));
  return grid(m, n, (u, v) => { const p = P.getPoint(v), s = S.getPoint(v), nrm = V().crossVectors(P.getTangent(v), s).normalize();
    return p.addScaledVector(s, u - 0.5).addScaledVector(nrm, wave * Math.sin(u * 14 + v * 3)); }, { wrap: false });
};

let ID = 1;
export const newId = () => ID++;
/** put a shape into a group. id: things with the same id get no line between them; crease: lines on hard edges; ink: how strong the line is */
export function put(group, geo, mat, { id = ID++, crease = 0, ink = 1, cast = true, take = true, line = true, red = 0 } = {}) {
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = cast; m.receiveShadow = take; m.frustumCulled = false;
  m.userData = { id, crease, ink, line, red };
  group.add(m);
  return m;
}
export const box = (w, h, d, x = 0, y = 0, z = 0) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);

// ---------------------------------------------------------------- the picture
const POOL = [];
const BUF = () => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { uId: { value: 0 }, uCrease: { value: 0 }, uInk: { value: 1 }, uRed: { value: 0 } },
  vertexShader: 'out vec3 vN; out float vZ; void main() { vN = normalMatrix * normal; vec4 p = modelViewMatrix * vec4(position, 1.0); vZ = -p.z; gl_Position = projectionMatrix * p; }',
  fragmentShader: 'layout(location = 0) out vec4 a; layout(location = 1) out vec4 b; in vec3 vN; in float vZ; uniform float uId, uCrease, uInk, uRed; void main() { vec3 n = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0); a = vec4(n, uCrease); b = vec4(uId, vZ, uInk, uRed); }' });
const FLAT = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const quad = (uniforms, fragmentShader) => new FullScreenQuad(new THREE.ShaderMaterial({ uniforms, fragmentShader, vertexShader: FLAT, depthTest: false, depthWrite: false }));

export function openPicture(canvas, W, H, SS = 2) {
  const renderer = new THREE.WebGLRenderer({ powerPreference: "high-performance", canvas, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const w = W * SS, h = H * SS, rt = (ww, hh, o = {}) => new THREE.WebGLRenderTarget(ww, hh, { type: THREE.HalfFloatType, depthBuffer: false, ...o });
  const colour = rt(w, h, { depthBuffer: true }), buf = rt(w, h, { depthBuffer: true, count: 2, type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }),
    ao = rt(W, H), inked = rt(w, h), b1 = rt(W >> 2, H >> 2), b2 = rt(W >> 2, H >> 2);
  const px = new THREE.Vector2(1 / w, 1 / h);
  const AO = quad({ tN: { value: null }, tI: { value: null }, uTan: { value: new THREE.Vector2() } }, `
    uniform sampler2D tN, tI; uniform vec2 uTan; varying vec2 vUv;
    vec3 at(vec2 u) { float z = texture2D(tI, u).g; if (z == 0.0) z = 1e3; return vec3((u * 2.0 - 1.0) * uTan * z, -z); }
    void main() { vec3 p = at(vUv), n = texture2D(tN, vUv).xyz; if (p.z < -900.0) { gl_FragColor = vec4(1.0); return; } float s = 0.0, spin = 6.2832 * fract(52.9829 * fract(dot(gl_FragCoord.xy, vec2(0.0671, 0.00584))));
      for (int i = 0; i < 18; i++) { float k = (float(i) + 0.5) / 18.0, a = spin + float(i) * 2.4; vec2 o = vec2(cos(a), sin(a)) * k * 0.24 / (-p.z * uTan) * 0.5; vec3 d = at(vUv + o) - p; float l = length(d);
        s += max(dot(d / max(l, 1e-4), n) - 0.12, 0.0) * smoothstep(0.34, 0.05, l); }
      gl_FragColor = vec4(vec3(clamp(1.0 - 2.0 * s / 18.0, 0.0, 1.0)), 1.0); }`);
  const INK = quad({ tC: { value: null }, tN: { value: null }, tI: { value: null }, tA: { value: null }, uPx: { value: px }, uR: { value: 1.9 * SS * W / 1080 * (LOOK.people === 3 ? 1.3 : LOOK.people === 2 ? 0.8 : 1) }, uLine: LINE, uApx: { value: new THREE.Vector2(1 / W, 1 / H) } }, `
    uniform sampler2D tC, tN, tI, tA; uniform vec2 uPx, uApx; uniform float uR; uniform vec3 uLine; varying vec2 vUv;
    float ring(float r, vec4 i0, vec4 n0) { float s = 0.0; for (int k = 0; k < 12; k++) { float a = float(k) * 0.5236; vec2 o = vec2(cos(a), sin(a)) * r * uPx; vec4 i = texture2D(tI, vUv + o), n = texture2D(tN, vUv + o);
        float e = 0.0; if (abs(i.r - i0.r) > 0.5) e = max(i.b, i0.b); else { vec2 o2 = -o; float zb = texture2D(tI, vUv + o2).g; if (abs(i.g + zb - 2.0 * i0.g) > 0.035 * i0.g) e = i0.b;
          if (n0.a > 0.5 && dot(n.xyz, n0.xyz) < 0.72) e = max(e, 0.8 * i0.b * n0.a); } s += e; } return s / 12.0; }
    void main() { vec4 i0 = texture2D(tI, vUv), n0 = texture2D(tN, vUv); vec3 c = texture2D(tC, vUv).rgb; float a = 0.0; for (int x = -2; x < 2; x++) for (int y = -2; y < 2; y++) a += texture2D(tA, vUv + (vec2(x, y) + 0.5) * uApx).r; a /= 16.0;
      c *= mix(vec3(0.16, 0.13, 0.26), vec3(1.0), a); float near = clamp(2.1 / max(i0.g, 0.3), 0.45, 1.25), e = i0.g == 0.0 ? 0.0 : max(ring(uR * near, i0, n0), ring(uR * near * 0.5, i0, n0));
      gl_FragColor = vec4(mix(c, uLine, smoothstep(0.10, 0.34, e)), 1.0); }`);
  const BLUR = quad({ t: { value: null }, d: { value: new THREE.Vector2() }, cut: { value: 0 } }, `uniform sampler2D t; uniform vec2 d; uniform float cut; varying vec2 vUv;
    void main() { vec3 s = vec3(0.0); float w = 0.0; for (int i = -12; i <= 12; i++) { float k = exp(-float(i * i) / 60.0); s += k * max(min(texture2D(t, vUv + d * float(i)).rgb, vec3(8.0)) - cut, 0.0); w += k; } gl_FragColor = vec4(s / w, 1.0); }`);
  const GRADE = quad({ tC: { value: null }, tB: { value: null }, uPx: { value: px }, uTint: { value: V(1, 1, 1) }, uLift: { value: V(0, 0, 0) }, uExp: { value: 1 }, uVig: { value: 0.5 }, uSat: { value: 1.12 }, uBloom: { value: 0.5 }, uSeed: { value: 1 } }, `
    uniform sampler2D tC, tB; uniform vec2 uPx; uniform vec3 uTint, uLift; uniform float uExp, uVig, uSat, uBloom, uSeed; varying vec2 vUv;
    void main() { vec3 c = vec3(0.0); for (int x = 0; x < ${SS}; x++) for (int y = 0; y < ${SS}; y++) { vec3 q = texture2D(tC, vUv + (vec2(x, y) - ${((SS - 1) / 2).toFixed(1)}) * uPx).rgb * uExp; c += q / (1.0 + 0.28 * max(max(q.r, q.g), q.b)); } c /= ${(SS * SS).toFixed(1)};
      c = c * 1.16 * uTint + uLift + texture2D(tB, vUv).rgb * uBloom; vec2 r = vUv - 0.5; c *= 1.0 - uVig * smoothstep(0.22, 0.85, length(r * vec2(0.95, 1.0)) * 1.25);
      float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = max(mix(vec3(l), c, uSat), 0.0); c = mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
      c += (fract(sin(dot(gl_FragCoord.xy + uSeed, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) * 0.018; gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0); }`);
  // looks: 1 = old printed comic, 2 = hand-painted film poster, 3 = ink night with one colour
  const graded = rt(W, H, { type: THREE.UnsignedByteType }), STYLE = quad({ t: { value: graded.texture }, tN: { value: null }, uS: { value: 0 }, uP: { value: new THREE.Vector2(1 / W, 1 / H) }, uK: { value: W / 1080 } }, `
    uniform sampler2D t, tN; uniform int uS; uniform vec2 uP; uniform float uK; varying vec2 vUv;
    float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
    float lum(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }
    float edge(vec2 u, float r) { vec4 a = texture2D(tN, u); float e = 0.0; for (int k = 0; k < 8; k++) { float w = float(k) * 0.7854; vec2 o = vec2(cos(w), sin(w)) * r * uP * uK; vec4 b = texture2D(tN, u + o), d = texture2D(tN, u - o); e += abs(b.r - a.r) > 0.5 ? max(a.b, b.b) : (abs(b.g + d.g - 2.0 * a.g) > 0.035 * a.g ? a.b : 0.0); } return e / 8.0; }
    float dots(vec2 px, float ang, float cell, float amount) { float s = sin(ang), c = cos(ang); vec2 q = mat2(c, -s, s, c) * px / cell; float d = length(fract(q) - 0.5); return smoothstep(0.06, -0.06, d - 0.72 * sqrt(clamp(amount, 0.0, 1.0))); }
    void main() { vec2 px = gl_FragCoord.xy / uK; vec3 c = texture2D(t, vUv).rgb;
      if (uS == 1) { vec2 o = vec2(2.6, -1.6) * uP * uK; c = vec3(texture2D(t, vUv + o).r, c.g, texture2D(t, vUv - o).b); float l = lum(c), line = smoothstep(0.13, 0.05, lum(texture2D(t, vUv).rgb));
        c = pow(c, vec3(0.78)); vec3 q = floor(c * 5.0 + 0.5) / 5.0; q = mix(vec3(lum(q)), q, 1.35); float sh = clamp(1.05 - 1.75 * pow(l, 0.75), 0.0, 0.85); vec3 ink = vec3(0.10, 0.09, 0.26);
        vec3 light = mix(q, vec3(1.0, 0.93, 0.78), 0.10) * 1.12; c = mix(light, mix(light * 0.45, ink, 0.55), dots(px, 0.6, 9.5, sh)); c = mix(c, vec3(1.0, 0.86, 0.42), 0.30 * dots(px, 1.25, 9.5, clamp(l * 1.5 - 0.62, 0.0, 0.6)));
        c = mix(c, vec3(0.07, 0.05, 0.10), line); float paper = 0.93 + 0.09 * vn(px * 0.55) - 0.05 * vn(px * 0.03); c = mix(vec3(0.10, 0.08, 0.10), vec3(0.99, 0.94, 0.82), c) * paper; }
      if (uS == 2) { vec3 best = c; float bv = 1e9; float a = 3.0 * vn(px * 0.006) + 0.7; mat2 r = mat2(cos(a), -sin(a), sin(a), cos(a)); for (int k = 0; k < 4; k++) { vec2 s = vec2(k == 0 || k == 3 ? 1.0 : -1.0, k < 2 ? 1.0 : -1.0); vec3 m = vec3(0.0), v = vec3(0.0); for (int i = 0; i < 6; i++) for (int j = 0; j < 4; j++) { vec3 q = texture2D(t, vUv + r * (vec2(float(i) * 1.9, float(j) * 1.1) * s) * uP * uK).rgb; m += q; v += q * q; } m /= 24.0; v = abs(v / 24.0 - m * m); float w = v.r + v.g + v.b; if (w < bv) { bv = w; best = m; } }
        c = best; float l = lum(c); vec2 b = r * px; float stroke = vn(vec2(b.x * 0.022, b.y * 0.19)) * 0.65 + vn(vec2(b.x * 0.05, b.y * 0.5)) * 0.35; c = mix(vec3(l), c, 1.4); c = mix(c * vec3(0.62, 0.95, 1.08) + vec3(0.0, 0.035, 0.05), c * vec3(1.22, 1.03, 0.72) + vec3(0.07, 0.025, 0.0), smoothstep(0.16, 0.6, l)); c *= 0.78 + 0.5 * stroke; c = pow(max(c, 0.0), vec3(0.86)); c *= 0.95 + 0.08 * vn(px * 0.8); }
      if (uS == 3) { float mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b)), sat = (mx - mn) / max(mx, 0.02), l = lum(c); float may = 0.0; for (int i = 0; i < 4; i++) may += step(0.5, mod(texture2D(tN, vUv + (vec2(i & 1, i >> 1) - 0.5) * uP * 0.9).a, 2.0)) * 0.25; float red = may * smoothstep(0.25, 0.45, sat) * smoothstep(0.03, 0.12, c.r) * smoothstep(0.72, 0.52, c.g / max(c.r, 0.01));
        float g = pow(smoothstep(0.015, 0.60, l), 0.82); g = (floor(g * 6.0) + smoothstep(0.35, 0.65, fract(g * 6.0) + 0.16 * (vn(px * 0.45) - 0.5))) / 6.0; vec3 d = mix(vec3(0.035, 0.05, 0.085), vec3(0.86, 0.87, 0.82), pow(g, 1.05)); float hatch = smoothstep(0.55, 0.75, sin((px.x + px.y) * 0.62 + 2.0 * vn(px * 0.05))) * smoothstep(0.42, 0.16, l) * smoothstep(0.03, 0.08, l); d = mix(d, d * 0.45, hatch); c = mix(d, vec3(0.93, 0.13, 0.10) * (0.36 + 0.95 * c.r), red); c *= 0.95 + 0.09 * vn(px * 0.6); }
      float actor = step(1.5, texture2D(tN, vUv).a), dark = smoothstep(0.16, 0.05, lum(c));
      if (uS == 4) { vec2 q = vUv - 0.5, u = 0.5 + q * (0.80 + 0.42 * dot(q, q)); float tear = step(0.985, h(vec2(floor(px.y / 14.0), 3.0))) * 0.012; vec3 s = texture2D(t, u + vec2(tear, 0.0)).rgb; float l = 0.0; for (int i = -2; i <= 2; i++) l += lum(texture2D(t, u + vec2(float(i) * 1.6 + tear * 900.0, 0.0) * uP * uK).rgb) * 0.2;
        l = min(l, lum(s) * 1.25 + 0.03); l = smoothstep(0.02, 0.80, l * 1.12); l = 0.05 + 0.86 * l; l += (h(floor(px / 2.0)) - 0.5) * 0.13; c = mix(vec3(0.015, 0.05, 0.035), vec3(0.74, 0.98, 0.83), l); c *= 0.80 + 0.20 * sin(px.y * 1.57); c *= smoothstep(0.80, 0.30, length(q * vec2(0.92, 0.82))); }
      if (uS == 5) { float wob = 2.4; vec2 u = vUv + (vec2(vn(px * 0.05), vn(px * 0.05 + 40.0)) - 0.5) * wob * 2.0 * uP * uK; float e = smoothstep(0.12, 0.45, edge(u, 2.6)), l = lum(texture2D(t, u).rgb); vec3 mud = mix(vec3(0.42, 0.17, 0.10), vec3(0.55, 0.24, 0.14), vn(px * 0.012)) * (0.86 + 0.24 * vn(px * 0.35)) * (0.93 + 0.12 * vn(px * vec2(0.9, 0.05)));
        float drawn = max(e, actor * smoothstep(0.13, 0.05, l) * 0.0); vec3 g = texture2D(t, u).rgb; float hatch = smoothstep(0.25, 0.6, sin((px.x * 0.8 + px.y) * 0.42 + 2.0 * vn(px * 0.03))) , fill = actor * (smoothstep(0.50, 0.62, l) * 0.86 + smoothstep(0.24, 0.32, l) * (1.0 - smoothstep(0.50, 0.62, l)) * hatch * 0.62); float chalk = 0.72 + 0.4 * vn(px * 0.7); c = mix(mud, vec3(0.97, 0.94, 0.86), clamp(max(e * 0.95, fill) * chalk, 0.0, 1.0)); }
      if (uS == 6) { float e = smoothstep(0.10, 0.40, edge(vUv, 1.9)); vec3 glow = vec3(0.0); for (int i = 0; i < 40; i++) { float a = float(i) * 2.4, r = 2.0 + 0.62 * float(i); vec2 u = vUv + vec2(cos(a), sin(a)) * r * uP * uK; float q = edge(u, 1.9); vec3 k = texture2D(t, u + vec2(cos(a), sin(a)) * 7.0 * uP * uK).rgb; k = pow(k / max(max(k.r, max(k.g, k.b)), 0.03), vec3(2.6)); glow += q * k * exp(-r / 13.0); }
        vec3 own = vec3(0.0); for (int i = 0; i < 8; i++) { float a = float(i) * 0.785; own += texture2D(t, vUv + vec2(cos(a), sin(a)) * 8.0 * uP * uK).rgb; } own = pow(own / max(max(own.r, max(own.g, own.b)), 0.03), vec3(2.4)); float back = 0.35 + 0.65 * actor; c = vec3(0.012, 0.010, 0.030) + actor * (c * 0.12 + pow(own + 0.02, vec3(0.8)) * 0.10 * lum(c) + vec3(0.62, 0.80, 1.0) * 0.75 * smoothstep(0.50, 0.68, lum(c)) * smoothstep(0.42, 0.20, max(max(c.r, c.g), c.b) - min(min(c.r, c.g), c.b))) + glow * 0.42 * back + e * (own * 0.9 + 0.38) * back; }
      if (uS == 7) { float fire = 0.96 + 0.0; vec2 q = (vUv - vec2(0.52, 0.50)) * vec2(0.8, 1.0); vec3 cloth = mix(vec3(1.0, 0.74, 0.30), vec3(0.42, 0.10, 0.03), smoothstep(0.02, 0.72, length(q))) * (0.92 + 0.10 * sin(px.x * 0.9) * sin(px.y * 0.9)) * (0.9 + 0.16 * vn(px * 0.01)); float l = lum(c), e = edge(vUv, 3.2);
        float far = smoothstep(0.10, 0.4, edge(vUv, 1.6)); cloth *= 1.0 - 0.45 * far; vec3 hue = c / max(max(c.r, max(c.g, c.b)), 0.04); vec3 skin = cloth * mix(vec3(0.20, 0.07, 0.03), hue * vec3(1.0, 0.72, 0.55), 0.18 + 0.75 * smoothstep(0.14, 0.62, l)); float rim = edge(vUv, 13.0) * (1.0 - smoothstep(0.05, 0.3, edge(vUv, 8.0))); vec2 cell = fract(px / 11.0) - 0.5; float hole = smoothstep(0.30, 0.20, length(cell)) * smoothstep(0.12, 0.2, rim); skin = mix(skin, cloth * 1.25, hole * 0.9); skin = mix(skin, vec3(0.06, 0.02, 0.015), smoothstep(0.1, 0.35, e)); float white = smoothstep(0.56, 0.72, l) * smoothstep(0.34, 0.18, max(max(c.r, c.g), c.b) - min(min(c.r, c.g), c.b)); skin = mix(skin, vec3(1.0, 0.86, 0.55), white * 0.85); c = mix(cloth, skin, actor); c = mix(c, vec3(0.05, 0.02, 0.015), actor * dark * 0.85); }
      gl_FragColor = vec4(clamp(c, 0.0, 1.0), 1.0); }`);
  const draw = (q, to) => { renderer.setRenderTarget(to); q.render(renderer); };
  return (scene, camera, look = {}) => {
    renderer.setRenderTarget(colour); renderer.setClearColor(look.back || 0x05060c, 1); renderer.clear(); renderer.render(scene, camera);
    const swap = []; let used = 0;
    const sh = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false;
    scene.traverse((o) => { if (!o.isMesh) return; swap.push([o, o.material, o.visible]);
      if (o.userData.line === false) { o.visible = false; return; }
      const m = POOL[used] || (POOL[used] = BUF()); used++; m.uniforms.uId.value = o.userData.id; m.uniforms.uCrease.value = o.userData.crease; m.uniforms.uInk.value = o.userData.ink; let who = 0; for (let q = o; q; q = q.parent) if (q.userData.actor) who = 1; m.uniforms.uRed.value = (o.userData.red ? 1 : 0) + 2 * who; o.material = m; });
    const bg = scene.background; scene.background = null;
    renderer.setRenderTarget(buf); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(scene, camera);
    swap.forEach(([o, m, v]) => { o.material = m; o.visible = v; }); scene.background = bg; renderer.shadowMap.autoUpdate = sh;
    const T = Math.tan(camera.fov * Math.PI / 360), A = AO.material.uniforms, K = INK.material.uniforms, B = BLUR.material.uniforms, G = GRADE.material.uniforms;
    A.tN.value = K.tN.value = buf.textures[0]; A.tI.value = K.tI.value = buf.textures[1]; A.uTan.value.set(T * camera.aspect, T); draw(AO, ao);
    K.tC.value = colour.texture; K.tA.value = ao.texture; draw(INK, inked);
    B.t.value = colour.texture; B.cut.value = look.cut ?? 1.75; B.d.value.set(1.4 / (W >> 2), 0); draw(BLUR, b1); B.t.value = b1.texture; B.cut.value = 0; B.d.value.set(0, 1.4 / (H >> 2)); draw(BLUR, b2);
    G.tC.value = inked.texture; G.tB.value = b2.texture; G.uTint.value.set(...(look.tint || [1, 1, 1])); G.uLift.value.set(...(look.lift || [0, 0, 0])); G.uExp.value = look.exposure ?? 1; G.uVig.value = look.vignette ?? 0.55; G.uSat.value = look.sat ?? 1.12; G.uBloom.value = look.bloom ?? 0.5;
    if (look.style) { draw(GRADE, graded); STYLE.material.uniforms.uS.value = look.style; STYLE.material.uniforms.tN.value = buf.textures[1]; draw(STYLE, null); } else draw(GRADE, null);
  };
}
