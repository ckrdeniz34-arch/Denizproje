# REHBER: making a terrain for "Kızıl Kanat"

Everything the terrain shows comes from the tools in this folder. A map is one JSON file (`haritalar/<ad>.json`); the code (`js/13-arazi.js`) knows no map names. `gol` is the worked example.
Python: `PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python` (numpy, scipy, numba, embreex, xatlas, PIL). Only `kaynak.py` needs `rasterio` and `pyproj`: make a small venv (`python3 -m venv v && v/bin/pip install rasterio pyproj numpy scipy pillow`). Scratch folder: environment variable `ARAZI_CALISMA`. Everything longer than 5 s goes through `../sira.sh`.

## Order of work
| Step | Command | Writes | Time (idle machine) |
|---|---|---|---|
| 1 real elevation | `v/bin/python -I kaynak.py AD` (`yakin`, `uzak`) | scratch `ham/` | 2 min |
| 2 heights at 2 m, plan picture | `$PY yukseklik.py AD` then look at `<ad>_plan.png` | scratch | 15 s |
| 3 heights at 1 m | `$PY yukseklik.py AD --n 4096` | scratch | 60 s |
| 4 rock surface, 256 tiles | `$PY ag.py AD parca` | scratch `<ad>_agham.npz` | 5-10 min |
| 5 weld, arch, three levels | `$PY ag.py AD birlestir` | scratch `<ad>_ag0-2.npz` | 40 s |
| 6 far mountains | `$PY uzak.py AD` | `veri/arazi_<ad>_uzak.kkv` | 10 s |
| 7 bake and pack | `$PY paket.py AD` (`alan`: only heights, `ag`: only mesh) | `veri/arazi_<ad>.kkv`, `_ag.kkv`, `harita_<ad>.json` | 60 s |
| 8 colours and layers | `$PY boya.py AD` | `veri/arazi_<ad>_renk.png`, `_katman.png` | 15 s |
| 9 rocks, waterfalls | `$PY yerlestir.py AD` | `veri/arazi_<ad>_kaya.kkv`, `harita_<ad>.json` (`selale`) | 10 s |
Shared by all maps, only when the look of the material itself changes: `doku.py [layer ...]` (six ground layers), `tas.py` (twelve hero rocks). After a change of colours, forest or sites repeat from 7; after a change of `isler` repeat from 2.

## The map file
- `kaynak`: USGS project, UTM zone, 10 km tiles, window in metres, sampling. Search projects with `https://prd-tnm.s3.amazonaws.com/?list-type=2&prefix=StagedProducts/Elevation/1m/Projects/&delimiter=/`; the file names give the tile (x25y421 = easting 250-260 km, northing 4200-4210 km). Look at a hillshade of the overview before choosing.
- `yerlestir`: `yon` = compass direction in reality that becomes north in the game; `yatay` and `dikey` scale (dikey / yatay up to 1.4 looks natural); `capa_dunya` (E, N) lands on `capa_harita` (x, z); `su` = elevation that becomes y = 0; `bukum` = sideways shift in metres along z (smooth, keep it under 0.2 m per metre).
- `isler`: sculpting, in order. All operations blend, their edges are broken with noise and the real detail comes back on top.
  - `gunesli` lowers whatever stands between the target circles and the sun (`hedef` [x, z, y, radius], `pay` degrees). Use it first: a golden map lives from where the light falls.
  - `gol` turns a flat hydro surface into a lake bed; `carpan` scales heights in an ellipse; `dik` makes a slope into a wall (`alt`, `ust`, `k` 1.5-11); `dolgu` closes narrow gullies; `yatak` digs a stream bed along points.
  - `duz` flat place (en x boy at height y, `egimli` = total fall towards the front, `gecis` blend width); `yuksel` promontory, delta, island (`yan` side width, `rampa` front slope, `doku` = where to borrow real rock detail); `raf` ledge in a wall.
- `yerler`: sites for the game (`yon` in degrees here, radians in the published file; front = where it looks). `zemin` [grass, needles, rubble] paints the place, `en` and `boy` keep rocks, trees and rock displacement away.
- `sekiller`: things a height field cannot hold: `kemer` (arch) and `sutun` (stack). They join the terrain mesh, so level of detail, baking, shadow and mirror come free; the game gets a coarse distance grid for collisions.
- `selaleler`: a point near the lip and the direction of the fall; the lip, the free fall and the way down are found on the mesh, `kilavuz` gives the bed by hand.
- Optional: `ucgen` (triangles per level, default 400 000 / 100 000 / 24 000), `kaya_ayar` (index: value, see `AYAR` in yuzey.py), `boya` (`renk` palette, `toprak_egim`, `cayir_kot`), `orman`, `kayalar` (rock rules, see VARSAYILAN in yerlestir.py), `oyun`: copied into the published JSON and read by `js/13-arazi.js`: `kaya` {`renk`, `renk2` wall colours, `agac` far forest, `ust` [r, g, b, amount] moss or snow on top of loose rocks; all linear light}, `doku` {slot: layer} to use another picture in one of the six slots `duvar kaya moloz orman ot kum` (for example `{"ot": "kar"}`; add a function `k_kar` to doku.py), `karo` {slot: [tile size m, normal strength, roughness]}.

## How it works, in short
Heights are sampled at 1 m, noise on walls is removed, a surface net gives an even mesh also on vertical faces, `yuzey.yer_degis` pushes it along the smoothed normal (joint blocks at three scales, ledges, shells, arches). Each tile is simplified with locked borders, then the whole map again as one mesh, so neighbours of the same level fit exactly; cutting at the tile planes is the last step and skirts (made in the browser) hide the seams between levels. Per vertex: normal, sky openness, water stains, sun visibility against everything and against far things only (the near part comes from the shadow map). The processor's height field is read back from the finished mesh, so nothing floats.
Material: `renk` holds the true colour from above, the six grey layers add brightness, normals and cavities; walls use their own colours and the layers `duvar` (44 m) and `kaya` (9 m) from the side.

## Checks before you say done
- `<ad>_plan.png`: numbers at the sites, light on the water, no straight edges. Then pictures in the game: `python3 kolaj.py AD out.png [--bitki] [camera or site ...]` puts any number of cameras on one sheet; look from 15-60 m height at every site, against the sun and with it, and from the start.
- Triangles in `KK.C.sayac` below 220 000 for the terrain, `arazi_<ad>*` below 4.5 MB after gzip.
- `node atolye/arazi/sina.cjs AD` (queries, collision, memory after load and unload).
