# TEKNIK.md – smooth and safe 3D on phones in the browser ("Kan ve Dolunay")

Research date 24 Dec 2026. Scope: three.js / WebGL2, plain scripts, inside the claude.ai page frame, portrait and landscape.
Evidence tags: **[S]** source code or official document read today · **[R]** bug report, forum or review (read as search extract) ·
**[L]** measured today in our lab (headless Chrome on a 2.1 GHz server core: good for ratios and yes/no questions, not for phone ms) ·
**[E]** our estimate, to be corrected on a real phone. Lines starting with **=>** are decisions for this game.

## 0. What really matters (short version)
1. **Heat, not peak speed, sets the budget.** Phones keep only 50-65 % of their first-minute GPU speed. => cold GPU time ≤ 8.5 ms per frame.
2. **Memory traffic is the main cost on tile GPUs.** => one scene pass, colour + depth cleared at the start, depth thrown away at the end, no MSAA in v1.
3. **A mid-range Android GPU is 4-7x slower than an iPhone 11/12**, not "a bit slower". => three levels plus resolution steps, chosen by a probe.
4. **Hitches come from first-time work** (shader, pipeline, texture, decode). => everything compiled, uploaded and drawn once behind the loading picture.
5. **Phones kill pages that use too much memory**, without warning. => ≤ 320 MB in total, one decode at a time, decoded audio counted too.
6. **No phone browser gives us a GPU timer** and Safari sometimes caps us at 30 fps for reasons that are not our fault. => the controller must recognise a cap.
7. **The frame we live in removes features** (vibration, iPhone fullscreen, sound override, maybe storage). => nothing in the game may depend on them.
8. Draw calls and JavaScript are *not* our bottleneck if we stay near 90 calls and allocate nothing per frame [L].

