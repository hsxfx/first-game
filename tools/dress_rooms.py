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
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "assets" / "third_party" / "polyhaven" / "textures"
MODELS = ROOT / "assets" / "third_party" / "polyhaven" / "models"
QUATERNIUS = ROOT / "assets" / "third_party" / "quaternius" / "house_interior"
KENNEY_FLAMES = ROOT / "assets" / "third_party" / "kenney" / "particle_pack"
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
    },
    "baker_street_221b": {
        "armchair",
        "armchair_back",
        "sofa",
        "tea_table",
        "prop_teapot",
        "vials_delivered",
        "newspaper_pile",
        "fireplace",
        "fire",
        "mantel",
        "door_leaf",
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
        {"model": "painted_wooden_table", "name": "shop_counter", "pos": (0.85, 0.0, 0.70), "yaw": 0, "scale": (0.92, 0.99, 0.44)},
        {"model": "dining_chair_02", "name": "hearth_chair", "pos": (-0.70, 0.0, -1.85), "yaw": 20, "scale": (1, 1, 1)},
        {"model": "wooden_stool_01", "name": "hearth_stool", "pos": (-2.05, 0.0, -0.85), "yaw": 0, "scale": (1, 1, 1)},
        {"model": "wooden_bookshelf_worn", "name": "shop_shelf", "pos": (-2.55, 0.0, 1.35), "yaw": 90, "scale": (1, 1, 1)},
        {"model": "vintage_oil_lamp", "name": "counter_lamp", "pos": (0.15, 0.95, 0.62), "yaw": 0, "scale": (0.55, 0.55, 0.55)},
        {"model": "wine_bottles_01", "name": "counter_bottle_a", "pos": (0.42, 0.95, 0.62), "yaw": 0, "scale": (1, 1, 1)},
        {"model": "wine_bottles_01", "name": "counter_bottle_b", "pos": (0.55, 0.95, 0.70), "yaw": 40, "scale": (1, 1, 1)},
        {"books": (0, 3, 6, 9, 12), "name": "counter_books", "pos": (0.70, 0.95, 0.58), "yaw": 188, "gap": 0.008, "lean": 0, "scale": 1.22},
        {"books": (14,), "name": "counter_open_book", "pos": (1.08, 0.95, 0.62), "yaw": 100, "gap": 0.0, "lean": 0, "scale": 1.05, "flat": True},
        {"books": (2, 5, 8, 11, 15, 17), "name": "shelf_books", "pos": (-2.28, 0.78, 1.18), "yaw": 90, "gap": 0.007, "lean": 4, "scale": 1.05},
        {"model": "chemistry_set", "name": "counter_chemistry", "pos": (1.18, 0.95, 0.86), "yaw": 20, "scale": (1, 1, 1)},
        {"model": "painted_wooden_cabinet", "name": "shop_cabinet", "pos": (-2.72, 0.38, -0.15), "yaw": 90, "scale": (1, 1, 1)},
    ],
    "baker_street_221b": [
        {"model": "ArmChair_01", "name": "parlor_armchair", "pos": (-1.30, 2.90, -9.35), "yaw": 200, "scale": (1, 1, 1)},
        {"model": "Sofa_01", "name": "parlor_sofa", "pos": (1.75, 2.90, -8.85), "yaw": 180, "scale": (1.05, 1, 1)},
        {"model": "CoffeeTable_01", "name": "parlor_tea_table", "pos": (-0.20, 2.90, -8.45), "yaw": 0, "scale": (0.72, 0.92, 0.72)},
        {"model": "SchoolDesk_01", "name": "parlor_desk", "pos": (2.45, 2.90, -7.85), "yaw": 90, "scale": (1.15, 0.86, 1)},
        {"model": "wooden_bookshelf_worn", "name": "parlor_shelf", "pos": (2.85, 2.90, -6.35), "yaw": -90, "scale": (1, 1, 1)},
        # Covers face the standing approach from the north side of the tea table.
        {"books": (0, 6, 12), "name": "tea_books", "pos": (-0.48, 3.383, -8.58), "yaw": -90, "gap": 0.028, "lean": 0, "scale": 1.05},
        {"books": (4,), "name": "tea_book_apart", "pos": (-0.22, 3.383, -8.46), "yaw": -72, "gap": 0.0, "lean": 10, "scale": 1.0},
        {"books": (9,), "name": "tea_flat_book", "pos": (0.02, 3.383, -8.40), "yaw": 18, "gap": 0.0, "lean": 0, "scale": 1.12, "flat": True, "cover_up": True},
        {"books": (16,), "name": "tea_flat_book_upper", "pos": (0.04, 3.424, -8.42), "yaw": -8, "gap": 0.0, "lean": 0, "scale": 1.02, "flat": True, "cover_up": True},
        # Floor volumes replace the newspaper-pile cube in front of the tea table.
        {"books": (2, 7, 11, 15, 19), "name": "floor_books_stand", "pos": (1.16, 2.90, -8.16), "yaw": 12, "gap": 0.01, "lean": 8, "scale": 1.08},
        {"books": (5,), "name": "floor_books_flat", "pos": (1.46, 2.90, -8.02), "yaw": -18, "gap": 0.0, "lean": 0, "scale": 1.12, "flat": True, "cover_up": True},
        {"books": (13,), "name": "floor_books_flat_upper", "pos": (1.47, 2.934, -8.01), "yaw": 6, "gap": 0.0, "lean": 0, "scale": 1.04, "flat": True, "cover_up": True},
        # Spines face the parlor. Rows fill each shelf and leave the two shelf lamps clear.
        {"books": (1, 3, 5, 8, 10, 13, 15, 18, 2, 7, 11, 14, 17, 19, 0, 4, 6, 9, 12, 16, 1, 5, 8, 11, 14, 18, 3, 7, 10, 15, 19, 2, 6), "name": "parlor_shelf_books_low", "pos": (2.62, 3.012, -6.94), "yaw": -90, "gap": 0.002, "lean": 0, "scale": 0.94},
        {"books": (2, 5, 8, 11, 14, 17, 0, 3, 6, 9, 12, 15, 18, 1, 4, 7, 10, 13, 16, 19, 2, 6, 9, 13, 17, 0, 4, 8, 12, 16, 1, 5, 9), "name": "parlor_shelf_books_mid", "pos": (2.62, 3.297, -6.94), "yaw": -90, "gap": 0.002, "lean": 0, "scale": 0.94},
        {"books": (3, 7, 11, 15, 19, 1, 5, 9, 13), "name": "parlor_shelf_books_lamp_s", "pos": (2.62, 3.577, -6.94), "yaw": -90, "gap": 0.002, "lean": 0, "scale": 0.96},
        {"books": (6, 10, 14, 18, 2, 7, 11, 15, 19, 0, 4, 8, 12, 16, 3, 7), "name": "parlor_shelf_books_lamp_n", "pos": (2.62, 3.577, -6.34), "yaw": -90, "gap": 0.002, "lean": 0, "scale": 0.96},
        {"books": (4, 8, 12, 16, 0, 5, 9, 13, 17, 1, 6, 10, 14, 18, 2, 7, 11, 15, 19, 3, 8, 12, 16, 0, 5, 9, 13, 17, 1, 6, 10, 14), "name": "parlor_shelf_books_upper", "pos": (2.62, 3.866, -6.94), "yaw": -90, "gap": 0.002, "lean": 0, "scale": 0.98},
        {"books": (5, 9, 13, 17, 1, 6, 10, 14, 18), "name": "parlor_shelf_books_lamp2_s", "pos": (2.62, 4.181, -6.94), "yaw": -90, "gap": 0.002, "lean": 0, "scale": 1.0},
        {"books": (18, 2, 7, 11, 15, 19, 3, 8, 12, 16, 0, 4, 9, 13, 17, 1), "name": "parlor_shelf_books_lamp2_n", "pos": (2.62, 4.181, -6.32), "yaw": -90, "gap": 0.002, "lean": 0, "scale": 1.0},
        {"books": (6, 10, 14, 18, 2, 7, 11, 15, 19, 0, 3, 8, 12, 16, 1, 4, 9, 13, 17, 5, 10, 14, 18, 2, 7, 11, 15, 19, 0, 4, 8, 12), "name": "parlor_shelf_books_top", "pos": (2.62, 4.569, -6.94), "yaw": -90, "gap": 0.002, "lean": 0, "scale": 1.02},
        {"model": "mantel_clock_01", "name": "mantel_clock", "pos": (-2.30, 4.52, -9.85), "yaw": 0, "scale": (1, 1, 1)},
        {"model": "vintage_oil_lamp", "name": "parlor_lamp", "pos": (2.55, 3.55, -6.5), "yaw": 0, "scale": (0.7, 0.7, 0.7)},
        {"model": "painted_wooden_cabinet", "name": "parlor_cabinet", "pos": (-2.95, 3.28, -6.15), "yaw": 90, "scale": (1, 1, 1)},
    ],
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
        mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        return self.texture_bytes(key, path.stem, data, mime)

    def texture_bytes(self, key: str, name: str, data: bytes, mime: str) -> int:
        if key in self.texture_index:
            return self.texture_index[key]
        if data in self.image_index:
            self.texture_index[key] = self.image_index[data]
            return self.texture_index[key]
        view = self.add_bytes(data)
        self.images.append({"mimeType": mime, "bufferView": view, "name": name})
        self.textures.append({"sampler": 0, "source": len(self.images) - 1})
        self.texture_index[key] = len(self.textures) - 1
        self.image_index[data] = self.texture_index[key]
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


