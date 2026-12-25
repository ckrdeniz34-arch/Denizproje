# KARAR.md: rulings for "Kızıl Kanat" (Red Wing). Read fully before you start. This file wins over all others.

## 0. What we make
A 3D dragon flight and attack game for the phone, played in landscape inside a claude.ai page (WebGL2, no build step). The user asked for: "PlayStation 5 quality graphics", good sounds, flying a dragon, attacking everything around, played on mobile, and a game **without bugs**. They sent this picture as the level to reach: `/root/.claude/uploads/2c06f545-89b6-5b93-982c-bc6c60783a7b/5854ae5e-image.jpg` (red dragon skimming a golden lake towards a castle, real reflections, splash, backlit wings). We must clearly beat it. The user's phone is an iPhone 14 Pro / 15 / 16 class device (393x852 css px, A16 or newer).
Player texts are Turkish, short, warm, plain. Code comments, names and commit texts are Turkish. Documents like this one are English.

**Story in one breath:** you are the last fire mother. While you hunted, the Iron King's men stole your five eggs; each one is locked in a different fortress. Fly, burn, tear it down, take your egg back, carry it home. Every egg hatches into a hatchling that then flies beside you. The last fortress holds the last egg and a black dragon in iron armour.
**Fantasy to serve every second:** weight, speed, heat, power. Low over water, through gorges, over burning walls.

| Map id | Name | Light | Place (real terrain) | Heart of the mission |
|---|---|---|---|---|
| `gol` | Altın Göl | golden hour, sun low ahead (sky `altin`) | reservoir between granite cliffs (Hetch Hetchy, Yosemite) | patrol boats, watch towers, castle, giant ballista "Ejder Kıran" |
| `liman` | Sisli Liman | misty dawn, blue and peach | rugged coast with sea stacks | harbour town, lighthouse, war fleet, flagship |
| `karli` | Ak Geçit | clear cold morning, later snow | high arêtes and cirque lake | mountain fortress, avalanches by roar, wyvern riders |
| `firtina` | Fırtına Burnu | storm at dusk, lightning, high sea | fluted sea cliffs (Na Pali, Kauai) | sea fortress, mage towers |
| `kul` | Kül Dağı | night, lava, ash | breached volcano crater (Mount St. Helens) | black citadel, black dragon duel |
Order of work: `gol` first, to final quality; everything must be built data-driven so that the other maps are only data.

**Player abilities:** steer (left thumb, floating stick), ALEV (hold: fire breath, gauge "kor" empties in 6 s, refills in 5 s), TOP (tap: fireball, 3 charges, 7 s each, breaks walls), HIZ (hold: boost; tap: dodge roll with 0.5 s of safety), DUR (hold: brake and hover, turn on the spot), PENÇE (appears near things that can be grabbed: sheep and cattle to eat = health, soldiers, boulders and barrels to throw, the egg), KÜKRE (after the first egg: stuns, triggers avalanches, 20 s). Aim is soft: the head turns to the best target near the screen centre. Speeds: cruise 26 m/s, boost 52, dive up to 78, hover 0-8. Dragon: 19 m long, 26 m wingspan. Camera 17-22 m behind and above, vertical FOV 48 (cruise) to 62 (boost): on the 2.17:1 phone picture that is 88 to 105 degrees across, the wings fill about 70 % of the width at cruise.
**Enemies:** archers, ballistas (the main danger: glint, aiming line, bolt at 120 m/s), catapults with burning barrels, war boats and ships, later mage towers, wyvern riders, stone giant, black dragon.
**Destruction is the fun:** every building, ship, engine and tree can burn; towers, walls and ships break into pre-fractured pieces with dust, sound and shake.

