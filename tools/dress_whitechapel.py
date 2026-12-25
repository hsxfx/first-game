#!/usr/bin/env python3
"""Dress the Whitechapel apothecary back room to the approved plate.

The visible room is rebuilt as one pharmacy interior: stained plaster, dark
beams, packed bottle shelves, a worn counter, a low-wick lamp, a balance,
a fogged diamond window, and a cast-iron stove. Collision, marker ids, door
gaps, and the alley stay in the layout JSON.
"""

from __future__ import annotations

import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "assets" / "third_party" / "polyhaven" / "textures"
MODELS = ROOT / "assets" / "third_party" / "polyhaven" / "models"
ART = ROOT / "assets" / "original" / "whitechapel"
CHEM = ROOT / "assets" / "third_party" / "polyhaven" / "models" / "chemistry_set"
LAMP = ROOT / "assets" / "third_party" / "polyhaven" / "models" / "vintage_oil_lamp"
BOOKS = ROOT / "assets" / "third_party" / "polyhaven" / "models" / "book_encyclopedia_set_01"
NOTEBOOK = ROOT / "assets" / "third_party" / "polyhaven" / "models" / "binder_notebook"

CHEM_BOTTLES = (
    ("chemistry_set_bottle_dark_c", "chemistry_set_bottle_dark_c_lid", "chemistry_set_bottle_label_c", 2.05),
    ("chemistry_set_bottle_dark_d", "chemistry_set_bottle_dark_d_cork", "chemistry_set_bottle_label_d", 2.00),
    ("chemistry_set_bottle_dark_a", "chemistry_set_bottle_dark_a_lid", "chemistry_set_bottle_label_a", 2.15),
    ("chemistry_set_bottle_dark_b", "chemistry_set_bottle_dark_b_cork", "chemistry_set_bottle_label_b", 2.20),
    ("chemistry_set_bottle_clear_c", "chemistry_set_bottle_clear_c_lid", "chemistry_set_bottle_label_e", 2.05),
    ("chemistry_set_bottle_clear_d", "chemistry_set_bottle_clear_d_cork", "chemistry_set_bottle_label_f", 2.00),
    ("chemistry_set_bottle_clear_b", "chemistry_set_bottle_clear_b_cork", "chemistry_set_bottle_label_g", 2.10),
)
CHEM_TINTS = (
    (0.46, 0.22, 0.06),
    (0.28, 0.12, 0.04),
    (0.42, 0.48, 0.40),
    (0.14, 0.28, 0.22),
    (0.40, 0.18, 0.05),
)
WINE = MODELS / "wine_bottles_01"
WINE_BOTTLES = (
    "wine_bottles_01_bordeaux",
    "wine_bottles_01_alsace",
    "wine_bottles_01_burgundy",
    "wine_bottles_01_champagne",
)
STOCK = None

COUNTER = {"x": 0.72, "z": 0.58, "w": 3.15, "d": 0.62, "top": 0.93}
LAMP_POS = (0.16, COUNTER["top"], 0.50)
SCALE_POS = (0.44, COUNTER["top"], 0.52)
STOVE = {"x": -2.22, "z": -2.08}
WINDOW = {"x": -3.14, "y": 1.78, "z": -0.60, "h": 1.08, "w": 1.26}


def add_apothecary_materials(scene, mats: dict) -> None:
    def maps(folder: str):
        base = TEX / folder
        return scene.texture(base / "diff.jpg"), scene.texture(base / "nor.jpg"), scene.texture(base / "rough.jpg")

    plaster = maps("worn_mossy_plasterwall")
    worn = maps("wood_table_worn")
    leaves = maps("dry_decay_leaves")
    iron = maps("metal_plate")
    mats["stained_plaster"] = scene.material_pbr(
        "stained_plaster", (0.62, 0.64, 0.58), texture=plaster[0], normal=plaster[1], rough_tex=plaster[2], roughness=1, double_sided=True
    )
    mats["worn_floor"] = scene.material_pbr(
        "worn_floor",
        (0.88, 0.80, 0.66),
        texture=scene.texture(TEX / "dark_wooden_planks" / "diff.jpg"),
        normal=scene.texture(TEX / "dark_wooden_planks" / "nor.jpg"),
        roughness=0.94,
        double_sided=True,
    )
    mats["beam_wood"] = scene.material_pbr(
        "beam_wood", (0.42, 0.30, 0.20), texture=worn[0], normal=worn[1], rough_tex=worn[2], roughness=1, double_sided=True
    )
    mats["shop_wood"] = scene.material_pbr(
        "shop_wood", (0.62, 0.46, 0.30), texture=worn[0], normal=worn[1], rough_tex=worn[2], roughness=0.88, double_sided=True
    )
    mats["counter_top"] = scene.material_pbr(
        "counter_top", (0.94, 0.82, 0.62), texture=worn[0], normal=worn[1], rough_tex=worn[2], roughness=0.74, double_sided=True
    )
    mats["cast_iron"] = scene.material_pbr(
        "cast_iron",
        (0.62, 0.63, 0.66),
        texture=scene.texture(ART / "soot_iron.jpg"),
        metallic=0.62,
        roughness=0.46,
        double_sided=True,
    )
    mats["apothecary_brass"] = scene.material_pbr(
        "apothecary_brass",
        (0.78, 0.60, 0.28),
        texture=scene.texture(ART / "worn_brass.jpg"),
        metallic=0.72,
        roughness=0.32,
        double_sided=True,
    )
    mats["mortar_brass"] = scene.material_pbr(
        "mortar_brass",
        (0.80, 0.60, 0.26),
        texture=scene.texture(ART / "worn_brass.jpg"),
        metallic=0.74,
        roughness=0.30,
        double_sided=True,
    )
    mats["mortar_inside"] = scene.material_pbr(
        "mortar_inside",
        (0.42, 0.30, 0.14),
        texture=scene.texture(ART / "worn_brass.jpg"),
        metallic=0.36,
        roughness=0.50,
        double_sided=True,
    )
    mats["fog_glass"] = scene.material_pbr(
        "fog_glass",
        (0.96, 0.97, 0.98),
        texture=scene.texture(ART / "fogged_glass.jpg"),
        metallic=0.0,
        roughness=0.34,
        emissive=(0.070, 0.076, 0.078),
        double_sided=True,
    )
    mats["fog_blank"] = scene.material_pbr(
        "fog_blank", (0.62, 0.64, 0.66), texture=scene.texture(ART / "fog_pane.jpg"), roughness=1, emissive=(0.03, 0.032, 0.034), double_sided=True
    )
    mats["lead_came"] = scene.material_pbr("lead_came", (0.045, 0.044, 0.040), metallic=0.28, roughness=0.62, double_sided=True)
    mats["window_rebate"] = scene.material_pbr("window_rebate", (0.08, 0.07, 0.06), roughness=0.92, double_sided=True)
    mats["aged_paper"] = scene.material_pbr(
        "aged_paper", (0.90, 0.86, 0.76), texture=scene.texture(ART / "aged_paper.jpg"), roughness=0.92, double_sided=True
    )
    mats["wall_paper_a"] = scene.material_pbr(
        "wall_paper_a", (0.90, 0.86, 0.76), texture=scene.texture(ART / "wall_paper_a.jpg"), roughness=0.92, double_sided=True
    )
    mats["wall_paper_b"] = scene.material_pbr(
        "wall_paper_b", (0.90, 0.86, 0.76), texture=scene.texture(ART / "wall_paper_b.jpg"), roughness=0.92, double_sided=True
    )
    mats["wall_paper_c"] = scene.material_pbr(
        "wall_paper_c", (0.90, 0.86, 0.76), texture=scene.texture(ART / "wall_paper_c.jpg"), roughness=0.92, double_sided=True
    )
    mats["curtain"] = scene.material_pbr(
        "curtain",
        (0.34, 0.26, 0.18),
        texture=scene.texture(TEX / "brown_leather" / "diff.jpg"),
        normal=scene.texture(TEX / "brown_leather" / "nor.jpg"),
        roughness=0.94,
        double_sided=True,
    )
    mats["stove_fire"] = scene.material_pbr("stove_fire", (0.72, 0.24, 0.04), roughness=0.42, emissive=(0.28, 0.08, 0.015), double_sided=True)
    mats["lamp_flame"] = scene.material_pbr("lamp_flame", (0.98, 0.72, 0.22), roughness=0.40, emissive=(0.55, 0.28, 0.05), double_sided=True)
    mats["chimney_glass"] = scene.material_pbr(
        "chimney_glass", (0.78, 0.82, 0.72), metallic=0.02, roughness=0.08, alpha=0.34, emissive=(0.04, 0.03, 0.01), double_sided=True
    )
    mats["stone_mortar"] = scene.material_pbr("stone_mortar", (0.72, 0.70, 0.64), roughness=0.78, double_sided=True)
    mats["book_red"] = scene.material_pbr(
        "book_red", (0.52, 0.18, 0.13), texture=scene.texture(TEX / "brown_leather" / "diff.jpg"), roughness=0.68, double_sided=True
    )
    mats["page_block"] = scene.material_pbr("page_block", (0.80, 0.74, 0.60), roughness=0.86, double_sided=True)
    mats["bottle_label"] = scene.material_pbr(
        "bottle_label", (0.86, 0.78, 0.60), texture=scene.texture(ART / "bottle_label.jpg"), roughness=0.86, double_sided=True
    )
    mats["dull_tin"] = scene.material_pbr("dull_tin", (0.42, 0.40, 0.36), metallic=0.34, roughness=0.50, double_sided=True)
    mats["root_wood"] = scene.material_pbr("root_wood", (0.40, 0.28, 0.15), roughness=0.90, emissive=(0.02, 0.012, 0.006), double_sided=True)
    mats["dried_goods"] = scene.material_pbr("dried_goods", (0.52, 0.40, 0.20), texture=leaves[0], roughness=0.94, double_sided=True)
    mats["herb_leaf"] = scene.material_pbr(
        "herb_leaf",
        (0.70, 0.66, 0.46),
        texture=scene.texture(ART / "herb_leaf.jpg"),
        roughness=0.88,
        double_sided=True,
    )
    mats["herb_seed"] = scene.material_pbr(
        "herb_seed",
        (0.82, 0.74, 0.50),
        texture=scene.texture(ART / "herb_seed.jpg"),
        roughness=0.84,
        double_sided=True,
    )
    mats["herb_stem"] = scene.material_pbr("herb_stem", (0.34, 0.28, 0.16), roughness=0.90, double_sided=True)
    mats["paper_edge"] = scene.material_pbr("paper_edge", (0.78, 0.70, 0.52), roughness=0.90, double_sided=True)


def dress_apothecary(scene, layout: dict, mats: dict) -> None:
    global STOCK
    extras = {"part": "apothecary", "dressed_trim": True}
    STOCK = StockLibrary(scene, mats)
    _plaster_linings(scene, mats, extras)
    _beams_and_soffit(scene, mats, extras)
    _shop_units(scene, mats, extras)
    _counter(scene, mats, extras)
    _stove(scene, mats, extras)
    _window_dress(scene, mats, extras)
    _hanging_herbs(scene, mats, extras)
    _papers_and_curtain(scene, mats, extras)
    _play_furniture(scene, mats)
    _counter_goods(scene, mats, extras)
    _place_lamp_and_scale(scene, mats, extras)
    from dress_rooms import MODELS as MODEL_ROOT
    from dress_rooms import add_box, append_gltf

    append_gltf(scene, MODEL_ROOT / "wicker_basket_01", "floor_basket", (2.48, 0.0, 1.95), 80, (0.9, 0.9, 0.9))
    add_box(scene, "basket_paper", (0.16, 0.02, 0.12), (2.48, 0.22, 1.95), 18, mats["aged_paper"], extras)