def log_end_grain_png(size: int = 256) -> bytes:
    """Cut-log face with growth rings, radial grain, and a bark rim."""
    rgba = bytearray(size * size * 4)
    cx = cy = (size - 1) * 0.5
    radius = size * 0.49
    for y in range(size):
        for x in range(size):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            angle = math.atan2(dy, dx)
            wobble = 1.6 * math.sin(angle * 3.0) + 0.7 * math.sin(angle * 7.0 + 0.8)
            ring = dist + wobble
            band = 0.5 + 0.5 * math.sin(ring * 0.42)
            fine = 0.5 + 0.5 * math.sin(ring * 1.15 + 0.4)
            grain = 0.5 + 0.5 * math.sin(angle * 22.0 + dist * 0.08)
            crack = abs(math.sin(angle * 2.0 + 0.3))
            if dist > radius:
                rgb = (42, 28, 16)
            elif dist > radius * 0.90:
                shade = 0.72 + 0.18 * grain
                rgb = (int(78 * shade), int(52 * shade), int(30 * shade))
            else:
                tone = 0.62 + 0.22 * band + 0.10 * fine + 0.08 * grain
                if crack > 0.985 and dist > radius * 0.18:
                    tone *= 0.72
                rgb = (
                    min(255, int(168 * tone + 28)),
                    min(255, int(118 * tone + 16)),
                    min(255, int(68 * tone + 8)),
                )
            i = (y * size + x) * 4
            rgba[i : i + 4] = bytes((rgb[0], rgb[1], rgb[2], 255))
    return encode_png_rgba(size, size, bytes(rgba))


def wrought_iron_png(size: int = 128) -> bytes:
    """Hammered charcoal iron. No texel is black, so an unlit face cannot drop to luminance 0."""
    rgba = bytearray(size * size * 4)
    for y in range(size):
        for x in range(size):
            hammer = 0.5 + 0.5 * math.sin(x * 0.37 + y * 0.11) * math.sin(y * 0.29 - x * 0.07)
            pit = 0.5 + 0.5 * math.sin(x * 1.7 + 0.4) * math.sin(y * 1.9)
            tone = 0.78 + 0.16 * hammer + 0.06 * pit
            rgb = (
                min(255, int(92 * tone + 28)),
                min(255, int(90 * tone + 26)),
                min(255, int(86 * tone + 24)),
            )
            i = (y * size + x) * 4
            rgba[i : i + 4] = bytes((rgb[0], rgb[1], rgb[2], 255))
    return encode_png_rgba(size, size, bytes(rgba))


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
    # The lintel soffit faces down and drops to near black. A little emissive keeps the same pale stone readable from the hearth camera.
    mats["lintel_soffit"] = scene.material_pbr("lintel_soffit", (1, 1, 1), texture=marble[0], normal=marble[1], rough_tex=marble[2], roughness=0.55, emissive=(0.46, 0.38, 0.26), emissive_texture=marble[0], double_sided=True)
    mats["lintel_soffit_joint"] = scene.material_pbr("lintel_soffit_joint", (0.28, 0.25, 0.21), roughness=0.98, emissive=(0.07, 0.06, 0.045), double_sided=True)
    # Lintel face joints sit in a deep recess and drop near black. This mortar is tuned to the jamb joint tone.
    mats["lintel_joint"] = scene.material_pbr("lintel_joint", (0.12, 0.095, 0.065), roughness=0.96, emissive=(0.022, 0.017, 0.011), double_sided=True)
    mats["lintel_course_joint"] = scene.material_pbr("lintel_course_joint", (0.095, 0.078, 0.055), roughness=0.96, emissive=(0.020, 0.016, 0.010), double_sided=True)
    mats["bark"] = scene.material_pbr("bark", (1, 1, 1), texture=bark[0], normal=bark[1], rough_tex=bark[2], roughness=1, double_sided=True)
    mats["log"] = scene.material_pbr("log", (1.20, 1.08, 0.92), texture=bark[0], normal=bark[1], rough_tex=bark[2], roughness=0.92, emissive=(0.38, 0.24, 0.12), emissive_texture=bark[0], double_sided=True)
    # Cut ends were a flat oak disk. Rings and radial grain make them read as wood from the hearth camera.
    log_end_tex = scene.texture_bytes("parlor-log-end-grain", "log_end_grain", log_end_grain_png(), "image/png")
    mats["log_end"] = scene.material_pbr("log_end", (1, 1, 1), texture=log_end_tex, roughness=0.82, emissive=(0.18, 0.12, 0.06), emissive_texture=log_end_tex, double_sided=True)
    mats["firebrick"] = scene.material_pbr("firebrick", (0.86, 0.70, 0.58), texture=brick[0], normal=brick[1], rough_tex=brick[2], roughness=1, emissive=(0.16, 0.08, 0.04), emissive_texture=brick[0], double_sided=True)
    # The dentil-shelf underside faces down and reads as a near-black strip. Lift the same brick without washing it to white.
    mats["shelf_underside"] = scene.material_pbr(
        "shelf_underside",
        (0.92, 0.74, 0.60),
        texture=brick[0],
        normal=brick[1],
        rough_tex=brick[2],
        roughness=1,
        emissive=(0.42, 0.26, 0.14),
        emissive_texture=brick[0],
        double_sided=True,
    )
    mats["mortar"] = scene.material_pbr("mortar", (0.33, 0.30, 0.26), roughness=0.96, double_sided=True)
    mats["panel"] = scene.material_pbr("panel", (0.55, 0.40, 0.26), texture=wood[0], normal=wood[1], roughness=0.72, double_sided=True)
    mats["coal"] = scene.material_pbr("coal", (0.22, 0.14, 0.10), roughness=0.92, emissive=(0.06, 0.02, 0.008), double_sided=True)
    mats["ash"] = scene.material_pbr("ash", (0.34, 0.30, 0.26), roughness=0.96, double_sided=True)
    mats["soot"] = scene.material_pbr("soot", (0.16, 0.12, 0.10), roughness=0.95, double_sided=True)
    mats["brass"] = scene.material_pbr("brass", (0.72, 0.55, 0.22), metallic=0.7, roughness=0.35, double_sided=True)
    mats["metal"] = scene.material_pbr("metal", (0.55, 0.55, 0.57), texture=metal[0], normal=metal[1], metallic=0.35, roughness=0.48, double_sided=True)
    # Parlor grate bars used the dark diamond plate and dropped to unlit black.
    iron_tex = scene.texture_bytes("parlor-wrought-iron", "wrought_iron", wrought_iron_png(), "image/png")
    mats["parlor_iron"] = scene.material_pbr(
        "parlor_iron",
        (1, 1, 1),
        texture=iron_tex,
        metallic=0.08,
        roughness=0.46,
        emissive=(0.11, 0.11, 0.12),
        emissive_texture=iron_tex,
        double_sided=True,
    )
    mats["lamp"] = scene.material_pbr("lamp", (0.85, 0.72, 0.42), texture=metal[0], normal=metal[1], metallic=0.2, roughness=0.4, emissive=(0.55, 0.38, 0.12), double_sided=True)
    mats["leather"] = scene.material_pbr("leather", (1, 1, 1), texture=leather[0], normal=leather[1], rough_tex=leather[2], roughness=0.7, double_sided=True)
    mats["paper"] = scene.material_pbr("paper", (0.86, 0.82, 0.72), texture=plaster[0], roughness=0.9, double_sided=True)
    mats["ember"] = scene.material_pbr("ember", (0.70, 0.26, 0.06), roughness=0.58, emissive=(0.78, 0.24, 0.05), double_sided=True)
    mats["glass"] = scene.material_pbr("glass", (0.78, 0.86, 0.88), metallic=0.05, roughness=0.08, alpha=0.22)
    mats["marker_spawn"] = scene.material_pbr("marker_spawn", (0.20, 0.70, 0.35))
    mats["marker_stand"] = scene.material_pbr("marker_stand", (0.85, 0.55, 0.15))
    mats["marker_exit"] = scene.material_pbr("marker_exit", (0.25, 0.55, 0.85))
    return mats


