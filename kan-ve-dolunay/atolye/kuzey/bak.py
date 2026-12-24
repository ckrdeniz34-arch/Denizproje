"""python3 kuzey/bak.py çıktı.png yerler sahip WxH 'x,y,z,yaw,pitch,fov' ...  ; y '+3' ise zemin/su üstünden. Çevre: ADIM='[[30,{}]]' YER='x,z,yon' YAW KAR=1"""
import sys, os, json, subprocess, struct
import array
KD = '/tmp/claude-0/s/783266936784/scratchpad/kd/'; V = '/home/user/Denizproje/kan-ve-dolunay/veri/'
H = array.array('f'); H.frombytes(open(V + 'yuk.bin', 'rb').read()); S = array.array('f'); S.frombytes(open(V + 'su.bin', 'rb').read())
def y(x, z):
    u, v = (x / 1280 + .5) * 1024 - .5, (z / 1280 + .5) * 1024 - .5; i, j = int(u // 1), int(v // 1); fx, fz = u - i, v - j; h = lambda a, b: H[max(0, min(1023, b)) * 1024 + max(0, min(1023, a))]; t = (h(i, j) * (1 - fx) + h(i + 1, j) * fx) * (1 - fz) + (h(i, j + 1) * (1 - fx) + h(i + 1, j + 1) * fx) * fz; s = S[int((z / 1280 + .5) * 256) * 256 + int((x / 1280 + .5) * 256)]; return max(t, s)
o, yr, sh, wh, *C = sys.argv[1:]; W, Hh = map(int, wh.split('x')); B = []
for c in C:
    p = c.split(','); B.append([float(p[0]), y(float(p[0]), float(p[2])) + float(p[1][1:]) if p[1][0] == '+' else float(p[1])] + [float(q) for q in p[2:]])
sh = int(sh); E = os.environ; yer = [float(q) for q in E.get('YER', '31,-251,2.8').split(',')]; k = {2: ('ayaz', 'kurtadam')}.get(int(E.get('TARAF', 1)), ('zifir', 'insan')); kar = [dict(ad=k[0], klip=k[1], adet=2)] + ([dict(ad='buyukkurt', klip='kurt', adet=2)] if k[0] == 'ayaz' else [])
opt = dict(yer=yer, kar=kar, sahip=sh, gece=float(E.get('GECE', 1 if sh == 1 else 0)), w=W, h=Hh, yerler=[q for q in yr.split(',') if q != '-'], bak=B, yaw=float(E.get('YAW', 0)), taraf=int(E.get('TARAF', 1)))
if E.get('IZLE'): opt['izle'] = int(E['IZLE'])
if E.get('DSF'): opt['dsf'] = float(E['DSF'])
a = ['node', 'oyna.cjs', o, json.dumps(opt)] + ([E['ADIM']] if E.get('ADIM') else []) + ([q for q in E.get('ADIMLAR', '').split(';') if q]); print(subprocess.run(a, cwd=KD, capture_output=True, text=True).stdout[-3500:])
