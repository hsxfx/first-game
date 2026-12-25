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
# Counter work surface. Harold stands behind it; Meg's counter stand stays in front.
COUNTER = {"x": 0.72, "z": 0.58, "w": 3.15, "d": 0.62, "top": 0.93}
LAMP_POS = (0.18, COUNTER["top"], 0.52)
STOVE = {"x": -2.22, "z": -2.08, "yaw": 0.0}

_MESH_CACHE: dict[tuple, dict] = {}


def add_apothecary_materials(scene, mats: dict) -> None:
    def maps(folder: str):
        base = TEX / folder
        return scene.texture(base / "diff.jpg"), scene.texture(base / "nor.jpg"), scene.texture(base / "rough.jpg")

    plaster = maps("grey_plaster_02")
    worn = maps("wood_table_worn")
    mats["stained_plaster"] = scene.material_pbr(
        "stained_plaster", (0.62, 0.64, 0.58), texture=plaster[0], normal=plaster[1], rough_tex=plaster[2], roughness=1, double_sided=True
    )
    mats["worn_floor"] = scene.material_pbr(
        "worn_floor", (0.58, 0.54, 0.46), texture=mats_floor_diff(scene), normal=mats_floor_nor(scene), roughness=0.95, double_sided=True
    )
    mats["beam_wood"] = scene.material_pbr(
        "beam_wood", (0.36, 0.28, 0.20), texture=worn[0], normal=worn[1], rough_tex=worn[2], roughness=1, double_sided=True
    )
    mats["shop_wood"] = scene.material_pbr(
        "shop_wood", (0.62, 0.48, 0.34), texture=worn[0], normal=worn[1], rough_tex=worn[2], roughness=0.92, double_sided=True
    )
    mats["counter_top"] = scene.material_pbr(
        "counter_top", (0.86, 0.72, 0.52), texture=worn[0], normal=worn[1], rough_tex=worn[2], roughness=0.78, double_sided=True
    )
    mats["cast_iron"] = scene.material_pbr("cast_iron", (0.028, 0.028, 0.030), metallic=0.08, roughness=0.86, double_sided=True)
    mats["fog_glass"] = scene.material_pbr("fog_glass", (0.36, 0.38, 0.38), metallic=0.0, roughness=0.96, alpha=1.0)
    mats["fog_blank"] = scene.material_pbr("fog_blank", (0.34, 0.36, 0.37), roughness=1, emissive=(0.012, 0.013, 0.014), double_sided=True)
    mats["lead_came"] = scene.material_pbr("lead_came", (0.10, 0.10, 0.11), metallic=0.25, roughness=0.62, double_sided=True)
    mats["dried_leaf"] = scene.material_pbr("dried_leaf", (0.18, 0.20, 0.10), roughness=0.95, double_sided=True)
    mats["dried_seed"] = scene.material_pbr("dried_seed", (0.28, 0.24, 0.14), roughness=0.92, double_sided=True)
    mats["aged_paper"] = scene.material_pbr("aged_paper", (0.58, 0.53, 0.42), roughness=0.9, double_sided=True)
    mats["curtain"] = scene.material_pbr("curtain", (0.24, 0.18, 0.14), roughness=0.95, double_sided=True)
    mats["stove_fire"] = scene.material_pbr("stove_fire", (0.72, 0.26, 0.05), roughness=0.55, emissive=(0.42, 0.12, 0.02), double_sided=True)
    mats["herb_scrap"] = scene.material_pbr("herb_scrap", (0.24, 0.26, 0.12), roughness=0.94, double_sided=True)
    mats["stone_mortar"] = scene.material_pbr("stone_mortar", (0.62, 0.60, 0.54), roughness=0.78, double_sided=True)


def mats_floor_diff(scene):
    return scene.texture(TEX / "dark_wooden_planks" / "diff.jpg")


def mats_floor_nor(scene):
    return scene.texture(TEX / "dark_wooden_planks" / "nor.jpg")


