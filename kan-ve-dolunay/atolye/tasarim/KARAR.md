# KARAR.md – one truth for "Kan ve Dolunay"

24 Dec 2026, second version, checked against the code of 21:50. **This file wins.** Where it is silent: rules and story `SAVAS.md`, hands, camera and fights `HIS.md`, looks `GORSEL.md`, budgets `TEKNIK.md`, always in the form already standing in `js/`. A place file `45-yer-*.js` that sets its own posts and spawn points beside its own walls wins over 4.6.
Evidence: **[M]** measured today in the real game code, played headless by my bots · **[T]** checked on `dunya/arazi.npz` of 20:54 · **[S]** simulated in the documents' own models · **[E]** estimate · no mark = judgement.

## 0. Verdict
The idea is strong and the code is far ahead of the documents. Writing code will not be what fails. What can fail: nobody has held it yet, and there is one tester, who will not write bug reports but simply stop playing. Four faults (1, 2, 4, 5) would have sunk the game whatever content is added.

| # | Ruling and place | Proof | 21:50 |
|---|---|---|---|
| 1 | `35-oyuncu.js`: dodge charges and the wolf's pause refill in every state, not only while walking; a perfect dodge gives a charge back | [M] 76 of 85 presses in a fight did nothing | done |
| 2 | White window 340 ms plus 60 ms after the hit (Rahat 420, Zor 240), set only in `ayarla()` | [M] a player who presses when they SEE white (330 ± 50 ms) was hit by 81 %, perfect 1 %; in today's code hit by 26 %, perfect 62 % | done |
| 3 | Wind-ups +200 ms, leaders at least 0.95 s | Otherwise 160 ms of amber before white | done |
| 4 | `34-kamera.js`: look along the axis of the group, at most 55°/s. **Landscape too, with the same code and no 25° offset** | [M] portrait 8.0 → 1.5 full turns per minute; landscape still 5.3, with the axis 1.8, two nearest enemies on screen 95 → 94 % | landscape **open** |
| 5 | **Corrected:** spawn points of lake, bridge and mine as they now stand in 4.6; the first version was wrong. And `37-birim.js` `yk = uzk(b, O) < 40` → 120: units farther than 40 m ignore decks and stand on the river bed, so raids and allies never cross a bridge | [M] arrive at the stone within 14 s: lake 0 of 6 with the first version, with this one 6 of 6; bridge 2 of 6 → 6 of 6 | **open** |
| 6 | Trees: look 0.7 s ahead, push = missing width / time left, at most 6 m/s | [M] 15-25 trunk contacts per minute of gallop → 0.4-1.2 | done |
| 7 | V1, W1, W2 with the final numbers of `HIS.md` (4.3) | The first blow is the feel of the game | done |
| 8 | Finishers full length only with their camera, otherwise all times ×0.62 | [M] 24-36 % of a fight → 23-27 % | done |
| 9 | `z` 0.80-1.60, +0.08 after a region with health always over 50 %, −0.10 per fall | [M] last regions at 1.4: lowest health 72-89 %, no fall | done |
| 10 | World shadow 1024², 16-bit depth, R8, in 4 strips over 4 frames | 64 MB → 6 MB; [M] one redraw was about 45 % of a frame's work (software renderer), every 17.6 m | done |
| 11 | Moon `V(-0.30, 0.30, -0.905)`, `/ .1184`: 17.5° up, 13.6° wide | All moon frames and the tree's eye are computed for it | done |
| 12 | Road groups of the siege on the road: (34,302), (20,322); (18,−291), (6,−328) | [T] they stood on the cliff face | done |
| 13 | **New:** W3, slam ring, plunge and leap throw only S. F keeps its feet and is knocked down only while it reels (`P.savrul` for `rol === 'F'`) | [M] attacks that reach white against Ayaz 5 per minute, against Zifir 20; damage 20 against 100 per minute. With the rule 111: the wolf's side has a fight again | **open** |
| 14 | Card S3 has no code; S1, S4, U4 exist | Read in the code; 4.5 | **open** |
| 15 | At most 12 living enemies near the hero, one H at a time; `sinir.yakinDusman` is read by nobody. Raids `enCok` 5 → 3 | Read in the code | **open** |
| 16 | Visible word **Elçi** → **Öncü** (`43-arayuz.js`) | 1.1 | **open** |

## 1. Contradictions, one ruling each
### 1.1 Words and story
| Conflict | Ruling |
|---|---|
| **Elçi** (`SAVAS`) against "nothing religious" (`OZET`): it also means prophet, and every Turk knows *Elçiye zeval olmaz* | **Öncü**: *Akının başında bir Öncü var. Onu devir, gerisi dağılır.* · *Öncü taşın başında.* · *Öncü devrildi.* · tip *Öncüyü devir, akın dağılır.* Names in code stay |
| *KARAÇAM SENİN* / *Karaçam senin* / *Karaçam artık sürünün* | Two lines, sentence case: name in Amarante 46 px, below it *artık senin* 24 px. In one line "Değirmentepe senin" is 390 px wide, the safe width is 342 [M] |
| Hints are one line, two of them are 330 and 406 px wide | *Basılı tut, halkayı taşı, bırak.* · *Sonuna kadar it, kurt gibi koş.* Limit for every hint: 300 px at 20 px |
| Raid line plus button GİT do not fit | Strip 16 px: *Değirmentepe'ye düşman yürüyor*, a counting number, GİT |
| Tecrübe and seviye exist, no screen shows them | They stay invisible. The only sign of progress is the card |
| Film of 17 s against "flying within 25 s" | No film. The moving border is the first picture |
| Chests (`HIS`) | There are none |
| Göl Gecesi "never cut", the code has one line of speech | Not in version 1; later 12 s of picture (2.4) |

