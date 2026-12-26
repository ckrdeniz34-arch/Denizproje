# Sea of fog and beam: what one frame costs (js/27-sis.js)

Sizes from atolye/motor/BUTCE.md (852x393 css px, start step of each level). Reads are measured averages per pixel over the whole picture (`await sisSay()` in atolye/sis/say.js counts them in the shader). 3D noise (64³ RGBA8, one mip per read, two slices) counts 2.

| Pass | Y | O | D |
|---|---|---|---|
| furrow map 256² RG16F | 5 + 1-10 stamps (ALU) | same | same |
| shape map, one level of four per frame | 256² x 7 | 192² x 7 | 128² x 7 |
| light map of the same level (terrain, towers, near and far shadow, own ridges, hollows) | 256² x 18 | 192² x 16 | 128² x 14 |
| march, half size | 619x286, at most 15 inside samples (13 at the start step) | 498x230, 10 (9) | 522x241, 7 |
| .. map + noise reads: start / lane inside the fog / skimming the top | 7.0+7.9 / 10.5+17.6 / 12.3+11.6 | 7.1+4.1 / 9.5+8.5 / 10.0+5.2 | 5.7+2.7 / 6.9+6.7 / 8.3+3.0 |
| temporal accumulation (9 neighbours x 2 + history) | 19 | 19 | 19 |
| into the volume pass | 2 | 2 | 2 |
| **million reads per frame**, start / lane / skimming | 9.9 / 14.0 / 12.2 | 5.5 / 6.7 / 6.0 | 4.8 / 6.0 / 5.2 |
| **estimate** (A16 for Y, A14 for O, A12 for D) | 0.7 / 1.0 / 0.9 ms | 0.5 / 0.6 / 0.6 ms | 0.6 / 0.7 / 0.6 ms |
| beam, only while it is in the picture | 9 shadow taps + 6 map reads, up to +0.2 ms | 6 + 6 | 4, dragon as three capsules |
| dragon seen from the lamp (only while the beam is on her) | 256² depth | 128² | - |

Estimate: 14 G reads/s effective on an A16 (25 % of the bilinear peak, half-float targets), arithmetic runs beside it. A search step above the fog reads only the map and counts .36 of a sample.

Measured neighbour, same half-size target, same minute, software renderer: the breath (17-parcacik.js, ray march, seen from the player's camera, 2 % of the picture opaque) 43.6 ms, the fog over the whole picture 57.2 ms. Accumulation 8-10 ms, maps 16-36 ms.

- Saved elsewhere: no mirror pass while the water is hidden (`KK.Sis.suGor()`, patch of 14-su.js). That is most of the flight above the fog.
- Governor: every step of `KK.Kalite.adim` takes one sample away (at most 4, never below 5), the beam loses 2 of its samples from step 3 on.
- Memory: 512² x 2 + 1024² (sun map with fog) + 256² x 2 + half size x 4 targets: about 19 MB on Y, 16 on O, 15 on D. Nothing is created during play (`await sisDenet()` in atolye/sis/denet.js proves it; so does a whole mission in the real page, title to title, 26 Dec 06:20: 0 textures, buffers, targets or programs after the first second); at most 4 textures per program of its own, water stays at 16.
- Download: nothing (noise is made at load in 0.4 s, sliced; the 3D noise is the one of the breath).