def dress_apothecary(scene, layout: dict, mats: dict) -> None:
    from dress_rooms import MODELS as MODEL_ROOT
    from dress_rooms import add_box, add_cylinder, append_gltf, place_books

    extras = {"part": "apothecary", "dressed_trim": True}
    _beams_and_soffit(scene, mats, extras)
    _shop_units(scene, mats, extras)
    _counter(scene, mats, extras)
    _stove(scene, mats, extras)
    _window_dress(scene, mats, extras)
    _hanging_herbs(scene, mats, extras)
    _papers_and_curtain(scene, mats, extras)
    _play_furniture(scene, mats)

    append_gltf(scene, MODEL_ROOT / "vintage_oil_lamp", "counter_lamp", LAMP_POS, 18, (0.88, 0.88, 0.88))
    _brass_scale(scene, mats, extras, (0.64, COUNTER["top"], 0.50))
    _place_bottle_row(scene, mats)
    place_books(scene, {"books": (18,), "name": "counter_ledger", "pos": (-0.42, COUNTER["top"], 0.46), "yaw": 188, "gap": 0.0, "lean": 0, "scale": 1.15, "flat": True})
    place_books(scene, {"books": (4, 11), "name": "counter_books", "pos": (1.28, COUNTER["top"], 0.48), "yaw": 96, "gap": 0.004, "lean": 0, "scale": 1.05})
    add_box(scene, "counter_paper", (0.28, 0.004, 0.20), (1.05, COUNTER["top"] + 0.004, 0.62), 12, mats["aged_paper"], extras)
    add_box(scene, "counter_roots", (0.16, 0.05, 0.08), (0.92, COUNTER["top"] + 0.03, 0.64), 28, mats["dried_leaf"], extras)
    add_box(scene, "counter_root_scrap_a", (0.05, 0.012, 0.03), (1.04, COUNTER["top"] + 0.008, 0.70), 40, mats["herb_scrap"], extras)
    add_box(scene, "counter_root_scrap_b", (0.04, 0.010, 0.025), (0.84, COUNTER["top"] + 0.007, 0.72), -20, mats["herb_scrap"], extras)
    _metal_mortar(scene, mats, extras, (1.08, COUNTER["top"], 0.46))
    append_gltf(scene, MODEL_ROOT / "wicker_basket_01", "floor_basket", (2.55, 0.0, 1.85), 90, (0.85, 0.85, 0.85))
    add_box(scene, "basket_paper", (0.16, 0.02, 0.12), (2.55, 0.22, 1.85), 20, mats["aged_paper"], extras)


def _beams_and_soffit(scene, mats, extras) -> None:
    from dress_rooms import add_box

    add_box(scene, "backroom_soffit", (6.15, 0.04, 4.95), (0.0, 3.06, 0.0), 0, mats["beam_wood"], extras)
    for i, z in enumerate((-1.85, -0.55, 0.75, 1.95)):
        add_box(scene, f"beam_x_{i}", (6.05, 0.16, 0.14), (0.0, 2.96, z), 0, mats["beam_wood"], extras)
    for i, x in enumerate((-2.15, -0.35, 1.45)):
        add_box(scene, f"beam_z_{i}", (0.14, 0.16, 4.85), (x, 2.96, 0.0), 0, mats["beam_wood"], extras)


def _shop_units(scene, mats, extras) -> None:
    # Left unit sits on the west wall, north of the window, facing the room.
    _shelf_unit(scene, mats, extras, "left_unit", origin=(-2.92, 0.0, 1.35), yaw=90, width=1.85, depth=0.38, height=2.42, drawers=True)
    # Right unit sits on the east wall, north of the stair, facing the room.
    _shelf_unit(scene, mats, extras, "right_unit", origin=(2.92, 0.0, 1.55), yaw=-90, width=1.70, depth=0.38, height=2.42, drawers=True)
    # Small bracket shelves on the plaster between the window and the stove corner.
    for i, y in enumerate((1.42, 1.82)):
        _bracket_shelf(scene, mats, extras, f"wall_shelf_{i}", (-3.02, y, -1.55), 90, 0.72)
    _pack_unit(scene, "left_unit", origin=(-2.78, 0.0, 1.35), yaw=90, width=1.70)
    _pack_unit(scene, "right_unit", origin=(2.78, 0.0, 1.55), yaw=-90, width=1.55)
    _pack_brackets(scene)


