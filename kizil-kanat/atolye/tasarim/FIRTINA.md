# FIRTINA.md: map 4 "Fırtına Burnu" (`firtina`), full specification. Read KARAR.md, OYUN.md, BOLUMLER.md, LIMAN.md (work rules, map package rules) first.

## 1. The feeling
Storm at dusk. A last strip of orange light under a wheel of black clouds (sky `firtina`: sun 20° right of north, 7° high, weak), everything else steel, slate and rain. The sea works: 4 m waves with torn crests, spray up to 60 m on the cliffs. Wind pushes you, gusts can be heard before they come. Then lightning: for a tenth of a second the whole coast stands there in blue-white, every drop hangs in the air, and your wings are lit through. The storm is not decoration, it is the weapon: theirs first, then yours.
Pictures nobody forgets: (1) a strike behind the fortress, walls and masts black against it; (2) four towers throwing arcs between their horns while you dive between them; (3) the serpent rising beside you out of a wave, higher than the mast of a ship; (4) the fortress sliding into the sea; (5) the storm tears open, first gold light on wet wings.

## 2. World
Terrain: USGS 1 m Kauai, Na Pali (`HI_FEMAR9Kauai_2019_D19`): fluted sea cliffs 500-800 m, hanging valleys, knife ridges; recoloured to black basalt, dark moss, wet grass. Waterfalls from every hanging valley, blown upwards by gusts. A rock like a fist 600 m off the coast carries the fortress (`sekil` stack about 180 x 140 m, y 70 to 110, undercut).
Sites (numbers as guides, final ones in `veri/harita_firtina.json`):
| name | place | what |
|---|---|---|
| `basla` | (-1500, 1500), y 90, looks 55° | over the open sea, cliffs on the right |
| `kule1..4` | (-700, 620) on a stack; (-60, 300) cliff edge; (420, 760) reef; (760, 60) cliff edge | lightning towers |
| `kale` | (180, -520) on the fist | sea fortress |
| `kopru` | from the coast (620, -700) to the fist, 240 m | chain bridge |
| `koy` | (-420, 120) in a cove, half drowned | village: roofs in the surf, lanterns on the church tower, people in boats (rescue moment) |
| `gecit` | (980, -200) | narrow sea cave tunnel through a ridge, 38 x 30 m |
| `raf` | (-980, 380) | ledge behind a waterfall: last film |

