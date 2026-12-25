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
        "hat_rack",
        "ledger_stack",
        "yard_gate_pier_l",
        "yard_gate_pier_r",
        "yard_gate_lintel",
        "yard_name_block",
        "prop_yard_sign",
        "notice_board",
        "light_floor_yard",
        "light_passage_floor",
        "light_floor_alley",
        "light_ceiling_duty",
        "light_floor_street",
        "light_floor_street_far",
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
        {"books": (1, 4, 8, 13, 16), "name": "tea_books", "pos": (-0.34, 3.36, -8.42), "yaw": 198, "gap": 0.008, "lean": 6, "scale": 1.18},
        {"books": (2, 7, 11, 15, 19), "name": "parlor_shelf_books", "pos": (2.58, 3.62, -6.52), "yaw": -90, "gap": 0.007, "lean": -5, "scale": 1.08},
        {"books": (18,), "name": "tea_flat_book", "pos": (0.02, 3.36, -8.58), "yaw": 80, "gap": 0.0, "lean": 0, "scale": 1.0, "flat": True},
        {"model": "mantel_clock_01", "name": "mantel_clock", "pos": (-2.30, 4.52, -9.85), "yaw": 0, "scale": (1, 1, 1)},
        {"model": "vintage_oil_lamp", "name": "parlor_lamp", "pos": (2.55, 3.55, -6.5), "yaw": 0, "scale": (0.7, 0.7, 0.7)},
        {"model": "painted_wooden_cabinet", "name": "parlor_cabinet", "pos": (-2.95, 3.28, -6.15), "yaw": 90, "scale": (1, 1, 1)},
    ],
    "scotland_yard": [
        {"model": "wooden_table_02", "name": "duty_desk_mesh", "pos": (1.32, 0.0, 6.15), "yaw": 0, "scale": (1.40, 0.975, 0.96)},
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
    # The hall's right wall faces away from the key light. A little emit lets the brick read.
    mats["hall_brick"] = scene.material_pbr("hall_brick", (1.05, 0.92, 0.82), texture=brick[0], normal=brick[1], rough_tex=brick[2], roughness=1, emissive=(0.28, 0.16, 0.10), emissive_texture=brick[0], double_sided=True)
    mats["hall_mortar"] = scene.material_pbr("hall_mortar", (0.42, 0.34, 0.28), roughness=0.96, emissive=(0.10, 0.07, 0.05), double_sided=True)
    # Inner face of the back-door right jamb turns away from the key and the camera fill.
    mats["hall_wood"] = scene.material_pbr("hall_wood", (1, 1, 1), texture=wood[0], normal=wood[1], rough_tex=wood[2], roughness=1, emissive=(0.20, 0.12, 0.06), emissive_texture=wood[0], double_sided=True)
    # Swung-leaf relief only. The recess sits back, and the edge faces the hall camera.
    mats["leaf_panel"] = scene.material_pbr("leaf_panel", (0.62, 0.50, 0.38), texture=wood[0], normal=wood[1], rough_tex=wood[2], roughness=1, emissive=(0.08, 0.045, 0.022), emissive_texture=wood[0], double_sided=True)
    mats["leaf_groove"] = scene.material_pbr("leaf_groove", (0.22, 0.13, 0.07), texture=wood[0], roughness=1, emissive=(0.035, 0.02, 0.01), emissive_texture=wood[0], double_sided=True)
    mats["leaf_edge"] = scene.material_pbr("leaf_edge", (1, 1, 1), texture=wood[0], normal=wood[1], rough_tex=wood[2], roughness=1, emissive=(0.34, 0.20, 0.10), emissive_texture=wood[0], double_sided=True)
    mats["leaf_brass"] = scene.material_pbr("leaf_brass", (0.86, 0.66, 0.28), metallic=0.68, roughness=0.30, emissive=(0.16, 0.10, 0.03), double_sided=True)
    mats["leaf_brass_edge"] = scene.material_pbr("leaf_brass_edge", (0.48, 0.32, 0.12), metallic=0.58, roughness=0.40, emissive=(0.07, 0.042, 0.012), double_sided=True)
    mats["leaf_handle_shadow"] = scene.material_pbr("leaf_handle_shadow", (0.12, 0.07, 0.03), roughness=1, emissive=(0.018, 0.01, 0.004), double_sided=True)
    # The yard wall edge beside that jamb also turns away from the key. Light only that return.
    mats["yard_edge_brick"] = scene.material_pbr("yard_edge_brick", (1.05, 0.94, 0.84), texture=brick[0], normal=brick[1], rough_tex=brick[2], roughness=1, emissive=(1.15, 0.68, 0.42), emissive_texture=brick[0], double_sided=True)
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
    leaf_pos = (px, py - sy / 2.0, pz)
    leaf_yaw = yaw
    frame = module
    if module["id"] == "back_door":
        # The layout leaf is parked open beside the opening. The frame stays in the wall gap.
        frame = dict(module)
        frame["position"] = [0.25, py, -7.50]
        frame["yaw"] = 0
        yaw = 0
        px, py, pz = frame["position"]
    elif module["id"] == "study_door":
        # The layout leaf stands edge-on, so its head reads as a cube on the near lintel
        # and the hall opens past it into the void. Face the leaf across the far end.
        frame = dict(module)
        # Sit the leaf and casing in front of the far-wall courses so the frame reads.
        frame["position"] = [0.20, py, -10.78]
        frame["yaw"] = 0
        yaw = 0
        px, py, pz = frame["position"]
        leaf_pos = (px, py - sy / 2.0, pz)
        leaf_yaw = 0
    append_gltf(
        scene,
        QUATERNIUS / "door_paneled",
        module["id"],
        leaf_pos,
        leaf_yaw,
        scale,
    )
    extras = {"module_id": module["id"], "part": "door_frame", "dressed_trim": True}
    frame_z = max(0.14, sz * 2.2)
    jamb_w = 0.10
    if module["id"] == "study_door":
        # A deeper casing so the far door reads as a framed wood door from the hall.
        frame_z = 0.18
        jamb_w = 0.12
    elif module["id"] == "hat_rack":
        # The gap beside the far door is only about 0.36 m. A thin frame keeps the leaf visible.
        frame_z = 0.16
        jamb_w = 0.045
    for side, x in (("l", -sx / 2 - jamb_w / 2.0 - 0.005), ("r", sx / 2 + jamb_w / 2.0 + 0.005)):
        add_box(scene, f"{module['id']}_jamb_{side}", (jamb_w, sy + 0.14, frame_z), module_point(frame, (x, 0.03, 0)), yaw, wood, extras)
    head_h = 0.12 if module["id"] in ("study_door", "hat_rack") else 0.11
    head_y = sy / 2 + (0.06 if module["id"] in ("study_door", "hat_rack") else 0.055)
    add_box(scene, f"{module['id']}_head", (sx + jamb_w * 2.0 + 0.02, head_h, frame_z), module_point(frame, (0, head_y, 0)), yaw, wood, extras)
    add_box(scene, f"{module['id']}_threshold", (sx + 0.16, 0.04, frame_z * 0.7), module_point(frame, (0, -sy / 2 + 0.01, 0)), yaw, wood, extras)
    if module["id"] == "study_door":
        # Outer casing stands proud of the jambs and catches the hall light.
        case_z = frame_z + 0.04
        for side, x in (("l", -sx / 2 - jamb_w - 0.04), ("r", sx / 2 + jamb_w + 0.04)):
            add_box(scene, f"study_door_case_{side}", (0.06, sy + 0.28, case_z), module_point(frame, (x, 0.06, 0.02)), yaw, wood, extras)
        add_box(scene, "study_door_case_head", (sx + jamb_w * 2.0 + 0.16, 0.07, case_z), module_point(frame, (0, sy / 2 + 0.16, 0.02)), yaw, wood, extras)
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


def add_fireplace(scene: Scene, mats: dict, name: str, center, floor_y: float, width: float, yaw: float = 0.0) -> None:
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


def add_duty_desk_drawers(scene: Scene, mats: dict) -> None:
    """Drawer pedestal and modesty panel under the Yard duty desk.

    The table mesh supplies the wood top and legs. These pieces sit inside
    that footprint and face the gate, so the desk reads as a writing desk.
    """
    extras = {"part": "prop", "dressed_prop": True, "module_id": "duty_desk"}
    wood, brass = mats["wood"], mats["brass"]
    cx, cz = 1.32, 6.15
    front = cz + 0.30
    add_box(scene, "duty_desk_pedestal", (0.46, 0.62, 0.50), (cx + 0.42, 0.33, cz + 0.01), 0, wood, extras)
    for i, y in enumerate((0.17, 0.35, 0.53)):
        add_box(scene, f"duty_desk_drawer_{i}", (0.40, 0.145, 0.028), (cx + 0.42, y, front), 0, wood, extras)
        add_box(scene, f"duty_desk_pull_{i}", (0.09, 0.016, 0.018), (cx + 0.42, y, front + 0.02), 0, brass, extras)
    add_box(scene, "duty_desk_modesty", (0.70, 0.46, 0.028), (cx - 0.30, 0.40, front - 0.01), 0, wood, extras)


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
    # Proud coursed stones, same bond as the piers, so the gate view reads block joints.
    add_box(scene, "yard_gate_lintel_mass", (sx, sy, sz - 0.08), (lx, ly, lz), 0, mortar, extras)
    rows = 3
    course_h = sy / rows
    block_w = 0.36
    proud = 0.08
    for row in range(rows):
        cy = ly - sy / 2.0 + course_h * (row + 0.5)
        shift = 0.0 if row % 2 == 0 else block_w * 0.5
        for face_i, face_sign in enumerate((-1, 1)):
            cursor = -sx / 2.0 - shift
            index = 0
            while cursor < sx / 2.0 - 0.02:
                a0 = max(-sx / 2.0, cursor)
                a1 = min(sx / 2.0, cursor + block_w)
                cursor += block_w
                span = a1 - a0 - 0.045
                if span < 0.08:
                    continue
                add_box(
                    scene,
                    f"yard_gate_lintel_block_{row}_{face_i}_{index}",
                    (span, course_h - 0.035, proud),
                    (lx + (a0 + a1) / 2.0, cy, lz + face_sign * (sz / 2.0 + proud / 2.0 - 0.02)),
                    0,
                    stone,
                    extras,
                )
                index += 1
    add_box(scene, "yard_gate_cornice", (sx + 0.16, 0.08, sz + 0.10), (lx, ly + sy / 2.0 + 0.05, lz), 0, stone, extras)
    add_box(scene, "yard_gate_hood", (sx + 0.04, 0.04, sz + 0.04), (lx, ly - sy / 2.0 - 0.03, lz), 0, stone, extras)
    # Name plate and sign were plain ashlar slabs hanging in the opening. Course them with the same stone.
    for plate_id, rows_n, block in (("yard_name_block", 2, 0.34), ("prop_yard_sign", 2, 0.30)):
        plate = by_id[plate_id]
        px, py, pz = plate["position"]
        pw, ph, pd = plate["size"]
        add_box(scene, f"{plate_id}_mass", (pw, ph, pd), (px, py, pz), 0, mortar, extras)
        course = ph / rows_n
        for row in range(rows_n):
            cy = py - ph / 2.0 + course * (row + 0.5)
            shift = 0.0 if row % 2 == 0 else block * 0.5
            cursor = -pw / 2.0 - shift
            index = 0
            while cursor < pw / 2.0 - 0.02:
                a0 = max(-pw / 2.0, cursor)
                a1 = min(pw / 2.0, cursor + block)
                cursor += block
                span = a1 - a0 - 0.03
                if span < 0.06:
                    continue
                add_box(
                    scene,
                    f"{plate_id}_block_{row}_{index}",
                    (span, course - 0.03, pd + 0.04),
                    (px + (a0 + a1) / 2.0, cy, pz),
                    0,
                    stone,
                    extras,
                )
                index += 1
    # Yard lamp stays beside the back door, clear of Clara and the open leaf.
    lamp_x, lamp_z = -0.78, -7.18
    add_box(scene, "yard_door_lamp_bracket", (0.05, 0.05, 0.24), (lamp_x, 2.32, lamp_z + 0.06), 0, mats["metal"], extras)
    add_box(scene, "yard_door_lamp_backplate", (0.14, 0.18, 0.03), (lamp_x, 2.30, -7.38), 0, mats["metal"], extras)
    append_gltf(scene, MODELS / "vintage_oil_lamp", "yard_door_lamp", (lamp_x, 1.78, lamp_z), 0, (0.72, 0.72, 0.72))
    # Remaining pale light cubes sat in the gate passage and the inner doorway. Mount real lamps on the walls.
    add_box(scene, "duty_lamp_bracket", (0.22, 0.04, 0.04), (-1.96, 2.28, 6.35), 0, mats["metal"], extras)
    add_box(scene, "duty_lamp_backplate", (0.03, 0.16, 0.12), (-2.10, 2.26, 6.35), 0, mats["metal"], extras)
    append_gltf(scene, MODELS / "vintage_oil_lamp", "duty_wall_lamp", (-1.88, 1.74, 6.35), 90, (0.62, 0.62, 0.62))
    add_box(scene, "alley_lamp_bracket", (0.22, 0.04, 0.04), (-0.86, 2.28, 0.25), 0, mats["metal"], extras)
    add_box(scene, "alley_lamp_backplate", (0.03, 0.16, 0.12), (-1.00, 2.26, 0.25), 0, mats["metal"], extras)
    append_gltf(scene, MODELS / "vintage_oil_lamp", "alley_wall_lamp", (-0.78, 1.74, 0.25), 90, (0.62, 0.62, 0.62))
    add_box(scene, "passage_lamp_bracket", (0.22, 0.04, 0.04), (-0.68, 2.26, -9.05), 0, mats["metal"], extras)
    add_box(scene, "passage_lamp_backplate", (0.03, 0.16, 0.12), (-0.82, 2.24, -9.05), 0, mats["metal"], extras)
    append_gltf(scene, MODELS / "vintage_oil_lamp", "passage_wall_lamp", (-0.60, 1.72, -9.05), 90, (0.58, 0.58, 0.58))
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
            # Hall face of the right passage wall stops before the side door so those courses do not cover the leaf.
            hall_cut = wall_id == "passage_east" and sign < 0
            if hall_cut:
                openings.append((0.0, 1.10, base, top))
            bed_h = sy - 0.04
            if along_z:
                bed_len = length - 0.02
                bed_z = pz
                if hall_cut:
                    bed_len = length - 1.12
                    bed_z = pz + 0.55
                add_box(scene, f"{wall_id}_bed_{side}", (0.028, bed_h, bed_len), (face - sign * 0.018, base + bed_h / 2.0, bed_z), 0, mortar, extras)
            else:
                add_box(scene, f"{wall_id}_bed_{side}", (length - 0.02, bed_h, 0.028), (px, base + bed_h / 2.0, face - sign * 0.018), 0, mortar, extras)
            _course_face(
                scene, f"{wall_id}_stone_{side}", along_z, face, origin, length,
                base + 0.02, base + dado_h, 0.48, 0.22, 0.07, lower_mat, openings, extras,
            )
            if sy > 1.55:
                rail_y = base + dado_h + 0.03
                if along_z:
                    rail_len = length - 0.02
                    rail_z = pz
                    if hall_cut:
                        rail_len = length - 1.12
                        rail_z = pz + 0.55
                    add_box(scene, f"{wall_id}_rail_{side}", (0.09, 0.08, rail_len), (face + sign * 0.01, rail_y, rail_z), 0, stone, extras)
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


def add_back_door_closure(scene: Scene, mats: dict) -> None:
    """Close the Lestrade back doorway so the hall beyond reads as a room.

    The back-wall gap above the door head is filled with brick, the hall gets a
    ceiling, and the far end is a plaster wall with the study door set into it.
    The swung back-door leaf, lamps, and duty desk stay where they are.
    """
    extras = {"part": "masonry", "dressed_trim": True}
    brick, mortar, stone, plaster = mats["brick"], mats["mortar"], mats["stone_brick"], mats["plaster"]
    # Opening between wall_yard_back_l and wall_yard_back_r, above the door head.
    gap_x0, gap_x1 = -0.37, 0.87
    gap_len = gap_x1 - gap_x0
    gap_cx = (gap_x0 + gap_x1) / 2.0
    head_top, wall_top = 2.22, 3.18
    add_box(
        scene,
        "back_door_lintel_mass",
        (gap_len, wall_top - head_top, 0.20),
        (gap_cx, (head_top + wall_top) / 2.0, -7.50),
        0,
        mortar,
        extras,
    )
    for side, face in (("yard", -7.36), ("hall", -7.64)):
        _course_face(
            scene,
            f"back_door_lintel_brick_{side}",
            False,
            face,
            gap_cx,
            gap_len,
            head_top,
            wall_top,
            0.36,
            0.15,
            0.055,
            (brick,),
            [],
            extras,
        )
    add_box(scene, "back_door_lintel_coping", (gap_len + 0.08, 0.08, 0.28), (gap_cx, 3.22, -7.50), 0, stone, extras)

    hall = {"part": "wall", "dressed_trim": True}
    # Far wall overlaps both passage walls so the hall corners do not open onto the void.
    far_x0, far_x1 = -1.02, 1.42
    far_len = far_x1 - far_x0
    far_cx = (far_x0 + far_x1) / 2.0
    add_box(scene, "passage_far_wall", (far_len, 2.80, 0.18), (far_cx, 1.40, -11.10), 0, mortar, hall)
    _course_face(
        scene, "passage_far_dado", False, -10.98, far_cx, far_len,
        0.02, 1.46, 0.42, 0.22, 0.06, (stone,), [], hall,
    )
    add_box(scene, "passage_far_rail", (far_len - 0.04, 0.08, 0.08), (far_cx, 1.50, -10.97), 0, stone, hall)
    _course_face(
        scene, "passage_far_upper", False, -10.98, far_cx, far_len,
        1.54, 2.76, 0.46, 0.24, 0.055, (plaster,), [], hall,
    )
    # Ceiling stays named ceiling_* so the dressed viewer keeps it visible.
    add_box(scene, "ceiling_passage", (2.28, 0.08, 3.50), (0.20, 2.74, -9.30), 0, plaster, {"part": "ceiling", "dressed_trim": True})


def add_hall_right_wall(scene: Scene, mats: dict) -> None:
    """Light and dress the hall's right wall so the brick reads from the doorway.

    The inner face of passage_east turns away from the key light and falls black.
    A brick skin and a wall lamp sit only on that hall face.
    """
    extras = {"part": "wall", "dressed_trim": True, "module_id": "passage_east"}
    brick, mortar = mats["hall_brick"], mats["hall_mortar"]
    # Hall face of passage_east is x=1.22. The skin sits just inside that face.
    # Stop short of the side door so the brick does not cover that leaf.
    skin_z0, skin_z1 = -10.52, -7.58
    skin_len = skin_z1 - skin_z0
    skin_cz = (skin_z0 + skin_z1) / 2.0
    add_box(scene, "passage_east_hall_bed", (0.03, 2.72, skin_len), (1.195, 1.38, skin_cz), 0, mortar, extras)
    _course_face(
        scene, "passage_east_hall_brick", True, 1.16, skin_cz, skin_len,
        0.04, 2.70, 0.36, 0.15, 0.05, (brick,), [], extras,
    )
    # Near corner of the right hall wall is seen through the doorway and otherwise falls black.
    add_box(scene, "passage_east_hall_reveal", (0.36, 2.72, 0.05), (1.03, 1.38, -7.66), 0, mortar, extras)
    _course_face(
        scene, "passage_east_hall_end", False, -7.64, 1.03, 0.38,
        0.04, 2.70, 0.16, 0.15, 0.045, (brick,), [], extras,
    )
    # Right reveal of the hall doorway faces away from the key and reads as a black band.
    # Keep that reveal behind the jamb face so its side does not show as a seam.
    add_box(scene, "passage_east_door_reveal", (0.05, 2.20, 0.18), (0.845, 1.12, -7.51), 0, brick, extras)
    _course_face(
        scene, "passage_east_door_reveal_brick", True, 0.815, -7.51, 0.18,
        0.04, 2.16, 0.16, 0.14, 0.03, (brick,), [], extras,
    )
    # Yard brick starts just past the jamb, with a depth step between the frame and the courses.
    # Close only that seam so the frame meets the brick. The swung leaf stays in front.
    add_box(
        scene, "back_door_jamb_r_seam", (0.046, 2.20, 0.078),
        (0.899, 1.10, -7.372), 0, mats["brick"],
        {"part": "wall", "dressed_trim": True, "module_id": "wall_yard_back_r"},
    )
    # The wall edge at x=0.85 stands in front of the jamb and reads as a black line.
    # Cover only that return so the wood frame meets the yard brick.
    add_box(
        scene, "back_door_jamb_r_edge", (0.012, 2.24, 0.016),
        (0.851, 1.08, -7.404), 0, mats["yard_edge_brick"],
        {"part": "wall", "dressed_trim": True, "module_id": "wall_yard_back_r"},
    )
    # Face the hall so the wood meets a brick front, not the dark side of that return.
    # The left edge follows the jamb and the door head.
    meet_y0, meet_y1 = -0.04, 2.21
    meet_z = -7.3935
    meet_x0, meet_x1 = 0.8369, 0.8342
    meet_right = 0.870
    meet_h = meet_y1 - meet_y0
    meet_w = meet_right - min(meet_x0, meet_x1)
    scene.add_mesh(
        "back_door_jamb_r_meet",
        [
            meet_x0, meet_y0, meet_z,
            meet_right, meet_y0, meet_z,
            meet_right, meet_y1, meet_z,
            meet_x1, meet_y1, meet_z,
        ],
        [0, 0, 1] * 4,
        [0, 0, meet_w / 1.2, 0, meet_w / 1.2, meet_h / 1.2, 0, meet_h / 1.2],
        [0, 1, 2, 0, 2, 3],
        brick,
        {"part": "wall", "dressed_trim": True, "module_id": "wall_yard_back_r"},
    )
    # Bed, rail, and course sides beside that brick face the hall edge-on and read black.
    # A lit wood return covers those sides so the jamb meets the brick. The swung leaf stays in front.
    ret_z = -7.296
    ret_y0, ret_y1 = -0.02, 2.20
    ret_l0, ret_l1 = 0.7940, 0.7760
    ret_r0, ret_r1 = 0.8685, 0.8605
    ret_h = ret_y1 - ret_y0
    ret_w = max(ret_r0 - ret_l0, ret_r1 - ret_l1)
    scene.add_mesh(
        "back_door_jamb_r_return",
        [
            ret_l0, ret_y0, ret_z,
            ret_r0, ret_y0, ret_z,
            ret_r1, ret_y1, ret_z,
            ret_l1, ret_y1, ret_z,
        ],
        [0, 0, 1] * 4,
        [0, 0, ret_w / 0.55, 0, ret_w / 0.55, ret_h / 0.55, 0, ret_h / 0.55],
        [0, 1, 2, 0, 2, 3],
        mats["hall_wood"],
        {"part": "door_frame", "dressed_trim": True, "module_id": "back_door"},
    )
    # The swung leaf's near side faces away from the key and reads as a black band
    # between the brick edge and the lit outer face. Carry the brick across only that side.
    fill_z = -7.276
    fill_y0, fill_y1 = 0.0, 2.10
    fill_l0, fill_l1 = 0.8635, 0.8525
    fill_r0, fill_r1 = 0.8955, 0.8930
    fill_h = fill_y1 - fill_y0
    fill_w = max(fill_r0 - fill_l0, fill_r1 - fill_l1)
    scene.add_mesh(
        "back_door_jamb_r_brick_fill",
        [
            fill_l0, fill_y0, fill_z,
            fill_r0, fill_y0, fill_z,
            fill_r1, fill_y1, fill_z,
            fill_l1, fill_y1, fill_z,
        ],
        [0, 0, 1] * 4,
        [0, 0, fill_w / 0.36, 0, fill_w / 0.36, fill_h / 0.36, 0, fill_h / 0.36],
        [0, 1, 2, 0, 2, 3],
        mats["brick"],
        {"part": "wall", "dressed_trim": True, "module_id": "wall_yard_back_r"},
    )
    # The right jamb's inner face is the black strip beside the frame. Light only that return
    # so the wood frame and the brick beside it read. The swung leaf stays where it is.
    add_box(
        scene, "back_door_jamb_r_reveal", (0.012, 2.24, 0.176),
        (0.774, 1.08, -7.50), 0, mats["hall_wood"],
        {"part": "door_frame", "dressed_trim": True, "module_id": "back_door"},
    )
    # Far corner behind the side door, so the hall wall meets the end wall.
    add_box(scene, "passage_east_hall_far_bed", (0.03, 2.72, 0.46), (1.195, 1.38, -10.74), 0, mortar, extras)
    _course_face(
        scene, "passage_east_hall_far", True, 1.16, -10.74, 0.46,
        0.04, 2.70, 0.36, 0.15, 0.05, (brick,), [], extras,
    )
    # Lamp on this wall only. The left hall lamp and the lamps outside stay put.
    add_box(scene, "passage_east_lamp_bracket", (0.18, 0.04, 0.04), (1.08, 2.26, -8.55), 0, mats["metal"], extras)
    add_box(scene, "passage_east_lamp_backplate", (0.03, 0.16, 0.12), (1.18, 2.24, -8.55), 0, mats["metal"], extras)
    append_gltf(scene, MODELS / "vintage_oil_lamp", "passage_east_wall_lamp", (0.98, 1.72, -8.55), -90, (0.58, 0.58, 0.58))


def add_back_door_head_soffit(scene: Scene, mats: dict) -> None:
    """Light the underside of the back-door head so it reads as wood.

    From the hall camera that soffit faces down and falls to black, while the
    head face and jambs read as lit oak. A thin board covers only that underside,
    and a lower edge sits on the yard face so the head ends in wood.
    """
    extras = {"part": "door_frame", "dressed_trim": True, "module_id": "back_door"}
    # back_door_head spans x -0.385..0.885, y 2.10..2.21, z -7.588..-7.412.
    # Sit the board just under the head so the black soffit is covered and the opening stays clear.
    add_box(
        scene,
        "back_door_head_soffit",
        (1.270, 0.014, 0.176),
        (0.250, 2.091, -7.500),
        0,
        mats["hall_wood"],
        extras,
    )
    # Lower edge faces the hall camera. Keep it on the head's yard face, behind the swung leaf.
    add_box(
        scene,
        "back_door_head_soffit_edge",
        (1.270, 0.020, 0.012),
        (0.250, 2.092, -7.406),
        0,
        mats["hall_wood"],
        extras,
    )


def add_back_door_leaf_face(scene: Scene, mats: dict) -> None:
    """Dress the hall face of the swung back-door leaf as a paneled door.

    The parked leaf already carries shallow Door_8 panels, but from the hall
    they read as a flat slab. Raised stiles, rails, and panels sit only on
    that face, with a lever handle on the part of the leaf the doorway camera
    sees. The leaf itself and the brick meet stay where they are.
    """
    extras = {"part": "door_leaf", "dressed_trim": True, "module_id": "back_door"}
    wood = mats["hall_wood"]
    recess, groove, edge = mats["leaf_panel"], mats["leaf_groove"], mats["leaf_edge"]
    brass, brass_edge, handle_shadow = mats["leaf_brass"], mats["leaf_brass_edge"], mats["leaf_handle_shadow"]

    def face_quad(name, x0, y0, z0, x1, y1, z1, material):
        # Hall-facing chamfer. Left edge sits back on the leaf, right edge meets the raised front.
        scene.add_mesh(
            name,
            [x0, y0, z0, x1, y0, z1, x1, y1, z1, x0, y1, z0],
            [0, 0, 1] * 4,
            [0, 0, 1, 0, 1, 1, 0, 1],
            [0, 1, 2, 0, 2, 3],
            material,
            extras,
        )

    def brass_bar(name, radius, length, position, yaw, pitch, material):
        arrays = cylinder_arrays(radius, length, 16)
        positions, normals = transform(arrays[0], arrays[1], position, yaw, pitch)
        # Close the open ends so the rose and the lever read as solid metal.
        hy = length / 2
        for sign, ny in ((-1, -1), (1, 1)):
            base = len(positions) // 3
            positions.extend((position[0], position[1], position[2]))
            # Cap normal follows the cylinder axis after the same rotation as the wall.
            axis = transform([0, ny, 0], [0, ny, 0], (0, 0, 0), yaw, pitch)[1]
            normals.extend(axis)
            uvs_cap = [0.5, 0.5]
            ring = []
            for i in range(16):
                ang = (i / 16) * math.tau
                local = (math.cos(ang) * radius, sign * hy, math.sin(ang) * radius)
                world_p, world_n = transform(list(local), [0, ny, 0], position, yaw, pitch)
                ring.append(len(positions) // 3)
                positions.extend(world_p)
                normals.extend(world_n)
                uvs_cap.extend((0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang)))
            arrays[2].extend(uvs_cap)
            for i in range(16):
                a = ring[i]
                b = ring[(i + 1) % 16]
                if sign > 0:
                    arrays[3].extend((base, a, b))
                else:
                    arrays[3].extend((base, b, a))
        scene.add_mesh(name, positions, normals, arrays[2], arrays[3], material, extras)

    # Hall face of the leaf is about z=-7.273. The recess is a hall-facing sheet,
    # so it has no side that can open a dark strip beside the brick.
    leaf_x0, leaf_x1 = 0.8952, 1.942
    recess_z = -7.266
    face_quad("back_door_leaf_recess", leaf_x0, 0.02, recess_z, leaf_x1, 2.08, recess_z, recess)

    stile_z = -7.228
    stile_depth = 0.046
    stile_front = stile_z + stile_depth / 2
    # The left stile's side faces the camera and reads as a dark strip. A hall-facing
    # chamfer carries the stile out to the leaf edge, and the stile itself starts inboard.
    add_box(scene, "back_door_leaf_stile_l", (0.086, 2.02, stile_depth), (0.965, 1.05, stile_z), 0, wood, extras)
    add_box(scene, "back_door_leaf_stile_r", (0.078, 2.02, stile_depth), (1.888, 1.05, stile_z), 0, wood, extras)
    # The chamfer reaches the stile front before the stile side, then a flat lip
    # covers that side so the camera sees wood instead of the dark edge.
    face_quad("back_door_leaf_stile_l_edge", leaf_x0, 0.02, recess_z, 0.918, 2.08, stile_front + 0.003, edge)
    face_quad("back_door_leaf_stile_l_lip", 0.916, 0.02, stile_front + 0.003, 0.938, 2.08, stile_front + 0.003, edge)

    add_box(scene, "back_door_leaf_rail_top", (0.84, 0.09, stile_depth), (1.42, 1.985, stile_z), 0, wood, extras)
    add_box(scene, "back_door_leaf_rail_lock", (0.84, 0.085, stile_depth), (1.42, 1.085, stile_z), 0, wood, extras)
    add_box(scene, "back_door_leaf_rail_bot", (0.84, 0.11, stile_depth), (1.42, 0.145, stile_z), 0, wood, extras)

    # Shadow gaps between the raised frame and the raised panel fields.
    add_box(scene, "back_door_leaf_groove_l", (0.016, 1.78, 0.006), (1.016, 1.05, -7.262), 0, groove, extras)
    add_box(scene, "back_door_leaf_groove_upper", (0.70, 0.014, 0.006), (1.39, 1.918, -7.262), 0, groove, extras)
    add_box(scene, "back_door_leaf_groove_lock_u", (0.70, 0.014, 0.006), (1.39, 1.138, -7.262), 0, groove, extras)
    add_box(scene, "back_door_leaf_groove_lock_d", (0.70, 0.014, 0.006), (1.39, 1.032, -7.262), 0, groove, extras)
    add_box(scene, "back_door_leaf_groove_bot", (0.70, 0.014, 0.006), (1.39, 0.214, -7.262), 0, groove, extras)

    panel_z = -7.246
    panel_depth = 0.028
    panel_front = panel_z + panel_depth / 2
    add_box(scene, "back_door_leaf_panel_upper", (0.66, 0.74, panel_depth), (1.40, 1.528, panel_z), 0, wood, extras)
    add_box(scene, "back_door_leaf_panel_lower", (0.66, 0.76, panel_depth), (1.40, 0.612, panel_z), 0, wood, extras)
    # Panel sides also face the hall camera. Chamfer the left edge of each raised field.
    face_quad("back_door_leaf_panel_upper_edge", 1.028, 1.158, -7.262, 1.072, 1.898, panel_front, edge)
    face_quad("back_door_leaf_panel_lower_edge", 1.028, 0.232, -7.262, 1.072, 0.992, panel_front, edge)

    # Lever handle on the visible stile. A darker rim and a shadow on the leaf
    # give the rose and lever thickness. The lever stands off the rose.
    brass_bar("back_door_leaf_handle_rose_rim", 0.034, 0.028, (0.968, 1.205, -7.184), 0, 90, brass_edge)
    brass_bar("back_door_leaf_handle_rose", 0.026, 0.012, (0.968, 1.205, -7.168), 0, 90, brass)
    brass_bar("back_door_leaf_handle_neck", 0.012, 0.034, (0.968, 1.205, -7.152), 0, 90, brass_edge)
    brass_bar("back_door_leaf_handle_lever", 0.015, 0.112, (1.030, 1.186, -7.142), 90, 90, brass)
    brass_bar("back_door_leaf_handle_lever_edge", 0.016, 0.104, (1.028, 1.174, -7.152), 90, 90, brass_edge)
    brass_bar("back_door_leaf_handle_tip", 0.019, 0.016, (1.090, 1.186, -7.142), 0, 90, brass)
    brass_bar("back_door_leaf_handle_tip_rim", 0.021, 0.010, (1.090, 1.186, -7.150), 0, 90, brass_edge)
    # Flat shadow on the leaf. A box side read as a pale tab beside the rose.
    face_quad("back_door_leaf_handle_shadow_rose", 0.930, 1.164, -7.198, 0.992, 1.190, -7.198, handle_shadow)
    face_quad("back_door_leaf_handle_shadow_lever", 0.986, 1.148, -7.198, 1.086, 1.168, -7.198, handle_shadow)


def add_study_door_leaf_face(scene: Scene, mats: dict) -> None:
    """Dress the far-door leaf with the same raised frame as the swung leaf.

    The Door_8 panels are only shallow lines from the hall. A recessed face,
    raised stiles, rails, and panels sit on that leaf. The handle stays in
    front, and the frame, side door, and swung leaf stay where they are.
    """
    extras = {"part": "door_leaf", "dressed_trim": True, "module_id": "study_door"}
    wood, recess, groove = mats["hall_wood"], mats["leaf_panel"], mats["leaf_groove"]

    def face_quad(name, x0, y0, x1, y1, z, material):
        scene.add_mesh(
            name,
            [x0, y0, z, x1, y0, z, x1, y1, z, x0, y1, z],
            [0, 0, 1] * 4,
            [0, 0, 1, 0, 1, 1, 0, 1],
            [0, 1, 2, 0, 2, 3],
            material,
            extras,
        )

    # Hall face of the far leaf is about z=-10.733. Keep the relief behind the handle cover.
    leaf_x0, leaf_x1 = -0.246, 0.646
    recess_z = -10.728
    face_quad("study_door_leaf_recess", leaf_x0, 0.02, leaf_x1, 2.08, recess_z, recess)

    stile_z = -10.704
    stile_depth = 0.040
    add_box(scene, "study_door_leaf_stile_l", (0.086, 2.02, stile_depth), (-0.195, 1.05, stile_z), 0, wood, extras)
    add_box(scene, "study_door_leaf_stile_r", (0.078, 2.02, stile_depth), (0.599, 1.05, stile_z), 0, wood, extras)
    add_box(scene, "study_door_leaf_rail_top", (0.70, 0.09, stile_depth), (0.200, 1.985, stile_z), 0, wood, extras)
    add_box(scene, "study_door_leaf_rail_lock", (0.70, 0.085, stile_depth), (0.200, 1.085, stile_z), 0, wood, extras)
    add_box(scene, "study_door_leaf_rail_bot", (0.70, 0.11, stile_depth), (0.200, 0.145, stile_z), 0, wood, extras)

    add_box(scene, "study_door_leaf_groove_l", (0.016, 1.78, 0.006), (-0.140, 1.05, -10.724), 0, groove, extras)
    add_box(scene, "study_door_leaf_groove_r", (0.016, 1.78, 0.006), (0.540, 1.05, -10.724), 0, groove, extras)
    add_box(scene, "study_door_leaf_groove_upper", (0.64, 0.014, 0.006), (0.200, 1.918, -10.724), 0, groove, extras)
    add_box(scene, "study_door_leaf_groove_lock_u", (0.64, 0.014, 0.006), (0.200, 1.138, -10.724), 0, groove, extras)
    add_box(scene, "study_door_leaf_groove_lock_d", (0.64, 0.014, 0.006), (0.200, 1.032, -10.724), 0, groove, extras)
    add_box(scene, "study_door_leaf_groove_bot", (0.64, 0.014, 0.006), (0.200, 0.214, -10.724), 0, groove, extras)

    panel_z = -10.714
    panel_depth = 0.024
    add_box(scene, "study_door_leaf_panel_upper", (0.62, 0.74, panel_depth), (0.200, 1.528, panel_z), 0, wood, extras)
    add_box(scene, "study_door_leaf_panel_lower", (0.62, 0.76, panel_depth), (0.200, 0.612, panel_z), 0, wood, extras)


def add_study_door_stile_joints(scene: Scene, mats: dict) -> None:
    """Light the far-door joints so they read as recessed wood, not black gaps.

    The jamb sides that face the leaf, and the casing sides that face the jambs,
    turn away from the key and fall to black. A hall-wood skin sits only on
    those reveals. Stiles, panels, the handle, and the side door stay where they are.
    """
    extras = {"part": "door_frame", "dressed_trim": True, "module_id": "study_door"}
    wood = mats["hall_wood"]
    # Jamb inner faces: left x=-0.255, right x=0.655. Keep the skin in the reveal,
    # short of the stile, and carry it up to the head so the joint does not open.
    add_box(scene, "study_door_jamb_l_joint", (0.008, 2.18, 0.168), (-0.251, 1.09, -10.778), 0, wood, extras)
    add_box(scene, "study_door_jamb_r_joint", (0.008, 2.18, 0.168), (0.651, 1.09, -10.778), 0, wood, extras)
    # Casing inner faces stand proud of the jambs: left x=-0.380, right x=0.780.
    add_box(scene, "study_door_case_l_joint", (0.006, 2.24, 0.040), (-0.377, 1.12, -10.670), 0, wood, extras)
    add_box(scene, "study_door_case_r_joint", (0.006, 2.24, 0.040), (0.777, 1.12, -10.670), 0, wood, extras)


def add_study_door_handle(scene: Scene, mats: dict) -> None:
    """Replace the far door's flat plate with a lever handle that has thickness.

    The Door_8 metal is a pale plate and a dark ring. A wood face covers that
    plate, and the rose, lever, darker edge, and shadow match the swung leaf.
    The leaf, panels, and frame stay where they are.
    """
    extras = {"part": "door_handle", "dressed_trim": True, "module_id": "study_door"}
    brass, brass_edge, handle_shadow = mats["leaf_brass"], mats["leaf_brass_edge"], mats["leaf_handle_shadow"]
    wood = mats["wood"]

    def face_quad(name, x0, y0, x1, y1, z, material):
        scene.add_mesh(
            name,
            [x0, y0, z, x1, y0, z, x1, y1, z, x0, y1, z],
            [0, 0, 1] * 4,
            [0, 0, 1, 0, 1, 1, 0, 1],
            [0, 1, 2, 0, 2, 3],
            material,
            extras,
        )

    def brass_bar(name, radius, length, position, yaw, pitch, material):
        arrays = cylinder_arrays(radius, length, 16)
        positions, normals = transform(arrays[0], arrays[1], position, yaw, pitch)
        hy = length / 2
        for sign, ny in ((-1, -1), (1, 1)):
            base = len(positions) // 3
            positions.extend((position[0], position[1], position[2]))
            axis = transform([0, ny, 0], [0, ny, 0], (0, 0, 0), yaw, pitch)[1]
            normals.extend(axis)
            uvs_cap = [0.5, 0.5]
            ring = []
            for i in range(16):
                ang = (i / 16) * math.tau
                local = (math.cos(ang) * radius, sign * hy, math.sin(ang) * radius)
                world_p, world_n = transform(list(local), [0, ny, 0], position, yaw, pitch)
                ring.append(len(positions) // 3)
                positions.extend(world_p)
                normals.extend(world_n)
                uvs_cap.extend((0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang)))
            arrays[2].extend(uvs_cap)
            for i in range(16):
                a = ring[i]
                b = ring[(i + 1) % 16]
                if sign > 0:
                    arrays[3].extend((base, a, b))
                else:
                    arrays[3].extend((base, b, a))
        scene.add_mesh(name, positions, normals, arrays[2], arrays[3], material, extras)

    # The old plate sits in front of the leaf, about z=-10.679. Cover only that plate.
    face_quad("study_door_handle_cover", -0.208, 0.848, -0.106, 1.186, -10.672, wood)
    brass_bar("study_door_handle_rose_rim", 0.034, 0.028, (-0.157, 1.030, -10.656), 0, 90, brass_edge)
    brass_bar("study_door_handle_rose", 0.026, 0.012, (-0.157, 1.030, -10.640), 0, 90, brass)
    brass_bar("study_door_handle_neck", 0.012, 0.034, (-0.157, 1.030, -10.624), 0, 90, brass_edge)
    brass_bar("study_door_handle_lever", 0.015, 0.112, (-0.095, 1.011, -10.614), 90, 90, brass)
    brass_bar("study_door_handle_lever_edge", 0.016, 0.104, (-0.097, 0.999, -10.624), 90, 90, brass_edge)
    brass_bar("study_door_handle_tip", 0.019, 0.016, (-0.035, 1.011, -10.614), 0, 90, brass)
    brass_bar("study_door_handle_tip_rim", 0.021, 0.010, (-0.035, 1.011, -10.622), 0, 90, brass_edge)
    face_quad("study_door_handle_shadow_rose", -0.194, 0.996, -0.132, 1.022, -10.670, handle_shadow)
    face_quad("study_door_handle_shadow_lever", -0.138, 0.980, -0.038, 1.000, -10.670, handle_shadow)


def add_hall_left_pier(scene: Scene, mats: dict) -> None:
    """Give the pale pier between the glazed tile and the far door block relief.

    The far-wall courses on that pier read as flat stacked slabs. Proud blocks,
    recessed joints, and a side return use the stone and plaster already there.
    The far door, tile wall, and hall brick stay where they are.
    """
    extras = {"part": "wall", "dressed_trim": True, "module_id": "passage_far_wall"}
    stone, plaster, mortar = mats["stone_brick"], mats["plaster"], mats["mortar"]
    # Pier face sits between the west tile wall and the far-door casing.
    # The casing stands in front of the old far-wall courses, so the pier has to
    # come forward or its return stays hidden and the blocks read as flat slabs.
    x0, x1 = -0.800, -0.452
    bed_front = -10.860
    add_box(
        scene,
        "hall_left_pier_bed",
        (x1 - x0, 2.70, 0.030),
        ((x0 + x1) / 2, 1.36, bed_front - 0.015),
        0,
        mortar,
        extras,
    )

    body_depth = 0.070
    body_front = -10.748
    body_z = body_front - body_depth / 2.0
    face_depth = 0.022
    face_front = -10.722
    face_z = face_front - face_depth / 2.0
    joint = 0.034

    def course(prefix, y0, y1, block_h, material, row=0):
        y = y0 + block_h / 2
        while y + block_h / 2 <= y1 + 0.01:
            shift = 0.0 if row % 2 == 0 else 0.10
            cursor = x0 - shift
            index = 0
            while cursor < x1 - 0.02:
                a0 = max(x0, cursor)
                a1 = min(x1, cursor + 0.20)
                cursor += 0.20
                span = a1 - a0 - joint
                height = block_h - joint
                if span < 0.05:
                    continue
                cx = (a0 + a1) / 2
                # Body is the block thickness. The inset face leaves a rim so the edge reads.
                add_box(scene, f"{prefix}_{row}_{index}", (span, height, body_depth), (cx, y, body_z), 0, material, extras)
                face_span = span - 0.022
                face_h = height - 0.022
                if face_span > 0.03 and face_h > 0.03:
                    add_box(
                        scene,
                        f"{prefix}_{row}_{index}_face",
                        (face_span, face_h, face_depth),
                        (cx, y, face_z),
                        0,
                        material,
                        extras,
                    )
                index += 1
            y += block_h
            row += 1

    course("hall_left_pier_dado", 0.03, 1.45, 0.21, stone)
    # The band under the accepted plaster courses has to read as the same proud
    # blocks. Stone here reads as glazed tile, so this course uses that plaster.
    course("hall_left_pier_band", 1.29, 1.56, 0.27, plaster)
    course("hall_left_pier_upper", 1.56, 2.70, 0.23, plaster)
    # Door-side return faces the hall camera. Stop short of the casing.
    add_box(scene, "hall_left_pier_edge_door", (0.034, 1.44, 0.150), (x1 - 0.008, 0.74, -10.790), 0, stone, extras)
    add_box(scene, "hall_left_pier_edge_door_upper", (0.032, 1.12, 0.142), (x1 - 0.008, 2.12, -10.786), 0, plaster, extras)
    add_box(scene, "hall_left_pier_edge_band", (0.032, 0.26, 0.146), (x1 - 0.008, 1.42, -10.786), 0, plaster, extras)
    add_box(scene, "hall_left_pier_edge_tile", (0.028, 1.44, 0.140), (x0 + 0.008, 0.74, -10.792), 0, stone, extras)
    add_box(scene, "hall_left_pier_edge_tile_upper", (0.026, 1.12, 0.132), (x0 + 0.008, 2.12, -10.788), 0, plaster, extras)


def add_hall_side_panel(scene: Scene, mats: dict) -> None:
    """Finish the plain panel beside the far door as a framed paneled wood door.

    The gap beside the study door is narrow, so the leaf stays in that opening
    and uses the same molded door and casing as the other Yard doors.
    """
    panel = {
        "id": "hat_rack",
        "size": [0.28, 2.10, 0.08],
        "position": [1.03, 1.05, -10.36],
        "yaw": 0,
    }
    add_paneled_door(scene, panel, mats["wood"], mats["brass"])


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


def dress(slug: str) -> None:
    layout = json.loads((ROOT / "source" / "layouts" / f"{slug}.json").read_text())
    scene = Scene(layout["id"])
    mats = build_materials(scene)
    hidden = HIDE[slug]
    for module in layout["modules"]:
        if module["id"] in hidden:
            continue
        if module.get("part") == "step" and str(module["id"]).startswith("stair"):
            continue
        kind = module.get("kind", "box")
        size = module.get("size", [1, 1, 1])
        if kind == "cylinder":
            arrays = cylinder_arrays(module.get("radius", size[0] / 2), module.get("height", size[1]))
        else:
            key_now = material_key(module)
            tile = 0.7 if key_now == "plaster" else 1.05 if key_now == "ashlar" else 1.6
            arrays = box_arrays(*size, tile=tile)
        positions, normals = transform(arrays[0], arrays[1], module["position"], module.get("yaw", 0))
        key = material_key(module)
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
    elif slug == "scotland_yard":
        add_yard_masonry(scene, layout["modules"], mats)
        add_back_door_closure(scene, mats)
        add_back_door_head_soffit(scene, mats)
        add_hall_right_wall(scene, mats)
        add_hall_left_pier(scene, mats)
        add_back_door_leaf_face(scene, mats)
        add_study_door_leaf_face(scene, mats)
        add_study_door_handle(scene, mats)
        add_study_door_stile_joints(scene, mats)
        add_hall_side_panel(scene, mats)
        add_duty_desk_drawers(scene, mats)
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
