"""index.html içindeki betik listesini js/ klasöründen yeniden yazar: python3 atolye/liste.py
Sıra dosya adıdır; deneme dosyaları girmez, 45-yer-taslar.js öbür yerlerden sonra gelir, 99-basla.js en sonda."""
import os, re
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def liste():
    L = sorted(f for f in os.listdir(K + '/js') if f.endswith('.js') and f not in ('45-yer-dene.js', '02-liste.js')); T = '45-yer-taslar.js'
    if T in L: L.remove(T); i = max(k for k, f in enumerate(L) if f.startswith('45-yer-')); L.insert(i + 1, T)
    if '50-ana.js' in L: L.remove('50-ana.js'); L.insert(L.index('40-varlik.js') + 1, '50-ana.js')  # yer dosyaları döngüye (KD.Ana.sistemler) kendini ekler
    return L
if __name__ == '__main__':
    p = K + '/index.html'; s = open(p, encoding='utf8').read(); y = ''.join(f'<script src="js/{f}"></script>\n' for f in liste())
    n, c = re.subn(r'(?:<script src="js/[^"]+"></script>\n)+', y, s, count=1); assert c == 1, 'betik listesi bulunamadı'; open(p, 'w', encoding='utf8').write(n); print(len(liste()), 'betik')