### 1.2 Places
| Conflict | Ruling |
|---|---|
| World 1024 m, 1 m grid / engine 1280 m, 1.25 m grid | Engine; the hero may go to 560 m from the centre |
| Posts: four versions, some on 9 m platforms, a 24 m tower, under the bridge | 4.6, all on the ground. **There is no path finding:** from every post and spawn point to the stone a strip 3 m wide stays free of walls, hedges, fences, houses |
| Perch, landmark and moon frame are three things in three places | One object does all three: 4.6 `tunek`. No second tower at Taşköprü, no Fener Ağacı, no plane tree in Sisliköy |
| Terrace, gate and bridge of Kızılkale lie in one line: Zifir would walk down the bridge instead of flying | Start (0,−361). The bridge head is closed by light during the opening, a row of lamps leads to a gap in the parapet at x −14…−8, z −351. Free air beside the bridge 7 m at the gate, 20 m halfway [T] |
| Bridge head (0,−255) / (31,−251) | (31,−251), also in `ev[1].yol` |
| Hollow tree behind the ring / north-west of it | (−15,327), trunk 22 m. Way to the cliff east of the trunk, under a root arch: 74 m [T] |
| First leap 30 m / ring at most 22 m / the stone stands in the landing place | Five Solgun and the lamp at **(−15,282)**, 22 m from the edge, 14 m before the stone |
| Piers at (−40,72) and (42,−54) | On the lines to the stone, 5 m wide, deck at y 6.0: (−26,96)→(−6,34) and (35,−61)→(12,−9). **Every deck ends flush with the ground**, a step over 0.7 m is a wall for enemies [M] |
| Lantern arch at (−5,−204) stands in the 9 m roadway | Two lantern pillars at x −12 and +5, a chain of lanterns between them |
| Giant pines 1.6 m thick (`GORSEL`), 4.5 m apart (`HIS`) | At least 6 m apart, none within 16 m of the stone or 3 m of a road |
| Slide hill 100 m at 20° on a 26 m hill; winches 18 m beside the castle gate | Impossible: the hill has 60 m at 17.5°, beside the gate is air [T]. Neither is needed |

### 1.3 Picture and engine
| Conflict | Ruling |
|---|---|
| Moonlight tinted 70 % by the war (`SAVAS`) / fixed land colours (`GORSEL`) | Land wins: sky 72 % by the land under the hero, 28 % by the war (as coded); the moon disc 100 % by the war |
| Signs "stay readable" / tall grass | They do not: amber on wolf grass 1.2 : 1, violet on vampire grass 1.2 : 1, and blades of 0.45 m hide about two thirds of a flat sign [E]. Dark plate `#12101A` 60 % under every sign, violet lighter `#CF9BFF`, drawn after the grass with 0.6 m depth bias, yard grass 12 cm. Then amber is 4.7 : 1 or better |
| Vampire land "nine parts red, one part other" / engine | [M] picture of 20:52: other hues 0 %, saturation 0.68, mean grey 78, darkest 5 % at 20 = a red filter. Targets: other hues 8 % or more (slate, bone, amber windows), saturation at most 0.50, mean 85, darkest 5 % at 32 |
| R11F target, baked light, `mediump` / engine | Engine: RGBA8 with glow in alpha, moving shadow map (bare and leafy trees need it), `highp`. But no `sin()` hash: integer hash or noise texture |
| Units 2.2 / 0.9 / 0.33 k triangles, hero 7 k / Zifir 18 k / 7.7 k / 3 k | Units as `TEKNIK`. In play the hero is drawn with the 7.7 k mesh, 18 k only on the choice screen and in long finishers (`enyakin`) |
| Data maps lossless; at most two music loops / five layers | Only heights lossless. Music counts by memory: 30 MB decoded, every layer mono |

### 1.4 Hands and fights
| Conflict | Ruling |
|---|---|
| Exploring pitch 14 / 6 / 11° | 11°, eases to 6° after 3 s without an enemy within 25 m |
| "Only Duraklat is touchable at the top" / the board; dead zone 8 % / 8 px | Two touch areas: Duraklat and board; 8 px |
| SALDIR fires on release / first pose within 2 frames | On press with an enemy within 14 m, in the air or sprinting; else on release if the thumb moved less than 14 px |
| Short tap = low hop / the wolf's jump starts on release | The hop is the vampire's only |
| Any hit stops a small enemy (code) / only an empty denge (`HIS`) | Code: hitting first is worth something |
| Off-screen enemies may not strike / archers on the tower, siege arrows | Allowed only for ground signs that are completely on the screen for 1.2 s |
| Softening after falls 45 % / 0.85 each; captain denge 300 / 240 | ×0.85 each, three times at most; 240 |

## 2. What to cut
### 2.1 Never cut, it carries the game
1. The second bodies: bats and gallop. 2. One button, lunge, white arc. 3. The region wave with springing plants, lamps, beam and moon. 4. The border under the finger on the choice screen. 5. Both sides playable to the end. 6. At least four allies fighting beside the hero: the wish was a war. 7. The duel with the other hero, and the own leader turning to stone in the eclipse. 8. Dark figures before glowing mist, one landmark in the moon per place. 9. Saving after every post.
The three documents name 18 things as "never cut". These nine are the list. The off-screen rule, the board and the fires are built and stay; the flower trail comes later.

