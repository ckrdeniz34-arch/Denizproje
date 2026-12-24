# HIS.md – how it feels: control, camera, movement, fighting

One of three parts. World, campaign, rewards, story, sound and art direction belong to the other two; what this part needs from them is in 9.3.
In-game texts are Turkish and final unless marked "(kampanya)".

## 0. Ten decisions
1. **Three buttons at the start** (SALDIR, KAÇ, ZIPLA). A fourth comes at about 2:05, a fifth with the third region, and the ultimate button exists only while it is full. Target, sprint, vaulting and camera follow are automatic.
2. **Two bodies per side: one fights, one travels.** The vampire bursts into a bat swarm, the werewolf dives forward and lands as a great wolf. Both are a 180 ms action, never a menu.
3. **The vampire owns the air, the werewolf owns the ground.** Region to region takes both about 15-25 s, but the hands do something completely different.
4. **Opposite fighting loops.** Vampire "İç": weaken, step behind, bite, heal. Werewolf "Durma": lost health comes back only while you keep hitting.
5. **One timing skill for the whole game**: the amber arc on the ground turns white, press KAÇ.
6. **Moving is never punished**: no stamina, no fall damage, no drowning, no lost progress after a defeat.
7. **An enemy that is not on the screen may not attack.** (Portrait shows only 7 m of width in a fight.)
8. **Portrait is its own design, not a cropped landscape**: steeper camera, enemies queue along the long side of the screen.
9. **Petals instead of gore**: creatures of the castle burst into dark red rose petals and ash, creatures of the pack into white moonflower petals and silver sparks. Nobody lies dead on the ground.
10. **The ground answers you**: in enemy land your own flowers bloom in your footprints for 6 s.

### 0.1 How to read the numbers
- `clip a–b ×r` = play that clip from millisecond a to b at rate r. "Contact" = the moment the hand is fastest in the clip; all clip times were measured from the files, not guessed.
- Rig height 1.83 m. Vampire ×1.03, werewolf ×1.28 (about 2.0 m hunched), great wolf = `fox` rig ×1.20 (shoulder 1.3 m), pack wolf ×0.72.
- Use the in-place clips and move the body in code (the lunge has to stretch to the target). `-rm` clips are only the reference for how far and when: `sword-dash-rm` travels 3.1 m between 200 and 450 ms, `dodge-left-rm` 1.8 m between 70 and 530 ms, `hit-knockback-rm` 3.0 m in 600 ms.
- Heroes: full skeleton with layering, cape bones, head look-at. Near units: two blended clips plus tilt, scale, flash and look-at, which TEKNIK.md 8 measured as affordable for all 24; the ~40 far ones play one clip.
- To look at any clip as a strip of stick figures: `node sheet.mjs out.png human 10 <clip names>` in /tmp/claude-0/s/783266936784/scratchpad/kd_his_tools; `strike.mjs` prints contact times and reach.

### 0.2 Clip traps (seen when every candidate was looked at frame by frame)
| Clip | Truth | Do this |
|---|---|---|
| `crawl` | a soldier's crawl on the belly | never use it for the four-legged run; that is `fox/run` |
| `climb-wall` | climbs 0.4 m/s | the werewolf runs up walls with `wall-run` pitched 80° against the wall (natural speed 6.7 m/s at his size) |
| `strafe-left`, `strafe-right` | almost stepping on the spot | no strafing in the game; heroes face where they run and turn to the target when they strike |
| `sword-regular-b` | snaps back in its last 40 ms | cut at 500 ms |
| `land-three-point` | starts with 500 ms of falling | start at 500 ms |
| `glide` | hangs from two raised hands | pin the upper cape corners to the hands: the cape becomes bat wings |
| `fox/*` | no hit clip exists | wolves react with white flash + 12° tilt; knocked away = `fox/fall` |

