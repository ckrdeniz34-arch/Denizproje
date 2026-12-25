# FILM.md: the short films, the nest and the hatchlings (read KARAR.md and OYUN.md section 6 first)

Films are played in the game engine, in the real world of the map, with the real dragon. They must feel like the cinematic of a big console game: few shots, each one a picture you would hang on the wall, real camera language, sound that carries the feeling. No text explains the story; at most one subtitle line. A film never lies about the world: what burned is burned, the time and weather stay.

## 1. Technique
- `KK.Film.oynat(ad, bilgi)` returns a promise; `KK.Film.oynuyor` true/false; `KK.Film.gec()` = skip (tap): fades 0.25 s, puts everything into the end state, no jump, no half-finished thing; `KK.Film.dur()` = stop at once without end state (mission left). Unknown names resolve at once. Names in use: `gol_acilis`, `gol_isaret`, `gol_patron`, `gol_son`. The mission engine waits at most 26 s.
- The dragon: `KK.Ucus.film(f)` (you write O.p, O.yon, O.yunus, O.yatis, O.hiz and the motion inputs `d.*`; `film(null)` hands her back in flight without a jump). Perched: `d.kon = 1`, origin 3.10 m above the rock. Head: `d.bak` (unit vector in body space), roar `d.kukre` 0-1, breath `d.nefes`, `d.alev`, legs `d.uzan`, `d.tut`. Read the top of js/21-ejder-hareket.js; if a pose is missing (head lowered to the ground, lying down around the nest, tender nudge) add it as an own input there ONLY if it cannot be reached with `bak`, and tell the lead.
- The camera: `KK.Kamera.film(KK.Kamera.egri([...]), {gir, don})`. Real lenses: wide 60-70 degrees only close to something big, portraits 20-30 degrees with depth of field if the engine offers it (`KK.C.efekt`), slow moves with weight, one motive per shot, horizon calm, cut on movement. Handheld breath of a few centimetres. Never through rock, never under the ground: check with `KK.Arazi.yuk`.
- Time: all sounds, dust and light on exact marks in one table per film, so that a changed length moves everything. Bars: `KK.Hud.film(true)` is done by js/91-oyun.js.
- Films run on the fixed 60 Hz step, must survive a pause, a quality change, a turned phone (the picture must also work at 393x852: keep the motive in the middle third) and 30 Hz.
- Each film ends in a state the game goes on from without a visible seam: the opening ends BEHIND the dragon in the dive, the follow camera takes over in motion (`don` 1.5-2 s), the stick answers during the blend.

## 2. The nest (prop, title scene, films, menu "Yuva")
Site `yuva` in `veri/harita_gol.json`: a rock ledge 298 m above the lake. Build `js/24-yuva.js` + `veri/yuva.kkv` + textures (own work in Blender, `atolye/yuva/`): a ring 6.5 m wide of torn branches, roots and driftwood, woven and trampled, moss and dry grass inside, pale bones and antlers, a few melted swords and a burned shield with the black crown (trophies), scorched rock around it, five hollows. Loose: shed scales of the mother, feathers, soot. Story pieces for the opening: broken egg shell (one), drag marks, boot prints with torch stump, a cut rope and a grappling hook on the cliff edge, a small sea-green pennant with the black crown. Real light: contact shadows, moss glowing against the sun, tiny grass moving in the wind.
Interface: `KK.Yuva.yukle()`, `.kur({x,y,z,yon, hal: 'bos' | 'acilis' | n})` (n = number of saved eggs / hatchlings), `.yumurta(i)` place of hollow i in the world, `.temizle()`. At most 16k triangles at the near level, 3k far, one 1024 texture set. Position and turn it so that the title camera (`KK.Oyun.KAM` in js/91-oyun.js) shows it in the lower right or left third next to the dragon, and it never blocks her feet. The branch ring must not cut through the dragon's belly or tail in the perched pose.

## 3. Film `gol_acilis` (18-20 s): "They took them"
Light: last gold. Sound carries it: wind first, then nothing but her.
1. (0-3.6 s) Close and low over the nest, slow push-in: five hollows, one broken shell, wind moves the grass, in the foreground a boot print, the green pennant flutters at the edge, far below the golden lake. Sound: wind, one soft rope creak. A shadow with wide wings glides over the nest.
2. (3.6-7.4 s) From inside the nest, wide lens, looking up and out against the sun: she comes in, wings open wide and brake, light through the membranes, dust, grass and feathers blow away, claws on the rock: heavy thud, small stones, picture shakes, she folds the wings. A dead scale spins down in front of the lens.
3. (7.4-10.6 s) Portrait, 26 degrees, side light: the big head comes down into the picture to the empty hollow, the breath moves the dry grass and lifts dust, nostrils open. Hold. Sound: deep breath in, a low, almost human sound.
4. (10.6-12.6 s) Eye, very near: amber iris, the slit narrows, in the reflection the smoke of the castle at the far end of the lake. Subtitle (small, once): "Yumurtalarım..."
5. (12.6-16 s) Wide from the side, dragon small on the ledge against the huge valley: she rears up, opens the wings and roars; heat in the throat, birds rise from the forest below, the roar rolls over the lake and comes back twice (delay 1.1 s and 2.3 s), rings run over the water, the camera trembles.
6. (16-19.5 s) From behind and above: two steps, she drops off the ledge, wings closed, the camera falls after her along the rock face, wind roars, the lake rushes up, she opens the wings: control passes to the player at about 60 m above the water with 40 m/s. Objective line appears.
First time only; later "Baştan başla" plays it again, tap skips from 1.2 s on.