### 2.2 Cut or simplify
| Thing | Ruling | Why it will not be missed |
|---|---|---|
| Film, light shafts, gusts, statues, greenhouse, valley picture on the board | Out | Nobody asks for what they never saw |
| Nine different finds (lantern run, crystal tune, sail ride, fountain …) | One hand for all: **BAK**, as coded. Only **OTUR** at the fire stays special | Two lines of story are the reward, not the puzzle |
| 18 captains with own tools | Two looks, 18 names, one tint each | A captain is seen for 25 s from 9 m away |
| Rope bridges, tree platforms, roof round trip, walkable walls | Scenery and a place to stand for the hero, never for enemies | Without path finding every second floor is a trap |
| Hedge maze, courtyard labyrinths | Straight rows beside the walking lines | From the camera it still reads as a garden |
| Lâl's roses, thread of the Kan Cadısı, blood-glass wings, second mane, road marks, companion signs | Out | Each is one more thing to read in 7 m of width |
| Helpless fight in the eclipse, 45 s | 25 s | Losing on purpose is no fun, the sacrifice is |
| 5 pieces with 9 layers, 5 stings, 56 sound files | 4 pieces: M1, M2/M3 as one piece in two tunings, M4. Leader = M4 plus one lead voice. 26 files | What is heard is the hit, the wave and the howl |
| Battle shouts, unit lines, place lines after the first visit | Out | Text over a fight is not read |

### 2.3 Version 1: the smallest that still feels full
Title "Dokun ve başla" → choice with the border → opening flight or gallop → first region in 2 minutes → nine regions, each with terrain, trees, **one landmark**, kit pieces, stone, three posts, two waves, captain, one of the five twists, gift, launcher → 8 units, 2 captains → powers, 24 cards → rival after regions 2 and 6 and in the siege → eclipse → siege → leader → short ending → *Öteki yüzünü gör*. Raids as coded. HUD, board, hints, pause, settings, sound, saving, portrait and landscape.
Length [S], average player: 35 min with 7 regions, 42 with 9; beginner 44-54. Add 10-15 % for looking around. Twice, because there are two sides.
**A place is finished when** its stone view with the moon is a picture, the bot takes it ten times without a stuck enemy, and it costs under 400 KB.

### 2.4 Then add, one at a time, each played before the next
1. One-thumb mode (holding SALDIR already does most of it) · 2. Flower trail in the footsteps · 3. Memories count, ending **BAĞIŞLA**, grave with **ÇİÇEK BIRAK** · 4. Göl Gecesi as 12 s: high over the lake nine regions lose their colour one after another, *Yüz yıl önce.* · 5. Cages with companions · 6. Ay Taşması · 7. Leader music M5 · 8. Runs · 9. Own marches · 10. Second campaign out of the grave, rival with the old powers · 11. Bitmeyen Gece. Never: Ay Geyiği (a whole model for one touch).
**Stop rule:** as long as one test in section 5 fails, nothing from this list is started.

## 3. The ten decisions that make it feel good on a phone
| # | Decision | Covered? | Right? | Ruling and number |
|---|---|---|---|---|
| 1 | The thumb is answered at once | `HIS` 1.8 | Yes | Pose in 2 frames, contact 98 / 143 ms, SALDIR on press near enemies |
| 2 | The game aims for the player | `HIS` 4.1 | Yes, built | Lunge 3.4 / 2.8 m. New: strike, lunge and finisher stop at a drop of more than 1.2 m, otherwise the hero falls off Taşköprü while hitting |
| 3 | One dodge that is learned in a minute | `HIS` 4.4 | **No** | 200 ms is shorter than a human reaction: 340 + 60 ms, wind-ups +200 ms, charges refill always |
| 4 | A calm view | `HIS` 2.3 | **No** | Group axis, dead zone 35°, 55°/s; hard lock and leader 25°, 70°/s; both orientations |
| 5 | Only what fits is on the screen | `HIS` 0.7, 4.9 | Half | 12 enemies, one H, 2-3 permits. In portrait waiting enemies stand within ±60° ahead or ±25° behind: at 3.4 m the corners behind the hero are off screen or under a button |
| 6 | Moving is a joy and never punished | `HIS` 3 | Yes | Free sprint, no fall damage, trees 0.7 s ahead. If the empty valley is not fun, stop and fix that |
| 7 | A hit is felt without vibration | `HIS` 4.10 | Yes | Hit-stop 45-120 ms, flash, shake, petals. Start the thump 25 ms before contact: the contact time is known at the press and phone sound lags |
| 8 | The night can be read | `GORSEL` 1, `HIS` 4.8 | Idea yes, signs no | Dark plate, lighter violet, short yard grass; vampire land less red (1.3) |
| 9 | Smooth and cool for 20 minutes | `TEKNIK` | Mostly | Script is no problem: 3.1 ms per frame at 6× throttle with 21 fighters [M]. Graphics memory is: about 330 MB with the small shadow maps, limit 320 [E]. Zifir's normal and extra map 512² (−8), music under 30 MB, grass density as now in 48 |
| 10 | Fun in the first minute, a good end after five | `HIS` 6, `SAVAS` 4 | Yes without the film | Control within 10 s of the choice. A region takes 3.0-3.5 min [S] and is saved after every post. After a fall in the first region the hero rises at the fight, never at home |

## 4. Final tables
### 4.1 Controls
Centre from the right / bottom edge of the screen and diameter in px, times u. Portrait `u = clamp(0.86, min(W/390, H/640), 1.15)`, landscape `clamp(0.80, H/330, 1.10)`. Touch area = circle + 8 px.
| Button | Portrait | Landscape | Shown |
|---|---|---|---|
| SALDIR | 70 / 90 / 84 | 96 / 80 / 80 | always; becomes ISIR, YERE SER, FIRLAT or a hand with its word |
| KAÇ | 150 / 64 / 60 | 178 / 50 / 58 | always |
| ZIPLA | 60 / 182 / 66 | 66 / 166 / 62 | always |
| DİKEN or YER SARS | 146 / 142 / 54 | 178 / 126 / 54 | after region 1 |
| FIRTINA or KÜKRE | 126 / 212 / 54 | 146 / 198 / 54 | after region 3 |
| KANLI AY or DOLUNAY | 56 / 266 / 62 | 66 / 246 / 60 | while full; ignores the first 250 ms |
| Duraklat | 32 / top 32 / 44 | 150 / top 32 / 44 | always |