## 1. Platform snapshot and target phones
- Current versions: iOS Safari 27.3 (14 Dec 2026), Chrome Android 159 ([browser-compat-data 8.1.14](https://github.com/mdn/browser-compat-data)) [S]; in practice every iOS browser and in-app web view is WebKit.
- three.js: r188 came out on 21 Dec 2026, r187 on 30 Oct. => **pin 0.187.0**, bundle it ourselves (section 18). WebGL2 only; WebGPU (iOS 26+, Chrome 121+) stays out of v1.
- => Oldest supported: iOS 16.4 (canvas inside workers, gzip streams) and Chrome 110; older phones see a friendly text.
- Relative GPU speed, 3DMark Wild Life Unlimited points [R]: A15 ~11 600, iPhone 11 Pro Max ~8 000, iPhone 12 7 100-8 500, Mali-G68 MP4 ~2 250, Adreno 619 ~1 200
  ([A15/G68/G57](https://www.notebookcheck.net/A15-GPU-5-Core-vs-Mali-G68-MP4-vs-Mali-G57-MP2_10949_10953_10691.247598.0.html), [619/G68](https://www.notebookcheck.net/Adreno-619-vs-Mali-G68-MP4_10584_10953.247598.0.html), [iPhone 12 review](https://www.notebookcheck.com/Test-Apple-iPhone-12-Smartphone-Apple-Handy-mit-5G.499652.0.html)).

| Class | Typical phones (3-4 years old in 2026) | Starts at | Goal |
|---|---|---|---|
| A | iPhone 13 and newer, Adreno 660 and 7xx/8xx, Mali-G710+ | High | 60 fps |
| B | iPhone 11 / 12 / SE3, Adreno 642L-650, Mali-G77/G78 | Medium | 60 fps |
| C | Mali-G68 (Galaxy A34/A54), Adreno 610-619, Mali-G57 | Low | 60 fps on G68, steady 30 on the weakest |

## 2. Memory: how a page dies and our budget
- iPhone: WebKit engineers name a soft kill limit of about **1.5 GB per page process, lower on phones with less RAM** ([bug 277848](https://bugs.webkit.org/show_bug.cgi?id=277848), [268816](https://bugs.webkit.org/show_bug.cgi?id=268816)) [R]. An iPhone 17 Pro log on iOS 26 shows `ActiveHard 2048 MB (fatal)`; Apple staff: "iPhones do indeed have stricter jetsam limits than iPads" ([Apple forum](https://developer.apple.com/forums/thread/823061)) [S]. three.js users see the same on iOS 26 ([thread](https://discourse.threejs.org/t/memory-limit-crash-on-ios-26/86978)) [R].
- GPU memory counts too, and the claude.ai shell around us may share the process. WebKit switched "site isolation" on by default on 12 Dec 2026 ([330015@main](https://commits.webkit.org/330015@main)) [S], so a coming iOS gives our frame its own process; do not plan on it.
- WebKit's Metal layer flushes early when one command buffer touches **more than 400 MB** or 16 render passes ([mtl_common.h](https://github.com/WebKit/WebKit/blob/main/Source/ThirdParty/ANGLE/src/libANGLE/renderer/metal/mtl_common.h)) [S]. So > 400 MB of GPU data is slow long before it is fatal.
- Decoded audio is raw float PCM: 90 s stereo at 48 kHz = 34.6 MB. Parallel `decodeAudioData` has killed iOS tabs, and freed buffers linger ([227636](https://bugs.webkit.org/show_bug.cgi?id=227636), [189337](https://bugs.webkit.org/show_bug.cgi?id=189337)) [R].
- Largest texture among surveyed WebGL2 devices: ≥ 4096 on all, ≥ 8192 on 86 % ([web3dsurvey](https://web3dsurvey.com/webgl2/parameters/MAX_TEXTURE_SIZE)) [R]. iPhone: 16384, 2048 array layers ([DisplayMtl.mm](https://github.com/WebKit/WebKit/blob/main/Source/ThirdParty/ANGLE/src/libANGLE/renderer/metal/DisplayMtl.mm)) [S]. iOS canvas area limit is 8192x8192 since [276145@main](https://commits.webkit.org/276145@main), 4096x4096 before [S].

=> No texture above 2048². Budget (MB, mips included; 2048² RGBA8 = 22.4, 1024² = 5.6, 512² x 6 layers = 8.4):

| Block | High / Medium | Low | Notes |
|---|---|---|---|
| Ground: macro colour 2048², light map 2048² (R moonlight, G AO, B grass), detail array 6 x 512², normals 1024² | 59 | 15 | Low = one mip dropped at decode (`resizeWidth`) |
| Height map 1025² R32F, region map 256², noise | 5 | 5 | needed on the CPU too |
| Buildings 2048², props 1024², foliage 1024² | 34 | 8 | trim sheets, shared by all regions |
| Characters: hero 1024², units 2048x1024, leaders 1024² | 22 | 6 | |
| Sky, moon, particles, water normals, decals | 7 | 2 | |
| Render targets + canvas (three buffers) + shadow map | 33 | 14 | |
| Vertex and index buffers | 24 | 18 | keep the arrays: needed after context loss |
| JS heap (geometry copy, height field, game state) | 80 | 70 | |
| Audio: ≤ 2 music loops + 30 effects | 40 | 30 | decoded in an `OfflineAudioContext` at 32 kHz: 90 s mono = 11.5 MB, 60 s stereo = 15.4 MB |
| **Total** | **~305** | **~170** | hard ceiling 320 / 200, load peak ≤ 420 |

- An app switch alone normally keeps the WebGL context since the iOS 17 fix ([267784@main](https://commits.webkit.org/267784@main)) [S]; memory pressure, long calls and GPU resets still lose it, and Android kills background GPU processes [R].
- => Load strictly in series after download: decode one image, upload it, `bitmap.close()`, next. Keep the compressed files as Blobs (~6 MB) to rebuild after context loss.
- => Crash marker: `localStorage.kd_run='on'` while we are visible, `'clean'` when hidden or on `pagehide`. Found `'on'` at start = the last session was killed in front of the player => start one level lower with half textures.

## 3. Render targets, tile GPUs, MSAA – our frame graph
- Tile GPUs: clear everything at the start of a pass, never load old content, never store what nobody reads. Arm measured **555 MiB/s** for one needlessly stored depth buffer at 2220x1080, 60 fps ([render_passes sample](https://github.com/KhronosGroup/Vulkan-Samples/tree/main/samples/performance/render_passes)); external memory costs ~**100 mW per GB/s** of a ~2.5 W budget ([msaa sample](https://github.com/KhronosGroup/Vulkan-Samples/tree/main/samples/performance/msaa)) [S].
- MSAA is cheap only when it is resolved inside the tile. A separate resolve costs +5 GB/s = 500 mW at 2168x1080 (same source) [S]. In WebGL2:
  - iPhone: multisampled renderbuffers are ordinary textures in memory and `blitFramebuffer` resolves them with a **full-screen draw** ([FrameBufferMtl.mm](https://github.com/WebKit/WebKit/blob/main/Source/ThirdParty/ANGLE/src/libANGLE/renderer/metal/FrameBufferMtl.mm)); the canvas' own `antialias:true` takes the same road [S].
  - Android with ANGLE-Vulkan can resolve in the tile, but only with one colour attachment, equal size and format, and the blit directly after the draws ([FramebufferVk.cpp](https://github.com/google/angle/blob/main/src/libANGLE/renderer/vulkan/FramebufferVk.cpp)) [S]. Which back end a phone uses is not knowable.
  - three.js calls `invalidateFramebuffer` **only on the Oculus browser** (r187 and r188), so on phones its `storeMultisampled…:false` options do nothing and all samples are stored [S][L]; the reason was garbage in passes that did not clear ([#22967](https://github.com/mrdoob/three.js/issues/22967), [#23692](https://github.com/mrdoob/three.js/pull/23692)).
  - `WEBGL_multisampled_render_to_texture` is not in Safari's extension list [S].
- => **No MSAA in v1** (only as a test switch in the dev overlay). Our Medium frame moves ~38 MB = 2.3 GB/s = 0.23 W; the same frame with RGBA16F, 4x MSAA and stored depth would move ~121 MB = 7.3 GB/s = 0.73 W [E].
- Formats: `EXT_color_buffer_float` exists on 99.9 % of Android and 100 % of iOS WebGL2 ([web3dsurvey](https://web3dsurvey.com/webgl2/extensions/EXT_color_buffer_float)) [R]; test this one, a Pixel 6 Pro lacks the *half_float* variant ([#33114](https://github.com/mrdoob/three.js/pull/33114)) [S]. => Scene colour **R11F_G11F_B10F** (4 bytes, no alpha), fallback RGBA8 with colour/4. Its 3 % steps in blue stay below one display step in dark tones and show only in bright smooth areas, so sky, moon halo and mist add ±1.5 % noise. RGBA16F on High would cost ~0.1 W more [E].
- iPhones have **no linear filtering of 32-bit float textures**, and `EXT_float_blend` is gone there since iOS 16 (browser-compat-data) [S]. => 32F textures are read with `texelFetch` only and never blended into.
- Values above 65504 become infinity and turn into black blocks after bloom: one bright core blackened 525 of 4096 pixels in our test, `min(c, 64.)` cured it [L].
- Invalidate only what you cleared *and* drew this frame: on iOS builds of June-Oct 2026 an unwritten attachment was refilled by the CPU, **3-12 ms per frame** ([bug 328158](https://bugs.webkit.org/show_bug.cgi?id=328158)) [S].

=> Passes per frame (limit 10, WebKit's comfort limit is 16):

| # | Pass | Target | Rules |
|---|---|---|---|
| 1 | Character shadow | 1024² / 768² depth 16 + R8 | High and Medium only |
| 2 | Scene: characters, buildings, props, terrain, grass, sky, then alpha-tested leaves, water, mist, particles | S = R11F + depth 24 renderbuffer | full clear, scissor off; then `gl.invalidateFramebuffer(gl.FRAMEBUFFER,[gl.DEPTH_ATTACHMENT])` while S is bound |
| 3-9 | Bloom: 1 prefilter to 1/4 size, down and up steps | R11F, no depth | 7 / 5 / 3 passes |
| 10 | Composite: upscale, FXAA, bloom, tone map, colour grade, vignette, dither | canvas | no depth, writes alpha 1.0 |

- Canvas context: `antialias:false, depth:false, stencil:false`, alpha left on: `alpha:false` is emulated and can cost an extra pass ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices), [WebKit bug 334337](https://bugs.webkit.org/show_bug.cgi?id=334337)) [S].

## 4. Geometry and draw calls
- There is no systematic public WebGL measurement for iPhone 11-13, Adreno 6xx or Mali-G5x; these are the usable points:
- PlayCanvas 100-200 calls for low-end phones ([guidelines](https://developer.playcanvas.com/user-manual/optimization/guidelines/)) [S]; an Arm engineer ~500 for native apps ([forum](https://community.arm.com/support-forums/f/graphics-gaming-and-vr-forum/48848/overhead-of-the-driver)) [R]; Meta for busy games on Adreno 540 / 650 headsets: 50-150 / 80-200 calls, 350-500 k / 750 k-1 M triangles ([unity-perf](https://developers.meta.com/horizon/documentation/unity/unity-perf/)) [R]; a three.js app on iPhone 12 went from 387 to 42 calls and from ~10 to ~30 fps ([write-up](https://javascript.plainenglish.io/how-we-optimized-our-three-js-application-to-run-on-mobile-devices-4a3bc9e572f4)) [R]; Arm's Armies demo ran 210 k triangles at ~30 fps ([Android docs](https://developer.android.com/games/optimize/geometry)) [S].
- Our three.js test: 1.3 µs of JavaScript per call, ~4.5 µs with Chrome's command writing; **90 calls = 0.40 ms** on the server core [L], about 1-1.5 ms on a weak phone [E].
- Keep triangles larger than ~10 pixels, halve triangles per LOD, meshes < 65 536 vertices, 16-bit indices ([Android docs](https://developer.android.com/games/optimize/geometry)) [S].
- Small vertices pay off: 48 -> 16 bytes cut vertex traffic of the binning step from 27 to 9 GB/s on a Pixel 4; positions in their own stream helped again ([Android docs](https://developer.android.com/games/optimize/vertex-data-management)) [S].
- => Vertex: position 3x snorm16 + 1 spare (8 B, own stream); octahedral normal 2x snorm8 + AO + tint id (4 B); uv 2x unorm16 (4 B); skinned +8 B. **Every offset and stride a multiple of 4**, otherwise WebKit converts the buffer ([VertexArrayMtl.mm](https://github.com/WebKit/WebKit/blob/main/Source/ThirdParty/ANGLE/src/libANGLE/renderer/metal/VertexArrayMtl.mm)) [S].
- Instancing on iPhone is healthy again since iOS 15 ([bug 218949](https://bugs.webkit.org/show_bug.cgi?id=218949)) [R]. `bufferSubData` on uniform buffers was a time sink on iOS 16 ([Babylon](https://forum.babylonjs.com/t/high-cpu-usage-in-buffersubdata-on-safari-v5-32-1/35730)) [R]. => no UBOs; one pose texture + ≤ 3 instance streams uploaded per frame.
- Limits on iPhone: 1024 uniform vectors, UBO blocks 16 KB, 16 blocks and 16 samplers per stage (DisplayMtl.mm) [S]; WebGL2 guarantees only 256 vertex uniform vectors. Bones for a crowd never fit into uniforms => textures.
- => Culling on the CPU over ~3 000 instances in 32 m cells: 0.07 ms on the server, 0.41 ms at 6x throttle [L]; repack only after 1 m or 3° of camera change, with the same margin around the view.

| Triangles on screen (limit) | High 250 k | Medium 180 k | Low 95 k | Draw calls H/M/L |
|---|---|---|---|---|
| Terrain patches (512 tris each) | 90 = 46 k | 64 = 33 k | 48 = 25 k | 1 / 1 / 1 |
| Grass (near blades 3 tris, mid blades 1) | 9 k + 27 k = 54 k | 6 k + 18 k = 36 k | 0 + 12 k | 2 / 2 / 1 |
| Trees (LOD0 ≤ 900, LOD1 ≤ 180, cards 4) | 42 k | 28 k | 15 k | 11 / 11 / 8 |
| Buildings, rocks, props | 34 k | 25 k | 14 k | 22 / 20 / 16 |
| Hero 7 k + fighters LOD0 2.2 k, LOD1 0.9 k, LOD2 0.33 k | 8/16/40 = 52 k | 6/14/34 = 44 k | 0/12/24 = 26 k | 14 / 12 / 10 |
| Shadow pass, water, sky, particles, markers | 18 k | 14 k | 2 k | 15 / 14 / 8 |
| Post chain | – | – | – | 8 / 6 / 4 |

- Portrait shows fewer objects, landscape more: check triangle and call limits in landscape, fill rate in portrait.

## 5. Overdraw: foliage, grass, particles
- Apple: opaque pixels are free of overdraw in any order; draw groups strictly as **opaque -> discard ("feedback") -> blended**, no depth pre-pass ([WWDC20 10632](https://developer.apple.com/videos/play/wwdc2020/10632)) [S]. Qualcomm: discard after opaque, front to back ([shader guide](https://developer.qualcomm.com/sites/default/files/docs/adreno-gpu/snapdragon-game-toolkit/gdg/gpu/best_practices_shaders.html)) [R]. Imagination prefers blending to discard ([rule](https://docs.imgtec.com/starter-guides/powervr-architecture/html/topics/rules/do-not-use-discard.html)); Arm/Google say measure both, foliage usually looks better alpha-tested ([Android docs](https://developer.android.com/games/optimize/materials)) [R][S].
- => Opaque order for the other GPUs: hero and fighters, near buildings and props, terrain, grass, far trees, **sky last** (depth test, no write).
- => **Grass has no alpha at all**: solid triangle blades. Shipped proof: Bruno Simon's folio-2025 draws 280x280 = 78 400 one-triangle blades in one call, wrapped around the camera with `mod()` in the vertex shader, zero CPU work ([Grass.js](https://github.com/brunosimon/folio-2025/blob/main/sources/Game/World/Grass.js)) [S]. We copy the idea: colour from the ground map, height from the light map's B channel (0 = no blade), blade width grows with distance so it never falls below 1.3 px, height shrinks to 0 in the last 25 % of the range.
- => **Leaves**: alpha test only within LOD0 distance, mips built with constant coverage, leaf cards ≤ 45 % empty area, LOD1 and cards opaque or alpha-tested with small area. No LOD cross-fade with discard; use a short scale-in. Alpha-to-coverage needs MSAA, so not in v1.
- => **Particles and mist**: one premultiplied-alpha program for glow and smoke, one draw each; total blended area ≤ 1.2 / 0.8 / 0.4 screens; every quad fades out nearer than 3 m. No soft particles: reading scene depth means storing it. Most mist is a height + distance formula inside every world shader (per vertex on Low).
- No `backdrop-filter` on HUD panels: the browser re-blurs the 3D picture every frame ([mobile-first three.js game](https://discourse.threejs.org/t/yunjianshan-a-calm-3d-mountain-walk-in-the-browser-mobile-first/97574)) [R].

## 6. Terrain, baked light, land that changes owner
- => One height map 1025² (1 m grid) as **32-bit float**; half float has only 6 cm steps above 64 m. CPU copy for collision: 1 000 bilinear lookups = 0.03 ms (0.23 at 6x throttle) [L].
- => Terrain = one instanced 17x17 patch with skirts, sizes 32-256 m picked by a small quadtree each frame, `texelFetch` heights in the vertex shader, LOD edges morphed (CDLOD). One draw call, no geometry upload. Vertex texture units are guaranteed ≥ 16 in WebGL2; float textures need no filter this way.
- => Per pixel: macro colour, light map, 2 detail layers from the array (1 on Low), normal map: 4-5 fetches. Array layers must be uploaded in one `texSubImage3D` from raw bytes: GPU copies between array layers land in layer 0 on some Adreno phones (Galaxy Z Fold 7, [#33211](https://github.com/mrdoob/three.js/issues/33211)) [S].
- => World light is baked: ground light map 0.5 m/texel; props and trees get one baked light value per instance; characters sample the light map at their feet, so they darken when they walk into the castle's shadow.
- => **Conquest wave is data only**: region id map (256², nearest, edge wobble by noise) + a 16x1 texture with owner blend per region + uniforms for wave centre and radius. All shaders read `owner = mix(old, new, wave)`. Both looks live in the same meshes and atlases (leaf cards shrink into the branch, colours shift). A conquest must create **0 programs, 0 textures, 0 buffers**.

## 7. Shadows
- => World: baked only. Hero, leader and near fighters: one orthographic map that follows the hero, snapped to texels, stretched along the fixed moon direction. Received by terrain, grass (vertex), hero and buildings.
- => Own depth-only pass, not `renderer.shadowMap`: three allocates RGBA8 + 24-bit depth and walks the scene again [S]. We use a 16-bit `DepthTexture` with `compareFunction` and `LinearFilter`: hardware 2x2 smoothing for one fetch (works without GL errors in r187 and r188 [L]).
- => High 1024², 4 taps, 26 m box, ≤ 18 casters as LOD1; Medium 768², 1 tap, 22 m, ≤ 12 casters; Low and everyone farther away: soft blob quads, one instanced draw. PCFSoft no longer exists in three; r187 maps it to PCF [S].

## 8. Crowds and skinning
- => **Poses on the CPU, skinning on the GPU.** 24 skeletons (40 bones, two clips blended, full hierarchy) take 0.08 ms on the server core, 0.39-0.55 ms at 4-6x throttle [L]; so real blending, hit reactions and look-at are affordable for everyone.
- => One pose texture RGBA32F, 120 texels wide, one row per unit (3 texels per bone = 3x4 matrix), two rows for a 64-bone hero or leader; one upload of ~130 KB per frame. Vertex shader: `texelFetch`, 4 influences on LOD0 (12 fetches), 2 on LOD1, 1 on LOD2. Update rate: hero and LOD0 every frame, LOD1 30 Hz, LOD2 10-15 Hz.
- Instance row: position + yaw, scale + hit flash, tint, owner side, pose row. 8 floats are enough; `InstancedMesh` always carries 16.
- If frames are ever baked into textures: blend two `texelFetch` results by hand. Hardware filtering of half-float animation textures shivers on Adreno and Mali ([keaukraine](https://dev.to/keaukraine/filtering-of-half-float-textures-on-different-mobile-gpus-40bl)) [R]. Do not use `packHalf2x16`: wrong for tiny values on an Adreno 750 ([PlayCanvas #8121](https://github.com/playcanvas/engine/pull/8121)) [S].
- => Skeleton limits: hero and leaders 64 bones, units 40; one mesh + one material per unit type and LOD; the two armies share skeletons per body type.

## 9. Shaders: precision, loops, compile hitches
- `mediump` is a true 16-bit float on phones and a plain 32-bit float on desktops, so mistakes show only on phones. Apple: 16-bit types are faster, use them where possible (WWDC20 10632) [S].
- Without a declaration, `sampler2D` is **lowp** (range ±2 on iPhone, [MDN](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)) [S]; array and shadow samplers have no default, so the shader does not compile [L]. => every shader starts with one of these headers:

```glsl
// vertex
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray;
// fragment
precision mediump float; precision mediump int; precision mediump sampler2D; precision mediump sampler2DArray; precision highp sampler2DShadow;
```
- => `highp` by hand for: world and view position, distances, time, depth, tiled uv and uv on ≥ 1024² textures, hash and noise input. `dot(v,v)` overflows in mediump beyond 255 m; mediump world x/z has 0.5 m steps at 512 m. No `sin()` hash: use a noise texture or a highp integer hash. Chrome's `--emulate-shader-precision` changed nothing in our headless set-up [L], so these rules must be kept by review.
- => Loops with constant bounds only. No dynamically indexed uniform arrays: Safari hung on them ([234926](https://bugs.webkit.org/show_bug.cgi?id=234926)) and old Adreno drivers misread them [R]; tables go into tiny textures.
- => At most **20 programs**: terrain, grass, static opaque, leaves, skinned (4 / 2 / 1 influences), hero, shadow, water, sky, particles, mist, markers + blobs, bloom x3, composite x2, spare 1. Changing quality or land owner never creates a program.
- Compile facts: Safari and Chrome have `KHR_parallel_shader_compile` [S], but
  - built-in and `ShaderMaterial` programs compile **twice** if `compile()` ran with the canvas bound and drawing then goes to a render target; `RawShaderMaterial` does not [L];
  - after `compileAsync` the first real draw still asks the driver for every uniform and attribute, one blocking question each [L];
  - on iPhone the Metal pipeline is built **at the first draw** for each mix of colour format, depth format, sample count, blending and vertex layout ([ProgramExecutableMtl.mm](https://github.com/WebKit/WebKit/blob/main/Source/ThirdParty/ANGLE/src/libANGLE/renderer/metal/ProgramExecutableMtl.mm)) [S].
- => **Warm-up**: 1) start all compiles first, before textures; 2) `renderer.setRenderTarget(S)`, `await renderer.compileAsync(...)`; 3) draw every program once with 1 instance into the real target types with the real blend states, two programs per frame; 4) same for shadow and post; 5) only then fade the loading picture. Its animation must be a CSS `transform`, which keeps moving while the main thread is busy.
- A single draw that takes too long resets the GPU and loses the context ([bug 328185](https://bugs.webkit.org/show_bug.cgi?id=328185)) [S]: warm-up draws are tiny, never full-screen torture tests.

## 10. Textures and loading
- Same 1024² picture, detailed / smooth: WebP q80 138 / 20 KB, KTX2-ETC1S 157 / 134 KB with mips; smooth only: JPEG q80 35 KB, KTX2-UASTC 985 KB. Time on the server core: WebP decode 8-16 ms, ETC1S to ETC2 7-12 ms, to ASTC 18-26 ms; the transcoder is 260 KB gzipped extra [L]. GPU memory of 1024² with mips: RGBA8 5.6 MB, ASTC 4x4 1.4 MB, ETC2 RGB 0.7 MB.
- => v1 uses **WebP + RGBA8**: our texel budget fits, no wasm, and the page host's review for sharing with outsiders lists JPEG, PNG, GIF, WebP, MP4, WebM, MP3 and WAV as reviewable media. KTX2-ETC1S for the two 2048² colour sheets is plan B if heat or memory demands it.
- => **Data maps (light map, normals, height, region ids) are lossless WebP.** Lossy WebP always (JPEG usually) stores colour at half resolution and mixes channels: with three independent maps packed into RGB at quality 90, 15 % of the blue values were off by more than 32/255, and the lossless file was even smaller (205 against 245 KB) [L]. Bytes come from an opaque picture through `OffscreenCanvas` 2D in the worker.
- => Meshes and clips are not media, so `.glb` / `.bin` may block public sharing. All binaries go through one loader function; first choice is a file the host accepts for sure (base64 inside `.js`/`.json`; gzip brings it back to 100.4 % of the binary size [L]). Test this with a dummy page in week one.
- Safari decodes `createImageBitmap(blob)` on the calling thread ([ImageBitmap.cpp](https://github.com/WebKit/WebKit/blob/main/Source/WebCore/html/ImageBitmap.cpp)) [S]. => decode in **one worker** (blob URL), transfer the bitmap. Always pass `{imageOrientation:'none'|'flipY', premultiplyAlpha:'none', colorSpaceConversion:'none'}`: upload flags for flip and premultiply are ignored for bitmaps, in WebKit and in three [S].
- One 1080p bitmap upload blocked the page for ~14 ms on an iPhone 12 Pro (iOS 15.2, [234920](https://bugs.webkit.org/show_bug.cgi?id=234920)) [R].
- => Uploads only behind the loading picture and on the still side-choice and intro screens, one texture per frame with `renderer.initTexture()`; nothing is allocated on the GPU once the player has control. Never call `getError`, `getParameter`, `readPixels` in the loop: they can stall for 1 ms and much longer (MDN) [S].
- => Download order (≤ 14 MB): code 0.3, title picture, shaders, ground, castle vista, hero, one enemy = **first playable ≤ 6 MB**; the rest arrives during side choice and intro and is uploaded and warmed up before control is handed over. Mipmaps with `generateMipmap`, anisotropy only on ground and buildings.

## 11. Post chain, anti-aliasing, dynamic resolution
- Arm: standard bloom cost ~3 ms in a shipped mobile game; dual filtering (down/up chain) was ~14x faster than a Gaussian at 1080p ([Arm](https://developer.arm.com/community/arm-community-blogs/b/mobile-graphics-and-gaming-blog/posts/post-processing-effects-on-mobile-optimization-and-alternatives), [SIGGRAPH notes](https://community.arm.com:443/cfs-file/__key/communityserver-blogs-components-weblogfiles/00-00-00-20-66/siggraph2015_2D00_mmg_2D00_marius_2D00_notes.pdf)) [R]. folio-2025 uses 2 bloom levels on phones instead of 5 [S].
- => Bloom: prefilter straight to 1/4 width and height with 4 bilinear taps, dual-filter down and up; sizes 1/4, 1/8, 1/16, (1/32 on High). Source clamp 64, soft knee. Whole chain writes ~0.16 x scene pixels.
- => Everything else in one composite shader: bilinear upscale with light sharpening, FXAA (High, Medium), bloom, filmic curve, side-dependent colour grade (one 3D-in-2D LUT or 6 uniforms), vignette, ±0.5/255 blue-noise dither (dark night skies band without it). No SSAO, no depth of field, no motion blur, no SSR.
- Resizing the *canvas* reallocates its storage at each width/height assignment and has lost the context ([bug 325943](https://bugs.webkit.org/show_bug.cgi?id=325943), fixed Oct 2026) [S]. => canvas size changes only on rotation (150 ms debounce) or when the player picks a level in the menu; a level change by the governor keeps the canvas. Dynamic resolution resizes S and the bloom targets with `setSize`, in 4 steps, at most once per 1.5 s; the first use is always a full clear. Pipelines do not depend on size, so nothing recompiles.

## 12. Loop, frame pacing, heat
- **Safari caps `requestAnimationFrame` at 30 fps** in Low Power Mode and in a cross-origin frame **until the first tap inside it** ([AnimationFrameRate.cpp](https://github.com/WebKit/WebKit/blob/main/Source/WebCore/platform/graphics/AnimationFrameRate.cpp), [Document.cpp](https://github.com/WebKit/WebKit/blob/main/Source/WebCore/dom/Document.cpp)) [S]. We are such a frame. => title screen says "Dokun ve başla"; no measuring before that tap.
- Safari prefers ~60 fps even on 120 Hz iPhones (`PreferPageRenderingUpdatesNear60FPSEnabled` = true, [preferences](https://github.com/WebKit/WebKit/blob/main/Source/WTF/Scripts/Preferences/UnifiedWebPreferences.yaml)) [S]; Chrome Android follows the display (60/90/120) [R]. rAF timestamps may be rounded to 1 ms (MDN) [S]. WebKit's own frame halving under heat exists but is switched off (`RespondToThermalPressureAggressively` = false) [S].
- => Fixed simulation at 60 Hz, rendering interpolated ([Fix Your Timestep](https://gafferongames.com/post/fix_your_timestep/), dt snapping after [Glaiel](https://medium.com/@tglaiel/how-to-make-your-game-run-at-60fps-24c61210fe75)):

```js
function frame(t){ raf(frame); let dt=t-last;                    // t = rAF time stamp, never Date.now()
  if(hidden||!(dt<250)){ last=t; acc=k=0; return; }               // first call, resume, rotation, debugger
  if(++k<N) return; k=0;                                          // N=1 at 60/90 Hz, 2 at 120 Hz or for the 30 lock
  last=t; const n=Math.max(1,Math.round(dt/D)); if(Math.abs(dt-n*D)<2.5) dt=n*D;   // snap to display interval D
  acc=Math.min(acc+dt,67); input.sample();                        // newest finger positions, once per frame
  while(acc>=STEP-.01){ savePrev(); sim(STEP); acc-=STEP; }       // STEP=1000/60; after 4 steps time slows down
  draw(acc/STEP); governor(dt); }                                 // interpolate previous -> current state
```
- Simulated with 1 ms rounding at 60 Hz: without the snap line one frame in three runs 0 steps and one in three runs 2; with it every frame runs exactly 1 [L].
- Heat, 3DMark 20-minute loops [R]: iPhone 11 Pro kept 51.7 % ([HotHardware](https://hothardware.com/news/ul-benchmarks-3dmark-wildlife-stress-test-benchmark-iphone-android)), iPhone 15 Pro Max lost ~40 % ([Notebookcheck](https://www.notebookcheck.com/Apple-iPhone-15-Pro-Max-drosselt-in-unserem-GPU-Stresstest-bis-zu-40-ist-trotzdem-schneller-als-iPhone-14-Pro-Max.756382.0.html)), iPhone 17 Pro Max kept 65 % ([Tom's Guide](https://www.tomsguide.com/uk/phones/iphones/iphone-17-pro-max-endurance-tested-does-the-new-design-actually-improve-performance)). WebGL users report iPhone 16 falling from 60 to 20-30 fps after 15-30 s ([Babylon](https://forum.babylonjs.com/t/2x-fps-drop-after-spending-20-seconds-ios-18/54541), [Verge3D](https://www.soft8soft.com/?p=84978)), cause unknown.
- => Cold GPU ≤ 8.5 ms (8.5 / 0.55 = 15.5 ms when hot). Map, menus, dialogue and level-up screens render at 30 fps or stand still; hidden page = loop stopped. An even 30 beats a wobbling 45.

## 13. JavaScript and garbage
- Slow Roads (three.js, endless world) found that a heavy collection takes several frames; pooling and preallocation fixed it ([web.dev](https://web.dev/case-studies/slow-roads)) [R].
- => After loading, **0 allocations per frame** in sim, culling and draw: typed arrays per component, pools for hits, particles, sounds and numbers; no `map/filter/forEach`, spread, closures, string building or `new Vector3` in the loop. HUD text changes only when the value changes, and only `transform`/`opacity` animate.
- => AI in slices: 10 Hz near, 4 Hz far, staggered by id; path requests ≤ 2 per frame. Main thread only; the one worker ends after loading. `OffscreenCanvas` rendering is possible from iOS 17 but buys us nothing here.
- `requestIdleCallback` does not exist in Safari, `DecompressionStream('gzip')` does from 16.4 (browser-compat-data) [S].

## 14. Touch
- => Pointer Events on one full-screen layer with `touch-action:none`, `setPointerCapture`, a map pointerId -> role (left floating stick, right camera, button). Act on **pointerdown**, never on `click`. `pointercancel` = release. Buttons in combat are circles hit-tested by us, not DOM elements.
- => Extra non-passive `touchstart`/`touchmove` listener with `preventDefault()` on that layer, plus `-webkit-user-select:none; -webkit-touch-callout:none`: stops the iOS loupe, double-tap zoom and rubber band. CSS alone does not ([231161](https://bugs.webkit.org/show_bug.cgi?id=231161), [forum](https://developer.apple.com/forums/thread/808606)) [R]. Menus stay normal, scrollable DOM with `touch-action:manipulation`.
- No `getCoalescedEvents`: on iOS 18.2 its events carried pointer id 0 ([287988@main](https://commits.webkit.org/287988@main)); `pointerrawupdate` does not exist in Safari [S].
- => Nothing to press within 24 px of the left/right edge and 34 px of the bottom (system gestures). Stick dead zone 8 %, radius 56 px, targets ≥ 56 px, drawn feedback in the same frame as the touch.
- => The chain finger -> rAF -> GPU -> screen already takes 2-3 frames [E]: no smoothing on the stick, camera smoothing ≤ 60 ms, attack start-up frames ≤ 100 ms with an instant sound.

## 15. Viewport and safe areas
- => Root `position:fixed; inset:0`, size from a `ResizeObserver` in CSS pixels. No `100vh`; `dvh` inside the frame is only the frame's height and was buggy on iOS 26 ([Apple forum](https://developer.apple.com/forums/thread/803987)) [R]. `devicePixelContentBoxSize` is missing in Safari [S].
- => `viewport-fit=cover` with `max(12px, env(safe-area-inset-*))` everywhere: the Claude iOS app draws such pages under its top bar (host rules), yet the insets were always 0 in cross-site frames under site isolation until [326492@main](https://commits.webkit.org/326492@main) (12 Nov 2026) [S]. So never trust 0.
- => Start values [E]: vertical field of view 62° portrait, 48° landscape; HUD laid out for 360x560 CSS px upward. Rotation is always possible: `screen.orientation.lock` does not exist on iOS [S].

## 16. Audio
- Unlock events for touch are `touchend`, `pointerup`, `click`, not `pointerdown` ([MDN](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/User_activation)) [S]. => create and `resume()` one `AudioContext` in the "Dokun ve başla" handler, play one silent buffer.
- iOS sets the state to `interrupted` after calls, lock or app switch ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/BaseAudioContext/state)) [S]; some versions say `running` and stay silent [R]. => on return: pause overlay "Devam etmek için dokun", `resume()` in that tap; if `currentTime` has not moved after 300 ms, build a new context.
- Web Audio obeys the iPhone's silent switch ([237322](https://bugs.webkit.org/show_bug.cgi?id=237322)) [R]. `navigator.audioSession.type='playback'` is **silently ignored in a frame without microphone permission** ([DOMAudioSession.cpp](https://github.com/WebKit/WebKit/blob/main/Source/WebCore/Modules/audiosession/DOMAudioSession.cpp)) [S]. => accept it; show once: "Ses gelmiyorsa telefonun sessiz modda olabilir."
- One report: starting an audio engine halved the frame rate on iOS 26.3 ([Babylon](https://forum.babylonjs.com/t/audio-engine-tanking-fps-in-ios-safari/63232)) [R]. => one context, ≤ 24 voices, no per-frame `resume()`; panner nodes only for 6 nearest sounds; settings switch "Ses kapalı" really closes the context, so we can compare.

## 17. What the page frame changes (host rules read today + browser data)
- Works: own files, workers from own files or blob URLs, Web Audio after a tap, pointer events, WebGL2. Blocked: requests to other hosts, `alert/confirm`, downloads by script, clipboard reading, motion sensors, share, service workers. Query strings do not reach the page, only a plain `#name` does.
- `localStorage` / `IndexedDB` "may be missing or throw" => every access in `try/catch`, game state kept in memory, autosave after each region event, "kayıt tutulamıyor" notice if storage fails.
- Vibration is blocked in cross-origin frames even on Android; element fullscreen does not exist on iPhone and can be refused elsewhere (browser-compat-data) [S]. => screen shake, flash and sound carry the impact; the layout never assumes fullscreen.
- Screen wake lock needs a frame permission we do not control ([WakeLock.cpp](https://github.com/WebKit/WebKit/blob/main/Source/WebCore/Modules/screen-wake-lock/WakeLock.cpp)) [S]. => try once, ignore refusal; no scene without a touch longer than 25 s.
- A new published version reloads the page for everybody who has it open => hand the running state over with the host's `claude.hot.snapshot`, plus the autosave. The `ui` capability with `claims:"all"` removes the host's button row above the game.
- Lockdown Mode switches WebGL off [S] => friendly message if `getContext('webgl2')` returns null.

## 18. three.js: switches and traps (r187, checked in the source)
- Build: from r186 there are **no minified files**, since r161 no global script build [L]. => `esbuild` bundle to one classic script `window.THREE`, target `es2020`; our export list gives 534 KB, **133 KB gzip** [L].

| Item | Our setting | Why |
|---|---|---|
| Constructor | `{canvas, antialias:false, depth:false, stencil:false}`, default `powerPreference` | canvas gets only the composite; `high-performance` made texture uploads slow on iOS 15.5-17 ([281856@main](https://commits.webkit.org/281856@main)) |
| Materials | `RawShaderMaterial`, `glslVersion:GLSL3` | no extra variants, no hidden defines; we write tone mapping and sRGB ourselves in the composite |
| Colour | colour textures `SRGBColorSpace`, data textures `NoColorSpace`; `new Color('#hex')` is already converted to linear | `outputColorSpace` and `toneMapping` do nothing for raw materials or render targets |
| `autoClear`, `info.autoReset` | both `false` | several passes per frame; call `info.reset()` once and read calls, triangles, programs, textures at the end |
| `sortObjects` | `false`, order by list | sorting computes bounding spheres even for `frustumCulled=false` and prints NaN warnings for 2D geometry [L] |
| Matrices | `scene.matrixWorldAutoUpdate=false`; static objects also `matrixAutoUpdate=false` | otherwise every object is visited every frame; global defaults are deprecated in r188 |
| Instances | `InstancedBufferGeometry` + own attributes, `frustumCulled=false` | `InstancedMesh` keeps a stale bounding sphere: instances moved into view stayed invisible until `computeBoundingSphere()` [L] |
| Scene target | `{format:RGBFormat, type:UnsignedInt101111Type, depthBuffer:true, stencilBuffer:false}` | gives R11F_G11F_B10F, no GL errors in r187/r188 [L] |
| Multisampled target | `samples:0` | `samples:4` works and is resolved by a blit inside `render()`; `resolveDepthBuffer` and `storeMultisampled…` save nothing on phones (section 3) |
| Built-in post chain | not used | `outputBufferType` + `setEffects()` allocate RGBA16F targets, with 4 samples when `antialias:true` |
| Viewport | on a render target it is in real pixels since r187 | older snippets multiply by pixel ratio |
| Shadow target | `DepthTexture(w,h,UnsignedShortType)`, `compareFunction=LessEqualCompare`, `LinearFilter`, colour `RedFormat` | samples as `sampler2DShadow` without GL errors [L] |
| Shader checks | `debug.checkShaderErrors` only in development | log queries block |
| Half-float attributes | avoid `Float16BufferAttribute` | r188 needs `Float16Array` = iOS 18.2+, Chrome 135+ |
| Context restore | three rebuilds only its own state; textures come back from `texture.image` | closed bitmaps cannot come back: re-run our upload stage |

## 19. Frame budget (16.6 ms, phone cold) [E, except where section 4 and 8 give lab ratios]

| CPU, main thread (ms) | iPhone 11-13 | mid Android | GPU (ms) | High on class A | Medium on class B | Low on class C |
|---|---|---|---|---|---|---|
| Input, camera | 0.2 | 0.4 | Shadow map | 0.5 | 0.5 | 0 |
| Simulation 60 Hz | 1.2 | 2.5 | Terrain | 1.3 | 1.3 | 2.6 |
| AI slices | 0.5 | 1.0 | Grass | 1.0 | 0.9 | 1.4 |
| Poses | 0.3 | 1.2 | Trees, buildings, props | 1.6 | 1.5 | 2.6 |
| Culling, packing | 0.3 | 0.6 | Characters | 0.8 | 0.8 | 1.8 |
| Uploads | 0.3 | 0.6 | Sky, water | 0.4 | 0.4 | 0.7 |
| three.js submit | 0.6 | 1.4 | Particles, mist | 0.9 | 0.8 | 1.0 |
| HUD, audio | 0.4 | 0.8 | Bloom | 0.5 | 0.4 | 0.6 |
| | | | Composite, FXAA | 0.8 | 0.7 | 0.9 |
| **Sum / limit** | **3.8 / 5** | **8.5 / 9** | **Sum / limit** | **7.8 / 8.5** | **7.3 / 8.5** | **11.6 / 13** |

Hard numbers per frame: passes ≤ 10, calls ≤ 90, triangles ≤ 250 k, uploads ≤ 300 KB, allocations 0, programs 20, GPU data ≤ 190 MB, late frames ≤ 1 %.

## 20. Three quality levels – exact settings, choice, change

| Setting | High | Medium | Low |
|---|---|---|---|
| Scene buffer S, full step | 1.30 MP (DPR ≈ 2.2) | 0.90 MP (≈ 1.8) | 0.50 MP (≈ 1.35) |
| Canvas buffer | 1.60 MP | 1.20 MP | 0.80 MP |
| Resolution steps (area) | 1 / .82 / .67 / .55 | 1 / .82 / .67 / .55 | 1 / .82 / .67 |
| Anti-aliasing | FXAA | FXAA | none, softer upscale |
| Bloom sizes | 4 | 3 | 2 |
| Character shadows | 1024², 4 taps, 26 m | 768², 1 tap, 22 m | blobs |
| Grass near / mid range | 16 / 46 m | 13 / 38 m | – / 26 m |
| Grass blades near / mid | 9 k / 27 k | 6 k / 18 k | 0 / 12 k |
| Terrain detail layers, anisotropy | 2 + normals, 4x | 2 + normals, 2x | 1, 1x |
| Trees LOD0 / LOD1 / cards to | 28 / 90 / 420 m | 20 / 65 / 340 m | 12 / 45 / 240 m |
| Props, distance | 220 m | 160 m | 110 m |
| Fighters LOD0 / LOD1 / LOD2 | 8 / 16 / 40 | 6 / 14 / 34 | 0 / 12 / 24 |
| Pose rate LOD1 / LOD2 | 30 / 15 Hz | 30 / 12 Hz | 20 / 10 Hz |
| Particles, blended area | 450, 1.2 screens | 260, 0.8 | 120, 0.4 |
| Mist cards, fog formula | 8, per pixel | 5, per pixel | 2, per vertex |
| Water | 2 normal scrolls, moon glitter | same, 1 scroll | 1 scroll, no glitter |
| Textures | full | full | one mip dropped (fixed at load) |
| Fallback | – | – | 30 fps lock |

**Choosing** (once, after the first tap, ~2 s, hidden behind the side-choice camera move over the real castle scene):
1. Prior: Android renderer string from `WEBGL_debug_renderer_info` (Adreno 660+ / 7xx / 8xx, Mali-G710+ -> High; Adreno 640-650, G77/G78 -> Medium; rest Low), `deviceMemory` ≤ 4 -> Low textures. iPhones all say "Apple GPU" -> Medium. A stored result (same renderer + screen size, < 14 days) wins.
2. D = display interval, median of 30 almost empty frames; V = the interval we aim at (D, or 2 D at 120 Hz). D ≈ 33 ms = capped (Low Power Mode): take Medium, run at 30, never step up, measure D again every 60 s.
3. Load test instead of a GPU timer (`EXT_disjoint_timer_query_webgl2` is unavailable on iOS and Android [S]; rAF only tells whether a deadline was met, [thread](https://discourse.threejs.org/t/adaptive-pixel-ratio-on-phones-step-up-only-what-the-device-sustains/96534) [R]): 40 frames of the Medium picture, then 40 frames with the whole chain (scene, bloom, composite) **run twice per frame**; drop the first 10, stop a round after 10 late frames, no uploads or decoding meanwhile. Twice is on time -> High. Once is on time, twice is late -> Medium. Once is late -> Low. (Doubling only the scene pass can fool tile GPUs: they skip work that is cleared unseen.)

**Governor** (every frame, no allocations; late = dt > 1.4 V; window = 90 frames; ignore the first 2 s after load, resume, rotation, level change):
- Down: ≥ 10 % late -> one resolution step (cooldown 1.5 s). Ten late in 16 frames -> two steps. Lowest step and ≥ 15 % late for 4 s -> next lower level, at its step with the next smaller pixel count (High .55 = 0.72 MP -> Medium .67 = 0.60 MP). Levels are uniforms, counts and ranges, so this is instant; canvas and textures stay.
- CPU check first: if our own JavaScript took > 60 % of V in the late frames, do not touch pixels; lower pose rates, LOD2 count and AI rate instead.
- Up: ≤ 1 % late for 20 s and not in a fight -> one step. If that brings ≥ 10 % late within 8 s, go back and block it for 2 min, doubling up to 10 min. A higher *level* only on map, menu or conquest screens.
- 30 lock: Low, lowest step, average dt > 1.2 V for 6 s -> draw every second frame (N doubled), simulation stays 60 Hz, resolution back up one step; try 60 again after 3 min.
- Settings menu: "Görüntü: Otomatik / Güzel / Dengeli / Akıcı". A manual choice fixes the level, resolution steps stay automatic.

## 21. The 15 worst traps
| # | Trap | Remedy |
|---|---|---|
| 1 | Safari runs us at 30 fps before the first tap or in Low Power Mode; an auto-tuner then ruins the picture | measure only after the tap; a steady 33 ms with low JS time is a cap, not a load |
| 2 | Page killed for memory, reload loop | budget of section 2, serial decode, audio at 32 kHz, crash marker -> lower start |
| 3 | MSAA or stored depth on a float target doubles or triples memory traffic | no MSAA, clear all, invalidate depth, R11F |
| 4 | Stutter on the first blood hit, first conquest, first boss | full warm-up with real targets and blend states; 0 new programs, textures, buffers in play |
| 5 | Works on desktop, broken on phones: lowp samplers, 16-bit overflow, coarse uv | precision headers, highp list; dev overlay switch "all highp": if the picture changes on the phone, it is a precision bug |
| 6 | Data treated like pictures: 32F filtering or blending, half-float filter shiver, packed maps in lossy files | `texelFetch` + manual mix, never blend into 32F, data maps lossless and `NoColorSpace` |
| 7 | App switch, phone call, memory pressure or a GPU reset can lose the context; before the Oct 2026 WebKit fix new contexts stayed dead after a reset | `preventDefault`, autosave, rebuild from kept Blobs on restore; no restore within 3 s -> overlay "Yenile" with `location.reload()`; pause on `visibilitychange` |
| 8 | Fine for 1 minute, half speed after 10 | cold GPU ≤ 8.5 ms, 30 fps menus, governor; test sessions of 30 min |
| 9 | Resolution flips up and down, picture pumps | slow up, fast down, blocked steps, no canvas resize |
| 10 | Leaves, mist and particles eat the fill rate | solid grass, short discard range, blended-area budget, 3 m fade, no depth reads |
| 11 | Infinity in the HDR target -> black squares | `min(c,64.)` before writing, no division by unclamped lengths |
| 12 | Decode and upload hitches; Safari decodes on the caller's thread | worker decode, one upload per frame, nothing in play |
| 13 | Misaligned vertex data, UBOs, dynamic index buffers slow on Metal | 4-byte alignment, no UBOs, static index buffers |
| 14 | Dead or lost sound: wrong unlock event, `interrupted`, silent switch | unlock on `pointerup`, resume in a tap, new context if stuck, one hint text |
| 15 | iOS gestures steal touches, stick keeps running | non-passive `preventDefault`, pointer capture, `pointercancel` = release, edge margins |

## 22. What we cannot know without a real phone – and how we stay safe
1. **True GPU milliseconds per pass.** Safe: probe + governor, budgets with 45 % reserve. Dev overlay (address ending in `#dev`, or 5 taps on the title moon): fps, late %, JS ms, V, level, step, calls, triangles, programs, textures; button "Kopyala" puts one text line on the clipboard for the user to send us; switches for grass, shadow, bloom, mist, audio, MSAA, RGBA16F and all-highp for A/B tests.
2. **Behaviour when hot**, and the unexplained iPhone 16 drop after 15-30 s. Safe: governor reacts within 2 s; first tests are 30-minute sessions.
3. **Whether audio halves the frame rate** on current iOS. Safe: overlay shows fps before and after sound start; audio can be closed completely.
4. **Real memory limit next to the claude.ai app or site.** Safe: ≤ 320 MB, crash marker, Low textures.
5. **What the frame allows** in the Claude apps (web view) versus the browser: storage, insets, sound, reload. Safe: feature tests at start, every refusal has a silent fallback, margins never below 12 px.
6. **Driver bugs** on Adreno and Mali. Safe: no exotic extensions, `texelFetch` over filtering tricks, small shaders; a program that fails to link is replaced by a flat-colour fallback and noted in the overlay.
7. **Which file types the host serves and reviews** for public links. Safe: dummy page test before the asset pipeline is final.
8. **Touch feel**: thumb reach, dead zone, camera speed. Safe: sizes, positions, opacity, left-handed mode and sensitivity in the settings, defaults changeable from one table.
9. **Night picture on real screens**: black crush on OLED, banding, glare outdoors. Safe: no surface below 2 % luminance, dither, brightness slider with a test picture at first start.
10. **Mobile data speed**. Safe: first playable ≤ 6 MB, visible progress in MB, retry per file.

Definition of done for every engine step: runs in headless Chrome at 390x700 and 800x340, 0 GL errors, `info` within section 4, no program / texture / buffer created during a scripted 3-minute fight (resolution steps excepted), JS ≤ 9 ms at 6x CPU throttle, survives `WEBGL_lose_context` lose + restore.