## 1. Touch controls
### 1.1 The frame we live in
- Reference frames: portrait 390×680, landscape 760×330 (chat app bars eat the rest). Size from a `ResizeObserver` (TEKNIK.md 15); re-lay only when no finger is down, so a control never moves under a thumb.
- `html,body{position:fixed;inset:0;overflow:hidden;overscroll-behavior:none}`; canvas and controls `touch-action:none; user-select:none; -webkit-touch-callout:none`; `touchmove` cancelled with a non-passive listener. Pointer events with pointer capture; the buttons are circles we hit-test ourselves.
- Dead margins, because the phone's own gestures start there: 24 px left and right, 34 px bottom, or `env(safe-area-inset-*)` where that is larger (inside a frame it is often 0, so the fixed margin must be enough alone). No touch may START there; a finger may slide in.
- Nothing asks for a downward swipe that starts in the top quarter (it could pull the app's sheet).
- `pointercancel`, `blur`, `visibilitychange`: release all inputs and pause. Text: "Gece seni bekliyor." / "Devam etmek için dokun."

### 1.2 Where everything sits
Centre of each button, measured from the RIGHT / BOTTOM edge of the safe rectangle (24 px in from the sides, 34 px up from the bottom), then multiplied by u.

| Button | Portrait | Ø | Landscape | Ø | Visible |
|---|---|---|---|---|---|
| SALDIR (turns into ISIR / YERE SER / FIRLAT, or a hand with its word: DOKUN, OTUR…; hold 1 s) | 46 / 56 | 84 | 72 / 60 | 80 | always |
| KAÇ | 126 / 30 | 60 | 154 / 29 | 58 | always |
| ZIPLA | 36 / 148 | 66 | 42 / 145 | 62 | always |
| Güç 1: DİKEN / YER SARS | 122 / 108 | 54 | 154 / 105 | 54 | once learned |
| Güç 2: FIRTINA / KÜKRE | 102 / 178 | 54 | 122 / 177 | 54 | once learned |
| Ulti: KANLI AY / DOLUNAY | 32 / 232 | 62 | 42 / 224 | 60 | only while full, slides in with a heartbeat |
| Duraklat (from the screen edge, not scaled) | 32 / top 32 | 44 | 150 / top 32 | 44 | always |

- Scale: portrait `u = clamp(0.86, min(W/390, H/640), 1.15)`, landscape `u = clamp(0.80, H/330, 1.10)`. Checked on 9 frames from 320×540 to 915×380: smallest gap between two buttons 10 px, smallest touch target 62 px, nothing below the 34 px line, no overlap with the stick zone or the hero.
- Hit area = circle + 8 px; if two overlap the nearer centre wins. Pressed: scale 0.92 for 80 ms + ring pulse. Cool-down = dark sweep inside the button. The word stands under the icon for its first 10 uses, then only the icon.
- Positions never change. With no enemy within 14 m, SALDIR and the powers fade to 35 % and ZIPLA/KAÇ stay at 90 %. Setting "Solak" mirrors everything.
- Top left: health 150×10 px, below it the side's resource 110×6 px. Beside Duraklat the 3×3 board of SAVAS.md (54×54). The rest of the screen stays empty.

### 1.3 Left thumb: the floating stick
- Zone: portrait x 24 px → 48 % of W, y 44 % of H → H−34; landscape x 24 px → 42 % of W, y 30 % → H−34. A 25 % ghost ring waits at 104 px left / 134 px bottom (landscape 118 / 112) and shows where the thumb belongs.
- The base (Ø 112, knob Ø 48) appears under the finger but stays 80 px away from the left and 90 px from the bottom edge; the vector is measured from the touch point, so nothing jerks. Beyond 56 px the base trails behind the finger: the stick can never be lost.
- 0–8 px nothing, 8–30 px walk, 30–56 px run. 48 px or more for 0.6 s with no enemy ahead within 12 m = **automatic sprint**. Direction is camera-relative. Lifting the thumb = stop.
- **Rest for the thumb**: after 1.2 s of sprint a small lock appears 100 px above the base; slide onto it and let go, the hero keeps running and the right thumb steers. Any touch in the zone ends it. Shown once on the first long road: "Kilide sürükle, kendi koşsun."

### 1.4 Right thumb: buttons and the view
- Every free pixel outside the stick zone turns the view, also the gaps between the buttons.
- **The thumb never has to leave the buttons**: a press that starts on SALDIR, KAÇ or ZIPLA and slides more than 14 px turns the view while the button keeps doing its job. Outside fights SALDIR fires on release and only if the finger moved less than 14 px, so dragging on it is pure looking around.
- Speed: portrait 0.42°/px sideways, 0.26°/px up/down; landscape 0.30 / 0.22; ×1.5 above 900 px/s. Pitch from −12° (look up at the moon) to +55°. Setting "Kamera hızı" 50–200 %.
- Double tap on a free spot: the view swings behind the hero, or to the nearest enemy, in 350 ms.

### 1.5 What each thumb does at every moment
| Moment | Left | Right |
|---|---|---|
| Strolling | small push = walk | drag = look, ZIPLA |
| Travelling | full push (sprint starts by itself), slide to lock | tiny drags steer; ZIPLA = long jump; KAÇ = mist step / slide |
| Vampire in the air | steer | 2nd ZIPLA = double jump, hold = glide, 3rd ZIPLA = bats, SALDIR = plunge |
| Werewolf in the air | steer a little | SALDIR = plunge; ZIPLA at a wall = wall kick |
| Fight | push toward an enemy = choose it; otherwise position | hold SALDIR, tap KAÇ on white, powers when ready |
| Enemy reels | – | SALDIR has become ISIR / YERE SER / FIRLAT and pulses |
| Chest, lamp, stone within 2.5 m and no enemy within 12 m | – | SALDIR shows a hand |

Automatic: sprint, vaulting, wall run, choosing and facing the target, closing the distance, camera follow, opening the cape on long falls, picking things up, orders to allies. Never automatic (outside one-thumb mode): striking, KAÇ, jumping, powers. That is where the player feels it is him.

### 1.6 One-thumb mode ("Tek elle oyna")
- Offered once if in the first 90 s two fingers were never down together and SALDIR was pressed fewer than 5 times: "Tek elle mi oynuyorsun? Dövüşü kolaylaştırayım mı?" [Evet] [Böyle iyi]. Also in Ayarlar.
- Everything below the 44 % line becomes the stick zone, SALDIR, KAÇ and ZIPLA disappear. Drag = move. Tap (under 160 ms, under 12 px) = ZIPLA, further taps as usual. Flick (60 px or more in under 180 ms, then lift) = KAÇ in that direction. Second tap held = glide or charged leap.
- Combos and finishers run by themselves against the nearest enemy within 6 m; powers fire by themselves with 3 or more enemies within 6 m. Chests, lamps and stones answer after 0.5 s of standing beside them. Only the ultimate stays a button (62 px, on the thumb's side): the big moment remains the player's. Automatic camera turning ×1.8.

### 1.7 No accidental presses
- A touch belongs to what it started on until it is lifted; sliding onto a button never presses it. Ignore touches that start in the dead margins or whose contact radius is over 40 px (ball of the hand).
- The ultimate slides in 100 px away from SALDIR and accepts input only 250 ms later. Menus and reward cards ignore taps for their first 350 ms (the player is still hammering SALDIR). Duraklat needs down and up on itself with less than 10 px of movement.

### 1.8 Input timing and cancelling
Input buffer 220 ms, last press wins, KAÇ always wins. Jump forgiveness: 120 ms after leaving an edge, 150 ms before landing. From thumb to first changed pose: at most 2 frames.

| While in | Can be cut short by |
|---|---|
| Attack before contact | KAÇ at any time |
| Attack after contact | next attack from its "Next" time, KAÇ, ZIPLA; walking from its "End" time |
| Mist step / side leap | attack from 120 / 180 ms, ZIPLA from 160 ms |
| Power | KAÇ, once the effect has fired |
| Finisher, ultimate start | nothing (hero cannot be hurt) |
| Light hit taken | does not interrupt the hero at all |
| Heavy hit taken | 450 ms, KAÇ from 250 ms |
| Heavy landing, slide | everything at any time |

The frame blocks vibration even on Android (TEKNIK.md 17). Hits are carried by hit-stop, shake, a ring pulse on the button and a deep thump on the same frame.

## 2. Camera
### 2.1 Modes (all framings checked with real projections)
D = distance, P = height of the look-at point above the feet, down = pitch, V = vertical field of view, s = picture shifted down by s·H with `camera.setViewOffset(W,H,0,-s*H,W,H)`. Shifting puts the hero above the thumbs. For shapes in between (W/H 0.7 to 1.6) blend both columns with smoothstep.

| Mode | Portrait D / P / down / V / s | hero px, width seen | Landscape D / P / down / V / s | hero px, width seen |
|---|---|---|---|---|
| Keşif | 6.8 / 1.55 / 14° / 66° / .06 | 135, 5.1 m | 5.8 / 1.6 / 11° / 50° / .03 | 108, 12.5 m |
| Gölge koşusu (vampire sprint) | 7.6 / 1.5 / 11° / 72° / .07 | 93, 6.3 m | 6.2 / 1.5 / 9° / 56° / .04 | 76, 15.2 m |
| Dörtnala (great wolf) | 8.8 / 1.3 / 10° / 76° / .07 | 72, 7.9 m | 7.0 / 1.3 / 8° / 60° / .04 | 59, 18.6 m |
| Süzülme | 8.5 / 1.4 / 16° / 76° / .03 | 91, 7.6 m | 6.5 / 1.4 / 12° / 56° / .02 | 86, 15.9 m |
| Yarasa | 10 / 1.0 / 14° / 80° / .03 | 46, 9.6 m | 7.5 / 1.0 / 10° / 62° / .02 | 42, 20.8 m |
| Dövüş | 9.2 / 1.2 / 27° / 68° / .05 | 90, 7.1 m | 7.2 / 1.2 / 20° / 50° / .02 | 85, 15.5 m |
| Kalabalık (7+ enemies within 9 m) | 11.2 / 1.1 / 32° / 70° / .04 | 68, 9.0 m | 8.6 / 1.1 / 24° / 52° / .03 | 67, 19.3 m |
| Lider | 11.5 / 1.6 / 20° / 70° / .10 | 72, 9.2 m | 9.0 / 1.6 / 14° / 52° / .08 | 66, 20.2 m |
| Bitiriş (35° from the side) | 3.7 / 1.15 / 5° / 52° / 0 | 350, 2.1 m | 3.4 / 1.15 / 4° / 42° / 0 | 235, 6.0 m |
| Manzara (perch) | 14 / 2 / −4° / 62° / .16 | 77, 9.6 m | 11 / 2 / −3° / 46° / .14 | 67, 21.5 m |

### 2.2 Following
- Look drags are not smoothed. Position springs: 0.06 s sideways, 0.20 s vertical. A normal jump does not bounce the picture: ±0.5 m vertical dead zone while airborne below 2.8 m. Look-ahead 0.12 s × speed, at most 1.5 m. Pitch follows 35 % of the slope, at most 10°.
- Mode changes blend over 0.45 s, into a fight 0.6 s, out of it 1.2 s after no enemy is within 14 m. Short kicks: mist step +8° for 120 ms, leap start +8°, heavy landing −3° for 90 ms.
- **Automatic turning**: with δ = angle between view and running direction, turn at A·sin δ; A = 45°/s running, 55 sprint, 60 gallop, 75 bats; portrait ×1.15; nothing below 8°. Stops for 1.2 s after a manual drag, returns over 0.5 s. Running straight into the camera for 1.0 s turns it round at 120°/s.

### 2.3 Fights and lock-on
- Look-at point = hero ×1.0 + target ×0.45 + others within 8 m ×0.15 each (together max 0.45); shift limited to 1.4 m sideways / 2.6 m in depth (landscape 2.6 / 1.8).
- **Portrait: the camera wants to stand behind the hero on the line to the target**, so the pair is stacked on the long axis. **Landscape: 25° beside that line**, hero left, target right.
- It helps only if the target is more than 18° (landscape 30°) off centre: up to 110°/s, smoothed 0.35 s, same 1.2 s pause after a drag.
- Distance +0.35 m per enemy beyond the second within 9 m, up to "Kalabalık".
- Soft lock is always on: thin amber ring under the chosen enemy. Tapping an enemy (44 px around its chest) locks hard (ring gets four ticks); tapping again, 22 m distance or its death frees it; after a death the lock moves on if another is within 7 m. Leaders lock by themselves.

### 2.4 Walls, trees, terrain
- Sphere of 0.25 m from look-at point to camera against terrain and big solids. Pull in within 50 ms, go back out after 350 ms at 3 m/s. Never closer than 1.8 m; below 2.2 m the hero is dithered to 40 %. Always 0.6 m above the ground.
- Trunks, posts, banners, units never push the camera: within 1.2 m of the sight line they dither to 25 %. In Karaçam and inside walls D ×0.85.

### 2.5 Cinematic moments (any touch skips where marked)
| Moment | Length | Camera |
|---|---|---|
| Opening | 7.0 s, skip after 1 s | section 6 |
| First glide / first gallop | 1.2 s, control stays | swings 25° to the side, V +6° |
| Perfect dodge | 650 ms, control stays | V −6°, 2° roll, edges darken |
| Long finisher | 1.3 / 1.15 s | "Bitiriş" for the first one and every 4th; otherwise only 20 % closer |
| Ultimate | first 0.6 s | low in front of the hero, looking toward the moon: hero and moon in one picture, then wide |
| Last enemy of a region | 500 ms at 0.35 speed | V −5° |
| Land changes owner | 6.3 s, skip after 2.5 s | as in SAVAS.md: 26 m back, 14 m up, always toward north-north-west, moon on top, wave in the middle, hero below |
| Leader appears | 3.0 s, skip | from its feet upward, 40° V |

## 3. Movement
### 3.1 Ground numbers
| | Vampire | Werewolf |
|---|---|---|
| Walk | 1.4 m/s `walk-formal` ×1.8 | 1.5 m/s `walk-stealth` ×1.2 |
| Run | 5.0 m/s `jog` ×1.02, reached in 140 ms | 6.4 m/s `zombie-run` ×0.97 (leaning, claws forward), 180 ms |
| Sprint (automatic, free) | 9.5 m/s `run-stealth` ×1.0, +500 ms, cape flat, mist behind | 12.5 m/s great wolf `fox/run` ×1.3, 180 ms change + 700 ms |
| Stop | 120 ms; from sprint 220 ms, 1.0 m | 150 ms; from gallop 380 ms, 2.4 m skid with dust |
| Turning | 900°/s; sprint 320°/s | 720°/s; gallop 200°/s, leans 14°; about-turn = 250 ms skid |
| Jump | 2.6 m high, 860 ms, 8 m far in sprint; let go within 110 ms = 1.4 m hop | 3.2 m, 950 ms, 12 m far in gallop |
| Low walls to 1.2 m | vaulted automatically, `climbup-1m-rm` ×1.3, keeps 60 % speed | same |
| Slopes | to 42° full speed, to 55° 60 %, above: slides down 6 m/s | same, above 55°: wall run |

Gravity 24 m/s² rising, 34 falling, 32 m/s at most. Air control 20 / 10 m/s². Jump clips: `ninjajump-start` 60–200, then `jump-air` (vampire) or `ninjajump-idle` (werewolf), landing `jump-land` 0–820 ×1.6 or `ninjajump-land` 0–750 ×1.4.

### 3.2 Vampire in the air: "bas, bir daha bas, uç"
Hammering one button makes you fly, so nobody has to be told twice.
- **2nd press = double jump**: +3.2 m (5.8 m together, a village roof), `tumbling` ×3 as one somersault, 12 bats leave the cape.
- **Hold any press in the air = glide**: 11 m/s forward, sinks 2.0 m/s (5.5 m forward per 1 m of height), turns 110°/s. From 32 m up: 20 s, about 220 m. **The cape opens by itself** after 1.2 s of falling when more than 4 m above ground.
- **3rd press = bat swarm** (needs 20 % wing, otherwise it glides): 48 instanced bats and red mist, collision sphere 0.5 m. 17 m/s, holding ZIPLA climbs 5 m/s, letting go sinks 0.5 m/s, turns 160°/s, cannot be hurt.
  - Resource "Kanat": 6 s from full, refills in 4 s on the ground after 0.5 s. Shown only as a ring around ZIPLA. One full wing + the glide that follows ≈ 300 m = one region. Empty: glide starts by itself; first time "Kanatların yoruldu. Yere in, dinlensin."
  - SALDIR turns back into a plunge, KAÇ turns back at once. Ceiling 90 m above ground.
- **Sis Adımı (KAÇ)**: 5 m in 160 ms, untouchable for 200 ms, passes through enemies, railings and gates. Two charges (two dots on the button), 1.8 s each. Once per jump also in the air.

### 3.3 Werewolf on the ground: "hiç durma"
- **Drop to four legs**: `roll-rm` 60–260 ×1.1; from 110 to 180 ms dither over to `fox/run` at 0 ms with both chest bones on the same point, then ease the offset out in 200 ms. Tested as overlay: heads, chests and forelimbs coincide, the hindquarters do not, so 14 fur tufts and a ring of silver mist cover the rear for those 70 ms. Growl. Back up: `fox/sneak` pose → `zombie-idle` → `zombie-idle-2` in 290 ms, control never blocked. A stop shorter than 0.5 s does not change back.
- **Weaving through trees**: 5 m look-ahead; a trunk within 22° of the path pushes sideways up to 4 m/s. He slides off, never stops dead. (The vampire's sprint and the bats get the same help.)
- **Tap ZIPLA = jump, hold = charged leap** ("Sıçrayış"): crouch at once (`zombie-idle`), after 180 ms a ring on the ground grows from 8 m to 22 m within 0.7 s; the stick moves it; it snaps to an enemy within 3.5 m. Release: `flying-forward-super` along the flight path, 2.6–6 m high, 0.86–1.30 s; landing `land-three-point` 500–1000. From an 18 m cliff: 33 m. Sliding the thumb 60 px off the button cancels.
- **Wall run**: running at a wall higher than 1.2 m within 50° of head-on starts `wall-run` ×1.05 upward, 7 m/s for 1.3 s = 9 m, over the top with `climbup-1m-rm`. ZIPLA on the wall = kick: 9 m/s away, 2.4 m up. Three kicks between two walls without touching ground.
- **Slide (KAÇ in gallop)**: `slide-start` 130–530, `slide`, `slide-exit`. Starts at 14 m/s: 10 m on the flat, 23 m on 12°, as long as the hill lasts from 20° (up to 18 m/s). Goes under 1.1 m, bowls small enemies over (10 damage).
- **Side leap (KAÇ otherwise)**: 3.8 m in 280 ms, `dodge-left-rm`/`dodge-right-rm`/`dodge-back-rm` 30–530 ×1.8, untouchable 0–280 ms, 0.55 s cool-down, small enemies are shoved 1.5 m.

### 3.4 Shared rules
- **Water**: the vampire walks over the lake on mist (`levitate-idle` standing, `run-stealth` running, rings on the water, moon under his feet). The werewolf swims as the great wolf, `fox/swim` ×1.6, 5 m/s, can jump out 2.5 m, and shakes himself dry (`fox/shake-off` 1600–2600) if he stands still on the shore. No drowning; enemies stop at 0.6 m depth.
- **Falling**: no damage. Impact above 18 m/s = `land-three-point` with a shock ring: werewolf 4 m, 24 damage; vampire 2.5 m, 12. Falling is an attack.
- **Own land helps**: vampire's wing lasts 7.5 s and refills in 2.7 s; werewolf gallops 14 m/s and heals twice as fast outside fights. Enemy land has no penalty.

## 4. Fighting
### 4.1 Aiming for the player
- Score on every press (and every 250 ms while held): (1 − distance/9 m) + 0.9·cos(angle to stick, or to facing if the stick rests) + 0.35 current target + 0.30 reeling + 0.25 winding up − 0.5 behind the camera. Highest wins.
- **Lunge**: the hero turns within 80 ms and travels to striking distance during start-up: vampire up to 3.4 m (beyond 1.6 m as a streak of mist), werewolf up to 2.8 m (as a hop). +20 ms start-up per metre beyond 1.6 m. This one rule makes hitting on a phone easy.
- Holding SALDIR repeats the string at exactly the speed of perfect tapping.

### 4.2 Strings (ms from the press; reach to the target's centre)
| Hit | Clip | Contact | Active | Next | End | Reach, arc, max targets | Dmg | Denge | Hit-stop | Push | Shake |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | `sword-regular-a` 100–417 ×1.35 | 98 | 75–150 | 205 | 235 | 2.3 m, 110°, 3 | 12 | 9 | 45 | 0.4 m | 3 cm |
| V2 | `sword-regular-b` 40–500 ×1.30 | 162 | 140–215 | 285 | 354 | 2.3 m, 110°, 3 | 12 | 9 | 45 | 0.4 m | 3 cm |
| V3 | `sword-regular-c` 330–1000 ×1.35 | 237 | 215–300 | 430 | 496 | 2.7 m, 75°, 3 | 18 | 14 | 60 | 0.9 m | 5 cm |
| V4 "Geç kalan kesik" | `sword-dash-rm` 40–200 ×0.9, 200–420 ×1.2 | dash 178–361 | cut bursts at 435 | 700 | 700 | 4.2 × 1.4 m lane, 6 | 30 | 22 | 110 | 1.6 m | 9 cm |
| W1 | `melee-hook` 90–458 ×1.0 | 143 | 110–205 | 300 | 368 | 2.5 m, 140°, 3 | 16 | 14 | 70 | 0.9 m | 6 cm |
| W2 | same, mirrored left/right at build time | 143 | 110–205 | 300 | 368 | 2.5 m, 140°, 3 | 16 | 14 | 70 | 0.9 m | 6 cm |
| W3 | `overhandthrow` 100–290 ×0.85, 290–900 ×1.1 | 301 | 280–360 | 780 | 780 | 2.8 m, 120°, 4 | 32 | 30 | 120 | 2.6 m, knocks down | 14 cm |

- The vampire fights with a blade of blood that grows out of mist on the first hit and melts 3 s after the last: no sheathing, and the longest reach of the two. **V4 is the signature**: he dashes through everything, 75 ms of silence with his back to them, then red lines open on all of them at once.
- The werewolf uses bare claws, both arms, wide and heavy. W3 breaks any guard. His first blow is 45 ms slower than the vampire's on purpose: weight. Swing sound, growl and the first changed pose come in the frame of the touch.
- If SALDIR is let go, recover with `sword-regular-a-rec`, `sword-regular-b-rec` or `melee-hook-rec` ×1.5, blendable into walking from the first frame. The string survives a 600 ms pause and a dodge.
- Data shape: `{id:'V3',clip:'sword-regular-c',seg:[330,1000],rate:1.35,hit:237,on:[215,300],next:430,end:496,reach:2.7,arc:75,max:3,dmg:18,poise:14,stop:60,push:.9,shake:.05}`

### 4.3 Attacks that grow out of movement
| Attack | How | Numbers |
|---|---|---|
| Vampire sprint cut | SALDIR in sprint, `sword-dash-rm` 120–700 ×1.2 | contact 70–280 ms, 5.0 m lane, 26 dmg, 20 denge |
| Great wolf pounce | SALDIR in gallop, `fox/jump` 472–1181 in 550 ms, changes body in the air | 4–9 m, 1.8 m circle, 30 dmg, 30 denge, knocks down |
| Plunge, both | SALDIR in the air, `jump-attack` held at 1100, on impact 1283–1600 | falls 26 m/s; V 28 dmg in 2.6 m; W 34 dmg in 3.2 m |
| Sıçrayış landing | release of the charged leap | 20→45 dmg, 25→70 denge, 3→5 m, small ones fly |

### 4.4 KAÇ and "Tam zamanında"
- Direction = stick. Stick at rest: the vampire steps THROUGH the attacker and stands behind it, the werewolf leaps to the freer side; from a violet circle both go straight outward.
- The arc on the ground is white during the last 200 ms before contact, with a short glass "tink" at the start. Pressing in that time = perfect. Pressing earlier still saves you (you leave the reach), only without the reward.
- Reward: everyone but the hero at 0.25 speed for 650 ms, music dips, and for 1.0 s the next SALDIR is special:
  - Vampire: **free bite**, no stagger needed (small ones a sip, fighters and casters the long bite, heavies V4 in the back ×2). +8 Kan.
  - Werewolf: **Karşı Pençe**, 6 m lunge, ×2 damage and denge, knocks down everything except heavies. +10 Öfke.

### 4.5 Stagger and finishers
- Every enemy has "Denge" (thin white line under its health bar). At 0 it reels for 2.6 s with `dizzy` (wolves: `fox/sneak`, trembling), SALDIR changes and pulses, reach 3.6 m. Denge refills 12/s after 3 s without a hit. The hero cannot be hurt during a finisher and 200 ms after.

| Finisher | On | Staging | Effect |
|---|---|---|---|
| Vampire **Isırık** 1.30 s | fighter, caster, heavy | he appears 0.46 m behind the victim, `consume` 290–1290 with the left arm over its shoulder, head and neck bent 35° forward; victim `idle-hurt` 0.75 s, then `death-a` from 1750 sinking to its knees. The cape closes around both and hides the contact; a ribbon of blood breaks into petals | heals 25 %, +14 Kan |
| Vampire **Yudum** 0.55 s | small ones, wolves | a mist step through the victim; it turns into petals that stream into him | heals 10 %, +6 Kan |
| Werewolf **Yere Ser** 1.15 s | fighter, caster, heavy | victim `hit-knockback` onto its back; he lands level with its knees (`jump-attack` 900–1283), two claws (`zombie-scratch` 480–760, second mirrored), both fists (`attack-ground-pound` 450–700), dust ring | heals 8 %, +14 Öfke, 4 m ring: 14 dmg, 30 denge, knocks down |
| Werewolf **Fırlat** 0.52 s | small ones | grabs and throws it (`overhandthrow` 140–700; victim `tumbling`) into the thickest group within 9 m | 20 dmg and knock-down to up to 3, +6 Öfke |

Heavies lose 35 % of full health and stand up again; everyone else is finished. Overlay test of both long ones: the poses read clearly from the side.

### 4.6 Powers (never write "Kızıl Ay": it reads as the aid organisation Kızılay; "Kanlı Ay" is the natural word)
| Power | Clip and start-up | Effect | Cool-down |
|---|---|---|---|
| V **Kan Dikenleri** (DİKEN) | `spell-simple-enter` 200–440 ×1.1, `spell-simple-shoot`; 220 ms | 9 blood thorns race 10 m forward in 320 ms, 2.4 m wide, up to 5 enemies: 28 dmg, 40 denge, small ones and fighters hang 1.6 m high for 0.9 s (`freefall`) | 8 s |
| V **Yarasa Fırtınası** (FIRTINA) | `power-burst` 400–935 ×1.6; 335 ms | 70 bats circle 4.5 m around him for 5 s and move with him: every 0.5 s 6 dmg to up to 5 enemies, +1.5 health each; swallows spears | 15 s |
| V ultimate **Kanlı Ay** (100 Kan) | `levitate-entrance`, 2.2 m above ground, 3.4 s, cannot be hurt | the moon turns blood red, up to 12 enemies within 14 m are lifted (heavies kneel, `tired-kneeling`), streams of blood flow to him: 8 × 8 dmg, then a burst of 46; +9 health per enemy; he drifts with the stick at 2 m/s | – |
| W **Yer Sarsan** (YER SARS) | `attack-ground-pound` 250–690 ×1.25; 350 ms | a crack runs 9 m in a 70° cone within 350 ms, stones jump up; up to 5: 34 dmg, 55 denge, small ones fly 2 m, breaks guards | 9 s |
| W **Kükreyiş** (KÜKRE) | `zombie-yell` 800–1900 ×1.7; 300 ms | 8 m: pushed 2.5 m, all but heavies stunned 1.2 s; three see-through silver wolves fight for 9 s (8 dmg every 1.1 s each) | 16 s |
| W ultimate **Dolunay** (100 Öfke) | `power-burst` 900–2300 ×1.4; 1.0 s | the moon flares white, he grows ×1.22 for 10 s: damage ×1.6, speed ×1.25, takes 40 % less, cannot be staggered, every 3rd hit sends a 7 m claw wave (18 dmg); ends with a slam, 40 dmg in 6 m | – |

### 4.7 Two loops
| | Vampire: "İç" | Werewolf: "Durma" |
|---|---|---|
| Health | 190 | 230 |
| Healing in a fight | only blood: bites, +4 per kill (red drops fly to him from 5 m), bats | damage taken stays pale on the bar for 4 s; every enemy he hits brings back 12 % of the pale part |
| Outside | 5 %/s, but only up to 60 % | 6 %/s up to 100 % |
| Resource | Kan: +1.2 per enemy hit, +14 bite, +8 perfect; never fades | Öfke: +1.1 per enemy hit, +0.2 per damage taken, +14 finisher, +10 perfect; −3/s after 4 s without a hit |
| Passive | – | up to +12 % attack speed at full Öfke; fur tips glow, a drum layer joins the music |
| Between waves (2 s, no enemy within 20 m) | +12 % health | +12 % health |
| What it teaches | pick a victim, open it, vanish | stay in the middle and never step back |

### 4.8 Reading the enemy
- Every attack paints its true shape on the ground: a fill grows from 0 to 100 %, white rim in the last 200 ms, contact at 100 %. **Amber #FFC94A, single rim** = can be broken off by emptying its denge. **Violet #B56BFF, double rim** = cannot be stopped, get out. Both colours stay readable on crimson and on silver land, the double rim works without colour. While a violet one runs near the hero the camera goes 1.5 m further back.
- Same moment on the body: eyes and weapon glow; wind-up clips are stretched, strikes play at full speed (5.3).
- An attack may only start when the attacker is on screen with an 8 % margin. If the player turns so that one comes into view, at least 300 ms of warning remain.

### 4.9 Battle director
- **Strike permits**: 1 in the lesson, 2 from the first region; 3 for the werewolf from his third region and for the vampire from his seventh. Heavies take 2. Ranged units share one separate permit. 0.4–0.9 s between two grants, two impacts never closer than 450 ms, and 900 ms of peace after the hero was hit.
- Rings around the hero: attackers 1.6–2.4 m; waiting 3.2–3.6 m (landscape to 4.5), max 6, slowly circling at 1.2 m/s; the rest 6–9 m, duelling with allies. Portrait fills places in front (weight 1.0) and behind (0.8) before the sides (0.35).
- Enemies notice the hero at 18 m; the first blow on one who has not noticed does ×1.5 (values in SAVAS.md). Waiting ones look alive: `zombie-yell`, `fox/howl`, `cheer-one-arms`. No feints: they only confuse.
- At most 14 living enemies near the hero, the next wave comes when 3 are left. New ones run in from at least 18 m off screen; 1.5 s before that a howl or horn and a glow at the screen edge.

### 4.10 What a hit feels like
- Hit-stop freezes only hero and victims, never the world. White flash 60 ms, squash 8 %, tilt 12° away from the blow, 10–16 petals in the direction of the strike.
- Small and fighter: `hit-chest` / `hit-head` in turn. Hard hit: `hit-knockback`, 500 ms on the ground, `laytoidle` ×1.6. Heavies only flash until their denge breaks. End: `death-d` ×1.4, from the front `death-b`, thrown `death-c`, wolves `fox/death`; 0.6 s later they dissolve within 0.9 s into petals that drift with the wind. Wolves become silver moths that fly toward the moon.
- Hero hit: screen edge 250 ms in the enemy's colour, the bar shakes. Below 30 % health the picture loses 35 % of its colour and a heartbeat starts (no red overlay: red is a land colour).
- No damage numbers. Health bars (48×5 px) only on the current target and those hit in the last 3 s, at most 6.

### 4.11 Allies: alive, useful, never in the way
- 4 in the first region, 6 later, 8 at the end; about 3 small ones per fighter.
- 35 % damage, never on the hero's target, and they leave the last 15 % of health to the player. They keep out of a 2.5 m wedge in front of him and are pushed aside softly, he never bumps into them.
- Each binds at most one enemy in a duel 5–9 m away: this is what makes the picture a war. Pairs beyond 25 m are only theatre (the ~40 simple ones).
- Beaten allies kneel (`tired-kneeling`) and rise after 8 s or when the hero comes within 3 m. If he falls below 30 % health, the two nearest attackers turn to allies for 3 s (every 30 s at most).
- After a long finisher the two nearest cheer: `cheer-one-arms`, or `fox/howl`.

### 4.12 Defeat, difficulty, and what the simulation says
- Health 0: 2.5 s, "Gece seni bırakmaz." / "Sürü seni bırakmaz.", back at the edge of the fight with 60 % health (the exact place is in SAVAS.md 2). Dead enemies stay dead, wounded ones stay wounded. Each defeat lowers enemy damage by 15 % (at most 45 %) until the region is taken; the game does not mention it.
- "Rahat": damage ×0.7, white phase 280 ms. "Normal": as written. "Zor": ×1.3, 140 ms, one more permit.
- 240 simulated fights per case. A simplified model, good for balance between the sides, no substitute for playing: beginner = 58 % of blows connect, 30 % of attacks dodged; average = 70 % and 55 %.

| Fight | Vampire beginner / average | Werewolf beginner / average |
|---|---|---|
| First region (enemy damage ×0.55 vampire, ×0.70 werewolf) | wins 100 / 100 %, lowest health 66 / 88 % | 100 / 100 %, 79 / 88 % |
| Middle region | 85 / 100 %, 45 / 72 % | 100 / 100 %, 55 / 77 % |
| Late region with upgrades | 74 / 100 %, 32 / 66 % | 100 / 100 %, 62 / 79 % |
| Late region after two defeats | 98 / 100 % | 100 / 100 % |
| Someone who NEVER presses KAÇ and hits badly | first 100 %, middle 67 % (98 % after three), late 58 % (100 % after three) | 100 % everywhere |

Pure fighting lasts about 33 / 48 / 65 s for an average player; with running and waves plan 60 / 90 / 120 s. Each middle region gives about 5 finishers and 1 ultimate. The vampire is the harder side on purpose; say so at the choice: "VAMPİR – Uçar, süzülür, kan içer. Ustalık ister." / "KURT ADAM – Koşar, sıçrar, durmadan vurur. Başlaması kolay."

## 5. The two armies
Four brains (small, fighter, ranged, heavy), eight bodies. "Kızıl Muhafız" is avoided: it is the Turkish name of a political militia.

### 5.1 Who they are
| Unit (scale) | Role | Can / Denge | Moves | Character | Weakness |
|---|---|---|---|---|---|
| **Orman Kurdu** (fox ×0.72) | small, pack | 40 / 20 | `fox/run` 8.5 m/s, circles `fox/trot` 2.4 | comes in 4–6, two always run around the side, one howls first | lies open 0.9 s after a missed leap; wide blows |
| **Pençeli** (×1.10) | fighter | 150 / 64 | `zombie-run` 5.8 | young werewolf, never guards, always attacks twice | greedy: easiest perfect dodge in the game |
| **Mızrakçı** (×1.0) | ranged | 70 / 24 | `polearm-run` 4.6, retreats with `walk-backwards` | hunter in a pelt, keeps 10–16 m away, looks for high ground | helpless within 3 m; his line stops following 250 ms before the throw |
| **Kayasırt** (×1.62, 3 m) | heavy | 480 / 170 | `walk-large` 1.6, charge 9 | moss and stone on his back, charges in a straight line | lure the charge into a tree or wall: reels at once |
| **Solgun** (×0.97) | small, crowd | 32 / 14 | `zombie-run` 5.2, circles `zombie-walk` | pale hooded servant, comes in 5–8, brave only in a group | everything sends him flying |
| **Kale Muhafızı** (×1.05) | fighter | 170 / 80 | `polearm-run` 3.8 | halberd and plate; frontal light blows do 30 % damage, 45 % denge (`weapon-block` 180–940) | W3, powers, leap and plunge break the guard (`idle-shield-break`); open from behind |
| **Kan Cadısı** (×1.0) | ranged, helper | 75 / 24 | `levitate-idle`, floats 3.2 | ties a red thread to a friend: 40 shield for 8 s; within 3 m she bursts into bats and appears 8 m away (every 7 s) | stands still 1.2 s after reappearing: charged leap |
| **Gulyabani** (×1.70, 3.1 m) | heavy | 520 / 190 | `zombie-walk-2` 1.5, turns 90°/s | old giant of the castle, grabs a Solgun and throws him | run behind him; hit him while he holds the Solgun: he drops him and reels |

### 5.2 Health never grows with the campaign
Late regions mix more and nastier units instead; the strings keep their rhythm (small one = 3 vampire or 2 werewolf hits, always). Only enemy damage scales, and slowly.

### 5.3 Attacks: wind-up segment → stretched to, strike segment → plays in (all ms)
Pause between two attacks of one unit: small 1.5–2.6 s, fighter 1.3–2.3, ranged 2.4–3.4, heavy 1.6–2.6.

| Unit | Attack | Wind-up | Strike | Contact | Shape | Dmg | Open after |
|---|---|---|---|---|---|---|---|
| Orman Kurdu | Kapma | `fox/bite` 0–117 → 350 | 117–267 → 150 | 500 | 1.9 m, 60° | 9 | 600 |
| | Atlayış, from 3–5.5 m | `fox/sneak` 0–400 → 650 | `fox/jump` 236–1417 → 500 | 650–1150 | lane 5.5 × 1.2 m | 13 | 900 |
| Pençeli | Çifte pençe | `melee-hook` 0–170 → 480 | 170–250 → 70, then mirrored | 550 and 930 | 2.3 m, 100° | 12 + 12 | 700 |
| | Sıçrayan pençe, from 3–5 m | `zombie-scratch` 0–480 → 680 | 480–583 → 70 | 750 | lane 5 m, 1.4 m | 22 | 900 |
| Mızrakçı | Mızrak | `spear-throw` 0–430 → 800 | 430–600 → 150 | 950, flies 26 m/s | line 18 m | 15 | 800 |
| | Dürtme, under 3 m | `spear-thrust` 0–260 → 490 | 260–417 → 110 | 600 | 2.6 m lane | 12 | 700 |
| Kayasırt | Yer döven (violet) | `attack-ground-pound` 0–420 → 900 | 420–690 → 200 | 1100 | circle 4.2 m | 34 | 1100 |
| | Koçbaşı (violet) | `zombie-yell` 800–1500 → 950 | `zombie-run` ×1.07, 12 m | from 950 | lane 12 × 2 m | 28 | 1300 |
| | Süpürme | `two-handed-horizontal-swing` 0–380 → 640 | 380–540 → 110 | 750 | 2.8 m, 160° | 22 | 900 |
| Solgun | Hançer | `dagger-stab` 0–380 → 410 | 380–490 → 90 | 500 | 1.8 m, 50° | 12 | 700 |
| | Tırmık | `zombie-scratch` 0–480 → 530 | 480–583 → 70 | 600 | 3.0 m, 60° | 15 | 800 |
| Kale Muhafızı | Dürtüş | `spear-thrust` 0–260 → 540 | 260–417 → 110 | 650 | 3.1 m lane | 22 | 800 |
| | Savuruş | `two-handed-horizontal-swing` 0–380 → 740 | 380–540 → 110 | 850 | 2.9 m, 180° | 30 | 900 |
| Kan Cadısı | Kan küreleri | `spell-simple-enter` 0–440 → 700 | `spell-simple-shoot` 0–150 → 150 | 850 | 3 orbs, 9 m/s, turn 60°/s; a claw or blade pops them | 7 each | 900 |
| | Kan bağı | `power-burst` 400–935 → 900 | – | 900 | thread to a friend within 12 m | – | 1200 |
| Gulyabani | Balyoz (violet) | `two-handed-overhead-slam` 0–600 → 1000 | 600–780 → 150 | 1150 | 2.6 m circle, 2 m ahead | 46 | 1200 |
| | Solgun fırlatma, 6–16 m; any hit stops it | grab `chest-open` 296–593, `overhandthrow` 0–290 → 970 | 290–375 → 80 | 1050 + 600 flight | 2 m circle | 30 | 1100 |

### 5.4 Encounter sizes (S small, F fighter, R ranged, H heavy); the exact groups per region are in SAVAS.md
| | Against the pack | Against the castle |
|---|---|---|
| Patrol on the road | 5S+1F | 7S+1F |
| First region | 5S / 5S+1F / 5S+2F | 7S / 6S+1F / 7S+2F |
| Middle region | 8S / 6S+3F+1R / 6S+3F+2R+1H | 10S / 8S+3F+1R / 8S+3F+2R+1H |
| Late region | 8S+3F / 5S+5F+2R / 6S+2F+2R+2H | 10S+3F / 7S+5F+2R / 8S+2F+2R+2H |

### 5.5 Silver hunters: no
A third party costs two more bodies, clip sets and brains (a quarter of the unit budget) and has no land colour, so it blurs the one idea that makes this game special. Surprise on the road comes from patrols and from watching the two armies fight each other.

### 5.6 What fighting guarantees to a leader fight
Same amber/violet language and the same white 200 ms. Leader denge 420; each break = one finisher worth 35 % of the current phase. "Lider" camera, automatic lock, at most 4 small helpers at a time, flat arena of 18 m radius, 3 to 5 minutes.

## 6. The first five minutes
Hint rules: one line, at most 9 words, 20 px, at 30 % of the screen height, the matching button pulses. A hint appears only if the player has not done the thing by himself within 1.2 s, vanishes the moment he does it, never blocks, comes at most twice. No "Tamam" button anywhere.

### 6.1 Vampire
| Time | What happens | Text |
|---|---|---|
| 0:00 | Castle terrace (0,−360). Camera south-south-east of him: his silhouette with moving cape, behind him Kızılkale, behind it the huge moon | "Yüz yıl uyudun." (kampanya) |
| 0:03 | The camera swings 160° around him, the whole silver valley opens to the south, the lake shines | "Uyandığında vadi kurtların olmuştu." (kampanya) |
| 0:07 | Control. 30 m of terrace; red lamps light up one by one as he passes, each with one note; a knee-high wall is vaulted by itself | "Sol başparmağını sürükle, yürü." |
| 0:17 | Broken parapet, 40 bats shoot up from below | "Atla. Havadayken ZIPLA'ya basılı tut." |
| 0:18 | **Vay be 1.** The cape opens (alone after 1.2 s if he does not hold), the main theme starts on exactly that frame. 15 s glide over the gorge; three bat flocks lie 6 m left and right of the line and teach steering, each one passed = petals and a note. This one glide is guided: the sink rate is solved so that it ends exactly on the bridge, too short and too long are impossible | – |
| 0:34 | Lands on Taşköprü (0,−215) on one knee, ring of petals. Three Orman Kurdu (60 % health) 18 m ahead raise their heads | "SALDIR'a basılı tut." |
| 0:44 | The second wolf crouches, the arc fills. On white the world stands still (up to 4 s) until he presses: always perfect | "Yerdeki ışık beyazladı. KAÇ!" |
| 0:47 | **Vay be 2.** Slow motion, he stands behind it, first bite with camera, health fills | "Şimdi vur, ısırırsın." |
| 0:58 | Howls from the south. Three Solgun and one Kale Muhafızı come out of mist beside him | "Yalnız değilsin." |
| 1:00 | Waves 5S / 5S+1F / 5S+2F. At the first reeling Pençeli: | "Sersemledi. ISIR!" |
| 1:40 | Kan (×3 in this fight) is full, the button slides in. **Vay be 3**: the moon turns red, everything on the bridge floats | "Kan doldu. KANLI AY'a bas." |
| 1:55 | Last one in slow motion. **Vay be 4**: crimson runs from his feet over the bridge, roses climb the railings, the river mist turns red | "Taşköprü artık senin." |
| 2:05 | First power. Four wolves run at him in one line | "DİKEN: önündekileri havaya kaldırır." |
| 2:25 | A column of bats rises beside the bridge, because the land is his now | "ZIPLA, ZIPLA, bir daha ZIPLA!" |
| 2:28 | He is a bat swarm | "Basılı tut, yüksel." |
| 2:45 | Two flocks leave: west to Gül Bahçesi, east to Eski Mezarlık. His choice | "Yarasalar iki yol biliyor. Seç." |
| 3:00 | Patrol 5S+1F below the route, may be ignored. Only if he flies above it: | "Yukarıdan SALDIR, üstlerine çakıl." |
| 3:20–5:00 | First region of his own choice, no more hints | – |

### 6.2 Werewolf
| Time | What happens | Text |
|---|---|---|
| 0:00 | Aytaşı ring (0,372). The great wolf sits on the middle stone, black in front of the huge moon (camera looks north-north-west), and howls, `fox/howl` 300–2300; the runes light up one after another, the pack answers | "Ay seni yine çağırdı." (kampanya) |
| 0:03 | He jumps down and rises onto two legs in front of a low camera | "Bu kez av için değil. Toprağın için." (kampanya) |
| 0:07 | Control, camera behind him | "Sol başparmağını sürükle, yürü." |
| 0:12 | **Vay be 1.** He dives and gallops. Drums join, two pack wolves run 3 m beside him, fireflies and rune stones fly past, 90 m of forest path north | "Sonuna kadar it, dört ayak üstünde koş." |
| 0:18 | Fallen trunk, 1.1 m (vaulted by itself if he does nothing), the pack leaps with him | "ZIPLA" |
| 0:22 | Cliff beside the waterfall (−15,300); he brakes by himself. 18 m below: five Solgun around a red lamp in the mist | "ZIPLA'ya basılı tut, halkayı üstlerine getir, bırak." |
| 0:28 | **Vay be 2.** 30 m leap, lands in the middle, the ground cracks, all five fly | – |
| 0:32 | Two of them get up, three more come | "SALDIR'a basılı tut." |
| 0:44 | One lifts his dagger, the arc fills, the world stands still on white | "Yerdeki ışık beyazladı. KAÇ!" |
| 0:47 | Karşı Pençe, double force | "Şimdi vur, iki kat acıtır." |
| 0:58 | Horn from the wood. Three Orman Kurdu and one Pençeli jump down the cliff | "Sürü yanında." |
| 1:00 | Waves 7S / 6S+1F / 7S+2F. If a guard blocks twice: / first reeling one: | "Önünü koruyor. Üçüncü pençe kırar." / "Sersemledi. YERE SER!" or "Sersemledi. FIRLAT!" |
| 1:40 | Öfke (×3 in this fight) is full. **Vay be 3**: the moon flares white, he grows, enemies back away | "Öfken doldu. DOLUNAY'a bas." |
| 1:55 | **Vay be 4**: silver runs from his paws, the red mist lifts, black trees turn into green pines, moonflowers open | "Karaçam artık sürünün." |
| 2:05 | First power. Eight Solgun storm up in one heap | "YER SARS: önündekileri yere serer." |
| 2:25 | An 8 m rock wall at the north end of the clearing | "Duvara koş, tırmanırsın." |
| 2:35 | From the top: Gümüşgöl under the moon. If he stands still he sits down and howls; answers from west and east | "Sürü iki yerden uludu. Seç." |
| 2:45–3:20 | Gallop to Değirmentepe or Eski Maden (about 22 s); patrol 7S+1F on the way | – |
| 3:20–5:00 | First region of his own choice, no more hints | – |

Later hints, each once: first long hill in gallop "KAÇ: tepeden aşağı kay."; second power "FIRTINA: yarasalar etrafını sarar." / "KÜKRE: sürünün ruhları gelir."; first long road: the lock from 1.3.

## 7. Why moving around is fun with nothing to do
1. **İz**: a 128×128 texture covering 64×64 m that travels with the hero and fades. One texture, three jobs: bends the grass, parts the mist, and in enemy land lets your flowers bloom in your steps for 6 s. You literally draw on the enemy's map.
2. **Speed you can hear**: wind louder with speed, a drum layer above 9 m/s, view +10–14°, soft streaks at the edge after 4 s at full speed. The gallop beats in time with the drums (417 ms per stride).
3. **Akış**: every different move within 1.2 s of the last one (jump, glide, bats, plunge, mist step / gallop, slide, leap, wall run, kick) adds +6 % speed, up to +30 %, and one higher note. Standing still ends it. No score, no text; you simply notice that beautiful running is faster.
4. **Land that carries you**: every region you own gets one launcher. Vampire: "yarasa sütunu", a column of bats that lifts him 45 m at 14 m/s. Werewolf: "ay yolu", 60–120 m of glowing moonflowers; galloping on it gives 16 m/s until 5 s after leaving. Taking land visibly makes travelling better.
5. **Water**: over the moonlit lake on foot, or swimming through it and shaking the drops off.
6. **Places to sit**: tower tops, the mill, the watchtower, standing stones. Within 1.5 m the hero settles by himself (`crouch-idle`, great wolf `fox/sit`), "Manzara" camera with the moon. Stepping off = the best jump in the valley.
7. **Waiting is an answer**: 4 s without input and the vampire's bats circle and stream toward the nearest open task; the great wolf howls and a howl answers from there. A signpost without a minimap arrow.
8. **Things that give way**: fences, haystacks, jars, crates burst when a galloping wolf or a plunging vampire hits them, without slowing him. One instanced debris system, sound does the rest.

## 8. Hero clip map (what is not named above)
| State | Vampire | Werewolf |
|---|---|---|
| Standing | `idle-subtle`, after 6 s `idle-foldarms` | `zombie-idle-2`, after 2 s `zombie-idle` (rests on his knuckles), after 4 s the great wolf sits down, `fox/sit`, and howls once, `fox/howl` 300–2300 |
| Standing, enemy within 14 m | `idle-sword` (blade in the right hand, left hand forward) | `zombie-idle-2` ×1.3 |
| Great wolf slow / in the air | – | `fox/idle`, `fox/trot` ×1.4 / `fox/run` held at 0 ms, then `fox/fall` |
| Hit heavy, get up | `hit-knockback`, `laytoidle` ×1.8 | same |
| Defeat | `death-a` 1700–3900 ×1.6, dissolves into bats | same, sinks into silver light |

Clips per unit, 9–12 each: Orman Kurdu `idle-alert run trot sneak bite jump fall howl death` (fox); fighters and small ones share `hit-chest hit-head hit-knockback laytoidle dizzy freefall` + death.
Budget, computed from the file sizes: 75 human segments cut as above and without finger tracks ≈ 2.4 MB, 14 fox clips ≈ 0.6 MB (uncut they would be 5.4 MB). Slow loops at 12–16 fps should save about another third. Units share skeletons per body type (TEKNIK.md 8).

## 9. For the builder
### 9.1 It is right when
1. A tester who knows nothing glides or gallops within 25 s and takes the first region without reading more than the hints.
2. The hero is never under a button or a thumb on 390×680, 360×600, 760×330.
3. A bot that only holds SALDIR and never dodges wins the first region in at least 95 % of runs (100 % in the simulation). Nobody may get stuck.
4. Logged over 10 minutes: no strike from off screen, no two impacts closer than 450 ms, no attack without 300 ms of visible warning.
5. 60 s of gallop through Karaçam with only the left thumb: never stopped by a tree.
6. Bat flight from Taşköprü reaches Gül Bahçesi with one wing and the glide.
7. Every string hit, dodge and finisher looks identical at 30 and 60 fps (fixed 60 Hz logic, interpolated drawing).
8. Rotating the phone, a phone call or the app's back gesture never leaves a stuck stick.

### 9.2 Order of building, and what to drop first
Build: run, sprint, both second bodies and camera on an empty hill until that alone is fun → one string against one small unit → KAÇ and white arc → finishers → director with 6, then 14 enemies → first power, ultimate → the other units.
Drop in this order if time runs out: Akış notes, slide, Fırlat (use Yere Ser), thread of the Kan Cadısı, wall kicks (keep the wall run), one-thumb mode's automatic powers. Never drop: second bodies, lunge, white arc, off-screen rule, trail texture.

### 9.3 Needed from the other two parts
- **World**: castle terrace at (0,−360), 30–45 m above the deck of Taşköprü, with a free 40 m wide corridor to (0,−215). Cliff of 14–20 m near (−15,300) with a clearing of 12 m radius about 30 m north of it. Every region: a fighting ground of 14 m radius, slope under 15°, trees there thinner than 0.4 m; one perch of 12 m or more; one pair of walls or rocks 5–8 m apart; one spot for the launcher. Main paths in Karaçam: trunks at least 4.5 m apart. One straight hill of 15–25° and 80–120 m at Değirmentepe.
- **Campaign**: Taşköprü (vampire) and Karaçam (werewolf) are enemy-held at the start. Do not scale enemy health. First power at about 2:05, second with the third region. By the last regions upgrades should be worth about 25 % less damage taken; without them a beginner vampire wins only one late fight in three.
- **Sound**: glass "tink" for white, cape opening, body change, two landings, blade, claw, two impacts, bite, howl, roar, bats, thorns, ground crack, reeling, both ultimates, wind and gallop loops: 20 of the ~30 effects.
- **Screens**: keep the top 56 px free of touch areas except Duraklat; reward cards ignore taps for 350 ms.
