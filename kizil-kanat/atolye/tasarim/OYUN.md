# OYUN.md: how "Kızıl Kanat" plays (read KARAR.md first)

Rule of rules: one minute after the first touch the player has skimmed the lake, burned a boat and grinned. No reading needed, no crash frustration, no waiting. Everything answers within one frame, everything big has weight and an aftermath.

## 1. Flight (`js/22-ucus.js`, `KK.Oyuncu`)
Position p, heading `yon`, pitch `yunus` (+ up), bank `yatis` (+ right), speed `hiz`. Arcade with inertia, not a simulator; the numbers live in one table `KK.Ucus.AYAR`.
- Stick x: turn rate up to 0.95 rad/s at cruise, 0.72 at boost, 1.7 when hovering; response curve soft in the middle; bank follows the turn (62° at full deflection, 0.3 s lag), the head looks into the turn first.
- Stick y: up = climb (setting can invert). Pitch up to +50° / -65°, time constant 0.35 s; released stick = level flight within a second.
- Speed: cruise 26; HIZ hold 52 (in 1.2 s, with two strong flaps); climbing costs up to 8, diving adds gravity up to 78, extra speed bleeds off over 2.5 s; DUR hold: brake to 0-6 m/s in 1.2 s, body upright, stick y = move up/down 10 m/s.
- Water: a soft cushion. Near the surface the descent fades out, the dragon skims at 1.4-2.2 m with claws in the water (wake, spray, sound, +10 % speed); a steep dive into water = huge splash, 30 % speed lost, bounce, no damage.
- Ground, rocks, walls: look-ahead (1.2 s) that gently bends the path away (setting "uçuş yardımı", on by default), then contact as a sliding scrape: shake, sparks, little damage above 40 m/s, never stuck, never inside geometry, never through a wall (sub-steps at 78 m/s). Fly-through places (arch, gate, between towers) must stay possible: the helper bends less when there is a gap ahead.
- Dodge: tap HIZ (< 0.18 s): barrel roll 0.55 s, 14 m sideways towards the stick (or away from the nearest threat), safe while rolling, 1.2 s pause.
- Border: beyond 1900 m a head wind turns the dragon round softly, with one line of text. Ceiling 650 m.
- Flaps: `itki` for the motion module from the energy need (climb, boost, slow speed), body heave from `h.govde` moves the drawn body, not the physics.
- Perch: later. Keep a state `kon` in mind.
## 2. Camera (`js/23-kamera.js`)
Follow: 17 m behind (22 at boost, 20 in hover), 4.2 m above, looks 22 m ahead of the dragon; heading lag 0.18 s; rolls with 32 % of the bank; vertical FOV 48 to 62 by speed; drops lower and closer when skimming (sense of speed); leans towards the main target a little. Never inside ground, wall or water (keep 0.8 m above water), smooth when obstacles come between. Shake from trauma (distance-weighted), short kick at every strong downstroke, wind tremble at high speed. Right thumb drag on free screen = look around, springs back. Film camera: spline with position, target, FOV, roll, easing, cuts (`KK.C.kesme()` on every cut) and blends into follow.
## 3. Input (`js/03-girdi.js`)
Left half: floating stick, radius 56 css px, dead zone 8 %. Right half: round buttons, table `KK.Girdi.TUS = [{ad, x, y, r}]` in css px from the right/bottom safe corner; the HUD draws exactly this table: `alev` (biggest, r 44, natural thumb place), `top` (r 30), `hiz` (r 30), `dur` (r 26), `pence` (context, r 28), `kukre` (r 26). Pointer events with capture, act on pointerdown, several fingers at once, sliding from one button to another allowed, pointercancel = release, left-handed mirror, nothing within 24 px of the screen edge. Keyboard: WASD / arrows, space fire, F fireball, shift boost, C brake, E claw, Q roar, P pause; mouse drag looks. Test hook `KK.Girdi.bot = {x, y, alev, ...}` overrides the player.
## 4. Fight (`js/30-savas.js`)
- Target list: `KK.Savas.hedefEkle({ad, p, r, tur, grup, can, azami, onem, canli(), vur(miktar, x,y,z, tur), nokta(out)})`. Aim: best target within 22° of the view centre, breath up to 75 m, fireball up to 280 m, weight by `onem` and angle, sticky 0.4 s. The dragon's head turns there (`d.bak`).
- Breath: gauge 6 s, refill 5 s after 0.6 s pause. Logic packets: 12 per second, 85 m/s + own speed, radius 0.8 to 4.5 m, life 0.75 s; hit ground: `Yangin.tutustur`; water: steam; buildings (wood 16/s, stone 4/s), machines 40/s, people burn at once.
- Fireball: 150 m/s, light homing on the locked target, blast radius 14 m; building 100, machine 100, thrown people. 3 charges.
- Building health: tower 250, wall 400, gate 300, house 60, boat 120, ship 600, ballista 60, catapult 80.
- Roar: 90 m ring: people cower 4 s, arrows in the air fall, ballistas lose aim, snow slides.
- Claws: contextual within 14 m and < 34 m/s: sheep/cow = +25 health, soldier / boulder / barrel = carry and throw with TOP (ballistic, barrel explodes), egg = mission.
- Player: 100 health, 5 s without damage then 4 per s back. Arrow 1.2, bolt 14 with push, burst barrel 10, giant bolt 28. Death = fall with fire dying, 2.5 s, back at the last checkpoint with everything destroyed staying destroyed.
- Every hit has a sound, a picture and a number in one table. Kills and ruins give "kor" (embers) that fly to the dragon; chains raise a multiplier for 4 s.
## 5. Enemies (`js/31-dusman.js`, `js/32-patron.js`)
- Archer squads (6-10, on walls, boats, ground): notice at 240 m, shoot volleys at 40-170 m every 3-4 s with visible arcs, panic when fire is within 12 m, run, jump off walls, burn.
- Wall ballista: range 420 m; cranks 1.2 s (sound), aiming line and glint 1.0 s, shoots with lead, 3.5 s reload; dodge by roll or hard turn; two crew.
- Catapult: burning barrel that bursts near the predicted place of the dragon (visible arc, warning ring).
- War boat: path on the water, small ballista plus archers, burns, breaks, sinks.
- Fairness: at most 2 ballistas and 2 squads may shoot in the same 1.5 s (tokens), never from behind the camera without a warning arc on the HUD, first shots of a fight always miss closely.
- Boss `gol` "Ejder Kıran": giant ballista on the keep roof. Phase 1: iron shields open only while it aims: burn the crew or hit the winch in that window; bolts with a chain: a hit drags the dragon towards the keep for 2 s (boost or roll breaks it). Phase 2 (half health): three-bolt fans, catapults join. End: winch explodes, slow motion, roof breaks, the egg cage hangs free in the smoke.
## 6. Mission engine (`js/33-gorev.js`) and maps (`js/34-bolumler.js`)
A map is data: sky, water, terrain, placements, groups, stages. A stage: `{ad, yazi (objective line), hedef (group or place), bitis: fn or {yok: 'grup'} | {yakin: ['yer', r]} | ..., gir(), cik(), kontrol: true (checkpoint), muzik, film}`. Marker with label and metres on the HUD for the current target, screen-edge arrow when it is outside the picture.
Mission `gol` "Altın Göl" (6-9 minutes for a new player):
0 Opening film (max 20 s, tap skips): ledge at golden hour, empty nest, one egg shell, boot prints; the mother lands, bends down; head up, roar rolls over the lake; she drops off the cliff, camera falls behind her: control without a cut.
1 "Suya in, gölü sıyır": skim the lake 3 s (teaches stick; fish jump, birds fly up).
2 "Devriye kayıklarını yak" (3 boats; teaches ALEV; first arrows, harmless).
3 Fly through the rock arch on the way (optional medal).
4 "Gözcü kulelerini yık" (2 towers with ballista and archers; teaches TOP and the dodge); one lights the signal fire, horns answer from the castle: film cut 3 s to the castle, its fires go up one by one.
5 "Kaleye saldır": 4 wall ballistas, 2 catapults in the camp, squads; distance line "KALEYE 420 m" on the way in.
6 "Kapıyı parçala".
7 Boss on the keep. 8 "Yumurtanı al" (claw), 9 "Yuvaya dön": golden calm flight home with the egg in the claws, music opens up; end film in the nest: the egg cracks, first hatchling, small flame, title card, stars.
Medals: under 6 minutes, whole fleet burned, arch flown through, no fall, village spared (villagers unharmed) or everything in ashes.
Free flight on every finished map: everything rebuilt, enemies at will, no goal. The user wants to simply fly and burn: this must be great and reachable after the first mission (and from the title right away as "Serbest uçuş" on `gol`).
## 7. Screen (`js/50-hud.js`), quiet and cinematic
Top left like in the user's picture: small amber label, under it the big number: "KALEYE" / "420 m"; next to it the objective line for 4 s when it changes. Top right: pause, five small egg shapes. Bottom centre: slim health line that appears only when it matters. Around ALEV: ring = gauge; TOP: three pips; HIZ: thin ring for the dodge. Reticle: thin broken ring on the soft target with its health as arc. Threat arc towards an aiming ballista (amber, then red, with sound). Damage: vignette from the side of the hit. Text at least 13 px, numbers tabular, only transform and opacity move. First-time hints as one short line next to the button that it is about, gone after the first use.
## 8. Menu (`js/51-menu.js`), save (`js/60-kayit.js`), states (`js/91-oyun.js`)
Title = living scene: the dragon on her ledge in the last light, breathing, looking over the lake, wind, sparks; "KIZIL KANAT", under it "Dokun ve uç". First touch opens sound and starts (first time straight into the mission; later the menu: Devam et, Sefer, Serbest uçuş, Yuva, Ayarlar). Sefer: five places with their egg. Yuva: hatchlings, colours of the dragon (kızıl, zümrüt, altın, buz, gece: unlocked by eggs and medals), upgrades bought with kor: Alev, Kor, Top, Pul (health), Kanat (speed, dodge), Kükreme, 3 steps each, felt strongly.
Settings: görüntü (otomatik, güzel, dengeli, akıcı), ses, müzik, hassasiyet, ters dikey, sol el, uçuş yardımı, ekran yönü, kaydı sil.
Save key `kizil-kanat`; same two stores as `../kan-ve-dolunay/js/47-kayit.js` (browser + account database), versioned, tolerant. Pause on hiding the page, on lost context, on rotation. Loading with a real picture and real progress.
## 9. Bots and tests
`atolye/bot.js` plays the whole mission through `KK.Girdi.bot` using only what a player can see; must finish from start to end without errors, stuck states, NaN, falling out of the world; time-lapse at any speed with `KK.Ana.elle` and `Dene.kare(n)`.
