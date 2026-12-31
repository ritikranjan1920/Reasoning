// make-film.mjs: the whole film with one command: sounds, pictures, joining, checking.
//   node make-film.mjs edu                  full quality, 1080 x 1920
//   node make-film.mjs edu --quick          small and fast, to look at the acting
//   more: --workers=2  --gpu=on|off  --size=1080x1920  --skip-mix
// It goes on where it stopped. To draw everything again, delete out/<name>-<size>. To draw one shot again: --redo=13
import fs from 'node:fs'; import path from 'node:path'; import { spawn, spawnSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)); process.chdir(HERE);
const name = process.argv.slice(2).find((a) => !a.startsWith('--')) || 'edu', arg = (k, d) => process.argv.find((a) => a.startsWith(`--${k}=`))?.split('=')[1] ?? d, has = (k) => process.argv.includes(`--${k}`);
const size = arg('size', has('quick') ? '540x960' : '1080x1920'), dir = path.join('out', `${name}-${size}`), wav = path.join('out', `${name}.wav`), mp4 = path.join('out', `${name}-${size}.mp4`), FPS = 30, stop = (m) => { console.log(m); process.exit(1); };
const env = { ...process.env, PYTHONUTF8: '1' }, run = (c, a) => spawnSync(c, a, { env, encoding: 'utf8', maxBuffer: 1 << 28 });
if (run('ffmpeg', ['-version']).status !== 0) stop('ffmpeg was not found. Install it and open a new terminal.');
fs.mkdirSync(dir, { recursive: true });
if (!has('skip-mix') || !fs.existsSync(wav)) {
  const py = [['python3'], ['python'], ['py', '-3']].find(([c, ...a]) => run(c, [...a, '-c', 'import numpy']).status === 0); if (!py) stop('Python 3 with numpy was not found. See step 1 in START-HERE.md.');
  const r = run(py[0], [...py.slice(1), `mix_${name}.py`, wav]); if (r.status !== 0) stop(r.stderr); console.log('sound:', r.stdout.split('\n')[0]);
}
const J = JSON.parse(fs.readFileSync('voices/timing.json', 'utf8')), N = Math.floor(J.seconds * FPS), pic = (i) => path.join(dir, String(i).padStart(4, '0') + '.jpg');
for (const id of arg('redo', '').split(',').filter(Boolean)) { const i = J.shots.findIndex((s) => s.frame === id); if (i < 0) stop(`There is no shot ${id}.`); const a = Math.floor(J.shots[i].start * FPS), b = Math.min(N, Math.ceil((J.shots[i + 1]?.start ?? J.seconds) * FPS)); for (let f = a; f < b; f++) fs.rmSync(pic(f), { force: true }); }
const count = () => { let c = 0; for (let i = 0; i < N; i++) if (fs.existsSync(pic(i))) c++; return c; }, had = count(), t0 = Date.now(), W = +arg('workers', 3); let said = '';
if (had < N) {
  const tick = setInterval(() => { const c = count(), v = (c - had) / ((Date.now() - t0) / 1000); console.log(`${c} of ${N} pictures` + (v ? `, about ${Math.ceil((N - c) / v / 60)} min left` : '')); }, 15000);
  const miss = []; for (let i = 0; i < N; i++) if (!fs.existsSync(pic(i))) miss.push(i); const cut = (k) => (k >= W ? N : miss[Math.floor((miss.length * k) / W)]); // the missing pictures are shared out evenly
  const codes = await Promise.all([...Array(W)].map((_, k) => new Promise((ok) => { const p = spawn(process.execPath, ['render.mjs', `--film=${name}`, `--from=${cut(k)}`, `--to=${cut(k + 1)}`, `--size=${size}`, `--out=${dir}`, `--gpu=${arg('gpu', 'auto')}`]); const say = (d) => { const s = String(d).trim(); if (/^drawing with/.test(s) ? s !== said : s && !/^film /.test(s)) { said = s; console.log(s); } }; p.stdout.on('data', say); p.stderr.on('data', say); p.on('close', ok); })));
  clearInterval(tick); if (codes.some(Boolean) || count() < N) stop(`Stopped at ${count()} of ${N} pictures. Run the same command again to go on.`);
}
console.log('joining'); const r = run('ffmpeg', ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(dir, '%04d.jpg'), '-i', wav, '-frames:v', String(N), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', mp4]); if (r.status !== 0) stop(r.stderr);
// checks: length, black or frozen pictures, loudness
const q = run('ffmpeg', ['-hide_banner', '-i', mp4, '-vf', 'blackdetect=d=0.3:pix_th=0.06,freezedetect=n=0.0003:d=0.7', '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr, last = (re) => [...q.matchAll(re)].pop()?.[1];
console.log(`${mp4}: ${last(/frame=\s*(\d+)/g)} of ${N} pictures, ${(fs.statSync(mp4).size / 1e6).toFixed(1)} MB, ${last(/I:\s+(-?[\d.]+) LUFS/g)} LUFS, peak ${last(/Peak:\s+(-?[\d.]+) dBFS/g)} dBFS`);
console.log('black parts:', (q.match(/black_start:[^\n]*/g) || ['none']).join(' | ')); console.log('frozen parts:', (q.match(/freeze_(start|end): [\d.]+/g) || ['none']).join(' | '));
