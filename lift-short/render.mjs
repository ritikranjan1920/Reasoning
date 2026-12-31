// render.mjs: draws the frames of shots.js in a browser without a window.
//   node render.mjs                all frames, 1080 x 1920        node render.mjs 10,11 --size=540x960    some, small
import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const need = createRequire(import.meta.url); let pw; try { pw = need('playwright'); } catch { pw = createRequire(process.execPath.replace(/bin\/node.*/, 'lib/node_modules/'))('playwright'); }
const HERE = path.dirname(fileURLToPath(import.meta.url)), FONTS = path.join(HERE, '../promo/fonts'), arg = (k, d) => process.argv.find((a) => a.startsWith(`--${k}=`))?.split('=')[1] ?? d;
const [W, H] = arg('size', '1080x1920').split('x').map(Number), out = path.resolve(arg('out', path.join(HERE, 'frames'))), pick = process.argv.slice(2).find((a) => !a.startsWith('--'));
fs.mkdirSync(path.join(out, 'clean'), { recursive: true });
const PAGE = `<!doctype html><meta charset=utf-8><style>@font-face{font-family:Poppins;font-weight:800;src:url(/fonts/Poppins-ExtraBold.ttf)}@font-face{font-family:Poppins;font-weight:700;src:url(/fonts/Poppins-Bold.ttf)}body{margin:0}</style><canvas id=c width=${W} height=${H}></canvas>
<script type=importmap>{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<script type=module>await Promise.all([document.fonts.load('800 40px Poppins'),document.fonts.load('700 40px Poppins')]); (await import('/engine/toon.js')).LOOK.noir = ${arg('noir', 0) ? 'true' : 'false'}; (await import('/engine/toon.js')).LOOK.people = ${+arg('people', 3)}; const m0 = await import('/shots.js'), m = ${JSON.stringify(arg('story', ''))} ? { SHOTS: (await import('/' + ${JSON.stringify(arg('story', ''))} + '.js')).SHOTS, start: (c, w, h, s) => m0.start(c, w, h, s, m.SHOTS) } : m0; window.list = m.SHOTS.map((s) => s.id); const film = await import('/films.js'); window.film = (id) => film.open(id, document.getElementById('c'), ${W}, ${H}, ${arg('ss', 2)}); const go = m.start(document.getElementById('c'), ${W}, ${H}, ${arg('ss', 2)}); window.shoot = (id) => go(id); window.ready = true;</script>`;
const kind = { '.js': 'text/javascript', '.ttf': 'font/ttf' };
const srv = http.createServer((q, a) => { const u = decodeURIComponent(q.url.split('?')[0]); if (u === '/') return a.writeHead(200, { 'content-type': 'text/html' }).end(PAGE); const f = u.startsWith('/fonts/') ? path.join(FONTS, path.basename(u)) : path.join(HERE, path.normalize(u)); if (!f.startsWith(HERE) && !f.startsWith(FONTS) || !fs.existsSync(f)) return a.writeHead(404).end(); a.writeHead(200, { 'content-type': kind[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(a); });
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); let bad = 0;
p.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|favicon|404/.test(m.text())) console.log('[page]', m.text().slice(0, 900)); }); p.on('pageerror', (e) => { bad = 1; console.log('[error]', e.stack); });
await p.goto(`http://127.0.0.1:${srv.address().port}/`); for (let i = 0; i < 200 && !bad && !(await p.evaluate(() => window.ready)); i++) await new Promise((r) => setTimeout(r, 100));
const save = (n, d) => fs.writeFileSync(path.join(out, n), Buffer.from(d.split(',')[1], 'base64'));
const film = arg('film'), looks = arg('looks');
if (looks && !bad) { await p.evaluate((i) => window.film(i), film); for (const [n, f, l] of JSON.parse(fs.readFileSync(looks))) { fs.writeFileSync(path.join(out, n + '.jpg'), Buffer.from((await p.evaluate(([a, b]) => window.frame(a, b), [f, l])).split(',')[1], 'base64')); } } else
if (film && !bad) { // node render.mjs --film=10 --from=0 --to=150 --every=1
  fs.rmSync(path.join(out, 'clean'), { recursive: true, force: true }); const n = await p.evaluate((i) => window.film(i), film), to = Math.min(+arg('to', n), n), t0 = Date.now();
  for (let f = +arg('from', 0); f < to && !bad; f += +arg('every', 1)) { const name = String(f).padStart(4, '0') + '.jpg'; if (fs.existsSync(path.join(out, name))) continue; fs.writeFileSync(path.join(out, name), Buffer.from((await p.evaluate((i) => window.frame(i), f)).split(',')[1], 'base64')); }
  console.log('film', film, ((Date.now() - t0) / 1000).toFixed(0) + ' s');
} else if (!bad) for (const id of (await p.evaluate(() => window.list)).filter((x) => (!pick && x !== 'cast') || pick && pick.split(',').some((q) => x.startsWith(q)))) { const t = Date.now(), r = await p.evaluate((i) => window.shoot(i), id); save(`clean/${id}.png`, r.clean); save(`${id}.png`, r.full); console.log(id, ((Date.now() - t) / 1000).toFixed(1) + ' s'); }
await b.close(); srv.close(); process.exit(bad);