def _shelf_unit(scene, mats, extras, name, origin, yaw, width, depth, height, drawers: bool) -> None:
    from dress_rooms import add_box

    ox, oy, oz = origin
    wood = mats["shop_wood"]
    add_box(scene, f"{name}_back", (width, height, 0.03), _yaw_point(origin, yaw, (0, height / 2, -depth / 2 + 0.02)), yaw, wood, extras)
    add_box(scene, f"{name}_side_l", (0.04, height, depth), _yaw_point(origin, yaw, (-width / 2, height / 2, 0)), yaw, wood, extras)
    add_box(scene, f"{name}_side_r", (0.04, height, depth), _yaw_point(origin, yaw, (width / 2, height / 2, 0)), yaw, wood, extras)
    add_box(scene, f"{name}_base", (width, 0.78, depth), _yaw_point(origin, yaw, (0, 0.39, 0)), yaw, wood, extras)
    add_box(scene, f"{name}_top", (width + 0.04, 0.04, depth + 0.02), _yaw_point(origin, yaw, (0, height, 0)), yaw, wood, extras)
    for i, y in enumerate((0.86, 1.22, 1.58, 1.94, 2.28)):
        add_box(scene, f"{name}_shelf_{i}", (width - 0.06, 0.025, depth - 0.04), _yaw_point(origin, yaw, (0, y, 0.01)), yaw, wood, extras)
    if drawers:
        for row, y in enumerate((0.18, 0.40, 0.62)):
            for col, x in enumerate((-width * 0.24, width * 0.24)):
                add_box(scene, f"{name}_drawer_{row}_{col}", (width * 0.42, 0.18, 0.02), _yaw_point(origin, yaw, (x, y, depth / 2 - 0.01)), yaw, wood, extras)
                add_box(scene, f"{name}_pull_{row}_{col}", (0.06, 0.015, 0.02), _yaw_point(origin, yaw, (x, y, depth / 2 + 0.01)), yaw, mats["brass"], extras)
        add_box(scene, f"{name}_door", (width * 0.42, 0.62, 0.02), _yaw_point(origin, yaw, (width * 0.24, 0.40, depth / 2 - 0.01)), yaw, wood, extras)


def _bracket_shelf(scene, mats, extras, name, origin, yaw, width) -> None:
    from dress_rooms import add_box

    add_box(scene, f"{name}_board", (width, 0.025, 0.18), origin, yaw, mats["shop_wood"], extras)
    add_box(scene, f"{name}_bracket_l", (0.02, 0.10, 0.14), _yaw_point((origin[0], origin[1] - 0.06, origin[2]), yaw, (-width * 0.38, 0, -0.02)), yaw, mats["shop_wood"], extras)
    add_box(scene, f"{name}_bracket_r", (0.02, 0.10, 0.14), _yaw_point((origin[0], origin[1] - 0.06, origin[2]), yaw, (width * 0.38, 0, -0.02)), yaw, mats["shop_wood"], extras)


def _pack_unit(scene, name: str, origin, yaw, width: float) -> None:
    bottles = _bottle_library(scene)
    wines = _wine_library(scene)
    rows = (
        (0.875, 3.45, bottles, 0.100),
        (1.235, 3.55, bottles, 0.096),
        (1.595, 0.98, wines, 0.12),
        (1.955, 3.50, bottles, 0.098),
        (2.295, 3.15, bottles, 0.092),
    )
    count = 0
    for y, scale, library, step in rows:
        span = width - 0.16
        n = max(4, int(span / step))
        start = -((n - 1) * step) / 2
        for i in range(n):
            local_x = start + i * step
            kind = library[(i + int(y * 10)) % len(library)]
            pos = _yaw_point((origin[0], y, origin[2]), yaw, (local_x, 0, 0.02))
            _place_cached(scene, kind, f"{name}_stock_{count}", pos, yaw, scale)
            count += 1
    from dress_rooms import place_books

    place_books(
        scene,
        {
            "books": (1, 4, 8, 12, 15, 3, 7),
            "name": f"{name}_books",
            "pos": _yaw_point((origin[0], 1.595, origin[2]), yaw, (width * 0.22, 0, 0.04)),
            "yaw": yaw,
            "gap": 0.003,
            "lean": 4,
            "scale": 0.92,
        },
    )


def _pack_brackets(scene) -> None:
    bottles = _bottle_library(scene)
    for shelf, y in enumerate((1.435, 1.835)):
        for i in range(5):
            kind = bottles[(i + shelf) % len(bottles)]
            _place_cached(scene, kind, f"wall_shelf_{shelf}_bottle_{i}", (-2.92, y, -1.78 + i * 0.11), 90, 3.2)


