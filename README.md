# Fog-Eaten London — opening 3D blockouts

Editable placeholder maps and figures for the opening of 《雾都暗蚀：绯烬共犯》 v2.2.

This repository holds original blockout geometry only. It does not include majo-no-tabitabi fan models, and it does not turn the script's 2D portraits into 3D models.

## What is here

- `assets/maps/whitechapel_apothecary.glb` — pharmacy back room, wet brick alley, alley mouth
- `assets/maps/baker_street_221b.glb` — Baker Street front, hall, stair, sitting room
- `assets/maps/scotland_yard.glb` — Scotland Yard gate, duty desk, copy shop, and Lestrade backyard
- `assets/maps/royal_opera_backstage.glb` — opera corridor and dressing room
- `assets/maps/clerkenwell_teashed.glb` — brick-arch cordon and riverside tea shed
- `assets/maps/kings_cross_bookstall.glb` — station bookstall and fog coffee shed
- `assets/maps/pall_mall_telegraph.glb` — telegraph colonnade and club-side rain canopy
- `assets/maps/lestrade_parlor.glb` — Lestrade house tea parlor
- `assets/maps/southbank_clinic.glb` — clinic porch and back room
- `assets/maps/thames_south_warehouse.glb` — warehouse gallery and iron table
- `assets/maps/lestrade_study_corridor.glb` — study corridor and side hall
- `assets/maps/royal_opera_dressing_room.glb` — principal dressing room
- `assets/maps/moriarty_salon_anteroom.glb` — salon anteroom
- `assets/maps/moriarty_salon_inner.glb` — salon inner room
- `assets/maps/royal_opera_seamstress_room.glb` — east seamstress room
- `assets/maps/lestrade_study.glb` — study and back stair
- `assets/maps/diogenes_annex_parlor.glb` — Diogenes annex sitting room
- `assets/maps/thames_south_dock_alley.glb` — pier, shed, and dock alley
- `assets/maps/moriarty_salon_annex.glb` — Moriarty salon annex
- `assets/maps/briony_lodge_parlor.glb` — Briony Lodge porch and parlor
- `assets/maps/whitechapel_apothecary_backroom.glb` — pharmacy back room and hidden door
- `assets/maps/lestrade_study_night.glb` — Lestrade side room and rear study corridor
- `assets/maps/southbank_dock_office.glb` — closed southbank dock office
- `assets/maps/lestrade_parlor_night.glb` — night side parlor, porch, and upstairs bedroom
- `assets/maps/southbank_clinic_night.glb` — night clinic back room and dispensary
- `assets/characters/*.glb` — placeholder figures for the V01 and V02 cast
- `source/layouts/*.json` — editable module and marker layouts
- `source/obj/*.obj` — editable mesh sources
- `data/staging/*.json` — spawn points and NPC stands with stable ids
- `data/maps/opening.json` — V01 and V02 scene index: map glb, spawn, stands, exits, and character meshes
- `assets/manifest.json` and `ASSETS.md` — source and license for every asset

Night Baker Street scenes use the same 221B mesh under `LOC_baker_street_221b_night`.

Each map includes simple original props, such as counters, lamps, ledgers, and furniture, so the rooms read as their locations. Each map also has an original ceiling or window light. The three night maps use a darker light. Night Baker Street reuses the 221B mesh, and the viewer dims that scene. Spawn and stand marker ids stay unchanged. Each map also has an exit marker in a doorway, kept clear of stand talk positions. `data/maps/opening.json` lists the glb, spawn, stands, exits, and character mesh for every converted V01 and V02 scene.

## Rebuild

```sh
python3 tools/build_blockouts.py
python3 tools/check_assets.py
python3 tools/check_paths.py
```

Edit a layout JSON, then rebuild. Marker ids are the contract with the runtime; keep them stable.

## View in a browser

```sh
python3 -m http.server 8765
```

Open `http://127.0.0.1:8765/viewer/`. Add `?scene=V02_S07` to open a later scene.

Units are meters, Y-up. Maps export as glTF 2.0 binary.