def append_gltf(scene: Scene, folder: Path, name: str, translation, yaw_deg: float, scale) -> None:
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
    child_nodes = []
    for node in gltf.get("nodes", []):
        copied = {k: v for k, v in node.items() if k not in ("mesh", "children", "camera")}
        if "mesh" in node:
            copied["mesh"] = mesh_map[node["mesh"]]
        scene.nodes.append(copied)
        child_nodes.append(node_base + len(child_nodes))
    # Remap children after all nodes exist.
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
        "extras": {"dressed_prop": True, "source_model": folder.name},
    }
    scene.nodes.append(holder)


def dress_prop_material(scene: Scene, holder_name: str, material: int) -> None:
    """Cover a placed prop with a room material so the mesh reads as that finish."""
    holder = next(node for node in scene.nodes if node.get("name") == holder_name)
    stack = list(holder.get("children") or [])
    while stack:
        node = scene.nodes[stack.pop()]
        stack.extend(node.get("children") or [])
        if "mesh" not in node:
            continue
        for prim in scene.meshes[node["mesh"]]["primitives"]:
            prim["material"] = material
            prim["attributes"].pop("COLOR_0", None)
            prim["attributes"].pop("COLOR_1", None)


def dress_prop_wood(scene: Scene, holder_name: str, wood_material: int) -> None:
    """Cover a placed prop with the room oak so its top and legs read as wood."""
    dress_prop_material(scene, holder_name, wood_material)


def accessor_bytes(scene: Scene, index: int) -> bytes:
    acc = scene.accessors[index]
    view = scene.views[acc["bufferView"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[acc["type"]]
    size = {5123: 2, 5125: 4, 5126: 4}[acc["componentType"]]
    return bytes(scene.bin[start : start + acc["count"] * width * size])


def dress_armchair_upholstery(scene: Scene, holder_name: str, fabric_material: int) -> None:
    """Cover the armchair back and seat with leather, and leave the wood frame."""
    diffuse, width, height = decode_rgb(MODELS / "ArmChair_01" / "textures" / "Armchair_01_diff_1k.jpg")

    def fabric_at(u: float, v: float) -> bool:
        x = min(width - 1, max(0, int((u % 1.0) * (width - 1))))
        y = min(height - 1, max(0, int((v % 1.0) * (height - 1))))
        i = (y * width + x) * 3
        r, g, b = diffuse[i], diffuse[i + 1], diffuse[i + 2]
        luma = (r + g + b) / 3
        sat = max(r, g, b) - min(r, g, b)
        return luma >= 125 and sat <= 55

    holder = next(node for node in scene.nodes if node.get("name") == holder_name)
    stack = list(holder.get("children") or [])
    while stack:
        node = scene.nodes[stack.pop()]
        stack.extend(node.get("children") or [])
        if "mesh" not in node:
            continue
        mesh = scene.meshes[node["mesh"]]
        dressed = []
        for prim in mesh["primitives"]:
            uv_raw = accessor_bytes(scene, prim["attributes"]["TEXCOORD_0"])
            pos_raw = accessor_bytes(scene, prim["attributes"]["POSITION"])
            nrm_raw = accessor_bytes(scene, prim["attributes"]["NORMAL"])
            uvs = struct.unpack(f"<{len(uv_raw) // 4}f", uv_raw)
            positions = struct.unpack(f"<{len(pos_raw) // 4}f", pos_raw)
            normals = struct.unpack(f"<{len(nrm_raw) // 4}f", nrm_raw)
            idx_acc = scene.accessors[prim["indices"]]
            idx_raw = accessor_bytes(scene, prim["indices"])
            if idx_acc["componentType"] == 5123:
                indices = struct.unpack(f"<{len(idx_raw) // 2}H", idx_raw)
            else:
                indices = struct.unpack(f"<{len(idx_raw) // 4}I", idx_raw)
            fabric_idx = []
            wood_idx = []
            for t in range(0, len(indices), 3):
                tri = indices[t : t + 3]
                votes = 0
                for vi in tri:
                    if fabric_at(uvs[vi * 2], uvs[vi * 2 + 1]):
                        votes += 1
                cu = sum(uvs[vi * 2] for vi in tri) / 3
                cv = sum(uvs[vi * 2 + 1] for vi in tri) / 3
                target = fabric_idx if votes >= 2 or (votes == 1 and fabric_at(cu, cv)) else wood_idx
                target.extend(tri)
            if not fabric_idx or not wood_idx:
                raise RuntimeError(f"{holder_name} upholstery split found {len(fabric_idx)} fabric and {len(wood_idx)} wood indices")
            # Leather grain follows the chair surface. The source UVs are an atlas layout.
            leather_uvs = []
            tile = 0.42
            for i in range(0, len(positions), 3):
                x, y, z = positions[i], positions[i + 1], positions[i + 2]
                nx, ny, nz = normals[i], normals[i + 1], normals[i + 2]
                if abs(ny) >= abs(nx) and abs(ny) >= abs(nz):
                    u, v = x / tile, z / tile
                elif abs(nx) >= abs(nz):
                    u, v = z / tile, y / tile
                else:
                    u, v = x / tile, y / tile
                leather_uvs.extend((u, v))
            uv_view = scene.add_bytes(struct.pack(f"<{len(leather_uvs)}f", *leather_uvs), 34962)
            fabric_uv = scene.add_accessor(uv_view, 5126, len(leather_uvs) // 2, "VEC2")
            fabric_view = scene.add_bytes(struct.pack(f"<{len(fabric_idx)}I", *fabric_idx), 34963)
            wood_view = scene.add_bytes(struct.pack(f"<{len(wood_idx)}I", *wood_idx), 34963)
            fabric_attrs = dict(prim["attributes"])
            fabric_attrs["TEXCOORD_0"] = fabric_uv
            dressed.append(
                {
                    "attributes": fabric_attrs,
                    "indices": scene.add_accessor(fabric_view, 5125, len(fabric_idx), "SCALAR"),
                    "material": fabric_material,
                }
            )
            dressed.append(
                {
                    "attributes": dict(prim["attributes"]),
                    "indices": scene.add_accessor(wood_view, 5125, len(wood_idx), "SCALAR"),
                    "material": prim["material"],
                }
            )
        mesh["primitives"] = dressed


def add_box(scene: Scene, name: str, size, position, yaw, material: int, extras=None, pitch=0.0) -> None:
    arrays = box_arrays(*size, tile=1.2)
    positions, normals = transform(arrays[0], arrays[1], position, yaw, pitch)
    scene.add_mesh(name, positions, normals, arrays[2], arrays[3], material, extras)


def chamfered_box_arrays(sx, sy, sz, chamfer=0.004, tile=1.2):
    """Box with the long edges cut back, so a bar or post shows a lit iron edge."""
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    cut = min(chamfer, hx * 0.38, hz * 0.38, hy * 0.38)
    ring = (
        (-hx + cut, hz),
        (hx - cut, hz),
        (hx, hz - cut),
        (hx, -hz + cut),
        (hx - cut, -hz),
        (-hx + cut, -hz),
        (-hx, -hz + cut),
        (-hx, hz - cut),
    )
    positions, normals, uvs, indices = [], [], [], []

    def add_quad(corners, normal, span_u, span_v):
        base = len(positions) // 3
        face_uv = ((0.0, 0.0), (span_u / tile, 0.0), (span_u / tile, span_v / tile), (0.0, span_v / tile))
        for corner, tex in zip(corners, face_uv):
            positions.extend(corner)
            normals.extend(normal)
            uvs.extend(tex)
        indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))

    for i, (x0, z0) in enumerate(ring):
        x1, z1 = ring[(i + 1) % len(ring)]
        dx, dz = x1 - x0, z1 - z0
        length = math.hypot(dx, dz) or 1.0
        normal = (-dz / length, 0.0, dx / length)
        add_quad(
            ((x0, -hy, z0), (x1, -hy, z1), (x1, hy, z1), (x0, hy, z0)),
            normal,
            length,
            sy,
        )
    top = [(x, hy, z) for x, z in ring]
    bottom = [(x, -hy, z) for x, z in ring]
    # Caps are fans from the first corner so the octagon stays closed.
    for cap, normal, sign in ((top, (0.0, 1.0, 0.0), 1.0), (bottom, (0.0, -1.0, 0.0), -1.0)):
        origin = len(positions) // 3
        positions.extend(cap[0])
        normals.extend(normal)
        uvs.extend((0.5, 0.5))
        for x, y, z in cap[1:]:
            positions.extend((x, y, z))
            normals.extend(normal)
            uvs.extend((0.5 + x / max(sx, 1e-4), 0.5 + z / max(sz, 1e-4)))
        for i in range(1, len(cap) - 1):
            if sign > 0:
                indices.extend((origin, origin + i, origin + i + 1))
            else:
                indices.extend((origin, origin + i + 1, origin + i))
    return positions, normals, uvs, indices


def add_chamfered_box(scene: Scene, name: str, size, position, yaw, material: int, extras=None, chamfer=0.004) -> None:
    arrays = chamfered_box_arrays(*size, chamfer=chamfer)
    positions, normals = transform(arrays[0], arrays[1], position, yaw)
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


def parlor_log_side_arrays(radius: float, length: float, segments: int = 20, tile: float = 0.42):
    """Smooth bark cylinder. Grain runs along the log, and the silhouette stays round."""
    positions, normals, uvs, indices = [], [], [], []
    hy = length / 2.0
    v_max = length / tile
    for i in range(segments):
        a0 = (i / segments) * math.tau
        a1 = ((i + 1) / segments) * math.tau
        corners = (
            (math.cos(a0) * radius, -hy, math.sin(a0) * radius, math.cos(a0), 0.0, math.sin(a0), i / segments, 0.0),
            (math.cos(a1) * radius, -hy, math.sin(a1) * radius, math.cos(a1), 0.0, math.sin(a1), (i + 1) / segments, 0.0),
            (math.cos(a1) * radius, hy, math.sin(a1) * radius, math.cos(a1), 0.0, math.sin(a1), (i + 1) / segments, v_max),
            (math.cos(a0) * radius, hy, math.sin(a0) * radius, math.cos(a0), 0.0, math.sin(a0), i / segments, v_max),
        )
        base = len(positions) // 3
        for x, y, z, nx, ny, nz, u, v in corners:
            positions.extend((x, y, z))
            normals.extend((nx, ny, nz))
            uvs.extend((u, v))
        indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    return positions, normals, uvs, indices


def parlor_log_cap_arrays(radius: float, length: float, segments: int = 20):
    """Cut faces on both ends, mapped so the growth rings read from the hearth camera."""
    positions, normals, uvs, indices = [], [], [], []
    hy = length / 2.0
    for sign, ny in ((-1.0, -1.0), (1.0, 1.0)):
        center = len(positions) // 3
        positions.extend((0.0, sign * hy, 0.0))
        normals.extend((0.0, ny, 0.0))
        uvs.extend((0.5, 0.5))
        ring = []
        for i in range(segments):
            angle = (i / segments) * math.tau
            ring.append(len(positions) // 3)
            positions.extend((math.cos(angle) * radius, sign * hy, math.sin(angle) * radius))
            normals.extend((0.0, ny, 0.0))
            uvs.extend((0.5 + 0.48 * math.cos(angle), 0.5 + 0.48 * math.sin(angle)))
        for i in range(segments):
            a = ring[i]
            b = ring[(i + 1) % segments]
            if sign > 0:
                indices.extend((center, a, b))
            else:
                indices.extend((center, b, a))
    return positions, normals, uvs, indices


def add_parlor_fire_log(scene: Scene, name: str, radius: float, length: float, position, bark: int, wood: int, extras, yaw: float, pitch: float) -> None:
    side = parlor_log_side_arrays(radius, length)
    side_pos, side_n = transform(side[0], side[1], position, yaw, pitch)
    scene.add_mesh(name, side_pos, side_n, side[2], side[3], bark, extras)
    cap = parlor_log_cap_arrays(radius * 0.98, length)
    cap_pos, cap_n = transform(cap[0], cap[1], position, yaw, pitch)
    scene.add_mesh(f"{name}_end", cap_pos, cap_n, cap[2], cap[3], wood, extras)


def add_flame_card(scene: Scene, name: str, width: float, height: float, position, yaw: float, material: int, extras, flip: bool = False) -> None:
    """Upright flame sprite. The card base sits on position and faces local +Z."""
    hw = width / 2.0
    positions = [-hw, 0.0, 0.0, hw, 0.0, 0.0, hw, height, 0.0, -hw, height, 0.0]
    normals = [0.0, 0.0, 1.0] * 4
    # glTF v=0 is the top of the image, so the flame base samples the bottom row.
    uvs = [1.0, 1.0, 0.0, 1.0, 0.0, 0.0, 1.0, 0.0] if flip else [0.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0]
    indices = [0, 1, 2, 0, 2, 3]
    positions, normals = transform(positions, normals, position, yaw)
    scene.add_mesh(name, positions, normals, uvs, indices, material, extras)


def png_rgba(path: Path) -> tuple[bytes, int, int]:
    probe = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    width, height = (int(part) for part in probe.split(","))
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgba", "-"])
    return raw, width, height


def encode_png_rgba(width: int, height: int, rgba: bytes) -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + rgba[y * width * 4 : (y + 1) * width * 4] for y in range(height))
    return b"".join(
        [
            b"\x89PNG\r\n\x1a\n",
            chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)),
            chunk(b"IDAT", zlib.compress(raw, 9)),
            chunk(b"IEND", b""),
        ]
    )


