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
0. [x] (manzara, 02:00) Look (lead's judgement of the pictures so far): the ground round the castle and the open slopes read as snow or sand in the blue shade: granite albedo down and warmer, more meadow, earth, paths, gravel and boulders near the walls; the far castle needs a clearer silhouette from 1500 m (less low mist between lake and castle, darker stone against the bright haze).
0b. [x] (ates: one dark, continuous plume; clouds by the lead) Look: smoke columns start as separate cotton balls; make them one continuous rising plume (denser start, more overlap, softer edges, darker and greyer body, orange only near the flame or on the sun side). The small 3D cloud puffs near the sun (`altin`) look like cotton too: fewer, bigger, softer, or none.
0c. [x] (ates: broken round base, flying tongues, fires leave ember light through KK.Isik) Look: flames on the ground have a hard straight lower edge and all the same height: break the base line, vary height and width, add a few flying tongues and more ember light on the ground.
1. [x] (akis) js/16-yapi.js: tower floors: `KK.Yapi.isin` reports the floor 0.97-1.0 m above the y in kale_gol.json; bodies would lie 1 m too high.
2. [x] (akis) js/16-yapi.js: flag poles and other cylinders with r < 0.35 must not stop a sphere with r > 2 (`Y.carp`).
3. [x] (hiz: whole mission, 0 late programs, 0 new pipelines, 0 new buffers; `node atolye/paket/denetim.cjs --is gorev`) js/16-yapi.js: 8 building programs compile only when the mission starts: `KK.on('isin', ekle => ekle(mesh, 'ana'))` for one mesh per material and layout. `KK.C.gecDerlenen()` must stay empty in a whole mission.
4. [x] (hiz: same proof) js/17, 18, 19, 13: five shaders of effects, particles and terrain stones compile the first time they are drawn: warm them up the same way.
5. [x] (terrain author, 01:00) js/13-arazi.js: rock arch: normals look inverted; collision shape (`sekil`) missing in veri/arazi_gol.kkv; then `node atolye/ucus/kemer.cjs`.
6. [x] (manzara, 02:00) js/13-arazi.js: expose `KK.Arazi.renkDoku`, `KK.Arazi.katmanDoku` (js/15-bitki.js finds them by scanning materials now); the sunlit ground layer 'orman' looks like orange sand dunes on open slopes; add the light of nearby fire: `renk * vec3(8.5, 2.7, .48) * b / PI` with b = `uYanik.b`.
7. [x] (akis) js/30-savas.js: breath over treetops: also call `KK.Yangin.tutustur(q.x, q.z, r, .25)` when `KK.Bitki.yogun(q.x, q.z) > .2` and the packet is less than 20 m above ground.
8. [x] js/91-oyun.js: the preload filter drops `gok_bulut_*`: let it through. (counted now)
9. [x] js/40-ses.js: the ambient table plays `gok_gur` at random; the sky plays it with every lightning now: take it out of the table.
10. [x] `KK.Kalite.mesgul` = seconds during films and boss fights (resolution is not raised then). (js/91-oyun.js)
11. [x] (hiz) lib/three.js: export RGBFormat, UnsignedInt101111Type, ReverseSubtractEquation, ConstantAlphaFactor (js/10-cizer.js uses the numbers).
12. [x] (uses isikV) js/17-parcacik.js strips two exact strings from `KK.GL.isik`: use `KK.GL.isikV`.
13. [x] (hiz: all calls checked; arrays that read planes themselves do it right) Modules that read a multi-channel data picture through `KK.Y.resim` break in the published build: every such call must go through `KK.Y.doku` or `KK.Y.dizi`.
14. [x] (audioSession 'playback' + silent loop for the switch; pause silences the world; no vibration exists) The title and the pause menu must not count as flight for sounds and vibrations; the phone's silent switch: see game 2's solution in ../kan-ve-dolunay/js/42-ses.js.
15. [x] (akis) `KK.Kamera`: whole dragon visible in full bank (upper wing tip leaves the picture).
16. [x] (hiz: 30.0 MB raw, 25.7 MB with gzip on js/json/css; title after 12 s on a 30 Mbit line on this slow server, second visit 7.8 s with 0 MB; `node atolye/paket/yukle_profil.cjs --ag 30 --kez 2`) First download: 32 MB before the title on map gol (budget 25). Candidates: `arazi_gol_ag.kkv` 4.5 MB packed, `arazi_gol.kkv` 2.2, stone and moloz textures 1.3 + 0.8 as WebP, `bitki_*ek.kkv` 2.2.

## Open, second list (26 Dec 01:00 UTC, from the last reports and from the lead's look at the pictures)
17. [x] [akis + ates] (camera by akis; the stream is a ray-marched volume now) THE BREATH FROM THE PLAYER'S CAMERA: mouth and target lie on one line of sight, so the stream hides behind head and neck and reads as a ring of fire (S/efekt/son/oyun.png). While `KK.Savas.nefes.acik`: camera about 2.5 to 3 m higher and 3 to 4 m to one side (the side away from the last turn, change sides only between two breaths), dragon lower in the frame, view point further ahead, everything eased in 0.35 s; the stream must be seen from the mouth to the hit point over the shoulder, and the target must stay visible. This is the most important picture of the game. Test: hover, cruise, turn, attack on tower, ship and ground target.
18. [x] (akis) [akis] While `KK.Oyuncu.tut === 'yumurta'`: a slight sideways offset so that the egg in the claws is seen on the flight home.
19. [x] (akis) [akis] The ballista's aim line crosses the whole screen as a thin yellow line (S/savas/r/w-w4_t8.png): it reads like a HUD fault. Make it start bright at the ballista, fade out before it reaches the dragon, pulse faster until the shot; the catapults' four warning rings at once are too busy: at most two at a time, soft edge.
20. [x] (akis) [akis] js/26-arac.js asks `KK.Su.yuk` for each flying part on every step (8 % of the castle fight): skip it above 9 m.
21. [x] (akis) [akis] Automatic roars (castle, boss start, boss death) come without a pose: trigger the same roar pose, or let the flight's roar be the only source.
22. [x] [ates] (soft falloff, small core; first explosion frames have folds) `E.kivilcim` adds a hard white ball within about 20 m: small hot core with a soft edge, also for the flash when the breath starts. First 0.3 s of an explosion is flat yellow-white.
23. [x] (hiz: gone in the present build: same scene looked at moving, still, without smoke, without shafts, without contact shade: S/hiz/k1, k2, k6.png; contact shade and smoke now read their own grids in the composite) [hiz] A thin dashed grey-blue outline, 2-4 px wide, runs round the dragon's legs and tail over ground lit by fire (S/efekt/t16.png, right panel; not from hacim): quarter-size light shaft upsampling or the contact shadow. Find and remove it.
24. [x] (hiz: C.ayar.hacim .75 at Y, falls to .5 by coverage, no new targets; picture S/hiz/k5.jpg) [hiz + ates] At level Y draw hacim at 0.75 instead of 0.5 while little of it is covered (`KK.Parcacik.say.alan`), so that fire edges get as sharp as the rest; back to 0.5 when much is covered (no visible switch, no new textures during play).
25. [x] (hiz: yes, `duran` and `akan` in C.mSon draw them, js/18-efekt.js E.damla drives them) [hiz] `C.efekt.damla` (uE2.z): drops on the lens after a splash: is it used in the last shader? If not, build it cheaply (few refracting drops that run down and dry within 2 s) or remove it.
26. [x] [arayuz] Loading hint: "Ses gelmiyorsa telefonun sessizde olabilir."
27. Wing beats counted again (node, real flight): 12 in 30 s of cruise in groups of two to four, 21 in 20 s of climb, 19 in 15 s of hover. The rhythm is right; the sound report counted during slow software rendering. No change needed.
28. [x] (manzara, 02:00) The big bright dome slopes (north and east side, S/arazi/knk.png) still read as sand dunes or plaster: they need the structure of real glaciated granite: exfoliation sheets, long cracks, dark water streaks, boulders, tree groups in the cracks, meadow only where it is flat.
29. [x] (hiz) [hiz] js/10-cizer.js `C.isin` reads `d.array.constructor`, but js/13-arazi.js frees its arrays after upload: if terrain was drawn before the warm-up it throws outside its own `try` and leaves `KK.Ana.elle = true`, so the loop stops for good. Accept a null array and move that line into the `try`; `elle` must be restored in a `finally`.
30. [x] (akis, KK.Gorev.birak) [akis] js/33-gorev.js: add "stop the mission, keep the map" (js/91-oyun.js does it by hand in `gorevBirak`).
31. [x] (atolye/arayuz/durumlar.cjs checks it) [arayuz] js/28-yavru.js follows the 'kip' event and `KK.Oyun.yavrular`; the result text says the hatchling flies beside you: check that this is true in the real flow (mission end, nest, free flight, second start).
32. [x] (02:54, with final ground, eggs, dragon) [arayuz] atolye/arayuz/kapak.cjs must run again when dragon, nest, sky and terrain are final (loading picture).

