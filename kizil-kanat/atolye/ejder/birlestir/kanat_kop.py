"""Kanat dokularını oyuna kopyalar: S/kanat/kanat_*.png -> veri/ejder_kanat_*.png. Kanat işçisi v = 1 - satır/boy yazar; oyunda satır 0 = v 0, bu yüzden resim dikey çevrilir
(yeşil kanal artan v'ye baktığı için aynı kalır). Normalin mavi kanalına oyuk (açıklık) konur.
Oyundaki kanat ağı (veri/ejder_kanat.kkv) ile S/kanat/kanat.npz aynı uv yerleşiminde değilse kopyalamaz (kod 3): ağ ile doku birlikte değişmeli. --zorla: yine de kopyala"""
from ortak import *
import cv2; sys.path.insert(0, OYUN + '/atolye'); import kkv
def uyar():
    a = kkv.oku(VERI + 'ejder_kanat.kkv')['uv'] / 65535.; b = oku(S + 'kanat/kanat.npz')['uv']; return a.shape == b.shape and np.abs(a - b).max() < .0008
def kopyala(boy=2048, ek_boy=1024, konus=yaz):
    K = S + 'kanat/'; o = lambda a: cv2.imread(K + a)[::-1]
    def yazr(ad, x, b):
        if x.shape[0] != b: x = cv2.resize(x, (b, b), interpolation=cv2.INTER_AREA)
        cv2.imwrite(VERI + ad + '.yaz.png', x); os.replace(VERI + ad + '.yaz.png', VERI + ad + '.png'); konus(ad, b, round(os.path.getsize(VERI + ad + '.png') / 1024), 'KB')
    n = o('kanat_normal.png').copy(); n[..., 0] = o('kanat_kovuk.png')[..., 0]; yazr('ejder_kanat_renk', o('kanat_renk.png'), boy); yazr('ejder_kanat_normal', n, boy); yazr('ejder_kanat_ek', o('kanat_ek.png'), ek_boy)
    for p in ('zumrut', 'altin', 'buz', 'gece', 'kara'):
        if os.path.exists(K + f'kanat_{p}_renk.png'): yazr(f'ejder_kanat_{p}_renk', o(f'kanat_{p}_renk.png'), boy)
if __name__ == '__main__':
    if not uyar() and '--zorla' not in sys.argv: yaz('kanat ağı ile doku yerleşimi uyuşmuyor: ejder_kanat.kkv yenilenince kopyalanacak'); sys.exit(3)
    kopyala()
