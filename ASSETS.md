# Asset sources and licenses

Every mesh in this repository is listed in `assets/manifest.json`.

## Reused opening assets

Copied from `cursor/opening-blockout-maps-5ebf`. Same original meshes, MIT (`LICENSE`).

| Asset | Used when |
| --- | --- |
| `whitechapel_apothecary` | Route scenes at Harold's Whitechapel shop |
| `baker_street_221b` | Route scenes at 221B |
| `royal_opera_dressing_room` | `R4_S01` |
| `royal_opera_backstage` | `R4_S04` |
| `scotland_yard` | `R5_S17` |
| Opening cast placeholders | Same named people on route scenes |

## New original blockouts and placeholders

| Asset | Source | License |
| --- | --- | --- |
| New route maps and location props | Original geometry from `source/layouts`, `tools/route_props.py`, and `tools/build_route_maps.py`. Each new-map module is marked walkable floor or blocking solid. | MIT (`LICENSE`) |
| New route map lights | Original point lights from `tools/route_lights.py`, stored on the 98 new maps. Night maps use a darker lamp. | MIT (`LICENSE`) |
| New character placeholders | Original mannequin geometry in `tools/build_route_maps.py` | MIT (`LICENSE`) |
| Named route cast placeholders | Original mannequins for converted-scene cast not in the opening set | MIT (`LICENSE`) |
| `char_shadow` | Original mannequin for speaker `char_shadow` | MIT (`LICENSE`) |
| `char_npc_umbrella_gent` | Original mannequin for speaker `NPC_UMBRELLA_GENT` | MIT (`LICENSE`) |
| `char_npc_mole` | Original mannequin for speaker `mole` | MIT (`LICENSE`) |
| `char_npc_french_tail` | Original mannequin for speaker `NPC_FRENCH_TAIL` | MIT (`LICENSE`) |
| OBJ sources | Same original meshes, exported for editing | MIT (`LICENSE`) |
| Exporter and builder | Original project code | MIT (`LICENSE`) |

## Third-party code used only by the viewer

| Asset | Source | License |
| --- | --- | --- |
| `viewer/vendor/three.module.js` | three.js r170 | MIT (`assets/licenses/three-LICENSE.txt`) |
| `viewer/vendor/loaders/GLTFLoader.js` | three.js examples | MIT (`assets/licenses/three-LICENSE.txt`) |
| `viewer/vendor/utils/BufferGeometryUtils.js` | three.js examples | MIT (`assets/licenses/three-LICENSE.txt`) |

## Not used

- No Kenney, KayKit, MakeHuman, or Quaternius meshes are vendored in this pass.
- No majo-no-tabitabi fan models.
- No script 2D portraits converted into 3D models.
- No copied script dialogue. Staging files record only location ids, cast ids, and stand markers.
