# MIMARI – code structure of "Kan ve Dolunay" (for everybody who writes game code)

Folder `/home/user/Denizproje/kan-ve-dolunay/` (GAME). Plain scripts, no modules, no build step, one global `KD`. Each file is `(function (KD) { 'use strict'; ... })(window.KD);` with a Turkish block comment on top that says what the file does. Turkish identifiers without special characters, dense but readable lines, short Turkish comments for the why. three.js r188 is `THREE` (only the exports in `lib/three.js`: no SphereGeometry, no loaders). Everything drawn uses `KD.C.malzeme(vs, fs, {uniforms, ayar, tanim})` = RawShaderMaterial, GLSL3, with the shared chunks of `js/21-golge.js`.
Coordinates: x east, y up, z south, metres. The moon stands north-north-west. `yon` of a figure: 0 = looks south (+z), direction = (sin yon, cos yon). Camera `yaw`: 0 = looks north.
Hard rules: **no allocations per frame** (pools, typed arrays, no closures or spread in update loops), no `getError/readPixels` in the loop, max ~90 draw calls and 250 k triangles for the whole picture, every shader must also work with `highp` missing in fragment samplers (use the shared header), everything must work at 30 and 60 fps, portrait 390x680 and landscape 760x330.

| File | Contents |
|---|---|
| 00-temel | `KD.M` maths (clamp, lerp, damp, smooth, wrap, angDiff, RNG, ease), events `KD.on(name, f)` / `KD.yay(name, data)`, `KD.renk('#hex')` → linear Vector3, `KD.hedef('#hex')` → light value that shows on screen exactly as that colour |
| 10-yukle, 40-varlik | loading; `KD.Varlik.yapi(name, {adet, uzak, lod, golge})`, `KD.Varlik.koy(name, x, z, yaw, scale, tone, dy)`, `KD.Varlik.karakter({ad, klip, adet})` |
| 20-cizer | renderer, frame, bloom (alpha channel of the scene = bloom amount, `bitir(color, bloom)` writes both), composite `KD.C.mSon.uniforms`: `uE` (bloom, vignette, speed blur, colour shift), `uF` (low health, saturation, flash, fade to black), `uTon`, `uCizgi` (glowing line of the choice screen); `KD.C.sahne` scene, `KD.C.kam` camera |
| 21-golge | GLSL: `bolge(xz)` = (vampire, wolf, wave, none) share of the land at a point, `kar3`, `otRenk`, `gokRenk`, `aydinlat`, `sisle(c, pos, b)` fog, `dunyaGolge`, `karGolge`; `uAyrim` splits the screen in two nights |
| 22-gok | sky and moon, `KD.Gok.gece(0..1)` silver → crimson night |
| 23..26 | terrain `KD.Arazi.y(x, z)`, grass (`KD.U.uIt.value[8]` = (x, z, radius, strength) things that press the grass down), water `KD.Su.kot(x, z)` (-99 = none), static models |
| 27, 28, 33 | skeletons, clips, crowd instancing `KD.Kal.birim(type, {x,y,z,yon,olcek,r,g,b,flas,erit,isi,kenar,gizli})`: `flas` white flash 0-1, `erit` dissolve 0-1, `isi` extra glow; `KD.Har.Anim` animation player |
| 30-bolge | regions `KD.Bolge.liste / id / no`, `sahip` 0 none 1 vampire 2 wolf, `KD.Bolge.al(b, owner)` starts the colour wave, `KD.Bolge.dalga` = {x, z, r} while it runs, `yerde(x, z)`, `komsu` |
| 31-girdi | touch: `KD.Girdi.x / y / buyuk` stick, `KD.Girdi.tus.{saldir,kac,zipla,guc1,guc2,ulti,duraklat}` = {cx, cy, r, acik, basili, sure}, `yerlesim(W, H)`, events `yerlesim`, `cubuk`, `tusAcildi`, `dokun`, `duraklat` |
| 32-carpisma | collisions. Models bring shapes in their json (`carp`: list in model space): `{t:'s', x, z, r, y0, y1}` cylinder, `{t:'k', x, z, hx, hz, a, y0, y1}` box, `{t:'r', x, z, hx, hz, a, y0, y1, y2}` ramp (top y1 at the -z end, y2 at the +z end). One can stand on all of them; `at:1` = not walkable on top, `ince:1` = the camera ignores it |
| 34-kamera | `KD.Kam`: modes, `vur(cm)` shake, `tekme(deg, s)`, `sahneBasla(f(cam, look, dt, t) → true when finished)` cinematic camera, `ekranda(x, y, z, out)` world → screen px |
| 35-oyuncu | `KD.O`: hero. `x y z yon hiz durum taraf can canM ozel (0-100) kac (charges) kanat (0-1) dort (four legs)`; drawn position `cx cy cz` |
| 36-dovus, 37-birim | fighting, enemies, allies |
| 38-savas | war: regions, posts, waves, captains, raids, levels, cards, save |
| 41-efekt | everything that glows, flies, bursts |
| 42-ses | sound and music |
| 43-arayuz | HTML over the canvas |
| 45-yerlesim | where every building, tree, lamp stands |
| 50-ana | loop: `KD.Ana.sistemler.push({ adim(dt, worldDt), ciz(alpha, dt) })`; `adim` runs at fixed 60 Hz, `ciz` once per picture |