def _oil_lamp(scene, mats, extras, pos) -> None:
    x, y, z = pos
    brass = mats["apothecary_brass"]
    s = 1.38
    _lathe(
        scene,
        "lamp_foot",
        (
            (0.0, 0.0),
            (0.078 * s, 0.0),
            (0.084 * s, 0.010 * s),
            (0.072 * s, 0.026 * s),
            (0.030 * s, 0.038 * s),
            (0.0, 0.038 * s),
        ),
        (x, y, z),
        brass,
        extras,
        20,
    )
    _cyl(scene, "lamp_stem", 0.012 * s, 0.052 * s, (x, y + 0.060 * s, z), brass, extras, segments=14)
    _lathe(
        scene,
        "lamp_font",
        (
            (0.0, 0.0),
            (0.034 * s, 0.0),
            (0.058 * s, 0.014 * s),
            (0.074 * s, 0.038 * s),
            (0.062 * s, 0.064 * s),
            (0.028 * s, 0.078 * s),
            (0.0, 0.078 * s),
        ),
        (x, y + 0.082 * s, z),
        brass,
        extras,
        20,
    )
    _cyl(scene, "lamp_burner", 0.026 * s, 0.026 * s, (x, y + 0.170 * s, z), brass, extras, segments=16)
    _cyl(scene, "lamp_collar", 0.033 * s, 0.012 * s, (x, y + 0.186 * s, z), brass, extras, segments=16)
    _lathe(
        scene,
        "lamp_chimney",
        (
            (0.018 * s, 0.0),
            (0.028 * s, 0.012 * s),
            (0.032 * s, 0.070 * s),
            (0.026 * s, 0.148 * s),
            (0.030 * s, 0.198 * s),
            (0.024 * s, 0.222 * s),
        ),
        (x, y + 0.190 * s, z),
        mats["chimney_glass"],
        extras,
        18,
    )
    _lathe(
        scene,
        "lamp_flame",
        (
            (0.0, 0.0),
            (0.008 * s, 0.006 * s),
            (0.011 * s, 0.022 * s),
            (0.005 * s, 0.044 * s),
            (0.0, 0.056 * s),
        ),
        (x, y + 0.198 * s, z),
        mats["lamp_flame"],
        extras,
        10,
    )
    _cyl(scene, "lamp_key", 0.006 * s, 0.034 * s, (x + 0.040 * s, y + 0.170 * s, z), brass, extras, pitch=90, segments=10)
    _cyl(scene, "lamp_key_knob", 0.012 * s, 0.010 * s, (x + 0.060 * s, y + 0.170 * s, z), brass, extras, segments=10)


def _place_lamp_and_scale(scene, mats, extras) -> None:
    _oil_lamp(scene, mats, extras, LAMP_POS)
    _balance(scene, mats, extras, SCALE_POS)


def _load_gltf_library(scene, folder: Path, prefix: str):
    gltf_path = next(folder.glob("*.gltf"))
    gltf = json.loads(gltf_path.read_text())
    blob = (gltf_path.parent / gltf["buffers"][0]["uri"]).read_bytes()
    view_map = []
    for view in gltf["bufferViews"]:
        start = view.get("byteOffset", 0)
        data = blob[start : start + view["byteLength"]]
        view_map.append(scene.add_bytes(data, view.get("target")))
    acc_map = []
    for acc in gltf["accessors"]:
        copied = dict(acc)
        if "bufferView" in copied:
            copied["bufferView"] = view_map[copied["bufferView"]]
        scene.accessors.append(copied)
        acc_map.append(len(scene.accessors) - 1)
    image_map = []
    for image in gltf.get("images", []):
        path = (gltf_path.parent / image["uri"]).resolve()
        data = path.read_bytes()
        if data in scene.image_index:
            existing_tex = scene.image_index[data]
            image_map.append(scene.textures[existing_tex]["source"])
            continue
        view = scene.add_bytes(data)
        mime = image.get("mimeType") or ("image/png" if path.suffix.lower() == ".png" else "image/jpeg")
        scene.images.append({"mimeType": mime, "bufferView": view, "name": image.get("name", path.stem)})
        image_map.append(len(scene.images) - 1)
        scene.textures.append({"sampler": 0, "source": image_map[-1]})
        scene.image_index[data] = len(scene.textures) - 1
    tex_map = []
    for tex in gltf.get("textures", []):
        source = image_map[tex["source"]]
        found = next((i for i, item in enumerate(scene.textures) if item["source"] == source), None)
        if found is None:
            scene.textures.append({"sampler": 0, "source": source})
            found = len(scene.textures) - 1
        tex_map.append(found)

    def remap_tex(info):
        if not info:
            return None
        copied = dict(info)
        copied["index"] = tex_map[info["index"]]
        return copied

    mat_map = []
    mat_names = []
    for mat in gltf.get("materials", []):
        copied = json.loads(json.dumps(mat))
        pbr = copied.get("pbrMetallicRoughness") or {}
        copied["pbrMetallicRoughness"] = pbr
        if "baseColorTexture" in pbr:
            pbr["baseColorTexture"] = remap_tex(pbr["baseColorTexture"])
        if "metallicRoughnessTexture" in pbr:
            pbr["metallicRoughnessTexture"] = remap_tex(pbr["metallicRoughnessTexture"])
        if "normalTexture" in copied:
            copied["normalTexture"] = remap_tex(copied["normalTexture"])
        if "occlusionTexture" in copied:
            copied["occlusionTexture"] = remap_tex(copied["occlusionTexture"])
        scene.materials.append(copied)
        mat_map.append(len(scene.materials) - 1)
        mat_names.append(copied.get("name", ""))
    mesh_map = []
    for mesh in gltf.get("meshes", []):
        copied = {"name": f"{prefix}_{mesh.get('name', 'mesh')}", "primitives": []}
        for prim in mesh["primitives"]:
            attrs = {key: acc_map[idx] for key, idx in prim["attributes"].items()}
            item = {"attributes": attrs, "material": mat_map[prim["material"]] if "material" in prim else 0}
            if "indices" in prim:
                item["indices"] = acc_map[prim["indices"]]
            copied["primitives"].append(item)
        scene.meshes.append(copied)
        mesh_map.append(len(scene.meshes) - 1)
    parts = {}
    mesh_nodes = {}
    for node in gltf.get("nodes", []):
        if "mesh" not in node:
            continue
        mesh_index = mesh_map[node["mesh"]]
        parts[node.get("name", "")] = mesh_index
        mesh_nodes[node.get("name", "")] = mesh_index
    return {"parts": parts, "mesh_nodes": mesh_nodes, "mat_map": mat_map, "mat_names": mat_names}


def _tint_glass(scene, index: int, color, alpha: float = 1.0) -> None:
    """Keep the bottle mesh as transmitting glass. An opaque tint reads as a painted sprite."""
    mat = scene.materials[index]
    pbr = mat.setdefault("pbrMetallicRoughness", {})
    pbr.pop("baseColorTexture", None)
    pbr.pop("metallicRoughnessTexture", None)
    pbr["baseColorFactor"] = [color[0], color[1], color[2], 1.0]
    pbr["metallicFactor"] = 0.0
    pbr["roughnessFactor"] = 0.06
    mat["extensions"] = {
        "KHR_materials_transmission": {"transmissionFactor": 0.88},
        "KHR_materials_ior": {"ior": 1.48},
        "KHR_materials_volume": {
            "thicknessFactor": 0.028,
            "attenuationColor": [max(0.04, color[0]), max(0.03, color[1]), max(0.02, color[2])],
            "attenuationDistance": 0.055,
        },
    }
    mat.pop("alphaMode", None)
    mat.pop("alphaCutoff", None)
    mat.pop("normalTexture", None)
    mat["doubleSided"] = True
    for extension in ("KHR_materials_transmission", "KHR_materials_ior", "KHR_materials_volume"):
        if extension not in scene.extensions_used:
            scene.extensions_used.append(extension)


class StockLibrary:
    """Instance chemistry-set and wine-bottle meshes as packed shop stock."""

    def __init__(self, scene, mats: dict) -> None:
        self.chem = _load_gltf_library(scene, CHEM, "chem")
        self.wine = _load_gltf_library(scene, WINE, "wine")
        self.books = _load_gltf_library(scene, BOOKS, "book")
        self.notebook = _load_gltf_library(scene, NOTEBOOK, "notebook")
        self.chem_parts = [dict(self.chem["parts"])]
        glass_index = next(index for index, name in zip(self.chem["mat_map"], self.chem["mat_names"]) if name == "chemistry_set_glass")
        _tint_glass(scene, glass_index, CHEM_TINTS[0])
        for tint_i, tint in enumerate(CHEM_TINTS[1:], start=1):
            tinted = json.loads(json.dumps(scene.materials[glass_index]))
            tinted["name"] = f"chemistry_set_glass_{tint_i}"
            scene.materials.append(tinted)
            tint_mat = len(scene.materials) - 1
            _tint_glass(scene, tint_mat, tint)
            parts = dict(self.chem["parts"])
            for part_name, mesh_index in self.chem["parts"].items():
                if "bottle" not in part_name or part_name.endswith(("_lid", "_cork", "_dropper")) or "label" in part_name:
                    continue
                mesh = json.loads(json.dumps(scene.meshes[mesh_index]))
                mesh["name"] = f"{mesh.get('name', part_name)}_{tint_i}"
                for prim in mesh["primitives"]:
                    if prim.get("material") == glass_index:
                        prim["material"] = tint_mat
                scene.meshes.append(mesh)
                parts[part_name] = len(scene.meshes) - 1
            self.chem_parts.append(parts)
        wine_colors = {
            "wine_bottles_01_glass_orange": (0.42, 0.18, 0.05),
            "wine_bottles_01_glass_yellow": (0.38, 0.22, 0.06),
            "wine_bottles_01_glass_clear": (0.46, 0.50, 0.42),
            "wine_bottles_01_glass_green": (0.12, 0.26, 0.18),
            "wine_bottles_01_wine_red": (0.28, 0.08, 0.04),
            "wine_bottles_01_wine_clear": (0.34, 0.16, 0.05),
            "wine_bottles_01_wine_light_red": (0.30, 0.10, 0.05),
        }
        for index, name in zip(self.wine["mat_map"], self.wine["mat_names"]):
            if name in wine_colors:
                _tint_glass(scene, index, wine_colors[name])
        self.book_names = sorted(name for name in self.books["parts"] if name.startswith("book_encyclopedia_set_01_book"))

    def place_chem(self, scene, name: str, pos, yaw: float, kind_index: int, scale_mul: float = 1.0) -> None:
        body, cap, label, _scale = CHEM_BOTTLES[kind_index % len(CHEM_BOTTLES)]
        parts = self.chem_parts[kind_index % len(self.chem_parts)]
        # Callers pass the finished bottle scale. The catalog height is already near 10 cm.
        self._place_parts(scene, name, pos, yaw, scale_mul, parts, (body, cap, label), "chemistry_set")

    def place_wine(self, scene, name: str, pos, yaw: float, kind_index: int, scale: float = 0.70) -> None:
        bottle = WINE_BOTTLES[kind_index % len(WINE_BOTTLES)]
        self._place_parts(scene, name, pos, yaw, scale, self.wine["parts"], (bottle,), "wine_bottles_01")

    def place_book(self, scene, name: str, pos, yaw: float, kind_index: int, scale: float = 1.05) -> None:
        book = self.book_names[kind_index % len(self.book_names)]
        # Mesh origin sits on the fore-edge; shift so the spine stands on the shelf.
        placed = _yaw_point(pos, yaw, (0.0, 0.0, 0.08 * scale))
        self._place_parts(scene, name, placed, yaw, scale, self.books["parts"], (book,), "book_encyclopedia_set_01")

    def place_ledger(self, scene, name: str, pos, yaw: float, scale: float = 1.85) -> None:
        self._place_parts(scene, name, pos, yaw, scale, self.notebook["parts"], ("binder_notebook_closed",), "binder_notebook")

    def place_beaker(self, scene, name: str, pos, yaw: float, scale: float = 1.15, large: bool = False) -> None:
        part = "chemistry_set_beaker_large" if large else "chemistry_set_beaker_med"
        self._place_parts(scene, name, pos, yaw, scale, self.chem["parts"], (part,), "chemistry_set")

    def _place_parts(self, scene, name, pos, yaw, scale, parts, part_names, source) -> None:
        yaw_r = math.radians(yaw or 0)
        children = []
        for part in part_names:
            mesh = parts.get(part)
            if mesh is None:
                continue
            scene.nodes.append({"name": f"{name}_{part}", "mesh": mesh})
            children.append(len(scene.nodes) - 1)
        scene.nodes.append(
            {
                "name": name,
                "translation": [float(pos[0]), float(pos[1]), float(pos[2])],
                "rotation": [0.0, math.sin(yaw_r / 2), 0.0, math.cos(yaw_r / 2)],
                "scale": [float(scale), float(scale), float(scale)],
                "children": children,
                "extras": {"dressed_prop": True, "source_model": source},
            }
        )