- **Stick:** zone x 24 px…48 % W, y 44 % H…H−34 (landscape 42 % W, from 30 % H). Base Ø 112 under the finger, trails beyond 56 px. 0-8 px nothing, 8-30 walk, 30-47 run, 47 or more for 0.55 s with no enemy within 12 m = sprint. Slide onto the lock = keeps running.
- **View:** every other pixel, also a drag that begins on a button (over 14 px). 0.42 / 0.26 °/px, landscape 0.30 / 0.22, ×1.5 above 900 px/s.
- **Time:** presses wait 220 ms, KAÇ always wins, jump 120 ms after an edge and 150 ms before landing. KAÇ cuts everything except finisher and ultimate start.
- **Hold words** (DOKUN, UYANDIR, BAK, OTUR, KUŞATMAYI BAŞLAT, KALK): 1 s, no enemy within 10 m, and the press must begin after the word appeared. Otherwise the hammering thumb starts the next battle by itself.
- Cards and menus ignore the first 350 ms. Every top element starts at `max(12px, env(safe-area-inset-top))`.

### 4.2 Movement and camera
| | Zifir | Ayaz |
|---|---|---|
| Walk / run / sprint | 1.4 / 5.0 / 9.5 m/s | 1.5 / 6.4 / 12.5 m/s, sprint as great wolf |
| On own land | sprint ×1.12, wing 7.5 s, refills in 2.7 s | sprint ×1.12, heals twice as fast outside fights |
| Turning, run / sprint | 900 / 320 °/s | 720 / 200 °/s |
| Jump | 2.6 m; let go within 110 ms = hop | 3.2 m, starts when the thumb lifts (within 180 ms) |
| 2nd press | double jump, 4.3 m more | – |
| Hold in the air | glide 11 m/s, sinks 2.0, turns 110 °/s; opens by itself after 1.2 s of falling, 4 m or more above ground | – |
| 3rd press, 20 % wing | bats 17 m/s, +5 m/s while held, −0.5 when not, 160 °/s, 6 s, refills in 4 s on the ground, ceiling 90 m, cannot be hurt | – |
| KAÇ | 5 m in 160 ms; stick at rest: through the attacker (distance + 1.5 m); untouchable 200 ms; 2 charges, 1.8 s each | side leap 3.8 m in 280 ms, untouchable 280 ms, pause 0.55 s; in gallop: slide from 14 m/s |
| Hold ZIPLA | – | ring 8 → 22 m in 0.7 s, snaps to an enemy within 3.5 m, 0.86-1.30 s in the air, 20-45 damage in 3-5 m |
| Wall | – | runs up 7 m/s for 1.3 s; ZIPLA kicks off, 9 m/s |
| Falling faster than 18 m/s | ring 2.5 m, 12 damage | ring 4 m, 24 damage |
| Plunge (SALDIR in the air), 26 m/s | 28 damage in 2.6 m | 34 damage in 3.2 m |
| Water | walks on it | swims 5 m/s |

Both: gravity 24 up, 34 down, at most 32 m/s; walls of 0.6-1.35 m are vaulted; tree rule for sprint, gallop and bats; launcher on every own region 24 m from the stone: bat column 45 m at 14 m/s, moon path 90 m at 16 m/s.
Camera: `K.KIP` as built; in fights the group axis for both orientations: twice the angle to every living enemy within 9 m, weights 1 / (1 + 0.4 d), the target ×1.5, summed as vectors, half the result; never turn more than 90°, because an axis has no front. Dead zone 35°, at most 55°/s, damping 6/s.

### 4.3 Fighting
ms from the press; clip names as in `veri/k_*.json`.
| Blow | Clip | Contact / next / end | Reach, arc, most hit | Damage / denge | Stop, push, shake |
|---|---|---|---|---|---|
| V1 | `kilic1` 100-417 ×1.35 | 98 / 205 / 235 | 2.3 m, 110°, 3 | 12 / 9 | 45 ms, 0.4 m, 3 cm |
| V2 | `kilic2` 40-500 ×1.30 | 162 / 285 / 354 | 2.3 m, 110°, 3 | 12 / 9 | 45, 0.4, 3 |
| V3 | `kilic3` 330-1000 ×1.35 | 237 / 430 / 496 | 2.7 m, 75°, 3 | 18 / 14 | 60, 0.9, 5 |
| V4 | `atil` 40-420 ×1.0 | dash 178-361, cuts 435 / 700 / 700 | lane 4.2 × 1.4 m, 6 | 30 / 22 | 110, 1.6, 9 |
| VK sprint cut | `atil` 120-700 ×1.2 | 180 / 420 / 480 | lane 5 × 1.5 m, 5 | 26 / 20 | 70, 1.0, 6 |
| W1, W2 | `pence1`, `pence2` 90-458 ×1.0 | 143 / 300 / 368 | 2.5 m, 140°, 3 | 16 / 14 | 70, 0.9, 6 |
| W3 | `firlat` 100-900 ×1.0 | 301 / 720 / 780 | 2.8 m, 120°, 4; throws S, breaks guards | 32 / 30 | 120, 2.6, 14 |
| WP pounce | `dusvur` 1150-1600 | 330 / 520 / 600 | leap 7 m, circle 1.8 m, 5 | 30 / 30 | 110, 1.5, 11 |