def _counter(scene, mats, extras) -> None:
    from dress_rooms import add_box

    c = COUNTER
    add_box(scene, "apothecary_counter_top", (c["w"], 0.045, c["d"]), (c["x"], c["top"] - 0.02, c["z"]), 0, mats["counter_top"], extras)
    add_box(scene, "apothecary_counter_front", (c["w"], c["top"] - 0.06, 0.04), (c["x"], (c["top"] - 0.06) / 2, c["z"] - c["d"] / 2 + 0.02), 0, mats["shop_wood"], extras)
    add_box(scene, "apothecary_counter_back", (c["w"], c["top"] - 0.06, 0.04), (c["x"], (c["top"] - 0.06) / 2, c["z"] + c["d"] / 2 - 0.02), 0, mats["shop_wood"], extras)
    add_box(scene, "apothecary_counter_side_l", (0.04, c["top"] - 0.06, c["d"]), (c["x"] - c["w"] / 2, (c["top"] - 0.06) / 2, c["z"]), 0, mats["shop_wood"], extras)
    add_box(scene, "apothecary_counter_side_r", (0.04, c["top"] - 0.06, c["d"]), (c["x"] + c["w"] / 2, (c["top"] - 0.06) / 2, c["z"]), 0, mats["shop_wood"], extras)
    for i, x in enumerate((-0.7, 0.15, 1.0)):
        add_box(scene, f"apothecary_counter_panel_{i}", (0.72, 0.42, 0.015), (c["x"] + x, 0.42, c["z"] - c["d"] / 2 - 0.005), 0, mats["shop_wood"], extras)
    add_box(scene, "hidden_drawer_front", (0.46, 0.14, 0.02), (0.55, 0.28, c["z"] - c["d"] / 2 - 0.01), 0, mats["shop_wood"], extras)
    add_box(scene, "hidden_drawer_pull", (0.07, 0.015, 0.02), (0.55, 0.28, c["z"] - c["d"] / 2 - 0.025), 0, mats["brass"], extras)


def _place_bottle_row(scene, mats) -> None:
    bottles = _bottle_library(scene)
    wines = _wine_library(scene)
    for i in range(10):
        if i % 3 == 1 and wines:
            kind = wines[i % len(wines)]
            scale = 0.92
        else:
            kind = bottles[i % len(bottles)]
            scale = 3.35
        _place_cached(scene, kind, f"counter_bottle_{i}", (-0.95 + i * 0.115, COUNTER["top"], 0.34), 8 if i % 2 else -6, scale)


def _brass_scale(scene, mats, extras, pos) -> None:
    """Readable counter balance: wood base, brass column, beam, chains, and pans."""
    from dress_rooms import add_box, add_cylinder

    x, y, z = pos
    brass = mats["brass"]
    add_box(scene, "scale_base", (0.22, 0.025, 0.12), (x, y + 0.012, z), 0, mats["shop_wood"], extras)
    add_cylinder(scene, "scale_column", 0.012, 0.28, (x, y + 0.16, z), brass, extras)
    add_box(scene, "scale_beam", (0.34, 0.012, 0.018), (x, y + 0.31, z), 0, brass, extras)
    add_box(scene, "scale_pivot", (0.03, 0.03, 0.03), (x, y + 0.30, z), 0, brass, extras)
    for side, dx in (("l", -0.15), ("r", 0.15)):
        add_cylinder(scene, f"scale_chain_{side}_a", 0.003, 0.10, (x + dx - 0.02, y + 0.25, z), brass, extras)
        add_cylinder(scene, f"scale_chain_{side}_b", 0.003, 0.10, (x + dx + 0.02, y + 0.25, z), brass, extras)
        add_cylinder(scene, f"scale_pan_{side}", 0.055, 0.012, (x + dx, y + 0.195, z), brass, extras)
    add_box(scene, "scale_weight_a", (0.018, 0.016, 0.018), (x + 0.06, y + 0.033, z + 0.03), 0, brass, extras)
    add_box(scene, "scale_weight_b", (0.014, 0.012, 0.014), (x + 0.085, y + 0.031, z + 0.02), 0, brass, extras)


def _metal_mortar(scene, mats, extras, pos) -> None:
    from dress_rooms import add_box, add_cylinder

    x, y, z = pos
    add_cylinder(scene, "counter_mortar", 0.075, 0.09, (x, y + 0.045, z), mats["cast_iron"], extras)
    add_cylinder(scene, "counter_pestle", 0.016, 0.16, (x + 0.04, y + 0.09, z), mats["cast_iron"], extras, pitch=22)


