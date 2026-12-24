import sys; sys.path.insert(0, 'kuzey'); from arz import *
np.set_printoptions(linewidth=250, precision=1, suppress=True)
print('tas kopru kotlari (dose 25 = 0): z satir, x sutun', list(range(-20, 21, 4)))
for z in range(-226, -152, 4): print(z, np.array([float(y(x, z)) - 25 for x in range(-20, 21, 4)]))
su = lambda x, z: SU[int((z / 1280 + .5) * 1024), int((x / 1280 + .5) * 1024)]
print('su', [(x, su(x, -190)) for x in range(-60, 61, 10)], [(z, su(0, z)) for z in range(-210, -168, 3)])
