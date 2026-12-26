# Engine: frame graph, budget, rules for modules

Files: `js/10-cizer.js` (renderer), `js/11-gl.js` (shared GLSL), `js/61-kalite.js` (levels, governor, info line), `js/90-ana.js` (loop). Test tools in this folder, see the end.

## 1. Order of a frame
near shadow (1024², 64 m box around `KK.C.golgeMerkez`) -> far shadow (2048², 900 m, only when needed, at most ~90 k triangles per frame into a second map, then swapped) -> `C.once` callbacks (water mirror) -> main -> velocity (full size on Y, 1/2 on O) -> volume (1/2) -> contact shade (1/2) -> shafts and mist (1/4) -> composite (blended into main) -> temporal AA + upscale, sharp sparks on top in the same pass -> bloom -> eye adaptation -> final.
About 21 render passes. Every pass starts with a clear (tile GPUs load nothing), depth buffers nobody reads are invalidated, passes whose scene is empty are skipped.

## 2. Tables (computed by `node atolye/motor/butce.js`, 852x393 css px, start step of each level)
### Level Y: main 1237x571 (0.71 MP), output 1874x864 (1.62 MP)

| Pass | Size | Texture reads per pixel | MB written | MB read |
|---|---|---|---|---|
| near shadow (depth16) | 1024² | - | 2.0 | 0.0 |
| far shadow (depth16), only when it is redrawn | 2048² | - | 8.0 | 0.0 |
| main (RGBA16F + depth32) | 1237x571 | materials: 1 arz + 4 near + 6 far shadow taps | 8.1 | 0.0 |
| velocity of dragons (RGBA16F) | 1/1 | - | 5.4 | 0.0 |
| volume: depth copy + smoke, fire (RGBA16F) | 1/2, 3/4 while little is covered | 1 + 1 per card layer | 1.4 (3.1) | 0.7 (1.6) |
| contact shade (R8) | 1/2 | 14 depth | 0.2 | 2.7 |
| shafts + mist march (RGBA16F) | 1/4 | 1 depth + 14 x (arz + far shadow) | 0.3 | 0.7 |
| shafts blur | 1/4 | 13 | 0.3 | 0.3 |
| composite, blended into main | 1237x571 | 18 | 5.4 | 9.9 |
| temporal AA + upscale (RGBA16F) | 1874x864 | 13 colour + 9 depth + 1 velocity + 10 history | 12.4 | 31.2 |
| sharp sparks, trails (same pass as above) | 1874x864 | - | 0.0 | 0.0 |
| bloom down x6 (R11F) | 1/2 .. 1/64 | 5 | 2.1 | 14.4 |
| bloom up x5 (R11F) |  | 9 | 2.1 | 4.1 |
| eye adaptation | 1x1 | 25 | 0.0 | 0.0 |
| final to canvas (RGBA8) | 1874x864 | 1 colour + 1 bloom + 1 depth + (4 sharpen or 8 blur) | 6.2 | 13.9 |
| **sum per frame** | | | **45.7** | **78.0** |

At 60 fps: 7.8 GB/s before the GPU's own render-target compression.
Memory of all targets, shadow maps and the canvas (three buffers): 92.9 MB.

### Level O: main 996x459 (0.46 MP), output 1509x696 (1.05 MP)

| Pass | Size | Texture reads per pixel | MB written | MB read |
|---|---|---|---|---|
| near shadow (depth16) | 768² | - | 1.1 | 0.0 |
| far shadow (depth16), only when it is redrawn | 1536² | - | 4.5 | 0.0 |
| main (RGBA16F + depth32) | 996x459 | materials: 1 arz + 4 near + 6 far shadow taps | 5.2 | 0.0 |
| velocity of dragons (RGBA16F) | 1/2 | - | 0.9 | 0.0 |
| volume: depth copy + smoke, fire (RGBA16F) | 1/2 | 1 + 1 per card layer | 0.9 | 0.4 |
| contact shade (R8) | 1/2 | 14 depth | 0.1 | 1.7 |
| shafts + mist march (RGBA16F) | 1/4 | 1 depth + 10 x (arz + far shadow) | 0.2 | 0.4 |
| shafts blur | 1/4 | 13 | 0.2 | 0.2 |
| composite, blended into main | 996x459 | 18 | 3.5 | 6.4 |
| temporal AA + upscale (RGBA16F) | 1509x696 | 13 colour + 9 depth + 1 velocity + 10 history | 8.0 | 17.6 |
| sharp sparks, trails (same pass as above) | 1509x696 | - | 0.0 | 0.0 |
| bloom down x5 (R11F) | 1/2 .. 1/32 | 5 | 1.3 | 9.3 |
| bloom up x4 (R11F) |  | 9 | 1.3 | 2.7 |
| eye adaptation | 1x1 | 25 | 0.0 | 0.0 |
| final to canvas (RGBA8) | 1509x696 | 1 colour + 1 bloom + 1 depth + (4 sharpen or 6 blur) | 4.0 | 9.0 |
| **sum per frame** | | | **26.8** | **47.9** |

