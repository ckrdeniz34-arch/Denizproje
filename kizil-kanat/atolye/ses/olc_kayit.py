"""dene_ses.cjs'in çizdiği kaydı ölçer ve resmini yapar: python olc_kayit.py kayit.wav resim.png
Gürlük (LUFS), anlık tavan, kırpılan örnek, telefon hoparlöründen duyulan gürlük, saniye saniye gürlük eğrisi ve ses resmi."""
import sys
from alet import *
from PIL import Image, ImageDraw, ImageFont
def egri_l(x, sn=.4, adim=.1):  # kayan gürlük
    k = kagirlik(np.atleast_2d(x)); p = np.sum(k ** 2, 0); c = np.concatenate([[0], np.cumsum(p)]); w = ns(sn); i = np.arange(0, len(p) - w, ns(adim)); return i / SR, -.691 + 10 * np.log10((c[i + w] - c[i]) / w + 1e-12)
def kagirlik(x): return np.stack([bw0k(c) for c in x])
def bw0k(c): return yg(raf(c, 1500, 4, .7, 'ust'), 60, 2)
if __name__ == '__main__':
    import soundfile as sf
    x, hz = sf.read(sys.argv[1]); x = x.T
    if hz != SR: x = np.stack([sg.resample_poly(c, SR // 300, hz // 300) for c in x])
    m = x.mean(0); t, l = egri_l(x); tt, lt = egri_l(telefon(m)[None]); ust = np.max(np.abs(x)); print(f'süre {x.shape[1] / SR:.1f} sn  LUFS {lufs(x):.1f}  tepe {DB(ust):.2f} dB  |x|>0.999: {int(np.sum(np.abs(x) > .999))}  >0.96: {int(np.sum(np.abs(x) > .96))}  telefon LUFS {lufs(telefon(m)):.1f}  yan/orta {20 * np.log10(np.std(x[0] - x[1]) / np.std(x[0] + x[1])):.1f} dB'); print('saniye gürlükleri', [int(round(np.median(l[(t >= s) & (t < s + 1)]))) for s in range(int(t[-1]))]); print('telefonda      ', [int(round(np.median(lt[(tt >= s) & (tt < s + 1)]))) for s in range(int(tt[-1]))])
    if len(sys.argv) > 2:
        W, H = 1900, 300; f, z, Z = sg.stft(m, SR, nperseg=4096, noverlap=4096 - max(64, len(m) // W)); q = 20 * np.log10(np.abs(Z) + 1e-7); fy = np.geomspace(30, 16000, H)[::-1]; q = q[np.clip(np.searchsorted(f, fy), 0, len(f) - 1)][:, np.linspace(0, q.shape[1] - 1, W).astype(int)]; q = np.clip((q + 92) / 66, 0, 1); rg = np.stack([np.clip(q * 2.2 - .35, 0, 1), np.clip(q * 2 - 1, 0, 1), np.clip(np.sin(q * 3.0) * .75, 0, 1)], -1)
        im = Image.new('RGB', (W, H + 230), (14, 15, 20)); im.paste(Image.fromarray((rg * 255).astype('u1')), (0, 0)); d = ImageDraw.Draw(im); T = x.shape[1] / SR; fo = ImageFont.load_default(); y0 = H + 215; yk = lambda v: y0 - (v + 50) * 4.4
        for v in (-40, -30, -20, -14, -10): d.line([(0, yk(v)), (W, yk(v))], fill=(50, 54, 66)); d.text((4, yk(v) - 11), f'{v} LUFS', fill=(140, 146, 160), font=fo)
        for a, b, r in ((t, l, (120, 200, 255)), (tt, lt, (255, 170, 90))): d.line([(p / T * W, yk(max(-50, v))) for p, v in zip(a, b)], fill=r, width=2)
        for s in range(0, int(T) + 1, 2): d.line([(s / T * W, H), (s / T * W, H + 5)], fill=(200, 200, 200)); d.text((s / T * W + 2, H + 3), str(s), fill=(170, 176, 190), font=fo)
        d.text((W - 330, H + 4), 'mavi: kulaklık   turuncu: telefon hoparlörü', fill=(200, 205, 215), font=fo); im.save(sys.argv[2])
