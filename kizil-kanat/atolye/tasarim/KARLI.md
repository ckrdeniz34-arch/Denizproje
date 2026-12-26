# KARLI.md: map 3 "Ak Geçit" (`karli`), full specification. Read KARAR.md, OYUN.md, BOLUMLER.md, LIMAN.md (work rules, map package rules) first.

## 1. The feeling
A clear, bitter cold morning in high mountains. Sun 52° right of north, 14° high, sky `ayaz`. Snow is never white paint: sunlit it is warm cream with a glitter that moves with the eye, in shade deep blue, on edges it glows (light goes through it), wind draws plumes from every crest. Black wet rock, blue ice, breath that steams. Silence; you hear your wings. Then one roar, and the whole mountain answers.
Pictures nobody forgets: (1) coming over the ridge: the valley opens, sun behind the peak, the wall across the pass, the monastery far up under the bells; (2) the powder wave rolling down in the morning sun over the camp while you climb out of it; (3) the slope beside the wall opens its eyes and stands up; (4) a wyvern diving out of the sun, its shadow racing over the snow towards you; (5) the bell of the monastery falling, ringing on every rock.

## 2. World
Terrain: USGS 1 m (Glacier National Park: Many Glacier, Iceberg Lake, Pinnacle Wall; or Grand Teton `WY_GrandTetonNP_D22`): a cirque with walls of 600-800 m, sharp arêtes, a lake basin. y 0 = ice of the lake. Flight ceiling 1100 m on this map. Snow by height, slope and wind (lee sides deep, windward rock bare), couloirs, avalanche cones, blue ice falls instead of water falls, firs with snow on their branches in the valley.
Sites (the terrain author may move them up to 150 m along natural forms and writes the final numbers into `veri/harita_karli.json`):
| name | place | what |
|---|---|---|
| `basla` | (-200, 1800), y 120, looks 8° | gully in the blue shade south of the ridge |
| `esik` | z about 1150, saddle at y about 330 | the ridge one has to climb over |
| `gol` | centre (150, 150), 700 x 450 m, y 0 | black ice with white cracks |
| `kamp1` / `kamp2` | (-520, 420) y about 70 / (640, -150) y about 60 | army camps, both under a loaded cornice |
| `kornis1..5` | on the crests above kamp1, kamp2, the wall and two free slopes | see 3 |
| `kopru` | (100, -560), 150 m long, 60 m above the gorge | arched stone bridge |
| `surlar` | z about -760, x -260 to 360, y 110 to 130 | wall with gate across the pass, 5 towers |
| `dev` | (-430, -700) y about 150 | the sleeping giant: his back is part of the slope |
| `manastir` | (60, -1300) y about 380, ledge 160 x 60 m | fortress monastery, bell tower, terraces, stair of 800 steps |
| `raf` | (980, 600) y about 420 | sheltered sunny hollow in the east ridge: last film |
Weather: from the end of stage 4 clouds come over the crest, first flakes, in stage 6 quiet snowfall with a pink sun.