def _stove(scene, mats, extras) -> None:
    from dress_rooms import add_box, add_cylinder

    x, z = STOVE["x"], STOVE["z"]
    iron = mats["cast_iron"]
    add_cylinder(scene, "stove_foot_l", 0.04, 0.10, (x - 0.16, 0.05, z + 0.12), iron, extras)
    add_cylinder(scene, "stove_foot_r", 0.04, 0.10, (x + 0.16, 0.05, z + 0.12), iron, extras)
    add_cylinder(scene, "stove_foot_b", 0.04, 0.10, (x, 0.05, z - 0.14), iron, extras)
    add_cylinder(scene, "stove_body", 0.28, 0.78, (x, 0.49, z), iron, extras)
    add_cylinder(scene, "stove_shoulder", 0.30, 0.06, (x, 0.90, z), iron, extras)
    add_box(scene, "stove_door_l", (0.04, 0.34, 0.03), (x - 0.13, 0.48, z + 0.275), 0, iron, extras)
    add_box(scene, "stove_door_r", (0.04, 0.34, 0.03), (x + 0.13, 0.48, z + 0.275), 0, iron, extras)
    add_box(scene, "stove_door_t", (0.30, 0.04, 0.03), (x, 0.64, z + 0.275), 0, iron, extras)
    add_box(scene, "stove_door_b", (0.30, 0.04, 0.03), (x, 0.32, z + 0.275), 0, iron, extras)
    for i, dx in enumerate((-0.08, 0.0, 0.08)):
        add_box(scene, f"stove_bar_{i}", (0.016, 0.26, 0.018), (x + dx, 0.48, z + 0.292), 0, iron, extras)
    add_box(scene, "stove_fire", (0.20, 0.20, 0.02), (x, 0.47, z + 0.255), 0, mats["stove_fire"], extras)
    add_cylinder(scene, "stove_flue", 0.055, 1.55, (x, 1.72, z - 0.04), iron, extras)
    add_cylinder(scene, "stove_flue_joint", 0.07, 0.08, (x, 1.05, z - 0.02), iron, extras)
    add_box(scene, "stove_flue_elbow", (0.12, 0.12, 0.22), (x, 2.52, z - 0.12), 0, iron, extras)
    add_cylinder(scene, "stove_rod", 0.012, 1.15, (x - 0.42, 0.58, z - 0.18), mats["beam_wood"], extras, pitch=12)


def _window_dress(scene, mats, extras) -> None:
    from dress_rooms import add_box

    # Shop window is on the west wall. Diamond cames, fogged glass, blank fog beyond.
    px, py, pz = -3.18, 1.80, -0.60
    add_box(scene, "window_backroom_fogged", (0.025, 1.08, 1.26), (px + 0.02, py, pz), 0, mats["fog_glass"], extras)
    add_box(scene, "window_backroom_fog_blank", (0.04, 1.16, 1.36), (px - 0.16, py, pz), 0, mats["fog_blank"], extras)
    add_box(scene, "window_backroom_case_l", (0.12, 1.32, 0.09), (px + 0.03, py, pz - 0.70), 0, mats["beam_wood"], extras)
    add_box(scene, "window_backroom_case_r", (0.12, 1.32, 0.09), (px + 0.03, py, pz + 0.70), 0, mats["beam_wood"], extras)
    add_box(scene, "window_backroom_sill", (0.18, 0.07, 1.50), (px + 0.05, py - 0.60, pz), 0, mats["beam_wood"], extras)
    add_box(scene, "window_backroom_head", (0.14, 0.09, 1.50), (px + 0.03, py + 0.62, pz), 0, mats["beam_wood"], extras)
    # Diamond lead cames across the two sash lights.
    for i, t in enumerate((-0.48, -0.32, -0.16, 0.0, 0.16, 0.32, 0.48)):
        add_box(scene, f"window_came_a_{i}", (0.022, 1.08, 0.018), (px + 0.04, py, pz + t), 0, mats["lead_came"], extras, pitch=32)
        add_box(scene, f"window_came_b_{i}", (0.022, 1.08, 0.018), (px + 0.04, py, pz + t), 0, mats["lead_came"], extras, pitch=-32)
    add_box(scene, "window_meeting_rail", (0.035, 0.035, 1.26), (px + 0.045, py, pz), 0, mats["lead_came"], extras)


