import sys; sys.path.insert(0, 'kuzey'); from arz import *
resim(-330, -190, -330, -190, 'kuzey/a_bahce.png', 6, 1, [(-250, -260, 'tas', 14), (-265, -306, 'saray'), (-246, -248, 'kare'), (-236, -214, 'n1', 5), (-296, -272, 'n2', 5), (-206, -284, 'n3', 5), (-303, -279, 'ani'), (-284, -290, 'duvar cifti'), (-220, -260, 'yol dogu'), (-282, -232, 'yol bati')])
resim(-60, 80, -80, 90, 'kuzey/a_gol.png', 6, 1, [(0, 16, 'tas', 14), (-7, -4, 'kule', 5), (18, 70, 'kare'), (-40, 72, 'iskele1'), (42, -54, 'iskele2'), (14, 40, 'ani')])
print('bahce KOT', y(-250, -260), y(-265, -306), y(-303, -279), y(-281, -300), y(-249, -311), y(-236, -214), y(-296, -272), y(-206, -284))
print('gol', [(x, round(float(y(x, 16)), 1)) for x in range(-40, 41, 5)], [(z, round(float(y(-7, z)), 1)) for z in range(-30, 60, 5)])