At 60 fps: 4.7 GB/s before the GPU's own render-target compression.
Memory of all targets, shadow maps and the canvas (three buffers): 54.7 MB.

### Level D: main 1043x481 (0.50 MP), output 1159x535 (0.62 MP)

| Pass | Size | Texture reads per pixel | MB written | MB read |
|---|---|---|---|---|
| near shadow (depth16) | 512² | - | 0.5 | 0.0 |
| far shadow (depth16), only when it is redrawn | 1024² | - | 2.0 | 0.0 |
| main (RGBA16F + depth32) | 1043x481 | materials: 1 arz + 1 near + 1 far shadow tap | 5.7 | 0.0 |
| volume: depth copy + smoke, fire (RGBA16F) | 1/2 | 1 + 1 per card layer | 1.0 | 0.5 |
| composite, blended into main | 1043x481 | 9 | 3.8 | 7.1 |
| FXAA + upscale (RGBA16F) | 1159x535 | 1 depth + 5-9 | 4.7 | 5.7 |
| sharp sparks, trails (same pass as above) | 1159x535 | - | 0.0 | 0.0 |
| bloom down x4 (R11F) | 1/2 .. 1/16 | 5 | 0.8 | 5.5 |
| bloom up x3 (R11F) |  | 9 | 0.8 | 1.6 |
| eye adaptation | 1x1 | 25 | 0.0 | 0.0 |
| final to canvas (RGBA8) | 1159x535 | 1 colour + 1 bloom + 4 sharpen | 2.4 | 5.3 |
| **sum per frame** | | | **19.7** | **25.7** |

At 60 fps: 2.9 GB/s before the GPU's own render-target compression.
Memory of all targets, shadow maps and the canvas (three buffers): 33.0 MB.

"MB read" counts every texel once (texture cache); the 24 MB system cache of an A16 absorbs a large part. "4 near + 6 far shadow taps" are hardware compare taps; the terrain shadow is one linear fetch.

## 3. What modules can use
- `KK.C.malzeme`: two-argument `texture(t, uv)` in the fragment stage reads a slightly sharper mip by itself (upscaling); `texture(t, uv, b)`, `textureLod`, `textureGrad` stay as written.
- `KK.GL.bas`: `pikselBoy(P)` metres per pixel at P, `inceYap(r, P)` for ropes, poles, spears (never thinner than 0.6 px, y = coverage), `uEkran.w` = that mip bias.
- `KK.GL.isik` (light in the vertex stage: put `KK.GL.isikV` in front of vs): `yuzey, isikla, gunes, gunesHava` (one tap per map, for particles), `ortam, yansi, gokKure, sis, cik, cikT(c, 1.)`. Alpha of the main target: 1 = normal, above 1 = "do not trust history here" (fast opaque things: bolts, debris).
- `KK.GL.derin` (scene `hacim` and the sharp objects of `ana`, renderOrder >= 75): `sahneUzak(gl_FragCoord.xy)` metres, `yumusak(kalin)` soft edge 0-1. Blend state: `KK.C.hacimAyar`. Hidden smoke is rejected by a real depth buffer.
- Scene `hiz`: `KK.C.hizMalzeme({ vs, u, tanim, ayar })`, in vs call `hizYaz(P, E)` (world position now and in the last frame). Everything that flies with the camera or moves fast and is large should be in it.
- Scene `ana`, `renderOrder >= 75`: drawn after the temporal AA at output resolution, unjittered (sparks, trails, motes). No ghosts, no dimming. Below 75: part of the main picture. They are drawn over smoke and fire; one that must stay behind smoke reads the cover from `uDuman`, `uDumanA` (see `js/10-cizer.js`).
- Shadows: `KK.C.golgeMerkez` (Vector3), `KK.C.yakinIcinde(x,y,z,r)`, `KK.C.uzakIcinde(x,y,z,r)`; event `uzakGolge` ({x, z, r}) just before the far map is redrawn: fill instance lists there and leave them alone until the next event (drawing takes several frames). `KK.C.golgeKirli = true` after destruction. `KK.C.uzakUst`: height of the tallest caster above its ground (70 m). Penumbrae widen when the caster is more than 45 m away. The visible window of the far map slides with the camera, so nothing pops when the map is renewed.
- `KK.C.renk({...})` / `KK.C.RENKLER[sky]` grading, `KK.C.efekt` = { vurus, cansiz, karart, beyaz, hizBulanik, renkKay, damla } all 0-1, `KK.C.kesme()` on camera cuts (jumps above 30 m or 45 degrees are found automatically).
- `await KK.C.isin(ilerle)` behind the loading picture after everything is in the scenes; `KK.C.isindi` tells how many programs were made. The info line shows `+n` when a program was compiled later (should stay +0; `KK.C.gecDerlenen()` tells whose). A module that builds its meshes only when a mission starts answers the event: `KK.on('isin', ekle => ekle(mesh, 'ana'))`.
- Uniforms the weather may set: `uPus` (low mist: density 1/m, base height, thickness, patchiness), `uPus2`, `uSuIsik` (sun reflected from water: strength, shimmer, 1/height; 0 = off, for lava).