def tint_kenney_flame(path: Path) -> bytes:
    """Crop the Kenney sprite to the flame and color it as a bright, opaque tongue."""
    raw, width, height = png_rgba(path)
    # Keep the main tongue. A few Kenney sprites include a detached spark.
    seen = bytearray(width * height)
    best = []
    for y in range(height):
        for x in range(width):
            start = y * width + x
            if seen[start] or raw[start * 4 + 3] <= 16:
                continue
            stack = [(x, y)]
            seen[start] = 1
            cells = []
            while stack:
                cx0, cy0 = stack.pop()
                cells.append((cx0, cy0))
                for nx, ny in ((cx0 - 1, cy0), (cx0 + 1, cy0), (cx0, cy0 - 1), (cx0, cy0 + 1)):
                    if nx < 0 or ny < 0 or nx >= width or ny >= height:
                        continue
                    idx = ny * width + nx
                    if seen[idx] or raw[idx * 4 + 3] <= 16:
                        continue
                    seen[idx] = 1
                    stack.append((nx, ny))
            if len(cells) > len(best):
                best = cells
    if not best:
        raise RuntimeError(f"empty flame sprite {path}")
    keep = bytearray(width * height)
    for x, y in best:
        for ny in range(max(0, y - 2), min(height, y + 3)):
            row = ny * width
            for nx in range(max(0, x - 2), min(width, x + 3)):
                keep[row + nx] = 1
    xs = [cell[0] for cell in best]
    ys = [cell[1] for cell in best]
    margin = 6
    x0 = max(0, min(xs) - margin)
    y0 = max(0, min(ys) - margin)
    x1 = min(width - 1, max(xs) + margin)
    y1 = min(height - 1, max(ys) + margin)
    crop_w = x1 - x0 + 1
    crop_h = y1 - y0 + 1
    tinted = bytearray(crop_w * crop_h * 4)
    for y in range(crop_h):
        for x in range(crop_w):
            src = ((y0 + y) * width + (x0 + x)) * 4
            dst = (y * crop_w + x) * 4
            if not keep[(y0 + y) * width + (x0 + x)]:
                continue
            lum = max(raw[src], raw[src + 1], raw[src + 2]) / 255.0
            alpha = raw[src + 3] / 255.0
            if alpha < 0.04:
                continue
            # Opaque orange body, with a yellow-white core. The fringe stays soft.
            body = min(1.0, alpha ** 0.42)
            core = lum ** 1.35
            tinted[dst] = 255
            tinted[dst + 1] = min(255, int(46 + 200 * core))
            tinted[dst + 2] = min(255, int(2 + 170 * core * core))
            tinted[dst + 3] = min(255, int(255 * body))
    return encode_png_rgba(crop_w, crop_h, bytes(tinted))