def append_glb(scene, path: Path, name: str, translation, yaw_deg: float, scale) -> None:
    data = path.read_bytes()
    json_len = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20 : 20 + json_len])
    bin_start = 20 + json_len
    bin_len = struct.unpack_from("<I", data, bin_start)[0]
    blob = data[bin_start + 8 : bin_start + 8 + bin_len]
    view_map = []
    for view in gltf["bufferViews"]:
        start = view.get("byteOffset", 0)
        chunk = blob[start : start + view["byteLength"]]
        view_map.append(scene.add_bytes(chunk, view.get("target")))
    acc_map = []
    for acc in gltf["accessors"]:
        copied = dict(acc)
        if "bufferView" in copied:
            copied["bufferView"] = view_map[copied["bufferView"]]
        scene.accessors.append(copied)
        acc_map.append(len(scene.accessors) - 1)
    image_map = []
    for image in gltf.get("images", []):
        if "bufferView" in image:
            view = gltf["bufferViews"][image["bufferView"]]
            start = view.get("byteOffset", 0)
            raw = blob[start : start + view["byteLength"]]
        else:
            raw = (path.parent / image["uri"]).read_bytes()
        if raw in scene.image_index:
            existing_tex = scene.image_index[raw]
            image_map.append(scene.textures[existing_tex]["source"])
            continue
        view = scene.add_bytes(raw)
        mime = image.get("mimeType") or "image/jpeg"
        scene.images.append({"mimeType": mime, "bufferView": view, "name": image.get("name", name)})
        image_map.append(len(scene.images) - 1)
        scene.textures.append({"sampler": 0, "source": image_map[-1]})
        scene.image_index[raw] = len(scene.textures) - 1
    tex_map = []
    for tex in gltf.get("textures", []):
        source = image_map[tex["source"]]
        found = next((i for i, item in enumerate(scene.textures) if item["source"] == source), None)
        if found is None:
            scene.textures.append({"sampler": 0, "source": source})
            found = len(scene.textures) - 1
        tex_map.append(found)

    def remap_tex(info):
        if not info:
            return None
        copied = dict(info)
        copied["index"] = tex_map[info["index"]]
        return copied

    mat_map = []
    for mat in gltf.get("materials", []):
        copied = json.loads(json.dumps(mat))
        pbr = copied.get("pbrMetallicRoughness") or {}
        if "baseColorTexture" in pbr:
            pbr["baseColorTexture"] = remap_tex(pbr["baseColorTexture"])
        if "metallicRoughnessTexture" in pbr:
            pbr["metallicRoughnessTexture"] = remap_tex(pbr["metallicRoughnessTexture"])
        if "normalTexture" in copied:
            copied["normalTexture"] = remap_tex(copied["normalTexture"])
        scene.materials.append(copied)
        mat_map.append(len(scene.materials) - 1)
    mesh_map = []
    for mesh in gltf.get("meshes", []):
        copied = {"name": f"{name}_{mesh.get('name', 'mesh')}", "primitives": []}
        for prim in mesh["primitives"]:
            attrs = {key: acc_map[idx] for key, idx in prim["attributes"].items()}
            item = {"attributes": attrs, "material": mat_map[prim["material"]] if "material" in prim else 0}
            if "indices" in prim:
                item["indices"] = acc_map[prim["indices"]]
            copied["primitives"].append(item)
        scene.meshes.append(copied)
        mesh_map.append(len(scene.meshes) - 1)
    node_base = len(scene.nodes)
    for node in gltf.get("nodes", []):
        copied = {k: v for k, v in node.items() if k not in ("mesh", "children", "camera")}
        if "mesh" in node:
            copied["mesh"] = mesh_map[node["mesh"]]
        scene.nodes.append(copied)
    for i, node in enumerate(gltf.get("nodes", [])):
        if "children" in node:
            scene.nodes[node_base + i]["children"] = [node_base + c for c in node["children"]]
    roots = gltf["scenes"][gltf.get("scene", 0)]["nodes"]
    yaw = math.radians(yaw_deg or 0)
    holder = {
        "name": name,
        "translation": [float(translation[0]), float(translation[1]), float(translation[2])],
        "rotation": [0.0, math.sin(yaw / 2), 0.0, math.cos(yaw / 2)],
        "scale": [float(scale[0]), float(scale[1]), float(scale[2])],
        "children": [node_base + r for r in roots],
        "extras": {"dressed_prop": True, "source_model": path.stem},
    }
    scene.nodes.append(holder)


def _beams_and_soffit(scene, mats, extras) -> None:
    from dress_rooms import add_box

    add_box(scene, "backroom_soffit", (6.15, 0.04, 4.95), (0.0, 3.06, 0.0), 0, mats["beam_wood"], extras)
    for i, z in enumerate((-1.85, -0.55, 0.75, 1.95)):
        add_box(scene, f"beam_x_{i}", (6.05, 0.18, 0.16), (0.0, 2.95, z), 0, mats["beam_wood"], extras)
    for i, x in enumerate((-2.15, -0.35, 1.45)):
        add_box(scene, f"beam_z_{i}", (0.16, 0.18, 4.85), (x, 2.95, 0.0), 0, mats["beam_wood"], extras)


def _plaster_linings(scene, mats, extras) -> None:
    from dress_rooms import add_box

    plaster = mats["stained_plaster"]
    add_box(scene, "lining_south", (6.10, 3.00, 0.03), (0.0, 1.52, -2.48), 0, plaster, extras)
    add_box(scene, "lining_north_l", (2.46, 3.00, 0.03), (-1.87, 1.52, 2.48), 0, plaster, extras)
    add_box(scene, "lining_north_r", (2.46, 3.00, 0.03), (1.87, 1.52, 2.48), 0, plaster, extras)
    add_box(scene, "lining_north_door_l", (0.10, 2.16, 0.04), (-0.62, 1.08, 2.47), 0, plaster, extras)
    add_box(scene, "lining_north_door_r", (0.10, 2.16, 0.04), (0.62, 1.08, 2.47), 0, plaster, extras)
    add_box(scene, "lining_north_door_head", (1.34, 0.86, 0.04), (0.0, 2.62, 2.47), 0, plaster, extras)
    # Fog just outside the back door so the alley reads as fog, not a brick wall.
    add_box(scene, "door_fog_near", (1.18, 2.12, 0.03), (0.0, 1.08, 2.86), 0, mats["fog_blank"], extras)
    from dress_rooms import add_box as add_door_box

    add_door_box(scene, "back_door_leaf", (1.08, 2.08, 0.06), (0.0, 1.04, 2.54), 0, mats["shop_wood"], extras)
    add_door_box(scene, "back_door_panel_tl", (0.40, 0.78, 0.018), (-0.24, 1.52, 2.50), 0, mats["beam_wood"], extras)
    add_door_box(scene, "back_door_panel_tr", (0.40, 0.78, 0.018), (0.24, 1.52, 2.50), 0, mats["beam_wood"], extras)
    add_door_box(scene, "back_door_panel_bl", (0.40, 0.78, 0.018), (-0.24, 0.56, 2.50), 0, mats["beam_wood"], extras)
    add_door_box(scene, "back_door_panel_br", (0.40, 0.78, 0.018), (0.24, 0.56, 2.50), 0, mats["beam_wood"], extras)
    add_door_box(scene, "back_door_knob", (0.04, 0.04, 0.04), (0.40, 1.02, 2.48), 0, mats["apothecary_brass"], extras)
    add_box(scene, "back_door_frame_l", (0.10, 2.22, 0.12), (-0.62, 1.08, 2.52), 0, mats["shop_wood"], extras)
    add_box(scene, "back_door_frame_r", (0.10, 2.22, 0.12), (0.62, 1.08, 2.52), 0, mats["shop_wood"], extras)
    add_box(scene, "back_door_frame_head", (1.34, 0.10, 0.12), (0.0, 2.16, 2.52), 0, mats["shop_wood"], extras)
    add_box(scene, "lining_west_s", (0.03, 3.00, 1.16), (-3.08, 1.52, -1.90), 0, plaster, extras)
    add_box(scene, "lining_west_n", (0.03, 3.00, 2.30), (-3.08, 1.52, 1.30), 0, plaster, extras)
    add_box(scene, "lining_west_head", (0.03, 0.70, 1.40), (-3.08, 2.70, -0.60), 0, plaster, extras)
    add_box(scene, "lining_west_sill", (0.03, 1.16, 1.40), (-3.08, 0.60, -0.60), 0, plaster, extras)
    add_box(scene, "lining_east", (0.03, 3.00, 5.00), (3.08, 1.52, 0.0), 0, plaster, extras)


def _shop_units(scene, mats, extras) -> None:
    _shelf_unit(scene, mats, extras, "left_unit", origin=(-2.92, 0.0, 1.35), yaw=90, width=1.90, depth=0.40, height=2.46)
    _shelf_unit(scene, mats, extras, "right_unit", origin=(2.92, 0.0, 1.55), yaw=-90, width=1.78, depth=0.40, height=2.46)
    for i, y in enumerate((1.38, 1.80)):
        _bracket_shelf(scene, mats, extras, f"wall_shelf_{i}", (-3.00, y, -1.52), 90, 0.74)
    _pack_unit(scene, mats, extras, "left_unit", origin=(-2.72, 0.0, 1.35), yaw=90, width=1.74)
    _pack_unit(scene, mats, extras, "right_unit", origin=(2.72, 0.0, 1.55), yaw=-90, width=1.62)
    _pack_brackets(scene, mats, extras)
    _left_counter_row(scene, mats, extras)


def _shelf_unit(scene, mats, extras, name, origin, yaw, width, depth, height) -> None:
    from dress_rooms import add_box

    wood = mats["shop_wood"]
    add_box(scene, f"{name}_back", (width, height, 0.03), _yaw_point(origin, yaw, (0, height / 2, -depth / 2 + 0.02)), yaw, wood, extras)
    add_box(scene, f"{name}_side_l", (0.045, height, depth), _yaw_point(origin, yaw, (-width / 2, height / 2, 0)), yaw, wood, extras)
    add_box(scene, f"{name}_side_r", (0.045, height, depth), _yaw_point(origin, yaw, (width / 2, height / 2, 0)), yaw, wood, extras)
    add_box(scene, f"{name}_base", (width, 0.82, depth), _yaw_point(origin, yaw, (0, 0.41, 0)), yaw, wood, extras)
    add_box(scene, f"{name}_counter", (width + 0.02, 0.04, depth + 0.04), _yaw_point(origin, yaw, (0, 0.84, 0.01)), yaw, mats["counter_top"], extras)
    add_box(scene, f"{name}_top", (width + 0.04, 0.05, depth + 0.02), _yaw_point(origin, yaw, (0, height, 0)), yaw, wood, extras)
    add_box(scene, f"{name}_cornice", (width + 0.08, 0.06, depth + 0.06), _yaw_point(origin, yaw, (0, height + 0.04, 0)), yaw, wood, extras)
    for i, y in enumerate((0.88, 1.26, 1.64, 2.02, 2.36)):
        add_box(scene, f"{name}_shelf_{i}", (width - 0.06, 0.028, depth - 0.04), _yaw_point(origin, yaw, (0, y, 0.01)), yaw, wood, extras)
    for row, y in enumerate((0.18, 0.40, 0.62)):
        for col, x in enumerate((-width * 0.24, width * 0.24)):
            add_box(scene, f"{name}_drawer_{row}_{col}", (width * 0.42, 0.18, 0.02), _yaw_point(origin, yaw, (x, y, depth / 2 - 0.01)), yaw, wood, extras)
            add_box(scene, f"{name}_pull_{row}_{col}", (0.055, 0.014, 0.018), _yaw_point(origin, yaw, (x, y, depth / 2 + 0.012)), yaw, mats["apothecary_brass"], extras)
    add_box(scene, f"{name}_door", (width * 0.42, 0.52, 0.02), _yaw_point(origin, yaw, (width * 0.24, 0.40, depth / 2 - 0.008)), yaw, wood, extras)


