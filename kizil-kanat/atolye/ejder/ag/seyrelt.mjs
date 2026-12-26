// Yontuyu çok üçgenden az üçgene indirir (meshoptimizer, topoloji korunur): node seyrelt.mjs giris.bin cikis.bin   giris: [N, M, hedef] u4, konum f4, dizin u4
import fs from 'fs'; import { createRequire } from 'module';
const { MeshoptSimplifier: M } = createRequire('/tmp/claude-0/s/783266936784/scratchpad/kd/node/')('meshoptimizer'); await M.ready;
const b = fs.readFileSync(process.argv[2]), ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.length), [N, T, H] = new Uint32Array(ab, 0, 3), poz = new Float32Array(ab, 12, N * 3), ind = new Uint32Array(ab, 12 + N * 12, T * 3);
const [r, h] = M.simplify(ind, poz, 3, H * 3, 1e3, ['Regularize']); console.log(T, '->', r.length / 3, 'hata', h); fs.writeFileSync(process.argv[3], Buffer.from(r.buffer, r.byteOffset, r.byteLength));