## 4. Pictures and tests
- In the test page a still picture (`KK.C.ciz(0)`) averages up to `KK.C.foto` (12) jittered renders within `KK.C.fotoSure` (2500 ms), so `foto.cjs` shows what the player sees after the temporal AA settled. `KK.C.foto = 0` switches that off.
- `node atolye/motor/foto.cjs out.png --kod x.js --ortak atolye/motor/sahne.js` test scene; `atolye/motor/olc.js` compares the moving picture with a 32-sample ground truth (dB); `atolye/motor/oyunac.cjs out --adim 40,.95,1.4` steps the real game at even 60 Hz; `atolye/motor/kalite_dene.js` simulates the governor on model phones.

## 5. Memory, download, robustness (finishing round, 26 Dec)
- **GPU memory** measured by a hook on every texture, target and buffer (`node atolye/paket/denetim.cjs --is bellek --duzey 2 --hepsi 1`): Y 434 MB at the top resolution step (about 422 at the start step), O 245, D 157 (packed build). Peak while loading (`node atolye/paket/tepe.cjs`): the page process 357 MB, 240 afterwards; the graphics process never more than 6 % above its steady value. Textures are loaded at the size of the level: table `KK.Y.KUCUK` (largest width per level) and `KK.Y.hafiflet` (arrays built by modules) in `js/05-yukle.js`. New textures: add a line there if they are 1024 or larger. The water material uses 16 textures, the limit of iPhones: nothing more fits.
- **Nothing is created in play**: `node atolye/paket/denetim.cjs --is gorev` plays a whole mission: 0 programs, 0 pipelines, 0 buffers, 0 textures, 0 blocking calls after the title. `C.isin` also draws every mesh once with zero triangles so that its buffers and vertex layouts exist.
- **Canvas size**: `C.boyut(w, h, oran, tuval, ekran)`: main picture, history and bloom, canvas. The canvas gets a new size only at start, when the screen size changes and when the player picks a level; the governor changes only the inner targets and the final pass scales up (`tuvalD` in `js/61-kalite.js`: the highest level this session may still reach). `C.boyut` only notes the canvas size, `C.ciz` applies it right before the final pass: a canvas that is resized and not painted in the same frame shows one black frame. `node atolye/motor/kalite_dene.js` prints TUVAL BOYLANDI if the governor ever touches it.
- **NaN shield**: `KK.GL.kalkan` replaces pow, sqrt, normalize, smoothstep, acos and asin by safe versions in every shader (macros). A shader that writes its own header puts it in front.
- **Download**: `atolye/yayinla.py` packs only maps with `hazir: true`; before the title 28 MB of files, 25 MB on the wire with gzip on js/json/css. `atolye/paket/ilk.json` (written by `dene.cjs --ilk 1`, then `yayinla.py betik`) lists what the title needs: the loader asks for all of it at once, six at a time. A file with the wrong size (old copy in the phone's cache) is fetched again.
- **Crash guard** (`js/61-kalite.js`): a page that was killed starts one level lower, with smaller textures. `node atolye/paket/iz_dene.js` (fake clock), `node atolye/paket/cokme.cjs` (real tab crashes).
- Tests of the package: `dene.cjs` (rules of the page frame; `--iphone 1` hides the WebGL extensions an iPhone does not have, `--eski 1` removes what iOS 15-16 lacks (OffscreenCanvas, DecompressionStream, options of createImageBitmap ...), `--eski 2` also WebGL2: a clear sentence must appear), `takilma.cjs` (long CPU frames that repeat in every playthrough, by system and stage), `kaza.cjs` (network errors, stale files, lost context, hidden page, rotation), `gercek.cjs` (real time, whole flow with the bot), `yukle_profil.cjs --ag 30 --kez 2` (load time on a slow line, second visit), `yigin.cjs` (heap over ten minutes), `cpu.cjs` (CPU of the castle fight), `golge_dok.cjs <folder>` (all shaders, samplers, varyings).