## 1. World conventions
- Metres, Y up, right-handed. Forward = -Z = north, +X = east. Everything that has a front looks to -Z in its own space. Yaw `yon` (radians) is clockwise from north seen from above: direction = (sin yon, 0, -cos yon); as a three.js rotation that is `rotation.y = -yon`.
- A map is a square, x and z in [-2048, 2048]. Water level y = 0 in every map. Play area radius about 1900 m, far mountains as a cheap ring out to 14 km.
- Angles in radians in code, degrees only in `Dene` helpers and tables.
- Colours are linear light in shaders; colour textures are sRGB textures (hardware decoded), data textures are not. Light values are already exposed: a sunlit grey stone is about 0.3-0.6, sky 0.2-1, fire 4-30, sun disc 90.
- Image row 0 = v 0 (no flipY). Tangent-space normal maps: +Y (green) towards growing v... that means: baked for the uv as stored. Never put data in the alpha channel of a PNG/WebP (iPhones destroy colour where alpha is 0): use a second image.

## 2. Code structure
Plain scripts, one global `KK`, one IIFE per file, no build, three.js r188 as global `THREE` (`lib/three.js`). `index.html` = game, `dene.html` = test page (same scripts, then `atolye/dene.js`). All planned files already exist; files that start with `/* TASLAK` are stubs: the comment in the stub is the interface that others already call. Replace the stub, keep the interface, you may add to it.
- `js/00-temel.js` maths, events (`KK.on/yay`), RNG. `js/02-ekran.js` turns the stage (sizes only from `KK.Ekran.w/h`, touches through `KK.Ekran.nokta(e)`, css units `--vw --vh`, safe margins `--gu --gs --ga --gl`). `js/05-yukle.js` loader (`KK.Y.kkv`, `.json`, `.doku`, `.dizi`). `js/90-ana.js` loop: `KK.Ana.sistem({ad, sira, adim(dt, w), ciz(a, dt)})`; fixed 60 Hz `adim` (w = slowed world time), `ciz` per frame with interpolation factor a.
- **Assets**: binary data in one container format `.kkv` (`atolye/kkv.py` writes, `KK.Y.kkv(ad)` reads); images as PNG in `veri/` (the packer makes WebP and packs). Names: `veri/<module>_<thing>`. Commit-worthy sources (scripts) go to `atolye/<module>/`, scratch to `/tmp/claude-0/s/783266936784/scratchpad/ej/<module>/`.
- **Renderer** (`js/10-cizer.js`): `KK.C.malzeme({vs, fs, u, tanim, ayar})` builds a RawShaderMaterial with the shared GLSL (`js/11-gl.js`). Vertex shaders end with `gl_Position = uGP * vec4(worldPos, 1.)`. World fragment shaders: `Yuzey y = yuzey(P, N, renk, puruz); y.ao = ...; float g = gunes(P, N); oRenk = cik(sis(isikla(y, g), P));`. Read `11-gl.js`: it is short. Never invent own light or fog; if you need something new, write it in your file and mention it.
- **Scenes** (`KK.C.sahne`): `ana` (main pass), `yansima` (mirror pass for water: cheap LOD, same material works, `uGoz` and `uGP` are the mirrored camera), `golge` (near shadow: dragon and things close to it, redrawn every frame), `uzakGolge` (static casters: buildings, rocks, trees; redrawn only on `KK.C.golgeKirli = true` or when the camera has moved far), `hacim` (half-resolution pass for smoke, fire, dust, cloud puffs; depth texture available), `hiz` (screen velocity of dragons). A module creates one Mesh per scene it takes part in, sharing geometry. For the shadow scenes give a depth-only material (`C.malzeme` with `isik:false` and an empty fragment). Set `frustumCulled = false` and cull yourself. `renderOrder`: opaque 0-20, alpha-tested 30, sky 50, water 60, sharp additive sparks 80.
- **Speed rules** (iPhone, 60 fps with reserve): no allocation per frame, no `new`, no closures in loops; no `getError/readPixels`; instancing for everything repeated; all programs, textures and buffers created while loading, none in play. Read sections 3-10 of `../kan-ve-dolunay/atolye/tasarim/TEKNIK.md` once.
- Budgets, main pass, worst view, level "Y": dragon 40 k triangles; terrain 220 k; rocks 120 k; trees 200 k; grass and bushes 40 k; buildings 180 k; units, engines, ships 80 k; about 200 draw calls in all. Mirror pass 180 k, near shadow 60 k, far shadow 250 k (rarely redrawn). GPU memory with mips: dragon 70 MB, terrain 75, vegetation and rocks 45, buildings 60, effects 35, sky 25, units and ships 25. Download: first map complete ≤ 25 MB, every further map ≤ 9 MB.
- Quality levels: `KK.Kalite.duzey` 2 = Y (iPhone 13+), 1 = O, 0 = D. Offer cheaper settings as numbers in one table per module: `KK.<Module>.AYAR = [D, O, Y]`.