def _bracket_shelf(scene, mats, extras, name, origin, yaw, width) -> None:
    from dress_rooms import add_box

    add_box(scene, f"{name}_board", (width, 0.028, 0.18), origin, yaw, mats["shop_wood"], extras)
    add_box(scene, f"{name}_bracket_l", (0.022, 0.12, 0.14), _yaw_point((origin[0], origin[1] - 0.07, origin[2]), yaw, (-width * 0.38, 0, -0.02)), yaw, mats["shop_wood"], extras)
    add_box(scene, f"{name}_bracket_r", (0.022, 0.12, 0.14), _yaw_point((origin[0], origin[1] - 0.07, origin[2]), yaw, (width * 0.38, 0, -0.02)), yaw, mats["shop_wood"], extras)


def _pack_unit(scene, mats, extras, name: str, origin, yaw, width: float) -> None:
    rows = (
        (0.898, 0.20, "jars"),
        (1.278, 0.26, "bottles"),
        (1.658, 0.24, "mixed"),
        (2.038, 0.26, "bottles"),
        (2.378, 0.16, "small"),
    )
    count = 0
    for y, height, kind in rows:
        # Wine-bottle meshes are about 7.5 cm across. A tighter pitch fuses the row into a painted strip.
        step = 0.078 if kind != "small" else 0.062
        span = width - 0.16
        n = max(10, int(span / step))
        start = -((n - 1) * step) / 2
        for depth_i, local_z in enumerate((0.055, -0.050)):
            for i in range(n):
                if depth_i == 1 and kind in ("jars", "mixed") and i % 3 == 1:
                    continue
                local_x = start + i * step + (0.02 if depth_i else 0.0)
                pos = _yaw_point((origin[0], y, origin[2]), yaw, (local_x, 0, local_z))
                facing = yaw + ((i * 17) % 11) - 5
                bottle_scale = 0.54 + 0.03 * (i % 3)
                if depth_i == 0 and kind == "mixed" and i % 4 == 3:
                    STOCK.place_book(scene, f"{name}_book_{count}", pos, yaw, count, 1.08)
                elif depth_i == 0 and kind == "jars" and i % 3 == 1:
                    STOCK.place_beaker(scene, f"{name}_jar_{count}", pos, facing, 0.72 + 0.04 * (i % 3), large=True)
                elif depth_i == 0 and kind == "jars" and i % 4 == 0:
                    _tin(scene, mats, extras, f"{name}_tin_{count}", pos)
                elif kind == "jars":
                    STOCK.place_beaker(scene, f"{name}_jar_{count}", pos, facing, 1.55 + 0.08 * (i % 3))
                elif depth_i == 0 and kind == "small" and i % 5 == 0:
                    _tin(scene, mats, extras, f"{name}_tin_{count}", pos)
                elif kind == "small":
                    STOCK.place_wine(scene, f"{name}_small_{count}", pos, facing, i + depth_i, 0.42)
                elif depth_i == 0 and kind == "bottles" and i % 7 == 6:
                    STOCK.place_book(scene, f"{name}_book_{count}", pos, yaw, count + 3, 1.02)
                elif kind == "bottles" and i % 6 == 5:
                    STOCK.place_beaker(scene, f"{name}_jar_{count}", pos, facing, 1.22)
                elif depth_i == 0 and kind == "mixed" and i % 5 == 0:
                    STOCK.place_beaker(scene, f"{name}_beaker_{count}", pos, facing, 1.28)
                elif i % 5 == 0:
                    STOCK.place_chem(scene, f"{name}_chem_{count}", pos, facing, i + depth_i + int(y * 3), 2.35)
                else:
                    STOCK.place_wine(scene, f"{name}_wine_{count}", pos, facing, i + int(y * 7), bottle_scale)
                count += 1
    book_x = width * 0.32
    for i in range(4):
        STOCK.place_book(scene, f"{name}_books_low_{i}", _yaw_point((origin[0], 0.898, origin[2]), yaw, (book_x + i * 0.042, 0, 0.05)), yaw, i, 1.04)
        STOCK.place_book(scene, f"{name}_books_mid_{i}", _yaw_point((origin[0], 1.658, origin[2]), yaw, (-book_x + i * 0.042, 0, 0.05)), yaw + (6 if i == 3 else 0), i + 4, 1.06)
    _tin(scene, mats, extras, f"{name}_tin_top", _yaw_point((origin[0], 2.378, origin[2]), yaw, (width * 0.36, 0.0, 0.03)))
    from dress_rooms import add_box

    add_box(
        scene,
        f"{name}_box_top",
        (0.16, 0.08, 0.10),
        _yaw_point((origin[0], 2.418, origin[2]), yaw, (width * 0.18, 0.0, 0.03)),
        yaw,
        mats["shop_wood"],
        extras,
    )
    if name == "left_unit":
        _stone_mortar(scene, mats, extras, _yaw_point((origin[0], 0.898, origin[2]), yaw, (-width * 0.34, 0, 0.10)))
        for i in range(3):
            STOCK.place_book(scene, f"{name}_books_front_{i}", _yaw_point((origin[0], 1.278, origin[2]), yaw, (width * 0.28 + i * 0.040, 0, 0.10)), yaw, i + 8, 1.0)
            STOCK.place_book(scene, f"{name}_books_shelf_{i}", _yaw_point((origin[0], 1.658, origin[2]), yaw, (-width * 0.22 + i * 0.040, 0, 0.10)), yaw, i + 11, 1.02)
    if name == "right_unit":
        _cyl(scene, f"{name}_canister", 0.058, 0.17, _yaw_point((origin[0], 0.898, origin[2]), yaw, (-width * 0.34, 0.085, 0.05)), mats["dull_tin"], extras)


def _pack_brackets(scene, mats, extras) -> None:
    for shelf, y in enumerate((1.398, 1.818)):
        for i in range(8):
            pos = (-2.90, y, -1.84 + i * 0.078)
            if i % 3 == 0:
                STOCK.place_chem(scene, f"wall_shelf_{shelf}_bottle_{i}", pos, 90, i + shelf, 2.20)
            else:
                STOCK.place_wine(scene, f"wall_shelf_{shelf}_bottle_{i}", pos, 90, i + shelf, 0.50)
    _tin(scene, mats, extras, "wall_shelf_tin", (-2.90, 1.398, -1.14))
    STOCK.place_beaker(scene, "wall_shelf_jar", (-2.90, 1.818, -1.14), 90, 0.92)
    from dress_rooms import add_box

    add_box(scene, "wall_shelf_box", (0.12, 0.07, 0.09), (-2.90, 1.433, -1.08), 90, mats["shop_wood"], extras)


def _left_counter_row(scene, mats, extras) -> None:
    for i in range(10):
        pos = (-2.54, 0.86, 0.52 + i * 0.118)
        STOCK.place_wine(scene, f"left_counter_bottle_{i}", pos, 90, i, 0.56 + 0.02 * (i % 3))
    _paper_sheet(scene, mats, extras, "left_counter_paper", (0.20, 0.15), (-2.48, 0.868, 1.98), 8, mats["aged_paper"], lying=True)


def _counter(scene, mats, extras) -> None:
    from dress_rooms import add_box

    c = COUNTER
    add_box(scene, "apothecary_counter_top", (c["w"], 0.055, c["d"]), (c["x"], c["top"] - 0.022, c["z"]), 0, mats["counter_top"], extras)
    add_box(scene, "apothecary_counter_lip", (c["w"] + 0.03, 0.02, c["d"] + 0.03), (c["x"], c["top"] + 0.002, c["z"]), 0, mats["counter_top"], extras)
    add_box(scene, "apothecary_counter_front", (c["w"], c["top"] - 0.06, 0.045), (c["x"], (c["top"] - 0.06) / 2, c["z"] - c["d"] / 2 + 0.02), 0, mats["shop_wood"], extras)
    add_box(scene, "apothecary_counter_back", (c["w"], c["top"] - 0.06, 0.04), (c["x"], (c["top"] - 0.06) / 2, c["z"] + c["d"] / 2 - 0.02), 0, mats["shop_wood"], extras)
    add_box(scene, "apothecary_counter_side_l", (0.04, c["top"] - 0.06, c["d"]), (c["x"] - c["w"] / 2, (c["top"] - 0.06) / 2, c["z"]), 0, mats["shop_wood"], extras)
    add_box(scene, "apothecary_counter_side_r", (0.04, c["top"] - 0.06, c["d"]), (c["x"] + c["w"] / 2, (c["top"] - 0.06) / 2, c["z"]), 0, mats["shop_wood"], extras)
    for i, x in enumerate((-1.05, -0.15, 0.75)):
        add_box(scene, f"apothecary_counter_panel_{i}", (0.78, 0.50, 0.018), (c["x"] + x, 0.42, c["z"] - c["d"] / 2 - 0.008), 0, mats["shop_wood"], extras)
        add_box(scene, f"apothecary_counter_rail_{i}", (0.80, 0.03, 0.02), (c["x"] + x, 0.68, c["z"] - c["d"] / 2 - 0.01), 0, mats["shop_wood"], extras)
    add_box(scene, "hidden_drawer_front", (0.50, 0.15, 0.02), (0.42, 0.28, c["z"] - c["d"] / 2 - 0.014), 0, mats["shop_wood"], extras)
    add_box(scene, "hidden_drawer_pull", (0.08, 0.016, 0.02), (0.42, 0.28, c["z"] - c["d"] / 2 - 0.030), 0, mats["apothecary_brass"], extras)


def _counter_goods(scene, mats, extras) -> None:
    # Keep the plate goods on the span the wide-counter camera actually frames.
    _flat_book(scene, mats, extras, "counter_book_lower", (-0.74, COUNTER["top"] + 0.024, 0.46), 6, mats["leather"], 0.32, 0.22)
    _flat_book(scene, mats, extras, "counter_book_upper", (-0.72, COUNTER["top"] + 0.072, 0.46), -4, mats["book_red"], 0.30, 0.20)
    _paper_sheet(scene, mats, extras, "counter_sheet", (0.30, 0.22), (-0.70, COUNTER["top"] + 0.004, 0.30), -12, mats["wall_paper_c"], lying=True)
    _root_bundle(scene, mats, extras, (-0.08, COUNTER["top"], 0.34))
    _paper_sheet(scene, mats, extras, "counter_ledger_paper", (0.28, 0.20), (-0.52, COUNTER["top"] + 0.004, 0.34), 12, mats["wall_paper_a"], lying=True)
    STOCK.place_ledger(scene, "counter_ledger", (-0.48, COUNTER["top"] + 0.004, 0.52), 8, 1.90)
    _paper_sheet(scene, mats, extras, "counter_ledger_label", (0.16, 0.08), (-0.34, COUNTER["top"] + 0.052, 0.46), 8, mats["aged_paper"], lying=True)
    _metal_mortar(scene, mats, extras, (0.76, COUNTER["top"], 0.36))


def _flat_book(scene, mats, extras, name, pos, yaw, cover, length, width) -> None:
    from dress_rooms import add_box

    x, y, z = pos
    add_box(scene, f"{name}_pages", (length * 0.92, 0.062, width * 0.90), (x, y, z), yaw, mats["page_block"], extras)
    add_box(scene, f"{name}_cover", (length, 0.022, width), (x, y + 0.040, z), yaw, cover, extras)
    add_box(scene, f"{name}_back", (length, 0.022, width), (x, y - 0.038, z), yaw, cover, extras)
    add_box(scene, f"{name}_spine", (0.030, 0.086, width), (x - length * 0.46, y, z), yaw, cover, extras)