- **Health** 190 / 230, per level +3.5 %, damage +3 %. Zifir heals by blood only: +4 per kill, bite, bats; outside 5 %/s up to 60 %. Ayaz: every hit brings back 12 % of the pale part (4 s); outside 6 %/s to 100 %.
- **Perfect dodge:** others at 0.25 speed for 650 ms; within 1 s the next SALDIR is a free bite, or Karşı Pençe (6 m, double). +8 Kan, +10 Öfke.
- **Denge 0:** reels 2.6 s, refills 12/s after 3 s without a hit. Isırık 25 % health, +14 Kan · Yudum 10 %, +6 · Yere Ser 8 %, +14 Öfke, 4 m ring 14 damage · Fırlat 4 %, +6, 20 damage to up to 3. H, captain, rival lose 35 % and rise; a leader loses 35 % of the phase.
- **Signs:** true shape on the ground, fill 0-100 %, white in the last 340 ms. Amber, single rim = can be broken: S by any hit, F and leaders when the denge is empty. Violet, double rim = get out; a perfect dodge works on both.

### 4.4 Units (contact times already include the +200 ms)
| Unit, id | Role, size | Can / denge | m/s | Attacks: sign, contact ms, damage, open ms |
|---|---|---|---|---|
| Orman Kurdu `kurt` | S 0.72 | 40 / 20 | 8.5 | Kapma arc 1.9 m 60°, 700, 9, 600 · Atlayış lane 5.5 × 1.2 m, 1100, 13, 900 |
| Pençeli `penceli` | F 1.10 | 150 / 64 | 5.8 | Çifte pençe arc 2.3 m 100°, 750 and +380, 12 + 12, 700 · Sıçrayan pençe lane 5 × 1.6 m, 950, 22, 900 |
| Mızrakçı `mizrakci` | R 1.0 | 70 / 24 | 4.6, stays 10-16 m | Mızrak line 18 m, 1150, 15, 800 · Dürtme lane 2.6 m, 800, 12, 700 |
| Kayasırt `kayasirt` | H 1.62 | 480 / 170 | 1.7 | Yer döven violet circle 4.2 m, 1300, 34, 1100 · Koçbaşı violet lane 12 × 2 m, from 1150, 28, 1300, reels against a tree or wall · Süpürme arc 2.8 m 160°, 950, 22, 900 |
| Solgun `solgun` | S 0.97 | 32 / 14 | 5.2 | Hançer arc 1.8 m 50°, 700, 12, 700 · Tırmık arc 3.0 m 60°, 800, 15, 800 |
| Kale Muhafızı `muhafiz` | F 1.05 | 170 / 80 | 3.8 | from the front 30 % damage, 45 % denge · Dürtüş lane 3.1 m, 850, 22, 800 · Savuruş arc 2.9 m 180°, 1050, 30, 900 |
| Kan Cadısı `cadi` | R 1.0 | 75 / 24 | 3.2, stays 8-14 m | 3 spheres 9 m/s, 1050, 7 each, 900; a blow pops them |
| Gulyabani `gulyabani` | H 1.70 | 520 / 190 | 1.6 | Balyoz violet circle 2.6 m, 1350, 46, 1200 · throws a Solgun, circle 2 m, 1250 + 600, 30, 1100, any hit stops it |
| Komutan `komutan_v`, `_k` | 1.28 / 1.36 | 900 × (0.75 + 0.03 s) / 240 | 4.4 / 5.6 | the F attacks and one leader move with +0.3 s: Kızıl Atılım, Diken or Av Sıçrayışı, Sarsıntı |
| Öncü | F ×1.15 | 400 / 120 | 4.2 | the F attacks; carries the light |

### 4.5 Powers and cards
| Power | Effect | Pause |
|---|---|---|
| DİKEN | after 0.22 s, 10 × 2.4 m, up to 5: 28 damage, 40 denge, S, F, R hang 0.9 s in the air | 8 s |
| FIRTINA | after 0.34 s, 4.5 m around the hero for 5 s: every 0.5 s 6 damage to up to 5, +1.5 health each | 15 s |
| KANLI AY, 100 Kan | 3.4 s, untouchable, 14 m, up to 12: 8 × 8, then 46 damage; +9 health per enemy | – |
| YER SARS | after 0.35 s, 9 m, 70°: 34 damage, 55 denge, breaks guards | 9 s |
| KÜKRE | after 0.30 s, 8 m: all but H stunned 1.2 s; 3 ghost wolves for 9 s, 8 damage each 1.1 s | 16 s |
| DOLUNAY, 100 Öfke | 10 s: damage ×1.6, speed ×1.25, 40 % less damage taken, every W3 sends a claw wave; ends with 40 damage in 6 m | – |

After the eclipse the ultimate costs 70. Cards: the 24 of `SAVAS.md` 5 with their numbers, one after each capture. Missing: **S3**, cheaper than planned: the shadow left behind bursts after 0.6 s, 24 damage in 3 m, no luring; text *Kaçtığın yerde gölgen kalır ve patlar.*