def parlor_flame_materials(scene: Scene) -> list[int]:
    materials = []
    for flame in ("flame_01", "flame_02", "flame_03", "flame_04", "flame_05", "flame_06"):
        texture = scene.texture_bytes(
            f"kenney-flame-{flame}",
            flame,
            tint_kenney_flame(KENNEY_FLAMES / f"{flame}.png"),
            "image/png",
        )
        material = scene.material_pbr(
            flame,
            (0.22, 0.08, 0.02),
            texture=texture,
            roughness=1.0,
            emissive=(1.20, 0.50, 0.06),
            emissive_texture=texture,
            double_sided=True,
        )
        # The cropped Kenney sprites keep a soft edge, but the flame body stays opaque.
        scene.materials[material]["alphaMode"] = "BLEND"
        materials.append(material)
    return materials


def add_parlor_surround(scene: Scene, mats: dict, name: str, cx: float, cz: float, floor_y: float, scale: float, yaw: float) -> None:
    """Cover the pale parlor surround with coursed stone. The firebox stays untouched."""
    extras = {"part": "fireplace", "dressed_trim": True}
    stone, joint = mats["marble"], mats["ashlar_joint"]
    gap = 0.012
    proud = 0.008

    def world(nx, ny, nz):
        return (cx + nx * scale, floor_y + ny * scale, cz + nz * scale)

    def panel(tag, origin, axis_u, axis_v, u0, u1, v0, v1, block, proud_dir=1.0, gap=gap, proud=proud, stone=stone, joint=joint):
        # Joint bed, then running-bond blocks proud of the marble face.
        u_mid = (u0 + u1) / 2.0
        v_mid = (v0 + v1) / 2.0
        span_u = u1 - u0
        span_v = v1 - v0
        bed = [0.0, 0.0, 0.0]
        bed[axis_u] = span_u
        bed[axis_v] = span_v
        bed_axis = 3 - axis_u - axis_v
        bed[bed_axis] = 0.006
        bed_pos = list(origin)
        bed_pos[axis_u] += u_mid
        bed_pos[axis_v] += v_mid
        bed_pos[bed_axis] += proud_dir * proud * 0.45
        add_box(scene, f"{name}_{tag}_joints", tuple(bed), tuple(bed_pos), yaw, joint, extras)
        course = 0
        v = v0
        while v < v1 - 0.01:
            v_next = min(v1, v + block[1])
            height = v_next - v - gap
            if height < 0.02:
                break
            shift = 0.0 if course % 2 == 0 else block[0] * 0.5
            u = u0 - shift
            piece = 0
            while u < u1 - 0.008:
                u_a = max(u0, u)
                u_b = min(u1, u + block[0])
                width = u_b - u_a - gap
                if width >= 0.025:
                    size = [0.0, 0.0, 0.0]
                    size[axis_u] = width
                    size[axis_v] = height
                    size[bed_axis] = 0.012
                    pos = list(origin)
                    pos[axis_u] += (u_a + u_b) / 2.0
                    pos[axis_v] += (v + v_next) / 2.0
                    pos[bed_axis] += proud_dir * proud
                    add_box(scene, f"{name}_{tag}_{course}_{piece}", tuple(size), tuple(pos), yaw, stone, extras)
                    piece += 1
                u += block[0]
            v = v_next
            course += 1

    # Front jambs, lintel, and hearth sill. Native marble face sits at z = 0.16.
    front = world(0.0, 0.0, 0.168)
    jamb_in = 0.890 * scale
    jamb_out = 1.145 * scale
    outer = 1.58 * scale
    sill_y0 = 0.50 * scale
    sill_y1 = 0.722 * scale
    lintel_y0 = 1.879 * scale
    panel("jamb_l", (cx - jamb_out, floor_y, front[2]), 0, 1, 0.0, jamb_out - jamb_in, sill_y1, lintel_y0, (0.070, 0.105))
    panel("jamb_r", (cx + jamb_in, floor_y, front[2]), 0, 1, 0.0, jamb_out - jamb_in, sill_y1, lintel_y0, (0.070, 0.105))
    # Lintel face only. Two short courses keep the plaster wall and the lower lip, and the deeper joint reads from the hearth camera.
    panel(
        "lintel",
        (cx - jamb_out, floor_y, front[2]),
        0,
        1,
        0.0,
        jamb_out * 2.0,
        1.828 * scale,
        1.958 * scale,
        (0.070, 0.038),
        gap=0.011,
        proud=0.018,
        joint=mats["lintel_joint"],
    )
    # The horizontal joint between the two lintel courses drops near black. Bring that mortar forward to the block faces.
    course_joint_y = floor_y + 1.828 * scale + 0.0395
    add_box(
        scene,
        f"{name}_lintel_course_joint",
        (jamb_out * 2.0, 0.011, 0.003),
        (cx, course_joint_y, front[2] + 0.022),
        yaw,
        mats["lintel_course_joint"],
        extras,
    )
    # Soffit under the accepted lintel face. Sit it on the underside of that face and bring the lower edge forward.
    soffit_y = floor_y + 1.828 * scale
    panel(
        "lintel_soffit",
        (cx - jamb_in + 0.028, soffit_y, cz),
        0,
        2,
        0.0,
        jamb_in * 2.0 - 0.056,
        0.150 * scale,
        0.206 * scale,
        (0.070, 0.056),
        proud_dir=-1.0,
        gap=0.010,
        proud=0.003,
        stone=mats["lintel_soffit"],
        joint=mats["lintel_soffit_joint"],
    )
    # Lower edge of the soffit, flush under the lintel face and inside the jambs.
    add_box(
        scene,
        f"{name}_lintel_soffit_edge",
        (jamb_in * 2.0 - 0.056, 0.010, 0.010),
        (cx, soffit_y + 0.001, front[2] + 0.018),
        yaw,
        mats["lintel_soffit"],
        extras,
    )
    # The visible band under the dentil shelf is the down-facing throat brick, which reads near black.
    # Cover only that band, in front of the deeper throat and behind the accepted soffit.
    under_front = cz + 0.108 * scale
    under_back = cz - 0.210 * scale
    add_box(
        scene,
        f"{name}_shelf_underside",
        (jamb_in * 2.0 - 0.12, 0.004, under_front - under_back),
        (cx, floor_y + 1.824 * scale, (under_front + under_back) / 2.0),
        yaw,
        mats["shelf_underside"],
        extras,
    )
    # Hearth shelf face and top lip. The shelf nose sits in front of the marble face at z = 0.16.
    shelf_front = world(0.0, 0.0, 0.236)[2]
    panel("sill", (cx - jamb_out, floor_y, shelf_front), 0, 1, 0.0, jamb_out * 2.0, 0.590 * scale, 0.792 * scale, (0.13, 0.058))
    panel("shelf_lip", (cx - jamb_out, floor_y + 0.730 * scale, cz), 0, 2, 0.0, jamb_out * 2.0, 0.020 * scale, 0.262 * scale, (0.13, 0.045))

    # Outer pilasters and the projecting plinth still read as plain marble slabs.
    pier_front = world(0.0, 0.0, 0.256)[2]
    panel("pier_l", (cx - outer, floor_y, pier_front), 0, 1, 0.0, outer - jamb_out + 0.01, 0.50 * scale, 2.10 * scale, (0.12, 0.11))
    panel("pier_r", (cx + jamb_out - 0.01, floor_y, pier_front), 0, 1, 0.0, outer - jamb_out + 0.01, 0.50 * scale, 2.10 * scale, (0.12, 0.11))
    plinth_front = world(0.0, 0.0, 0.414)[2]
    panel("plinth", (cx - outer, floor_y, plinth_front), 0, 1, 0.0, outer * 2.0, 0.28 * scale, 0.52 * scale, (0.20, 0.10))
    panel("base", (cx - outer, floor_y, plinth_front), 0, 1, 0.0, outer * 2.0, 0.0, 0.30 * scale, (0.22, 0.12))
    # Horizontal shelf tops still read as plain marble lips in front of the firebox floor.
    panel("shelf_top", (cx - 1.14 * scale, floor_y + 0.616 * scale, cz), 0, 2, 0.0, 2.28 * scale, 0.10 * scale, 0.230 * scale, (0.18, 0.08))
    panel("step_top", (cx - outer, floor_y + 0.504 * scale, cz), 0, 2, 0.0, outer * 2.0, 0.22 * scale, 0.328 * scale, (0.18, 0.07))
    panel("base_top", (cx - 1.63 * scale, floor_y + 0.298 * scale, cz), 0, 2, 0.0, 3.26 * scale, 0.30 * scale, 0.414 * scale, (0.20, 0.08))
    for side, sign in (("l", -1.0), ("r", 1.0)):
        panel(
            f"outer_{side}",
            (cx + sign * (outer + 0.004), floor_y, cz),
            2,
            1,
            -0.20 * scale,
            0.26 * scale,
            0.30 * scale,
            2.20 * scale,
            (0.12, 0.11),
            proud_dir=sign,
        )

    # Inner jamb reveals face the firebox. Keep them outside the brick lining.
    reveal_z0 = -0.42 * scale
    reveal_z1 = 0.175 * scale
    for side, sign in (("l", -1.0), ("r", 1.0)):
        face_x = cx + sign * (jamb_in - 0.002)
        origin = (face_x, floor_y, cz)
        panel(
            f"reveal_{side}",
            origin,
            2,
            1,
            reveal_z0,
            reveal_z1,
            sill_y1,
            lintel_y0,
            (0.11, 0.105),
            proud_dir=-sign,
        )