def _book_upright(scene, mats, extras, name, pos, yaw, red: bool) -> None:
    from dress_rooms import add_box

    cover = mats["book_red"] if red else mats["leather"]
    add_box(scene, name, (0.046, 0.26, 0.16), (pos[0], pos[1] + 0.130, pos[2]), yaw, cover, extras)
    add_box(scene, f"{name}_pages", (0.034, 0.24, 0.14), (pos[0], pos[1] + 0.130, pos[2]), yaw, mats["page_block"], extras)


def _book_stack_upright(scene, mats, extras, name, pos, yaw, red: bool) -> None:
    for i in range(4):
        _book_upright(scene, mats, extras, f"{name}_{i}", _yaw_point(pos, yaw, (i * 0.040, 0, 0)), yaw + (5 if i == 3 else 0), red=red and i != 1)


def _tin(scene, mats, extras, name, pos) -> None:
    _cyl(scene, name, 0.040, 0.068, (pos[0], pos[1] + 0.034, pos[2]), mats["dull_tin"], extras, segments=14)
    _cyl(scene, f"{name}_lid", 0.043, 0.012, (pos[0], pos[1] + 0.072, pos[2]), mats["dull_tin"], extras, segments=14)


def _stone_mortar(scene, mats, extras, pos) -> None:
    _lathe(
        scene,
        "left_shelf_mortar",
        (
            (0.0, 0.0),
            (0.048, 0.0),
            (0.058, 0.012),
            (0.070, 0.055),
            (0.074, 0.078),
            (0.062, 0.078),
            (0.054, 0.050),
            (0.040, 0.024),
            (0.0, 0.020),
        ),
        pos,
        mats["stone_mortar"],
        extras,
        36,
    )
    _lathe(
        scene,
        "left_shelf_pestle",
        (
            (0.0, 0.0),
            (0.016, 0.0),
            (0.022, 0.018),
            (0.014, 0.040),
            (0.010, 0.090),
            (0.014, 0.118),
            (0.0, 0.124),
        ),
        (pos[0] + 0.028, pos[1] + 0.02, pos[2]),
        mats["stone_mortar"],
        extras,
        20,
    )


def _metal_mortar(scene, mats, extras, pos) -> None:
    brass = mats["mortar_brass"]
    _lathe(
        scene,
        "counter_mortar",
        (
            (0.0, 0.0),
            (0.052, 0.0),
            (0.060, 0.014),
            (0.044, 0.030),
            (0.066, 0.048),
            (0.086, 0.086),
            (0.098, 0.128),
            (0.104, 0.154),
            (0.094, 0.168),
            (0.078, 0.158),
            (0.062, 0.122),
            (0.046, 0.082),
            (0.0, 0.064),
        ),
        pos,
        brass,
        extras,
        48,
    )
    _lathe(
        scene,
        "counter_mortar_inside",
        (
            (0.0, 0.068),
            (0.042, 0.074),
            (0.060, 0.114),
            (0.074, 0.154),
            (0.0, 0.154),
        ),
        pos,
        mats["mortar_inside"],
        extras,
        40,
    )
    _cyl(scene, "counter_mortar_foot_ring", 0.052, 0.016, (pos[0], pos[1] + 0.020, pos[2]), brass, extras, segments=32, caps=False)
    _cyl(scene, "counter_mortar_rim", 0.100, 0.014, (pos[0], pos[1] + 0.160, pos[2]), brass, extras, segments=40, caps=False)
    _lathe(
        scene,
        "counter_pestle",
        (
            (0.0, 0.0),
            (0.022, 0.0),
            (0.028, 0.016),
            (0.020, 0.040),
            (0.012, 0.078),
            (0.011, 0.168),
            (0.016, 0.198),
            (0.014, 0.216),
            (0.0, 0.222),
        ),
        (pos[0] + 0.012, pos[1] + 0.070, pos[2] - 0.004),
        brass,
        extras,
        28,
    )


def _root_bundle(scene, mats, extras, pos) -> None:
    from dress_rooms import add_box

    x, y, z = pos
    _cyl(scene, "counter_root_tie", 0.010, 0.030, (x, y + 0.030, z), mats["beam_wood"], extras, pitch=90)
    roots = (
        (-0.070, 0.012, 18, 0.34, 0.020),
        (-0.028, 0.034, -12, 0.38, 0.018),
        (0.030, -0.020, 24, 0.32, 0.021),
        (0.066, 0.016, -20, 0.36, 0.017),
        (0.010, -0.044, 8, 0.30, 0.019),
        (-0.044, 0.042, 30, 0.33, 0.016),
        (0.042, 0.036, -28, 0.31, 0.017),
        (-0.016, -0.012, 6, 0.28, 0.016),
        (0.018, 0.008, 14, 0.27, 0.015),
        (-0.054, -0.028, -8, 0.26, 0.016),
        (0.050, -0.034, 10, 0.27, 0.015),
    )
    for i, (dx, dz, yaw, length, radius) in enumerate(roots):
        _cyl(scene, f"counter_root_{i}", radius * 0.55, length, (x + dx, y + 0.026, z + dz), mats["root_wood"], extras, yaw=yaw, pitch=84, segments=10)
        _cyl(scene, f"counter_root_tip_{i}", radius * 0.28, length * 0.28, (x + dx * 1.4, y + 0.022, z + dz * 1.3), mats["root_wood"], extras, yaw=yaw + 8, pitch=78, segments=8)
    leaves = ([], [], [], [])
    for i in range(18):
        ang = i * 20
        _leaflet(
            leaves,
            (x + 0.02 * math.cos(math.radians(ang)), y + 0.05 + 0.01 * (i % 3), z + 0.02 * math.sin(math.radians(ang))),
            ang,
            28 + (i % 5) * 8,
            0.038 + 0.006 * (i % 4),
            0.016,
        )
    _emit_mesh(scene, "counter_root_leaves", leaves, mats["herb_leaf"], extras)
    add_box(scene, "counter_root_scrap_a", (0.05, 0.006, 0.03), (x + 0.10, y + 0.005, z + 0.05), 28, mats["dried_goods"], extras)
    add_box(scene, "counter_root_scrap_b", (0.04, 0.006, 0.024), (x - 0.08, y + 0.005, z + 0.04), -18, mats["dried_goods"], extras)
    add_box(scene, "counter_root_scrap_c", (0.034, 0.005, 0.02), (x + 0.02, y + 0.005, z - 0.06), 12, mats["root_wood"], extras)


def _stove(scene, mats, extras) -> None:
    from dress_rooms import add_box

    x, z = STOVE["x"], STOVE["z"]
    iron = mats["cast_iron"]
    for i, (dx, dz) in enumerate(((-0.16, 0.14), (0.16, 0.14), (-0.16, -0.14), (0.16, -0.14))):
        _lathe(
            scene,
            f"stove_foot_{i}",
            ((0.0, 0.0), (0.034, 0.0), (0.028, 0.04), (0.018, 0.10), (0.022, 0.12), (0.0, 0.12)),
            (x + dx, 0.0, z + dz),
            iron,
            extras,
            16,
        )
    _lathe(
        scene,
        "stove_body",
        (
            (0.0, 0.14),
            (0.188, 0.14),
            (0.206, 0.18),
            (0.228, 0.28),
            (0.246, 0.46),
            (0.238, 0.64),
            (0.214, 0.80),
            (0.168, 0.92),
            (0.112, 0.98),
            (0.0, 0.98),
        ),
        (x, 0.0, z),
        iron,
        extras,
        48,
    )
    _cyl(scene, "stove_band_low", 0.252, 0.030, (x, 0.30, z), iron, extras, segments=40)
    _cyl(scene, "stove_band_high", 0.228, 0.026, (x, 0.76, z), iron, extras, segments=40)
    for i, ang in enumerate((0.4, 1.2, 2.0, 2.8, 3.6, 4.4, 5.2)):
        _cyl(
            scene,
            f"stove_rivet_{i}",
            0.012,
            0.016,
            (x + math.cos(ang) * 0.250, 0.52, z + math.sin(ang) * 0.250),
            iron,
            extras,
            pitch=90,
            segments=8,
        )
    _cyl(scene, "stove_ash", 0.20, 0.07, (x, 0.165, z), iron, extras, segments=28)
    add_box(scene, "stove_ash_drawer", (0.20, 0.065, 0.050), (x, 0.22, z + 0.236), 0, iron, extras)
    add_box(scene, "stove_ash_pull", (0.06, 0.014, 0.018), (x, 0.22, z + 0.268), 0, iron, extras)
    _cyl(scene, "stove_door_ring", 0.156, 0.040, (x, 0.50, z + 0.248), iron, extras, pitch=90, segments=36)
    add_box(scene, "stove_firebox", (0.22, 0.24, 0.034), (x, 0.50, z + 0.228), 0, iron, extras)
    _lathe(
        scene,
        "stove_fire",
        ((0.0, 0.0), (0.055, 0.0), (0.070, 0.04), (0.048, 0.09), (0.0, 0.12)),
        (x, 0.42, z + 0.230),
        mats["stove_fire"],
        extras,
        16,
    )
    for i, dx in enumerate((-0.072, -0.036, 0.0, 0.036, 0.072)):
        _cyl(scene, f"stove_bar_{i}", 0.007, 0.18, (x + dx, 0.50, z + 0.268), iron, extras, segments=10)
    add_box(scene, "stove_handle", (0.078, 0.018, 0.028), (x + 0.162, 0.50, z + 0.264), 0, iron, extras)
    _cyl(scene, "stove_handle_knob", 0.016, 0.022, (x + 0.200, 0.50, z + 0.264), iron, extras, pitch=90, segments=12)
    _lathe(
        scene,
        "stove_lid",
        ((0.0, 0.0), (0.168, 0.0), (0.176, 0.012), (0.150, 0.028), (0.070, 0.036), (0.0, 0.036)),
        (x, 0.96, z),
        iron,
        extras,
        36,
    )
    _cyl(scene, "stove_collar", 0.108, 0.080, (x, 1.008, z - 0.02), iron, extras, segments=28)
    _cyl(scene, "stove_flue", 0.112, 0.92, (x, 1.50, z - 0.04), iron, extras, segments=32)
    _cyl(scene, "stove_flue_joint", 0.142, 0.14, (x, 1.98, z - 0.04), iron, extras, segments=32)
    _cyl(scene, "stove_flue_collar_b", 0.128, 0.05, (x, 2.08, z - 0.08), iron, extras, segments=28)
    _cyl(scene, "stove_flue_elbow", 0.118, 0.30, (x, 2.16, z - 0.16), iron, extras, pitch=90, segments=28)
    _cyl(scene, "stove_flue_rise", 0.112, 0.82, (x, 2.56, z - 0.28), iron, extras, segments=32)
    _cyl(scene, "stove_rod", 0.012, 1.22, (x - 0.48, 0.62, z - 0.08), mats["beam_wood"], extras, pitch=12, segments=10)


