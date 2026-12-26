# LIMAN.md: map 2 "Sisli Liman" (`liman`), full specification. Read KARAR.md, OYUN.md, BOLUMLER.md first.
Everything that map `gol` taught us stays valid: photographic look, real terrain, budgets, module contracts. What is new here: a sea of fog, a turning lighthouse beam, hiding, a moving boss ship.
Work rule: until the lead says "gol is out", do not touch any file that map `gol` uses. New work goes into new files (names below); hooks into shared files are written as patches in `S/liman/yama_<file>.md` and applied by the lead.

## 1. The feeling
First light. The sea is under a blanket of fog; stacks, mast tops, fort towers and roofs stand out of it like islands. Above the fog: peach light, long blue shadows on white, silence. In the fog: blue, close, dripping, a bell somewhere, lanterns as soft balls, black rock that appears at the last second. You are the hunter that nobody sees. Then the beam of the lighthouse turns towards you.
Pictures nobody forgets: (1) your own shadow in the beam, thrown huge across the fog; (2) skimming the top of the fog, claws cutting a furrow that slowly closes; (3) the powder barge that takes four ships with it and tears a hole into the fog; (4) on the way home the fog glows gold and a whale breaks through it.

## 2. World (sky `sis`: sun 38° right of north, 8° high; wind from the south-west)
Terrain from USGS 1 m data: Oregon south coast (`OR_SouthCoast_2019_A19` or neighbours: Samuel H. Boardman, Cape Ferrelo, Whaleshead, Secret Beach) or the Olympic coast; choose after looking at hillshades: wanted are many real stacks, two headlands and a bay. Mirror or turn as needed (`yerlestir`). Sea level y 0, water depth 20 m and more in the lanes.
Sites (x, z in metres; the terrain author may move each by up to 120 m along the real coast and writes the final numbers into `veri/harita_liman.json`; nobody hard-codes them):
| name | place | what |
|---|---|---|
| `basla` | (-1300, 1500), y 60, looks 40° | open sea, start |
| `yiginlar` | from (-1200, 1250) to (-250, 500) | 14-18 stacks, 25-110 m high, lanes at least 55 m wide between them; `kemer1` arch 46 x 30 m on the direct line, `kemer2` narrower (34 x 24) and hidden in fog |
| `fener` | (-240, 430) on the outer west headland, rock top y about 40 | lighthouse 38 m, keeper's house, steps down the rock |
| `burc1` / `burc2` | (60, 190) y about 26 / (600, 230) y about 34 | harbour forts left and right of the mouth, which is about 480 m wide; between them the harbour chain, hanging, half in the fog |
| `koy_ici` | centre (330, -330), 1.1 km wide | anchorage for the fleet, calm water |
| `iskele1..3` | north shore | stone quay 160 m with two cranes, two wooden piers |
| `liman` | (330, -900) rising north from y 4 to y 45 | town: 25 to 30 houses, warehouses at the quay, harbour church with bell tower, walls towards the land only |
| `tepeler` | behind | wooded hills to 260 m, clouds of fog in the valleys |
| `raf` | (-930, 960) | rock shelf with tide pool and a small beach at y 2-4 on the lee side of a big stack, open to the sunrise: the end of the mission and place of the last film |
| `rota` | (520, -640) -> (330, 210) -> (150, 900) -> (-300, 1750) | way of the flagship out to sea; water at least 25 m deep and 90 m free on both sides |
Fog top: 34 m, waves of ±6 m over 300 m, thinner at rocks and in the lee of the forts; dense enough that 60 m inside it only silhouettes remain.

