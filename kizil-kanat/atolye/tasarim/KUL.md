# KUL.md: map 5 "Kül Dağı" (`kul`), full specification. Read KARAR.md, OYUN.md, BOLUMLER.md, LIMAN.md (work rules, map package rules) first.

## 1. The feeling
Night over a living volcano. The sky is dark red smoke with a hole where the moon looks through (sky `kul`, moon 38° left of north, 34° high, cold blue rim light); the real light comes from below: lava paints every belly, wing and wall from underneath. Ash falls like snow, embers rise. In the middle of a lava lake stands a black citadel of iron: the throne of the man who took everything. He has a dragon of his own on the roof. You know him.
Pictures nobody forgets: (1) flying up the lava fall into the crater; (2) the citadel's black teeth before the glowing lake; (3) a second pair of wings opening on its roof; (4) breath against breath, two fires meeting in the middle; (5) the iron mask falls; he looks at you; (6) two shadows fly home into the dawn, five small ones around them.

## 2. World
Terrain: Mount St. Helens (3DEP 1 m, Skamania) crater: 2 km wide, walls 500 m, breached to one side; turned so that the breach opens to the south. Lava lake inside (`KK.Su` mode `lav`, y 0; crust plates that drift and break, bright cracks, bubbles, small fountains), the lava falls through the breach down a 160 m step into a black ash plain (second, lower lava river: `sekil` ribbon mesh). Glowing cracks in the ground, sulphur edges, black glass, burnt trees at the outer foot, hot springs.
Sites: `basla` (-900, 1800) y 60 ash plain; `dusus` (0, 1050) lava fall, 60 m wide; `kule1..6` in a ring of 420 m radius round the centre; `ocak1..3` forges on the shore: (-560, -260), (520, -420), (40, 640); `taht` (0, -120) citadel on the dome, y 30, 150 m high; `raf` outside on the rim (640, 900) y 420, looks east: last film.
Air: heat shimmer over the lake, up-draughts at vents (they carry you 120 m up: visible as columns of embers), plume of ash from the north wall with its own small lightning, ash fall. `KK.Oyuncu`: dipping into lava hurts fast but burns nothing: "Ateş seni yakmaz, demir yakar": the dragon herself is fire proof: lava splashes run off her, 8 damage per second only when deep.

## 3. New modules
### Lava light
Light from below for everything on this map: ambient probe with strong red-orange lower half that depends on height above the lake and distance to it (`uLavIsik`), moving glow from the crust pattern, reflected in wet iron. Shadows of the moon stay soft and blue.
### Iron (js/45-zincir.js)
Chain throwers on the iron towers: harpoon with 90 m of chain (visible links, js/26-arac.js has the chain of map 1). Hooked = held on a rope: you fly in a circle, slow; free by boost (2 s), roll at the right moment, or the best trick: boost away from the tower exactly when the gauge is full: the tower bends and you tear it down with its own chain. Each tower also has a roof of iron plates that melt white under the breath.
### Forges `ocak1..3`
Halls with chimneys, casting pits, cranes with ladles of melted iron; blow up when their bellows house burns: a river of iron runs into the lake, steam wall. Each destroyed forge takes a piece of armour from the last enemy (he starts with cracks there).
### Kara Kanat (js/46-karakanat.js)
The dragon of map 1 on the same skeleton, 12 % bigger, colour `kara` with embers under the scales, in armour: chest plate, wing-root plates, neck rings, thigh plates, tail blade, and a mask with a slit; chains hang from the rings; the king's rider seat with a rune lamp that glows green when he forces him. Armour pieces are separate meshes on bones with states: whole, glowing, cracked, gone (fall with physics, splash into the lava).
Flight brain of an equal: uses the same flight model as the player (`KK.Ucus` rules): circles, dives out of the smoke, boost, roll away from fireballs, follows you through the towers. Attacks: fire stream (volume: needs a second instance of js/17's stream), three fireballs, claw pass (warning cry; roll), roar that breaks your speed. You can get behind him by braking (DUR) when he passes.
Breath duel: when both breathe at each other within 60 m, the streams meet; hold the button and keep the stick on the moving point; winner throws the other back and one armour plate breaks. Three times at most in the fight.
Three marks: chest (100-66 %), wing roots (66-33 %), mask (33-0 %). With each loss his voice changes from metal to animal, his movements from drilled to alive, his eyes from green to amber.
End: the mask falls. All sound off for two seconds. He hangs in the air, looks, breathes. One roar, the same as yours in the first film. She answers. "Eşin."
### The king
On the throne terrace, small, black and gold, never fights himself: he pulls the chain. After the mask falls he screams for his archers; then both dragons turn round.
### New buildings
`taht` citadel in five parts (gate jaw, ribs, hall, throne terrace, crown of blades 60 m high): black iron over basalt, inner red light; melts: plates go orange, sag (vertex bend by heat), drip, then break; `demir_kule` 28 m, `ocak`, `kor_duvar`, `zincir_iskele`.

## 4. Mission (10-12 minutes)
0 Film `kul_acilis` (20 s): four hatchlings stay on the rim ("Burada bekleyin."), she drops alone into the smoke. Kor follows of course.
1 "Küle dal": ash plain, burnt army, through the falling ash to the lava fall, up along it into the crater.
2 "Demir kuleleri devir": six towers; the chain trick.
3 "Ocakları patlat": three forges.
4 The citadel's gate jaw; first glimpse of the last egg behind the throne, black with glowing cracks. Two wings open above.
5 Duel with Kara Kanat, three marks, two breath duels.
6 "Eşin": free fire for both on the throne tower until it melts and breaks (he flies beside you, copies your targets, strongest feeling of the game: 60 seconds of joy). The king's end is not shown: the throne sinks, the crown falls into the lake.
7 The last egg: he carries it, not you.
8 "Eve": over the rim into the dawn, five in the air, sky changes from `kul` to `altin` behind the ridge.
9 Film `kul_son` (30 s): the nest of map 1 (rebuilt here as set: same ledge model, sky `altin`): two old dragons, wings over each other, five hatchlings in a heap, the last egg cracks: Köz. Kor steals the scene with a sneeze. Title. Credits over a slow flight above the golden lake, music of the title.
Gift: one second life per flight. Colours: gece, and with all medals `kara` ("yanar kor"). After this Kara Kanat can fly with you in every free flight ("Eşinle uç").
Medals: "Zincir ustası" (three towers torn down with their own chain), "Nefes nefese" (win both breath duels), "Tertemiz" (no fall), "Üç ocak" (all forges before the third tower... any order works: all forges in one flight without landing hits from archers), "On iki dakika".
Strength factor 1.7.

## 5. Order of work
Terrain and lava, buildings with melting, armour and black dragon, chain mechanics at once; duel brain in the node harness with two instances of the flight model; second volumetric stream with the owner of js/17; films last (they need the nest set).