## Events (`KD.yay(name, data)`): gameplay sends, effects, sound and screen listen
Hero movement: `zipla`, `ciftZipla`, `suzul`, `yarasa` (true/false), `sisAdimi` {x,y,z,yon,m}, `yanSicra` {yon}, `kay`, `sicra`, `sicradi` {g 0-1}, `cakil`, `cakildi`, `in` {agir, h}, `duvar`, `tekme`, `sekilDegis` (true = four legs), `kanatBitti`.
Fighting: `savur` {id: V1 V2 V3 V4 W1 W2 W3 VK (sprint cut) WP (pounce), kim, yon, sag} swing starts · `vurus` {b (victim), kim, x,y,z, yon, agir, hasar, oldu} · `v4Kesik` {liste} the delayed cuts · `tamZamani` · `sersem` {b} · `kalkan` {b} blocked · `kalkanKir` {b} · `bitiris` {ad: isirik yudum yereser firlat, asama: basla vur bit, b} · `guc` {ad: diken firtina yersars kukre, x,y,z,yon} · `gucBitti` {ad} · `ulti` {ad: kanliay dolunay, ac} · `olum` {b, x,y,z, taraf, yon, agir} · `hasarAldi` {hasar, yon, kalan} · `azCan` (true/false) · `dustu`, `kalkti` · `beyaz` {i} an attack sign turned white · `sur` {b, metin} battle shout.
Lists read every picture: `KD.Dovus.isaretler` = attack signs on the ground {x, z, yon, sekil: 'yay' 'serit' 'daire', uz, en, aci, oran 0-1, beyaz, mor}; `KD.Dovus.mermiler` = {tur: 'mizrak' 'kure', x,y,z, vx,vy,vz}; `KD.Dovus.hedef` = unit under the ring or null.
War: `bolgeyeGir` {b}, `nobetDustu` {b, i, x, z}, `muhurKirildi` {b}, `tasBasla` {b}, `tasDolum` {b, k 0-1, x, z (where the soul comes from)}, `komutanGeldi` {b, ad, soz}, `uyandir` {b}, `bolgeAlindi` {b, sahip}, `dalgaBitti` {b}, `bolgeDustu` {b}, `akin` {b, sn, asama: yolda basladi elci bitti, kazandik}, `seviye` {n}, `kartlar` {liste, sec(i)}, `ipucu` {metin, tus, sn}, `soz` {kim, metin, sn}, `adKarti` {ad, alt}, `serit` {metin, dugme, f}, `kaydedildi`, `sahneBasla` {ad}, `sahneBit` {ad}.