## 3. New modules and their contracts
### js/27-sis.js: the sea of fog (`KK.Sis`), only on maps with `sisDenizi` in their data
- Look: a real volume, not cards: a slab from the water to the top height, marched in the volume pass (scene `hacim`, half size) with 10-14 steps at Y, 7 at O, 4 at D, blue-noise start, temporal filter does the rest. Top surface from two moving noise layers (tileable textures made at load on the GPU, no new downloads over 200 KB), density soft at the top, forward scattering towards the sun (silver-gold rims), self shadow by one or two lookups towards the sun, terrain shadow from `araziGolge`, ambient from the sky, warm light of lanterns and fires inside (`KK.Isik`, four nearest). In the mirror only a flat cheap version. From inside: distances close at 40-90 m, brighter towards the sun and upwards.
- Furrow: dragon, fireballs, explosions, ships and the falling lighthouse push the fog aside: a 256 x 256 map around the player (like the wake map of js/14-su.js) with height and swirl that closes within 8 s.
- Holes: `KK.Sis.delik(x, z, r, sn)` (roar: 150 m for 10 s; powder explosion: 90 m for 14 s), at most 6 at once.
- Beam: `KK.Sis.huzme({ x, y, z, tur: 9 s, egim: -4°, aci: 3.2°, acik })`: cone of light in the fog and in the haze above it, with the shadow of the dragon in it (distance of the ray to a capsule for the body and two for the wings, from the bone positions), lights rocks and ships where it hits; `KK.Sis.huzmede(p)` -> 0-1.
- Game: `KK.Sis.tepe(x, z)` height of the top (0 where there is none), `KK.Sis.gizli(p)` -> 0-1 how hidden the point is (deep in the fog, not in the beam, no fire near).
- Cost on level Y at most 1.1 ms on an A16 by our estimate rules (BUTCE.md): count samples x texture reads and write the table.
### Buildings (Blender chain in atolye/yapi, one `.kkv` per kind, same format, fracture tracks, three levels)
`fener` lighthouse 38 m, white weathered stone, lamp house with iron ribs and lens, breaks at half height and falls to the side it was hit from; `burc` harbour fort: round bastion 26 m wide and 18 m high with 3 ballista places, signal basket, lower gallery; `burc_kule` slim watch tower; `rihtim` 24 m quay wall with bollards and steps, `rihtim_kose`; `vinc` wooden treadwheel crane (its arm falls); `ambar` warehouse 26 x 12 m, wood on stone, burns well; `liman_kilise` church with bell tower (the bell falls and rings); `iskele` exists; `sandik` stacks of crates, nets, barrels as set pieces; harbour chain as a hanging row of links between two points (`KK.Yapi` or own small mesh), it breaks when one fort falls. Houses, wells, walls: use the existing kinds; roofs slate and wood, wet.
Placement `veri/kale_liman.json` by `atolye/yapi/yerlesim.py` with groups `fener`, `burc1`, `burc2`, `liman`, `savunma`.
### Vehicles (atolye/birlik chain, own file `veri/arac_liman.kkv` + `_renk`, `_ek`)
`barut` powder barge 14 m (barrels under canvas, two guards, explodes with radius 55 m); `samandira` bell buoy with lantern (rings with the waves); `demirnine` the boss, 60 m, see 4; `balina` humpback 14 m with a small rig (fluke, body bend, flippers) for one leap. Existing: `gemi`, `kayik`, `balista`, `mancinik`.
### js/36-liman.js: mission data and rules of this map (stages, sight in the fog, buoys, chain explosions, whale), js/37-demirnine.js: the boss (adds itself to the table in js/32-patron.js), js/53-film-liman.js: films (add themselves to `KK.Film.FILM`).

## 4. Mission (7-9 minutes for a new player)
Sight rule: archers and ballistae see you when you are above the fog or closer than 45 m, when you breathe fire or when the beam is on you; seen by the beam = bells, everybody aims at you for 6 s ("Işık seni buldu"). In the fog with closed mouth: nobody. The HUD shows it with one quiet sign: the edge of the picture turns cool and the arrow markers rest while you are hidden.
0 Film `liman_acilis` (16 s, tap skips): from high above the fog sea at dawn, two shadows glide over it, big and small (Kor). They dive in. Inside: lanterns, a ship's side slides past close, a bell. The beam sweeps over the camera, the dragon's eye flashes. Black sails, a cage with a sea-green egg goes over a gangway. Control without a cut above the first stacks. Line: "İkinci yumurta bu limanda."
1 "Sise sokul": go under the fog top (height number as in map gol), follow three bell buoys through the stacks (lantern glow as marker). Hint: "Sis seni saklar." Kor flies close and small.
2 "Feneri sustur": the beam turns; between two sweeps you attack; forts shoot when it finds you. The tower falls into the sea, the fog tears open round it. "Fener söndü. Artık kör bakıyorlar."
3 "Burçları yık": two forts, three ballistae each, one catapult in the yard; from the fog straight up onto the wall is the good way. When one falls, the harbour chain drops.
4 "Filoyu yak": eight ships at anchor, three powder barges between them. Best moment: one fireball, five ships. Ships that wake up shoot; two cut their anchor and try to flee.
5 Boss "Demir Nine", the flagship: iron plates, two ballista decks, net throwers (net = slow and heavy until you roll or boost), a ram. It leaves the quay when stage 4 ends and runs for the open sea along `rota` (4 minutes until it is out of reach; the sea fog hides it: follow its wake and lanterns). Order: three sails burn (each makes it slower), then the gun decks open their shutters to shoot (weak then), then the stern castle. If it gets away it waits at the last stack: no failing, only a harder last part. It breaks in two and sinks slowly, stern up.
6 "Yumurtanı al": the crate with the egg swims in the foam: pick it up while skimming (big radius, generous).
7 "Eve dön": to the tide pool shelf over the golden fog. No shots. Music opens. Half way the whale.
8 Film `liman_son` (18 s): landing on the shelf, she puts the egg into the tide pool, light in the water, the shell opens, a sea-green nose blows bubbles: "Köpük". Kor falls into the pool. Mother, two hatchlings, sun.
Gift: skimming water heals. Colour: zümrüt.
Medals: "Gölge" (the beam never found you), "Fitil" (four ships with one explosion), "İki kemer" (both arches), "Düşmeyen", "Dokuz dakika" (time).
Free flight: everything rebuilt, the beam turns, fog can be switched by roaring holes into it.

## 5. Order of work
Terrain, buildings, vehicles, fog can start at the same time; mission and boss start with stand-ins (`gemi` scaled, `kule_y2` as lighthouse) and swap when the models arrive; films last. Every role delivers pictures in the game renderer at 852x393: from the start, in the lanes, above the fog, in the beam, at the forts, in the burning fleet, at the shelf.
