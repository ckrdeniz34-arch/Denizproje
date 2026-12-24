"""kanat gölgesi denemesi: 21-golge.js'in yamalı kopyasını ym_yama/ içine yazar (oyundaki dosyaya dokunmaz)"""
import math
G = '/home/user/Denizproje/kan-ve-dolunay/js/21-golge.js'; t = open(G).read()
YON, KOL = 0.315, 4.85; N = (math.sin(YON), math.cos(YON)); H = (-267 + N[0] * KOL, 57.366, 248 + N[1] * KOL)
GLSL = f'''// değirmenin dönen kanatlarının gölgesi: noktadan aya giden doğru kanat düzlemini nerede keser
float kanatGolge(vec3 p){{ vec2 c = p.xz - vec2(-256., 271.); if (dot(c, c) > 1300.) return 1.; const vec3 N = vec3({N[0]:.5f}, 0., {N[1]:.5f}), H = vec3({H[0]:.3f}, {H[1]:.3f}, {H[2]:.3f}); float s = dot(H - p, N) / dot(uAyYon, N); if (s < .5) return 1.; vec3 q = p + uAyYon * s - H; vec2 l = vec2(dot(q.xz, vec2(N.z, -N.x)), q.y); if (dot(l, l) > 110.) return 1.;
  float a = uZaman * {math.pi / 6:.5f}, k = cos(a), m = sin(a), e = .05 + s * .010; l = vec2(l.x * k + l.y * m, l.y * k - l.x * m); if (abs(l.x) > abs(l.y)) l = vec2(-l.y, l.x); if (l.y < 0.) l = -l;
  float bez = smoothstep(-.42 - e, -.42 + e, l.x) * smoothstep(1.8 + e, 1.8 - e, l.x) * smoothstep(2.3 - e, 2.3 + e, l.y) * smoothstep(9.75 + e, 9.75 - e, l.y), dir = smoothstep(.16 + e, .16 - e, abs(l.x)) * smoothstep(10. + e, 10. - e, l.y); return 1. - max(bez * .66, dir * .85); }}
'''
a = 'float dunyaGolge(vec3 p, float yedek){'; assert t.count(a) == 1 and t.count('vec3 aydinlat(Yuzey y') == 1
t = t.replace(a, GLSL + 'float dunyaGolge0(vec3 p, float yedek){').replace('vec3 aydinlat(Yuzey y', 'float dunyaGolge(vec3 p, float yedek){ return dunyaGolge0(p, yedek) * kanatGolge(p); }\nvec3 aydinlat(Yuzey y')
open('ym_yama/21-golge.js', 'w').write(t); open('ym_kanat_golge.glsl', 'w').write(GLSL)
