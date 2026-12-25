# Fog-Eaten London — opening 3D blockouts

Editable placeholder maps and figures for the opening of 《雾都暗蚀：绯烬共犯》 v2.2.

This repository holds original blockout geometry only. It does not include majo-no-tabitabi fan models, and it does not turn the script's 2D portraits into 3D models.

## What is here

- `assets/maps/whitechapel_apothecary.glb` — pharmacy back room, wet brick alley, alley mouth
- `assets/maps/baker_street_221b.glb` — Baker Street front, hall, stair, sitting room
- `assets/maps/lestrade_backyard.glb` — copy shop, narrow alley, Lestrade back door
- `assets/maps/royal_opera_backstage.glb` — opera corridor and dressing room
- `assets/maps/clerkenwell_teashed.glb` — brick-arch cordon and riverside tea shed
- `assets/characters/*.glb` — opening and early-scene cast placeholders
- `source/layouts/*.json` — editable module and marker layouts
- `source/obj/*.obj` — editable mesh sources
- `data/staging/*.json` — spawn points and NPC stands with stable ids
- `assets/manifest.json` and `ASSETS.md` — source and license for every asset

## Rebuild

```sh
python3 tools/build_blockouts.py
```

Edit a layout JSON, then rebuild. Marker ids are the contract with the runtime; keep them stable.

## View in a browser

```sh
python3 -m http.server 8765
```

Open `http://127.0.0.1:8765/viewer/`.

Units are meters, Y-up. Maps export as glTF 2.0 binary.
