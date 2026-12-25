"""zemin_renk ve zemin_normal'in kaya katmanı (2. katman): doku.py'nin çokgenli kayası uzaktan zürafa derisi gibi duruyordu,
yerine yapı dokusunun doğal kayası (12. katman) konur, ortalama tonu eskisiyle aynı kalır.
doku.py ve yapi_doku.py çalışıp veri/ yenilenince kan-ve-dolunay klasöründen bir kez: python3 atolye/dunya/kaya_katmani.py"""
import numpy as np
from PIL import Image
N, Z, Y = 512, 2, 12; oku = lambda a: np.asarray(Image.open(f'veri/{a}.png').convert('RGB')).astype(float)
z, y = oku('zemin_renk').copy(), oku('yapi_renk')[Y * N:(Y + 1) * N]; eski = z[Z * N:(Z + 1) * N].mean((0, 1)); yeni = np.clip(y * 1.15, 0, 255); yeni = np.clip(yeni + eski - yeni.mean((0, 1)), 0, 255)
z[Z * N:(Z + 1) * N] = yeni; Image.fromarray(np.round(z).astype('u1')).save('veri/zemin_renk.png')
n = oku('zemin_normal').copy(); n[Z * N:(Z + 1) * N] = oku('yapi_normal')[Y * N:(Y + 1) * N]; Image.fromarray(n.astype('u1')).save('veri/zemin_normal.png')
print('kaya katmanı yenilendi')
