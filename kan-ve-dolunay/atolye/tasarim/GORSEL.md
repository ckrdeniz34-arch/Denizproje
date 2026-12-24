# GORSEL.md – how it looks, how it sounds, what it says

Rules, war and story events belong to `SAVAS.md`; hands, camera, fights, clips to `HIS.md`; budgets to `TEKNIK.md`. This file dresses them and uses their words.
**✓ = checked today**, not guessed: figures were built as rough models on the real skeleton and clips and rendered at phone scale on all three land colours; camera lines were computed on `dunya/arazi.npz` with the engine's own moon vector (`uAyDisk` −0.30, 0.30, −0.905 = 18.3° west of north, 17.5° up, 13.6° wide).

**Open these pictures first** (`tasarim/gorsel/`). They are painted mock-ups: copy composition, light values and colours, not their flat shapes.
| File | Shows |
|---|---|
| `secim-ekrani.png` | side choice in three finger positions |
| `oyun-kurt.png`, `oyun-vampir.png` | play at 390×680 with the agreed top bar, buttons and camera |
| `kadro.png` | all 15 figures at agreed sizes: large, at 11 m, and at exactly 20 m on three lands and as plain silhouettes, portrait and landscape (captains drawn about 10 % too big) |
| `pelerin-testi.png` | today's hero model: red cape against dark cape |

Reusable scripts in `/tmp/claude-0/s/783266936784/scratchpad/gorsel-arac/`: `govde.py` (joint table, body reshaping), `kadro.py` + `kadro2.py` (every figure below as code with exact measures), `taslar.py` (moon lines), `bogaz.py` (moon passes for the terrain, request 2), `resim.js` (2D scenes).

## 0. Decisions
### 0.1 Six picture rules
1. **Dark shapes stand in front of glowing mist.** Mist is brighter than the ground and the bodies in it. This makes night readable on a phone, looks rich, and costs one formula.
2. **Land changes its colour, never its shape.** One world, three dressings; the change itself is the show.
3. **Every place holds the moon once** (3.2): in a tree's eye, behind a mill hub, on a crane chain. That is the picture people will screenshot.
4. **Every figure = one dark mass + one light patch in its upper third** ✓. The colour of its side lives only in eyes, glass, runes, lining. Red armour on red land and grey wolves on grey land vanished in the test.
5. **The back is the face.** The player sees his hero from behind most of the time: mane, cape, hair, blade get the detail.
6. **Everything that charges fills from below with a wavy surface**: stone, war moon, buttons, loading picture. One sign for the whole game, and no crescent ever appears on the way.

### 0.2 Never draw, never write (Turkish player)
- The moon is a full disc, partly coloured with a wavy edge, **never a crescent**. No crescent on flags, roofs, domes, crowns, buttons. Never white on red (flag), never three (party), never red on white (Kızılay), never next to a wolf (party emblem).
- No wolf head on a banner, no hand with raised index and little finger. Domes end in a plain stone ball, graves are plain slabs, no readable writing.
- Words: the lists in `SAVAS.md` and `HIS.md`, also not *dava, türbe, mescit, kandil, şehit, gazi, kurban*. No ney solo, no solo voice singing long notes, no church organ: all three read as worship.

### 0.3 Requests to the other parts
| # | Request | Why ✓ |
|---|---|---|
| 1 | Exploring camera: after 3 s without an enemy within 25 m ease the pitch from 14° to 6° | On 680 px the moon reaches from −33 to 140 px at 14° (cut off, under the bars), from 75 to 224 px at 6°. The moon is the war gauge. |
| 2 | **Moon passes** in the mountain ring: seen from each camera point of 3.2, ground farther than 150 m stays below *camera height + 0.173 × distance* within ±8° of the moon direction, 6° soft edge. Ready and tested: `from bogaz import bogaz; H = bogaz(H, X, Z, SU)` at the end of `dunya/arazi.py` | Today the ridge hides the lower half of the moon (10.7-24.3°) from Gül Bahçesi, Eski Mezarlık, Sisliköy, Taşköprü. With the passes all eleven horizons fall from up to 19° to 9.8° or less; deepest cut 66 m, 6 % of the map, nothing changes within 380 m of the centre |
| 3 | Bridge of Kızılkale starts at (31,−251) instead of (0,−255), gate stays (0,−345) | Then it points exactly at the moon. In portrait the moon is otherwise outside the picture. |
| 4 | Crag of Kızılkale 56 m instead of 74 m | Climb 23° instead of 31°; the terrace is then 31 m above Taşköprü as `HIS.md` 9.3 wants; from the river bend the keep ends exactly in the middle of the moon |
| 5 | The hollow tree stands at (−15,327), north-north-west of the Aytaşı ring, its roots form gate and yard | Only there does the moon fall into its eye from the ring |
| 6 | Dead plane tree of Eski Mezarlık at (253,−271); tower of Kervansaray on the north wall at (321,−36), 15 m; mill at (−267,248) | Each then stands in the moon, seen from its stone |
| 7 | Hero's cape: dark `#2B2934` outside with the gold border, crimson `pelk` inside | Red cape against red land 1.4 : 1, dark cape 1.7 : 1, and the lining now flashes when he runs or glides |
| 8 | Moon at 100 % blood `#D3262F` instead of `#B3121F` | The darker one has L* 38 and turns brown-black outdoors |
| 9 | Fox tail bones keep only 25 % of the clip | `idle-alert` lifts the tail upright: the wolf looks like a cat |
| 10 | Both heroes seen from behind in the engine (`s1.png`, `s2.png`, 20:52): Ayaz's mane up to `#E6EFF6`, his fur less blue (`#42536A`); back edge of Zifir's collar 5 cm lower | Ayaz is one blue mass, mane and fur have the same lightness; the collar hides Zifir's white hair. Without the light patch both sink into their own land. |

## 1. Style, colour, light
### 1.1 Style
A **painted night**. Believable bodies and buildings, but hand-painted and a little too large in their parts: big folds, big stones, few small details, soft brush texture, clean bevels, no outlines, no photographic dirt. One giant moon from the north-north-west lights everything like a stage, and coloured mist glows from behind, as on a Karagöz screen: dark cut figures, coloured light shining through. Tension comes from light against dark, never from detail. Each land is nine parts its own colour family and one part the opposite, so it never looks like a colour filter: vampire land carries cold slate, bone and old gold; wolf land carries warm wood, leather and amber windows.

### 1.2 Palette (what the finished pixel should be; check with a colour picker on a screenshot)
| Role | Without owner (film, eclipse, valley rim) | Vampire | Wolf |
|---|---|---|---|
| Soil / path | `#4E4A5C` / `#726B7D` | `#5C2E3C` / `#85505A` | `#2F5152` / `#628483` |
| Grass root → tip | `#565D70` → `#7F879C` | `#832943` → `#DB5068` | `#2F6E68` → `#8CCFC0` |
| Leaf, tip | `#566273` | hedge `#4E2535`, trees bare | `#1F5A54`, `#6FB8A6` |
| Trunk / rock | `#3B3544` / `#6C6B7C` | `#352530` / `#6E5560` | `#4A3A30` / `#6E838A` |
| **Mist at 60-120 m** | `#8E93AE` | `#B9566A` | `#74A9C0` |
| Sky top / middle / horizon | `#1A2040` `#434A72` `#8A8EAB` | `#260F33` `#6A2244` `#D8665F` | `#10264A` `#2E5F86` `#93C6D8` |
| Flower | grey bud `#8E93AE` | blood rose `#FF3B57`, heart `#7A0F22` | gece çiçeği `#F4FBFF`, glow `#B9F4FF` |
| Lamp and fire, core | out, glass `#6A6470` | `#FF6A3D`, `#FFD08A` | cold fire `#7DF0FF`, `#E8FFFF` |
| Accent (eyes, glass, runes, HUD) | `#C9B37E` | `#FF3B57` | `#7DF0FF` |
| Water deep / shine | `#232B46` / `#9AA0BF` | wine `#3A1428` / `#E8787C` | `#12344A` / `#BFEAF5` |
| Air | dust `#A9A6B8` | petals `#FF3B57` `#B8152F`, ash `#3A2A33` | fireflies `#E6FF8F`, seeds `#DFF7FF` |

Lightness L* soil / grass root / tip / mist / horizon: 32/40/56/61/60 · 25/31/54/50/57 · 32/42/78/66/77. Red and green blind players still tell the lands apart: the mists differ by 16 L*, and vampire eyes are flat slits, wolf eyes round.