def add_fireplace(scene: Scene, mats: dict, name: str, center, floor_y: float, width: float, yaw: float = 0.0) -> None:
    extras = {"part": "fireplace", "dressed_trim": True}
    cx, cz = center
    scale = width / FIREPLACE_NATIVE[0]
    append_gltf(scene, QUATERNIUS / "fireplace", name, (cx, floor_y, cz), yaw, (scale, scale, scale))
    if name == "parlor_hearth":
        add_parlor_surround(scene, mats, name, cx, cz, floor_y, scale, yaw)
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
    if name == "parlor_hearth":
        # The marble ceiling sits above the dressing opening and reads as a black band.
        # Close that throat with brick, stopping behind the stone lintel lip.
        throat_y = floor_y + 1.879492 * scale
        back_top = y1 - 0.02
        rise = max(0.02, throat_y - back_top)
        add_box(scene, f"{name}_throat_back", (half_w * 1.85, rise + 0.012, 0.03), (cx, back_top + rise / 2.0, back + 0.03), yaw, brick, extras)
        add_box(scene, f"{name}_throat_side_l", (0.03, rise + 0.012, depth * 0.85), (cx - half_w * 0.92, back_top + rise / 2.0, mid_z), yaw, brick, extras)
        add_box(scene, f"{name}_throat_side_r", (0.03, rise + 0.012, depth * 0.85), (cx + half_w * 0.92, back_top + rise / 2.0, mid_z), yaw, brick, extras)
        soffit_h = 0.02
        soffit_back = back + 0.015
        soffit_front = cz + 0.145 * scale
        add_box(
            scene,
            f"{name}_throat",
            (half_w * 1.78, soffit_h, soffit_front - soffit_back),
            (cx, throat_y - soffit_h / 2.0 - 0.003, (soffit_back + soffit_front) / 2.0),
            yaw,
            brick,
            extras,
        )
        # The soot strip reads as a black band above the back brick. Cover it with brick.
        face_h = (throat_y - soffit_h - 0.003) - (y1 - 0.08)
        add_box(
            scene,
            f"{name}_throat_face",
            (half_w * 1.74, face_h, 0.012),
            (cx, (y1 - 0.08 + throat_y - soffit_h - 0.003) / 2.0, back + 0.068),
            yaw,
            brick,
            extras,
        )
    bed_y = y0 + 0.055
    add_box(scene, f"{name}_ash", (half_w * 1.45, 0.02, depth * 0.55), (cx, bed_y, mid_z), yaw, ash, extras)
    add_box(scene, f"{name}_coals", (half_w * 1.35, 0.04, depth * 0.48), (cx, bed_y + 0.02, mid_z + 0.01), yaw, coal, extras)
    if name == "parlor_hearth":
        # Ash, coal, and the thin firebox floor read as flat tan. Lay brick with courses that show.
        def add_brick_floor(part, size, position):
            arrays = box_arrays(*size, tile=0.22)
            positions, normals = transform(arrays[0], arrays[1], position, yaw)
            scene.add_mesh(part, positions, normals, arrays[2], arrays[3], brick, extras)

        add_brick_floor(
            f"{name}_hearth_floor",
            (half_w * 1.72, 0.034, depth * 0.56),
            (cx, bed_y + 0.026, mid_z),
        )
        # Front lip under the grate, kept below the grate and short of the stone surround.
        lip_back = mid_z + depth * 0.27
        lip_front = front - 0.012
        add_brick_floor(
            f"{name}_hearth_lip",
            (half_w * 1.78, 0.006, lip_front - lip_back),
            (cx, y0 + 0.033, (lip_back + lip_front) / 2.0),
        )
    # Iron basket and andirons sit in front of the logs.
    if name == "parlor_hearth":
        # Flat boxes read as unlit black slabs. Chamfered wrought iron keeps a visible edge.
        iron = mats["parlor_iron"]
        add_chamfered_box(scene, f"{name}_grate", (half_w * 1.42, 0.016, depth * 0.58), (cx, y0 + 0.045, mid_z + 0.02), yaw, iron, extras, chamfer=0.003)
        for side, dx in (("l", -half_w * 0.62), ("r", half_w * 0.62)):
            add_chamfered_box(scene, f"{name}_andiron_{side}", (0.028, 0.24, 0.028), (cx + dx, y0 + 0.15, front - 0.06), yaw, iron, extras, chamfer=0.005)
            add_chamfered_box(scene, f"{name}_finial_{side}", (0.046, 0.03, 0.046), (cx + dx, y0 + 0.28, front - 0.06), yaw, iron, extras, chamfer=0.006)
        for i, dx in enumerate((-0.16, -0.055, 0.055, 0.16)):
            add_chamfered_box(scene, f"{name}_bar_{i}", (0.014, 0.09, 0.014), (cx + dx * (width / 1.42), y0 + 0.085, front - 0.045), yaw, iron, extras, chamfer=0.003)
    else:
        add_box(scene, f"{name}_grate", (half_w * 1.42, 0.016, depth * 0.58), (cx, y0 + 0.045, mid_z + 0.02), yaw, metal, extras)
        for side, dx in (("l", -half_w * 0.62), ("r", half_w * 0.62)):
            add_box(scene, f"{name}_andiron_{side}", (0.028, 0.24, 0.028), (cx + dx, y0 + 0.15, front - 0.06), yaw, metal, extras)
            add_box(scene, f"{name}_finial_{side}", (0.046, 0.03, 0.046), (cx + dx, y0 + 0.28, front - 0.06), yaw, metal, extras)
        for i, dx in enumerate((-0.16, -0.055, 0.055, 0.16)):
            add_box(scene, f"{name}_bar_{i}", (0.014, 0.09, 0.014), (cx + dx * (width / 1.42), y0 + 0.085, front - 0.045), yaw, metal, extras)
    # Thick bark logs with pale cut ends, stacked so they fill the opening.
    size = width / 1.42
    log_r = 0.050 * size
    if name == "parlor_hearth":
        # Separate round billets, crossed so the cut ends and curved sides read from the room.
        logs = (
            (-0.07, log_r * 1.10, -depth * 0.14, 112, 90, half_w * 0.86, 1.04),
            (0.03, log_r * 1.16, -depth * 0.18, 24, 90, half_w * 0.68, 1.00),
            (0.07, log_r * 2.30, -depth * 0.12, 58, 90, half_w * 0.80, 0.96),
            (-0.02, log_r * 3.05, -depth * 0.16, 96, 86, half_w * 0.78, 0.88),
        )
    else:
        logs = (
            (0.00, log_r * 1.20, -depth * 0.08, 90, 90, half_w * 1.72, 1.05),
            (-0.02 * size, log_r * 2.45, depth * 0.06, 78, 88, half_w * 1.55, 0.96),
            (0.03 * size, log_r * 3.55, -depth * 0.01, 100, 78, half_w * 1.32, 0.84),
        )
    for i, (dx, lift, dz, log_yaw, pitch, length, radius_scale) in enumerate(logs):
        place_log = add_parlor_fire_log if name == "parlor_hearth" else add_fire_log
        place_log(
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
    if name == "parlor_hearth":
        # Flame tongues rise from the top of the log pile, not as a sheet across the logs.
        flames = parlor_flame_materials(scene)
        def log_seat(x: float) -> tuple[float, float]:
            crest = bed_y
            face = mid_z
            for dx, lift, dz, log_yaw, pitch, length, radius_scale in logs:
                axis = log_axis(log_yaw, pitch)
                radius = log_r * radius_scale
                t = 0.0 if abs(axis[0]) < 1e-4 else (x - (cx + dx)) / axis[0]
                t = max(-length / 2.0, min(length / 2.0, t))
                axis_y = bed_y + 0.03 + lift + axis[1] * t
                axis_z = mid_z + dz + axis[2] * t
                top = axis_y + radius
                if top > crest:
                    crest = top
                    face = axis_z + radius * 0.78
            return crest, face

        # dx, width, height, sprite, yaw offset, mirrored
        # Each tongue sits on the local log crest and rises into the opening.
        cards = (
            (-0.20, 0.11, 0.28, 4, 7.0, False),
            (-0.09, 0.12, 0.32, 5, -4.0, True),
            (0.02, 0.12, 0.30, 4, 3.0, False),
            (0.13, 0.11, 0.26, 5, -6.0, True),
            (-0.01, 0.10, 0.22, 4, 9.0, True),
            (0.21, 0.10, 0.24, 5, -8.0, False),
        )
        for i, (dx, card_w, card_h, flame, yaw_off, flip) in enumerate(cards):
            crest, face = log_seat(cx + dx)
            base = crest - 0.13
            # Keep the pointed tips below the surround lintel.
            card_h = min(card_h, max(0.12, 3.90 - base))
            add_flame_card(
                scene,
                f"{name}_flame_{i}",
                card_w,
                card_h,
                (cx + dx, base, min(front - 0.07, face + 0.02)),
                yaw + yaw_off,
                flames[flame],
                extras,
                flip,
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
            # Default lays the volume on its side. cover_up turns a board toward the ceiling.
            if item.get("cover_up"):
                half = yaw / 2
                qz = (0.0, 0.0, 0.7071067811865476, 0.7071067811865476)
                qy = (0.0, math.sin(half), 0.0, math.cos(half))
                rotation = [
                    qy[3] * qz[0] + qy[0] * qz[3] + qy[1] * qz[2] - qy[2] * qz[1],
                    qy[3] * qz[1] - qy[0] * qz[2] + qy[1] * qz[3] + qy[2] * qz[0],
                    qy[3] * qz[2] + qy[0] * qz[1] - qy[1] * qz[0] + qy[2] * qz[3],
                    qy[3] * qz[3] - qy[0] * qz[0] - qy[1] * qz[1] - qy[2] * qz[2],
                ]
                lift = 0.02 * scale
            else:
                rotation = [0.7071067811865476, 0.0, 0.0, 0.7071067811865476]
                lift = 0.02 * scale
            node = {
                "name": f"{item['name']}_{n}",
                "mesh": meshes[index],
                "translation": [px, origin[1] + lift, pz],
                "rotation": rotation,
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


PARLOR_WALLS = {
    "wall_parlor_west",
    "wall_parlor_east",
    "wall_parlor_back",
    "wall_parlor_front_l",
    "wall_parlor_front_r",
}
PARLOR_PLASTER_TILE = 2.4


def decode_rgb(path: Path) -> tuple[bytes, int, int]:
    probe = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    width, height = (int(part) for part in probe.split(","))
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]
    )
    if len(raw) != width * height * 3:
        raise RuntimeError(f"could not decode {path}")
    return raw, width, height


def png_rgb(rgb: bytes, width: int, height: int) -> bytes:
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    rows = b"".join(b"\x00" + rgb[y * width * 3 : (y + 1) * width * 3] for y in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")


def seam_columns(normal: bytes, width: int, height: int) -> list[bool]:
    """Mark the panel joints in Plastered Wall 02. Those grooves read as hard seams."""
    scores = []
    step = 2
    samples = len(range(0, height, step))
    for x in range(width):
        total = 0
        for y in range(0, height, step):
            total += abs(normal[(y * width + x) * 3] - 128)
        scores.append(total / samples)
    mean = sum(scores) / width
    marked = [score > max(22.0, mean * 2.2) for score in scores]
    cleaned = marked[:]
    radius = 7
    for x, flag in enumerate(marked):
        if not flag:
            continue
        for col in range(max(0, x - radius), min(width, x + radius + 1)):
            cleaned[col] = True
    return cleaned


def soften_seams(rgb: bytes, width: int, height: int, marked: list[bool]) -> bytes:
    src = rgb
    out = bytearray(rgb)
    for y in range(height):
        for x in range(width):
            if not marked[x]:
                continue
            left = x
            while left > 0 and marked[left]:
                left -= 1
            right = x
            while right < width - 1 and marked[right]:
                right += 1
            if marked[left]:
                left = right
            if marked[right]:
                right = left
            span = max(1, right - left)
            t = (x - left) / span
            dst = (y * width + x) * 3
            src_l = (y * width + left) * 3
            src_r = (y * width + right) * 3
            for k in range(3):
                out[dst + k] = int(src[src_l + k] * (1 - t) + src[src_r + k] * t)
    return bytes(out)


def parlor_plaster_material(scene: Scene) -> int:
    """Plastered Wall 02 with its panel joints softened, for the 221B parlor walls."""
    folder = TEX / "plastered_wall_02"
    diffuse, width, height = decode_rgb(folder / "diff.jpg")
    normal, nor_w, nor_h = decode_rgb(folder / "nor.jpg")
    if (nor_w, nor_h) != (width, height):
        raise RuntimeError("plaster maps differ in size")
    marked = seam_columns(normal, width, height)
    diffuse = soften_seams(diffuse, width, height, marked)
    normal = soften_seams(normal, width, height, marked)
    diff_tex = scene.texture_bytes("parlor_plaster_diff", "parlor_plaster_diff", png_rgb(diffuse, width, height), "image/png")
    nor_tex = scene.texture_bytes("parlor_plaster_nor", "parlor_plaster_nor", png_rgb(normal, width, height), "image/png")
    return scene.material_pbr(
        "parlor_plaster",
        (0.92, 0.86, 0.76),
        texture=diff_tex,
        normal=nor_tex,
        roughness=0.92,
        double_sided=True,
    )


def world_wall_uvs(positions, normals, tile: float, origin) -> list[float]:
    """Map a wall from world position so neighboring plaster pieces share one grain."""
    ox, oy, oz = origin
    uvs = []
    for i in range(0, len(positions), 3):
        x = positions[i] + ox
        y = positions[i + 1] + oy
        z = positions[i + 2] + oz
        nx, ny, nz = normals[i], normals[i + 1], normals[i + 2]
        if abs(nx) >= abs(ny) and abs(nx) >= abs(nz):
            u, v = z / tile, y / tile
        elif abs(nz) >= abs(ny):
            u, v = x / tile, y / tile
        else:
            u, v = x / tile, z / tile
        uvs.extend((u, v))
    return uvs


BAKER_LAMP_CUBES = {
    "light_ceiling_parlor",
    "light_floor_street",
    "light_floor_street_far",
    "light_floor_hall",
    "prop_gas_lamp_parlor",
}


def add_baker_piece(scene: Scene, name: str, kind: str, size, pos, yaw: float, material: int, extras=None, tile=0.35, uvs=None) -> None:
    if kind == "cylinder":
        arrays = cylinder_arrays(size[0], size[1], segments=16)
    else:
        arrays = box_arrays(*size, tile=tile)
    positions, normals = transform(arrays[0], arrays[1], pos, yaw)
    scene.add_mesh(name, positions, normals, uvs if uvs is not None else arrays[2], arrays[3], material, extras)


def baker_light_extras(module_id: str, kind: str, intensity: float, distance: float) -> dict:
    return {
        "module_id": module_id,
        "editable": True,
        "role": "blocking",
        "part": "light",
        "kind": "light",
        "light_kind": kind,
        "intensity": intensity,
        "distance": distance,
        "color": [1.0, 0.82, 0.48],
    }


def add_wall_lantern(scene: Scene, name: str, pos, yaw: float, mats: dict, extras: dict) -> None:
    """Brass wall lantern about 0.42 m tall. Local +Z faces out from the wall."""
    x, y, z = pos
    rad = math.radians(yaw)
    ox, oz = math.sin(rad), math.cos(rad)

    def along(dist):
        return (x + ox * dist, z + oz * dist)

    add_baker_piece(scene, f"{name}_plate", "box", (0.14, 0.34, 0.025), (x, y, z), yaw, mats["brass"])
    ax, az = along(0.08)
    add_baker_piece(scene, f"{name}_arm", "box", (0.035, 0.035, 0.14), (ax, y + 0.10, az), yaw, mats["brass"])
    gx, gz = along(0.18)
    add_baker_piece(scene, f"{name}_hood", "cylinder", (0.11, 0.035), (gx, y + 0.20, gz), yaw, mats["brass"])
    add_baker_piece(scene, f"{name}_cup", "cylinder", (0.09, 0.03), (gx, y - 0.16, gz), yaw, mats["brass"])
    add_baker_piece(
        scene,
        name,
        "cylinder",
        (0.075, 0.30),
        (gx, y + 0.02, gz),
        yaw,
        mats["lamp_glass"],
        extras,
    )
    for i, (sx, sz) in enumerate(((-0.07, -0.07), (0.07, -0.07), (-0.07, 0.07), (0.07, 0.07))):
        # Corner posts in lantern space, then rotated by yaw.
        px = gx + sx * math.cos(rad) + sz * math.sin(rad)
        pz = gz - sx * math.sin(rad) + sz * math.cos(rad)
        add_baker_piece(scene, f"{name}_post_{i}", "box", (0.012, 0.30, 0.012), (px, y + 0.02, pz), yaw, mats["brass"])


def add_ceiling_lamp(scene: Scene, name: str, ceiling_y: float, x: float, z: float, mats: dict, extras: dict) -> None:
    add_baker_piece(scene, f"{name}_rose", "cylinder", (0.11, 0.03), (x, ceiling_y - 0.02, z), 0, mats["brass"])
    add_baker_piece(scene, f"{name}_stem", "cylinder", (0.016, 0.36), (x, ceiling_y - 0.21, z), 0, mats["brass"])
    add_baker_piece(scene, f"{name}_cap", "cylinder", (0.20, 0.04), (x, ceiling_y - 0.41, z), 0, mats["brass"])
    add_baker_piece(
        scene,
        name,
        "cylinder",
        (0.18, 0.16),
        (x, ceiling_y - 0.51, z),
        0,
        mats["lamp_glass"],
        extras,
    )
    add_baker_piece(scene, f"{name}_rim", "cylinder", (0.21, 0.03), (x, ceiling_y - 0.60, z), 0, mats["brass"])


def add_baker_lamps(scene: Scene, mats: dict) -> None:
    """Replace the 221B lamp cubes with fixtures that carry the room lights."""
    mats["lamp_glass"] = scene.material_pbr(
        "lamp_glass",
        (0.96, 0.74, 0.38),
        roughness=0.22,
        emissive=(0.72, 0.44, 0.16),
        double_sided=True,
    )
    # The layout back wall stops at the dado, so the plaster above it is open to the dark background.
    upper_size = (7.2, 2.16, 0.16)
    upper_pos = (0.0, 5.02, -10.3)
    upper_arrays = box_arrays(*upper_size, tile=PARLOR_PLASTER_TILE)
    add_baker_piece(
        scene,
        "wall_parlor_back_upper",
        "box",
        upper_size,
        upper_pos,
        0,
        mats["parlor_plaster"],
        {"part": "wall", "dressed_trim": True, "module_id": "wall_parlor_back"},
        tile=PARLOR_PLASTER_TILE,
        uvs=world_wall_uvs(upper_arrays[0], upper_arrays[1], PARLOR_PLASTER_TILE, upper_pos),
    )
    # Doorway lanterns sit on the facade, clear of the open leaf and the steps.
    add_wall_lantern(
        scene,
        "light_floor_street",
        (-0.92, 2.12, 2.60),
        0,
        mats,
        baker_light_extras("light_floor_street", "window", 1.7, 6.0),
    )
    add_wall_lantern(
        scene,
        "light_floor_street_far",
        (0.92, 2.12, 2.60),
        0,
        mats,
        baker_light_extras("light_floor_street_far", "window", 1.7, 6.0),
    )
    # Hall sconces light the passage walls at standing height.
    add_wall_lantern(
        scene,
        "light_floor_hall",
        (-1.90, 2.12, -0.35),
        90,
        mats,
        baker_light_extras("light_floor_hall", "window", 1.55, 6.0),
    )
    add_wall_lantern(
        scene,
        "light_hall_east",
        (1.90, 2.12, 0.55),
        -90,
        mats,
        baker_light_extras("light_hall_east", "window", 1.45, 5.5),
    )
    # Landing lantern faces the stair head, below the parlor door lintel.
    add_wall_lantern(
        scene,
        "light_landing",
        (-1.15, 4.18, -4.28),
        180,
        mats,
        baker_light_extras("light_landing", "window", 1.9, 6.5),
    )
    # Upper-wall sconces light the parlor plaster without washing the nearby faces.
    add_wall_lantern(
        scene,
        "light_parlor_west",
        (-3.50, 5.22, -7.2),
        90,
        mats,
        baker_light_extras("light_parlor_west", "window", 2.1, 7.0),
    )
    add_wall_lantern(
        scene,
        "light_parlor_east",
        (3.50, 5.22, -7.0),
        -90,
        mats,
        baker_light_extras("light_parlor_east", "window", 2.1, 7.0),
    )
    add_wall_lantern(
        scene,
        "light_parlor_east_back",
        (3.50, 5.22, -9.3),
        -90,
        mats,
        baker_light_extras("light_parlor_east_back", "window", 1.9, 6.5),
    )
    add_wall_lantern(
        scene,
        "light_parlor_west_hearth",
        (-3.50, 5.18, -8.8),
        90,
        mats,
        baker_light_extras("light_parlor_west_hearth", "window", 1.9, 6.5),
    )
    add_ceiling_lamp(
        scene,
        "light_ceiling_parlor",
        6.10,
        0.0,
        -7.2,
        mats,
        baker_light_extras("light_ceiling_parlor", "ceiling", 4.6, 10.0),
    )
    # Bookcase lamp replaces the pale cube that sat above the shelf.
    append_gltf(
        scene,
        MODELS / "vintage_oil_lamp",
        "prop_gas_lamp_parlor",
        (2.52, 4.18, -6.42),
        0,
        (0.42, 0.42, 0.42),
    )
    scene.add_empty(
        "light_bookcase",
        (2.52, 4.42, -6.42),
        baker_light_extras("prop_gas_lamp_parlor", "window", 1.7, 5.5),
    )


def dress(slug: str) -> None:
    layout = json.loads((ROOT / "source" / "layouts" / f"{slug}.json").read_text())
    scene = Scene(layout["id"])
    mats = build_materials(scene)
    if slug == "baker_street_221b":
        mats["parlor_plaster"] = parlor_plaster_material(scene)
    hidden = HIDE[slug]
    for module in layout["modules"]:
        if module["id"] in hidden:
            continue
        if slug == "baker_street_221b" and module["id"] in BAKER_LAMP_CUBES:
            continue
        if module.get("part") == "step" and str(module["id"]).startswith("stair"):
            continue
        kind = module.get("kind", "box")
        size = module.get("size", [1, 1, 1])
        if kind == "cylinder":
            arrays = cylinder_arrays(module.get("radius", size[0] / 2), module.get("height", size[1]))
        else:
            key_now = material_key(module)
            parlor_wall = slug == "baker_street_221b" and module["id"] in PARLOR_WALLS
            if parlor_wall:
                tile = PARLOR_PLASTER_TILE
            else:
                tile = 0.7 if key_now == "plaster" else 1.05 if key_now == "ashlar" else 1.6
            arrays = box_arrays(*size, tile=tile)
            if parlor_wall:
                arrays = (
                    arrays[0],
                    arrays[1],
                    world_wall_uvs(arrays[0], arrays[1], PARLOR_PLASTER_TILE, module["position"]),
                    arrays[3],
                )
        positions, normals = transform(arrays[0], arrays[1], module["position"], module.get("yaw", 0))
        key = material_key(module)
        if slug == "baker_street_221b" and module["id"] in PARLOR_WALLS:
            key = "parlor_plaster"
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
        add_fireplace(scene, mats, "shop_hearth", (-2.2, hearth_center_z(-2.51, 1.42)), 0.0, 1.42, 0.0)
    elif slug == "baker_street_221b":
        add_fireplace(scene, mats, "parlor_hearth", (-2.3, hearth_center_z(-10.22, 1.88)), 2.90, 1.88, 0.0)
        add_baker_lamps(scene, mats)
    elif slug == "scotland_yard":
        add_yard_masonry(scene, layout["modules"], mats)
    for item in PLACEMENTS[slug]:
        if "books" in item:
            place_books(scene, item)
        else:
            append_gltf(scene, model_folder(item), item["name"], item["pos"], item["yaw"], item["scale"])
    if slug == "baker_street_221b":
        # CoffeeTable_01 ships black vertex colors, which hide its texture in the viewer.
        dress_prop_wood(scene, "parlor_tea_table", mats["wood"])
        # The wall table by the bookcase is the school-desk mesh: wood top, dark metal legs.
        dress_prop_wood(scene, "parlor_desk", mats["wood"])
        # Sofa_01 ships a pale gray cloth that reads as a flat panel in the parlor.
        dress_prop_material(scene, "parlor_sofa", mats["leather"])
        # ArmChair_01 ships a pale gray cloth on the back and seat.
        dress_armchair_upholstery(scene, "parlor_armchair", mats["leather"])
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
