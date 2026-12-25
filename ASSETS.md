# Asset sources and licenses

Every mesh in this repository is listed in `assets/manifest.json`.

## Original blockouts and placeholders

| Asset | Source | License |
| --- | --- | --- |
| Whitechapel apothecary map | Original layout geometry, dressed by `tools/dress_rooms.py` with the Poly Haven and Quaternius assets below | MIT layout (`LICENSE`); Poly Haven and Quaternius assets CC0 |
| 221B Baker Street map | Original layout geometry, dressed by `tools/dress_rooms.py` with the Poly Haven and Quaternius assets below | MIT layout (`LICENSE`); Poly Haven and Quaternius assets CC0 |
| Scotland Yard map | Original layout geometry, dressed by `tools/dress_rooms.py` with the Poly Haven and Quaternius assets below | MIT layout (`LICENSE`); Poly Haven and Quaternius assets CC0 |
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
| Meg, Joan, Charlotte, Clara, Harold, and Lestrade | Microsoft Rocketbox avatars converted by `tools/convert_characters.py` to 1.70 m standing meshes | MIT (`assets/licenses/microsoft-rocketbox-LICENSE.txt`) |
| Other V01 and V02 character placeholders | Original mannequin geometry in `tools/build_blockouts.py` | MIT (`LICENSE`) |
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
| `viewer/vendor/utils/SkeletonUtils.js` | three.js examples | MIT (`assets/licenses/three-LICENSE.txt`) |

## Finished-room assets

Poly Haven files are CC0 1.0 (`assets/licenses/polyhaven-CC0.txt`). Each row lists the asset page author.

| Asset | Author | Used for |
| --- | --- | --- |
| [Red Brick 03](https://polyhaven.com/a/red_brick_03) | Rob Tuytel | Brick walls |
| [Plastered Wall 02](https://polyhaven.com/a/plastered_wall_02) | Charlotte Baglioni | Plaster walls. The 221B parlor walls use a seam-softened sample of the same maps. |
| [Oak Wood Planks](https://polyhaven.com/a/oak_wood_planks) | Dimitrios Savva | Wood trim, doors, frames, the 221B tea table, and the 221B wall table |
| [Dark Wooden Planks](https://polyhaven.com/a/dark_wooden_planks) | Amal Kumar | Wood floors |
| [Cobblestone Floor 04](https://polyhaven.com/a/cobblestone_floor_04) | Rob Tuytel | Stone floors and street |
| [Metal Plate](https://polyhaven.com/a/metal_plate) | Rob Tuytel | Iron and lamps |
| [Brown Leather](https://polyhaven.com/a/brown_leather) | Rob Tuytel | Cloth and leather props, the 221B sofa, and the 221B armchair back and seat |
| [Painted Wooden Table](https://polyhaven.com/a/painted_wooden_table) | Kirill Sannikov | Shop counter and Yard duty desk |
| [Dining Chair 02](https://polyhaven.com/a/dining_chair_02) | James Ray Cock | Hearth chair and duty chair |
| [Wooden Stool 01](https://polyhaven.com/a/wooden_stool_01) | Kuutti Siitonen | Whitechapel stool |
| [Wooden Bookshelf Worn](https://polyhaven.com/a/wooden_bookshelf_worn) | Ulan Cabanilla | Shop and parlor shelves |
| [Vintage Oil Lamp](https://polyhaven.com/a/vintage_oil_lamp) | Monsta3D | Counter and parlor lamps |
| [Wine Bottles 01](https://polyhaven.com/a/wine_bottles_01) | Rico Cilliers, Jurita Burger | Counter bottles |
| [Book Encyclopedia Set 01](https://polyhaven.com/a/book_encyclopedia_set_01) | John Malcolm | Ledgers and tea-table books |
| [Arm Chair 01](https://polyhaven.com/a/ArmChair_01) | Kirill Sannikov | 221B armchair mesh, with the back and seat dressed in leather |
| [Sofa 01](https://polyhaven.com/a/Sofa_01) | Kirill Sannikov | 221B sofa mesh, dressed with leather |
| [Coffee Table 01](https://polyhaven.com/a/CoffeeTable_01) | Fernando Quinn | 221B tea-table mesh, dressed with oak |
| [School Desk 01](https://polyhaven.com/a/SchoolDesk_01) | Ethan Place | 221B wall-table mesh, dressed with oak |
| [Mantel Clock 01](https://polyhaven.com/a/mantel_clock_01) | Yann Kervran, Rico Cilliers | 221B mantel |
| [Street Lamp 01](https://polyhaven.com/a/street_lamp_01) | Josh Dean | Scotland Yard lamp |
| [Chemistry Set](https://polyhaven.com/a/chemistry_set) | Jiří Ptáček | Whitechapel counter |
| [Painted Wooden Cabinet](https://polyhaven.com/a/painted_wooden_cabinet) | Kirill Sannikov | Cabinets in the three rooms |
| [Clipboard](https://polyhaven.com/a/clipboard) | ProgrammerOnCoffee | Yard duty desk |
| [Binder Notebook](https://polyhaven.com/a/binder_notebook) | DaDrood | Yard duty desk |
| [Bark Brown 01](https://polyhaven.com/a/bark_brown_01) | Rob Tuytel | Hearth logs |
| [Marble 01](https://polyhaven.com/a/marble_01) | Rob Tuytel | Fireplace surrounds |
| [Sandstone Blocks 08](https://polyhaven.com/a/sandstone_blocks_08) | Rob Tuytel | Yard piers, lintel, and ashlar dado |
| [Stone Brick Wall 001](https://polyhaven.com/a/stone_brick_wall_001) | Dimitrios Savva, Rico Cilliers | Yard stone courses and pier caps |

Quaternius files are CC0 1.0 (`assets/licenses/quaternius-CC0.txt`). The pack author is Quaternius.

| Asset | Author | Used for |
| --- | --- | --- |
| [Door 8](https://quaternius.com/packs/ultimatehomeinterior.html) | Quaternius | Paneled door leaves in the three rooms |
| [Fireplace](https://quaternius.com/packs/ultimatehomeinterior.html) | Quaternius | Whitechapel and 221B hearth surrounds |
| [Column Square Big](https://quaternius.com/packs/ultimatehomeinterior.html) | Quaternius | Scotland Yard gate piers |

Kenney Particle Pack flames are CC0 1.0 (`assets/licenses/kenney-CC0.txt`). The pack author is Kenney Vleugels (Kenney.nl). Source: [Particle Pack](https://kenney.nl/assets/particle-pack). The vendored files are the transparent `flame_01` through `flame_04` sprites.

| Asset | Author | Used for |
| --- | --- | --- |
| [Particle Pack flame sprites](https://kenney.nl/assets/particle-pack) | Kenney Vleugels | 221B parlor hearth fire |

Microsoft Rocketbox source: [microsoft/Microsoft-Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox), author Microsoft, license MIT.

| Character | Rocketbox avatar |
| --- | --- |
| Meg Kane | Female Adult 04 |
| Joan Watson | Business Female 03 |
| Charlotte Holmes | Business Female 02 |
| Clara | Female Adult 02 |
| Harold | Business Male 07 |
| Inspector Lestrade | Police Male 03 |

## Not used

- No Kenney, KayKit, or MakeHuman meshes are vendored in this pass. The 221B hearth uses Kenney Particle Pack flame sprites, listed above.
- No majo-no-tabitabi fan models.
- No official Sherlock Holmes assets.
- No script 2D portraits converted into 3D models. Martha's placeholder is original mannequin geometry, not the portrait file.
- No copied script dialogue. Staging files record only location ids, cast ids, and stand markers.