### 1.3 The moon
- Core at the five stops of `SAVAS.md`: `#E8F0FF`, `#F3E6CF`, `#F0B98A`, `#D85A3C`, **`#D3262F`**; ring of light around it: `#9FD8FF`, `#F6E9CC`, `#FFC98F`, `#FF8A55`, `#FF5A44`.
- New colour **enters from the side of the conquered region like ink in water** (noise threshold over the disc, 1.3 s), never as a fade. In eclipse the black (`#0B0B14`) grows from the middle outward until only a thin ring in the enemy's colour is left: never a disc sliding across, that would draw a crescent.
- First picture of each campaign: your home in your colour under the enemy's moon. The whole game is turning it.

### 1.4 How bright the night must be
| Test on a screenshot without HUD, 0-255 grey | Target | Mock-ups, vampire / wolf ✓ | Engine at 20:52 ✓ |
|---|---|---|---|
| Mean | 80-125 | 93 / 123 | **78** / 110 |
| Darkest 5 % | not below 32 | 37 / 57 | **20** / 31 |
| Median | 70 or more | 83 / 109 | 76 / 107 |
| Brightest 5 % | at most 240 | 175 / 240 | 136 / 204 |
- No surface darker than `#262626` (2 % light, `TEKNIK.md` 22). Black tree trunks are `#352530`, not black.
- Setting **Parlaklık: Gece · Normal · Güneşte**. Güneşte = exposure ×1.35, mist ×0.8, shadows lifted by 6 %, HUD plates 52 → 72 % dense.

### 1.5 Edge light and eyes
- Constant rim (view angle, power 2.5): vampires `#FF8FA0`, wolves `#BFF4FF`, strength 0.35; the player's hero 0.45. It works from every side and replaces outlines.
- Eyes: two glint quads per figure, never smaller than 2.5 px, gone beyond 60 m. In mist you see the eyes first: that is wanted.

### 1.6 What the owner changes (one value per point on the ground, `bolge()`)
| Thing | Vampire | Wolf |
|---|---|---|
| Trees | leaves pull back into the branch, crown bare and black, 5 % red buds | full crown ×1.15, tips glow faintly |
| Grass | −12 %, stiff, dark red | +35 %, soft, silver tips |
| Flowers | blood roses: ground, hedges, railings, graves | gece çiçeği: open, own light, 1 in 12 blades |
| Lamps, fire bowls | small still red-orange flame | tall leaping cold flame |
| Cloth on poles | dark pennon with **five-scallop bat-wing hem** | strips of pelt with bone beads |
| Carved stones | cracks fill with red | **three slashes** glow |
| Windows | amber `#FFC98A` in both: somebody still lives there | same |
| Air | crimson mist 3 m deep, petals, now and then ash | clear, silver mist only in hollows below 1.2 m, fireflies |
| Animals | bats (instanced), crows (bird rig ×0.3) | moths, one owl call |

