"""model önizleme (oyun motorunda): python3 ym_bak.py çıktı.png model[,model2...] 'acı,uzaklık,yükseklik,bakışkotu[,fov]' ... [sahip=2] [gece=0] [w=390 h=680] [yer=x,z] [yon=derece]
acı 0 = önden (güneyden), 90 = sağından (doğu)"""
import sys, json, math, subprocess, os
sys.path.insert(0, '.'); from kd_arazi import y as Y
out, mod = sys.argv[1], sys.argv[2].split(','); o = dict(sahip=2, gece=None, w=390, h=680, yer='-330,-4', yon=0, lod=60, uzak=420, dsf=1, isik=1); cams = []
for a in sys.argv[3:]:
    if '=' in a: k, v = a.split('=', 1); o[k] = v
    else: cams.append([float(q) for q in a.split(',')])
x, z = map(float, o['yer'].split(',')); g = float(o['gece']) if o['gece'] is not None else (1.0 if int(o['sahip']) == 1 else 0.0); yk = Y(x, z); bak = []
for c in cams:
    a = math.radians(c[0]); d, h, by = c[1:4]; fov = c[4] if len(c) > 4 else 60; cx, cz = x + math.sin(a) * d, z + math.cos(a) * d; ox = c[5] if len(c) > 5 else 0; bak.append([round(cx, 2), round(yk + h, 2), round(cz, 2), round(a + ox, 3), round(math.atan2(by - h, d), 3), fov])
yapi = [dict(ad=m, o=dict(adet=4, lod=float(o['lod']), uzak=float(o['uzak'])), koy=[[x + i * 14, z, math.radians(float(o['yon'])), 1]]) for i, m in enumerate(mod)]
js = open('ym_yama.js').read()
if int(o['isik']): # ek.isik yerlerine lamba
    js += "for (const a in KD.Varlik.yap) { const m = KD.Varlik.yap[a]; for (const q of m.ornek) for (const p of (m.ek.isik || [])) KD.Isiklar.push({ x: q.x + (p[0] * q.c + p[2] * q.s) * q.k, y: q.y + p[1] * q.k, z: q.z + (p[2] * q.c - p[0] * q.s) * q.k, r: 9, alev: 1 }); } KD.Isiklar.length"
opt = dict(yer=[x + 30, z + 40, 0], sahip=int(o['sahip']), gece=g, yapi=yapi, bak=bak, w=int(o['w']), h=int(o['h']), js=js, dsf=float(o['dsf'])); print(subprocess.run(['node', 'ym_oyna.cjs', out, json.dumps(opt)], capture_output=True, text=True, timeout=110).stdout)
