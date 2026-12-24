# deneme: ocağın tabanı otsuz toprak/taş olsa nasıl durur (motor isteği için kanıt)
import numpy as np
from PIL import Image
a = np.array(Image.open('/home/user/Denizproje/kan-ve-dolunay/veri/arazi2.png')).astype(float); N = 1024; ax = (np.arange(N) + .5) * 1.25 - 640; X, Z = np.meshgrid(ax, ax); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); print(a.shape, a[256 + 464, 720], a.max((0, 1)))
r = np.hypot(X - 270, Z - 260); from scipy.ndimage import gaussian_filter; g = gaussian_filter(np.random.default_rng(3).normal(size=(N, N)), 2.2) * 6; m = ss(50, 45, r) * np.clip(.92 + .25 * g, .55, 1); a[..., 0] = np.maximum(a[..., 0], m * 255); Image.fromarray(a.astype('u1'), 'RGBA').save('ts_arazi2.png')
