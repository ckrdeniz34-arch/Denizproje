"""Altı rengin sayfası: dokulu oyun ağı + kanat. python renk_sayfa.py cikti.jpg [açılar] [--en 640] [--gunes on]"""
from kanit import *
if __name__ == '__main__':
    P = [a for i, a in enumerate(sys.argv[1:]) if not a.startswith('--') and sys.argv[i] not in ('--en', '--gunes', '--doku', '--ss')]; ac = (P[1] if len(P) > 1 else 'oyunyan,kafa').split(','); en = int(al('--en', '640')); R = []
    for r in ('kizil', 'zumrut', 'altin', 'buz', 'gece', 'kara'): q = '' if r == 'kizil' else r; L = dusuk_parca('dusuk', q, al('--doku', VERI)) + kanat_parca(q); s = [ciz(L, a, en, int(al('--ss', '2')), gun=al('--gunes', 'on')) for a in ac]; [cv2.putText(np.ascontiguousarray(x), r, (8, 22), 0, .6, (255, 255, 255), 1, cv2.LINE_AA) for x in s[:1]]; R.append(np.concatenate(s, 1)); yaz(r)
    h = (len(R) + 1) // 2; cv2.imwrite(P[0], np.concatenate([np.concatenate(R[:h], 0), np.concatenate(R[h:], 0)], 1)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90]); yaz(P[0])
