# Asset sources and licenses

Every mesh in this repository is listed in `assets/manifest.json`.

## Original blockouts and placeholders

| Asset | Source | License |
| --- | --- | --- |
| Whitechapel apothecary map | Original layout geometry, dressed by `tools/dress_rooms.py` with the Poly Haven and Quaternius assets below | MIT layout (`LICENSE`); Poly Haven and Quaternius assets CC0 |
| 221B Baker Street map | Original layout geometry, dressed by `tools/dress_rooms.py` and `tools/dress_baker_street.py` with the Poly Haven, Quaternius, Mint, and Grab3D assets below | MIT layout (`LICENSE`); third-party room assets CC0 |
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
| [Plastered Wall 02](https://polyhaven.com/a/plastered_wall_02) | Charlotte Baglioni | Plaster walls |
| [Oak Wood Planks](https://polyhaven.com/a/oak_wood_planks) | Dimitrios Savva | Wood trim, doors, and frames |
| [Dark Wooden Planks](https://polyhaven.com/a/dark_wooden_planks) | Amal Kumar | Wood floors |
| [Cobblestone Floor 04](https://polyhaven.com/a/cobblestone_floor_04) | Rob Tuytel | Stone floors and street |
| [Metal Plate](https://polyhaven.com/a/metal_plate) | Rob Tuytel | Iron and lamps |
| [Brown Leather](https://polyhaven.com/a/brown_leather) | Rob Tuytel | Cloth and leather props |
| [Painted Wooden Table](https://polyhaven.com/a/painted_wooden_table) | Kirill Sannikov | Shop counter and Yard duty desk |
| [Dining Chair 02](https://polyhaven.com/a/dining_chair_02) | James Ray Cock | Whitechapel hearth chair, Yard duty chair, and 221B desk chair |
| [Wooden Stool 01](https://polyhaven.com/a/wooden_stool_01) | Kuutti Siitonen | Whitechapel stool |
| [Wooden Bookshelf Worn](https://polyhaven.com/a/wooden_bookshelf_worn) | Ulan Cabanilla | Shop and parlor shelves |
| [Vintage Oil Lamp](https://polyhaven.com/a/vintage_oil_lamp) | Monsta3D | Counter and parlor lamps |
| [Wine Bottles 01](https://polyhaven.com/a/wine_bottles_01) | Rico Cilliers, Jurita Burger | Counter bottles |
| [Book Encyclopedia Set 01](https://polyhaven.com/a/book_encyclopedia_set_01) | John Malcolm | Ledgers, tea-table books, and 221B shelf volumes |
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
| [Sofa 02](https://polyhaven.com/a/sofa_02) | Kirill Sannikov | Kept in the asset library; the 221B scene sofa is the Mint tufted leather sofa |
| [Round Wooden Table 02](https://polyhaven.com/a/round_wooden_table_02) | Ulan Cabanilla | 221B violin table and delivery table |
| [Magnifying Glass 01](https://polyhaven.com/a/magnifying_glass_01) | Nazar Borodavka | 221B mantel lens |
| [Tea Set 01](https://polyhaven.com/a/tea_set_01) | Rico Cilliers, James Ray Cock, Jurita Burger | Kept in the asset library; 221B cold tea uses the Mint cup and saucer |
| [Floral Jacquard](https://polyhaven.com/a/floral_jacquard) | colormass, processing by Rico Cilliers | Source for the olive-beige 221B wallpaper |
| [Velour Velvet](https://polyhaven.com/a/velour_velvet) | colormass, processing by Rico Cilliers | Source for the dark 221B curtains |

Quaternius files are CC0 1.0 (`assets/licenses/quaternius-CC0.txt`). The pack author is Quaternius.

| Asset | Author | Used for |
| --- | --- | --- |
| [Door 8](https://quaternius.com/packs/ultimatehomeinterior.html) | Quaternius | Paneled door leaves in the three rooms |
| [Fireplace](https://quaternius.com/packs/ultimatehomeinterior.html) | Quaternius | Whitechapel hearth surround |
| [Column Square Big](https://quaternius.com/packs/ultimatehomeinterior.html) | Quaternius | Scotland Yard gate piers |

Mint models are CC0 1.0 (`assets/licenses/mint-CC0.txt`). The publisher is Mint.

| Asset | Author | Used for |
| --- | --- | --- |
| [Leather Armchair](https://mint.gg/free-3d-models/leather-armchair) | Mint | Kept in the asset library; both 221B plate chairs use the Mint wingback |
| [Wingback Armchair](https://mint.gg/free-3d-models/wingback-armchair) | Mint | 221B hearth wing chair and center armchair, upholstery recolored to brown leather |
| [Writing Desk](https://mint.gg/free-3d-models/writing-desk) | Mint | 221B writing desk, base color lifted so the wood reads under the desk lamp |
| [Tufted Leather Sofa](https://mint.gg/free-3d-models/tufted-leather-sofa) | Mint | 221B scene sofa |
| [Wooden Bookshelf](https://mint.gg/free-3d-models/wooden-bookshelf) | Mint | Kept in the asset library; the 221B cases use the worn Poly Haven bookshelf |
| [Window Curtains](https://mint.gg/free-3d-models/window-curtains) | Mint | 221B sash curtains, recolored to dark cloth |
| [Brass Wall Sconce](https://mint.gg/free-3d-models/brass-wall-sconce) | Mint | Kept in the asset library; the 221B sconces are original brass plates with glass chimneys |
| [Glass Test Tube](https://mint.gg/free-3d-models/glass-test-tube) | Mint | 221B desk tubes and the three delivery tubes |
| [Ladder Back Chair](https://mint.gg/free-3d-models/ladder-back-chair) | Mint | 221B desk chair |
| [Glass Ink Bottle](https://mint.gg/free-3d-models/glass-ink-bottle) | Mint | 221B desk ink bottle |
| [Open Hardcover Book](https://mint.gg/free-3d-models/open-hardcover-book) | Mint | 221B desk notebook |
| [Quill Pen and Inkwell](https://mint.gg/free-3d-models/quill-pen-and-inkwell) | Mint | 221B desk quill |
| [Amber Reagent Bottle](https://mint.gg/free-3d-models/amber-reagent-bottle) | Mint | 221B desk corked bottle |
| [Glass Whiskey Bottle](https://mint.gg/free-3d-models/glass-whiskey-bottle) | Mint | 221B desk inkwell and mantel bottle |
| [Victorian Oil Lamp](https://mint.gg/free-3d-models/victorian-oil-lamp) | Mint | Kept in the asset library; the 221B desk lamp is the Poly Haven vintage oil lamp, recolored to brass and cream glass |
| [Paper Envelope](https://mint.gg/free-3d-models/paper-envelope) | Mint | 221B mantel letter |
| [Gold Coin](https://mint.gg/free-3d-models/gold-coin) | Mint | 221B mantel sovereign |
| [Tea Cup and Saucer](https://mint.gg/free-3d-models/tea-cup-and-saucer) | Mint | 221B cold tea |
| [Coal Ore Rock](https://mint.gg/free-3d-models/coal-ore-rock) | Mint | 221B hearth coal |
| [Campfire Grill Grate](https://mint.gg/free-3d-models/campfire-grill-grate) | Mint | Not placed; the 221B coal grate is an original iron basket |
| [Brick Chimney](https://mint.gg/free-3d-models/brick-chimney) | Mint | 221B fog-window chimneys |
| [Victorian Street Lamp](https://mint.gg/free-3d-models/victorian-street-lamp) | Mint | 221B fog-window street lamp |
| [Oval Picture Frame](https://mint.gg/free-3d-models/oval-picture-frame) | Mint | 221B back-wall picture |

Grab3D models are CC0 1.0 (`assets/licenses/grab3d-CC0.txt`).

| Asset | Author | Used for |
| --- | --- | --- |
| [Violin](https://grab3d.com/models/music/violin/) | Grab3D | 221B violin and bow |

Original 221B finishes in `assets/generated/baker_street/` are the woven rug, plaid throw, curtain cloth, olive wallpaper, dark walnut, fog street view, marked paper, and the book-spine atlas. The wallpaper starts from Poly Haven Floral Jacquard. Desk amber tubes, delivery tubes, the coal grate, and the coal flame are original meshes in the 221B dress. Packed shelves also use Poly Haven Book Encyclopedia Set 01.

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

- No Kenney, KayKit, or MakeHuman meshes are vendored in this pass.
- No majo-no-tabitabi fan models.
- No official Sherlock Holmes assets.
- No script 2D portraits converted into 3D models. Martha's placeholder is original mannequin geometry, not the portrait file.
- No copied script dialogue. Staging files record only location ids, cast ids, and stand markers.
