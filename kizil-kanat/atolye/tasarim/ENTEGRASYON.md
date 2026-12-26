# ENTEGRASYON.md: open points between modules (lead's list, collected from the workers' reports)

Mark a line with `[x]` and two words when it is done. Whoever works on it owns the named file for that moment.

## Done by the lead
- [x] js/14-su.js: 24 wake stamps per frame (was 12).
- [x] js/90-ana.js: at a steady 60 or 30 Hz the current step is drawn (one frame less delay between thumb and picture).
- [x] js/22-ucus.js: perch height 3.10 m.
- [x] js/05-yukle.js: at most three pictures are decoded at the same time (phone memory).
- [x] atolye/yayinla.py: sky pictures at quality 95; skies and lava of unopened maps are left out (`ATLA`).

- [x] atolye/yayinla.py: building textures at quality 74.
- [x] js/10-cizer.js: WEBGL_provoking_vertex set to first vertex (iPhone rewrites index buffers for `flat` varyings otherwise). Rule: a `flat` varying must have the same value at all three corners.

## Open
0. Look (lead's judgement of the pictures so far): the ground round the castle and the open slopes read as snow or sand in the blue shade: granite albedo down and warmer, more meadow, earth, paths, gravel and boulders near the walls; the far castle needs a clearer silhouette from 1500 m (less low mist between lake and castle, darker stone against the bright haze).
0b. Look: smoke columns start as separate cotton balls; make them one continuous rising plume (denser start, more overlap, softer edges, darker and greyer body, orange only near the flame or on the sun side). The small 3D cloud puffs near the sun (`altin`) look like cotton too: fewer, bigger, softer, or none.
0c. Look: flames on the ground have a hard straight lower edge and all the same height: break the base line, vary height and width, add a few flying tongues and more ember light on the ground.
1. js/16-yapi.js: tower floors: `KK.Yapi.isin` reports the floor 0.97-1.0 m above the y in kale_gol.json; bodies would lie 1 m too high.
2. js/16-yapi.js: flag poles and other cylinders with r < 0.35 must not stop a sphere with r > 2 (`Y.carp`).
3. js/16-yapi.js: 8 building programs compile only when the mission starts: `KK.on('isin', ekle => ekle(mesh, 'ana'))` for one mesh per material and layout. `KK.C.gecDerlenen()` must stay empty in a whole mission.
4. js/17, 18, 19, 13: five shaders of effects, particles and terrain stones compile the first time they are drawn: warm them up the same way.
5. js/13-arazi.js: rock arch: normals look inverted; collision shape (`sekil`) missing in veri/arazi_gol.kkv; then `node atolye/ucus/kemer.cjs`.
6. js/13-arazi.js: expose `KK.Arazi.renkDoku`, `KK.Arazi.katmanDoku` (js/15-bitki.js finds them by scanning materials now); the sunlit ground layer 'orman' looks like orange sand dunes on open slopes; add the light of nearby fire: `renk * vec3(8.5, 2.7, .48) * b / PI` with b = `uYanik.b`.
7. js/30-savas.js: breath over treetops: also call `KK.Yangin.tutustur(q.x, q.z, r, .25)` when `KK.Bitki.yogun(q.x, q.z) > .2` and the packet is less than 20 m above ground.
8. [x] js/91-oyun.js: the preload filter drops `gok_bulut_*`: let it through. (counted now)
9. js/40-ses.js: the ambient table plays `gok_gur` at random; the sky plays it with every lightning now: take it out of the table.
10. [x] `KK.Kalite.mesgul` = seconds during films and boss fights (resolution is not raised then). (js/91-oyun.js)
11. lib/three.js: export RGBFormat, UnsignedInt101111Type, ReverseSubtractEquation, ConstantAlphaFactor (js/10-cizer.js uses the numbers).
12. js/17-parcacik.js strips two exact strings from `KK.GL.isik`: use `KK.GL.isikV`.
13. Modules that read a multi-channel data picture through `KK.Y.resim` break in the published build: every such call must go through `KK.Y.doku` or `KK.Y.dizi`.
14. The title and the pause menu must not count as flight for sounds and vibrations; the phone's silent switch: see game 2's solution in ../kan-ve-dolunay/js/42-ses.js.
15. `KK.Kamera`: whole dragon visible in full bank (upper wing tip leaves the picture).
16. First download: 32 MB before the title on map gol (budget 25). Candidates: `arazi_gol_ag.kkv` 4.5 MB packed, `arazi_gol.kkv` 2.2, stone and moloz textures 1.3 + 0.8 as WebP, `bitki_*ek.kkv` 2.2.