def _window_dress(scene, mats, extras) -> None:
    from dress_rooms import add_box

    wx, wy, wz = WINDOW["x"], WINDOW["y"], WINDOW["z"]
    half_h, half_w = WINDOW["h"] / 2, WINDOW["w"] / 2
    _yz_panel(scene, "window_fog_far", (1.90, 1.64), (wx - 0.62, wy, wz), mats["fog_blank"], extras)
    _yz_panel(scene, "window_fog_near", (1.64, 1.40), (wx - 0.28, wy, wz), mats["fog_blank"], extras)
    # Each diamond is fogged glass. Lead cames sit in front of those panes.
    lights = (
        ("bl", wy - half_h + 0.028, wy - 0.026, wz - half_w + 0.028, wz - 0.030),
        ("br", wy - half_h + 0.028, wy - 0.026, wz + 0.030, wz + half_w - 0.028),
        ("tl", wy + 0.026, wy + half_h - 0.028, wz - half_w + 0.028, wz - 0.030),
        ("tr", wy + 0.026, wy + half_h - 0.028, wz + 0.030, wz + half_w - 0.028),
    )
    for name, y0, y1, z0, z1 in lights:
        _yz_panel(scene, f"window_rebate_{name}", (z1 - z0 + 0.01, y1 - y0 + 0.01), (wx - 0.018, (y0 + y1) / 2, (z0 + z1) / 2), mats["window_rebate"], extras)
        _diamond_panes(scene, mats, extras, wx - 0.004, y0, y1, z0, z1)
    add_box(scene, "window_backroom_case_l", (0.20, 1.48, 0.16), (wx + 0.06, wy, wz - half_w - 0.09), 0, mats["beam_wood"], extras)
    add_box(scene, "window_backroom_case_r", (0.20, 1.48, 0.16), (wx + 0.06, wy, wz + half_w + 0.09), 0, mats["beam_wood"], extras)
    add_box(scene, "window_backroom_sill", (0.28, 0.10, 1.66), (wx + 0.11, wy - half_h - 0.06, wz), 0, mats["beam_wood"], extras)
    add_box(scene, "window_backroom_head", (0.22, 0.12, 1.66), (wx + 0.06, wy + half_h + 0.08, wz), 0, mats["beam_wood"], extras)
    add_box(scene, "window_reveal_l", (0.12, 1.22, 0.05), (wx + 0.02, wy, wz - half_w + 0.01), 0, mats["beam_wood"], extras)
    add_box(scene, "window_reveal_r", (0.12, 1.22, 0.05), (wx + 0.02, wy, wz + half_w - 0.01), 0, mats["beam_wood"], extras)
    add_box(scene, "window_mullion", (0.062, WINDOW["h"] + 0.02, 0.052), (wx + 0.036, wy, wz), 0, mats["beam_wood"], extras)
    add_box(scene, "window_meeting_rail", (0.058, 0.048, WINDOW["w"]), (wx + 0.036, wy, wz), 0, mats["beam_wood"], extras)
    _diamond_cames(scene, mats, extras, wx + 0.016, wy - half_h + 0.028, wy - 0.026, wz - half_w + 0.028, wz - 0.030)
    _diamond_cames(scene, mats, extras, wx + 0.016, wy - half_h + 0.028, wy - 0.026, wz + 0.030, wz + half_w - 0.028)
    _diamond_cames(scene, mats, extras, wx + 0.016, wy + 0.026, wy + half_h - 0.028, wz - half_w + 0.028, wz - 0.030)
    _diamond_cames(scene, mats, extras, wx + 0.016, wy + 0.026, wy + half_h - 0.028, wz + 0.030, wz + half_w - 0.028)


def _clip_poly_rect(poly, y0, y1, z0, z1):
    def clip(pts, inside, intersect):
        if not pts:
            return []
        out = []
        prev = pts[-1]
        prev_in = inside(prev)
        for cur in pts:
            cur_in = inside(cur)
            if cur_in:
                if not prev_in:
                    out.append(intersect(prev, cur))
                out.append(cur)
            elif prev_in:
                out.append(intersect(prev, cur))
            prev, prev_in = cur, cur_in
        return out

    def hit_y(a, b, y):
        t = 0.0 if abs(b[0] - a[0]) < 1e-9 else (y - a[0]) / (b[0] - a[0])
        return (y, a[1] + (b[1] - a[1]) * t)

    def hit_z(a, b, z):
        t = 0.0 if abs(b[1] - a[1]) < 1e-9 else (z - a[1]) / (b[1] - a[1])
        return (a[0] + (b[0] - a[0]) * t, z)

    pts = clip(poly, lambda p: p[0] >= y0 - 1e-6, lambda a, b: hit_y(a, b, y0))
    pts = clip(pts, lambda p: p[0] <= y1 + 1e-6, lambda a, b: hit_y(a, b, y1))
    pts = clip(pts, lambda p: p[1] >= z0 - 1e-6, lambda a, b: hit_z(a, b, z0))
    pts = clip(pts, lambda p: p[1] <= z1 + 1e-6, lambda a, b: hit_z(a, b, z1))
    return pts


