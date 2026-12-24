# "Kan ve Dolunay" – fixed brief (read fully)

## What the user asked for (Turkish, not a gamer-developer, plays on a phone)
"3 boyutlu açık dünyada geçen, telefonda rahatlıkla oynayabileceğim, grafikleri de güzel olan bir vampir oyunu. Kurt adam veya vampir
olabilelim ve hangi tarafı seçersek karşı tarafla savaşa girelim. Nasıl olacağını sana bırakıyorum."
Earlier they said: smoothness and real fun matter most, they like to be surprised, they want something they can sink time into.

## Fixed decisions
- Name: "Kan ve Dolunay". All texts Turkish (natural, short, warm but serious dark fantasy; no parody). No religious symbols, no political
  references (do NOT use "Bozkurt", "Asena", "Ülkü" or similar), stylised blood but no gore, nothing sexualised.
- One seamless valley, 1024 x 1024 m, x = east, z = south, (0,0) = centre. Eternal night, one huge moon low in the north-north-west, light
  direction never changes (world light is baked). No loading screens.
- Player picks a side at the start: VAMPIR or KURT ADAM. Same valley, same regions, two different ways to move and fight. The other side is
  the enemy, its leader is the final boss. Finishing with one side invites a second campaign with the other.
- SIGNATURE IDEA: land takes the colour of its owner. Vampire land: crimson mist, blood roses, leafless black trees, red lamps, bats.
  Werewolf land: silver-cyan moonlight, lush pines, white moonflowers, fireflies, glowing rune stones. When a region is taken, a wave
  runs over the ground and grass, trees, mist, lamps and the moon itself change in front of the player. The sky moon turns from silver
  to blood red with the balance of the war.
- Regions (1 home each + 9 to fight for):
  1 Kızılkale (vampire castle on a crag, long bridge)  N   (0,-390)
  2 Uluorman (wolf sanctuary: giant hollow tree, ring of standing stones "Aytaşı", waterfall)  S  (0, 390)
  3 Gül Bahçesi (overgrown palace garden, hedges, broken greenhouse, fountain)  NW  (-250,-260)
  4 Eski Mezarlık (crypts, iron fences, dead trees)  NE  (260,-250)
  5 Sisliköy (small village of timber-framed Ottoman-Balkan houses with bay windows, square, well)  W  (-330, 0)
  6 Gümüşgöl (lake with a ruined watchtower on an island, wooden piers)  centre  (0, 10)
  7 Kervansaray (ruined stone caravanserai with courtyard and arches)  E  (330,-10)
  8 Değirmentepe (windmill hill, wheat terraces)  SW  (-270, 250)
  9 Eski Maden (quarry and mine, wooden scaffolds, glowing crystals)  SE  (270, 260)
  10 Taşköprü (river gorge and big stone bridge)  between 1 and 6  (0,-190)
  11 Karaçam (dense dark pine wood with rope bridges and hunters' hides)  between 2 and 6  (0, 200)
- Tech: three.js (WebGL2), plain scripts, runs inside a claude.ai page frame (no fullscreen lock on iPhone, no vibration on iPhone, sound only
  after a tap). Touch first, must work in PORTRAIT (most likely) and landscape. 60 fps target on a 3-4 year old phone: at most ~90 draw calls,
  ~250k triangles on screen, up to ~24 fully animated fighters near the player plus ~40 simple ones farther away (GPU-instanced skinning).
  Download budget about 12-15 MB in total.
- We build models in Blender by script (free MakeHuman body as a base for humanoids) and use a free (CC0) animation library. Clip names are the
  file names in /tmp/claude-0/s/783266936784/scratchpad/kaynak/m2m/static/assets/human/animations and .../fox/animations (wolves),
  .../bird/animations, .../horse/animations, .../dragon/animations. Clips whose name ends in "-rm" carry root motion.
- Content we can afford: 2 heroes, about 8 unit types in total, 2 leaders (may be scaled/re-dressed units), 1 castle, 1 sanctuary, 1 village, 8
  smaller places, 4-5 tree types, rocks, props, ~30 sound effects, 4-5 pieces of music.
- A full campaign for one side should take about 45-75 minutes, playable in 5-10 minute sittings, saved automatically.