## 3. New modules
### js/42-firtina.js: the storm (`KK.Firtina`)
- Waves: js/14-su.js mode `firtina`: 4 m swell with choppy crests, foam that tears off with the wind, spray cards at rocks and at the feet of the towers, rain rings; the CPU height (`KK.Su.yuk`) follows exactly: skimming means riding over the hills of water, a crest can hit you (push, 6 damage, salt on the lens).
- Wind: field with gust fronts that run over the sea (dark cat's paws on the water show them 1.5 s before), `KK.Firtina.ruzgar(p)`; pushes the dragon up to 9 m/s sideways, lifts at cliffs (up-draught: free height), never throws you into rock (help strengthens).
- Rain: near streaks, middle curtains, drops on the lens, wet dragon (`e.islak` 1), water runs off walls; hiss of rain on fire: flames smaller, more steam.
- Lightning: `KK.Firtina.yildirim(from, to, guc)`: branched bolt built at run time (midpoint displacement, 3 generations, ribbon in the sharp pass), 2-4 flickers, light for the whole scene (`uSimsek` with position: cloud light, terrain, water, mirror), afterglow of the channel, thunder by distance. Natural strikes every 6-14 s somewhere behind; scripted strikes for the pictures.
### Lightning towers
`yildirim_kule`: 34 m, black stone foot, iron cage and two copper horns with insulators of green glass, cables, a crew at a winch. They draw strikes and throw them: 2.2 s before a shot arcs climb between the horns (sound rises), a ring of small sparks gathers around the place where you will be, then the strike: leave the ring (boost, roll) or it takes 30. A second tower takes over at once: the four towers cover each other, so the way in is low behind the swell or from the landward side.
After every strike a charge hangs in the air for 7 s: a crackling ball of light. Fly through it: your next fireball is a lightning ball: it jumps from target to target (up to 5 in 60 m), stuns machines 6 s, breaks the cages of the towers with one hit.
### The sea serpent "Dip Yılanı" (js/43-yilan.js)
120 m long, body 5.5 m thick, head 9 m: lamprey and moray: slick black-green skin with rows of blue lights that pulse before it attacks, torn dorsal sail, jaw that opens in three, milky eyes. Spline body with 40 rings, 24 000 / 8 000 / 1 500 triangles, own skin material (wet, translucent sail, lights). Moves as loops through waves, wakes and foam where it cuts the surface; coils round the fist.
Attacks: rises beside you when you fly lower than 25 m for more than 3 s (its light runs along under the water first, 1.8 s), bite with a short lunge; water jet that sweeps (cuts through the bridge if you lure it there); tail slap that throws a wave. Weak: the open throat (fire while it takes breath), lightning balls make it convulse and lie on the surface for 5 s: then breath on the gills. Three phases; at 35 % it coils round the fortress and tears it down stone by stone while it fights you.
### New buildings
`yildirim_kule`; sea fortress kit in black wet stone: `deniz_sur` (sloped foot, scuppers that pour water), `deniz_kule` 30 m, `dalgakiran`, `zincir_kopru` (deck on two chains with links of 2 m, four pylons; swings in the wind, tears, whips), `deniz_ickale` with a glass-roofed laboratory full of copper coils (here the king's scholar tries to put lightning into the egg), `iskele_yikik`. `uIslak` 0-1 in js/16-yapi.js: darker, glossier, streams on walls.

## 4. Mission (8-10 minutes)
0 Film `firtina_acilis` (16 s): black sea, a lighthouse-less coast, the three hatchlings hide under her wings; lightning shows the fortress for one frame; between the horns of a tower a light the colour of an egg: gold. "Dördüncüyü yıldırıma bağlamışlar."
1 "Rüzgâra gir": along the cliffs, up-draughts, waterfalls that fly upwards; learn gusts; through the sea cave.
2 "Yıldırım kulelerini yık": four towers, any order; the charge in the air is explained by doing ("İçinden geç!").
3 "Köyü kurtar" (short, optional but beautiful): the church tower of the drowned village breaks; carry two boats with people out of the surf by claw. Reward: they light a fire that marks the safe way later; medal.
4 "Zinciri kopar": bridge and gate; the chains are hit with lightning balls or cut by the serpent's jet later.
5 Boss "Dip Yılanı"; second half around the fortress; the fortress slides into the sea.
6 "Yumurtanı al": the egg flies in a cage of copper that hangs from the last standing pylon and swings in the wind.
7 "Eve dön": the wind drops, the clouds tear, gold light falls through in beams, a rainbow over the breakers, dolphins. The four of you.
8 Film `firtina_son` (18 s): ledge behind the waterfall; the egg crackles, small arcs jump from her claw to the shell; it does not crack, it bursts with a thunderclap: a golden hatchling with all scales on end; it hiccups, a spark hits Kor. "Şimşek."
Gift: the roar throws chain lightning. Colour: altın.
Medals: "Yıldırım avcısı" (five targets with one lightning ball), "Can yeleği" (everybody in the village saved), "Dalga dansı" (skim 8 s on storm waves), "Düşmeyen", "On dakika".
Strength factor 1.5.

## 5. Order of work
Terrain, buildings, storm (waves, wind, bolts), serpent at once; mission with stand-ins in the node harness; films last. No strobing: at most three bright flashes per second and none that fills the whole screen with white; setting "Parlama azalt" (reduce flashes) in the menu.
