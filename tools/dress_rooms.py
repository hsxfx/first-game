#!/usr/bin/env python3
"""Dress the three finished opening rooms with textured materials and open furniture.

Only whitechapel_apothecary, baker_street_221b, and scotland_yard are rewritten.
Collision, marker ids, and marker positions stay in the layout JSON.
"""

from __future__ import annotations

import json
import math
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "assets" / "third_party" / "polyhaven" / "textures"
MODELS = ROOT / "assets" / "third_party" / "polyhaven" / "models"
QUATERNIUS = ROOT / "assets" / "third_party" / "quaternius" / "house_interior"
QUATERNIUS_FIRE = ROOT / "assets" / "third_party" / "quaternius" / "medieval_village" / "bonfire_fire"
# Native sizes of the exported dressing meshes, in metres, Y-up.
# Door_8 leaf is about 0.22 m thick; the handle reaches 0.221 m.
DOOR_NATIVE = (1.7398, 4.1977, 0.2210)
FIREPLACE_NATIVE = (3.2498, 2.5612, 1.1578)
# Fireplace opening in the native mesh, Y-up, origin on the floor.
FIREPLACE_OPENING = {"y0": 0.74, "y1": 1.84, "half_w": 0.86, "back_z": -0.48, "front_z": 0.28}

FINISHED = ("whitechapel_apothecary", "baker_street_221b", "scotland_yard")

# module id -> material key
MATERIAL_FOR_COLOR = {
    "brick": "brick",
    "brick_dark": "brick",
    "plaster": "plaster",
    "floor": "wood_floor",
    "wood": "wood",
    "wood_dark": "wood",
    "stone": "stone",
    "wet": "stone",
    "slate": "stone",
    "iron": "metal",
    "lamp": "lamp",
    "lamp_glow": "lamp",
    "glass": "glass",
    "paper": "paper",
    "cloth": "leather",
    "ember": "ember",
    "wallpaper": "wallpaper",
    "ceiling_dark": "ceiling_dark",
    "parlor_floor": "parlor_floor",
}

HIDE = {
    "whitechapel_apothecary": {
        "counter",
        "chair_hat",
        "hat_on_chair",
        "stool_hearth",
        "counter_shelf",
        "oil_lamp",
        "vial_row",
        "prop_jar_a",
        "prop_jar_b",
        "hearth",
        "hearth_ember",
        "door_back",
        "prop_ledger_open",
        "hidden_drawer",
        "prop_mortar",
        "prop_herb_bundle",
        "gas_lamp_alley",
        "gas_lamp_head",
    },
    "baker_street_221b": {
        "armchair",
        "armchair_back",
        "sofa",
        "tea_table",
        "prop_teapot",
        "vials_delivered",
        "fireplace",
        "fire",
        "mantel",
        "door_leaf",
        "sovereign_block",
        "newspaper_pile",
        "matches",
        "prop_violin_case",
        "prop_pipe_rack",
        "prop_gas_lamp_parlor",
        "light_ceiling_parlor",
        "wall_parlor_east",
    },
    "scotland_yard": {
        "duty_desk",
        "yard_lamp_post",
        "yard_lamp_head",
        "prop_duty_ledger",
        "copy_shop_door",
        "back_door",
        "study_door",
        "ledger_stack",
        "yard_gate_pier_l",
        "yard_gate_pier_r",
        "yard_gate_lintel",
    },
}

DOOR_LEAVES = {
    "whitechapel_apothecary": ("door_back",),
    "baker_street_221b": ("door_leaf",),
    "scotland_yard": ("copy_shop_door", "back_door", "study_door"),
}

ASHLAR_IDS = {
    "yard_gate_pier_l",
    "yard_gate_pier_r",
    "yard_gate_lintel",
    "yard_name_block",
    "prop_yard_sign",
}

DADO_WALLS = {
    "wall_duty_west",
    "wall_duty_east",
    "wall_duty_back_l",
    "wall_duty_back_r",
    "passage_west",
    "passage_east",
    "wall_yard_west",
    "wall_yard_east",
    "wall_yard_back_l",
    "wall_yard_back_r",
    "yard_facade_west",
    "yard_facade_east",
    "wall_alley_west",
    "wall_alley_east",
    "copy_shop_west",
    "copy_shop_east",
    "copy_shop_south",
    "copy_shop_north_l",
    "copy_shop_north_r",
}

BRICK_UPPER_WALLS = {
    "wall_yard_west",
    "wall_yard_east",
    "wall_yard_back_l",
    "wall_yard_back_r",
    "yard_facade_west",
    "yard_facade_east",
    "wall_alley_west",
    "wall_alley_east",
    "copy_shop_west",
    "copy_shop_east",
    "copy_shop_south",
    "copy_shop_north_l",
    "copy_shop_north_r",
}

# Street-face window openings, center and size, on the Yard facade.
FACADE_WINDOWS = {
    "yard_facade_west": (-4.6, 2.4, 1.22, 1.52),
    "yard_facade_east": (4.8, 2.4, 1.22, 1.52),
}

# Furniture sits on the walking surface. Scale is metres / native size, applied in model space.
PLACEMENTS = {
    "whitechapel_apothecary": [
        {"model": "ClassicConsole_01", "name": "shop_counter", "pos": (0.85, 0.0, 0.62), "yaw": 0, "scale": (1.42, 1.0, 0.92)},
        {"model": "painted_wooden_nightstand", "name": "counter_drawer", "pos": (-0.55, 0.0, 0.62), "yaw": 0, "scale": (1, 1, 1)},
        {"model": "dining_chair_02", "name": "hearth_chair", "pos": (-0.70, 0.0, -1.85), "yaw": 20, "scale": (1, 1, 1)},
        {"model": "fishermans_hat", "name": "chair_hat", "pos": (-0.70, 0.48, -1.85), "yaw": 20, "scale": (1, 1, 1)},
        {"model": "painted_wooden_stool", "name": "hearth_stool", "pos": (-2.05, 0.0, -0.85), "yaw": 15, "scale": (1, 1, 1)},
        {"model": "wooden_bookshelf_worn", "name": "shop_shelf", "pos": (-2.55, 0.0, 1.35), "yaw": 90, "scale": (1, 1, 1)},
        {"model": "vintage_oil_lamp", "name": "counter_lamp", "pos": (0.22, 0.95, 0.58), "yaw": 0, "scale": (0.55, 0.55, 0.55)},
        {"model": "wine_bottles_01", "name": "counter_bottle_a", "pos": (0.48, 0.95, 0.58), "yaw": 0, "scale": (1, 1, 1)},
        {"model": "wine_bottles_01", "name": "counter_bottle_b", "pos": (0.62, 0.95, 0.66), "yaw": 40, "scale": (1, 1, 1)},
        {"model": "ceramic_vase_01", "name": "counter_jar_a", "pos": (0.36, 0.95, 0.70), "yaw": 0, "scale": (0.42, 0.42, 0.42)},
        {"model": "antique_ceramic_vase_01", "name": "counter_jar_b", "pos": (0.50, 0.95, 0.72), "yaw": 25, "scale": (0.38, 0.38, 0.38)},
        {"model": "wooden_bowl_01", "name": "counter_mortar", "pos": (1.12, 0.95, 0.58), "yaw": 15, "scale": (0.72, 0.85, 0.72)},
        {"books": (0, 3, 6, 9, 12), "name": "counter_books", "pos": (0.78, 0.95, 0.54), "yaw": 188, "gap": 0.008, "lean": 0, "scale": 1.22},
        {"books": (14,), "name": "counter_open_book", "pos": (1.22, 0.95, 0.56), "yaw": 100, "gap": 0.0, "lean": 0, "scale": 1.05, "flat": True},
        {"books": (0, 3, 7, 11, 15, 18, 2, 6, 10, 14, 1, 5, 9, 13, 17, 19, 4, 8, 12, 16, 0, 5, 10, 15), "name": "shelf_books_base", "pos": (-2.60, 0.12, 1.92), "yaw": 90, "gap": 0.003, "lean": 2, "scale": 0.84},
        {"books": (0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 2, 7, 12, 17), "name": "shelf_books_low", "pos": (-2.60, 0.40, 1.92), "yaw": 90, "gap": 0.003, "lean": 3, "scale": 0.86},
        {"books": (1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 3, 8, 13, 18), "name": "shelf_books_mid", "pos": (-2.60, 0.68, 1.90), "yaw": 90, "gap": 0.003, "lean": -4, "scale": 0.86},
        {"books": (16, 18, 17, 19, 2, 6, 10, 14, 0, 4, 8, 12, 1, 5, 9, 13, 3, 7, 11, 15), "name": "shelf_books_high", "pos": (-2.60, 1.29, 1.90), "yaw": 90, "gap": 0.003, "lean": 5, "scale": 0.84},
        {"books": (4, 8, 12, 1, 5, 9, 13, 17, 3, 7, 11, 15, 0, 6, 10, 14, 18, 2), "name": "shelf_books_top", "pos": (-2.60, 1.67, 1.88), "yaw": 90, "gap": 0.003, "lean": -3, "scale": 0.82},
        {"model": "chemistry_set", "name": "counter_chemistry", "pos": (1.28, 0.95, 0.78), "yaw": 20, "scale": (0.82, 0.82, 0.82)},
        {"model": "vintage_wooden_drawer_01", "name": "shop_cabinet", "pos": (1.20, 0.0, -2.02), "yaw": 0, "scale": (1, 1, 1)},
        {"model": "wicker_basket_01", "name": "herb_basket", "pos": (-2.48, 0.97, 0.78), "yaw": 90, "scale": (0.62, 0.62, 0.62)},
        {"model": "nettle_plant", "name": "herb_bundle", "pos": (-2.48, 1.04, 0.78), "yaw": 90, "scale": (0.22, 0.38, 0.22)},
        {"model": "ceramic_vase_01", "name": "shelf_jar_a", "pos": (-2.48, 0.97, 1.86), "yaw": 10, "scale": (0.32, 0.32, 0.32)},
        {"model": "antique_ceramic_vase_01", "name": "shelf_jar_b", "pos": (-2.48, 1.29, 0.76), "yaw": -15, "scale": (0.30, 0.30, 0.30)},
        {"model": "wine_bottles_01", "name": "shelf_bottles", "pos": (-2.48, 1.67, 0.78), "yaw": 90, "scale": (0.80, 0.80, 0.80)},
        {"model": "wooden_bowl_01", "name": "shelf_bowl", "pos": (-2.48, 0.12, 0.76), "yaw": 20, "scale": (0.55, 0.62, 0.55)},
        {"model": "lantern_chandelier_01", "name": "shop_ceiling_lamp", "pos": (0.0, 3.09, 0.0), "yaw": 0, "scale": (1, 1, 1)},
        {"model": "street_lamp_01", "name": "alley_gas_lamp", "pos": (-1.35, 0.0, 8.4), "yaw": 90, "scale": (0.62, 0.62, 0.62)},
        {"model": "wooden_lantern_01", "name": "alley_lantern_a", "pos": (0.0, 2.12, 10.5), "yaw": 0, "scale": (1.15, 1.15, 1.15)},
        {"model": "wooden_lantern_01", "name": "alley_lantern_b", "pos": (0.0, 2.12, 15.09), "yaw": 20, "scale": (1.15, 1.15, 1.15)},
        {"model": "wooden_lantern_01", "name": "upstairs_lantern", "pos": (0.0, 5.22, 0.0), "yaw": 0, "scale": (1.2, 1.2, 1.2)},
        {"model": "street_lamp_01", "name": "street_lamp_a", "pos": (-2.4, 0.0, 21.6), "yaw": 0, "scale": (0.78, 0.78, 0.78)},
        {"model": "street_lamp_01", "name": "street_lamp_b", "pos": (2.4, 0.0, 24.4), "yaw": 180, "scale": (0.78, 0.78, 0.78)},
    ],
    "baker_street_221b": [],
    "scotland_yard": [
        {"model": "painted_wooden_table", "name": "duty_desk_mesh", "pos": (1.32, 0.0, 6.15), "yaw": 0, "scale": (0.70, 0.82, 0.78)},
        {"model": "street_lamp_01", "name": "yard_street_lamp", "pos": (2.60, 0.0, 9.40), "yaw": 0, "scale": (0.72, 0.72, 0.72)},
        {"books": (2, 5, 10, 15, 19), "name": "duty_books", "pos": (1.08, 0.79, 6.08), "yaw": 12, "gap": 0.008, "lean": -4, "scale": 1.16},
        {"model": "binder_notebook", "name": "duty_binder", "pos": (1.52, 0.79, 6.22), "yaw": 18, "scale": (1, 1, 1)},
        {"model": "dining_chair_02", "name": "duty_chair", "pos": (1.32, 0.0, 5.45), "yaw": 180, "scale": (1, 1, 1)},
        {"model": "clipboard", "name": "duty_clipboard", "pos": (1.05, 0.79, 6.28), "yaw": 15, "scale": (1, 1, 1)},
        {"model": "painted_wooden_cabinet", "name": "duty_cabinet", "pos": (-1.55, 0.38, 7.35), "yaw": 90, "scale": (1, 1, 1)},
    ],
}


def pad4(data: bytes, fill: bytes = b"\x00") -> bytes:
    return data + fill * ((4 - (len(data) % 4)) % 4)