## 3. New modules
### js/38-cig.js: avalanches (`KK.Cig`)
Prepared offline (`atolye/cig/`): for each cornice a flow simulation on the height field (granular / shallow water with friction, 2 m cells) gives two pictures of 512 x 512 over the track: arrival time of the front and greatest depth; packed in one data picture per map.
- Before: the cornice is a real overhanging mesh of wind-packed snow, blue inside, with a fine crack line; trickling snow now and then. HUD marker with a snow sign when a target lies below.
- Trigger: roar within 350 m, fireball or explosion within 25 m, breath for 1.5 s. A crack runs along the crest (0.5 s, sound like a rifle shot), the slab breaks into blocks (instanced boxes with snow material, about 160), slides, turns to dust.
- The wave: powder as a volume that follows the ground: the ray march of `KK.Sis` with a slab between the terrain (uArz) and terrain + height(t - arrival), front billows up to 45 m high, lit by the sun, thrown shadow, inside a white-out; in front of it a blast of air (trees bend, tents fly 0.6 s before the snow arrives). Speed 45-60 m/s: you can outrun it with HIZ.
- What it does: buildings and camps under more than 3 m of snow are gone (buried, tips of poles stick out), soldiers disappear before contact in dust, trees in the track are broken (`KK.Bitki`), engines are swept away; the dragon loses 22 health per second inside and is pushed downhill.
- After: rough snow deposit (height field picture added to the terrain shader and to `KK.Arazi.yuk`), dust hangs in the air for 20 s, silence, then birds.
### js/39-kanatli.js: wyverns with riders (`KK.Kanatli`)
Own creature: 9 m long, 13 m wing span, two legs, wing fingers as hands, narrow skull, whip tail, short fur of frost on the neck, grey-brown with pale membrane, saddle, rider with lance and crossbow (fur, green cloth of the king). About 7 000 / 2 500 / 500 triangles, own small skeleton (34 bones), motion with the system of js/21 (glide, flap, dive with folded wings, turn, hit, fall with one torn wing, landing on a crest). Up to 8 at once, in at most 3 draw calls.
Flight brain: they fly like birds of prey: a formation of three plus three, two attack while the others climb into the sun; dive, one volley or a lance pass, pull out below you; when you turn inside them they break and flee through the rocks; they never hit the terrain. Weak: one fireball (generous lead assist), 0.9 s of breath, a claw grab (throw it), or your boost straight through them. A hit rider falls into the snow with a white puff.
### js/37b-akdev.js: the boss "Ak Dev"
38 m tall giant of rock, ice and old snow, dwarf pines growing on his shoulders, beard of icicles, two deep eyes of blue light; hands like cliffs; 26 000 / 8 000 / 1 500 triangles, about 40 bones. He was the mountain guard; the king chained him with iron rings into the ice (rings and broken chains on wrists and neck).
Waking: the snow on the slope trembles, two lights, the whole slope rises, tons of snow fall from him (powder), first step shakes the camera.
Attacks: rips a boulder out of the ground and throws it (arc shown by its shadow on the snow; 2.4 s warning), sweeps with the forearm when you are closer than 45 m, claps his hands (ring of snow dust that pushes), shouts: a storm of snow in a cone, 3 s (fly behind him or above). Never two at once.
Weak points: eight ice plates (chest 2, back 2, shoulders 2, knees 2) melt under the breath (3 s each, visibly: gloss, dripping, steam, crack); behind them the rock glows in cracks: fireballs hurt there. At 60 % and 30 % he changes: kneels and gets up faster, tears off a tower of the wall and uses it as a club.
End: he falls slowly across the wall and opens the pass; his eyes go out, the iron rings burst; one quiet second; snow begins to fall. (He was a prisoner too: line "Zincirleri kırıldı. Uyuyor artık.")
### Snow for what exists
`uKar` 0-1 in js/16-yapi.js (snow on everything that looks up, by normal, noise and height above ground, slides off when a building shakes), in js/15-bitki.js (snow on branches, falls when the wind of the wings or fire comes near), in js/13-arazi.js ground layers `kar` (soft, wind ripples, sparkle by view angle), `buz`, `kar_kaya`; fire melts: the char map shows wet rock, water, steam at the rim. Glitter must survive the temporal filter (draw it in the sharp pass or with stable cells).
New buildings: `manastir` (nave with buttresses, cloister, cells glued to the rock, wooden galleries, 3 terraces with ballistae), `can_kulesi` (46 m, bell of 3 m that swings, falls and rings), `tas_kopru` (arch piece of 30 m, 40 m piers; breaks arch by arch), `kar_seti` palisade with snow, `mangal` exists.

## 4. Mission (8-10 minutes for a new player)
0 Film `karli_acilis` (16 s): breath steams in the shade; Kor and Köpük sit on her back in the warmth between the wings; a bell far away; she looks up at the crest where the sun stands behind the snow plume. "Üçüncü yumurta yukarıda, çanların altında." Jump, climb begins.
1 "Zirveyi aş": climb over the saddle against the wind (height number; teaches HIZ and up together); at the top the music opens, the valley picture.
2 "Sürüyü dağıt": six riders out of the sun; first dogfight. Marker arrows for the ones behind you. Hint: "İçine dön, sonra ateşle."
3 "Çığı uyandır": the roar button appears big: "Kükre. Kar seni dinler." Camp 1 is easy and shows it, camp 2 has two catapults that shoot while you look for the cornice; four ballistae on the bridge head.
4 Boss: "Ak Dev".
5 "Manastırı aş, çanı sustur": terraces with ballistae and archers up the rock; the bell calls wyverns (one pair every 40 s) as long as the tower stands; it falls, the roof of the nave breaks, the egg lies on the altar in a beam of light.
6 "Yumurtanı al", 7 "Eve dön": snowfall, ibexes on the crest, both hatchlings press themselves against the egg to keep it warm.
8 Film `karli_son` (18 s): the egg is pale and cold; she lays a ring of low fire into the snow, steam, warm wet rock; the shell cracks like ice; a pale blue nose; first breath is a cloud of frost: Kor sneezes. "Kırağı."
Gift: a fourth fireball. Colour: buz. From this map on the roar can be used everywhere.
Medals: "Çığ ustası" (three avalanches that buried something), "Göğün sahibi" (all riders without a hit taken), "Buz dansı" (skim the frozen lake 5 s), "Düşmeyen", "On dakika".
Strength factor 1.3.
Free flight: riders, avalanches again and again (cornices grow back after 90 s), the giant sleeps in his slope.

## 5. Order of work
Terrain, buildings and snow materials, creatures (wyvern, giant: sculpt, bake, rig like the dragon in atolye/ejder, with its tools), avalanche simulation can start at once; flight brain, boss and mission in the node harness with stand-ins; films last.
