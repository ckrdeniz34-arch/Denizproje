import sys; sys.path.insert(0, 'kuzey'); from arz import *
print('KOT', Z_['KOT'])
np.set_printoptions(linewidth=220, precision=1, suppress=True)
print('kale x=0 z:', [(z, round(float(y(0, z)), 1)) for z in range(-480, -140, 6)])
print('kale z=-402 x:', [(x, round(float(y(x, -402)), 1)) for x in range(-90, 91, 6)])
print('kopru hatti (31,-251)->(0,-345):', [(t, round(float(31 - 31 * t), 1), round(float(-251 - 94 * t), 1), round(float(y(31 - 31 * t, -251 - 94 * t)), 1)) for t in np.linspace(0, 1, 21).round(2)])
resim(-80, 80, -480, -240, 'kuzey/a_kale.png', 5, 2, [(0, -390, 'tas'), (0, -345, 'kapi'), (31, -251, 'kopru bas'), (0, -360, 'teras'), (0, -382, 'avlu'), (0, -415, 'arena', 22), (-8, -438, 'pencere'), (6, -398, 'kare')])
resim(-80, 80, -260, -130, 'kuzey/a_kopru.png', 6, 2, [(0, -190, 'tas', 14), (-5, -204, 'kemer'), (9, -158, 'kule'), (4, -177, 'kare'), (-60, -178, 'rampa1'), (58, -202, 'rampa2'), (0, -146, 'n1'), (0, -234, 'n2'), (-26, -190, 'n3')])