class Scene:
    def __init__(self, name: str) -> None:
        self.name = name
        self.bin = bytearray()
        self.views: list[dict] = []
        self.accessors: list[dict] = []
        self.images: list[dict] = []
        self.textures: list[dict] = []
        self.samplers = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
        self.materials: list[dict] = []
        self.meshes: list[dict] = []
        self.nodes: list[dict] = []
        self.image_index: dict[str, int] = {}
        self.texture_index: dict[str, int] = {}

    def add_bytes(self, data: bytes, target: int | None = None) -> int:
        offset = len(self.bin)
        self.bin.extend(data)
        while len(self.bin) % 4:
            self.bin.append(0)
        view = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
        if target:
            view["target"] = target
        self.views.append(view)
        return len(self.views) - 1

    def add_accessor(self, view: int, component: int, count: int, type_: str, minv=None, maxv=None) -> int:
        acc = {"bufferView": view, "componentType": component, "count": count, "type": type_}
        if minv is not None:
            acc["min"] = minv
            acc["max"] = maxv
        self.accessors.append(acc)
        return len(self.accessors) - 1

    def texture(self, path: Path) -> int:
        key = str(path)
        if key in self.texture_index:
            return self.texture_index[key]
        data = path.read_bytes()
        digest = data
        if digest in self.image_index:
            self.texture_index[key] = self.image_index[digest]
            return self.texture_index[key]
        view = self.add_bytes(data)
        mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        self.images.append({"mimeType": mime, "bufferView": view, "name": path.stem})
        self.textures.append({"sampler": 0, "source": len(self.images) - 1})
        self.texture_index[key] = len(self.textures) - 1
        self.image_index[digest] = self.texture_index[key]
        return self.texture_index[key]

    def material_pbr(self, name: str, color, *, texture: int | None = None, normal: int | None = None, rough_tex: int | None = None, metallic=0.0, roughness=0.8, alpha=1.0, emissive=None, emissive_texture: int | None = None, double_sided=False) -> int:
        mat = {
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorFactor": [color[0], color[1], color[2], alpha],
                "metallicFactor": metallic,
                "roughnessFactor": roughness,
            },
        }
        if texture is not None:
            mat["pbrMetallicRoughness"]["baseColorTexture"] = {"index": texture}
        if rough_tex is not None:
            mat["pbrMetallicRoughness"]["metallicRoughnessTexture"] = {"index": rough_tex}
        if normal is not None:
            mat["normalTexture"] = {"index": normal}
        if alpha < 1:
            mat["alphaMode"] = "BLEND"
            mat["doubleSided"] = True
        elif double_sided:
            mat["doubleSided"] = True
        if emissive:
            mat["emissiveFactor"] = list(emissive)
        if emissive_texture is not None:
            mat["emissiveTexture"] = {"index": emissive_texture}
        self.materials.append(mat)
        return len(self.materials) - 1

    def add_mesh(self, name: str, positions, normals, uvs, indices, material: int, extras=None) -> None:
        xs, ys, zs = positions[0::3], positions[1::3], positions[2::3]
        pos_view = self.add_bytes(struct.pack(f"<{len(positions)}f", *positions), 34962)
        nrm_view = self.add_bytes(struct.pack(f"<{len(normals)}f", *normals), 34962)
        uv_view = self.add_bytes(struct.pack(f"<{len(uvs)}f", *uvs), 34962)
        idx_view = self.add_bytes(struct.pack(f"<{len(indices)}I", *indices), 34963)
        pos = self.add_accessor(pos_view, 5126, len(positions) // 3, "VEC3", [min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)])
        nrm = self.add_accessor(nrm_view, 5126, len(normals) // 3, "VEC3")
        uv = self.add_accessor(uv_view, 5126, len(uvs) // 2, "VEC2")
        idx = self.add_accessor(idx_view, 5125, len(indices), "SCALAR")
        self.meshes.append(
            {
                "name": name,
                "primitives": [{"attributes": {"POSITION": pos, "NORMAL": nrm, "TEXCOORD_0": uv}, "indices": idx, "material": material}],
            }
        )
        node = {"name": name, "mesh": len(self.meshes) - 1}
        if extras:
            node["extras"] = extras
        self.nodes.append(node)

    def add_empty(self, name: str, translation, extras=None, yaw_deg=0.0) -> None:
        yaw = math.radians(yaw_deg)
        node = {
            "name": name,
            "translation": [float(translation[0]), float(translation[1]), float(translation[2])],
            "rotation": [0.0, math.sin(yaw / 2), 0.0, math.cos(yaw / 2)],
        }
        if extras:
            node["extras"] = extras
        self.nodes.append(node)

    def to_glb(self) -> bytes:
        gltf = {
            "asset": {"version": "2.0", "generator": "first-game finished-room dresser", "extras": {"units": "meters", "up": "Y"}},
            "scene": 0,
            "scenes": [{"name": self.name, "nodes": list(range(len(self.nodes)))}],
            "nodes": self.nodes,
            "meshes": self.meshes,
            "materials": self.materials,
            "textures": self.textures,
            "images": self.images,
            "samplers": self.samplers,
            "accessors": self.accessors,
            "bufferViews": self.views,
            "buffers": [{"byteLength": len(self.bin)}],
        }
        json_bytes = pad4(json.dumps(gltf, separators=(",", ":")).encode(), b" ")
        bin_bytes = pad4(bytes(self.bin))
        total = 12 + 8 + len(json_bytes) + 8 + len(bin_bytes)
        return b"".join(
            [
                struct.pack("<4sII", b"glTF", 2, total),
                struct.pack("<I4s", len(json_bytes), b"JSON"),
                json_bytes,
                struct.pack("<I4s", len(bin_bytes), b"BIN\x00"),
                bin_bytes,
            ]
        )


def box_arrays(sx, sy, sz, tile=1.6):
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    faces = [
        ([(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)], (0, 0, 1), sx, sy),
        ([(hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)], (0, 0, -1), sx, sy),
        ([(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)], (0, 1, 0), sx, sz),
        ([(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)], (0, -1, 0), sx, sz),
        ([(hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)], (1, 0, 0), sz, sy),
        ([(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)], (-1, 0, 0), sz, sy),
    ]
    positions, normals, uvs, indices = [], [], [], []
    for corners, normal, u_span, v_span in faces:
        base = len(positions) // 3
        uv = [(0, 0), (u_span / tile, 0), (u_span / tile, v_span / tile), (0, v_span / tile)]
        for corner, tex in zip(corners, uv):
            positions.extend(corner)
            normals.extend(normal)
            uvs.extend(tex)
        indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    return positions, normals, uvs, indices


def flame_volume_arrays(radius, height, segments=18, twist=1.6, lobes=3, seed=0.0):
    """Closed, twisting flame body with thickness through the firebox, not a flat card."""
    rings = (
        (0.00, 0.62),
        (0.08, 0.92),
        (0.20, 1.00),
        (0.36, 0.86),
        (0.52, 0.64),
        (0.68, 0.42),
        (0.82, 0.24),
        (0.93, 0.10),
        (1.00, 0.02),
    )
    positions, normals, uvs, indices = [], [], [], []
    bend = 0.22 * radius * (1.0 if seed >= 0 else -1.0)

    def ring_point(i, y_frac, scale):
        ang = (i / segments) * math.tau + twist * y_frac
        wobble = 1.0 + 0.28 * math.sin(lobes * ang + seed) + 0.12 * math.sin((lobes + 2) * ang + seed * 1.7)
        rr = radius * scale * wobble
        # Lean the tongue and keep depth comparable to width so the hearth camera sees a body.
        lean = bend * (y_frac ** 1.35)
        return (math.cos(ang) * rr + lean, y_frac * height, math.sin(ang) * rr * 0.92)

    for r in range(len(rings) - 1):
        y0, s0 = rings[r]
        y1, s1 = rings[r + 1]
        for i in range(segments):
            p00 = ring_point(i, y0, s0)
            p10 = ring_point(i + 1, y0, s0)
            p11 = ring_point(i + 1, y1, s1)
            p01 = ring_point(i, y1, s1)
            nx = (p00[0] + p10[0]) * 0.5
            nz = (p00[2] + p10[2]) * 0.5
            length = math.hypot(nx, nz) or 1.0
            normal = (nx / length, 0.28, nz / length)
            base = len(positions) // 3
            for corner, uv in zip((p00, p10, p11, p01), ((i / segments, y0), ((i + 1) / segments, y0), ((i + 1) / segments, y1), (i / segments, y1))):
                positions.extend(corner)
                normals.extend(normal)
                uvs.extend(uv)
            indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    # Cap the root so the tongue reads as a volume sitting in the coals.
    centre = len(positions) // 3
    positions.extend((0.0, 0.0, 0.0))
    normals.extend((0.0, -1.0, 0.0))
    uvs.extend((0.5, 0.0))
    for i in range(segments):
        p0 = ring_point(i, rings[0][0], rings[0][1])
        p1 = ring_point(i + 1, rings[0][0], rings[0][1])
        base = len(positions) // 3
        for corner in (p0, p1):
            positions.extend(corner)
            normals.extend((0.0, -1.0, 0.0))
            uvs.extend((0.5, 0.0))
        indices.extend((centre, base + 1, base))
    return positions, normals, uvs, indices


def cylinder_arrays(radius, height, segments=14, tile=1.2):
    positions, normals, uvs, indices = [], [], [], []
    hy = height / 2
    for i in range(segments):
        a0 = (i / segments) * math.tau
        a1 = ((i + 1) / segments) * math.tau
        pts = [
            (math.cos(a0) * radius, -hy, math.sin(a0) * radius),
            (math.cos(a1) * radius, -hy, math.sin(a1) * radius),
            (math.cos(a1) * radius, hy, math.sin(a1) * radius),
            (math.cos(a0) * radius, hy, math.sin(a0) * radius),
        ]
        n = (math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2))
        base = len(positions) // 3
        for p, uv in zip(pts, ((i / segments, 0), ((i + 1) / segments, 0), ((i + 1) / segments, height / tile), (i / segments, height / tile))):
            positions.extend(p)
            normals.extend(n)
            uvs.extend(uv)
        indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    return positions, normals, uvs, indices


def transform(positions, normals, pos, yaw_deg, pitch_deg=0.0):
    yaw = math.radians(yaw_deg or 0)
    pitch = math.radians(pitch_deg or 0)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    out_p, out_n = [], []
    px, py, pz = pos

    def rotate(x, y, z):
        # Pitch around X, then yaw around Y.
        y2 = y * cp - z * sp
        z2 = y * sp + z * cp
        return (x * cy + z2 * sy, y2, -x * sy + z2 * cy)

    for i in range(0, len(positions), 3):
        rx, ry, rz = rotate(positions[i], positions[i + 1], positions[i + 2])
        out_p.extend((rx + px, ry + py, rz + pz))
        nx, ny, nz = rotate(normals[i], normals[i + 1], normals[i + 2])
        out_n.extend((nx, ny, nz))
    return out_p, out_n


def material_key(module: dict) -> str:
    color = module.get("color", "plaster")
    module_id = module.get("id")
    if module_id == "floor_duty":
        return "wood_floor"
    if module_id in ASHLAR_IDS:
        return "ashlar"
    if module_id in ("wall_duty_back_l", "wall_duty_back_r", "wall_duty_west", "wall_duty_east"):
        return "stone_brick"
    if isinstance(color, str) and color.startswith("#"):
        return "leather"
    if isinstance(color, str) and color in MATERIAL_FOR_COLOR:
        return MATERIAL_FOR_COLOR[color]
    part = module.get("part")
    if part == "window":
        return "glass"
    if part in ("floor", "step"):
        return "wood_floor" if module.get("color") == "wood" else "stone"
    if part == "door":
        return "wood"
    return "plaster"


def build_materials(scene: Scene) -> dict[str, int]:
    def maps(folder):
        base = TEX / folder
        return scene.texture(base / "diff.jpg"), scene.texture(base / "nor.jpg"), scene.texture(base / "rough.jpg")

    mats = {}
    brick = maps("red_brick_03")
    plaster = maps("plastered_wall_02")
    wood = maps("oak_wood_planks")
    floor = maps("dark_wooden_planks")
    stone = maps("cobblestone_floor_04")
    ashlar = maps("sandstone_blocks_08")
    stone_brick = maps("stone_brick_wall_001")
    metal = maps("metal_plate")
    leather = maps("brown_leather")
    bark = maps("bark_brown_01")
    marble = maps("marble_01")
    mats["brick"] = scene.material_pbr("brick", (1, 1, 1), texture=brick[0], normal=brick[1], rough_tex=brick[2], roughness=1, double_sided=True)
    mats["plaster"] = scene.material_pbr("plaster", (0.92, 0.86, 0.76), texture=plaster[0], normal=plaster[1], roughness=0.92, double_sided=True)
    mats["wood"] = scene.material_pbr("wood", (1, 1, 1), texture=wood[0], normal=wood[1], rough_tex=wood[2], roughness=1, double_sided=True)
    mats["wood_floor"] = scene.material_pbr("wood_floor", (1, 1, 1), texture=floor[0], normal=floor[1], rough_tex=floor[2], roughness=1, double_sided=True)
    mats["stone"] = scene.material_pbr("stone", (1, 1, 1), texture=stone[0], normal=stone[1], rough_tex=stone[2], roughness=1, double_sided=True)
    mats["ashlar"] = scene.material_pbr("ashlar", (1, 1, 1), texture=ashlar[0], normal=ashlar[1], rough_tex=ashlar[2], roughness=1, double_sided=True)
    mats["stone_brick"] = scene.material_pbr("stone_brick", (1, 1, 1), texture=stone_brick[0], normal=stone_brick[1], rough_tex=stone_brick[2], roughness=1, double_sided=True)
    mats["ashlar_joint"] = scene.material_pbr("ashlar_joint", (0.28, 0.25, 0.21), roughness=0.98, double_sided=True)
    mats["marble"] = scene.material_pbr("marble", (1, 1, 1), texture=marble[0], normal=marble[1], rough_tex=marble[2], roughness=0.55, double_sided=True)
    mats["bark"] = scene.material_pbr("bark", (1, 1, 1), texture=bark[0], normal=bark[1], rough_tex=bark[2], roughness=1, double_sided=True)
    mats["log"] = scene.material_pbr("log", (1.20, 1.08, 0.92), texture=bark[0], normal=bark[1], rough_tex=bark[2], roughness=0.92, emissive=(0.38, 0.24, 0.12), emissive_texture=bark[0], double_sided=True)
    mats["log_end"] = scene.material_pbr("log_end", (1.15, 1.02, 0.82), texture=wood[0], normal=wood[1], roughness=0.78, emissive=(0.22, 0.14, 0.07), emissive_texture=wood[0], double_sided=True)
    mats["firebrick"] = scene.material_pbr("firebrick", (0.86, 0.70, 0.58), texture=brick[0], normal=brick[1], rough_tex=brick[2], roughness=1, emissive=(0.16, 0.08, 0.04), emissive_texture=brick[0], double_sided=True)
    mats["mortar"] = scene.material_pbr("mortar", (0.33, 0.30, 0.26), roughness=0.96, double_sided=True)
    mats["panel"] = scene.material_pbr("panel", (0.55, 0.40, 0.26), texture=wood[0], normal=wood[1], roughness=0.72, double_sided=True)
    mats["coal"] = scene.material_pbr("coal", (0.22, 0.14, 0.10), roughness=0.92, emissive=(0.06, 0.02, 0.008), double_sided=True)
    mats["ash"] = scene.material_pbr("ash", (0.34, 0.30, 0.26), roughness=0.96, double_sided=True)
    mats["soot"] = scene.material_pbr("soot", (0.16, 0.12, 0.10), roughness=0.95, double_sided=True)
    mats["brass"] = scene.material_pbr("brass", (0.72, 0.55, 0.22), metallic=0.7, roughness=0.35, double_sided=True)
    mats["metal"] = scene.material_pbr("metal", (0.55, 0.55, 0.57), texture=metal[0], normal=metal[1], metallic=0.35, roughness=0.48, double_sided=True)
    mats["lamp"] = scene.material_pbr("lamp", (0.85, 0.72, 0.42), texture=metal[0], normal=metal[1], metallic=0.2, roughness=0.4, emissive=(0.55, 0.38, 0.12), double_sided=True)
    mats["leather"] = scene.material_pbr("leather", (1, 1, 1), texture=leather[0], normal=leather[1], rough_tex=leather[2], roughness=0.7, double_sided=True)
    mats["paper"] = scene.material_pbr("paper", (0.86, 0.82, 0.72), texture=plaster[0], roughness=0.9, double_sided=True)
    mats["ember"] = scene.material_pbr("ember", (0.70, 0.26, 0.06), roughness=0.58, emissive=(0.78, 0.24, 0.05), double_sided=True)
    mats["glass"] = scene.material_pbr("glass", (0.78, 0.86, 0.88), metallic=0.05, roughness=0.08, alpha=0.22)
    mats["window_glass"] = scene.material_pbr("window_glass", (0.70, 0.80, 0.84), metallic=0.22, roughness=0.04, alpha=0.20)
    mats["sky"] = scene.material_pbr("sky", (0.62, 0.70, 0.78), roughness=1.0, emissive=(0.18, 0.22, 0.26), double_sided=True)
    mats["court_shadow"] = scene.material_pbr("court_shadow", (0.18, 0.16, 0.14), roughness=0.92, double_sided=True)
    # Opaque emissive volumes. Translucent yellow shells washed out to cream cards under the room lights.
    mats["flame_outer"] = scene.material_pbr("flame_outer", (0.55, 0.08, 0.02), roughness=0.78, emissive=(0.22, 0.03, 0.006), double_sided=True)
    mats["flame_mid"] = scene.material_pbr("flame_mid", (0.92, 0.28, 0.03), roughness=0.70, emissive=(0.32, 0.08, 0.01), double_sided=True)
    mats["flame_inner"] = scene.material_pbr("flame_inner", (1.00, 0.52, 0.08), roughness=0.62, emissive=(0.36, 0.14, 0.02), double_sided=True)
    mats["marker_spawn"] = scene.material_pbr("marker_spawn", (0.20, 0.70, 0.35))
    mats["marker_stand"] = scene.material_pbr("marker_stand", (0.85, 0.55, 0.15))
    mats["marker_exit"] = scene.material_pbr("marker_exit", (0.25, 0.55, 0.85))
    from dress_baker_street import add_baker_materials

    add_baker_materials(scene, mats)
    return mats


_GLTF_IMPORTS: dict[tuple[int, str], dict] = {}
BAKER_IMPORT = False


def _import_gltf(scene: Scene, folder: Path) -> dict:
    """Copy one glTF into the scene once. Later placements reuse its meshes."""
    key = (id(scene), str(folder.resolve()))
    cached = _GLTF_IMPORTS.get(key)
    if cached is not None:
        return cached
    gltf_path = next(folder.glob("*.gltf"))
    gltf = json.loads(gltf_path.read_text())
    blob = (gltf_path.parent / gltf["buffers"][0]["uri"]).read_bytes()
    view_map = []
    for view in gltf["bufferViews"]:
        start = view.get("byteOffset", 0)
        data = blob[start : start + view["byteLength"]]
        index = scene.add_bytes(data, view.get("target"))
        # Interleaved Mint buffers store position, normal, and uv in one stride.
        # Dropping byteStride makes the viewer read those records as loose floats.
        if view.get("byteStride"):
            scene.views[index]["byteStride"] = view["byteStride"]
        view_map.append(index)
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
            # Reuse an identical image already embedded for this room.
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
        # Several Mint furniture maps mark leather and wood as fully metallic.
        if folder.name in {"leather_armchair", "wingback_armchair", "writing_desk"}:
            pbr = copied.setdefault("pbrMetallicRoughness", {})
            pbr["metallicFactor"] = 0.0
            if folder.name == "wingback_armchair":
                # Brown leather grain, not the glossy vinyl the metallic atlas produced.
                pbr["roughnessFactor"] = 0.70
                pbr["baseColorFactor"] = [1.06, 0.96, 0.86, 1.0]
                pbr.pop("metallicRoughnessTexture", None)
                if "normalTexture" in copied:
                    copied["normalTexture"]["scale"] = 1.35
            elif pbr.get("roughnessFactor", 1) > 0.85:
                pbr["roughnessFactor"] = 0.58
            copied["pbrMetallicRoughness"] = pbr
        if BAKER_IMPORT and folder.name == "tufted_leather_sofa":
            pbr = copied.setdefault("pbrMetallicRoughness", {})
            pbr["metallicFactor"] = 0.0
            pbr["roughnessFactor"] = 0.66
            pbr["baseColorFactor"] = [1.02, 0.90, 0.76, 1.0]
            pbr.pop("metallicRoughnessTexture", None)
            copied["pbrMetallicRoughness"] = pbr
        if BAKER_IMPORT and folder.name == "window_curtains":
            pbr = copied.setdefault("pbrMetallicRoughness", {})
            pbr["metallicFactor"] = 0.0
            pbr["roughnessFactor"] = 0.92
            copied["pbrMetallicRoughness"] = pbr
        # Baker-only: Poly Haven maps omit metallicFactor, which defaults to metal
        # and turns the worn cases and round tables black under room lights.
        if BAKER_IMPORT and folder.name == "wooden_bookshelf_worn":
            pbr = copied.setdefault("pbrMetallicRoughness", {})
            pbr["metallicFactor"] = 0.0
            pbr["roughnessFactor"] = 0.72
            pbr["baseColorFactor"] = [0.72, 0.54, 0.38, 1.0]
            copied["pbrMetallicRoughness"] = pbr
        if BAKER_IMPORT and folder.name == "sofa_02":
            pbr = copied.setdefault("pbrMetallicRoughness", {})
            pbr["metallicFactor"] = 0.0
            pbr["roughnessFactor"] = 0.62
            pbr["baseColorFactor"] = [1.28, 1.16, 1.04, 1.0]
            copied["pbrMetallicRoughness"] = pbr
        if BAKER_IMPORT and folder.name == "round_wooden_table_02":
            pbr = copied.setdefault("pbrMetallicRoughness", {})
            pbr["metallicFactor"] = 0.0
            pbr["roughnessFactor"] = 0.62
            pbr["baseColorFactor"] = [1.55, 1.28, 1.02, 1.0]
            copied["pbrMetallicRoughness"] = pbr
        if BAKER_IMPORT and folder.name == "book_encyclopedia_set_01":
            pbr = copied.setdefault("pbrMetallicRoughness", {})
            pbr["metallicFactor"] = 0.0
            pbr["roughnessFactor"] = 0.62
            # Keep the encyclopedia leather dark. A heavy lift turns every spine into the same tan strip.
            pbr["baseColorFactor"] = [1.22, 1.10, 0.96, 1.0]
            copied["pbrMetallicRoughness"] = pbr
        if BAKER_IMPORT and folder.name == "vintage_oil_lamp":
            # The shade atlas is a floral print. The plate lamp is brass, cream glass, and a flame.
            pbr = copied.setdefault("pbrMetallicRoughness", {})
            name = copied.get("name") or ""
            pbr.pop("baseColorTexture", None)
            pbr["metallicFactor"] = 0.0
            if "glass" in name:
                pbr["baseColorFactor"] = [0.92, 0.86, 0.68, 0.38]
                pbr["roughnessFactor"] = 0.08
                copied["alphaMode"] = "BLEND"
                copied["doubleSided"] = True
                copied["emissiveFactor"] = [0.28, 0.16, 0.05]
            elif "flame" in name:
                pbr["baseColorFactor"] = [1.0, 0.72, 0.28, 0.9]
                pbr["roughnessFactor"] = 0.4
                copied["emissiveFactor"] = [0.95, 0.48, 0.10]
                copied["alphaMode"] = "BLEND"
            else:
                pbr["baseColorFactor"] = [0.62, 0.44, 0.18, 1.0]
                pbr["metallicFactor"] = 0.78
                pbr["roughnessFactor"] = 0.32
            copied["pbrMetallicRoughness"] = pbr
        # Mint tube glass is an opaque pale atlas, which hides the amber dose.
        if BAKER_IMPORT and folder.name == "glass_test_tube":
            pbr = copied.setdefault("pbrMetallicRoughness", {})
            pbr.pop("baseColorTexture", None)
            pbr["baseColorFactor"] = [0.78, 0.86, 0.84, 0.16]
            pbr["metallicFactor"] = 0.0
            pbr["roughnessFactor"] = 0.04
            pbr.pop("metallicRoughnessTexture", None)
            copied["pbrMetallicRoughness"] = pbr
            copied["alphaMode"] = "BLEND"
            copied["doubleSided"] = True
        if BAKER_IMPORT and folder.name == "coal_ore_rock":
            pbr = copied.setdefault("pbrMetallicRoughness", {})
            pbr["metallicFactor"] = 0.0
            pbr["roughnessFactor"] = 0.94
            pbr.pop("metallicRoughnessTexture", None)
            # Dark coal. The roughness atlas otherwise leaves the lumps glossy
            # enough to read as pale chips under the fire.
            pbr["baseColorFactor"] = [0.34, 0.18, 0.10, 1.0]
            copied["pbrMetallicRoughness"] = pbr
            copied["emissiveFactor"] = [0.28, 0.08, 0.015]
        scene.materials.append(copied)
        mat_map.append(len(scene.materials) - 1)
    mesh_map = []
    for mesh in gltf.get("meshes", []):
        copied = {"name": f"{folder.name}_{mesh.get('name', 'mesh')}", "primitives": []}
        for prim in mesh["primitives"]:
            attrs = {key: acc_map[idx] for key, idx in prim["attributes"].items()}
            item = {"attributes": attrs, "material": mat_map[prim["material"]] if "material" in prim else 0}
            if "indices" in prim:
                item["indices"] = acc_map[prim["indices"]]
            copied["primitives"].append(item)
        scene.meshes.append(copied)
        mesh_map.append(len(scene.meshes) - 1)
    cached = {
        "nodes": gltf.get("nodes", []),
        "mesh_map": mesh_map,
        "roots": gltf["scenes"][gltf.get("scene", 0)]["nodes"],
    }
    _GLTF_IMPORTS[key] = cached
    return cached


def append_gltf(scene: Scene, folder: Path, name: str, translation, yaw_deg: float, scale, pitch_deg: float = 0.0) -> None:
    imported = _import_gltf(scene, folder)
    mesh_map = imported["mesh_map"]
    node_base = len(scene.nodes)
    for node in imported["nodes"]:
        copied = {k: v for k, v in node.items() if k not in ("mesh", "children", "camera")}
        if "mesh" in node:
            copied["mesh"] = mesh_map[node["mesh"]]
        scene.nodes.append(copied)
    # Remap children after all nodes exist.
    for i, node in enumerate(imported["nodes"]):
        if "children" in node:
            scene.nodes[node_base + i]["children"] = [node_base + c for c in node["children"]]
    roots = imported["roots"]
    yaw = math.radians(yaw_deg or 0)
    pitch = math.radians(pitch_deg or 0)
    # Pitch around X, then yaw around Y, matching transform().
    cy, sy = math.cos(yaw / 2), math.sin(yaw / 2)
    cp, sp = math.cos(pitch / 2), math.sin(pitch / 2)
    holder = {
        "name": name,
        "translation": [float(translation[0]), float(translation[1]), float(translation[2])],
        "rotation": [cy * sp, sy * cp, -sy * sp, cy * cp],
        "scale": [float(scale[0]), float(scale[1]), float(scale[2])],
        "children": [node_base + r for r in roots],
        "extras": {"dressed_prop": True, "source_model": folder.name},
    }
    scene.nodes.append(holder)


def add_box(scene: Scene, name: str, size, position, yaw, material: int, extras=None, pitch=0.0) -> None:
    arrays = box_arrays(*size, tile=1.2)
    positions, normals = transform(arrays[0], arrays[1], position, yaw, pitch)
    scene.add_mesh(name, positions, normals, arrays[2], arrays[3], material, extras)


def model_folder(item: dict) -> Path:
    if item.get("model_path") == "door":
        return QUATERNIUS / "door_paneled"
    if item.get("model_path") == "fireplace":
        return QUATERNIUS / "fireplace"
    if item.get("model_path") == "gate_pier":
        return QUATERNIUS / "gate_pier"
    return MODELS / item["model"]


def module_point(module: dict, local) -> tuple[float, float, float]:
    yaw = math.radians(module.get("yaw", 0) or 0)
    cy, sy = math.cos(yaw), math.sin(yaw)
    lx, ly, lz = local
    px, py, pz = module["position"]
    return (lx * cy + lz * sy + px, ly + py, -lx * sy + lz * cy + pz)


def add_window_frame(scene: Scene, module: dict, material: int) -> None:
    sx, sy, sz = module["size"]
    yaw = module.get("yaw", 0) or 0
    thick = 0.05
    depth = min(sx, sz) + 0.04
    extras = {"module_id": module["id"], "part": "window_frame", "dressed_trim": True}
    # Local axes: the thin size axis is the glass pane. Jambs stay thin.
    if sx <= sz:
        bars = [
            ("l", (depth, sy + thick * 2, thick), (0, 0, -sz / 2)),
            ("r", (depth, sy + thick * 2, thick), (0, 0, sz / 2)),
            ("b", (depth, thick, sz), (0, -sy / 2, 0)),
            ("t", (depth, thick, sz), (0, sy / 2, 0)),
        ]
        if sz > 0.9:
            bars.append(("m", (depth, sy, thick * 0.7), (0, 0, 0)))
    else:
        bars = [
            ("l", (thick, sy + thick * 2, depth), (-sx / 2, 0, 0)),
            ("r", (thick, sy + thick * 2, depth), (sx / 2, 0, 0)),
            ("b", (sx, thick, depth), (0, -sy / 2, 0)),
            ("t", (sx, thick, depth), (0, sy / 2, 0)),
        ]
        if sx > 0.9:
            bars.append(("m", (thick * 0.7, sy, depth), (0, 0, 0)))
    for suffix, size, local in bars:
        add_box(scene, f"{module['id']}_frame_{suffix}", size, module_point(module, local), yaw, material, extras)


def stair_runs(modules: list[dict]) -> list[list[dict]]:
    steps = [m for m in modules if m.get("part") == "step"]
    groups: dict[tuple, list[dict]] = {}
    for step in steps:
        key = (round(step["position"][0], 1), round(step["size"][0], 1))
        groups.setdefault(key, []).append(step)
    runs = []
    for group in groups.values():
        group = sorted(group, key=lambda m: m["position"][1])
        if len(group) < 4:
            continue
        rise = group[-1]["position"][1] - group[0]["position"][1]
        if rise < 1.0:
            continue
        runs.append(group)
    return runs


def add_cylinder(scene: Scene, name: str, radius: float, height: float, position, material: int, extras=None, yaw=0.0, pitch=0.0) -> None:
    arrays = cylinder_arrays(radius, height, 12)
    positions, normals = transform(arrays[0], arrays[1], position, yaw, pitch)
    scene.add_mesh(name, positions, normals, arrays[2], arrays[3], material, extras)


def add_paneled_door(scene: Scene, module: dict, wood: int, brass: int) -> None:
    sx, sy, sz = module["size"]
    yaw = module.get("yaw", 0) or 0
    px, py, pz = module["position"]
    # Keep the molded Door_8 leaf near real thickness so the raised panels still read.
    thickness = 0.10
    scale = (sx / DOOR_NATIVE[0], sy / DOOR_NATIVE[1], thickness / 0.220)
    append_gltf(
        scene,
        QUATERNIUS / "door_paneled",
        module["id"],
        (px, py - sy / 2.0, pz),
        yaw,
        scale,
    )
    extras = {"module_id": module["id"], "part": "door_frame", "dressed_trim": True}
    frame_z = max(0.14, sz * 2.2)
    for side, x in (("l", -sx / 2 - 0.055), ("r", sx / 2 + 0.055)):
        add_box(scene, f"{module['id']}_jamb_{side}", (0.10, sy + 0.14, frame_z), module_point(module, (x, 0.03, 0)), yaw, wood, extras)
    add_box(scene, f"{module['id']}_head", (sx + 0.22, 0.11, frame_z), module_point(module, (0, sy / 2 + 0.055, 0)), yaw, wood, extras)
    add_box(scene, f"{module['id']}_threshold", (sx + 0.16, 0.04, frame_z * 0.7), module_point(module, (0, -sy / 2 + 0.01, 0)), yaw, wood, extras)
    del brass


def add_stair_cheek(scene: Scene, name: str, x0: float, x1: float, profile: list[tuple[float, float]], material: int, extras=None) -> None:
    """Extrude a YZ side profile across X so the stair flank is one board."""
    if x1 < x0:
        x0, x1 = x1, x0
    positions, normals, uvs, indices = [], [], [], []

    def add_face(corners, normal, uv_corners):
        ax, ay, az = corners[0]
        bx, by, bz = corners[1]
        cx, cy, cz = corners[2]
        ux, uy, uz = bx - ax, by - ay, bz - az
        vx, vy, vz = cx - ax, cy - ay, cz - az
        gx, gy, gz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        if gx * normal[0] + gy * normal[1] + gz * normal[2] < 0:
            corners = list(reversed(corners))
            uv_corners = list(reversed(uv_corners))
        base = len(positions) // 3
        for corner, tex in zip(corners, uv_corners):
            positions.extend(corner)
            normals.extend(normal)
            uvs.extend(tex)
        for i in range(1, len(corners) - 1):
            indices.extend((base, base + i, base + i + 1))

    # Outer and inner faces. Profile runs around the board, (z, y).
    outer = [(x1, y, z) for z, y in profile]
    inner = [(x0, y, z) for z, y in reversed(profile)]
    z_min = min(z for z, _ in profile)
    y_min = min(y for _, y in profile)

    def side_uv(points):
        return [((z - z_min) / 1.2, (y - y_min) / 1.2) for _, y, z in points]

    add_face(outer, (1, 0, 0), side_uv(outer))
    add_face(inner, (-1, 0, 0), side_uv(inner))
    count = len(profile)
    for i in range(count):
        z_a, y_a = profile[i]
        z_b, y_b = profile[(i + 1) % count]
        edge = math.hypot(z_b - z_a, y_b - y_a) or 1.0
        # Outward normal in the YZ plane, then corrected if the profile is clockwise.
        ny, nz = (z_b - z_a) / edge, -(y_b - y_a) / edge
        corners = [(x0, y_a, z_a), (x1, y_a, z_a), (x1, y_b, z_b), (x0, y_b, z_b)]
        uv = [(0, 0), ((x1 - x0) / 1.2, 0), ((x1 - x0) / 1.2, edge / 1.2), (0, edge / 1.2)]
        add_face(corners, (0, ny, nz), uv)
    scene.add_mesh(name, positions, normals, uvs, indices, material, extras)


def dressed_tread_top(step: dict) -> float:
    """Top of the dressed tread box placed in add_closed_stairs."""
    layout_top = step["position"][1] + step["size"][1] / 2.0
    return layout_top + 0.012 + 0.045 / 2.0


def dressed_tread_span(step: dict, direction: float) -> tuple[float, float]:
    depth = step["size"][2]
    center = step["position"][2] + direction * 0.01
    half = (depth + 0.04) / 2.0
    return center - half, center + half


def closed_stair_profile(steps: list[dict], direction: float) -> list[tuple[float, float]]:
    """Side board from the hall floor up past every dressed tread end.

    The top follows the nosing line, then stays level across the last tread.
    A line drawn only to the back of the run lags below the upper nosings
    and leaves the flank reading as stacked treads.
    """
    first, last = steps[0], steps[-1]
    first_lo, first_hi = dressed_tread_span(first, direction)
    last_lo, last_hi = dressed_tread_span(last, direction)
    if direction > 0:
        z_front = first_lo - 0.02
        z_nose = last_lo
        z_back = last_hi + 0.02
    else:
        z_front = first_hi + 0.02
        z_nose = last_hi
        z_back = last_lo - 0.02
    lip = 0.03
    y_front = dressed_tread_top(first) + lip
    y_back = dressed_tread_top(last) + lip
    floor_y = 0.0
    return [
        (z_front, floor_y),
        (z_back, floor_y),
        (z_back, y_back),
        (z_nose, y_back),
        (z_front, y_front),
    ]


def add_closed_stairs(scene: Scene, modules: list[dict], wood: int, stone: int, slug: str = "") -> None:
    extras = {"part": "stair_trim", "dressed_trim": True}
    for index, steps in enumerate(stair_runs(modules)):
        first, last = steps[0], steps[-1]
        x = first["position"][0]
        width = first["size"][0]
        depth = first["size"][2]
        direction = 1.0 if last["position"][2] > first["position"][2] else -1.0
        floor_y = first["position"][1] - first["size"][1] / 2.0
        prev_top = floor_y
        for step_i, step in enumerate(steps):
            top = step["position"][1] + step["size"][1] / 2.0
            z = step["position"][2]
            # Closed riser fills the vertical face; the tread oversails it.
            riser_h = max(0.08, top - prev_top)
            z_face = z - direction * (depth / 2.0 - 0.015)
            add_box(
                scene,
                f"stair_riser_{index}_{step_i}",
                (width - 0.06, riser_h, 0.04),
                (x, prev_top + riser_h / 2.0, z_face),
                0,
                wood,
                extras,
            )
            add_box(
                scene,
                f"stair_tread_{index}_{step_i}",
                (width - 0.02, 0.045, depth + 0.04),
                (x, top + 0.012, z + direction * 0.01),
                0,
                wood,
                extras,
            )
            prev_top = top
        z0 = first["position"][2] - direction * depth / 2.0
        z1 = last["position"][2] + direction * depth / 2.0
        y0 = floor_y
        y1 = last["position"][1] + last["size"][1] / 2.0
        run = abs(z1 - z0)
        rise = y1 - y0
        slope = math.degrees(math.atan2(rise, run))
        length = math.hypot(run, rise)
        pitch = -slope if direction > 0 else slope
        if slug == "baker_street_221b":
            # Closed cheeks cover the tread ends. A low stringer leaves the side reading as stacked treads.
            profile = closed_stair_profile(steps, direction)
            tread_half = (width - 0.02) / 2.0
            cheek_t = 0.11
            add_stair_cheek(
                scene,
                f"stair_stringer_{index}_l",
                x - tread_half - cheek_t,
                x - tread_half + 0.012,
                profile,
                wood,
                extras,
            )
            add_stair_cheek(
                scene,
                f"stair_stringer_{index}_r",
                x + tread_half - 0.012,
                x + tread_half + cheek_t,
                profile,
                wood,
                extras,
            )
        else:
            # Outer cheeks sit outside the treads and cover every step end.
            cheek_h = 0.78
            cheek_t = 0.12
            for side, dx in (("l", -width / 2.0 - cheek_t / 2.0), ("r", width / 2.0 + cheek_t / 2.0)):
                add_box(
                    scene,
                    f"stair_stringer_{index}_{side}",
                    (cheek_t, cheek_h, length + 0.08),
                    (x + dx, (y0 + y1) / 2.0 - 0.02, (z0 + z1) / 2.0),
                    0,
                    wood,
                    extras,
                    pitch=pitch,
                )
                # Lower skirt closes the triangle under the stair so the side is a board, not a sawtooth.
                add_box(
                    scene,
                    f"stair_skirt_{index}_{side}",
                    (cheek_t * 0.85, 0.22, length + 0.02),
                    (x + dx, (y0 + y1) / 2.0 - 0.28, (z0 + z1) / 2.0),
                    0,
                    wood,
                    extras,
                    pitch=pitch,
                )
        add_box(
            scene,
            f"stair_soffit_{index}",
            (width - 0.02, 0.05, length - 0.02),
            (x, (y0 + y1) / 2.0 - 0.20, (z0 + z1) / 2.0),
            0,
            wood,
            extras,
            pitch=pitch,
        )
        rail_x = x - width / 2.0 - 0.16
        for post_i, step in enumerate(steps):
            if post_i % 2:
                continue
            top = step["position"][1] + step["size"][1] / 2.0
            add_cylinder(
                scene,
                f"stair_baluster_{index}_{post_i}",
                0.018,
                0.86,
                (rail_x, top + 0.43, step["position"][2]),
                wood,
                extras,
            )
        add_box(
            scene,
            f"stair_handrail_{index}",
            (0.055, 0.04, length),
            (rail_x, (y0 + y1) / 2.0 + 0.90, (z0 + z1) / 2.0),
            0,
            wood,
            extras,
            pitch=pitch,
        )
        add_box(scene, f"stair_newel_bottom_{index}", (0.08, 1.02, 0.08), (rail_x, floor_y + 0.51, z0), 0, wood, extras)
        add_box(scene, f"stair_newel_top_{index}", (0.08, 1.02, 0.08), (rail_x, y1 + 0.51, z1), 0, wood, extras)
    porch = [m for m in modules if m["id"] in ("step_1", "step_2")]
    porch.sort(key=lambda m: m["position"][1])
    prev = 0.0
    for step in porch:
        top = step["position"][1] + step["size"][1] / 2
        z = step["position"][2] + step["size"][2] / 2
        add_box(
            scene,
            f"{step['id']}_riser",
            (step["size"][0], max(0.04, top - prev), 0.04),
            (step["position"][0], prev + (top - prev) / 2, z),
            0,
            stone,
            extras,
        )
        prev = top


def hearth_center_z(wall_front_z: float, width: float) -> float:
    scale = width / FIREPLACE_NATIVE[0]
    half_depth = FIREPLACE_NATIVE[2] * scale / 2.0
    return wall_front_z + half_depth + 0.04


def log_axis(yaw_deg: float, pitch_deg: float) -> tuple[float, float, float]:
    yaw = math.radians(yaw_deg or 0)
    pitch = math.radians(pitch_deg or 0)
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    # Unit +Y after the same pitch-then-yaw used by transform().
    return (sp * sy, cp, sp * cy)


def add_fire_log(scene: Scene, name: str, radius: float, length: float, position, bark: int, wood: int, extras, yaw: float, pitch: float) -> None:
    add_cylinder(scene, name, radius, length, position, bark, extras, yaw=yaw, pitch=pitch)
    axis = log_axis(yaw, pitch)
    for sign, suffix in ((-1.0, "a"), (1.0, "b")):
        end = (
            position[0] + sign * axis[0] * length * 0.5,
            position[1] + sign * axis[1] * length * 0.5,
            position[2] + sign * axis[2] * length * 0.5,
        )
        add_cylinder(scene, f"{name}_end_{suffix}", radius * 0.92, 0.014, end, wood, extras, yaw=yaw, pitch=pitch)


def add_hearth_flames(scene: Scene, mats: dict, name: str, center, floor_y: float, width: float, yaw: float = 0.0) -> None:
    extras = {"part": "fireplace", "dressed_trim": True, "flame": True}
    cx, cz = center
    scale = width / FIREPLACE_NATIVE[0]
    opening = FIREPLACE_OPENING
    y0 = floor_y + opening["y0"] * scale
    back = cz + opening["back_z"] * scale
    front = cz + opening["front_z"] * scale
    mid_z = (back + front) / 2.0
    flames = (
        (0.00, -0.02, -0.01, 0.078, 0.34, 8, -6, "flame_inner", 1.6, 4, 0.2),
        (-0.055, -0.012, 0.012, 0.062, 0.30, -14, 10, "flame_mid", 2.0, 5, 1.1),
        (0.062, -0.014, -0.016, 0.058, 0.28, 16, -9, "flame_outer", 1.7, 4, 2.0),
        (-0.018, -0.008, -0.028, 0.050, 0.32, -6, 12, "flame_inner", 2.2, 5, 0.7),
        (0.028, -0.010, 0.024, 0.048, 0.27, 10, -11, "flame_mid", 1.9, 4, 1.6),
        (-0.10, -0.006, 0.004, 0.042, 0.22, -18, 8, "flame_outer", 2.1, 5, 2.4),
        (0.108, -0.006, -0.008, 0.040, 0.21, 18, -10, "flame_outer", 1.8, 4, -0.9),
        (-0.034, -0.004, 0.030, 0.036, 0.24, -8, 14, "flame_mid", 2.4, 5, -1.4),
        (0.046, -0.004, -0.032, 0.034, 0.23, 12, -13, "flame_inner", 2.0, 4, 1.9),
    )
    yaw_r = math.radians(yaw or 0)
    cy, sy = math.cos(yaw_r), math.sin(yaw_r)
    size = width / 1.42
    for i, (dx, lift, dz, radius, height, flame_yaw, pitch, mat_name, twist, lobes, seed) in enumerate(flames):
        arrays = flame_volume_arrays(radius * size, height * size, 18, twist, lobes, seed)
        px = cx + dx * cy + dz * sy
        pz = mid_z - dx * sy + dz * cy
        positions, normals = transform(arrays[0], arrays[1], (px, y0 + 0.07 + lift, pz), yaw + flame_yaw, pitch)
        scene.add_mesh(f"{name}_flame_{i}", positions, normals, arrays[2], arrays[3], mats[mat_name], extras)


def add_fireplace(scene: Scene, mats: dict, name: str, center, floor_y: float, width: float, yaw: float = 0.0, flames: bool = False) -> None:
    extras = {"part": "fireplace", "dressed_trim": True}
    cx, cz = center
    scale = width / FIREPLACE_NATIVE[0]
    append_gltf(scene, QUATERNIUS / "fireplace", name, (cx, floor_y, cz), yaw, (scale, scale, scale))
    metal, coal, ember, soot = mats["metal"], mats["coal"], mats["ember"], mats["soot"]
    brick, ash, log, log_end = mats["firebrick"], mats["ash"], mats["log"], mats["log_end"]
    opening = FIREPLACE_OPENING
    y0 = floor_y + opening["y0"] * scale
    y1 = floor_y + opening["y1"] * scale
    half_w = opening["half_w"] * scale
    back = cz + opening["back_z"] * scale
    front = cz + opening["front_z"] * scale
    mid_z = (back + front) / 2.0
    depth = max(0.12, front - back)
    # Brick firebox so the cavity reads as a hearth instead of a black hole.
    add_box(scene, f"{name}_back", (half_w * 1.85, y1 - y0 - 0.04, 0.03), (cx, (y0 + y1) / 2.0, back + 0.03), yaw, brick, extras)
    add_box(scene, f"{name}_side_l", (0.03, y1 - y0 - 0.04, depth * 0.85), (cx - half_w * 0.92, (y0 + y1) / 2.0, mid_z), yaw, brick, extras)
    add_box(scene, f"{name}_side_r", (0.03, y1 - y0 - 0.04, depth * 0.85), (cx + half_w * 0.92, (y0 + y1) / 2.0, mid_z), yaw, brick, extras)
    add_box(scene, f"{name}_floor", (half_w * 1.85, 0.025, depth * 0.85), (cx, y0 + 0.02, mid_z), yaw, brick, extras)
    add_box(scene, f"{name}_lintel_soot", (half_w * 1.70, 0.05, 0.02), (cx, y1 - 0.05, back + 0.05), yaw, soot, extras)
    bed_y = y0 + 0.055
    add_box(scene, f"{name}_ash", (half_w * 1.45, 0.02, depth * 0.55), (cx, bed_y, mid_z), yaw, ash, extras)
    add_box(scene, f"{name}_coals", (half_w * 1.35, 0.04, depth * 0.48), (cx, bed_y + 0.02, mid_z + 0.01), yaw, coal, extras)
    # Iron basket and andirons sit in front of the logs.
    add_box(scene, f"{name}_grate", (half_w * 1.42, 0.016, depth * 0.58), (cx, y0 + 0.045, mid_z + 0.02), yaw, metal, extras)
    for side, dx in (("l", -half_w * 0.62), ("r", half_w * 0.62)):
        add_box(scene, f"{name}_andiron_{side}", (0.028, 0.24, 0.028), (cx + dx, y0 + 0.15, front - 0.06), yaw, metal, extras)
        add_box(scene, f"{name}_finial_{side}", (0.046, 0.03, 0.046), (cx + dx, y0 + 0.28, front - 0.06), yaw, metal, extras)
    for i, dx in enumerate((-0.16, -0.055, 0.055, 0.16)):
        add_box(scene, f"{name}_bar_{i}", (0.014, 0.09, 0.014), (cx + dx * (width / 1.42), y0 + 0.085, front - 0.045), yaw, metal, extras)
    # Thick bark logs with pale cut ends, stacked so they fill the opening.
    size = width / 1.42
    log_r = 0.050 * size
    logs = (
        (0.00, log_r * 1.20, -depth * 0.08, 90, 90, half_w * 1.72, 1.05),
        (-0.02 * size, log_r * 2.45, depth * 0.06, 78, 88, half_w * 1.55, 0.96),
        (0.03 * size, log_r * 3.55, -depth * 0.01, 100, 78, half_w * 1.32, 0.84),
    )
    for i, (dx, lift, dz, log_yaw, pitch, length, radius_scale) in enumerate(logs):
        add_fire_log(
            scene,
            f"{name}_log_{i}",
            log_r * radius_scale,
            length,
            (cx + dx, bed_y + 0.03 + lift, mid_z + dz),
            log,
            log_end,
            extras,
            log_yaw,
            pitch,
        )
    if flames:
        # Quaternius Bonfire Lit fire volume, scaled into the grate. Logs and bars stay in front.
        append_gltf(
            scene,
            QUATERNIUS_FIRE,
            f"{name}_fire",
            (cx, bed_y + 0.03, mid_z - 0.01),
            yaw,
            (2.55, 1.28, 2.15),
        )
        return
    # Small ember lumps sit under the logs, behind the grate, not as a front bar.
    chunks = (
        (-0.12, 0.010, -0.01, 0.055, 0.022, 0.040),
        (0.00, 0.008, 0.02, 0.048, 0.020, 0.036),
        (0.11, 0.012, -0.02, 0.050, 0.022, 0.038),
        (-0.04, 0.016, -0.05, 0.040, 0.018, 0.032),
        (0.06, 0.014, 0.04, 0.038, 0.018, 0.030),
        (-0.16, 0.006, 0.03, 0.034, 0.016, 0.028),
    )
    for i, (dx, dy, dz, sx, sy, sz) in enumerate(chunks):
        add_box(
            scene,
            f"{name}_ember_{i}",
            (sx * size, sy, sz * size),
            (cx + dx * size, bed_y + 0.028 + dy, mid_z + dz * size),
            yaw,
            ember,
            extras,
        )


def _clip_span(a0: float, a1: float, y0: float, y1: float, openings: list[tuple[float, float, float, float]]) -> list[tuple[float, float]]:
    pieces = [(a0, a1)]
    for oa0, oa1, oy0, oy1 in openings:
        if y1 <= oy0 or y0 >= oy1:
            continue
        nxt = []
        for p0, p1 in pieces:
            if p1 <= oa0 or p0 >= oa1:
                nxt.append((p0, p1))
                continue
            if p0 < oa0:
                nxt.append((p0, oa0))
            if p1 > oa1:
                nxt.append((oa1, p1))
        pieces = nxt
    return [(p0, p1) for p0, p1 in pieces if p1 - p0 > 0.05]


def _course_face(
    scene: Scene,
    name: str,
    along_z: bool,
    face: float,
    origin: float,
    length: float,
    y0: float,
    y1: float,
    block_l: float,
    block_h: float,
    depth: float,
    mats_cycle: tuple,
    openings: list[tuple[float, float, float, float]],
    extras: dict,
) -> None:
    row = 0
    y = y0 + block_h / 2.0
    while y + block_h / 2.0 <= y1 + 0.01:
        shift = 0.0 if row % 2 == 0 else block_l * 0.5
        cursor = -shift
        index = 0
        while cursor < length - 0.02:
            a0 = max(0.0, cursor)
            a1 = min(length, cursor + block_l)
            cursor += block_l
            for p0, p1 in _clip_span(a0, a1, y - block_h / 2.0, y + block_h / 2.0, openings):
                span = p1 - p0 - 0.028
                if span < 0.05:
                    continue
                along = origin - length / 2.0 + (p0 + p1) / 2.0
                mat = mats_cycle[(index + row) % len(mats_cycle)]
                if along_z:
                    add_box(scene, f"{name}_{row}_{index}", (depth, block_h - 0.024, span), (face, y, along), 0, mat, extras)
                else:
                    add_box(scene, f"{name}_{row}_{index}", (span, block_h - 0.024, depth), (along, y, face), 0, mat, extras)
                index += 1
        y += block_h
        row += 1


def add_gate_pier(scene: Scene, pier_id: str, x: float, z: float, mats: dict) -> None:
    extras = {"part": "masonry", "dressed_trim": True, "module_id": pier_id}
    stone, mortar = mats["stone_brick"], mats["mortar"]
    # Mortar core, then staggered stone courses. A single sandstone shaft reads as stacked tan boxes.
    add_box(scene, pier_id, (0.70, 3.96, 0.70), (x, 2.02, z), 0, mortar, extras)
    courses = []
    y = 0.0
    while y < 0.34:
        courses.append((y, 0.17, 0.94))
        y += 0.17
    while y < 3.74:
        courses.append((y, 0.22, 0.80))
        y += 0.22
    courses.append((3.74, 0.12, 0.86))
    courses.append((3.86, 0.16, 0.98))
    for course, (y0, height, width) in enumerate(courses):
        cy = y0 + height / 2.0
        half = width / 2.0
        proud = 0.07
        # Two stones on each face, joint shifted every other course, so the pier reads as bonded masonry.
        split = 0.0 if course % 2 == 0 else 0.10
        for face_i, (axis, sign) in enumerate((("x", 1), ("x", -1), ("z", 1), ("z", -1))):
            for piece, (p0, p1) in enumerate(((-half, split), (split, half))):
                span = p1 - p0 - 0.02
                if span < 0.08:
                    continue
                mid = (p0 + p1) / 2.0
                if axis == "x":
                    add_box(
                        scene,
                        f"{pier_id}_c{course}_{face_i}_{piece}",
                        (proud, height - 0.018, span),
                        (x + sign * (half - proud / 2.0), cy, z + mid),
                        0,
                        stone,
                        extras,
                    )
                else:
                    add_box(
                        scene,
                        f"{pier_id}_c{course}_{face_i}_{piece}",
                        (span, height - 0.018, proud),
                        (x + mid, cy, z + sign * (half - proud / 2.0)),
                        0,
                        stone,
                        extras,
                    )
        for qi, (qx, qz) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
            add_box(
                scene,
                f"{pier_id}_q{course}_{qi}",
                (0.18, height - 0.012, 0.18),
                (x + qx * (half - 0.08), cy, z + qz * (half - 0.08)),
                0,
                stone,
                extras,
            )


def add_yard_masonry(scene: Scene, modules: list[dict], mats: dict) -> None:
    extras = {"part": "masonry", "dressed_trim": True}
    ashlar, stone, brick, mortar = mats["ashlar"], mats["stone_brick"], mats["brick"], mats["mortar"]
    by_id = {m["id"]: m for m in modules}
    for pier_id in ("yard_gate_pier_l", "yard_gate_pier_r"):
        pier = by_id[pier_id]
        add_gate_pier(scene, pier_id, pier["position"][0], pier["position"][2], mats)
    lintel = by_id["yard_gate_lintel"]
    lx, ly, lz = lintel["position"]
    sx, sy, sz = lintel["size"]
    add_box(scene, "yard_gate_lintel_mass", (sx, sy, sz), (lx, ly, lz), 0, ashlar, extras)
    block_w = 0.48
    count = int(sx / block_w)
    start = lx - (count * block_w) / 2.0 + block_w / 2.0
    for i in range(count):
        add_box(scene, f"yard_gate_lintel_block_{i}", (block_w - 0.03, sy - 0.04, sz + 0.04), (start + i * block_w, ly, lz), 0, stone if i % 2 else ashlar, extras)
    add_box(scene, "yard_gate_cornice", (sx + 0.24, 0.12, sz + 0.16), (lx, ly + sy / 2.0 + 0.08, lz), 0, ashlar, extras)
    add_box(scene, "yard_gate_hood", (sx + 0.08, 0.06, sz + 0.08), (lx, ly - sy / 2.0 - 0.02, lz), 0, stone, extras)
    for wall_id in DADO_WALLS:
        wall = by_id[wall_id]
        sx, sy, sz = wall["size"]
        px, py, pz = wall["position"]
        base = py - sy / 2.0
        top = py + sy / 2.0
        along_z = sx < sz
        length = sz if along_z else sx
        thickness = sx if along_z else sz
        origin = pz if along_z else px
        dado_h = min(1.46, sy)
        upper_mat = (brick,) if wall_id in BRICK_UPPER_WALLS else (stone,)
        lower_mat = (stone,)
        for side, sign in (("a", 1), ("b", -1)):
            if along_z:
                face = px + sign * (thickness / 2.0 + 0.04)
            else:
                face = pz + sign * (thickness / 2.0 + 0.04)
            openings = []
            window = FACADE_WINDOWS.get(wall_id)
            # Windows sit on the street face, the +Z side of each facade.
            if window and not along_z and sign > 0:
                wx, wy, ww, wh = window
                openings.append((wx - ww / 2.0 - (origin - length / 2.0), wx + ww / 2.0 - (origin - length / 2.0), wy - wh / 2.0, wy + wh / 2.0))
            bed_h = sy - 0.04
            if along_z:
                add_box(scene, f"{wall_id}_bed_{side}", (0.028, bed_h, length - 0.02), (face - sign * 0.018, base + bed_h / 2.0, pz), 0, mortar, extras)
            else:
                add_box(scene, f"{wall_id}_bed_{side}", (length - 0.02, bed_h, 0.028), (px, base + bed_h / 2.0, face - sign * 0.018), 0, mortar, extras)
            _course_face(
                scene, f"{wall_id}_stone_{side}", along_z, face, origin, length,
                base + 0.02, base + dado_h, 0.48, 0.22, 0.07, lower_mat, openings, extras,
            )
            if sy > 1.55:
                rail_y = base + dado_h + 0.03
                if along_z:
                    add_box(scene, f"{wall_id}_rail_{side}", (0.09, 0.08, length - 0.02), (face + sign * 0.01, rail_y, pz), 0, stone, extras)
                else:
                    add_box(scene, f"{wall_id}_rail_{side}", (length - 0.02, 0.08, 0.09), (px, rail_y, face + sign * 0.01), 0, stone, extras)
                upper_bottom = base + dado_h + 0.07
                upper_top = top - 0.02
                if wall_id in BRICK_UPPER_WALLS:
                    _course_face(
                        scene, f"{wall_id}_brick_{side}", along_z, face, origin, length,
                        upper_bottom, upper_top, 0.36, 0.15, 0.055, upper_mat, openings, extras,
                    )
                else:
                    _course_face(
                        scene, f"{wall_id}_upper_{side}", along_z, face, origin, length,
                        upper_bottom, upper_top, 0.50, 0.24, 0.06, upper_mat, openings, extras,
                    )
        # Close the wall ends so the stone course does not stop short of the corner.
        end_origin = px if along_z else pz
        end_length = thickness
        for end, sign in (("e0", -1), ("e1", 1)):
            if along_z:
                face = pz + sign * (length / 2.0 + 0.03)
                end_along_z = False
            else:
                face = px + sign * (length / 2.0 + 0.03)
                end_along_z = True
            _course_face(
                scene, f"{wall_id}_endstone_{end}", end_along_z, face, end_origin, end_length,
                base + 0.02, base + dado_h, 0.22, 0.22, 0.06, lower_mat, [], extras,
            )
        add_box(scene, f"{wall_id}_coping", (sx + 0.06, 0.08, sz + 0.08), (px, top + 0.02, pz), 0, stone, extras)


_BOOK_MESHES: dict[int, list[int]] = {}


def book_meshes(scene: Scene) -> list[int]:
    key = id(scene)
    if key in _BOOK_MESHES:
        return _BOOK_MESHES[key]
    folder = MODELS / "book_encyclopedia_set_01"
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
            image_map.append(scene.textures[scene.image_index[data]]["source"])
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
    mesh_ids = []
    for mesh in gltf.get("meshes", []):
        copied = {"name": mesh.get("name", "book"), "primitives": []}
        for prim in mesh["primitives"]:
            attrs = {k: acc_map[idx] for k, idx in prim["attributes"].items()}
            item = {"attributes": attrs, "material": mat_map[prim["material"]] if "material" in prim else 0}
            if "indices" in prim:
                item["indices"] = acc_map[prim["indices"]]
            copied["primitives"].append(item)
        scene.meshes.append(copied)
        mesh_ids.append(len(scene.meshes) - 1)
    node_mesh = []
    for node in gltf["nodes"]:
        node_mesh.append(mesh_ids[node["mesh"]])
    _BOOK_MESHES[key] = node_mesh
    return node_mesh


def place_books(scene: Scene, item: dict) -> None:
    meshes = book_meshes(scene)
    yaw = math.radians(item.get("yaw", 0) or 0)
    lean = math.radians(item.get("lean", 0) or 0)
    scale = item.get("scale", 1.0)
    cy, sy = math.cos(yaw), math.sin(yaw)
    gap = item.get("gap", 0.006)
    origin = item["pos"]
    cursor = 0.0
    # Mesh origin sits on the spine edge, depth runs back along local -Z.
    depth = 0.163 * scale
    for n, index in enumerate(item["books"]):
        local_x = cursor
        px = origin[0] + local_x * cy + (depth / 2.0) * sy
        pz = origin[2] - local_x * sy + (depth / 2.0) * cy
        if item.get("flat"):
            # Lay the volume on its cover so the page block and boards read separately.
            node = {
                "name": f"{item['name']}_{n}",
                "mesh": meshes[index],
                "translation": [px, origin[1] + 0.02 * scale, pz],
                "rotation": [0.7071067811865476, 0.0, 0.0, 0.7071067811865476],
                "scale": [scale, scale, scale],
                "extras": {"dressed_prop": True, "source_model": "book_encyclopedia_set_01"},
            }
        else:
            half = yaw / 2
            lean_half = lean / 2
            node = {
                "name": f"{item['name']}_{n}",
                "mesh": meshes[index],
                "translation": [px, origin[1], pz],
                "rotation": [
                    math.sin(lean_half),
                    math.sin(half) * math.cos(lean_half),
                    0.0,
                    math.cos(half) * math.cos(lean_half),
                ],
                "scale": [scale * (0.92 + 0.04 * (n % 3)), scale * (0.88 + 0.05 * (index % 4)), scale],
                "extras": {"dressed_prop": True, "source_model": "book_encyclopedia_set_01"},
            }
        scene.nodes.append(node)
        cursor += 0.036 * scale + gap


OUTDOOR_FLOOR_IDS = ("street", "alley", "yard")
SKIP_FLOOR_IDS = ("threshold", "landing")
WALL_PLANE_TOL = 0.14
OPENING_PLANE_TOL = 0.55
MIN_SHELL = 0.04
DOOR_HEAD = 2.15
DOOR_GAP_MIN = 0.70
DOOR_GAP_MAX = 2.60


def _module_aabb(module: dict) -> tuple[float, float, float, float, float, float]:
    kind = module.get("kind", "box")
    px, py, pz = module["position"]
    if kind == "cylinder":
        radius = module.get("radius", module.get("size", [1, 1, 1])[0] / 2.0)
        height = module.get("height", module.get("size", [1, 1, 1])[1])
        return (px - radius, py - height / 2.0, pz - radius, px + radius, py + height / 2.0, pz + radius)
    sx, sy, sz = module["size"]
    yaw = math.radians(module.get("yaw", 0) or 0)
    cy, syaw = abs(math.cos(yaw)), abs(math.sin(yaw))
    hx = 0.5 * (sx * cy + sz * syaw)
    hz = 0.5 * (sx * syaw + sz * cy)
    return (px - hx, py - sy / 2.0, pz - hz, px + hx, py + sy / 2.0, pz + hz)


def _is_wall_module(module: dict) -> bool:
    if module.get("part") in ("floor", "ceiling", "door", "window", "light", "step"):
        return False
    if module.get("part") == "wall":
        return True
    module_id = str(module.get("id", ""))
    return module_id.startswith(("wall_", "facade_", "passage_", "copy_shop_", "yard_facade"))


def _wall_plane(module: dict) -> dict | None:
    if module.get("kind", "box") != "box":
        return None
    if abs(module.get("yaw", 0) or 0) > 1.0:
        return None
    sx, sy, sz = module["size"]
    px, py, pz = module["position"]
    if sx <= sz:
        return {
            "axis": "z",
            "plane": px,
            "thick": sx,
            "u0": pz - sz / 2.0,
            "u1": pz + sz / 2.0,
            "y0": py - sy / 2.0,
            "y1": py + sy / 2.0,
            "module": module,
        }
    return {
        "axis": "x",
        "plane": pz,
        "thick": sz,
        "u0": px - sx / 2.0,
        "u1": px + sx / 2.0,
        "y0": py - sy / 2.0,
        "y1": py + sy / 2.0,
        "module": module,
    }


def _rects_minus(rects: list[tuple[float, float, float, float]], cut: tuple[float, float, float, float]) -> list[tuple[float, float, float, float]]:
    cu0, cu1, cy0, cy1 = cut
    out = []
    for u0, u1, y0, y1 in rects:
        if cu1 <= u0 or cu0 >= u1 or cy1 <= y0 or cy0 >= y1:
            out.append((u0, u1, y0, y1))
            continue
        if cu0 > u0:
            out.append((u0, min(u1, cu0), y0, y1))
        if cu1 < u1:
            out.append((max(u0, cu1), u1, y0, y1))
        mid0, mid1 = max(u0, cu0), min(u1, cu1)
        if cy0 > y0:
            out.append((mid0, mid1, y0, min(y1, cy0)))
        if cy1 < y1:
            out.append((mid0, mid1, max(y0, cy1), y1))
    return [rect for rect in out if rect[1] - rect[0] >= MIN_SHELL and rect[3] - rect[2] >= MIN_SHELL]


def _opening_on_plane(module: dict, plane: dict) -> tuple[float, float, float, float] | None:
    x0, y0, z0, x1, y1, z1 = _module_aabb(module)
    if plane["axis"] == "z":
        if x1 < plane["plane"] - plane["thick"] / 2.0 - OPENING_PLANE_TOL or x0 > plane["plane"] + plane["thick"] / 2.0 + OPENING_PLANE_TOL:
            return None
        return (z0, z1, y0, y1)
    if z1 < plane["plane"] - plane["thick"] / 2.0 - OPENING_PLANE_TOL or z0 > plane["plane"] + plane["thick"] / 2.0 + OPENING_PLANE_TOL:
        return None
    return (x0, x1, y0, y1)


def _emit_wall_rect(scene: Scene, name: str, plane: dict, rect: tuple[float, float, float, float], material: int, extras: dict, tile: float) -> None:
    u0, u1, y0, y1 = rect
    size_u = u1 - u0
    size_y = y1 - y0
    center_u = (u0 + u1) / 2.0
    center_y = (y0 + y1) / 2.0
    thick = max(plane["thick"], 0.12)
    if plane["axis"] == "z":
        size = (thick, size_y, size_u)
        position = (plane["plane"], center_y, center_u)
    else:
        size = (size_u, size_y, thick)
        position = (center_u, center_y, plane["plane"])
    arrays = box_arrays(*size, tile=tile)
    positions, normals = transform(arrays[0], arrays[1], position, 0)
    scene.add_mesh(name, positions, normals, arrays[2], arrays[3], material, extras)


def _floor_is_outdoor(module: dict) -> bool:
    module_id = str(module.get("id", ""))
    return any(token in module_id for token in OUTDOOR_FLOOR_IDS)


def _floor_is_room(module: dict) -> bool:
    if module.get("part") != "floor" or _floor_is_outdoor(module):
        return False
    module_id = str(module.get("id", ""))
    if any(token in module_id for token in SKIP_FLOOR_IDS):
        return False
    sx, _sy, sz = module["size"]
    return sx * sz >= 4.0


def _opening_axis(module: dict) -> str:
    """Wall axis whose run matches the opening width."""
    sx, _sy, sz = module["size"]
    yaw = abs(module.get("yaw", 0) or 0) % 180.0
    thin_x = sx <= sz
    if 45.0 < yaw < 135.0:
        thin_x = not thin_x
    return "z" if thin_x else "x"


def _opening_span(module: dict) -> tuple[float, float, float, float, float]:
    """Return center x, center z, width, y0, y1. Width is the long horizontal side."""
    sx, sy, sz = module["size"]
    px, py, pz = module["position"]
    return px, pz, max(sx, sz), py - sy / 2.0, py + sy / 2.0


def _is_header(module: dict) -> bool:
    module_id = str(module.get("id", ""))
    if "lintel" in module_id or "header" in module_id:
        return True
    if module.get("part") != "door":
        return False
    _sx, sy, _sz = module["size"]
    y0 = module["position"][1] - sy / 2.0
    return sy < 0.40 or y0 > 2.0


def _room_ceiling_y(floor_box, floor_y: float, walls: list[dict], ceilings: list[dict]) -> tuple[float, bool]:
    for ceiling in ceilings:
        ceiling_box = _module_aabb(ceiling)
        if _overlaps_xz(floor_box, ceiling_box, 0.2) and ceiling_box[1] >= floor_y + 2.0:
            return ceiling_box[1], True
    tops = []
    for wall in walls:
        wall_box = _module_aabb(wall)
        if wall_box[1] < floor_y - 0.25 or wall_box[1] > floor_y + 0.55:
            continue
        if wall_box[4] - wall_box[1] < 2.0:
            continue
        if _overlaps_xz(floor_box, wall_box, 0.45):
            tops.append(wall_box[4])
    if not tops:
        return floor_y + 3.0, False
    tops.sort()
    median = tops[len(tops) // 2]
    kept = [top for top in tops if top <= median + 1.0]
    return max(kept), False


def _local_enclosure_top(plane: dict, modules: list[dict]) -> float:
    top = plane["y1"]
    for module in modules:
        if not (_is_wall_module(module) or module.get("part") == "mass"):
            continue
        box = _module_aabb(module)
        if plane["axis"] == "z":
            dist = 0.0 if box[0] - 4.0 <= plane["plane"] <= box[3] + 4.0 else min(abs(plane["plane"] - box[0]), abs(plane["plane"] - box[3]))
            overlap = min(plane["u1"], box[5]) - max(plane["u0"], box[2])
        else:
            dist = 0.0 if box[2] - 4.0 <= plane["plane"] <= box[5] + 4.0 else min(abs(plane["plane"] - box[2]), abs(plane["plane"] - box[5]))
            overlap = min(plane["u1"], box[3]) - max(plane["u0"], box[0])
        if dist > 4.0 or overlap < -1.0:
            continue
        top = max(top, box[4])
    return top


def _overlaps_xz(a: tuple[float, float, float, float, float, float], b: tuple[float, float, float, float, float, float], pad: float = 0.05) -> bool:
    return not (a[3] < b[0] - pad or a[0] > b[3] + pad or a[5] < b[2] - pad or a[2] > b[5] + pad)


def _group_wall_planes(walls: list[dict]) -> list[dict]:
    planes = []
    for wall in walls:
        plane = _wall_plane(wall)
        if plane is None:
            continue
        placed = False
        for group in planes:
            if group["axis"] != plane["axis"]:
                continue
            if abs(group["plane"] - plane["plane"]) > WALL_PLANE_TOL:
                continue
            gap = 0.0
            if plane["u1"] < group["u0"]:
                gap = group["u0"] - plane["u1"]
            elif plane["u0"] > group["u1"]:
                gap = plane["u0"] - group["u1"]
            if gap > 2.8:
                continue
            group["pieces"].append(plane)
            group["u0"] = min(group["u0"], plane["u0"])
            group["u1"] = max(group["u1"], plane["u1"])
            group["y0"] = min(group["y0"], plane["y0"])
            group["y1"] = max(group["y1"], plane["y1"])
            group["thick"] = max(group["thick"], plane["thick"])
            placed = True
            break
        if not placed:
            planes.append(
                {
                    "axis": plane["axis"],
                    "plane": plane["plane"],
                    "thick": plane["thick"],
                    "u0": plane["u0"],
                    "u1": plane["u1"],
                    "y0": plane["y0"],
                    "y1": plane["y1"],
                    "pieces": [plane],
                }
            )
    return planes


def _interior_regions(modules: list[dict]) -> list[dict]:
    floors = [m for m in modules if _floor_is_room(m)]
    ceilings = [m for m in modules if m.get("part") == "ceiling"]
    walls = [m for m in modules if _is_wall_module(m)]
    regions = []
    for floor in floors:
        box = _module_aabb(floor)
        floor_y = box[4]
        ceiling_y, has_ceiling = _room_ceiling_y(box, floor_y, walls, ceilings)
        regions.append(
            {
                "id": floor["id"],
                "box": box,
                "floor_y": floor_y,
                "ceiling_y": ceiling_y,
                "has_ceiling": has_ceiling,
            }
        )
    # A ring of walls can enclose a room that has no floor module of its own.
    known = {region["id"] for region in regions}
    wall_groups: dict[str, list[dict]] = {}
    for wall in walls:
        prefix = str(wall["id"]).split("_")[0]
        if prefix in ("copy",):
            prefix = "copy_shop"
        wall_groups.setdefault(prefix, []).append(wall)
    for prefix, group in wall_groups.items():
        if prefix != "copy_shop" or prefix in known or len(group) < 3:
            continue
        boxes = [_module_aabb(wall) for wall in group]
        region_box = (
            min(b[0] for b in boxes),
            min(b[1] for b in boxes),
            min(b[2] for b in boxes),
            max(b[3] for b in boxes),
            max(b[4] for b in boxes),
            max(b[5] for b in boxes),
        )
        regions.append(
            {
                "id": prefix,
                "box": region_box,
                "floor_y": region_box[1],
                "ceiling_y": region_box[4],
                "has_ceiling": False,
            }
        )
    return regions


def _region_for_plane(plane: dict, regions: list[dict]) -> dict | None:
    best = None
    best_overlap = 0.0
    for region in regions:
        box = region["box"]
        if plane["axis"] == "z":
            if abs(plane["plane"] - box[0]) > 0.7 and abs(plane["plane"] - box[3]) > 0.7 and not (box[0] - 0.4 <= plane["plane"] <= box[3] + 0.4):
                continue
            overlap = min(plane["u1"], box[5]) - max(plane["u0"], box[2])
        else:
            if abs(plane["plane"] - box[2]) > 0.7 and abs(plane["plane"] - box[5]) > 0.7 and not (box[2] - 0.4 <= plane["plane"] <= box[5] + 0.4):
                continue
            overlap = min(plane["u1"], box[3]) - max(plane["u0"], box[0])
        if overlap > best_overlap:
            best_overlap = overlap
            best = region
    return best if best_overlap > 0.3 else None


def _opening_cut_on_plane(module: dict, plane: dict, floor_y: float) -> tuple[float, float, float, float] | None:
    if _opening_axis(module) != plane["axis"]:
        return None
    px, pz, width, y0, y1 = _opening_span(module)
    if plane["axis"] == "z":
        if abs(px - plane["plane"]) > plane["thick"] / 2.0 + OPENING_PLANE_TOL:
            return None
        return (pz - width / 2.0, pz + width / 2.0, y0, y1)
    if abs(pz - plane["plane"]) > plane["thick"] / 2.0 + OPENING_PLANE_TOL:
        return None
    return (px - width / 2.0, px + width / 2.0, max(y0, floor_y - 0.05), y1)


def _door_cut_on_plane(module: dict, plane: dict, floor_y: float) -> tuple[float, float, float, float] | None:
    """Cut a doorway even when the leaf is parked open and its yaw no longer matches the wall."""
    if module.get("part") != "door" or _is_header(module):
        return None
    module_id = str(module.get("id", ""))
    if "jamb" in module_id or "lintel" in module_id:
        return None
    sx, sy, sz = module["size"]
    width = max(sx, sz)
    if width < DOOR_GAP_MIN or sy < 1.6:
        return None
    box = _module_aabb(module)
    y0 = module["position"][1] - sy / 2.0
    y1 = y0 + sy
    if y1 < floor_y + 0.4 or y0 > floor_y + 2.6:
        return None
    px, pz = module["position"][0], module["position"][2]
    reach = plane["thick"] / 2.0 + OPENING_PLANE_TOL
    if plane["axis"] == "x":
        if box[5] < plane["plane"] - reach or box[2] > plane["plane"] + reach:
            return None
        if box[3] - box[0] >= width * 0.6:
            u0, u1 = box[0], box[3]
        else:
            u0, u1 = px - width / 2.0, px + width / 2.0
    else:
        if box[3] < plane["plane"] - reach or box[0] > plane["plane"] + reach:
            return None
        if box[5] - box[2] >= width * 0.6:
            u0, u1 = box[2], box[5]
        else:
            u0, u1 = pz - width / 2.0, pz + width / 2.0
    return (u0, u1, max(y0, floor_y - 0.05), y1)


def _window_on_story(cut: tuple[float, float, float, float], floor_y: float) -> bool:
    """A window belongs to this storey only when its opening sits in the storey band."""
    return cut[3] >= floor_y + 0.4 and cut[2] <= floor_y + 2.55


def _covered_intervals(plane: dict, sample_y: float) -> list[tuple[float, float]]:
    spans = []
    for piece in plane["pieces"]:
        if piece["y0"] - 0.05 <= sample_y <= piece["y1"] + 0.05:
            spans.append((piece["u0"], piece["u1"]))
    spans.sort()
    merged = []
    for start, end in spans:
        if not merged or start > merged[-1][1] + 0.04:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)
    return [(start, end) for start, end in merged]


def _stair_gap_head(plane: dict, gap0: float, gap1: float, openings: list[dict], floor_y: float) -> float | None:
    """Stairs need the wall gap open above a door head, up to the lower room wall top."""
    top = None
    for module in openings:
        if module.get("part") != "step":
            continue
        box = _module_aabb(module)
        if plane["axis"] == "z":
            if box[3] < plane["plane"] - 0.7 or box[0] > plane["plane"] + 0.7:
                continue
            if min(box[5], gap1) - max(box[2], gap0) < 0.1:
                continue
        else:
            if box[5] < plane["plane"] - 0.7 or box[2] > plane["plane"] + 0.7:
                continue
            if min(box[3], gap1) - max(box[0], gap0) < 0.1:
                continue
        if box[4] < floor_y - 0.2 or box[1] > floor_y + 3.4:
            continue
        top = box[4] if top is None else max(top, box[4])
    if top is None:
        return None
    return top + 0.55


def _gap_cuts(plane: dict, openings: list[dict], floor_y: float, target_top: float) -> list[tuple[float, float, float, float]]:
    cuts = []
    headers = [module for module in openings if _is_header(module)]
    windows = [module for module in openings if module.get("part") == "window"]
    sample_y = min(floor_y + 1.0, target_top - 0.2)
    covered = _covered_intervals(plane, sample_y)
    # A bare edge has no wall pieces at door height. Its openings come from door modules.
    if not covered:
        return cuts
    cursor = plane["u0"]
    gaps = []
    for start, end in covered:
        if start - cursor >= DOOR_GAP_MIN:
            gaps.append((cursor, start))
        cursor = max(cursor, end)
    if plane["u1"] - cursor >= DOOR_GAP_MIN:
        gaps.append((cursor, plane["u1"]))
    for gap0, gap1 in gaps:
        if gap1 - gap0 > DOOR_GAP_MAX:
            continue
        window_hit = None
        for window in windows:
            cut = _opening_cut_on_plane(window, plane, floor_y)
            if cut is None:
                continue
            if cut[3] < floor_y + 0.4 or cut[2] > target_top - 0.05:
                continue
            if min(cut[1], gap1) - max(cut[0], gap0) > 0.2:
                window_hit = cut
                break
        if window_hit is not None and _window_on_story(window_hit, floor_y):
            cuts.append(window_hit)
            continue
        head = floor_y + DOOR_HEAD
        for header in headers:
            cut = _opening_cut_on_plane(header, plane, floor_y)
            if cut is None:
                continue
            if min(cut[1], gap1) - max(cut[0], gap0) > 0.15:
                head = min(head, cut[2])
        stair_head = _stair_gap_head(plane, gap0, gap1, openings, floor_y)
        if stair_head is not None:
            head = max(head, stair_head)
        cuts.append((gap0, gap1, floor_y - 0.02, min(head, target_top)))
    return cuts


def _fill_plane(scene: Scene, plane: dict, floor_y: float, target_top: float, openings: list[dict], mats: dict, extras: dict, fill_index: int, prefix: str) -> int:
    if target_top <= floor_y + MIN_SHELL:
        return fill_index
    base = min(floor_y, plane["y0"])
    missing = [(plane["u0"], plane["u1"], base, target_top)]
    for piece in plane["pieces"]:
        missing = _rects_minus(missing, (piece["u0"], piece["u1"], piece["y0"], piece["y1"]))
    # Headers stay as trim. The shell itself carries the wall above the opening,
    # because a lintel is often thinner than the wall and leaves a dark slot.
    for opening in openings:
        if opening.get("part") == "window" or (opening.get("part") == "door" and not _is_header(opening)):
            cut = _opening_cut_on_plane(opening, plane, floor_y)
            if cut is None or cut[3] < floor_y + 0.2 or cut[2] > target_top:
                continue
            missing = _rects_minus(missing, cut)
    for cut in _gap_cuts(plane, openings, floor_y, target_top):
        missing = _rects_minus(missing, cut)
    # A bare edge has no wall pieces, so the doorway comes from the door leaf itself.
    if not _covered_intervals(plane, min(floor_y + 1.0, target_top - 0.2)):
        for opening in openings:
            cut = _door_cut_on_plane(opening, plane, floor_y)
            if cut is None or cut[3] < floor_y + 0.2 or cut[2] > target_top:
                continue
            missing = _rects_minus(missing, cut)
    sample = plane["pieces"][0]["module"]
    key = material_key(sample)
    tile = 0.7 if key == "plaster" else 1.05 if key == "ashlar" else 1.6
    for rect in missing:
        fill_index += 1
        _emit_wall_rect(scene, f"{prefix}_{fill_index}", plane, rect, mats[key], extras, tile)
    return fill_index


def _add_opening_returns(scene: Scene, opening_id: str, plane: dict, cut: tuple[float, float, float, float], material: int) -> None:
    u0, u1, y0, y1 = cut
    depth = max(plane["thick"], 0.16) + 0.02
    jamb = 0.06
    oy = (y0 + y1) / 2.0
    height = max(MIN_SHELL, y1 - y0)
    width = u1 - u0
    center_u = (u0 + u1) / 2.0
    if plane["axis"] == "z":
        returns = (
            (f"{opening_id}_return_l", (depth, height, jamb), (plane["plane"], oy, u0 - jamb / 2.0)),
            (f"{opening_id}_return_r", (depth, height, jamb), (plane["plane"], oy, u1 + jamb / 2.0)),
            (f"{opening_id}_return_head", (depth, jamb, width + jamb * 2.0), (plane["plane"], y1 + jamb / 2.0, center_u)),
        )
        if y0 > 0.2:
            returns += ((f"{opening_id}_return_sill", (depth, jamb, width + jamb * 2.0), (plane["plane"], y0 - jamb / 2.0, center_u)),)
    else:
        returns = (
            (f"{opening_id}_return_l", (jamb, height, depth), (u0 - jamb / 2.0, oy, plane["plane"])),
            (f"{opening_id}_return_r", (jamb, height, depth), (u1 + jamb / 2.0, oy, plane["plane"])),
            (f"{opening_id}_return_head", (width + jamb * 2.0, jamb, depth), (center_u, y1 + jamb / 2.0, plane["plane"])),
        )
        if y0 > 0.2:
            returns += ((f"{opening_id}_return_sill", (width + jamb * 2.0, jamb, depth), (center_u, y0 - jamb / 2.0, plane["plane"])),)
    extras = {"part": "opening_return", "dressed_trim": True, "shell": True, "module_id": opening_id}
    for name, size, position in returns:
        add_box(scene, name, size, position, 0, material, extras)


def _wall_region_overlap(region: dict, wall_box: tuple[float, float, float, float, float, float]) -> float:
    box = region["box"]
    if wall_box[3] < box[0] - 0.6 or wall_box[0] > box[3] + 0.6:
        return 0.0
    if wall_box[5] < box[2] - 0.6 or wall_box[2] > box[5] + 0.6:
        return 0.0
    thin_x = (wall_box[3] - wall_box[0]) <= (wall_box[5] - wall_box[2])
    if thin_x:
        overlap = min(box[5], wall_box[5]) - max(box[2], wall_box[2])
        wall_len = max(wall_box[5] - wall_box[2], 0.01)
    else:
        overlap = min(box[3], wall_box[3]) - max(box[0], wall_box[0])
        wall_len = max(wall_box[3] - wall_box[0], 0.01)
    return max(overlap, 0.0) / wall_len


def _edge_opens_to_floor(edge: dict, region: dict, floors: list[dict]) -> bool:
    for floor in floors:
        if floor.get("id") == region["id"]:
            continue
        box = _module_aabb(floor)
        if abs(box[4] - region["floor_y"]) > 0.55:
            continue
        if edge["axis"] == "z":
            if box[3] < edge["plane"] - 0.7 or box[0] > edge["plane"] + 0.7:
                continue
            if min(box[5], edge["u1"]) - max(box[2], edge["u0"]) > 0.4:
                return True
        else:
            if box[5] < edge["plane"] - 0.7 or box[2] > edge["plane"] + 0.7:
                continue
            if min(box[3], edge["u1"]) - max(box[0], edge["u0"]) > 0.4:
                return True
    return False


def _floor_is_connector(module: dict) -> bool:
    """A short walkable deck between rooms, such as a stair landing."""
    if module.get("part") != "floor" or _floor_is_outdoor(module) or _floor_is_room(module):
        return False
    if "threshold" in str(module.get("id", "")):
        return False
    sx, _sy, sz = module["size"]
    return sx * sz >= 1.2


def _near_box(box, other, reach: float) -> bool:
    dx = max(0.0, max(box[0] - other[3], other[0] - box[3]))
    dz = max(0.0, max(box[2] - other[5], other[2] - box[5]))
    return dx <= reach and dz <= reach


def _connector_regions(modules: list[dict], regions: list[dict]) -> list[dict]:
    connectors = []
    for floor in modules:
        if not _floor_is_connector(floor):
            continue
        box = _module_aabb(floor)
        floor_y = box[4]
        ceiling_y = floor_y + 3.0
        for region in regions:
            if region["ceiling_y"] <= floor_y + 1.6:
                continue
            if _near_box(box, region["box"], 1.6):
                ceiling_y = max(ceiling_y, region["ceiling_y"])
        connectors.append(
            {
                "id": floor["id"],
                "box": box,
                "floor_y": floor_y,
                "ceiling_y": ceiling_y,
                "has_ceiling": False,
            }
        )
    return connectors


def _raised_wall_top(region: dict, plane: dict, connectors: list[dict], regions: list[dict]) -> float:
    """Carry a lower wall up to a neighboring upper ceiling so the join does not show the outside."""
    top = region["ceiling_y"]
    probe = (
        plane["plane"] - 0.2 if plane["axis"] == "z" else plane["u0"],
        region["floor_y"],
        plane["u0"] if plane["axis"] == "z" else plane["plane"] - 0.2,
        plane["plane"] + 0.2 if plane["axis"] == "z" else plane["u1"],
        region["ceiling_y"],
        plane["u1"] if plane["axis"] == "z" else plane["plane"] + 0.2,
    )
    for other in connectors + regions:
        if other["ceiling_y"] <= top + 0.05:
            continue
        if other.get("floor_y", 0.0) + 0.2 < region["floor_y"]:
            continue
        if _near_box(probe, other["box"], 1.2):
            top = other["ceiling_y"]
    return top


def _edge_outside_spans(edge: dict, region: dict, floors: list[dict]) -> list[tuple[float, float]]:
    """Keep only the parts of an edge that a same-height floor does not already cover."""
    cuts = []
    for floor in floors:
        if floor.get("id") == region["id"]:
            continue
        box = _module_aabb(floor)
        if abs(box[4] - region["floor_y"]) > 0.55:
            continue
        if edge["axis"] == "z":
            if box[3] < edge["plane"] - 0.35 or box[0] > edge["plane"] + 0.35:
                continue
            cuts.append((max(edge["u0"], box[2]), min(edge["u1"], box[5])))
        else:
            if box[5] < edge["plane"] - 0.35 or box[2] > edge["plane"] + 0.35:
                continue
            cuts.append((max(edge["u0"], box[0]), min(edge["u1"], box[3])))
    spans = [(edge["u0"], edge["u1"])]
    for cut0, cut1 in cuts:
        if cut1 - cut0 < 0.05:
            continue
        next_spans = []
        for start, end in spans:
            if cut1 <= start or cut0 >= end:
                next_spans.append((start, end))
                continue
            if cut0 > start:
                next_spans.append((start, cut0))
            if cut1 < end:
                next_spans.append((cut1, end))
        spans = next_spans
    return [(start, end) for start, end in spans if end - start >= 0.2]


def _close_connectors(scene: Scene, modules: list[dict], connectors: list[dict], regions: list[dict], mats: dict, extras: dict, ceiling_extras: dict) -> None:
    floors = [module for module in modules if module.get("part") == "floor"]
    ceilings = [module for module in modules if module.get("part") == "ceiling"]
    fill_index = 0
    for connector in connectors:
        box = connector["box"]
        covered = False
        for ceiling in ceilings:
            ceiling_box = _module_aabb(ceiling)
            if ceiling_box[1] < connector["floor_y"] + 1.6:
                continue
            overlap_x = min(box[3], ceiling_box[3]) - max(box[0], ceiling_box[0])
            overlap_z = min(box[5], ceiling_box[5]) - max(box[2], ceiling_box[2])
            area = max(0.01, (box[3] - box[0]) * (box[5] - box[2]))
            if overlap_x > 0 and overlap_z > 0 and (overlap_x * overlap_z) / area > 0.85:
                covered = True
                break
        if not covered:
            ceil_box = list(box)
            for region in regions:
                if region["floor_y"] >= connector["floor_y"] - 0.55:
                    continue
                if _near_box(box, region["box"], 1.2):
                    ceil_box[0] = min(ceil_box[0], region["box"][0])
                    ceil_box[2] = min(ceil_box[2], box[2])
                    ceil_box[3] = max(ceil_box[3], region["box"][3])
                    ceil_box[5] = max(ceil_box[5], min(box[5], region["box"][5] + 0.2))
            size = (max(0.4, ceil_box[3] - ceil_box[0] + 0.2), 0.10, max(0.4, ceil_box[5] - ceil_box[2] + 0.2))
            position = ((ceil_box[0] + ceil_box[3]) / 2.0, connector["ceiling_y"] + 0.05, (ceil_box[2] + ceil_box[5]) / 2.0)
            arrays = box_arrays(*size, tile=1.2)
            positions, normals = transform(arrays[0], arrays[1], position, 0)
            scene.add_mesh(f"ceiling_{connector['id']}", positions, normals, arrays[2], arrays[3], mats["plaster"], ceiling_extras)
        edges = (
            {"axis": "z", "plane": box[0], "u0": box[2], "u1": box[5], "thick": 0.16},
            {"axis": "z", "plane": box[3], "u0": box[2], "u1": box[5], "thick": 0.16},
            {"axis": "x", "plane": box[2], "u0": box[0], "u1": box[3], "thick": 0.16},
            {"axis": "x", "plane": box[5], "u0": box[0], "u1": box[3], "thick": 0.16},
        )
        for edge in edges:
            for start, end in _edge_outside_spans(edge, connector, floors):
                # Leave the low side open where a stair arrives from the room below.
                opens_below = False
                lower = None
                for region in regions:
                    if region["floor_y"] >= connector["floor_y"] - 0.55:
                        continue
                    if _near_box(
                        (
                            edge["plane"] - 0.2 if edge["axis"] == "z" else start,
                            region["floor_y"],
                            start if edge["axis"] == "z" else edge["plane"] - 0.2,
                            edge["plane"] + 0.2 if edge["axis"] == "z" else end,
                            connector["floor_y"],
                            end if edge["axis"] == "z" else edge["plane"] + 0.2,
                        ),
                        region["box"],
                        0.8,
                    ):
                        opens_below = True
                        lower = region
                        break
                faces_lower = False
                if lower is not None:
                    center_u = (box[2] + box[5]) / 2.0 if edge["axis"] == "x" else (box[0] + box[3]) / 2.0
                    lower_u = (lower["box"][2] + lower["box"][5]) / 2.0 if edge["axis"] == "x" else (lower["box"][0] + lower["box"][3]) / 2.0
                    faces_lower = (lower_u - edge["plane"]) * (edge["plane"] - center_u) > 0
                if opens_below and faces_lower and lower is not None:
                    # Close the whole stairwell mouth, not only the landing width.
                    if edge["axis"] == "x":
                        start = min(start, lower["box"][0])
                        end = max(end, lower["box"][3])
                    else:
                        start = min(start, lower["box"][2])
                        end = max(end, lower["box"][5])
                wall_bottom = connector["floor_y"] if opens_below and faces_lower else min(
                    (region["floor_y"] for region in regions if region["floor_y"] < connector["floor_y"] - 0.55),
                    default=connector["floor_y"],
                )
                if not opens_below:
                    wall_bottom = connector["floor_y"]
                plane_at = edge["plane"]
                if lower is not None and not faces_lower:
                    # Side walls follow the room below, so the stairwell mouth stays closed.
                    if edge["axis"] == "z":
                        plane_at = lower["box"][0] if edge["plane"] < (box[0] + box[3]) / 2.0 else lower["box"][3]
                    else:
                        plane_at = lower["box"][2] if edge["plane"] < (box[2] + box[5]) / 2.0 else lower["box"][5]
                plane = {
                    "axis": edge["axis"],
                    "plane": plane_at,
                    "thick": 0.16,
                    "u0": start,
                    "u1": end,
                    "y0": wall_bottom,
                    "y1": wall_bottom,
                    "pieces": [
                        {
                            "u0": start,
                            "u1": start,
                            "y0": wall_bottom,
                            "y1": wall_bottom,
                            "module": {"id": connector["id"], "color": "plaster", "part": "wall"},
                        }
                    ],
                }
                fill_index = _fill_plane(
                    scene,
                    plane,
                    wall_bottom,
                    connector["ceiling_y"],
                    [],
                    mats,
                    extras,
                    fill_index,
                    "shell_connector",
                )


def close_visible_shell(scene: Scene, layout: dict, mats: dict) -> None:
    """Close each finished room as a visible interior without changing layout collision."""
    modules = layout["modules"]
    walls = [module for module in modules if _is_wall_module(module)]
    openings = [module for module in modules if module.get("part") in ("door", "window", "step") or _is_header(module)]
    regions = _interior_regions(modules)
    connectors = _connector_regions(modules, regions)
    extras = {"part": "wall", "dressed_trim": True, "shell": True}
    ceiling_extras = {"part": "ceiling", "dressed_trim": True, "shell": True}

    for region in regions:
        if region["has_ceiling"]:
            continue
        box = region["box"]
        ceiling_y = region["ceiling_y"]
        size = (max(0.4, box[3] - box[0]), 0.10, max(0.4, box[5] - box[2]))
        position = ((box[0] + box[3]) / 2.0, ceiling_y + 0.05, (box[2] + box[5]) / 2.0)
        material = mats["wood"] if "upstairs" in region["id"] or region["id"].endswith("hall") else mats["plaster"]
        arrays = box_arrays(*size, tile=1.2)
        positions, normals = transform(arrays[0], arrays[1], position, 0)
        scene.add_mesh(f"ceiling_{region['id']}", positions, normals, arrays[2], arrays[3], material, ceiling_extras)

    fill_index = 0
    planes = []
    for region in regions:
        band_walls = []
        for wall in walls:
            wall_box = _module_aabb(wall)
            if wall_box[4] < region["floor_y"] + 0.35 or wall_box[1] > region["ceiling_y"] - 0.05:
                continue
            if wall_box[4] < region["floor_y"] - 0.05 or wall_box[1] > region["floor_y"] + 2.6:
                continue
            if _wall_region_overlap(region, wall_box) < 0.35:
                continue
            band_walls.append(wall)
        for plane in _group_wall_planes(band_walls):
            planes.append(plane)
            piece_top = max(piece["y1"] for piece in plane["pieces"])
            fill_index = _fill_plane(
                scene,
                plane,
                region["floor_y"],
                max(_raised_wall_top(region, plane, connectors, regions), piece_top),
                openings,
                mats,
                extras,
                fill_index,
                "shell_wall",
            )

    outdoor_walls = []
    claimed = set()
    for region in regions:
        for wall in walls:
            wall_box = _module_aabb(wall)
            if wall_box[4] < region["floor_y"] + 0.35 or wall_box[1] > region["ceiling_y"] + 0.3:
                continue
            if _wall_region_overlap(region, wall_box) >= 0.35:
                claimed.add(id(wall))
    for wall in walls:
        if id(wall) not in claimed:
            outdoor_walls.append(wall)
    for plane in _group_wall_planes(outdoor_walls):
        planes.append(plane)
        target_top = max(plane["y1"], _local_enclosure_top(plane, modules), 4.6)
        fill_index = _fill_plane(scene, plane, plane["y0"], target_top, openings, mats, extras, fill_index, "shell_wall")

    floors = [module for module in modules if module.get("part") == "floor"]
    # Close any interior floor edge that has no wall, leaving passages and door gaps open.
    for region in regions:
        box = region["box"]
        edges = (
            {"axis": "z", "plane": box[0], "u0": box[2], "u1": box[5], "thick": 0.16, "y0": region["floor_y"], "y1": region["ceiling_y"], "pieces": []},
            {"axis": "z", "plane": box[3], "u0": box[2], "u1": box[5], "thick": 0.16, "y0": region["floor_y"], "y1": region["ceiling_y"], "pieces": []},
            {"axis": "x", "plane": box[2], "u0": box[0], "u1": box[3], "thick": 0.16, "y0": region["floor_y"], "y1": region["ceiling_y"], "pieces": []},
            {"axis": "x", "plane": box[5], "u0": box[0], "u1": box[3], "thick": 0.16, "y0": region["floor_y"], "y1": region["ceiling_y"], "pieces": []},
        )
        for edge in edges:
            covered = False
            for plane in planes:
                if plane["axis"] != edge["axis"]:
                    continue
                if abs(plane["plane"] - edge["plane"]) > 0.75:
                    continue
                if min(plane["u1"], edge["u1"]) - max(plane["u0"], edge["u0"]) > 0.4:
                    covered = True
                    break
            if covered or _edge_opens_to_floor(edge, region, floors):
                continue
            edge["pieces"] = [{"u0": edge["u0"], "u1": edge["u0"], "y0": region["floor_y"], "y1": region["floor_y"], "module": {"id": region["id"], "color": "plaster", "part": "wall"}}]
            planes.append(edge)
            fill_index = _fill_plane(
                scene,
                edge,
                region["floor_y"],
                region["ceiling_y"],
                openings,
                mats,
                extras,
                fill_index,
                "shell_edge",
            )

    # Returns give each door and window the wall thickness instead of a paper edge.
    returned = set()
    for opening in openings:
        if _is_header(opening) or str(opening.get("id", "")).startswith("door_jamb"):
            continue
        if opening.get("part") not in ("door", "window"):
            continue
        # Door leaves are often parked beside the real gap. Gap returns cover that opening.
        if opening.get("part") == "door":
            continue
        nearest = None
        nearest_dist = 1e9
        floor_y = opening["position"][1] - opening["size"][1] / 2.0
        cut = None
        for plane in planes:
            candidate = _opening_cut_on_plane(opening, plane, floor_y)
            if candidate is None:
                continue
            px, pz, _width, _y0, _y1 = _opening_span(opening)
            dist = abs((px if plane["axis"] == "z" else pz) - plane["plane"])
            overlap = min(candidate[1], plane["u1"]) - max(candidate[0], plane["u0"])
            if overlap < 0.15 or dist >= nearest_dist:
                continue
            nearest_dist = dist
            nearest = plane
            cut = candidate
        if nearest is None or cut is None or opening["id"] in returned:
            continue
        returned.add(opening["id"])
        _add_opening_returns(scene, opening["id"], nearest, cut, mats["wood"])

    for plane in planes:
        if not plane["pieces"] or plane["pieces"][0]["y1"] == plane["pieces"][0]["y0"]:
            floor_y = plane["y0"]
            target_top = plane["y1"]
        else:
            floor_y = min(piece["y0"] for piece in plane["pieces"])
            target_top = max(piece["y1"] for piece in plane["pieces"])
        for index, cut in enumerate(_gap_cuts(plane, openings, floor_y, max(target_top, floor_y + DOOR_HEAD))):
            gap_id = f"gap_{plane['axis']}_{plane['plane']:.2f}_{index}"
            if gap_id in returned:
                continue
            returned.add(gap_id)
            _add_opening_returns(scene, gap_id, plane, cut, mats["wood"])
        if not plane["pieces"] or not _covered_intervals(plane, floor_y + 1.0):
            for opening in openings:
                cut = _door_cut_on_plane(opening, plane, floor_y)
                if cut is None or opening["id"] in returned:
                    continue
                returned.add(opening["id"])
                _add_opening_returns(scene, opening["id"], plane, cut, mats["wood"])

    _close_connectors(scene, modules, connectors, regions, mats, extras, ceiling_extras)


def add_whitechapel_windows(scene: Scene, layout: dict, mats: dict) -> None:
    extras = {"part": "window_frame", "dressed_trim": True}
    view = {"part": "window_view", "dressed_trim": True}
    for module in layout["modules"]:
        if module.get("part") != "window":
            continue
        sx, sy, sz = module["size"]
        yaw = module.get("yaw", 0) or 0
        px, py, pz = module["position"]
        if sx <= sz:
            bars = [
                ("h", (min(sx, sz) + 0.03, 0.028, sz * 0.92), (0, 0, 0)),
                ("v1", (min(sx, sz) + 0.03, sy * 0.92, 0.028), (0, 0, -sz * 0.25)),
                ("v2", (min(sx, sz) + 0.03, sy * 0.92, 0.028), (0, 0, sz * 0.25)),
            ]
            # West shop window looks across a court. Sky sits behind the far wall,
            # not as a slab just outside the pane.
            add_box(scene, f"{module['id']}_court_floor", (6.4, 0.08, 5.2), (px - 3.35, 0.02, pz), 0, mats["stone"], view)
            add_box(scene, f"{module['id']}_far_wall", (0.22, 1.28, 5.4), (px - 6.55, 0.64, pz), 0, mats["brick"], view)
            add_box(scene, f"{module['id']}_court_north", (6.2, 3.6, 0.18), (px - 3.35, 1.75, pz + 2.55), 0, mats["brick"], view)
            add_box(scene, f"{module['id']}_court_south", (6.2, 3.6, 0.18), (px - 3.35, 1.75, pz - 2.55), 0, mats["brick"], view)
            add_box(scene, f"{module['id']}_sky", (0.10, 7.5, 12.0), (px - 8.6, 3.4, pz), 0, mats["sky"], view)
            add_box(scene, f"{module['id']}_far_roof", (0.48, 0.08, 5.5), (px - 6.68, 1.32, pz), 0, mats["wood"], view)
            add_box(scene, f"{module['id']}_far_window_l", (0.06, 0.62, 0.55), (px - 6.42, 0.78, pz - 0.95), 0, mats["court_shadow"], view)
            add_box(scene, f"{module['id']}_far_window_r", (0.06, 0.62, 0.55), (px - 6.42, 0.78, pz + 0.95), 0, mats["court_shadow"], view)
            add_box(scene, f"{module['id']}_chimney", (0.38, 0.85, 0.38), (px - 6.48, 1.74, pz + 1.45), 0, mats["brick"], view)
        else:
            bars = [
                ("h", (sx * 0.92, 0.028, min(sx, sz) + 0.03), (0, 0, 0)),
                ("v1", (0.028, sy * 0.92, min(sx, sz) + 0.03), (-sx * 0.25, 0, 0)),
                ("v2", (0.028, sy * 0.92, min(sx, sz) + 0.03), (sx * 0.25, 0, 0)),
            ]
            floor_y = py - 1.55
            add_box(scene, f"{module['id']}_court_floor", (4.4, 0.08, 4.6), (px, floor_y, pz + 2.45), 0, mats["stone"], view)
            add_box(scene, f"{module['id']}_far_wall", (4.6, 4.4, 0.22), (px, py + 0.55, pz + 4.95), 0, mats["brick"], view)
            add_box(scene, f"{module['id']}_court_west", (0.18, 4.0, 4.4), (px - 2.15, py + 0.40, pz + 2.45), 0, mats["brick"], view)
            add_box(scene, f"{module['id']}_court_east", (0.18, 4.0, 4.4), (px + 2.15, py + 0.40, pz + 2.45), 0, mats["brick"], view)
            add_box(scene, f"{module['id']}_sky", (4.2, 0.12, 4.2), (px, py + 2.55, pz + 2.45), 0, mats["sky"], view)
            add_box(scene, f"{module['id']}_far_window", (0.62, 0.85, 0.06), (px, py + 0.35, pz + 4.82), 0, mats["court_shadow"], view)
        for suffix, size, local in bars:
            add_box(scene, f"{module['id']}_muntin_{suffix}", size, module_point(module, local), yaw, mats["wood"], extras)


def add_whitechapel_light_anchors(scene: Scene, layout: dict) -> None:
    for module in layout["modules"]:
        light = module.get("light")
        if not light:
            continue
        extras = {
            "module_id": module["id"],
            "editable": True,
            "role": module.get("role", "blockout"),
            "part": module.get("part"),
            "kind": "light",
            "light_kind": light.get("kind", "ceiling"),
            "intensity": light.get("intensity", 1.6),
            "distance": light.get("distance", 8.0),
            "color": [1.0, 0.84, 0.48],
        }
        # Keep the accepted dressed lamp height: ceiling fixtures previously sat
        # 0.72 m below the cube centre, other fixtures 0.12 m below it.
        drop = 0.67 if extras["light_kind"] == "ceiling" else 0.07
        pos = module["position"]
        scene.add_empty(module["id"], (pos[0], pos[1] - drop, pos[2]), extras)


def dress(slug: str) -> None:
    layout = json.loads((ROOT / "source" / "layouts" / f"{slug}.json").read_text())
    scene = Scene(layout["id"])
    mats = build_materials(scene)
    hidden = HIDE[slug]
    for module in layout["modules"]:
        if module["id"] in hidden:
            continue
        if slug == "whitechapel_apothecary" and module.get("part") == "light":
            continue
        if module.get("part") == "step" and str(module["id"]).startswith("stair"):
            continue
        kind = module.get("kind", "box")
        size = module.get("size", [1, 1, 1])
        if kind == "cylinder":
            arrays = cylinder_arrays(module.get("radius", size[0] / 2), module.get("height", size[1]))
        else:
            key_now = material_key(module)
            if slug == "baker_street_221b":
                from dress_baker_street import baker_material_key

                key_now = baker_material_key(module, key_now)
            tile = 0.62 if key_now == "wallpaper" else 0.7 if key_now == "plaster" else 1.05 if key_now == "ashlar" else 1.6
            arrays = box_arrays(*size, tile=tile)
        positions, normals = transform(arrays[0], arrays[1], module["position"], module.get("yaw", 0))
        key = material_key(module)
        if slug == "baker_street_221b":
            from dress_baker_street import baker_material_key

            key = baker_material_key(module, key)
        if slug == "whitechapel_apothecary" and key == "glass":
            key = "window_glass"
        extras = {
            "module_id": module["id"],
            "editable": True,
            "role": module.get("role", "blockout"),
            "part": module.get("part"),
        }
        light = module.get("light")
        if light:
            extras["kind"] = "light"
            extras["light_kind"] = light.get("kind", "ceiling")
            extras["intensity"] = light.get("intensity", 1.6)
            extras["distance"] = light.get("distance", 8.0)
            extras["color"] = [1.0, 0.84, 0.48]
        scene.add_mesh(module["id"], positions, normals, arrays[2], arrays[3], mats[key], extras)
        if module.get("part") == "window":
            add_window_frame(scene, module, mats["wood"])
    by_id = {module["id"]: module for module in layout["modules"]}
    for door_id in DOOR_LEAVES[slug]:
        add_paneled_door(scene, by_id[door_id], mats["wood"], mats["brass"])
    add_closed_stairs(scene, layout["modules"], mats["wood"], mats["stone"], slug)
    if slug == "whitechapel_apothecary":
        add_fireplace(scene, mats, "shop_hearth", (-2.2, hearth_center_z(-2.51, 1.42)), 0.0, 1.42, 0.0, flames=True)
        add_whitechapel_windows(scene, layout, mats)
        add_whitechapel_light_anchors(scene, layout)
    elif slug == "scotland_yard":
        add_yard_masonry(scene, layout["modules"], mats)
    if slug == "baker_street_221b":
        from dress_baker_street import prepare_baker_layout

        prepare_baker_layout(layout)
    close_visible_shell(scene, layout, mats)
    if slug == "baker_street_221b":
        from dress_baker_street import add_baker_street_room

        add_baker_street_room(scene, layout, mats)
    for item in PLACEMENTS[slug]:
        if "books" in item:
            place_books(scene, item)
        else:
            append_gltf(scene, model_folder(item), item["name"], item["pos"], item["yaw"], item["scale"])
    for marker in layout["markers"]:
        extras = {
            "marker_id": marker["id"],
            "kind": marker["kind"],
            "scene_id": marker.get("scene_id"),
            "character_id": marker.get("character_id"),
            "label": marker.get("label", marker["id"]),
        }
        scene.add_empty(marker["id"], marker["position"], extras, marker.get("yaw", 0))
        kind = marker.get("kind", "stand")
        mat = mats["marker_spawn"] if kind == "spawn" else mats["marker_exit"] if kind == "exit" else mats["marker_stand"]
        arrays = cylinder_arrays(0.06, 0.08, 8)
        pos = marker["position"]
        positions, normals = transform(arrays[0], arrays[1], (pos[0], pos[1] + 0.04, pos[2]), 0)
        scene.add_mesh(f"gizmo_{marker['id']}", positions, normals, arrays[2], arrays[3], mat, {"marker_id": marker["id"], "gizmo": True})
    # Holder nodes are not in the sequential root list if children were appended.
    # Scene nodes list includes every node; roots must be nodes that are not children.
    child_ids = set()
    for node in scene.nodes:
        child_ids.update(node.get("children") or [])
    roots = [i for i in range(len(scene.nodes)) if i not in child_ids]
    out = ROOT / "assets" / "maps" / f"{slug}.glb"
    blob = scene.to_glb()
    # Rewrite scene roots now that holders exist.
    gltf_len = struct.unpack_from("<I", blob, 12)[0]
    gltf = json.loads(blob[20 : 20 + gltf_len])
    gltf["scenes"][0]["nodes"] = roots
    json_bytes = pad4(json.dumps(gltf, separators=(",", ":")).encode(), b" ")
    bin_chunk_start = 20 + gltf_len
    # original bin chunk follows json chunk; recompute from scene buffer instead
    bin_bytes = pad4(bytes(scene.bin))
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_bytes)
    out.write_bytes(
        b"".join(
            [
                struct.pack("<4sII", b"glTF", 2, total),
                struct.pack("<I4s", len(json_bytes), b"JSON"),
                json_bytes,
                struct.pack("<I4s", len(bin_bytes), b"BIN\x00"),
                bin_bytes,
            ]
        )
    )
    print(f"dressed {slug}: {out.stat().st_size} bytes, {len(roots)} roots")


def main() -> None:
    slugs = sys.argv[1:] or list(FINISHED)
    for slug in slugs:
        if slug not in FINISHED:
            raise SystemExit(f"unknown finished room {slug}")
        dress(slug)


if __name__ == "__main__":
    main()