def _hanging_herbs(scene, mats, extras) -> None:
    spots = (
        (-2.55, 2.78, 1.15, 0.42, False),
        (-2.35, 2.78, 1.55, 0.36, True),
        (-2.70, 2.78, 0.85, 0.38, False),
        (-2.85, 2.72, -0.15, 0.40, True),
        (-2.55, 2.74, -1.35, 0.34, False),
        (2.45, 2.78, 1.25, 0.44, False),
        (2.65, 2.78, 1.70, 0.38, True),
        (2.30, 2.78, 1.95, 0.36, False),
        (0.15, 2.78, 1.85, 0.32, True),
        (-1.15, 2.78, -1.75, 0.30, False),
    )
    for i, (x, y, z, length, seed) in enumerate(spots):
        _herb_bunch(scene, mats, extras, f"herb_{i}", (x, y, z), length, seed)


def _herb_bunch(scene, mats, extras, name, pos, length, seed: bool) -> None:
    from dress_rooms import add_box, add_cylinder

    x, y, z = pos
    mat = mats["dried_seed"] if seed else mats["dried_leaf"]
    add_cylinder(scene, f"{name}_tie", 0.012, 0.05, (x, y, z), mats["beam_wood"], extras)
    leaves = (
        (0.00, 0.00, 8, 0.16, length),
        (0.045, 0.025, -16, 0.12, length * 0.86),
        (-0.04, 0.03, 22, 0.11, length * 0.78),
        (0.03, -0.035, -28, 0.10, length * 0.70),
        (-0.02, -0.03, 34, 0.09, length * 0.62),
        (0.01, 0.04, -8, 0.08, length * 0.54),
    )
    for i, (dx, dz, yaw, width, drop) in enumerate(leaves):
        # Crossed cards so a bunch keeps its width from both the counter view and the window view.
        add_box(scene, f"{name}_leaf_{i}", (width, drop, 0.02), (x + dx, y - drop / 2 - 0.03, z + dz), yaw, mat, extras)
        add_box(scene, f"{name}_cross_{i}", (0.02, drop * 0.92, width), (x + dx, y - drop / 2 - 0.03, z + dz), yaw + 18, mat, extras)


def _papers_and_curtain(scene, mats, extras) -> None:
    from dress_rooms import add_box

    add_box(scene, "wall_paper_a", (0.012, 0.22, 0.16), (-3.07, 1.85, 0.22), 4, mats["aged_paper"], extras)
    add_box(scene, "wall_paper_b", (0.012, 0.18, 0.14), (-3.07, 1.62, 0.38), -6, mats["aged_paper"], extras)
    add_box(scene, "wall_paper_c", (0.012, 0.20, 0.15), (-3.07, 2.02, 0.34), 3, mats["aged_paper"], extras)
    # South wall is the curtain side toward the front shop. The cloth hangs in the room.
    add_box(scene, "shop_curtain", (1.35, 2.15, 0.04), (0.15, 1.15, -2.42), 0, mats["curtain"], extras)
    add_box(scene, "shop_curtain_fold", (0.18, 2.15, 0.05), (-0.52, 1.15, -2.40), 0, mats["curtain"], extras)


def _play_furniture(scene, mats) -> None:
    from dress_rooms import MODELS as MODEL_ROOT
    from dress_rooms import add_cylinder, append_gltf

    append_gltf(scene, MODEL_ROOT / "wooden_stool_01", "hearth_stool", (-2.05, 0.0, -0.85), 15, (1, 1, 1))
    append_gltf(scene, MODEL_ROOT / "dining_chair_02", "hearth_chair", (-0.70, 0.0, -1.85), 20, (1, 1, 1))
    append_gltf(scene, MODEL_ROOT / "fishermans_hat", "chair_hat", (-0.70, 0.48, -1.85), 20, (1, 1, 1))
    add_cylinder(scene, "left_shelf_mortar", 0.07, 0.08, (-2.72, 0.915, 0.72), mats["stone_mortar"], {"part": "apothecary", "dressed_trim": True})


def _yaw_point(origin, yaw, local):
    yaw_r = math.radians(yaw or 0)
    cy, sy = math.cos(yaw_r), math.sin(yaw_r)
    lx, ly, lz = local
    return (origin[0] + lx * cy + lz * sy, origin[1] + ly, origin[2] - lx * sy + lz * cy)