def _diamond_panes(scene, mats, extras, x, y0, y1, z0, z1) -> None:
    """Each diamond is a fogged glass solid. Lead cames sit in front of these panes."""
    spacing = 0.118
    thickness = 0.008
    c0 = math.floor((z0 - y1) / spacing) * spacing
    d0 = math.floor((z0 + y0) / spacing) * spacing
    n = 0
    c = c0
    while c <= z1 - y0 + spacing:
        d = d0
        while d <= z1 + y1 + spacing:
            raw = []
            for cc, dd in ((c, d), (c + spacing, d), (c + spacing, d + spacing), (c, d + spacing)):
                raw.append(((dd - cc) / 2.0, (dd + cc) / 2.0))
            clipped = _clip_poly_rect(raw, y0, y1, z0, z1)
            if len(clipped) >= 3:
                positions, normals, uvs, indices = [], [], [], []
                cy = sum(p[0] for p in clipped) / len(clipped)
                cz = sum(p[1] for p in clipped) / len(clipped)
                u_off = ((n * 0.37) % 1.0)
                v_off = ((n * 0.19) % 1.0)

                def pane_uv(py, pz):
                    return (((pz - z0) / max(1e-4, z1 - z0) + u_off) % 1.0, ((py - y0) / max(1e-4, y1 - y0) + v_off) % 1.0)

                front_x = x + thickness * 0.5
                back_x = x - thickness * 0.5
                front_center = len(positions) // 3
                positions.extend((front_x, cy, cz))
                normals.extend((1.0, 0.0, 0.0))
                uvs.extend(pane_uv(cy, cz))
                front_ring = []
                for py, pz in clipped:
                    front_ring.append(len(positions) // 3)
                    positions.extend((front_x, py, pz))
                    normals.extend((1.0, 0.0, 0.0))
                    uvs.extend(pane_uv(py, pz))
                for i in range(len(front_ring)):
                    indices.extend((front_center, front_ring[i], front_ring[(i + 1) % len(front_ring)]))
                back_center = len(positions) // 3
                positions.extend((back_x, cy, cz))
                normals.extend((-1.0, 0.0, 0.0))
                uvs.extend(pane_uv(cy, cz))
                back_ring = []
                for py, pz in clipped:
                    back_ring.append(len(positions) // 3)
                    positions.extend((back_x, py, pz))
                    normals.extend((-1.0, 0.0, 0.0))
                    uvs.extend(pane_uv(py, pz))
                for i in range(len(back_ring)):
                    indices.extend((back_center, back_ring[(i + 1) % len(back_ring)], back_ring[i]))
                for i in range(len(clipped)):
                    j = (i + 1) % len(clipped)
                    fy0, fz0 = clipped[i]
                    fy1, fz1 = clipped[j]
                    base = len(positions) // 3
                    edge = (
                        (front_x, fy0, fz0),
                        (front_x, fy1, fz1),
                        (back_x, fy1, fz1),
                        (back_x, fy0, fz0),
                    )
                    ny, nz = fz1 - fz0, fy0 - fy1
                    length = math.hypot(ny, nz) or 1.0
                    normal = (0.0, ny / length, nz / length)
                    for p in edge:
                        positions.extend(p)
                        normals.extend(normal)
                        uvs.extend((0.0, 0.0))
                    indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
                scene.add_mesh(
                    f"window_diamond_{int(y0 * 100)}_{int(z0 * 100)}_{n}",
                    positions,
                    normals,
                    uvs,
                    indices,
                    mats["fog_glass"],
                    extras,
                )
                n += 1
            d += spacing
        c += spacing


def _diamond_cames(scene, mats, extras, x, y0, y1, z0, z1) -> None:
    spacing = 0.118
    for family, sign in (("a", 1.0), ("b", -1.0)):
        c = math.floor((z0 - sign * y1) / spacing) * spacing
        limit = z1 - sign * y0 + spacing
        n = 0
        while c <= limit:
            seg = _clip_diagonal(y0, y1, z0, z1, sign, c)
            if seg:
                (ya, za), (yb, zb) = seg
                length = math.hypot(yb - ya, zb - za)
                if length > 0.04:
                    cy, cz = (ya + yb) / 2, (za + zb) / 2
                    pitch = math.degrees(math.atan2(zb - za, yb - ya))
                    from dress_rooms import add_box

                    add_box(
                        scene,
                        f"window_came_{family}_{int(y0 * 100)}_{int(z0 * 100)}_{n}",
                        (0.008, length, 0.007),
                        (x + 0.010, cy, cz),
                        0,
                        mats["lead_came"],
                        extras,
                        pitch=pitch,
                    )
                    n += 1
            c += spacing


def _clip_diagonal(y0, y1, z0, z1, sign, c):
    pts = []
    for y in (y0, y1):
        z = sign * y + c
        if z0 - 1e-6 <= z <= z1 + 1e-6:
            pts.append((y, min(z1, max(z0, z))))
    for z in (z0, z1):
        y = (z - c) / sign
        if y0 - 1e-6 <= y <= y1 + 1e-6:
            pts.append((min(y1, max(y0, y)), z))
    uniq = []
    for p in pts:
        if not any(abs(p[0] - q[0]) < 1e-4 and abs(p[1] - q[1]) < 1e-4 for q in uniq):
            uniq.append(p)
    if len(uniq) < 2:
        return None
    return uniq[0], uniq[1]


def _hanging_herbs(scene, mats, extras) -> None:
    spots = (
        (-2.46, 2.76, 0.96, 0.72, False),
        (-2.32, 2.76, 1.42, 0.66, True),
        (-2.62, 2.74, 0.70, 0.68, False),
        (-2.80, 2.72, -0.06, 0.70, True),
        (-2.52, 2.72, -1.22, 0.62, False),
        (-2.70, 2.70, -1.62, 0.58, True),
        (2.38, 2.76, 1.16, 0.72, False),
        (2.58, 2.76, 1.60, 0.66, True),
        (2.24, 2.74, 1.94, 0.60, False),
        (0.12, 2.76, 1.72, 0.54, True),
        (-1.08, 2.74, 1.58, 0.52, False),
        (-1.72, 2.72, -0.18, 0.58, False),
        (-2.18, 2.74, 1.88, 0.62, True),
        (1.85, 2.74, 1.70, 0.56, False),
        (-2.40, 2.74, 0.40, 0.64, True),
        (-2.76, 2.72, -0.86, 0.62, False),
        (2.46, 2.74, 1.38, 0.66, False),
        (-0.42, 2.76, 1.64, 0.52, True),
        (-2.58, 2.74, 1.22, 0.64, False),
        (-2.68, 2.72, -0.42, 0.60, True),
        (2.32, 2.74, 1.78, 0.58, True),
        (-1.40, 2.74, -0.55, 0.54, False),
    )
    for i, (x, y, z, length, seed) in enumerate(spots):
        _herb_bunch(scene, mats, extras, f"herb_{i}", (x, y, z), length, seed)


def _herb_bunch(scene, mats, extras, name, pos, length, seed: bool) -> None:
    x, y, z = pos
    hang = max(0.56, min(length, 0.78))
    _cyl(scene, f"{name}_tie", 0.022, 0.046, (x, y - 0.01, z), mats["beam_wood"], extras, segments=14)
    _cyl(scene, f"{name}_twine", 0.006, 0.12, (x, y + 0.05, z), mats["beam_wood"], extras, segments=8)
    stems = ([], [], [], [])
    leaves = ([], [], [], [])
    heads = ([], [], [], [])
    stem_count = 34 if not seed else 26
    for i in range(stem_count):
        ang = (i / stem_count) * math.tau + 0.17 * (i % 3)
        crown = 0.010 + 0.046 * ((i % 7) / 6)
        sx = x + math.cos(ang) * crown
        sz = z + math.sin(ang) * crown
        stem_len = hang * (0.70 + 0.26 * ((i * 3) % 5) / 4)
        _stem_mesh(stems, (sx, y - 0.03, sz), stem_len, 0.0028, ang)
        leaf_n = 9 if not seed else 5
        for k in range(leaf_n):
            t = 0.08 + 0.84 * (k / max(1, leaf_n - 1))
            side = -1.0 if (k + i) % 2 == 0 else 1.0
            fan = ang + side * (0.78 + 0.22 * (k % 3))
            reach = 0.018 + 0.062 * t
            lx = sx + math.cos(fan) * reach
            lz = sz + math.sin(fan) * reach
            ly = y - 0.036 - stem_len * t
            _leaflet(
                leaves,
                (lx, ly, lz),
                math.degrees(fan),
                28 + (k % 4) * 11,
                0.058 + 0.012 * (k % 3),
                0.022 + 0.005 * (k % 2),
            )
        if seed:
            for p in range(8):
                pang = ang + p * 0.78
                _seed_pod(
                    heads,
                    (
                        sx + math.cos(pang) * 0.012,
                        y - 0.05 - stem_len - 0.012 * (p % 3),
                        sz + math.sin(pang) * 0.012,
                    ),
                    0.007 + 0.002 * (p % 2),
                )
    _emit_mesh(scene, f"{name}_stems", stems, mats["herb_stem"], extras)
    _emit_mesh(scene, f"{name}_leaves", leaves, mats["herb_leaf"], extras)
    if seed:
        _emit_mesh(scene, f"{name}_seeds", heads, mats["herb_seed"], extras)


def _papers_and_curtain(scene, mats, extras) -> None:
    from dress_rooms import add_box

    # Papers sit on the plaster between the window and the stove, readable from the room.
    _paper_sheet(scene, mats, extras, "wall_paper_a", (0.36, 0.40), (-2.955, 1.56, -1.08), 3, mats["wall_paper_a"], lying=False, wall=True)
    _paper_sheet(scene, mats, extras, "wall_paper_b", (0.34, 0.38), (-2.955, 1.12, -1.06), -5, mats["wall_paper_b"], lying=False, wall=True)
    _paper_sheet(scene, mats, extras, "wall_paper_c", (0.36, 0.40), (-2.955, 2.16, -1.10), 4, mats["wall_paper_c"], lying=False, wall=True)
    _paper_sheet(scene, mats, extras, "wall_paper_d", (0.30, 0.46), (-2.955, 1.64, 0.18), -4, mats["wall_paper_b"], lying=False, wall=True)
    _paper_sheet(scene, mats, extras, "wall_paper_e", (0.38, 0.50), (-2.55, 1.78, -2.442), -90, mats["wall_paper_a"], lying=False, wall=True)
    add_box(scene, "wall_paper_pin_a", (0.018, 0.018, 0.018), (-2.940, 1.73, -1.06), 0, mats["apothecary_brass"], extras)
    add_box(scene, "wall_paper_pin_b", (0.018, 0.018, 0.018), (-2.940, 1.28, -1.04), 0, mats["apothecary_brass"], extras)
    add_box(scene, "wall_paper_pin_c", (0.018, 0.018, 0.018), (-2.940, 2.33, -1.08), 0, mats["apothecary_brass"], extras)
    add_box(scene, "wall_paper_pin_d", (0.018, 0.018, 0.018), (-2.940, 1.84, 0.18), 0, mats["apothecary_brass"], extras)
    add_box(scene, "shop_curtain", (1.35, 2.15, 0.04), (0.15, 1.15, -2.42), 0, mats["curtain"], extras)
    add_box(scene, "shop_curtain_fold", (0.18, 2.15, 0.06), (-0.52, 1.15, -2.40), 0, mats["curtain"], extras)
    add_box(scene, "shop_curtain_fold_b", (0.14, 2.15, 0.05), (-0.28, 1.15, -2.39), 8, mats["curtain"], extras)
    add_box(scene, "shop_curtain_fold_c", (0.12, 2.15, 0.05), (0.42, 1.15, -2.39), -10, mats["curtain"], extras)


def _play_furniture(scene, mats) -> None:
    from dress_rooms import MODELS as MODEL_ROOT
    from dress_rooms import append_gltf

    append_gltf(scene, MODEL_ROOT / "wooden_stool_01", "hearth_stool", (-2.05, 0.0, -0.85), 15, (1, 1, 1))
    append_gltf(scene, MODEL_ROOT / "dining_chair_02", "hearth_chair", (-0.70, 0.0, -1.85), 20, (1, 1, 1))
    append_gltf(scene, MODEL_ROOT / "fishermans_hat", "chair_hat", (-0.70, 0.48, -1.85), 20, (1, 1, 1))


def _balance_beam(scene, name, pos, yaw, material, extras) -> None:
    """A tapered brass beam. A flat bar reads as a card at counter distance."""
    from dress_rooms import transform

    length, height, depth = 0.46, 0.014, 0.018
    positions, normals, uvs, indices = [], [], [], []
    stations = 9
    rings = []
    for i in range(stations):
        t = i / (stations - 1)
        x = (t - 0.5) * length
        taper = 0.62 + 0.38 * math.sin(t * math.pi)
        hy, hz = height * 0.5 * taper, depth * 0.5 * taper
        ring = (
            (x, -hy, -hz),
            (x, -hy, hz),
            (x, hy, hz),
            (x, hy, -hz),
        )
        rings.append(ring)
    for i in range(stations - 1):
        for c in range(4):
            a = rings[i][c]
            b = rings[i][(c + 1) % 4]
            d = rings[i + 1][c]
            e = rings[i + 1][(c + 1) % 4]
            nx = 0.0
            ny = (a[1] + b[1]) * 0.5
            nz = (a[2] + b[2]) * 0.5
            length_n = math.hypot(ny, nz) or 1.0
            base = len(positions) // 3
            for p in (a, b, e, d):
                positions.extend(p)
                normals.extend((nx, ny / length_n, nz / length_n))
                uvs.extend((0.0, 0.0))
            indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    for end, sign in ((rings[0], -1.0), (rings[-1], 1.0)):
        base = len(positions) // 3
        for p in end:
            positions.extend(p)
            normals.extend((sign, 0.0, 0.0))
            uvs.extend((0.0, 0.0))
        if sign < 0:
            indices.extend((base, base + 2, base + 1, base, base + 3, base + 2))
        else:
            indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    positions, normals = transform(positions, normals, pos, yaw, 0)
    scene.add_mesh(name, positions, normals, uvs, indices, material, extras)


def _balance(scene, mats, extras, pos) -> None:
    x, y, z = pos
    brass = mats["apothecary_brass"]
    wood = mats["shop_wood"]
    _lathe(
        scene,
        "balance_base",
        ((0.0, 0.0), (0.168, 0.0), (0.176, 0.012), (0.162, 0.028), (0.0, 0.028)),
        (x, y, z),
        wood,
        extras,
        28,
    )
    _lathe(
        scene,
        "balance_column",
        (
            (0.0, 0.0),
            (0.034, 0.0),
            (0.028, 0.018),
            (0.016, 0.070),
            (0.022, 0.150),
            (0.014, 0.230),
            (0.020, 0.310),
            (0.012, 0.348),
            (0.0, 0.356),
        ),
        (x, y + 0.028, z),
        brass,
        extras,
        32,
    )
    _balance_beam(scene, "balance_beam", (x, y + 0.404, z), 8, brass, extras)
    _cyl(scene, "balance_pointer", 0.0035, 0.108, (x, y + 0.348, z), brass, extras, segments=10)
    _cyl(scene, "balance_fulcrum", 0.016, 0.038, (x, y + 0.396, z), brass, extras, pitch=90, segments=18)
    for side, sx in (("l", -0.196), ("r", 0.196)):
        px = x + sx * math.cos(math.radians(8))
        pz = z - sx * math.sin(math.radians(8))
        _cyl(scene, f"balance_hook_{side}", 0.007, 0.024, (px, y + 0.388, pz), brass, extras, segments=12)
        for chain, offset in enumerate((-0.018, 0.0, 0.018)):
            cx = px + offset * math.cos(math.radians(8))
            cz = pz - offset * math.sin(math.radians(8))
            for link in range(8):
                ly = y + 0.366 - link * 0.018
                _ring(
                    scene,
                    f"balance_chain_{side}_{chain}_{link}",
                    0.009,
                    0.0022,
                    (cx, ly, cz),
                    brass,
                    extras,
                    yaw=(8 if link % 2 == 0 else 98),
                )
        _lathe(
            scene,
            f"balance_pan_{side}",
            (
                (0.0, 0.0),
                (0.062, 0.0),
                (0.074, 0.012),
                (0.070, 0.026),
                (0.054, 0.020),
                (0.0, 0.008),
            ),
            (px, y + 0.210, pz),
            brass,
            extras,
            28,
        )
    for i, dx in enumerate((-0.08, -0.04, 0.05)):
        _cyl(scene, f"balance_weight_{i}", 0.012 + 0.003 * i, 0.016 + 0.004 * i, (x + dx, y + 0.046, z + 0.04), brass, extras, segments=14)


def _paper_sheet(scene, mats, extras, name, size, pos, yaw, material, lying=False, wall=False) -> None:
    w, h = size
    cols, rows = 8, 10
    positions, normals, uvs, indices = [], [], [], []
    thick = 0.0046

    def point(u, v, front=True):
        curl = 0.016 * ((u - 0.5) ** 2) + 0.010 * ((v - 0.5) ** 2)
        if wall and u > 0.70 and v > 0.72:
            curl += 0.028 * (u - 0.70) * (v - 0.72)
        edge = 0.005 * max(0.0, abs(u - 0.5) - 0.42) + 0.004 * max(0.0, abs(v - 0.5) - 0.42)
        if lying:
            x = (u - 0.5) * w
            z = (v - 0.5) * h
            y = curl + edge + (thick if front else 0.0)
            n = (0.0, 1.0, 0.0)
        elif wall:
            x = curl + edge + (thick if front else 0.0)
            y = (v - 0.5) * h
            z = (u - 0.5) * w
            n = (1.0, 0.0, 0.0)
        else:
            x = (u - 0.5) * w
            y = (v - 0.5) * h
            z = curl + edge + (thick if front else 0.0)
            n = (0.0, 0.0, 1.0)
        return (x, y, z), n

    def add_vert(local, normal, uv):
        yaw_r = math.radians(yaw or 0)
        cy, sy = math.cos(yaw_r), math.sin(yaw_r)
        x, y, z = local
        rx = x * cy + z * sy
        rz = -x * sy + z * cy
        nx, ny, nz = normal
        positions.extend((rx + pos[0], y + pos[1], rz + pos[2]))
        normals.extend((nx * cy + nz * sy, ny, -nx * sy + nz * cy))
        uvs.extend(uv)

    for front in (True, False):
        grid = []
        for j in range(rows + 1):
            row = []
            for i in range(cols + 1):
                u, v = i / cols, j / rows
                local, normal = point(u, v, front)
                if not front:
                    normal = (-normal[0], -normal[1], -normal[2])
                row.append(len(positions) // 3)
                if wall:
                    uv = (1.0 - u, 1.0 - v)
                elif lying:
                    uv = (u, v)
                else:
                    uv = (u, 1.0 - v)
                if not front:
                    uv = (1.0 - uv[0], uv[1])
                add_vert(local, normal, uv)
            grid.append(row)
        for j in range(rows):
            for i in range(cols):
                a, b = grid[j][i], grid[j][i + 1]
                c, d = grid[j + 1][i + 1], grid[j + 1][i]
                if front:
                    indices.extend((a, b, c, a, c, d))
                else:
                    indices.extend((a, c, b, a, d, c))
        if front:
            front_grid = grid
        else:
            back_grid = grid
    edge_mat = mats["paper_edge"]
    edge_pos, edge_nrm, edge_uv, edge_idx = [], [], [], []

    def add_edge(i0, j0, i1, j1):
        corners = (
            front_grid[j0][i0],
            front_grid[j1][i1],
            back_grid[j1][i1],
            back_grid[j0][i0],
        )
        base = len(edge_pos) // 3
        pts = []
        for idx in corners:
            pts.append((positions[idx * 3], positions[idx * 3 + 1], positions[idx * 3 + 2]))
        ax, ay, az = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], pts[1][2] - pts[0][2]
        bx, by, bz = pts[3][0] - pts[0][0], pts[3][1] - pts[0][1], pts[3][2] - pts[0][2]
        nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
        length = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / length, ny / length, nz / length
        for p, uv in zip(pts, ((0, 0), (1, 0), (1, 1), (0, 1))):
            edge_pos.extend(p)
            edge_nrm.extend((nx, ny, nz))
            edge_uv.extend(uv)
        edge_idx.extend((base, base + 1, base + 2, base, base + 2, base + 3))

    for i in range(cols):
        add_edge(i, 0, i + 1, 0)
        add_edge(i + 1, rows, i, rows)
    for j in range(rows):
        add_edge(0, j + 1, 0, j)
        add_edge(cols, j, cols, j + 1)
    scene.add_mesh(name, positions, normals, uvs, indices, material, extras)
    scene.add_mesh(f"{name}_edge", edge_pos, edge_nrm, edge_uv, edge_idx, edge_mat, extras)


def _orient_leaf(local, yaw, pitch):
    yaw_r, pitch_r = math.radians(yaw), math.radians(pitch)
    cy, sy = math.cos(yaw_r), math.sin(yaw_r)
    cp, sp = math.cos(pitch_r), math.sin(pitch_r)
    lx, ly, lz = local
    y1 = ly * cp - lz * sp
    z1 = ly * sp + lz * cp
    return (lx * cy + z1 * sy, y1, -lx * sy + z1 * cy)


def _leaflet(buf, pos, yaw, pitch, length, width) -> None:
    """Solid dried leaflet: curved strip with thickness, not an alpha card."""
    positions, normals, uvs, indices = buf
    stations = 6
    thick = 0.0032
    front = []
    for s in range(stations):
        t = s / (stations - 1)
        half = width * 0.5 * (math.sin(min(1.0, t * 1.08) * math.pi) ** 0.62)
        if s == 0:
            half = width * 0.10
        if s == stations - 1:
            half = width * 0.06
        curl = 0.010 * math.sin(t * math.pi) + 0.006 * math.sin(t * math.tau)
        y = -length * t
        row = []
        for side, u in ((-1.0, 0.18), (0.0, 0.50), (1.0, 0.82)):
            local = (side * half, y, curl + (0.005 if side == 0.0 else 0.0))
            row.append((_orient_leaf(local, yaw, pitch), (u, 0.06 + 0.88 * t)))
        front.append(row)
    nx, ny, nz = _orient_leaf((0.0, 0.18, 1.0), yaw, pitch)
    nlen = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    nx, ny, nz = nx / nlen, ny / nlen, nz / nlen
    base = len(positions) // 3
    for row in front:
        for (lx, ly, lz), uv in row:
            positions.extend((lx + pos[0], ly + pos[1], lz + pos[2]))
            normals.extend((nx, ny, nz))
            uvs.extend(uv)
    for s in range(stations - 1):
        for c in range(2):
            a = base + s * 3 + c
            b = a + 1
            d = a + 3
            e = d + 1
            indices.extend((a, d, b, b, d, e))
    back = len(positions) // 3
    for s in range(stations):
        for c in range(3):
            src = base + s * 3 + c
            positions.extend(
                (
                    positions[src * 3] - nx * thick,
                    positions[src * 3 + 1] - ny * thick,
                    positions[src * 3 + 2] - nz * thick,
                )
            )
            normals.extend((-nx, -ny, -nz))
            uvs.extend(uvs[src * 2 : src * 2 + 2])
    for s in range(stations - 1):
        for c in range(2):
            a = back + s * 3 + c
            b = a + 1
            d = a + 3
            e = d + 1
            indices.extend((a, b, d, b, e, d))
    # Side walls so a leaflet keeps a silhouette when seen edge-on.
    for s in range(stations - 1):
        for c in (0, 2):
            a = base + s * 3 + c
            b = base + (s + 1) * 3 + c
            d = back + s * 3 + c
            e = back + (s + 1) * 3 + c
            if c == 0:
                indices.extend((a, b, d, b, e, d))
            else:
                indices.extend((a, d, b, b, d, e))


def _seed_pod(buf, pos, radius) -> None:
    positions, normals, uvs, indices = buf
    rings = 4
    segs = 6
    base = len(positions) // 3
    for r in range(rings + 1):
        v = r / rings
        y = (0.5 - v) * radius * 2.2
        rad = radius * math.sin(v * math.pi)
        for s in range(segs):
            a = (s / segs) * math.tau
            positions.extend((pos[0] + math.cos(a) * rad, pos[1] + y, pos[2] + math.sin(a) * rad))
            normals.extend((math.cos(a), 0.2, math.sin(a)))
            uvs.extend((s / segs, v))
    for r in range(rings):
        for s in range(segs):
            a = base + r * segs + s
            b = base + r * segs + (s + 1) % segs
            c = base + (r + 1) * segs + (s + 1) % segs
            d = base + (r + 1) * segs + s
            indices.extend((a, b, c, a, c, d))


def _stem_mesh(buf, pos, length, radius, ang) -> None:
    positions, normals, uvs, indices = buf
    segs = 5
    rings = 6
    base = len(positions) // 3
    for r in range(rings + 1):
        t = r / rings
        y = pos[1] - length * t
        bend = 0.012 * t * t
        cx = pos[0] + math.cos(ang) * bend
        cz = pos[2] + math.sin(ang) * bend
        rad = radius * (1.0 - 0.35 * t)
        for s in range(segs):
            a = (s / segs) * math.tau
            positions.extend((cx + math.cos(a) * rad, y, cz + math.sin(a) * rad))
            normals.extend((math.cos(a), 0.0, math.sin(a)))
            uvs.extend((s / segs, t))
    for r in range(rings):
        for s in range(segs):
            a = base + r * segs + s
            b = base + r * segs + (s + 1) % segs
            c = base + (r + 1) * segs + (s + 1) % segs
            d = base + (r + 1) * segs + s
            indices.extend((a, b, c, a, c, d))


def _emit_mesh(scene, name, buf, material, extras) -> None:
    positions, normals, uvs, indices = buf
    if not positions:
        return
    scene.add_mesh(name, positions, normals, uvs, indices, material, extras)


def _yaw_point(origin, yaw, local):
    yaw_r = math.radians(yaw or 0)
    cy, sy = math.cos(yaw_r), math.sin(yaw_r)
    lx, ly, lz = local
    return (origin[0] + lx * cy + lz * sy, origin[1] + ly, origin[2] - lx * sy + lz * cy)


def _lathe(scene, name, profile, pos, material, extras, segments=14) -> None:
    positions, normals, uvs, indices = [], [], [], []
    rings = len(profile)
    for i in range(segments):
        a0 = (i / segments) * math.tau
        a1 = ((i + 1) / segments) * math.tau
        for r in range(rings - 1):
            r0, y0 = profile[r]
            r1, y1 = profile[r + 1]
            pts = (
                (math.cos(a0) * r0, y0, math.sin(a0) * r0),
                (math.cos(a1) * r0, y0, math.sin(a1) * r0),
                (math.cos(a1) * r1, y1, math.sin(a1) * r1),
                (math.cos(a0) * r1, y1, math.sin(a0) * r1),
            )
            dy, dr = y1 - y0, r1 - r0
            nx, ny = dy, -dr
            length = math.hypot(nx, ny) or 1.0
            nx, ny = nx / length, ny / length
            base = len(positions) // 3
            for p, uv, ang in (
                (pts[0], (i / segments, r / rings), a0),
                (pts[3], (i / segments, (r + 1) / rings), a0),
                (pts[2], ((i + 1) / segments, (r + 1) / rings), a1),
                (pts[1], ((i + 1) / segments, r / rings), a1),
            ):
                positions.extend((p[0] + pos[0], p[1] + pos[1], p[2] + pos[2]))
                normals.extend((math.cos(ang) * nx, ny, math.sin(ang) * nx))
                uvs.extend(uv)
            indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    scene.add_mesh(name, positions, normals, uvs, indices, material, extras)


def _ring(scene, name, radius, tube, position, material, extras, yaw=0.0, segments=12, tube_segments=6) -> None:
    """A closed brass link. Flat boxes disappear at counter distance."""
    from dress_rooms import transform

    positions, normals, uvs, indices = [], [], [], []
    for i in range(segments):
        a0 = (i / segments) * math.tau
        a1 = ((i + 1) / segments) * math.tau
        for j in range(tube_segments):
            b0 = (j / tube_segments) * math.tau
            b1 = ((j + 1) / tube_segments) * math.tau
            corners = []
            for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1)):
                cx, sx = math.cos(a), math.sin(a)
                cb, sb = math.cos(b), math.sin(b)
                corners.append(((radius + tube * cb) * cx, tube * sb, (radius + tube * cb) * sx))
            nx = math.cos((a0 + a1) / 2) * math.cos((b0 + b1) / 2)
            ny = math.sin((b0 + b1) / 2)
            nz = math.sin((a0 + a1) / 2) * math.cos((b0 + b1) / 2)
            base = len(positions) // 3
            for p in corners:
                positions.extend(p)
                normals.extend((nx, ny, nz))
                uvs.extend((0.0, 0.0))
            indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    positions, normals = transform(positions, normals, position, yaw, 90)
    scene.add_mesh(name, positions, normals, uvs, indices, material, extras)