### 4.6 Regions
```js
// 30-veri.js. [T] flat within 5 m, dry, straight way to the stone; 6 and 10 also tried in the code [M]. arazi.py: flatten 7 m around each nobet point.
3:  { tas: [-250,-260], r: 16, nobet: [[-236,-214],[-296,-272],[-206,-284]], dogus: [[-243,-291],[-222,-244],[-275,-268]], tunek: [-265,-306, 9] },  // palace gable
4:  { tas: [260,-250],  r: 15, nobet: [[216,-236],[272,-288],[286,-220]],    dogus: [[268,-225],[273,-273],[231,-250]],    tunek: [253,-271,13] },  // dead plane tree
5:  { tas: [-330,0],    r: 15, nobet: [[-288,8],[-334,-46],[-350,40]],       dogus: [[-349,-22],[-307,13],[-356,19]],      tunek: [-341,-32,18] },  // stopped clock; its place file wins
6:  { tas: [0,16],      r: 16, nobet: [[-28,102],[38,-66],[-11,8]],          dogus: [[-11,50],[15,-17],[8,4]],             tunek: [-7,-4,24] },     // half tower; CORRECTED, two on the piers
7:  { tas: [330,-10],   r: 15, nobet: [[290,-10],[352,-10],[330,-46]],       dogus: [[352,-22],[352,4],[326,10]],          tunek: [321,-36,15] },   // lantern turret
8:  { tas: [-262,262],  r: 15, nobet: [[-232,228],[-286,300],[-282,228]],    dogus: [[-286,265],[-257,239],[-234,262]],    tunek: [-267,248,24] },  // mill, r 4.2
9:  { tas: [270,260],   r: 15, nobet: [[216,244],[286,202],[322,282]],       dogus: [[275,242],[288,266],[254,266]],       tunek: [228,256,10] },   // crane; its place file wins
10: { tas: [0,-190],    r: 14, nobet: [[0,-146],[0,-234],[-46,-236]],        dogus: [[0,-158],[0,-222]],                   tunek: [-5,-204,12] },   // lantern pillars; CORRECTED, on the deck
11: { tas: [-15,268],   r: 14, nobet: [[-54,240],[18,238],[-14,220]],        dogus: [[11,249],[-38,281],[-14,240]],        tunek: [-26,236,13] },   // hung pine
```
| No | Twist, `ozel` | Gift |
|---|---|---|
| 3 Gül Bahçesi | `kok`: every post hangs on a root of 90 health; guards heal 6 %/s until it is cut | healing in fights ×1.3 |
| 4 Eski Mezarlık | `kapak`: four slabs of 80 health, each lets one S out every 10 s | once per battle the hero rises on the spot |
| 5 Sisliköy | `sis`: enemies see 9 m instead of 18, their lanterns show at 45 m | tecrübe +10 %; outside fights healing ×2: *Köylüler kapılarını açtı. Savaşlar arasında daha çabuk iyileşirsin.* |
| 6 Gümüşgöl | `dusur`: whoever is knocked into the water is gone | touch a stone, step out of another, 2.5 s |
| 7 Kervansaray | `kapan`: the gate drops, the arch of the next wave glows 1.5 s earlier | +2 allies |
| 8 Değirmentepe | `davul`: enemies 25 % faster until the drummer falls, then all reel 1.5 s | powers, Kan and Öfke +20 % |
| 9 Eski Maden | `kristal`: nine crystals burst when hit, 60 damage and denge in 5 m, back after 45 s | damage +12 % |
| 10 Taşköprü | `dusur`: gaps in the parapet | raids come with 2 fewer |
| 11 Karaçam | `boru`: a post that sees the hero for 2.5 s blows: 5S1F after 8 s | first blow on an unaware enemy ×3 |

### 4.7 War rules
| s = regions held | Posts (against the pack) | Waves | Damage | Allies | Permits Zifir / Ayaz |
|---|---|---|---|---|---|
| 0 | none | 5S, 5S1F, 5S2F | 0.55 / 0.7 | 4 | 2 / 2, lesson 1 |
| 1 | 3S, 2S1F, 3S | 5S1F, 5S1F | 0.8 | 4 | 2 / 2 |
| 2 | 3S, 2S1F, 3S | 6S1F1R, 6S2F | 0.9 | 6 | 2 / 2 |
| 3 | 3S1F, 3S, 2S1R | 6S2F1R, 6S2F1R1H | 1.0 | 6 | 2 / 3 |
| 4 | 3S1F, 2S1F, 2S1R | 6S3F1R, 6S2F1R1H | 1.0 | 6 | 2 / 3 |
| 5 | 3S1F, 2S1F1R, 2S2F | 8S2F, 6S3F2R1H | 1.05 | 6 | 2 / 3 |
| 6 | 3S1F, 2S1F1R, 2S2F | 8S3F, 6S4F2R1H | 1.1 | 8 | 2 / 3 |
| 7 | 3S1F, 2S1F1R, 3S1H | 8S3F, 5S3F2R2H | 1.15 | 8 | 3 / 3 |
| 8 | 3S1F, 2S1F1R, 3S1H | 8S4F, 6S3F2R2H | 1.2 | 8 | 3 / 3 |

- Against the castle S 2, 3, 5, 6, 8 become 3, 4, 7, 8, 10. H needs two permits, R has its own one. 0.4-0.9 s between permits, contacts 450 ms apart, 0.9 s peace after a hit on the hero. Zor: one more.
- Course: 3 posts (return points after a fall) → DOKUN → waves, next at 3 left, together 75 % → captain at 60 %, the last 25 % → UYANDIR → wave 38 m/s to 120 m, then 95 m/s; 6.3 s, may be skipped after 2.5 s. Damage to the hero = unit × column × z × 0.85 per fall here × difficulty (0.7 / 1 / 1.3). Enemy health never grows.
- Order of offers: Zifir 10-4-7-6-3-5-11-8-9, Ayaz 11-8-5-6-9-7-10-3-4. Any order is allowed.
- Raid: from s = 3, first 75 s after the third capture, then 330 s apart, at most 3, never two at once. 60 s on the road, Öncü 30 s at the stone, afterwards the region is safe for good. Lost = hot for 10 min: 3S1F, one wave 6S2F.
- Story marks: rival after 2 and 6, eclipse after 5, gate at 7. Eight regions: one courtyard wave fewer. Nine: the leader starts at 90 %.