def _bottle_library(scene) -> list[dict]:
    names = (
        "chemistry_set_bottle_dark_a",
        "chemistry_set_bottle_dark_b",
        "chemistry_set_bottle_dark_c",
        "chemistry_set_bottle_dark_d",
        "chemistry_set_bottle_clear_a",
        "chemistry_set_bottle_clear_c",
        "chemistry_set_bottle_clear_d",
    )
    extras = {
        "chemistry_set_bottle_dark_a": ("chemistry_set_bottle_dark_a_lid",),
        "chemistry_set_bottle_dark_b": ("chemistry_set_bottle_dark_b_cork",),
        "chemistry_set_bottle_dark_c": ("chemistry_set_bottle_dark_c_lid",),
        "chemistry_set_bottle_dark_d": ("chemistry_set_bottle_dark_d_cork",),
        "chemistry_set_bottle_clear_a": (),
        "chemistry_set_bottle_clear_c": ("chemistry_set_bottle_clear_c_lid",),
        "chemistry_set_bottle_clear_d": ("chemistry_set_bottle_clear_d_cork",),
    }
    cache = _cache_gltf(scene, MODELS / "chemistry_set")
    library = []
    for name in names:
        parts = [name, *extras[name]]
        library.append({"cache": cache, "parts": parts, "origin": cache["nodes"][name]["translation"]})
    return library


def _wine_library(scene) -> list[dict]:
    cache = _cache_gltf(scene, MODELS / "wine_bottles_01")
    library = []
    groups = {
        "wine_bottles_01_bordeaux": ("wine_bottles_01_bordeaux",),
        "wine_bottles_01_alsace": ("wine_bottles_01_alsace",),
        "wine_bottles_01_burgundy": ("wine_bottles_01_burgundy",),
        "wine_bottles_01_champagne": ("wine_bottles_01_champagne",),
    }
    # Each wine bottle is a parent node; the mesh children keep the glass readable.
    raw = json.loads(next((MODELS / "wine_bottles_01").glob("*.gltf")).read_text())
    by_index = {i: node for i, node in enumerate(raw.get("nodes", []))}
    for i, node in by_index.items():
        name = node.get("name", "")
        if name not in groups:
            continue
        parts = []
        stack = [i]
        while stack:
            current = by_index[stack.pop()]
            if "mesh" in current:
                parts.append(current.get("name"))
            stack.extend(current.get("children") or [])
        library.append({"cache": cache, "parts": parts, "origin": node.get("translation", [0, 0, 0]), "absolute": True})
    return library


def _place_cached(scene, item: dict, name: str, pos, yaw: float, scale: float) -> None:
    cache = item["cache"]
    ox, oy, oz = item["origin"]
    children = []
    for part in item["parts"]:
        node = cache["nodes"][part]
        tx, ty, tz = node.get("translation", [0, 0, 0])
        child = {
            "name": f"{name}_{part}",
            "mesh": cache["meshes"][node["mesh"]],
            "translation": [tx - ox, ty - oy, tz - oz],
        }
        scene.nodes.append(child)
        children.append(len(scene.nodes) - 1)
    yaw_r = math.radians(yaw or 0)
    scene.nodes.append(
        {
            "name": name,
            "translation": [float(pos[0]), float(pos[1]), float(pos[2])],
            "rotation": [0.0, math.sin(yaw_r / 2), 0.0, math.cos(yaw_r / 2)],
            "scale": [scale, scale, scale],
            "children": children,
            "extras": {"dressed_prop": True, "source_model": cache["source"]},
        }
    )


def _cache_gltf(scene, folder: Path) -> dict:
    key = (id(scene), str(folder))
    if key in _MESH_CACHE:
        return _MESH_CACHE[key]
    gltf_path = next(folder.glob("*.gltf"))
    gltf = json.loads(gltf_path.read_text())
    gltf["_image_root"] = str(gltf_path.parent)
    blob = (gltf_path.parent / gltf["buffers"][0]["uri"]).read_bytes()
    maps = _ingest_gltf(scene, gltf, blob)
    nodes = {node.get("name", f"node_{i}"): node for i, node in enumerate(gltf.get("nodes", []))}
    cached = {"meshes": maps["meshes"], "nodes": nodes, "source": folder.name}
    _MESH_CACHE[key] = cached
    return cached


