# Asset sources and licenses

Every mesh in this repository is listed in `assets/manifest.json`.

## Original blockouts and placeholders

| Asset | Source | License |
| --- | --- | --- |
| Whitechapel apothecary map | Original geometry from `source/layouts/whitechapel_apothecary.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| 221B Baker Street map | Original geometry from `source/layouts/baker_street_221b.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Scotland Yard map | Original geometry from `source/layouts/scotland_yard.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Royal Opera backstage map | Original geometry from `source/layouts/royal_opera_backstage.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Clerkenwell tea shed map | Original geometry from `source/layouts/clerkenwell_teashed.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| King's Cross bookstall map | Original geometry from `source/layouts/kings_cross_bookstall.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Pall Mall telegraph map | Original geometry from `source/layouts/pall_mall_telegraph.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Lestrade parlor map | Original geometry from `source/layouts/lestrade_parlor.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Southbank clinic map | Original geometry from `source/layouts/southbank_clinic.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Thames south warehouse map | Original geometry from `source/layouts/thames_south_warehouse.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Lestrade study corridor map | Original geometry from `source/layouts/lestrade_study_corridor.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Royal Opera dressing room map | Original geometry from `source/layouts/royal_opera_dressing_room.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Moriarty salon anteroom map | Original geometry from `source/layouts/moriarty_salon_anteroom.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Moriarty salon inner map | Original geometry from `source/layouts/moriarty_salon_inner.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Royal Opera seamstress room map | Original geometry from `source/layouts/royal_opera_seamstress_room.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Lestrade study map | Original geometry from `source/layouts/lestrade_study.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Diogenes annex parlor map | Original geometry from `source/layouts/diogenes_annex_parlor.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Thames south dock alley map | Original geometry from `source/layouts/thames_south_dock_alley.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Moriarty salon annex map | Original geometry from `source/layouts/moriarty_salon_annex.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Briony Lodge parlor map | Original geometry from `source/layouts/briony_lodge_parlor.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Whitechapel apothecary back room map | Original geometry from `source/layouts/whitechapel_apothecary_backroom.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Lestrade study night map | Original geometry from `source/layouts/lestrade_study_night.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Southbank dock office map | Original geometry from `source/layouts/southbank_dock_office.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Lestrade parlor night map | Original geometry from `source/layouts/lestrade_parlor_night.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Southbank clinic night map | Original geometry from `source/layouts/southbank_clinic_night.json` and `tools/build_blockouts.py` | MIT (`LICENSE`) |
| V01 and V02 character placeholders | Original mannequin geometry in `tools/build_blockouts.py` | MIT (`LICENSE`) |
| Location props on every map | Original boxes and cylinders added in `source/layouts/*.json` | MIT (`LICENSE`) |
| Exit markers on every V01 and V02 map | Original layout markers in `source/layouts/*.json` | MIT (`LICENSE`) |
| Ceiling and window lights on every V01 and V02 map | Original light boxes in `source/layouts/*.json`, emissive materials from `tools/gltf_export.py` | MIT (`LICENSE`) |
| Night lights on Lestrade study night, Lestrade parlor night, and Southbank clinic night | Darker original light boxes in those night layouts | MIT (`LICENSE`) |
| OBJ sources | Same original meshes, exported for editing | MIT (`LICENSE`) |
| Exporter and builder | Original project code | MIT (`LICENSE`) |

`LOC_baker_street_221b_night` reuses the 221B mesh. It is not a second mesh.

## Third-party code used only by the viewer

| Asset | Source | License |
| --- | --- | --- |
| `viewer/vendor/three.module.js` | three.js r170 | MIT (`assets/licenses/three-LICENSE.txt`) |
| `viewer/vendor/loaders/GLTFLoader.js` | three.js examples | MIT (`assets/licenses/three-LICENSE.txt`) |
| `viewer/vendor/utils/BufferGeometryUtils.js` | three.js examples | MIT (`assets/licenses/three-LICENSE.txt`) |

## Not used

- No Kenney, KayKit, MakeHuman, or Quaternius meshes are vendored in this pass. The blockouts are original so they stay editable and license-clear.
- No majo-no-tabitabi fan models.
- No script 2D portraits converted into 3D models. Martha's placeholder is original mannequin geometry, not the portrait file.
- No copied script dialogue. Staging files record only location ids, cast ids, and stand markers.