## 2. Characters
### 2.1 Shared rules and pieces
- Signature line of each side, repeated from cape to button: vampires **five scallops** (∪∪∪∪∪, a bat-wing hem), wolves **three slashes** (///). Vampires are vertical, narrow, pointed; wolves are low, wide, ragged.
- **Body A** human (MakeHuman, KD skeleton): Zifir, Solgun, Kale Muhafızı, Gulyabani, Mızrakçı, vampire captains. **Body B** werewolf (table below): Ayaz, Pençeli, Kayasırt, wolf captains, Karayel. **Body C** four legs (fox rig): Orman Kurdu, great wolf. **Body D** MakeHuman woman above the waist, gown without legs: Kan Cadısı, Lâl Hatun.
- One wolf head for all (0.36 m nose to nape at size 1; sliders: ear 0.09-0.24 m, brow, muzzle). One claw set. One 256² fur atlas with 4 tufts, placed by script on shoulders, forearms, thighs, spine. Library weapons (CC0): `halberd`, `Shovel`, `Sickle`, `hammer_B`, `staff_B`, `bow_B`, `spear_A`, `dagger_A`.
- Units: one 2048×1024 atlas for all eight, tint per instance. LOD0 at most 2.2 k triangles, LOD1 0.9 k, LOD2 0.33 k; heroes and leaders 7 k.

**Body B, factors on the MakeHuman skeleton ✓** (`govde.py`; clips carry over because only directions are copied):
| | clavicle | upper arm | forearm | hand | thigh | shin | thickness chest / belly / upper arm / forearm / neck / thigh |
|---|---|---|---|---|---|---|---|
| Ayaz | 1.35 | 1.15 | 1.22 | 1.35 | 0.95 | 0.88 | 1.48 / 1.12 / 1.62 / 1.72 / 2.2 / 1.48 |
| Pençeli | 1.12 | 1.18 | 1.30 | 1.40 | 0.95 | 0.88 | 1.12 / 0.88 / 1.05 / 1.12 / 1.6 / 1.05 |
| Kayasırt | 1.55 | 1.20 | 1.25 | 1.35 | 0.80 | 0.76 | 1.62 / 1.30 / 1.75 / 1.95 / 2.2 / 1.45 |
| Karayel | 1.55 | 1.20 | 1.28 | 1.35 | 0.95 | 0.88 | 1.55 / 1.12 / 1.75 / 1.85 / 2.4 / 1.48 |

All four: neck joint 5 cm down and 9 cm forward, head 5 cm down and 7 cm forward, ankle 15 cm up and 10 cm back, toe joint 13 cm down and 6 cm forward of it = wolf hind legs that walk with human clips. Base `macro(muscle=1, weight=.5, height=.95, ideal=.6)`; Pençeli muscle .78, weight .22; Kayasırt weight .80.

| Figure | Upright → in stance | Heads | Three-word silhouette ✓ | Dark mass · light patch · glow |
|---|---|---|---|---|
| Zifir | 1.88 → 1.77 m | 8.0 | collar, cape, long blade | coat · hair and shoulder plates · blade, eyes, ruby |
| Ayaz | 2.34 → 1.85 m | 7.1 | shoulders, mane, long arms | slate fur · silver mane · two rune rings |
| Great wolf (Ayaz) | shoulder 1.3, long 3.5 m | – | big wolf, spiked mane | same fur · same mane · two leg rings |
| Solgun | 1.77 → 1.55 m | 6.5 | drooping hood, claws | rags · bone skin · eyes |
| Kale Muhafızı | 1.92, blade tip 2.6 m | 8.1 | spike helmet, halberd | iron · bone shoulder shield · slit of red glass |
| Kan Cadısı | 1.80, hovers 0.32 → 2.3 m | 7.9 | wide hat, bell, no feet | gown · pale veil · five red threads |
| Gulyabani | 3.10 → 2.7 m | 6.3 | bent giant, candles, beard | wine robe · beard and skin · ten flames |
| Orman Kurdu | shoulder 0.8, long 2.5 m | – | small wolf | saddle `#465362` · ruff `#DCE7EE` · eyes |
| Pençeli | 2.01 → 1.8 m | 7.1 | thin, tall ears, claws | charcoal · crest and claws · one ring per arm |
| Mızrakçı | 1.83, spear tips 2.15 m | 7.7 | wolf hood, fan of spears | leather · pelt · spear bands |
| Kayasırt | 2.97, stones 3.1 m | 6.7 | block with standing stones | moss-grey fur · stones · runes front and back |
| Captains | F body ×1.25: 2.4 / 2.5 m | – | long cape / pelt mantle | as their unit |
| Lâl Hatun | 2.17, crown 2.45, fan 2.8 m | 7.9 | bell under a star of thorns | black bodice · ivory gown · thorns, blade |
| Karayel | 3.38 → 3.3 m | 7.0 | black tower, mane to the hips | black fur · mane · shoulder stones |

### 2.2 Zifir (vampire hero)
Keep `karakter/vampir.py` as it is: face, swept-back white hair, high split collar, brocade vest, silver shoulder lames, gloves with silver claws, ruby brooch and buckle are right (collar: 0.3 no. 10). Add:
- Coat wool from `#1C1B22` up to `#2B2934`: the old value is darker than rule 1.4 allows and becomes a hole outdoors.
- Cape colours swapped (0.3 no. 7); hem cut into **five scallops, 20 cm deep**, instead of a straight edge. The red shows when he runs, turns, glides.
- **Blade of blood**: curved, 1.05 m, `#FF2E4D` with core `#FFD0D6`, 300 triangles; grows from the hilt in 150 ms, melts into drops. The hilt always hangs on his right hip.
- Glide: upper cape corners pinned to the hands (`HIS.md` 0.2), four thin finger ribs appear, hem scallops become wing points: a bat kite 3.4 m wide.
- Road marks: KAN eyes and claws leave 0.4 s red lines · SİS the lowest third of the cape is drawn as mist · GECE six bats circle at 1.5 m.
- **Kanlı Ay**: two wings of blood glass unfold behind the shoulder plates in 0.35 s, span 4.6 m, 4 ribs each, 420 triangles, 8 bones; hair and coat tails float upward; seams of the coat glow.
- Manner: straight back, no wasted movement, never looks at what he has beaten.

### 2.3 Ayaz (werewolf hero) and the great wolf
- Fur `#42536A` (slate, not blue), back `#2F3D50`, muzzle and belly `#9FB0BF`, hands and feet `#39434F`, claws bone `#DCD0B4` 13 cm. Mane `#E6EFF6`: 21 thick locks of 50 cm in 7 rows of 3 from crown to the middle of the back. Tail 85 cm with silver tip, 3-bone chain. 64 tufts of 16-28 cm break the outline.
- Face: calm wolf, ears 21 cm, **left ear notched**, light scar over the right brow, round cyan eyes.
- Clothing, inside out: knee-length torn trousers of dark leather `#3B322C`; belt 13 cm wide `#7A5236` with a full-moon disc 11 cm; two cloth flaps front and back; one diagonal strap; leather on both forearms, each with one glowing ring.
- **Great wolf**: Orman Kurdu mesh, body ×1.18 wider, head ×1.12; same fur, same notch, same two rings on the forelegs, same silver mane (45 locks, crown to mid-back). The player must think: that is still me.
- Road marks: PENÇE claws glow · AY silver edge on the fur · SÜRÜ ghost paw prints beside his own.
- **Dolunay**: ×1.22; in 1.0 s the fur turns `#DCE9F2` from the claws to the shoulders; a second, 1.25× longer see-through mane streams upward; three slashes open on the chest.
- Manner: weight forward, nose first, listens with turned ears, shakes himself after a fight.

### 2.4 The castle (vampire units)
- **Solgun**: hood with a tip that falls to the back, short poncho with ragged hem, bare thin legs, forearms ×1.18, fingers ×1.5, skin `#C6B8B0`, cloth `#34202C`, a crimson cord as belt, `dagger_A` in the right hand. Never stands upright. 3 tints. First seen by his eyes in the mist.
- **Kale Muhafızı**: tall pointed helmet of iron `#3A3140` with bone nose bar and chain neck guard; plates over a dark quilted coat; crimson tabard; on the left shoulder a **shield plate 54 × 73 cm in bone `#EADFCF`** with one slit of red glass. Halberd: library piece ×1.75, small scalloped pennon under the blade. When his guard breaks the shoulder plate cracks and hangs.
- **Kan Cadısı**: bell gown ending in seven points of mist; wide flat hat 76 cm with a pale veil to the elbows, open in front; face half in shadow; from the left hand hang five red threads with tiny weights, one stretches to her friend when she binds him. Death: hat falls last.
- **Gulyabani**, the giant of old Turkish tales: folded double as if the ceiling were still above him, white beard to the knees, wine robe `#5E1A2C` in rags, iron collar with a broken chain. On each shoulder **five candles** with running wax: they light him from above and go out one by one with his health. Holds the Solgun by the hood like a doll.

### 2.5 The pack (wolf units)
- **Orman Kurdu**: dark saddle, bright ruff and belly (the ruff makes him visible on every land), head ×1.12, tail held low (0.3 no. 9). 3 tints, one in eight has a white forepaw.
- **Pençeli**: all bones and tendons, ears 24 cm, a single narrow crest from brow to back, claws 24 cm that nearly touch the ground, one cyan ring painted on each upper arm. No clothes needed, no belt: young, wild.
- **Mızrakçı**: the only human face of the pack (not turned yet). Pelt with wolf head as hood, ears up, fangs over his brow; cape of fur `#8E979F` to the knees; bare arms `#B08B74`; four spears stand as a fan above his shoulders: fewer spears = thrown spears.
- **Kayasırt**: moss-grey `#59685F`, head sunk between the shoulders, forehead plate of stone (that is what charges at you), **four standing stones** grown out of the back, up to 90 cm, moss `#6FA36B` between them, runes on both faces so they read from behind. Reeling: stones rattle and drop splinters.

### 2.6 Captains, envoy, companions
Vampire captain = Kale Muhafızı body, open face, bone collar, crimson cape to the ankles; his tool is his weapon. Wolf captain = Pençeli body, mantle of white pelt, necklace of fangs, one trait. Same mesh, one extra piece each.
| Place | Vampire captain | Wolf captain |
|---|---|---|
| 10 | Köprücü Asaf: toll chain around the arm, axe | Taşkıran: stone plates on the knuckles |
| 11 | Avcıbaşı Nevres: `bow_B` on the back, horn, crow feathers | Dikkulak: ears 34 cm, one torn |
| 5 | Fenerci Şebnem: lantern on a pole, the only yellow light | Boğuk: iron collar with a bell without clapper |
| 6 | Kayıkçı Nigâr: oar 2.8 m, wet cape, net | Islakpençe: wet dark fur, reeds in the mane, drips |
| 7 | Kervanbaşı Rıza: `staff_B` with small bells, a carpet as cape | Yarma: broken wagon wheel on his back |
| 8 | Değirmenci Ferhunde: white with flour, millstone 70 cm on a chain | Homurtu: flour in the fur, sack as mantle |
| 9 | Ustabaşı Kadri: `hammer_B`, candle on the helmet | Kırıkdiş: broken fang, crystal grown into the shoulder |
| 3 | Bahçıvan Cavidan: `Sickle` ×1.9, sleeves full of roses | Dikenpost: brambles in the mantle |
| 4 | Mezarcı Sermet: `Shovel`, a slab as back shield | Topraktırnak: forearms caked with earth |

- **Elçi**: F body ×1.1; a shard of the stone (50 cm, enemy colour, thin light column 8 m high) floats above his open hand. Nobody else carries light that way.
- **Companions**, one sign each: Selvi white ribbon on the halberd · Kuzgun collar of raven feathers · Heybet lanterns instead of candles · Yaman rust-red scarf · Çevik one white leg · Kütük a small living tree between the stones.

### 2.7 Lâl Hatun
- *Lâl* means ruby and also mute: **her lips never move**. Her lines appear while she only looks at you. (No lip animation needed, and it is frightening.)
- Gown: ivory `#EADFCF`, waist 28 cm, hem 1.3 m wide on the ground, 8 chains × 3 bones; she glides because her feet are never seen. **The gown drinks blood from the hem upward** (`#C2182F`, noise edge): one third at the start, two thirds in phase 2, up to the breast in phase 3. Her health can be read from her dress.
- Above it: black bodice, collar of nine blades, wide ivory sleeves 60 cm deep, black hair to the waist, crown of five glass thorns, one **black rose** over the heart.
- Behind the shoulders stands a **fan of glass thorns**, 50 cm each: 5, 7, 9 by phase = the thorns of Diken Yelpazesi. During the warning they light up one after another, fly, grow back in 1.5 s.
- Needle sword of glass 1.15 m. `idle-sword` ×0.7. Mirror copies: same mesh, LOD1, no light in the chest.
- As your own leader: fan folded down like a veil, no sword, gown pure ivory. As a statue: grey marble with one red rose tint left at the heart.

### 2.8 Karayel
- Black `#262C38`, muzzle grey, mane of 32 locks up to 1 m to the hips. The mane **always blows from the north-west**, even when the grass stands still: he is the wind of that name.
- Six standing-stone splinters in the shoulders, 50 cm, with runes. They crack and fall: 6, 4, 2 by phase. Three slashes on the chest; in Uluma a glowing spot of 22 cm on the throat (the target).
- Old hunter's belt; on the left hip **a small lantern, out**. It burns only in the ending BAĞIŞLA. Nobody explains it before.
- Claws 23 cm, sparks from the ground before Çifte Pençe. As your own leader he moves at ×0.6 speed with half-closed eyes. As a statue: dark basalt, mane still moving a little.
- Memories show both as **pale people without faces**: she with a braid and a rose, he with horn and lit lantern; 900 triangles each, only rim light `#DCE6FF`, 60 % dither. **Ay Geyiği**: horse rig, `#EAF2FF`, antlers with 8 tips, each tip a light.

## 3. Places
### 3.1 Three kits build everything
**Stone** (14 pieces): wall 4×4×0.8 whole / broken / low, round tower ring r 3.4 × 6 m, cone roof r 4 × 8, battlement 4 m, arch 4×5, pointed window, stair 4×3×2, buttress, column 0.5×4, floor slab, two rubble piles. **Timber** (10): post, beam, deck 2×4, railing, ladder, scaffold bay 3×3×3.5, truss, door, shutter, rope bridge 10 m. **Village** (3 houses): stone ground floor, timber-framed upper floor with bay window (*cumba*) 0.9 m out, low hipped tile roof, eaves 0.8 m. Textures: the 16 layers of `yapi_doku.py`.

### 3.2 The moon frames ✓
Rule: camera = stone − b × moon direction, 3 m high, looking along the moon direction with 4° up. Every place's landmark stands on that line. Used at the end of the colour wave (6.3), for *Manzara*, for the title picture after a save.
| Place | Landmark at (x, z), height | What holds the moon | b, camera (x, z) |
|---|---|---|---|
| Kızılkale | stone ring (−8,−438), inner Ø 11, centre 16 m | round window *Ay Penceresi* above the throne | 18 m, (6,−398) |
| Uluorman | hollow tree (−15,327), 52 m | **the tree's eye**, 11 × 20 m, from 8 to 28 m | 0 m, (0,372) |
| Taşköprü | lantern arch (−5,−204), 12 m | rests on the arch between two lanterns | 13 m, (4,−177) |
| Karaçam | hung pine at (−26,236), crossing at 13 m | lies on a fallen trunk caught by two others | 0 m, (−15,268) |
| Sisliköy | clock tower (−341,−32), 18 m | stands right behind the stopped clock | 11 m, (−327,10) |
| Gümüşgöl | half tower (−7,−4), 24 m | sits in the broken crown, twice: sky and water | 57 m over the water, (18,70) |
| Kervansaray | lantern turret (321,−36), 15 m | is itself the lantern in the open turret | 10 m, (333,0) |
| Değirmentepe | mill hub (−267,248), 14 m | behind the hub, sails cut it | 22 m, (−255,283) |
| Eski Maden | end of crane chain over (266,249), 26 m above the stone | hangs on the chain like a load | 40 m, (283,298) |
| Gül Bahçesi | palace gable (−265,−306), 23 m | between two broken halves 7 m apart | 13 m, (−246,−248) |
| Eski Mezarlık | dead plane tree (253,−271), 13-14 m | caught in bare branches | 10 m, (263,−240) |

### 3.3 The nine stones
- **Taş**: 2.9 m high, 1.6 m thick, one model, 900 triangles. Cloudy crystal core, fills from below in the owner's colour. Low on one side a crack like a closed mouth: it opens 4 cm while the stone fills. Nobody comments on it.
- **Mühür**: three plates of black basalt around the stone, held by three chains of light. A fallen post = one plate bursts.
- Fire bowl of a post: iron basket on three legs, 1.2 m. Beam: 140 m, 1.2 m wide, two crossed quads, invisible nearer than 40 m so it never dazzles in the yard.

### 3.4 The eleven places
Far marks ✓ (computed with requests 2, 4, 5): Kızılkale is seen from every other place, the crown of the hollow tree and the turning mill from all but Taşköprü. So the player always knows where north, south and west are without a compass.
1. **Kızılkale**. Dark slate crag with vertical cracks; keep r 6.5, 44 m + cone 14 m; five towers 26-38 m, r 3.4-4.2; wall 9 m with battlements; about 60 lit windows. Bridge 99 × 6 m, five pointed arches, lamp every 12 m. Front terrace with broken parapet. Throne terrace: dark marble, inlaid thorn rosette, four columns 1.4 × 9 m, Ay Penceresi with shards of red glass in its rim. **Far mark**: the castle above the mist from everywhere. **Arrival**: from Taşköprü it hangs to the right of the moon like a ship; at the bridge head it fills the upper half and swallows the moon; inside, the moon comes back in the window.
2. **Uluorman**. Ulu Ağaç: trunk 22 m, crown 70 × 24 m, eye with silver rim; six root arches 3-6 m high make gate and yard; brook 3 m from the roots, small fall at (−15,300) beside the leap, big fall 28 m at the east edge (60…88,372) ✓ (the steep drop to the river is already in the terrain). Aytaşı: 8 standing stones 3.2-5.4 m, flat middle stone 3.4 × 1.6 × 0.6. **Far mark**: the crown, a hill above the wood. **Arrival**: root road beside the fall, dark gate of roots, then the ring: turn round and the moon is in the eye.
3. **Gül Bahçesi**. Pale limestone, green-black iron, cracked marble. Palace front only, 34 × 16 m, gable to 23 m, balcony 9 m, nothing behind it; greenhouse octagon Ø 16, 11 m, half its panes; dry fountain Ø 9 m with the stone; hedges 2.6 m; seven rose arches 3.4 m; four veiled statues 2.8 m. **Far mark**: the split gable. **Arrival**: through the seven arches in one straight line, fountain and gable at the end.
4. **Eski Mezarlık**. Grey slabs, rusty iron, black bark. Five terraces with 90 slabs in 3 shapes, 0.7-1.6 m, tilted up to 14°; iron fences 1.2 m; three crypts 6 × 5 × 7 m with plain domes; 14 cypresses 10-13 m; twelve crows. **Far mark**: the row of cypresses with one bare tree. **Arrival**: the terraces rise like seats of a theatre and mist flows down the steps.
5. **Sisliköy**. Limewash, dark timber, red-brown tiles. 12 houses from 3 models, eaves 6 m, ridges 8 m, lanes 5 m, gap between bay windows 3.2 m; **Duran Saat**: square clock tower 3.2 × 18 m, face Ø 2.2 m glowing in the owner's colour, stopped at five to four; well Ø 2.2 with winch roof 2.9 m; old plane tree 13 m. **Far mark**: the lit clock face. **Arrival**: roofs swim on the mist, the clock face hangs above them like a second moon, a narrow lane, then suddenly the square.
6. **Gümüşgöl**. Wet dark stone, silver-grey wood. Half tower r 5, 24 m, crown broken from 24 to 17 m, outside stair, mirror lantern Ø 1.8 m on top; two piers 4 m; five half-sunk boats; eight willows; reeds. **Far mark**: the mirror lantern and its line on the water. **Arrival**: trees end 20 m before the shore everywhere, so the whole lake with the moon path opens at once.
7. **Kervansaray**. Wall 64 × 52 × 8 m of yellow-grey stone with one lit gate 4.2 × 7.5 m in a stepped niche with plain geometric stars; 18 arches 4 × 5; lantern turret; four broken wagons; the only patterned cloth of the valley: carpets, awnings. Lantern ropes only along the walls. **Far mark**: the lantern turret, the one warm light in the east. **Arrival**: a long dead wall, one bright gate, through it the fire.
8. **Değirmentepe**. White plaster, grey wood, straw. Mill: r 4.2 → 3.2, 13 m, wooden cap to 17 m, hub 14 m, four sails 10 m, 5 turns a minute without wind; wheat terraces with dry walls 1.1 m; barn 12 × 7 × 6.5; war drum Ø 1.8; six scarecrows 2.2 m, one always faces you. **Far mark**: the turning sails. **Arrival**: from below only sail tips rise over the hill, one after another.
9. **Eski Maden**. Grey rock, raw timber, rope. Pit 90 m, 22 m deep, ledges; nine crystals 2.2-4.5 m and 30 small ones are the only light (garnet or ice); crane on the west rim, boom 39 m, chain; 12 scaffold bays; tunnel mouth 5 × 4.5 with rails and three carts. **Far mark**: the crane arm and the glow under the mist. **Arrival**: the road simply ends and the ground glows from below.
10. **Taşköprü**. Warm sandstone, moss below. 64 m, three arches, the middle one 22 m: its reflection closes it to a full circle, *the bridge has its own moon*; platform 28 × 28 with broken parapets; lantern arch at the north edge; south tower 12 m; cliffs and boulders. **Far mark**: two lanterns on the arch above the gorge. **Arrival**: from the south the arch frames the castle, from the glide you see the full circle in the water.
11. **Karaçam**. Bark, shingle, hemp rope. 40 giant pines 22-28 m, trunk 1.2-1.6 m, no branches below 9 m, so trunks stand like columns; platforms Ø 5 m with shingle roofs; rope bridges 1.6 m; hung pine; Fener Ağacı with 40 dead lanterns; two hunters' camps. **Far mark**: Fener Ağacı above the canopy. **Arrival**: from the cliff a red lamp in the mist 18 m below, from the lake a black wall with one path.

Along every road a small thing each 60-80 m: milestone, broken cart, lamp post, bench, dead fire, shed. No empty stretch longer than 8 s of running.

## 4. Plants, rocks, props: triangle budgets
| Thing | Size | LOD0 / LOD1 / far | Note |
|---|---|---|---|
| Giant pine; pine | 22-28; 12-18 m | 880/170/4; 700/150/4 | leaf cards shrink into the branch by owner |
| Plane tree, willow | 11-14; 8 m | 850/180/4; 700/150/4 | trunk and bare branches 420 always there, leaves 430 on top: both looks in one mesh |
| Cypress | 10-13 m | 240/80/4 | flame shape, cheapest tree, gardens and graves |
| Dead plane tree; Ulu Ağaç | 13; 52 m | 1 600/500; 9 000/2 500/300 | one each |
| Hedge 4 m; rose bush; gece çiçeği; ivy | 2.6; 0.9; 0.4 m | 120/24; 90/30; 60/20; 40 | flower heads = one shared bud mesh, open or closed |
| Reeds, fern, wheat | 1.8; 0.5; 1.1 m | 24; 48; grass system | wheat = taller blade with thick tip `#B7A878` |
| Rocks, 5 shapes; cliff slabs, 3 | 0.4-5; 8-14 m | 160-420/60; 600/150 | |
| Lamp post, fire bowl, pennon, lantern | 3.2; 1.2; 2; 0.4 m | 180; 160; 60; 96 | |
| Crate, barrel, jar, bench, fence 4 m, iron fence 3 m | | 44; 120; 96; 60; 72; 110 | first five can burst (`HIS.md` 7) |
| Cart, wagon, boat, well, grave slab | | 420; 900; 380; 420; 24-60 | |
| House, mill, clock tower, crane, lake tower, crypt | | 1 600-2 200; 2 400; 1 400; 1 300; 2 200; 600 | LOD1 = one fifth |
| Kızılkale complete; Kervansaray; palace front | | 26 000/7 000/1 200; 9 000/2 200/400; 5 000/1 200/250 | |

## 5. Effects
**One toolbox**: a 512² atlas of 16 pictures (soft puff, streak, claw arc, ring, petal, bat up, bat down, moth, spark, drop, rune, star glint, crack, splash, fur tuft, light shaft); one program with premultiplied alpha for glow and smoke; motion computed in the vertex shader from birth time, speed, gravity, curl: the CPU writes only births. Budget 450 / 260 / 120 particles, 1.2 / 0.8 / 0.4 screens (`TEKNIK.md` 20). If the budget is full: first drop weather, then dust, never hits.
| Effect | Look | Cheap way | Time, size, count |
|---|---|---|---|
| **Sis Adımı** | he thins out, red smoke is pulled along the path, he snaps back with the cape swinging behind him | dither on the hero, 10 puffs stretched ×3 along the line, 1 streak | 60 ms out, 60 in; smoke 0.5 s |
| **Bat swarm** | not a cloud but a ribbon of single bats with a dark core | 48 instances of an 8-triangle bat flapping in the shader, on a curling path behind the control point; 6 puffs | bats 35-60 cm |
| **Yarasa Fırtınası** | a turning ring, low bats fast, high ones slow | same bats, 70, polar path in the shader | r 4.5 m, 5 s |
| **Isırık** | cape closes; ribbon of blood in three strands from neck to hand, breaks into petals; victim loses colour | strip of 24 segments with moving noise, grey value on the victim | 0.9 s, no wound visible |
| **Blade** | thin red arc behind the tip; V4: silence, then white lines open on every body at once | 10-segment trail from two bone points; V4: 1 streak quad per victim | 0.18 s; 0.12 s |
| **Kan Dikenleri** | glass thorns shoot up from a red crack, stand, crumble | 9 instances of one 24-triangle thorn, scale in the shader | 320 ms, up to 1.7 m |
| **Kanlı Ay** | red light column from moon to hero, everyone rises, streams flow to him | 12 ribbons as in Isırık, 1 shaft, 40 petals on a spiral | 3.4 s |
| **Claw trails** | three parallel arcs, white core, cyan edge, a little torn | one quad with the claw picture, bent along the arc, additive | from 60 ms before contact, 0.20 s |
| **Yer Sarsan** | three cracks like claw marks race outward, slabs jump, dust | 1 decal with growing mask, 12 stones on ballistic paths | 9 m in 350 ms, decal fades in 6 s |
| **Kükreyiş, howls** | air bends: a pale dome runs out, grass lies down in a ring, leaves fly | half sphere with rim shader, one strong entry in the grass pusher | 0 → 8 m in 0.45 s |
| **Dolunay** | white flash from below, fur turns, second mane streams | tint value, additive mane, 1 ring | 1.0 s |
| **Change to great wolf** | dive, burst of fur and silver mist, a wolf runs out of it | 14 tufts, 1 ring, 6 puffs over the 70 ms of dither | 180 ms |
| **Hits** | against vampires dark red petals and ash, against wolves silver sparks and white petals; light: 6, heavy: 14 plus star glint, last enemy: 30 | same emitters, only the picture index differs | 0.5 s |
| **Fallen enemies** | vampires crumble from the edge into petals, wolves into moths; during a stone fight all of it streams into the stone as a ribbon | dissolve by noise, 12 particles with a target point | 0.9 s, ribbon 0.6 s |
| **Danger signs** | amber arc, violet circle, white rim (`HIS.md` 4.8) | one ground quad with polar shader, 8 cm above the slope | – |
| **Seal, chains, stone** | chain links of light; when it snaps it whips back; plate bursts; core rises | 40 quads per chain, 10 stones, fill height as one value | 0.7 s |
| **Region wave** | a rolling curtain 2.5 m high: rose petals with dark mist, or rising moths with light; behind it every plant springs up, lamps catch one after another, 80 ms apart | the front value of `bolge()` for the ground line, 96 instanced quads on the ring inside the view, lamps by distance | 38 m/s |
| **Moon** | ink enters the disc (1.3) | noise threshold in the sky shader | 1.3 s + settling |
| **Eclipse** | black grows from the middle of the moon to its rim, stars grow, all beams go out with a sound each | radius of the black, star brightness ×2 | 6 s |
| **Footsteps** | your land: a flower opens a little, grass lights up around the paw for 0.4 s; enemy land: your own flowers for 6 s; water: ring and drops | trail texture (`HIS.md` 7), 1 ring quad on water | – |
| **Weather** | vampire: petals, every 40 s one gust; wolf: fireflies that avoid the hero by 1 m; raid: heat lightning behind the mountains in the attacker's colour, no thunder | particles wrapped around the camera; sky flash | 40 / 24 / 12 |
| **Light shafts** | three pale shafts at each moon frame | fixed cards, fade nearer than 6 m | static |
| **Turned to stone** | colour runs out from the feet up, dust falls from the shoulders | height mask to stone colour | 3 s |
| **Low health** | colours −35 %, the hero's own rim pulses with the heart | grade in the composite | under 30 % |

## 6. Sequences
### 6.1 From page to first step
**Loading**: night, a dark moon that fills from below with silver up to the middle and with red above it (one CSS transform), logo below, one tip (9.8), then **Dokun ve başla**.
**Film, 17 s**, any touch from 1.0 s on skips to the choice; never shown again after the first time. No voices, music M1.
| Shot | s | Picture | Text |
|---|---|---|---|
| 1 | 0.0-5.0 | River bend (107,−77), 4 m above water, V 30° closing to 26°: honey moon `#F0B98A` as wide as three quarters of the picture, the towers of Kızılkale in front of it ✓, river as a mirror below | 1.2 s: *Bir gece başladı ve hiç bitmedi.* |
| 2 | 5.0-11.0 | From 70 m above (−40,150) flight over the colourless valley; from 5.8 s nine white beams strike up one after another, 0.35 s apart, each with a low note | 6.4 s: *Vadide dokuz taş uyandı. Hepsi acıkmıştı.* |
| 3 | 11.0-17.0 | South shore (31,102), 1.2 m high, tower and moon in the middle ✓. Red land runs in from the left, silver from the right; 6 against 6 through the shallow water (`zombie-run`, `polearm-run`, fox `run`); at 15.2 s, a hand's breadth before they meet, everything stops | 12.2 s: *Vampirler kan verdi. Kurtlar ay ışığı.* |

**Choice without a cut**: the frozen fighters dissolve into petals and moths, the two colours stay, meeting in one glowing line in the middle. Zifir stands left, Ayaz right, the moon is half and half.
### 6.2 Side choice: *Hangi gece senin?*
- **The border follows the finger.** Drag it: land, trees, tower lamp, moon and *music* change under your thumb; it is the region wave itself with its line at the finger. Untouched for 3 s, the line sways 6 % by itself.
- Stage = South shore (31,102), camera 2 m high along the moon direction; castle left and hollow tree right as two picture cards 120 m out, only here.
- Over 62 % on one side: that hero takes one step forward, the other becomes a black figure with burning eyes. Under the name: *Vampir / Uçar, süzülür, kan içer. / Ustalık ister.* and *Kurt adam / Koşar, sıçrar, durmadan vurur. / Başlaması kolay.* Tapping a hero moves the line there by itself (0.6 s).
- Button **Zifir ol** / **Ayaz ol**. The wave runs over the whole picture in 0.9 s, the moon turns to the enemy's colour in the last 0.3 s, cut to `HIS.md` 6, 0:00.
- With a saved game the title shows **Devam et** over the moon frame of the last place won, small below: **Yeni gece**.
### 6.3 A region changes hands (adds only the picture to `SAVAS.md` 2)
0.0-0.5 silence, only hands and stone lit · 0.5-3.7 high camera, the wave runs away from us toward the moon · **3.7-5.0 the camera sinks from 14 m to 3 m into the moon frame of the place, so the landmark rises into the moon** · 5.0 the ink enters · 5.2 name in Amarante 46 px, gift line below · 6.3 back. Won back a second time: 4.5 s, camera stays high. Lost: no scene; the beam flickers three times, a far wave, one deep bell, the lost bead turns.
### 6.4 Falling, victory, endings
- **Falling** 2.5 s: Zifir breaks into twelve bats that fly low over the ground to the fire and form him again; Ayaz becomes a stream of light that runs along the ground like a wolf. The picture never goes black.
- **Leader beaten**: 3 s of stone. The last wave (11 s): camera rises from the arena to 120 m and turns once around the valley so that every region flips in sight, ends on the moon frame of that home; the moon fills to the edge. *Vadi senin.* Then a quiet still: hero sitting on the highest point, back to us, allies behind him, 6 s, title of the two roads below.
- **Score card**, plain: title, time, *dokuz taş*, memories, deaths as *kaç kez dağıldın / düştün*. One button: *Öteki yüzünü gör*.
- **BAĞIŞLA**: red and silver flow into each other from both sides, the line from the choice screen appears over the valley, stops in the middle and goes out. Both lanterns burn.
- **Göl Gecesi**: warm grading, corners slightly bright instead of dark, no HUD except the needed buttons: a memory, not the present.

## 7. On the screen
### 7.1 Type ✓ (all Turkish letters checked in the font files, SIL Open Font Licence, tested on both lands)
| Font | For | Rules |
|---|---|---|
| **Grenze Gotisch** 600 | the logo only | its blackletter U and A are hard to read, so never for names; subset 2 KB |
| **Amarante** 400 | names, big moments, buttons of the story | from 20 px, sentence case (*Karaçam senin*, not capitals), never for numbers: digits have different widths; 16 KB |
| **Ysabeau Office** 600, 800 | everything else, numbers | from 13 px, digits all equally wide; 8 KB each |
- `*{font-variant-ligatures:none}` and `<html lang="tr">` are a must: with ligatures "Zifir" loses the dot of its first *i* and becomes another letter. All fonts as base64 in the CSS, together 34 KB.
- Shadow under every text on the picture: `0 1px 5px rgba(6,6,14,.95), 0 0 1px rgba(6,6,14,1)`. No frames, no parchment, no fake gold.
### 7.2 Colours and parts
Ink `#F3ECDD` · night glass `rgba(11,12,24,.52)` · hairline `rgba(243,236,221,.30)` · red `#FF5A72` on glass 6 : 1 · cyan `#7DF0FF` 14 : 1 · amber `#FFC94A` · violet `#B56BFF` · gold `#C9B37E`. Buttons round, bars slanted 4 px, cards with one scalloped (vampire) or slashed (wolf) edge. No `backdrop-filter`.
| Part | Look |
|---|---|
| Health, resource | **ivory** `#FFFDF6 → #D9CDB4`, 150×10, turns amber under 50 %, red under 25 %: red and cyan stay the colours of the sides; Kan `#FF3B57` or Öfke `#7DF0FF` 110×6 |
| War moon | Ø 34 px between bars and board (x 220 of 390); red rises from below, height = `v / 9`; red count left, silver count right |
| Board, 54×54 | nine small moons Ø 12 on hairlines; ring amber = you; raid: the bead blinks twice a second |
| Button | night glass, 1.5 px hairline, ivory line icon; SALDIR with border and soft glow in the side's colour |
| Cool-down | the button fills from below, surface line in the side's colour, dark above it (one `transform`) |
| Name card | Amarante 46 px, line below 16 px, no plate, 2.5 s, at 34-42 % of the height |
| Hint | 20 px, ivory, the word of the button in its colour |
| Strip (raid, marches) | full width × 44 px under the top bar, night glass, 4 px stripe in the attacker's colour, button **GİT** right |
| Target | bar 48×5 with white denge line; captain and leader: 220 px bar at the top with name in Amarante 22 px |
### 7.3 The large board (the only map)
A tap opens it over the dimmed, slowed game: valley from above (one 512² picture baked from height and region maps, tinted live), nine moons Ø 44 px at the grid places, home signs above and below, names in Amarante 17 px, below each name the icon of its gift. A raid sends small torches along the link. Tap a moon = its line lights up and bats or a howl lead there. Tap outside = back.
### 7.4 Reward cards
Portrait: three stacked, 342×128; landscape side by side 220×240. Left a full moon Ø 72 in the road's colour with the icon, right name (Amarante 24), text 15 px, four dots for the steps; the fourth card has a moving moon-ink edge. Roads: KAN `#D3262F`, SİS `#B7A6C4`, GECE `#6E6AA8`; PENÇE `#E9D9B0`, AY `#E6F3FF`, SÜRÜ `#7DF0FF`. Chosen card rises, the others sink into mist.
### 7.5 Icons (24×24 grid, 1.9 px line, round ends, one filled spot, about 10 KB together)
- **Hands (16)**: kılıç (curved blade) · pençe (three slashes) · ısır (two fangs) · yere ser (fist on crack) · fırlat (body on an arc) · el (open hand) · kaç/sis (three waves) · kaç/kurt (bent leap arrow) · zıpla (arrow from the ground) · kanat ring · diken (three thorns) · fırtına (spiral of bats) · yer sars (broken line) · kükre (open jaw, two rings) · kanlı ay (disc with drop) · dolunay (disc with rays).
- **System (11)**: duraklat, devam, ses, müzik, parlaklık (half sun), kamera, tek el, solak, zorluk, kilit, geç.
- **Gifts (9)**: 3 leaf with two drops · 4 rising hand · 5 well · 6 two drops joined by a line · 7 two walkers · 8 mill sails · 9 crystal · 10 bridge arch · 11 half-hidden eye.
- **Cards (24)**: K drop with crack, two fangs with ring, broken heart, sickle of blood · S footprint in waves, hourglass with bat, two shadows, body of waves · G two bats, wide wing, two halberds, bats from above · P claw with drops, broken bone, nose with lines, split ground · A pelt, howl with leaf, stone with ray, moon as skin · U three wolf ears, shoulder to shoulder, claw on target, running pack.

## 8. Sound
### 8.1 Music: one theme in two lights
- All pieces share **D** and one grid: 72 BPM, because one gallop stride is 417 ms = one eighth note (`HIS.md` 7). So hooves, drums and waves always fall together, and any piece can fade into any other on the next bar (3.33 s).
- **The theme has five notes.** Vampire: D A B♭ A F♯ (scale D E♭ F♯ G A B♭ C). Wolf: D A B A F (scale D E F G A B C). Same line, two notes bent: the same moon in two colours.
- Rendered offline by script (plucked-string model for kanun and bağlama, bowed noise for cello and kemençe, breath noise for kaval, tuned drums). MP3, 32 kHz, narrow stereo; write exact loop points into the JSON because MP3 adds silence at both ends. Phone speakers play nothing below 200 Hz: every drum gets a second layer at 200-450 Hz.
| Piece | Length | Instruments and course | Mood |
|---|---|---|---|
| **M1 Tek Ay** (title, film, choice, endings) | 12 bars, 40 s, two layers | glass tones and cello / kaval and frame drum; **the finger on the choice screen mixes the two layers** | wide, waiting |
| **M2 Kızıl Sis** (Zifir roaming) | 16 bars, 53 s | kanun arpeggio, cello drone, glass, soft low choir "u" without melody | elegant, cold, curious |
| **M3 Gümüş Yol** (Ayaz roaming) | 16 bars, 53 s | bağlama picking, kaval, frame drum, one drone like breath | open, warm, running |
| **M4 Baskın** (fight layer over M2 or M3) | 8 bars, 27 s, mono | davul and darbuka in 3+3+2, low strings in eighths; Kan or Öfke full adds a second drum | drive without noise |
| **M5 Son Taş** (rival, leaders) | 16 bars, 53 s | M4 drums, kemençe or cello carries the theme; phase 3 without drums for 4 bars, then all; below 12 % only the heartbeat | fate |
- On enemy land the melody of M2/M3 is silent, only its bed plays; on your own land the melody comes back. **Winning land wins the tune.**
- Stings: taş uyandı (4 s, theme complete, once), bölge düştü (2.5 s, last note missing), akın (horn or howl, 2 s), kart (1 s), son dalga (11 s, rises through both scales).
- At most two loops decoded at a time (`TEKNIK.md` 2); all music together about 2.4 MB.
### 8.2 Effects (34 entries, 42 sounds, 56 files with variants, 55 s in all = 7 MB decoded; mono MP3; "×3" = three variants, pitch ±4 % at random)
| Name | Sound | s |
|---|---|---|
| `tink` | thin glass, 2.4 kHz, the white moment | 0.18 |
| `tam_zamani` | the same glass backwards, then the world muffled | 0.6 |
| `pelerin_ac` | heavy cloth snaps, low *fumf* | 0.5 |
| `sis_adimi` ×3 | breath drawn in, cut off | 0.3 |
| `kurda_don` / `insana_don` | roll, bones like wet wood, growl / the same upward | 0.4 |
| `inis_hafif` / `inis_agir` | boots or paws / thud, stones, second hit at 300 Hz | 0.2 / 0.6 |
| `kilic` ×3 | glass blade ringing, rising over the string | 0.25 |
| `v4_kesik` | silence, then paper tearing five times very fast | 0.3 |
| `pence` ×3 | cloth and air, rough | 0.22 |
| `vurus` ×3 / `vurus_agir` | dry body hit / with bone and earth | 0.15 / 0.35 |
| `isirik` | two heartbeats, one long breath, petals; nothing wet | 1.1 |
| `diken` | glass shards racing past | 0.6 |
| `yarasalar` (loop) | 12 wings, few squeaks, left to right | 1.2 |
| `kanli_ay` | one bowed glass that keeps rising, falls | 3.4 |
| `yer_catlak` | slab breaks, gravel runs | 0.9 |
| `kukre` | chest roar, three layers, small room echo | 0.9 |
| `uluma` ×3 | A3 to D4, slides like a real wolf, always in tune with the music | 2.4 |
| `dolunay` | drum, then a choir of far wolves on D | 1.6 |
| `sersem` | small bell that wobbles | 0.5 |
| `mizrak`, `kan_kuresi` | whistle passing / wet marble | 0.4 |
| `nobet_dustu` | chain snaps, whips, stone plate bursts | 0.9 |
| `tas` (loop) | hum on D, one step of the theme higher per 25 % | 3.3 |
| `can_tasa` | one soft note per beaten enemy, up the scale | 0.3 |
| `uyandir` | everything sucked out of the air, one beat, hit | 2.8 |
| `dalga` | surf made of petals or wings, from front to back | 3.2 |
| `lamba` ×3 | flame catches, tuned to the theme | 0.25 |
| `boru` / `uluma_uzak` | vampire raid: low ox horn / wolf raid: far howls, both from the true direction | 1.8 |
| `petal_ol` / `guve_ol` | enemy becomes petals: dry leaves / moths: tiny bells | 0.8 |
| `dusus` | hero falls: wings scatter or one deep drum, swept into wind | 1.2 |
| `ruzgar`, `dortnal` (loops) | wind rising with speed / two strides exactly on the grid | 4.0 / 0.83 |
| `su` ×3 | step, dive, drops | 0.4 |
| `cagil` | crates, jars, fences burst | 0.5 |
| `tutulma` | nine lights go out, nine notes down | 6.0 |
| `dokun`, `kart` | wooden tick / page of mist opening | 0.06 / 0.5 |
### 8.3 Ambience
Three beds, 20 s loops: vampire land (wind in bare branches, far door, now and then wings), wolf land (crickets, needles, one owl every 15 s), eclipse (nothing but a heartbeat at 50 BPM). Near sounds within 25 m: river and falls, mill creaking in the grid, shutters of Sisliköy, hum of Eski Maden, camp fire, lake lapping. Crossfade between beds with the same owner value as the picture, 2 s.

## 9. Texts
Texts already in `SAVAS.md` and `HIS.md` stay as they are. Below is everything else. Names, endings and capitals only through the data (`ek`, `toLocaleUpperCase("tr")`).
### 9.1 Voices
- To the player always *sen*, present tense, short, concrete words; no exclamation mark except in shouts; nothing explained in brackets. Humour is dry and never a joke about the game.
- **Lâl Hatun**: polite, cold, complete sentences, never repeats herself. **Karayel**: nouns first, smells, weather, body. **Zifir**: dry, a little bored. **Ayaz**: warm, stubborn. **Hints** (`HIS.md` 6): neutral, at most nine words.
- Names: *Zifir* pitch darkness · *Ayaz* clear frost under the moon · *Lâl* ruby, and mute · *Karayel* the north-west wind, from where the moon stands.
### 9.2 Title, choice, film
*Dokun ve başla* · *Hangi gece senin?* · *Parmağını kaydır, gecenin rengini gör.* · **Zifir ol** · **Ayaz ol** · **Devam et** · **Yeni gece** · *Yeni gece başlarsa bu vadi silinir.* **Başlat** / **Vazgeç**
Film: *Bir gece başladı ve hiç bitmedi.* / *Vadide dokuz taş uyandı. Hepsi acıkmıştı.* / *Vampirler kan verdi. Kurtlar ay ışığı.*
### 9.3 Place lines (first visit: line in `SAVAS.md`; later the line of the present owner)
| Place | Yours as Zifir | Yours as Ayaz |
|---|---|---|
| Taşköprü | Köprü senin. Nehir sustu. | Köprü senin. Suyun sesi geri geldi. |
| Karaçam | İğneler döküldü. Orman artık fısıldamıyor. | Orman seni kokundan tanıdı. |
| Sisliköy | Pencereler yandı. Perdeler hâlâ kapalı. | Bacalar tütüyor. Bir kapı aralık. |
| Gümüşgöl | Göl şarap rengi. Bu kez düşen sen değilsin. | Göl yeniden gümüş. Bu kez düşen sen değilsin. |
| Kervansaray | Ateş senin için yanıyor. Yolcular başını eğdi. | Ateş senin için yanıyor. Sürü çevresine kıvrıldı. |
| Değirmentepe | Değirmen dönüyor. Rüzgâr sensin. | Başaklar gümüş. Rüzgâr senden yana. |
| Eski Maden | Damarlar kızardı. Taş bile kan veriyor. | Kristaller uyandı. Karanlık çekildi. |
| Gül Bahçesi | Güller başını sana çevirdi. | Dikenler çekildi. Gece çiçekleri açtı. |
| Eski Mezarlık | Herkesin beklediği senmişsin. | Toprak ağırlaştı. Bu gece kimse kalkmıyor. |

Homes. Kızılkale, own: *Işıkları hiç sönmez.* / as attacker: *Işıkları hiç sönmez. Kapısı yüz yıldır kapalı.* Uluorman, own: *Ağacın gözü kapanırsa sürü de uyur.* / as attacker: *Ağacın gözü seni çoktan gördü.*
Lost to a raid: *{yalın} artık onların renginde.* Won back: *Geri aldın. Toprak seni özlemiş.*
### 9.4 Your own leader (one line each, once, sound and text, nothing stops)
| When | Lâl Hatun to Zifir | Karayel to Ayaz |
|---|---|---|
| 2:00, first wave has run | Bak. Yüz yıl sonra açan ilk gül. (`SAVAS.md`) | Dinle. Orman yeniden nefes alıyor. (`SAVAS.md`) |
| first long way on your own | Acele etme. Gece bizden kaçmaz. | İki ayak konuşur, dört ayak gider. |
| first captain ahead | Unvanı olanın canı da kıymetli olur. İyi iç. | Büyük olan geç döner. Arkasına geç. |
| first ultimate in the open | Demek hatırlıyorsun. | İşte bu. Yüz yıldır bunu bekledim. |
| first time you fall | Dağılmak ayıp değil. Toplanmamak ayıp. | Düştün. Herkes düşer. Kalk. |
| first raid | Biri kapımıza geliyor. Evde olalım. | Kokuyu aldın mı? Evimize geliyorlar. |
| first companion freed | Sadık olanlar az kaldı. İyi bak onlara. | Sürü saymaz. Ama ben saydım, biri daha döndü. |
| standing still for long | Ay bekler. Kurtlar beklemez. | Durma, üşürsün. |
### 9.5 First meeting with a unit (small line under its name, 2 s)
Orman Kurdu: *Tek başına gelmez.* · Pençeli: *İki kere vurur, hiç korunmaz.* · Mızrakçı: *Uzakta cesur, yakında çaresiz.* · Kayasırt: *Düz koşar. Önünden çekil.* · Solgun: *Kalabalıkken yürekli.* · Kale Muhafızı: *Önü demir, arkası açık.* · Kan Cadısı: *İpin ucu hep onda.* · Gulyabani: *O yavaştır. Fırlattığı değil.*
### 9.6 Name cards of captains, leaders, rival
Köprücü Asaf: *Geçiş parası kan.* · Avcıbaşı Nevres: *Iskaladığını gören olmadı.* · Fenerci Şebnem: *Fenerini kimse söndüremedi.* · Kayıkçı Nigâr: *Götürür, geri getirmez.* · Kervanbaşı Rıza: *Son kervanı o getirdi.* · Değirmenci Ferhunde: *Öğütmediği şey kalmadı.* · Ustabaşı Kadri: *Yüz yıldır mola vermedi.* · Bahçıvan Cavidan: *Gülleri o besler.* · Mezarcı Sermet: *Herkesin yerini bilir.*
Taşkıran: *Köprüyü kafasıyla denedi.* · Dikkulak: *Kalbini üç ağaç öteden duyar.* · Boğuk: *Sesi kısık, pençesi değil.* · Islakpençe: *Gölden çıktı, hiç kurumadı.* · Yarma: *Kapıdan yan girer.* · Homurtu: *Uykusu bölündü. Suçlusu sensin.* · Kırıkdiş: *Dişini kristalde kırdı. Kristal de kırıldı.* · Dikenpost: *Sarılmayı sevmez.* · Topraktırnak: *Kazdığı çukur tam senin boyun.*
Lâl Hatun: *Yüz yıldır ağzını açmadı.* · Karayel: *O esince dağ susar.* · rival before Göl Gecesi: *Eski bir tanıdık.*, after it: *Seni göle o düşürdü.*
### 9.7 Battle shouts (small text over the speaker, 1.2 s, one every 9 s at most, never during a hint)
**Vampires**: Gece bizim! · Kale adına! · Kokun seni ele verdi. · Kalbini duyuyorum. Hızlandı. · Kaç. Daha eğlenceli olur. · Bir damlası bile boşa gitmesin. · Gölgen bile benden yana. · Karanlık, ört üstlerini!
**Wolves**: Sürü burada! · Toprak bizim! · Dişini göster! · Yarasayı yere indirin! · Burnum yalan söylemez. · Omuz ver, tek kalma! · Ulu ki dağ duysun! · Kale taşsa biz rüzgârız!
### 9.8 Raids, falls, victory, tips
- **Raid**, in turn with the lines in `SAVAS.md`: *{-in} taşı soğuyor. 60 saniye.* · *{-i} geri istiyorlar. 60 saniye.* · *{-de} ışıklar titriyor. 60 saniye.* · by wolves *Uluma yaklaşıyor. Hedef {yalın}.* · by vampires *Kanat sesleri. Hedef {yalın}.* · result *{yalın} dayandı.*
- **Falling**, one at random with the lines in `HIS.md`. Zifir: *Bir avuç yarasa oldun. Topla kendini.* · *Sabah olmadı. Demek hâlâ şansın var.* · *Karanlık seni aldı. Sonra vazgeçti.* Ayaz: *Yara kapanır. Kalk.* · *Toprak seni geri verdi.* · *Ay hâlâ yukarıda. Sen de kalk.*
- **End card**. Zifir: *Ay kızardı. Vadi sustu. Gece artık senin.* Ayaz: *Ay yeniden gümüş. Sürü uludu. Toprak seni hatırladı.* Button: *Öteki yüzünü gör*. Counts: *3 kez dağıldın, 3 kez toplandın.* / *3 kez düştün, 3 kez kalktın.* / *Hiç düşmedin. Ay şaşırdı.*
- **Tips** (loading, pause; true for both sides unless marked):
  1. Yerdeki ışık beyazlayınca KAÇ. Gece yavaşlar. · 2. Yüksekten düşmek can yakmaz. Atla. · 3. Ayın rengi savaşın durumudur. Başını kaldır, bak. · 4. Kendi toprağın seni taşır. · 5. Komşusu çok olan bölge kendini korur. · 6. Elçiyi devir, akın dağılır. · 7. Sersemleyen düşmana yaklaş, SALDIR değişir. · 8. Kargalar boş yere dönmez. Altlarına bak. · 9. Değirmenin kanadına tutunabilirsin. · 10. Dört saniye dur, yol kendini gösterir. · 11. Kulaklık tak. Bu gece kulakla da görülür. · 12. Telefonu yan çevir, vadi genişler. · 13. Oyun kendi kaydeder. İstediğin an bırak.
  14. Zifir gölün üstünde yürür. (Z) · 15. Bir kanat dolusu uçuş bir bölgeye yeter. (Z) · 16. Karayel'in omzundaki taşları say. (Z) · 17. Kayasırt'ı ağaca koştur. (Z) · 18. Duvara koş, tırmanırsın. (A) · 19. Vurdukça iyileşirsin. Durma. (A) · 20. Lâl Hatun'un eteği kızardıkça gücü azalır. (A) · 21. Gulyabani'nin mumlarını say. (A)
### 9.9 System
*Ses* · *Müzik* · *Parlaklık: Gece · Normal · Güneşte* · *Üç kurdu da görüyorsan ayar tamam.* (test picture: three wolves, each darker) · *Görüntü* · *Kamera hızı* · *Solak* · *Tek elle oyna* · *Zorluk: Rahat · Normal · Zor* · *Kaydedildi* · *Kayıt bu telefonda tutulamıyor. Sayfa açık kaldıkça oyun sürer.* · *Geç* · *Vazgeç* · *Bu telefon üç boyutlu çizimi açamadı.*

## 10. Order, checks, cuts
- **Build in this order**: 1) mist, sky, moon, two palettes on the empty valley until the screenshot test 1.4 passes; 2) region wave with plants and lamps; 3) side-choice screen (it is only 1 + 2 and the first thing people see); 4) both heroes' backs; 5) four units; 6) moon frames of the first two regions; 7) the rest.
- **It is right when**: a stranger names the owner of a region from a 1 s glance · tells friend from enemy at 20 m on a phone (portrait 25 px per metre, landscape 18) · finds the hero at once in a crowd of 20 · somebody drags the border on the first screen more than twice just for fun.
- **Cut first if time is short**: film shot 2, ambience near sounds, captains' extra pieces (keep cape and name), unit lines 9.5, light shafts, greenhouse, half of the props. **Never cut**: mist, rim light, region wave with springing plants, ink in the moon, the moving border, the moon in the tree's eye.