## 4. Film `gol_isaret` (3.4 s): "They know"
One camera move along the castle front at dusk height, 180 m away: signal fire on the watch tower flares in the foreground, cut: bowls on the walls light up one after the other from left to right, each with a small whoomp, last the big one on the keep; two horns; soldiers run on the wall; the giant ballista on the keep turns its head by a few degrees. Then back behind the dragon in motion (she keeps flying on her course during the film, safe).

## 5. Film `gol_patron` (4.6 s): "Ejder Kıran"
1. (0-2.2 s) Low on the roof of the keep, behind the crew: chains run, two winches, the bow of the giant ballista bends, iron groans; between the arms, small against the sun, the dragon hovers or passes.
2. (2.2-4.6 s) From the front: the black bolt slides into the rail, glint on the tip grows to a star, the captain lowers the arm; title "Ejder Kıran / DEMİR KRAL'IN DEV BALİSTASI" comes from the mission data. Cut back behind the dragon: 1 s of calm before the first shot.

## 6. Film `gol_son` (18-22 s): "Kor"
1. (0-4 s) She comes in with the egg in her claws, last sun on the ledge, lands soft for once, lays the egg into the nest. Wide, long lens, both silhouettes.
2. (4-8.5 s) Near on the egg: scales of the shell, warm pulse inside, her chin comes in from above and touches it, breath of warmth (embers, not fire); the pulse gets faster, first crack with light.
3. (8.5-13.5 s) Low camera at egg height: the shell breaks, a wet small nose, two eyes too big for the head, it tips over the rim, shakes itself, looks up. Up. Up. Her head fills the sky.
4. (13.5-17 s) Two-shot: she lowers the head to it; it takes a deep breath, whole body work, and sneezes out one small flame that sets a branch of the nest on fire; both look at the branch. (Humour, half a second of silence.)
5. (17-21 s) Wide: she lies around the nest, wing over it like a tent, the light inside glows; first stars; title "Kor" small, then the result screen.
If the hatchling model is not ready, use the runtime class with `yavru: true`; its look belongs to js/20-ejder.js.

## 7. Hatchlings as companions (`js/28-yavru.js`)
Every saved hatchling flies with you (free flight at once, every later mission). Role: company, comedy, small help, never a burden.
- Flight: own light steering (not the player's physics): each one has a wish place beside or behind the mother (5-12 m to the side, a little above or below), lags, overshoots, corrects with hectic flaps, uses her slipstream, crosses under her belly, races ahead for a moment and looks back; at boost they fall behind and draft; when she skims they skim and get splashed and shake; when she hovers they circle or land on her back for 4 s. Avoid ground, buildings and each other; if one is farther than 90 m or stuck it catches up out of the picture.
- Help: when you breathe fire they puff small flames at the same target (tiny damage), sometimes hiccup smoke; pick up kor sparks; warn with a squeak and a look towards a ballista that aims at you (real help: 0.4 s earlier than the interface).
- Life: they cannot die: hit ones tumble, cry, come back after 6 s. Roar of the mother: they roar too, thin and late.
- Sound: `yavru` calls with distance and pitch per child, never more than one every 4 s.
- Budget: per hatchling 2.5k triangles at 10 m (own level of the dragon mesh), at most five; all through the shared bone texture; no allocation.
- Interface: `KK.Yavru.kur(liste)` (ids `gol`, `liman`, ...; read `KK.Oyun.yavrular` at flight start), `.adim(dt)`, `.ciz(a)`, `.temizle()`, `.yer(i, out)`; own system in `KK.Ana.sistem`. In the menu "Yuva" and on the title they sit in the nest, sleep, bite each other's tail, look at the player.
Colours: Kor red-orange, Köpük sea green, Kırağı ice blue, Şimşek gold, Köz black with ember cracks.

## 8. Judging
Film strip of every film: one frame each 0.5 s at 852x393 on one sheet, plus three full-size pictures; watch it again after the final dragon is in. Ask of every frame: would this be in the trailer?
