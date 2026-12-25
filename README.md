# Fog-Eaten London — route 3D blockouts

Editable placeholder maps and figures for the converted R1–R6 route scenes of 《雾都暗蚀：绯烬共犯》 v2.2.

This branch starts from `main`. It does not change the runtime branch or the opening maps branch.

This repository holds original blockout geometry only. It does not include majo-no-tabitabi fan models, and it does not turn the script's 2D portraits into 3D models.

## Reused opening maps

These route scenes use the same place as an existing opening map. The mesh is the opening blockout, copied here so route staging can load it.

| Route scenes | Reused map | Why |
| --- | --- | --- |
| `R1_S03`, `R6_S03`, `R6_S04` | `assets/maps/whitechapel_apothecary.glb` | Same Harold Whitechapel shop, counter, and back alley |
| `R1_S20`, `R3_S06` | `assets/maps/baker_street_221b.glb` | Same 221B sitting room and stair |
| `R4_S01` | `assets/maps/royal_opera_dressing_room.glb` | Same Royal Opera dressing room (`loc_royal_opera_dressing_room`) |
| `R4_S04` | `assets/maps/royal_opera_backstage.glb` | Same opera backstage corridor |
| `R5_S17` | `assets/maps/scotland_yard.glb` | Same Yard backyard gate |

The locked Whitechapel cellar is a different room from the shop floor. `R1_S01` and `R1_S06` use `assets/maps/whitechapel_apothecary_cellar.glb`.

Named opening cast placeholders are reused the same way. Route maps carry simple original props for the place name. Named route figures include the Whitehall clerk, dock foreman, Gregson, and other converted-scene cast who are not the opening leads. Generic mannequins remain for unnamed roles.

## New maps

98 new blockouts cover the other distinct route places. Each one has props that match its location name. The full scene-to-map list is `data/route_coverage.json`. Spawn and stand ids stay the same as the first route pass.

## What is here

- `assets/maps/*.glb` — route blockouts, plus the five reused opening maps
- `assets/characters/*.glb` — placeholder figures
- `source/layouts/*.json` — editable module and marker layouts
- `source/obj/*.obj` — editable mesh sources
- `data/staging/*.json` — spawn points and NPC stands with stable ids
- `assets/manifest.json` and `ASSETS.md` — source and license for every asset

## Rebuild

```sh
ROUTE_STORY_SCENES=/path/to/story/scenes python3 tools/build_route_maps.py
python3 tools/check_assets.py
python3 tools/check_paths.py
```

Each module on a new route map is marked `walk` as `floor` or `solid`. A path check fails if a new-map module has no mark. Door gaps stay walkable.

`ROUTE_STORY_SCENES` is optional. When set, speaker ids from the converted route scenes choose which placeholder stands on each map. Story text is not copied.

Units are meters, Y-up. Maps export as glTF 2.0 binary.

## View in a browser

```sh
python3 -m http.server 8765
```

Open `http://127.0.0.1:8765/viewer/`. Add `?scene=R1_S01` to open a route scene.
