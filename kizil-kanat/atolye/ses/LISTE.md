# Sound list: what was generated, what it cost, what could still be generated

Flow (ElevenLabs): `ax7UCHZqL7sJNuVOuh03`. Price seen: sound effects 10 credits per second when a duration is given (50 flat without one), music 15 credits per second.

**Why only eight takes:** on 25 December 2026 the service answered "Free generations are busy right now ... Do not start another generation this turn: tell the user ... they can try again in a minute or upgrade". The account is on the free plan. Generation was stopped there; everything else is synthesis plus CC0 recordings (see `../KAYNAK.md`). Tracks of 120 s (1,800 credits) are also marked `needs_confirmation` by the service: only the user can agree to that.

## Generated takes (all used)
| File (`ham/`) | Prompt | Settings | Credits |
|---|---|---|---|
| kukre_a1 .. kukre_a4 | Colossal dragon roar, deep chest rumble swelling into a powerful guttural bellow with a raspy screeching edge, layered lion, elephant and crocodile character, very close, wide valley echo tail | 8 s, influence 0.3 | 4 x 50 (made by the lead) |
| kukre_aci1 | Giant dragon cry of pain, sudden raspy screech falling into a deep groan, huge animal, close, dry | 2.5 s, 0.4 | 25 |
| kukre_olum1 | Dying dragon, long mournful bellow sinking in pitch, breaking into weak rattling breaths, huge animal, close | 7 s, 0.4 | 70 |
| burun1 | Powerful snort of a huge animal, sharp burst of air through large nostrils with a wet flutter, close, dry | 1.5 s, 0.5 | 15 |
| cene1 | Huge crocodile jaws snapping shut once, hard bony clack with a heavy low thud, close, dry | 1 s, 0.5 | 10 |

Spent by this module: 120 credits.

## Ready prompts, if the user wants more later (one at a time, in this order of value)
Put the mp3 into `ham/<name>.mp3`, use it in the named function, run `yap.py`, then `paketle.py`. Nothing in the game code changes.

| Sound | Function | Prompt | Seconds, loop, influence | Takes | Credits |
|---|---|---|---|---|---|
| ciglik | doga.py `ciglik` | Man screaming in terror, short, sudden, outdoors, no words | 1.5, no, 0.5 | 4 | 60 |
| panik | doga.py `panik` | Large crowd of medieval men and women panicking and screaming outdoors, running, no clear words, steady | 10, loop, 0.5 | 1 | 100 |
| cenk | doga.py `cenk` | Hundreds of soldiers shouting battle cries outdoors, distant, indistinct, steady | 10, loop, 0.5 | 1 | 100 |
| bagir | doga.py `bagir` | Guard shouting an alarm from a castle wall, one short rough male yell, no words | 1.2, no, 0.5 | 3 | 36 |
| alev | ejder.py `alev` | Continuous roaring jet of fire, gigantic flamethrower, deep rumble and fierce hiss, steady, close | 8, loop, 0.5 | 2 | 160 |
| patlama | savas.py `patlama` | Huge fiery explosion outdoors, sharp crack then deep boom with rolling rumble and falling debris | 4, no, 0.5 | 3 | 120 |
| kule | savas.py `kule` | Tall stone tower toppling, groaning cracks, then a gigantic ground-shaking crash and long rumble of rubble | 8, no, 0.5 | 2 | 160 |
| tas_yikil | savas.py `tas_yikil` | Stone castle wall collapsing, heavy boulders tumbling, long rumbling crash, debris | 5, no, 0.5 | 3 | 150 |
| kanat | ejder.py `kanat` | Slow heavy flapping of a huge leather sail, single deep air-pushing whooshes with low thump, evenly spaced, no feathers | 8, no, 0.5 | 1 | 80 |
| su_buyuk | doga.py `su_buyuk` | Massive splash, a huge body hits the water, deep thump and heavy spray falling back | 3, no, 0.5 | 3 | 90 |
| boru | doga.py `boru` | Deep ancient war horn, one long low rough note, outdoors, echoing in a valley | 4, no, 0.5 | 3 | 120 |
| yavru | arayuz.py `yavru` | Cute baby dragon chirp, small raspy curious squeak, close, dry | 1, no, 0.5 | 5 | 50 |

Sum about 1,230 credits.

## How everything is built
`PY` = the Blender-side python (numpy, scipy, numba, soundfile, Pillow). Source recordings are CC0 npm packages, unpacked in the scratch folder `ej/ses/indir/` (names and versions in `../KAYNAK.md`; get them again with `npm pack <name>@<version>`, folder names are in `sentez.py` `_yol` and `calgi.py`).

| Step | Command (in `atolye/ses/`) |
|---|---|
| render effects, measure, spectrogram sheet | `$PY yap.py ejder\|savas\|doga\|arayuz [names] --resim out.png` |
| render music (about 1-3 min CPU per piece) | `$PY yap_muzik.py baslik sakin savas patron zafer huzun` |
| new balance of a piece without playing it again | table `PAY` in `yap_muzik.py`, then `$PY yap_muzik.py --usta <piece>` |
| pack effect strips to `ses/*.mp3` + `ses/ses.json` | `$PY paketle.py [strip ...]` |
| cut music into bar-long mp3 slices | `$PY paketle_muzik.py [piece ...]` |
| test in Chrome | `node dene_ses.cjs hepsi out.wav` (every sound once), `savas out.wav --sn 45` (scripted battle, offline), `muzik out.wav` (all pieces and cross-fades), `uzun out.wav --sn 330` (track end, re-ordered loop), `canli` (unlock, interruption, pause, limits) |
| hear a real mission | `node oyun_gunlugu.js log.json --usta orta --tohum 3` (the bot plays the mission in node, every sound request is logged), then `node dene_ses.cjs oyun out.wav --gunluk log.json --bas 108 --sn 75` |
| measure a recording | `$PY olc_kayit.py out.wav picture.png` |

Nobody has listened to any of this: takes and recipes were judged by loudness (K-weighted, also through a phone-speaker filter), spectrum, onset, tail, loop seam, clicks, and by YAMNet, a public sound classifier used as "ears" (roars score Roar .4-.96, wing beats Whoosh .67-.74, explosions Explosion .5-.6, shouts Yell/Shout .3-.6, water skim Water/Stream .7, crank Ratchet .3-.7, sizzle Sizzle .67). Where a recipe has long number lists, they were found by a random search against that classifier.

## Music (all own notes, key of D, bar 3.43 s = 70 beats, battle drums at double time, so every piece can cross-fade on the beat)
Theme "Kanat" in 3+3+2: D A G / Bb A F / G F Eb / D. Instruments: VSCO 2 CE samples; the duduk is made from clarinet, oboe and bassoon samples with gliding pitch; choir, frame drum and war drum are synthesised.

| Piece | Bars | Use |
|---|---|---|
| baslik | 24 (82 s, loops) | title, nest menu |
| sakin | 32 (110 s; with re-ordered slices 247 s before it repeats) | flight, exploration |
| savas | 32 (110 s; 206 s re-ordered) | battle, comes in and leaves by itself |
| patron | 28 (96 s; 178 s re-ordered) | boss, triplet march |
| zafer | 9 (31 s, once, then sakin) | victory, egg |
| huzun | 12 (41 s, loops) | opening, sorrow |
