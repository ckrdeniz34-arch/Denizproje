// CC0 hareketleri 30 kare/sn yerel dönüş + kök konumu olarak tek ikili dosyaya döker.  node anim_dok.mjs <rig> <çıktı>
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import fs from 'fs'; import path from 'path';
const rig = process.argv[2] || 'human', out = process.argv[3] || 'anim_' + rig, SRC = '/tmp/claude-0/s/783266936784/scratchpad/kaynak/m2m/static/assets/' + rig;
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const sk = await io.read(SRC + '/skeleton.glb'), names = [], parent = [], rest = [];
const walk = (n, p) => { const i = names.length; names.push(n.getName()); parent.push(p); rest.push({ t: n.getTranslation(), r: n.getRotation(), s: n.getScale() }); n.listChildren().forEach(c => walk(c, i)); };
sk.getRoot().listScenes()[0].listChildren().forEach(n => walk(n, -1)); const id = Object.fromEntries(names.map((n, i) => [n, i]));
const slerp = (a, b, t) => { let d = a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3], s = d < 0 ? -1 : 1; const q = a.map((x, i) => x * (1 - t) + b[i] * s * t), L = Math.hypot(...q); return q.map(x => x / L); };
const FPS = 30, clips = {}, chunks = []; let off = 0;
for (const f of fs.readdirSync(SRC + '/animations').filter(f => f.endsWith('.glb')).sort()) {
  const d = await io.read(SRC + '/animations/' + f), a = d.getRoot().listAnimations()[0]; if (!a) continue; let dur = 0; const ch = [];
  for (const c of a.listChannels()) { const s = c.getSampler(), I = s.getInput(), O = s.getOutput(), n = c.getTargetNode(); if (!n || !(n.getName() in id)) continue; const T = Array.from({ length: I.getCount() }, (_, i) => I.getScalar(i)); dur = Math.max(dur, T[T.length - 1]); ch.push({ b: id[n.getName()], p: c.getTargetPath(), T, v: i => O.getElement(i, []), step: s.getInterpolation() }); }
  const N = Math.max(1, Math.round(dur * FPS) + 1), q = new Float32Array(N * names.length * 7);
  for (let k = 0; k < N; k++) for (let b = 0; b < names.length; b++) { const o = (k * names.length + b) * 7; q.set(rest[b].r, o); q.set(rest[b].t, o + 4); }
  for (const c of ch) { if (c.p === 'scale') continue; let i = 0; for (let k = 0; k < N; k++) { const t = Math.min(dur, k / FPS); while (i < c.T.length - 2 && c.T[i + 1] <= t) i++; const t0 = c.T[i], t1 = c.T[Math.min(i + 1, c.T.length - 1)], u = t1 > t0 ? Math.max(0, Math.min(1, (t - t0) / (t1 - t0))) : 0, A = c.v(i), B = c.v(Math.min(i + 1, c.T.length - 1)), o = (k * names.length + c.b) * 7; if (c.p === 'rotation') q.set(slerp(A, B, u), o); else q.set(A.map((x, j) => x + (B[j] - x) * u), o + 4); } }
  clips[f.slice(0, -4)] = { off, n: N, dur: +dur.toFixed(3) }; chunks.push(Buffer.from(q.buffer)); off += q.length;
}
fs.writeFileSync(out + '.bin', Buffer.concat(chunks)); fs.writeFileSync(out + '.json', JSON.stringify({ fps: FPS, names, parent, rest, clips })); console.log(rig, names.length, 'kemik', Object.keys(clips).length, 'klip', (off * 4 / 1e6).toFixed(1) + ' MB'); console.log(Object.entries(clips).map(([k, v]) => k + ':' + v.dur).join(' '));