def _cyl(scene, name, radius, height, position, material, extras, yaw=0.0, pitch=0.0, segments=16, caps=True) -> None:
    from dress_rooms import transform

    positions, normals, uvs, indices = [], [], [], []
    hy = height / 2
    for i in range(segments):
        a0 = (i / segments) * math.tau
        a1 = ((i + 1) / segments) * math.tau
        pts = (
            (math.cos(a0) * radius, -hy, math.sin(a0) * radius),
            (math.cos(a1) * radius, -hy, math.sin(a1) * radius),
            (math.cos(a1) * radius, hy, math.sin(a1) * radius),
            (math.cos(a0) * radius, hy, math.sin(a0) * radius),
        )
        n = (math.cos((a0 + a1) / 2), 0.0, math.sin((a0 + a1) / 2))
        base = len(positions) // 3
        for p, uv in zip(pts, ((i / segments, 0), ((i + 1) / segments, 0), ((i + 1) / segments, 1), (i / segments, 1))):
            positions.extend(p)
            normals.extend(n)
            uvs.extend(uv)
        indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    if caps:
        for y, ny, flip in ((hy, 1.0, False), (-hy, -1.0, True)):
            centre = len(positions) // 3
            positions.extend((0.0, y, 0.0))
            normals.extend((0.0, ny, 0.0))
            uvs.extend((0.5, 0.5))
            ring = []
            for i in range(segments):
                a = (i / segments) * math.tau
                ring.append(len(positions) // 3)
                positions.extend((math.cos(a) * radius, y, math.sin(a) * radius))
                normals.extend((0.0, ny, 0.0))
                uvs.extend((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
            for i in range(segments):
                a = ring[i]
                b = ring[(i + 1) % segments]
                if flip:
                    indices.extend((centre, b, a))
                else:
                    indices.extend((centre, a, b))
    positions, normals = transform(positions, normals, position, yaw, pitch)
    scene.add_mesh(name, positions, normals, uvs, indices, material, extras)


def _yz_panel(scene, name, size, pos, material, extras, yaw=0.0) -> None:
    w, h = size
    corners = ((0.0, -h / 2, -w / 2), (0.0, -h / 2, w / 2), (0.0, h / 2, w / 2), (0.0, h / 2, -w / 2))
    yaw_r = math.radians(yaw or 0)
    cy, sy = math.cos(yaw_r), math.sin(yaw_r)
    positions, normals, uvs = [], [], []
    uv = ((0, 0), (1, 0), (1, 1), (0, 1))
    for (x, y, z), tex in zip(corners, uv):
        rx = x * cy + z * sy
        rz = -x * sy + z * cy
        positions.extend((rx + pos[0], y + pos[1], rz + pos[2]))
        normals.extend((cy, 0.0, -sy))
        uvs.extend(tex)
    scene.add_mesh(name, positions, normals, uvs, [0, 1, 2, 0, 2, 3], material, extras)