### 4.8 Leaders and rival
12000 health, denge 420, phases 100 / 65 / 30 %, 0.9 s between moves, +40 % health for the hero at a phase change, damage in % of full health. Average fight 2.5-2.9 min, beginner 3.3-4.4 with 0.4-1.2 falls [S].
| Move | Sign, warning s | Damage | Opening s |
|---|---|---|---|
| **Lâl Hatun** ucadim | amber arc 3.6 m 120°, 0.95, then +0.5, +0.8 | 7, 7, 12 | 1.4 |
| atilim | amber lane 14 × 1.6 m, 0.95 | 15 | 1.2; 2.5 against a column |
| diken | amber fan 70 / 90 / 110°, 1.05, 5 / 7 / 9 thorns 13 m/s | 6 each | 1.5 |
| sis | none, 0.6, 8 m away | – | 0.3 |
| ayna | amber lanes, 1.2, then every 1.1 s; the real one glows in the chest | 10 each | found: reels 4.5 |
| ay | violet beam 5 m wide, 1.9, 270° in 4.5 s; four columns save once each | 28 | reels 5.5 |
| **Karayel** pence | amber arc 4.2 m 140°, 0.95, then +0.55 | 9, 9 | 1.3 |
| sicrayis | violet circle 3.2 m follows, locks 0.35 before landing, 1.3 | 15 | 1.7 |
| sarsinti | violet circle 3.2 m, 1.1, then ring to 18 m at 12 m/s: ZIPLA or KAÇ | 12 | 1.6 |
| uluma | 3 hits in 1.6 stop it, else 4 Orman Kurdu | – | reels 3.0 |
| kosu | violet lane 28 × 2.4 m, 1.2, 18 m/s | 17 | 1.3; 4.5 against a stone |
| ruzgar | violet circle 5 m, 1.4, then 5 s of storm that lifts the wings | 8 | 2.0 |
| aydusu | violet circles 3.6 m, 1.4, then +0.7, +0.7 | 12, 12, 15 | reels 5.0 |

Lâl: 1) ucadim atilim ucadim diken sis · 2) atilim ayna ucadim diken sis atilim · 3) ay atilim ucadim diken sis ucadim. Karayel: 1) pence sicrayis pence sarsinti · 2) uluma kosu pence sarsinti kosu sicrayis · 3) ruzgar sicrayis pence aydusu pence kosu.
**Rival:** 2600 health, denge 420 (first two duels 1690 and 2080 health, denge 294, over at 30 %), allies stay out. **Ayaz:** double claw arc 2.7 m 140°, 750 and +380 ms, 16 + 16 · leap, violet circle 3 m, 1250, 30 · ground crack, violet cone 8 m 70°, 1200, 26. **Zifir:** two cuts arc 2.4 m 110°, 680 and +360, 14 + 14 · dash lane 7 × 1.6 m, 1000, 24 · thorns lane 11 × 2.4 m, 1150, 26.

## 5. The five biggest risks, each with an early test
| # | Risk | Test, and when | Passed when |
|---|---|---|---|
| 1 | **The phone gets hot, slow or kills the page.** Every number so far comes from a server without a graphics chip | Today, before the next place: the present state on the player's own phone with a small line for fps, ms and level; 10 minutes of gallop across the valley with 20 fighters | 55 fps or more in minute 10, no reload, no stutter while galloping. Otherwise resolution first, then grass, then shadows |
| 2 | **It works and does not feel good.** All tuning was done by bots that never tire and never miss | The same page: one hill, five Orman Kurdu, no text except the first hint. Three questions: did you dodge on white, did the view make you dizzy, did you run around without a reason | Three perfect dodges in a row within 5 minutes; no question what to press |
| 3 | **Places built by several hands, enemies without path finding.** One wall or one step of 0.7 m in the wrong place and a wave never ends | Before a place is accepted: the bot takes it ten times from each side | No enemy moved by the 12 s rule more than once per wave, none drowned or stuck, every capture under 4:30, slowest view 90 draw calls or fewer |
| 4 | **Forty systems, one tester.** A save, a siege or the second side breaks and is found after 40 minutes of play | From today with every build: two bot campaigns from the first touch to the ending, with a saved and reloaded game at every step of the story | Both end, zero errors, nothing lost by reloading |
| 5 | **Waiting in the dark.** [M] packed at 21:35 10.3 MB without 7 characters, places and sound: 16-17 MB expected [E] | Print the size with every packing; load at 10 Mbit/s with 4× throttle | At most 15 MB in all. First touch after 6 MB and 10 s, the rest while the border is dragged (two-stage loading exists since 21:36) |

If only one thing gets done tonight, it is test 1 together with test 2, on the phone the game is meant for.

## İnceleme sonrası değişenler (25 Aralık 2026)

Altı inceleme ve dört ikinci göz botlarla ve gerçek dokunuşla ölçtü. Yukarıdaki sayılarla çelişen yerde bu bölüm geçerlidir; sayılar `js/30-veri.js` içindedir.