def append_glb(scene, path: Path, name: str, translation, yaw_deg: float, scale) -> None:
    data = path.read_bytes()
    json_len = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20 : 20 + json_len])
    bin_header = 20 + json_len
    bin_len = struct.unpack_from("<I", data, bin_header)[0]
    blob = data[bin_header + 8 : bin_header + 8 + bin_len]
    maps = _ingest_gltf(scene, gltf, blob)
    node_base = len(scene.nodes)
    for node in gltf.get("nodes", []):
        copied = {k: v for k, v in node.items() if k not in ("mesh", "children", "camera")}
        if "mesh" in node:
            copied["mesh"] = maps["meshes"][node["mesh"]]
        scene.nodes.append(copied)
    for i, node in enumerate(gltf.get("nodes", [])):
        if "children" in node:
            scene.nodes[node_base + i]["children"] = [node_base + c for c in node["children"]]
    roots = gltf["scenes"][gltf.get("scene", 0)]["nodes"]
    yaw = math.radians(yaw_deg or 0)
    scene.nodes.append(
        {
            "name": name,
            "translation": [float(translation[0]), float(translation[1]), float(translation[2])],
            "rotation": [0.0, math.sin(yaw / 2), 0.0, math.cos(yaw / 2)],
            "scale": [float(scale[0]), float(scale[1]), float(scale[2])],
            "children": [node_base + r for r in roots],
            "extras": {"dressed_prop": True, "source_model": path.stem},
        }
    )


def _ingest_gltf(scene, gltf: dict, blob: bytes) -> dict:
    for ext in gltf.get("extensionsUsed") or []:
        if ext not in scene.extensions_used:
            scene.extensions_used.append(ext)
    for ext in gltf.get("extensionsRequired") or []:
        if ext not in scene.extensions_required:
            scene.extensions_required.append(ext)
    view_map = []
    for view in gltf.get("bufferViews", []):
        start = view.get("byteOffset", 0)
        data = blob[start : start + view["byteLength"]]
        view_map.append(scene.add_bytes(data, view.get("target")))
    acc_map = []
    for acc in gltf.get("accessors", []):
        copied = dict(acc)
        if "bufferView" in copied:
            copied["bufferView"] = view_map[copied["bufferView"]]
        scene.accessors.append(copied)
        acc_map.append(len(scene.accessors) - 1)
    image_map = []
    image_root = Path(gltf.get("_image_root", ""))
    for image in gltf.get("images", []):
        if "bufferView" in image:
            view = gltf["bufferViews"][image["bufferView"]]
            start = view.get("byteOffset", 0)
            data = blob[start : start + view["byteLength"]]
            mime = image.get("mimeType") or "image/png"
        elif image.get("uri"):
            path = (image_root / image["uri"]).resolve()
            data = path.read_bytes()
            mime = image.get("mimeType") or ("image/png" if path.suffix.lower() == ".png" else "image/jpeg")
        else:
            raise RuntimeError("glTF image has neither a buffer view nor a file uri")
        if data in scene.image_index:
            image_map.append(scene.textures[scene.image_index[data]]["source"])
            continue
        buf = scene.add_bytes(data)
        scene.images.append({"mimeType": mime, "bufferView": buf, "name": image.get("name", "image")})
        image_map.append(len(scene.images) - 1)
        scene.textures.append({"sampler": 0, "source": image_map[-1]})
        scene.image_index[data] = len(scene.textures) - 1
    tex_map = []
    for tex in gltf.get("textures", []):
        source_index = tex.get("source")
        if source_index is None and "extensions" in tex and "EXT_texture_webp" in tex["extensions"]:
            source_index = tex["extensions"]["EXT_texture_webp"]["source"]
        source = image_map[source_index]
        found = next((i for i, item in enumerate(scene.textures) if item["source"] == source), None)
        if found is None:
            copied_tex = {"sampler": 0, "source": source}
            if "extensions" in tex:
                copied_tex["extensions"] = tex["extensions"]
                if "EXT_texture_webp" in copied_tex["extensions"]:
                    copied_tex["extensions"] = {"EXT_texture_webp": {"source": source}}
            scene.textures.append(copied_tex)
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
        if "occlusionTexture" in copied:
            copied["occlusionTexture"] = remap_tex(copied["occlusionTexture"])
        if "emissiveTexture" in copied:
            copied["emissiveTexture"] = remap_tex(copied["emissiveTexture"])
        scene.materials.append(copied)
        mat_map.append(len(scene.materials) - 1)
    mesh_map = []
    for mesh in gltf.get("meshes", []):
        copied = {"name": mesh.get("name", "mesh"), "primitives": []}
        for prim in mesh["primitives"]:
            attrs = {key: acc_map[idx] for key, idx in prim["attributes"].items()}
            item = {"attributes": attrs, "material": mat_map[prim["material"]] if "material" in prim else 0}
            if "indices" in prim:
                item["indices"] = acc_map[prim["indices"]]
            copied["primitives"].append(item)
        scene.meshes.append(copied)
        mesh_map.append(len(scene.meshes) - 1)
    return {"meshes": mesh_map}