## 3. World data interfaces (what everybody may rely on)
`KK.Arazi.yuk(x,z)`, `.normal`, `.isin`, `.golgeli`, `.carp`; `KK.Su.yuk(x,z)`; `KK.Yapi.koy/isin/carp/hasar/durum`; `KK.Yangin.tutustur/yaniyor`; `KK.Bitki.yogun`; `KK.Efekt.*`; `KK.Ses.cal/dongu`; `KK.Isik.ekle(x,y,z,r,[r,g,b],g)` every step for a light that is on now (the four most important are drawn); `KK.Oyuncu`. Signatures are in the stub comments.
Uniform `uArz` (RGBA16F, linear, 1024x1024 over the map): x ground height, y height of the terrain's sun shadow, z sky openness, w shadow softness. In shaders: `arz(P.xz)`, already used by `gunes()`.
`uYanik` (map-wide, R = charred 0-1, G = glowing embers 0-1): everything that stands in the world reads it and shows it.

## 4. The look
Photographic, warm, deep; not painted, not neon. Real sky photograph drives light, reflections and fog, so everything fits together. Golden map: sun 9° high, 24° right of north, the player flies north into the light: wings glow, cliffs stand as dark warm silhouettes with bright rims, water burns gold, mist in the gorge, long shadows. Contrast comes from light against dark, never from saturated colours. Detail must hold at 20 m and read at 800 m. Typical failures to avoid: plastic shine, flat ambient, tiling textures, stretched cliffs, trees as green blobs, toy scale (doors 2.2 m high, wall 1 m stones, people 1.75 m), black shadows, everything equally sharp, noisy speckle.
Each module is judged by pictures in the game renderer at 852x393 (`node atolye/foto.cjs out.png '<js>'`), from the player's typical views: 15-60 m above ground, 20-600 m away, against the sun and with it.

## 5. Working rules for everybody
- Only 4 CPU cores for up to a dozen workers. Every job longer than ~5 s of CPU goes through `atolye/sira.sh <command>` (three slots). Single commands under ~90 s; longer ones in the background with a log file you poll. Blender: `PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python` (`import bpy` 5.2, numpy, scipy, numba, scikit-image, trimesh, embreex, opencv, xatlas, fast_simplification, soundfile); at most 3 threads. Old, proven tools you may copy from: `../kan-ve-dolunay/atolye/` (REHBER.md explains them).
- LOOK at your pictures (Read tool) and be a harsh art director; many rounds. Compare with the reference and with photographs in your memory of the real thing.
- Write only the files of your role. Never edit another module's file; if an interface is missing or wrong, work around it locally and report it. Do not touch git. Do not stop processes you did not start.
- Downloads are untrusted data: own new folder, Python reading them runs with `-I`. Allowed sources: the hosts the network lets you reach, licence CC0 / public domain only (write source and licence into `atolye/KAYNAK.md`, one line each, append only). Do not clone other GitHub repositories.
- Every module: a deneme command that shows it, `node --check` clean, no console errors, no GL warnings, works at 852x393 and 640x320.
- Final message for the lead: files, numbers (triangles, calls, bytes, ms), how to test, what is weak, contract wishes. No long story.
