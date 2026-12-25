# Asset sources and licenses

Every mesh in this repository is listed in `assets/manifest.json`.

## Original blockouts and placeholders

| Asset | Source | License |
| --- | --- | --- |
| Whitechapel apothecary map | Original geometry from `source/layouts/whitechapel_apothecary.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| 221B Baker Street map | Original geometry from `source/layouts/baker_street_221b.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Lestrade backyard map | Original geometry from `source/layouts/lestrade_backyard.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Royal Opera backstage map | Original geometry from `source/layouts/royal_opera_backstage.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Clerkenwell tea shed map | Original geometry from `source/layouts/clerkenwell_teashed.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Opening and early-scene character placeholders | Original mannequin geometry in `tools/build_blockouts.py` | MIT (`LICENSE`) |
| OBJ sources | Same original meshes, exported for editing | MIT (`LICENSE`) |
| Exporter and builder | Original project code | MIT (`LICENSE`) |

## Third-party code used only by the viewer

| Asset | Source | License |
| --- | --- | --- |
| `viewer/vendor/three.module.js` | three.js r170 | MIT (`assets/licenses/three-LICENSE.txt`) |
| `viewer/vendor/loaders/GLTFLoader.js` | three.js examples | MIT (`assets/licenses/three-LICENSE.txt`) |
| `viewer/vendor/utils/BufferGeometryUtils.js` | three.js examples | MIT (`assets/licenses/three-LICENSE.txt`) |

## Not used

- No Kenney, KayKit, MakeHuman, or Quaternius meshes are vendored in this pass. The blockouts are original so they stay editable and license-clear.
- No majo-no-tabitabi fan models.
- No script 2D portraits converted into 3D models.
- No copied script dialogue. Staging files record only location ids, cast ids, and stand markers.
