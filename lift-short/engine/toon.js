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
export const RIM = { value: new THREE.Color(0, 0, 0) };
export function toon(color, { map = null, side = THREE.FrontSide, emissive = null, glow = 1, emissiveMap = null, rim = 1, ...more } = {}) {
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
export function put(group, geo, mat, { id = ID++, crease = 0, ink = 1, cast = true, take = true, line = true } = {}) {
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = cast; m.receiveShadow = take; m.frustumCulled = false;
  m.userData = { id, crease, ink, line };
  group.add(m);
  return m;
}
export const box = (w, h, d, x = 0, y = 0, z = 0) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);

// ---------------------------------------------------------------- the picture
const BUF = () => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { uId: { value: 0 }, uCrease: { value: 0 }, uInk: { value: 1 } },
  vertexShader: 'out vec3 vN; out float vZ; void main() { vN = normalMatrix * normal; vec4 p = modelViewMatrix * vec4(position, 1.0); vZ = -p.z; gl_Position = projectionMatrix * p; }',
  fragmentShader: 'layout(location = 0) out vec4 a; layout(location = 1) out vec4 b; in vec3 vN; in float vZ; uniform float uId, uCrease, uInk; void main() { vec3 n = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0); a = vec4(n, uCrease); b = vec4(uId, vZ, uInk, 1.0); }' });
const FLAT = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const quad = (uniforms, fragmentShader) => new FullScreenQuad(new THREE.ShaderMaterial({ uniforms, fragmentShader, vertexShader: FLAT, depthTest: false, depthWrite: false }));

export function openPicture(canvas, W, H, SS = 2) {
  const renderer = new THREE.WebGLRenderer({ canvas, preserveDrawingBuffer: true });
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
  const INK = quad({ tC: { value: null }, tN: { value: null }, tI: { value: null }, tA: { value: null }, uPx: { value: px }, uR: { value: 1.9 * SS * W / 1080 }, uLine: { value: new THREE.Color(0.012, 0.006, 0.012) }, uApx: { value: new THREE.Vector2(1 / W, 1 / H) } }, `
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
  const draw = (q, to) => { renderer.setRenderTarget(to); q.render(renderer); };
  return (scene, camera, look = {}) => {
    renderer.setRenderTarget(colour); renderer.setClearColor(look.back || 0x05060c, 1); renderer.clear(); renderer.render(scene, camera);
    const swap = [];
    const sh = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false;
    scene.traverse((o) => { if (!o.isMesh) return; swap.push([o, o.material, o.visible]);
      if (o.userData.line === false) { o.visible = false; return; }
      const m = BUF(); m.uniforms.uId.value = o.userData.id; m.uniforms.uCrease.value = o.userData.crease; m.uniforms.uInk.value = o.userData.ink; o.material = m; });
    const bg = scene.background; scene.background = null;
    renderer.setRenderTarget(buf); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(scene, camera);
    swap.forEach(([o, m, v]) => { if (o.material !== m) o.material.dispose(); o.material = m; o.visible = v; }); scene.background = bg; renderer.shadowMap.autoUpdate = sh;
    const T = Math.tan(camera.fov * Math.PI / 360), A = AO.material.uniforms, K = INK.material.uniforms, B = BLUR.material.uniforms, G = GRADE.material.uniforms;
    A.tN.value = K.tN.value = buf.textures[0]; A.tI.value = K.tI.value = buf.textures[1]; A.uTan.value.set(T * camera.aspect, T); draw(AO, ao);
    K.tC.value = colour.texture; K.tA.value = ao.texture; draw(INK, inked);
    B.t.value = colour.texture; B.cut.value = look.cut ?? 1.75; B.d.value.set(1.4 / (W >> 2), 0); draw(BLUR, b1); B.t.value = b1.texture; B.cut.value = 0; B.d.value.set(0, 1.4 / (H >> 2)); draw(BLUR, b2);
    G.tC.value = inked.texture; G.tB.value = b2.texture; G.uTint.value.set(...(look.tint || [1, 1, 1])); G.uLift.value.set(...(look.lift || [0, 0, 0])); G.uExp.value = look.exposure ?? 1; G.uVig.value = look.vignette ?? 0.55; G.uSat.value = look.sat ?? 1.12; G.uBloom.value = look.bloom ?? 0.5;
    draw(GRADE, null);
  };
}