- **Büyük düşmanların canı oyuncunun tarafına göredir** (`iri`): komutan vampire 1500 can 380 denge, kurda 2100 / 500; rakip 4400 / 640 ve 6400 / 900. Lâl Hatun 22000 / 1200, Karayel 14500 / 800. Bitiriş büyük düşmandan %25 götürür, liderde bedava ısırık %15. Kurt daha sık vurduğu için onun karşısındakiler daha dayanıklıdır.
- **Uyum (z)** 0,80 ile 1,80 arasında: canı hiç %75'in altına inmeyene +0,14, %50'nin altına inmeyene +0,08, her düşüşte -0,12.
- Lider vuruşları yüzde olarak kalır, z'nin 1,4 üstü onları büyütmez.
- **Öğretici ilk bölge kapalı başlar**, ilk dövüş dersi bitince ya da tek düşman kalınca açılır. KAÇ dersi öğrenilene kadar üç kez denenir.
- İlk üç bölgede sıra 4.7'deki gibidir; sonra en yakın komşu önerilir. Yön oku düşman yakında yokken her uzaklıkta görünür, bölge savaşında önce en yakın nöbeti, dalga sürerken geride kalan düşmanı gösterir.
- Bölge 150 metreden uzaklaşınca 3 saniyede bırakılır, düşen nöbetler `hatirlaSn` boyunca unutulmaz.
- Kuşatma adım adım kaydedilir, yürüyüp gidilince bırakılır, dönünce kaldığı adımdan sürer. İkinci düello altıncı taştan sonradır.
- Tutulma ayın ortasından büyür, hilal hiç çizilmez.
- Yoldaş düşmanı %10 canın altına indirmez, canını da geri çıkarmaz.

## Yan ekran (25 Aralık 2026)

Oyuncu denedi ve oyunun yan oynanması gerektiğini söyledi. Ana ekran artık yataydır; dik ekran Ayarlar'da seçenek olarak durur. Önceki bölümlerde "dikey ana ekran" diyen yerlerde bu bölüm geçerlidir.

- Telefonun ya da uygulamanın ekranı dikeyde kilitliyse sayfa dönmez. `KD.Ekran` (`js/03-ortak.js`) `#sahne`'yi çeyrek tur döndürür, oyunun kalanı kendini yatay bir ekranda bilir. Sayfa kendisi yatay geldiyse çevirmez.
- Yön: telefonun tepesi solda (saatin tersine çevrilmiş telefon). Ayarlar'da "Ters yan" ve "Dik".
- Yalnız telefonda (kısa kenar 600'den küçük ve dokunmatik) döner; tablet ve bilgisayar kendi yönünde kalır.
- Çevrilmiş sahnenin alt kenarı telefonun yan kenarıdır, oradan içeri kaydırmak telefonda "geri" demektir: düğmeler 12 px yukarıda durur.
- **Oyun ekranı yatayda:** sol üstte can ve öfke çubukları, altlarında haber sütunu (akın şeridi, söz, hatıra; en çok 372 px geniş). Üst ortada yalnız büyük düşmanın çubuğu. Sağ üst köşede Duraklat, solunda savaş ayı, onun solunda dokuz taş. Orta oyuna aittir: ad kartı 81-172 px, ipucu 137-169 px arasında, kahramanın başının (185 px) üstünde kalır. Şerit ile söz üst üste durabilir, ad kartı onlarla sırayla görünür, yarıda kesilen söz karttan sonra yeniden gelir.
- **Yatay düğmeler** (sağdan, alttan, çap; u ile çarpılır): SALDIR 96/80/80, KAÇ 178/50/58, ZIPLA 66/166/62, güç 1 180/124/54, güç 2 152/190/54, büyük güç 97/232/60, Duraklat köşeden 34/34/44. Köşeye uzaklıkları 24-48 mm, en dar aralık 13 px. 360 px'lik ekranda bile büyük güç üst sıraya değmez.
- **Başlık yatayda:** kale ile ulu ağaç iki kenarı çerçeveler, logo ikisinin arasında, ay üstünde açıkta. Seçilen kahraman ayın altına, ortaya gelir; adı ve düğmesi kendi yanındadır. Kayıtlı oyunun ekranı ikiye ayrılır: solda logo ve düğmeler, sağda kahraman ile ay.
- **Dokuz taş yatayda:** solda taşlar, sağda seçilen yerin sayfası ve *Yolu göster* düğmesi.
- **Dövüş okunur kalır:** mercekle kahramanın arasına giren gövdenin yalnız kahramanı örten yeri seyrelir, kenar çizgisi kalır (`js/28-kalabalik.js`; dövüş çekimlerinde kimin görüneceğini `K.odak` söyler). Vurmak üzere olan resmin dışında ya da bir düğmenin altındaysa kahramanın yanında ona bakan küçük ok belirir. Liderin evre değişimi 1,9 saniyelik kendi çekimidir; lider zaten vurulamaz, bu sürede kahraman da vurulamaz.
- **Sahneler yatayda ayın önünde kurulur:** kalede Ay Penceresi'nin halkası, ormanda Ulu Ağaç'ın gözü (`js/46-oyku.js`: `AK`, `ayB`, `ayYer`). Film başlarken oyuncular oraya konur, bitince eski yerlerine döner; dövüş aynı uzaklıktan sürer. Dik ekranın çekimleri eskisi gibidir.
- **Dövüş kamerası yatayda ağırdır:** 45 derecelik boşluk içinde hiç dönmez, en çok saniyede 50 derece döner, resmi düğmelerden öteye yüzde 6 kaydırır. Kahramanın sırtı duvardaysa aradaki duvar yakın sınırla kesilir (`js/34-kamera.js`).
- **90 Hz ekran:** telefon 90 kareyi tutamıyorsa titreyen 67 yerine düzgün 45'e geçilir (`js/48-kalite.js`, `yari`). 60 ve 120 Hz'de değişen bir şey yok.
- **Kayıt taş alınır alınmaz yazılır,** film bitmeden. Filmler her yere kısa dokununca geçer; `node atolye/iki_kayit.cjs index.html cikti kesinti` hepsini 154 yerinden keser.
