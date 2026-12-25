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
        {"books": (1, 4, 8, 13, 16), "name": "tea_books", "pos": (-0.34, 3.36, -8.42), "yaw": 198, "gap": 0.008, "lean": 6, "scale": 1.18},
        {"books": (2, 7, 11, 15, 19), "name": "parlor_shelf_books", "pos": (2.58, 3.62, -6.52), "yaw": -90, "gap": 0.007, "lean": -5, "scale": 1.08},
        {"books": (18,), "name": "tea_flat_book", "pos": (0.02, 3.36, -8.58), "yaw": 80, "gap": 0.0, "lean": 0, "scale": 1.0, "flat": True},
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

    def material_pbr(self, name: str, color, *, texture: int | None = None, normal: int | None = None, rough_tex: int | None = None, metallic=0.0, roughness=0.8, alpha=1.0, alpha_mode: str | None = None, emissive=None, emissive_texture: int | None = None, double_sided=False) -> int:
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
        if alpha_mode:
            mat["alphaMode"] = alpha_mode
            mat["doubleSided"] = True
            if alpha_mode == "MASK":
                mat["alphaCutoff"] = 0.18
        elif alpha < 1:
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


def capped_cylinder_arrays(radius, height, segments=20, tile=1.2):
    positions, normals, uvs, indices = cylinder_arrays(radius, height, segments, tile)
    hy = height / 2
    for sign, ny in ((-1.0, -1.0), (1.0, 1.0)):
        center = len(positions) // 3
        positions.extend((0.0, sign * hy, 0.0))
        normals.extend((0.0, ny, 0.0))
        uvs.extend((0.5, 0.5))
        ring = []
        for i in range(segments):
            a = (i / segments) * math.tau
            ring.append(len(positions) // 3)
            positions.extend((math.cos(a) * radius, sign * hy, math.sin(a) * radius))
            normals.extend((0.0, ny, 0.0))
            uvs.extend((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
        for i in range(segments):
            a = ring[i]
            b = ring[(i + 1) % segments]
            if sign < 0:
                indices.extend((center, b, a))
            else:
                indices.extend((center, a, b))
    return positions, normals, uvs, indices


def fire_card_arrays(width, height):
    """Upright card for a flame sprite. Origin sits at the bottom center."""
    hw = width / 2.0
    positions = [-hw, 0.0, 0.0, hw, 0.0, 0.0, hw, height, 0.0, -hw, height, 0.0]
    normals = [0.0, 0.0, 1.0] * 4
    # glTF and this viewer sample V=0 at the top of the image.
    uvs = [0.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0]
    indices = [0, 1, 2, 0, 2, 3]
    return positions, normals, uvs, indices


def grain_sandstone_diff(src: Path, dest: Path, contrast: float = 3.4) -> Path:
    """Raise sandstone grain while keeping the average tan. The raw face is nearly flat."""
    from PIL import Image

    image = Image.open(src).convert("RGB")
    pixels = image.load()
    width, height = image.size
    totals = [0, 0, 0]
    count = width * height
    for y in range(height):
        for x in range(width):
            red, green, blue = pixels[x, y]
            totals[0] += red
            totals[1] += green
            totals[2] += blue
    mean = [channel / count for channel in totals]
    for y in range(height):
        for x in range(width):
            red, green, blue = pixels[x, y]
            pixels[x, y] = (
                max(0, min(255, int(mean[0] + (red - mean[0]) * contrast))),
                max(0, min(255, int(mean[1] + (green - mean[1]) * contrast))),
                max(0, min(255, int(mean[2] + (blue - mean[2]) * contrast))),
            )
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest, quality=92)
    return dest


def log_end_grain(diff_dest: Path, nor_dest: Path) -> tuple[Path, Path]:
    """Cut-wood face with growth rings and a bark rim. Plank grain read as boards."""
    import numpy as np
    from PIL import Image

    size = 512
    bark = np.asarray(Image.open(TEX / "bark_brown_01" / "diff.jpg").convert("RGB").resize((size, size)), dtype=np.float32)
    yy, xx = np.mgrid[0:size, 0:size]
    nx = (xx + 0.5) / size * 2.0 - 1.0
    ny = (yy + 0.5) / size * 2.0 - 1.0
    radius = np.sqrt(nx * nx + ny * ny)
    angle = np.arctan2(ny, nx)
    wobble = 0.035 * np.sin(angle * 3.0) + 0.02 * np.sin(angle * 7.0 + 0.8)
    rings = radius * 16.0 + wobble * 8.0
    late = 0.5 + 0.5 * np.sin(rings * math.tau)
    late = late ** 1.6
    grain = 0.5 + 0.5 * np.sin(angle * 28.0 + radius * 18.0)
    wood = np.zeros((size, size, 3), dtype=np.float32)
    wood[..., 0] = 168 - late * 46 - grain * 8
    wood[..., 1] = 128 - late * 40 - grain * 6
    wood[..., 2] = 78 - late * 26 - grain * 4
    pith = np.clip(1.0 - radius / 0.08, 0.0, 1.0)
    wood[..., 0] -= pith * 28
    wood[..., 1] -= pith * 22
    wood[..., 2] -= pith * 12
    crack = np.exp(-((np.abs(((angle + 0.4) % (math.pi / 2.0)) - math.pi / 4.0) * radius) ** 2) / 0.0008)
    crack *= (radius > 0.06) & (radius < 0.84)
    wood -= crack[..., None] * np.array([38, 32, 18], dtype=np.float32)
    rim = np.clip((radius - 0.82) / 0.08, 0.0, 1.0)
    rim = rim * rim * (3.0 - 2.0 * rim)
    wood = wood * (1.0 - rim[..., None]) + bark * rim[..., None]
    wood = np.clip(wood, 0, 255).astype(np.uint8)
    Image.fromarray(wood, "RGB").save(diff_dest, quality=92)

    height = late * 0.55 + grain * 0.08 + rim * 0.35
    dx = np.zeros_like(height)
    dy = np.zeros_like(height)
    dx[:, 1:-1] = height[:, 2:] - height[:, :-2]
    dy[1:-1, :] = height[2:, :] - height[:-2, :]
    normal = np.zeros((size, size, 3), dtype=np.float32)
    normal[..., 0] = -dx * 2.4
    normal[..., 1] = dy * 2.4
    normal[..., 2] = 1.0
    length = np.sqrt((normal ** 2).sum(axis=2, keepdims=True))
    normal = normal / np.maximum(length, 1e-5)
    packed = np.clip(normal * 0.5 + 0.5, 0, 1)
    Image.fromarray((packed * 255).astype(np.uint8), "RGB").save(nor_dest)
    return diff_dest, nor_dest


def colorize_flame_mask(src: Path, dest: Path) -> float:
    """Turn a Kenney black-background flame mask into a cropped fire sprite.

    Returns the cropped width divided by height so the card keeps the sprite shape.
    """
    from PIL import Image

    image = Image.open(src).convert("RGBA")
    pixels = image.load()
    width, height = image.size
    xs, ys = [], []
    for y in range(height):
        for x in range(width):
            red, green, blue, _alpha = pixels[x, y]
            lum = max(red, green, blue)
            if lum < 10:
                pixels[x, y] = (0, 0, 0, 0)
                continue
            xs.append(x)
            ys.append(y)
            t = lum / 255.0
            if t < 0.35:
                u = t / 0.35
                color = (int(110 + 110 * u), int(16 + 36 * u), int(4 + 8 * u))
            elif t < 0.72:
                u = (t - 0.35) / 0.37
                color = (int(220 + 30 * u), int(52 + 120 * u), int(12 + 28 * u))
            else:
                u = (t - 0.72) / 0.28
                color = (255, int(172 + 70 * u), int(40 + 170 * u))
            pixels[x, y] = (*color, min(255, int(40 + lum * 0.84)))
    pad = 8
    crop = (
        max(min(xs) - pad, 0),
        max(min(ys) - pad, 0),
        min(max(xs) + pad + 1, width),
        min(max(ys) + pad + 1, height),
    )
    cropped = image.crop(crop)
    dest.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(dest)
    return cropped.size[0] / cropped.size[1]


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
    mats["hearth_log"] = scene.material_pbr("hearth_log", (0.92, 0.74, 0.54), texture=bark[0], normal=bark[1], rough_tex=bark[2], roughness=0.96, emissive=(0.10, 0.05, 0.02), emissive_texture=bark[0], double_sided=True)
    # Cut ends need rings and a bark rim. A flat pale disk does not read as wood.
    end_diff, end_nor = log_end_grain(
        Path("/tmp/hearth_log_end_grain.jpg"),
        Path("/tmp/hearth_log_end_grain_nor.png"),
    )
    mats["hearth_log_end"] = scene.material_pbr(
        "hearth_log_end",
        (1.0, 0.94, 0.82),
        texture=scene.texture(end_diff),
        normal=scene.texture(end_nor),
        roughness=0.86,
        emissive=(0.04, 0.025, 0.012),
        double_sided=True,
    )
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


def add_round_log(scene: Scene, name: str, radius: float, length: float, position, bark: int, wood: int, extras, yaw: float, pitch: float) -> None:
    arrays = capped_cylinder_arrays(radius, length, 20)
    positions, normals = transform(arrays[0], arrays[1], position, yaw, pitch)
    scene.add_mesh(name, positions, normals, arrays[2], arrays[3], bark, extras)
    axis = log_axis(yaw, pitch)
    for sign, suffix in ((-1.0, "a"), (1.0, "b")):
        end = (
            position[0] + sign * axis[0] * (length * 0.5 + 0.004),
            position[1] + sign * axis[1] * (length * 0.5 + 0.004),
            position[2] + sign * axis[2] * (length * 0.5 + 0.004),
        )
        # Bark collar matches the log body. The grain face sits inside that rim.
        collar = capped_cylinder_arrays(radius * 0.96, 0.012, 20)
        collar_pos, collar_nrm = transform(collar[0], collar[1], end, yaw, pitch)
        scene.add_mesh(f"{name}_end_{suffix}_bark", collar_pos, collar_nrm, collar[2], collar[3], bark, extras)
        face_at = (
            end[0] + sign * axis[0] * 0.0085,
            end[1] + sign * axis[1] * 0.0085,
            end[2] + sign * axis[2] * 0.0085,
        )
        face = capped_cylinder_arrays(radius * 0.80, 0.004, 20)
        face_pos, face_nrm = transform(face[0], face[1], face_at, yaw, pitch)
        scene.add_mesh(f"{name}_end_{suffix}", face_pos, face_nrm, face[2], face[3], wood, extras)


def add_fire_card(scene: Scene, name: str, width: float, height: float, position, material: int, extras, yaw: float = 0.0) -> None:
    arrays = fire_card_arrays(width, height)
    positions, normals = transform(arrays[0], arrays[1], position, yaw)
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


def add_whitechapel_hearth(scene: Scene, mats: dict) -> None:
    """Stone surround, round logs, and Kenney flame sprites for the Whitechapel shop hearth only."""
    extras = {"part": "fireplace", "dressed_trim": True, "whitechapel_hearth": True}
    stone = mats["stone_brick"]
    brick = mats["firebrick"]
    metal, soot = mats["metal"], mats["soot"]
    # Horizontal coal and firebrick wash out to a pale panel. Darken only the firebox bed.
    bed_diff = scene.texture(TEX / "red_brick_03" / "diff.jpg")
    bed_nor = scene.texture(TEX / "red_brick_03" / "nor.jpg")
    bed_rough = scene.texture(TEX / "red_brick_03" / "rough.jpg")
    bed = scene.material_pbr(
        "hearth_bed",
        (0.11, 0.075, 0.058),
        texture=bed_diff,
        normal=bed_nor,
        rough_tex=bed_rough,
        roughness=1,
        double_sided=True,
    )
    bark, wood = mats["hearth_log"], mats["hearth_log_end"]
    fire_dir = Path("/tmp/whitechapel_fire")
    fire_mats = {}
    fire_aspects = {}
    for flame_name in ("flame_05", "flame_06"):
        dest = fire_dir / f"{flame_name}_fire.png"
        fire_aspects[flame_name] = colorize_flame_mask(KENNEY_FLAMES / f"{flame_name}.png", dest)
        fire_tex = scene.texture(dest)
        fire_mats[flame_name] = scene.material_pbr(
            f"hearth_{flame_name}",
            (1, 1, 1),
            texture=fire_tex,
            roughness=0.42,
            emissive=(1.0, 0.48, 0.10),
            emissive_texture=fire_tex,
            alpha_mode="BLEND",
            double_sided=True,
        )
    cx = -2.20
    back = -2.49
    depth = 0.50
    front = back + depth
    mid_z = (back + front) / 2.0

    def block(name, size, position, material, tile=0.62, uv_rect=None):
        arrays = box_arrays(*size, tile=tile)
        uvs = arrays[2]
        if uv_rect is not None:
            u0, v0, u1, v1 = uv_rect
            uvs = []
            for face in range(6):
                face_uv = arrays[2][face * 8 : face * 8 + 8]
                us = face_uv[0::2]
                vs = face_uv[1::2]
                umin, umax = min(us), max(us)
                vmin, vmax = min(vs), max(vs)
                du = (umax - umin) or 1.0
                dv = (vmax - vmin) or 1.0
                for i in range(0, 8, 2):
                    uvs.append(u0 + (face_uv[i] - umin) / du * (u1 - u0))
                    uvs.append(v0 + (face_uv[i + 1] - vmin) / dv * (v1 - v0))
        positions, normals = transform(arrays[0], arrays[1], position, 0.0)
        scene.add_mesh(name, positions, normals, uvs, arrays[3], material, extras)

    # Coursed stone surround. The pale marble mesh is left off this room.
    # Stones cap a darker joint core, so each course reads as its own block.
    joint = scene.material_pbr("hearth_joint", (0.13, 0.11, 0.09), roughness=0.98, double_sided=True)
    # Front joint strips catch the hearth light. A darker factor keeps those joints dark.
    joint_face = scene.material_pbr("hearth_joint_face", (0.025, 0.02, 0.016), roughness=1.0, double_sided=True)
    # One sandstone face per block. The wall stamp repeated a carved square on every jamb stone.
    # The raw sandstone face is too flat to read as stone, so the grain is raised first.
    grain_diff = grain_sandstone_diff(
        TEX / "sandstone_blocks_08" / "diff.jpg",
        Path("/tmp/hearth_sandstone_grain.jpg"),
    )
    ashlar_maps = (
        scene.texture(grain_diff),
        scene.texture(TEX / "sandstone_blocks_08" / "nor.jpg"),
        scene.texture(TEX / "sandstone_blocks_08" / "rough.jpg"),
    )
    cut_stone = scene.material_pbr(
        "hearth_cut_stone",
        (0.29, 0.25, 0.21),
        texture=ashlar_maps[0],
        normal=ashlar_maps[1],
        rough_tex=ashlar_maps[2],
        roughness=1,
        double_sided=True,
    )
    # Inset sandstone faces, kept inside one block so the dark course joint is the only joint.
    cut_faces = (
        (0.197, 0.016, 0.479, 0.184),
        (0.499, 0.016, 0.777, 0.184),
        (0.050, 0.217, 0.330, 0.381),
        (0.350, 0.217, 0.623, 0.381),
        (0.643, 0.217, 0.989, 0.381),
        (0.276, 0.420, 0.557, 0.582),
        (0.576, 0.420, 0.853, 0.582),
        (0.121, 0.621, 0.335, 0.779),
        (0.480, 0.621, 0.710, 0.779),
        (0.310, 0.820, 0.575, 0.980),
    )

    def cut_face(index):
        return cut_faces[index % len(cut_faces)]

    def stones_along(prefix, count, span, gap, origin, y, z, thick, depth, tile=0.34, material=None, face0=None):
        stone_span = (span - gap * (count - 1)) / count
        start = origin - span / 2.0 + stone_span / 2.0
        use = stone if material is None else material
        for i in range(count):
            along = start + i * (stone_span + gap)
            rect = None if face0 is None else cut_face(face0 + i)
            block(
                f"{prefix}_{i}",
                (stone_span, thick, depth),
                (along, y, z),
                use,
                tile,
                rect,
            )

    block("shop_hearth_slab", (1.56, 0.07, 0.52), (cx, 0.04, back + 0.31), joint, 1.2)
    stones_along(
        "shop_hearth_slab_stone",
        6,
        1.62,
        0.014,
        cx,
        0.05,
        back + 0.31,
        0.10,
        0.58,
        1.0,
        cut_stone,
        0,
    )
    face_i = 2
    for side, jx in (("l", cx - 0.62), ("r", cx + 0.62)):
        block(f"shop_hearth_jamb_{side}", (0.22, 0.96, 0.42), (jx, 0.60, mid_z), joint, 1.2)
        courses = 5
        gap = 0.016
        course_h = (1.00 - gap * (courses - 1)) / courses
        for course in range(courses):
            y = 0.10 + course * (course_h + gap) + course_h / 2.0
            if course % 2 == 0:
                block(
                    f"shop_hearth_jamb_{side}_c{course}",
                    (0.28, course_h, 0.48),
                    (jx, y, mid_z),
                    cut_stone,
                    1.0,
                    cut_face(face_i),
                )
                face_i += 1
            else:
                split = 0.016
                half = (0.28 - split) / 2.0
                block(
                    f"shop_hearth_jamb_{side}_c{course}_a",
                    (half, course_h, 0.48),
                    (jx - (half + split) / 2.0, y, mid_z),
                    cut_stone,
                    1.0,
                    cut_face(face_i),
                )
                face_i += 1
                block(
                    f"shop_hearth_jamb_{side}_c{course}_b",
                    (half, course_h, 0.48),
                    (jx + (half + split) / 2.0, y, mid_z),
                    cut_stone,
                    1.0,
                    cut_face(face_i),
                )
                face_i += 1
        # The course gap shows the lit stone edge. A dark strip on the front face reads as the joint.
        stone_front = mid_z + 0.245
        for course in range(courses - 1):
            gap_y = 0.10 + (course + 1) * course_h + course * gap + gap / 2.0
            block(
                f"shop_hearth_jamb_{side}_joint_{course}",
                (0.29, gap, 0.02),
                (jx, gap_y, stone_front),
                joint_face,
                1.0,
            )
        for course in range(1, courses, 2):
            split_y = 0.10 + course * (course_h + gap) + course_h / 2.0
            block(
                f"shop_hearth_jamb_{side}_split_{course}",
                (0.016, course_h, 0.02),
                (jx, split_y, stone_front),
                joint_face,
                1.0,
            )
    # The right firebox cheek top catches the key light and clips to a white strip
    # where the pier meets the brick. The cap covers only that top face. Two tan
    # stones and a dark joint read as the coursed pier top. The jamb stone clips
    # this upward face to white, so the cap uses a darker factor and stronger grain.
    cap_diff = grain_sandstone_diff(
        TEX / "sandstone_blocks_08" / "diff.jpg",
        Path("/tmp/hearth_cap_grain.jpg"),
        contrast=5.2,
    )
    pier_cap = scene.material_pbr(
        "hearth_pier_cap",
        (0.240, 0.208, 0.164),
        texture=scene.texture(cap_diff),
        normal=ashlar_maps[1],
        roughness=1,
        double_sided=True,
    )
    # Full-strength stone normals clip this upward face to white.
    scene.materials[pier_cap]["normalTexture"]["scale"] = 0.35
    # Brick covers the rear of this top. A joint at mid depth sits on that
    # hidden edge, so the joint crosses the visible half of the cap.
    cap_gap = 0.036
    cap_back = mid_z - 0.184
    cap_front = mid_z + 0.184
    joint_z = mid_z + 0.062
    back_len = joint_z - cap_gap / 2.0 - cap_back
    front_len = cap_front - (joint_z + cap_gap / 2.0)
    for name, length, z, face in (
        ("shop_hearth_jamb_r_top_cap_0", back_len, cap_back + back_len / 2.0, 0),
        ("shop_hearth_jamb_r_top_cap_1", front_len, cap_front - front_len / 2.0, 1),
    ):
        block(
            name,
            (0.048, 0.014, length),
            (cx + 0.46, 1.018, z),
            pier_cap,
            1.0,
            cut_face(face),
        )
    block(
        "shop_hearth_jamb_r_top_cap_joint",
        (0.050, 0.016, cap_gap),
        (cx + 0.46, 1.019, joint_z),
        joint_face,
        1.0,
    )
    slab_front = back + 0.31 + 0.295
    slab_gap = 0.014
    slab_count = 6
    slab_span = 1.62
    slab_stone = (slab_span - slab_gap * (slab_count - 1)) / slab_count
    slab_start = cx - slab_span / 2.0
    for i in range(slab_count - 1):
        joint_x = slab_start + (i + 1) * slab_stone + i * slab_gap + slab_gap / 2.0
        block(
            f"shop_hearth_slab_joint_{i}",
            (slab_gap, 0.11, 0.02),
            (joint_x, 0.05, slab_front),
            joint_face,
            1.0,
        )
        # The hearth camera looks down on the slab, so the joint has to read on the top face.
        block(
            f"shop_hearth_slab_joint_top_{i}",
            (slab_gap, 0.012, 0.56),
            (joint_x, 0.104, back + 0.31),
            joint_face,
            1.0,
        )
    lintel_gap = 0.014
    lintel_count = 3
    lintel_span = 0.98
    lintel_stone = (lintel_span - lintel_gap * (lintel_count - 1)) / lintel_count
    lintel_start = cx - lintel_span / 2.0
    lintel_front = mid_z - 0.01 + 0.225
    for i in range(lintel_count - 1):
        joint_x = lintel_start + (i + 1) * lintel_stone + i * lintel_gap + lintel_gap / 2.0
        block(
            f"shop_hearth_lintel_joint_{i}",
            (lintel_gap, 0.16, 0.02),
            (joint_x, 1.18, lintel_front),
            joint_face,
            1.0,
        )
    block("shop_hearth_lintel", (0.92, 0.12, 0.38), (cx, 1.18, mid_z - 0.01), joint, 1.2)
    stones_along(
        "shop_hearth_lintel_stone",
        3,
        0.98,
        0.014,
        cx,
        1.18,
        mid_z - 0.01,
        0.16,
        0.44,
        1.0,
        cut_stone,
        4,
    )
    block("shop_hearth_mantel", (1.64, 0.08, 0.50), (cx, 1.32, mid_z + 0.02), joint, 1.2)
    stones_along("shop_hearth_mantel_stone", 6, 1.70, 0.012, cx, 1.32, mid_z + 0.02, 0.12, 0.56, 0.34)
    block("shop_hearth_breast", (1.36, 0.30, 0.16), (cx, 1.55, back + 0.12), joint, 1.2)
    breast_gap = 0.012
    breast_h = (0.34 - breast_gap) / 2.0
    for course, y in enumerate((1.38 + breast_h / 2.0, 1.72 - breast_h / 2.0)):
        stones_along(f"shop_hearth_breast_c{course}", 4, 1.42, breast_gap, cx, y, back + 0.12, breast_h, 0.22, 0.32)
    # Brick firebox so the opening reads as a hearth.
    block("shop_hearth_back", (0.92, 0.86, 0.04), (cx, 0.58, back + 0.04), brick, 0.7)
    block("shop_hearth_side_l", (0.04, 0.86, 0.36), (cx - 0.46, 0.58, mid_z), brick, 0.7)
    block("shop_hearth_side_r", (0.04, 0.86, 0.36), (cx + 0.46, 0.58, mid_z), brick, 0.7)
    block("shop_hearth_floor", (0.92, 0.04, 0.36), (cx, 0.13, mid_z), bed, 0.38)
    block("shop_hearth_lintel_soot", (0.88, 0.04, 0.03), (cx, 1.06, back + 0.07), soot, 1.2)
    # The coal slab is the pale panel left of the logs. Dress that bed as soot brick.
    block("shop_hearth_ash", (0.90, 0.025, 0.34), (cx, 0.158, mid_z), bed, 0.38)
    block("shop_hearth_coals", (0.70, 0.03, 0.24), (cx, 0.17, mid_z), bed, 0.38)
    block("shop_hearth_grate", (0.78, 0.016, 0.30), (cx, 0.145, mid_z + 0.02), metal, 1.2)
    for side, dx in (("l", -0.34), ("r", 0.34)):
        block(f"shop_hearth_andiron_{side}", (0.03, 0.26, 0.03), (cx + dx, 0.28, front - 0.06), metal, 1.2)
        block(f"shop_hearth_finial_{side}", (0.05, 0.03, 0.05), (cx + dx, 0.42, front - 0.06), metal, 1.2)
    for i, dx in enumerate((-0.16, -0.05, 0.05, 0.16)):
        block(f"shop_hearth_bar_{i}", (0.014, 0.10, 0.014), (cx + dx, 0.20, front - 0.05), metal, 1.2)
    # The firebox floor front reads as a dark brick panel. An iron face and bars
    # sit in front of that brick so the grate reads as iron. Posts and finials stay.
    grate_iron = scene.material_pbr(
        "hearth_grate_iron",
        (0.07, 0.07, 0.075),
        metallic=0.82,
        roughness=0.42,
        double_sided=True,
    )
    grate_bar = scene.material_pbr(
        "hearth_grate_bar",
        (0.26, 0.26, 0.28),
        metallic=0.86,
        roughness=0.28,
        double_sided=True,
    )
    # Behind the cut log ends and the iron posts, and far enough in front of the
    # floor brick that the openings read as iron instead of the brick behind them.
    grate_z = front - 0.055
    grate_y = 0.222
    grate_h = 0.164
    block("shop_hearth_grate_face", (0.80, grate_h, 0.008), (cx, grate_y, grate_z), grate_iron, 0.4)
    block("shop_hearth_grate_rail_b", (0.82, 0.014, 0.010), (cx, grate_y - grate_h / 2.0 + 0.008, grate_z + 0.006), grate_bar, 0.3)
    block("shop_hearth_grate_rail_t", (0.82, 0.014, 0.010), (cx, grate_y + grate_h / 2.0 - 0.008, grate_z + 0.006), grate_bar, 0.3)
    block("shop_hearth_grate_rail_m", (0.82, 0.010, 0.010), (cx, grate_y, grate_z + 0.006), grate_bar, 0.3)
    for i in range(15):
        bar_x = cx - 0.37 + i * 0.0528
        block(f"shop_hearth_grate_bar_{i}", (0.014, grate_h - 0.010, 0.008), (bar_x, grate_y, grate_z + 0.007), grate_bar, 0.3)
    # The older grate bars sit in front of the iron face and read as brown strips.
    for i, dx in enumerate((-0.16, -0.05, 0.05, 0.16)):
        block(f"shop_hearth_grate_cover_{i}", (0.018, grate_h - 0.012, 0.004), (cx + dx, grate_y, front - 0.041), grate_bar, 0.3)

    # Separate round logs, crossed in the firebox, with the cut ends toward the shop.
    logs = (
        ("shop_hearth_log_0", 0.070, 0.68, (cx - 0.01, 0.25, mid_z - 0.03), 94.0, 90.0),
        ("shop_hearth_log_1", 0.062, 0.40, (cx - 0.10, 0.37, mid_z + 0.01), 6.0, 88.0),
        ("shop_hearth_log_2", 0.058, 0.38, (cx + 0.11, 0.36, mid_z + 0.00), -12.0, 86.0),
        ("shop_hearth_log_3", 0.054, 0.56, (cx + 0.01, 0.47, mid_z - 0.02), 62.0, 82.0),
    )
    for name, radius, length, position, yaw, pitch in logs:
        add_round_log(scene, name, radius, length, position, bark, wood, extras, yaw, pitch)

    # Kenney flame sprites rise through the logs. Crossed cards keep a tongue from every side.
    fires = (
        ("shop_hearth_fire_0", "flame_05", 0.50, (cx - 0.01, 0.27, mid_z + 0.01), 6.0),
        ("shop_hearth_fire_1", "flame_05", 0.50, (cx - 0.01, 0.27, mid_z + 0.01), 96.0),
        ("shop_hearth_fire_2", "flame_06", 0.42, (cx - 0.16, 0.26, mid_z + 0.03), -18.0),
        ("shop_hearth_fire_3", "flame_06", 0.42, (cx - 0.16, 0.26, mid_z + 0.03), 72.0),
        ("shop_hearth_fire_4", "flame_05", 0.38, (cx + 0.15, 0.26, mid_z + 0.02), 22.0),
        ("shop_hearth_fire_5", "flame_05", 0.38, (cx + 0.15, 0.26, mid_z + 0.02), 112.0),
        ("shop_hearth_fire_6", "flame_06", 0.32, (cx + 0.04, 0.28, mid_z - 0.02), -8.0),
        ("shop_hearth_fire_7", "flame_06", 0.32, (cx + 0.04, 0.28, mid_z - 0.02), 82.0),
    )
    for name, flame_name, height, position, yaw in fires:
        width = height * fire_aspects[flame_name]
        add_fire_card(scene, name, width, height, position, fire_mats[flame_name], extras, yaw)


def add_whitechapel_hearth_floor(scene: Scene, mats: dict) -> None:
    """Lay shop floorboards only on the patch in front of the Whitechapel hearth.

    That patch is the same wood-floor mesh as the rest of the shop, but in the hearth
    view the grain washes out and the boards read as one gray-brown slab.
    """
    extras = {"part": "floor", "dressed_trim": True, "whitechapel_hearth_floor": True}
    wood = mats["wood_floor"]
    gap = scene.material_pbr("hearth_floor_gap", (0.09, 0.07, 0.045), roughness=0.96, double_sided=True)
    x0, x1 = -3.05, -0.92
    z0, z1 = -1.875, -1.02
    span_x = x1 - x0
    span_z = z1 - z0
    cx = (x0 + x1) / 2.0
    cz = (z0 + z1) / 2.0

    def board(name, size, position):
        arrays = box_arrays(*size, tile=0.55)
        positions, normals = transform(arrays[0], arrays[1], position, 0.0)
        scene.add_mesh(name, positions, normals, arrays[2], arrays[3], wood, extras)

    # Dark bed shows in the joints so each board reads on its own.
    arrays = box_arrays(span_x, 0.006, span_z, tile=1.2)
    positions, normals = transform(arrays[0], arrays[1], (cx, 0.003, cz), 0.0)
    scene.add_mesh("shop_hearth_floor_bed", positions, normals, arrays[2], arrays[3], gap, extras)

    courses = 6
    gap_z = 0.010
    board_z = (span_z - gap_z * (courses - 1)) / courses
    gap_x = 0.008
    for course in range(courses):
        z = z0 + board_z / 2.0 + course * (board_z + gap_z)
        # Stagger the end joints so the courses do not line up as one panel.
        if course % 2 == 0:
            cuts = (x0, x0 + span_x / 3.0, x0 + 2.0 * span_x / 3.0, x1)
        else:
            cuts = (x0, x0 + span_x / 3.0 - 0.16, x0 + 2.0 * span_x / 3.0 + 0.12, x1)
        for i in range(3):
            left = cuts[i] + (gap_x / 2.0 if i else 0.0)
            right = cuts[i + 1] - (gap_x / 2.0 if i < 2 else 0.0)
            board(
                f"shop_hearth_floor_plank_{course}_{i}",
                (right - left, 0.012, board_z),
                ((left + right) / 2.0, 0.010, z),
            )


def add_whitechapel_hearth_right_wall(scene: Scene, mats: dict) -> None:
    """Face only the shop wall to the right of the Whitechapel hearth with shop brick.

    That south-wall face already uses the brick material, but in the hearth view it
    washes out to pale brick. The left hearth wall and the rest of the shop read as red brick.
    """
    extras = {"part": "wall", "dressed_trim": True, "whitechapel_hearth_right_wall": True}
    # Same brick maps as the shop, darkened so this lit face matches the red hearth wall.
    diff = scene.texture(TEX / "red_brick_03" / "diff.jpg")
    nor = scene.texture(TEX / "red_brick_03" / "nor.jpg")
    rough = scene.texture(TEX / "red_brick_03" / "rough.jpg")
    # The hearth view lights this south face harder than the left hearth wall, so the brick
    # is tinted down until it reads as the same red shop brick.
    brick = scene.material_pbr(
        "hearth_right_brick",
        (0.30, 0.18, 0.15),
        texture=diff,
        normal=nor,
        rough_tex=rough,
        roughness=1,
        double_sided=True,
    )
    # Tuck the facing behind the right jamb so the pale strip beside the stone is covered,
    # then run it up the lit south-wall face that the hearth view still sees.
    arrays = box_arrays(2.52, 2.74, 0.024, tile=1.6)
    positions, normals = transform(arrays[0], arrays[1], (-0.36, 1.37, -2.496), 0.0)
    scene.add_mesh(
        "wall_backroom_south_hearth_right_brick",
        positions,
        normals,
        arrays[2],
        arrays[3],
        brick,
        extras,
    )


def add_whitechapel_hearth_back_wall(scene: Scene, mats: dict) -> None:
    """Face only the chimney breast behind and above the Whitechapel hearth with shop brick.

    That breast is the back wall of the hearth in the hearth view, and it still reads as
    tan stone blocks. The left and right hearth walls now read as red shop brick.
    """
    extras = {"part": "wall", "dressed_trim": True, "whitechapel_hearth_back_wall": True}
    # Same brick maps and tint as the right hearth wall, so this front-lit face matches.
    diff = scene.texture(TEX / "red_brick_03" / "diff.jpg")
    nor = scene.texture(TEX / "red_brick_03" / "nor.jpg")
    rough = scene.texture(TEX / "red_brick_03" / "rough.jpg")
    brick = scene.material_pbr(
        "hearth_back_brick",
        (0.40, 0.24, 0.20),
        texture=diff,
        normal=nor,
        rough_tex=rough,
        roughness=1,
        double_sided=True,
    )
    # Cover the breast face above the mantel. The stone surround stays in front of this panel.
    arrays = box_arrays(1.44, 0.36, 0.016, tile=1.6)
    positions, normals = transform(arrays[0], arrays[1], (-2.20, 1.55, -2.248), 0.0)
    scene.add_mesh(
        "wall_backroom_hearth_back_brick",
        positions,
        normals,
        arrays[2],
        arrays[3],
        brick,
        extras,
    )
    # The hearth camera sits just above the mantel, so the breast reads as a thin
    # red strip and the stone face under it fills the view down to the opening.
    # Face that front only. Jambs, the slab, and the lip over the firebox stay stone.
    # This face is closer to the camera than the breast strip, so the brick is
    # tiled tighter until the courses match the strip and the side walls.
    arrays = box_arrays(1.70, 0.28, 0.012, tile=0.95)
    positions, normals = transform(arrays[0], arrays[1], (-2.20, 1.25, -1.928), 0.0)
    scene.add_mesh(
        "wall_backroom_hearth_back_brick_face",
        positions,
        normals,
        arrays[2],
        arrays[3],
        brick,
        extras,
    )
    # The mantel shelf shows as a pale line between the breast strip and this face.
    arrays = box_arrays(1.70, 0.016, 0.34, tile=0.95)
    positions, normals = transform(arrays[0], arrays[1], (-2.20, 1.388, -2.08), 0.0)
    scene.add_mesh(
        "wall_backroom_hearth_back_brick_shelf",
        positions,
        normals,
        arrays[2],
        arrays[3],
        brick,
        extras,
    )


def add_whitechapel_wall_closures(scene: Scene, mats: dict) -> None:
    """Close the shop faces the blockout leaves open above the dado and beside the window.

    The south wall stops at the brick dado, and the west wall is open around the window.
    Those gaps show the black background, so the upper shop reads as an untextured panel.
    Collision stays in the layout. These panels are visual only.
    """
    extras = {"part": "wall", "dressed_trim": True, "whitechapel_closure": True}
    street_extras = {"part": "mass", "dressed_trim": True, "whitechapel_closure": True}

    def panel(name, size, position, material, tile, panel_extras=extras):
        arrays = box_arrays(*size, tile=tile)
        positions, normals = transform(arrays[0], arrays[1], position, 0)
        scene.add_mesh(name, positions, normals, arrays[2], arrays[3], material, panel_extras)

    # South dado tops out at y=1.045. Carry the same brick up to the ceiling.
    panel("wall_backroom_south_upper", (6.40, 2.08, 0.18), (0.0, 2.085, -2.60), mats["brick"], 1.6)
    # West dado tops out at y=1.145 and the head starts at y=2.40. Leave the window opening.
    panel("wall_backroom_west_window_south", (0.18, 1.30, 1.30), (-3.20, 1.77, -1.95), mats["plaster"], 0.7)
    # The west return left of the hearth reads as a plain beige panel. Face only that corner with shop brick.
    panel("wall_backroom_west_hearth_brick", (0.024, 2.42, 1.28), (-3.098, 1.21, -1.94), mats["brick"], 1.6)
    panel("wall_backroom_west_window_north", (0.18, 1.30, 2.50), (-3.20, 1.77, 1.35), mats["plaster"], 0.7)
    panel("wall_backroom_west_window_sill", (0.18, 0.12, 1.40), (-3.20, 1.175, -0.60), mats["plaster"], 0.7)
    panel("wall_backroom_west_window_header", (0.18, 0.08, 1.40), (-3.20, 2.38, -0.60), mats["plaster"], 0.7)
    # The alley mouth looks through to the far side of the street. The street fronts are closer
    # and 6.5 m tall, so a matching far wall still leaves a black band of background above it.
    # Raise that wall, and close the street sides, so the alley end reads as brick.
    panel("street_back_wall", (14.0, 13.0, 0.28), (0.0, 6.5, 24.86), mats["brick"], 1.6, street_extras)
    panel("street_side_west", (0.28, 13.0, 6.40), (-7.00, 6.5, 21.86), mats["brick"], 1.6, street_extras)
    panel("street_side_east", (0.28, 13.0, 6.40), (7.00, 6.5, 21.86), mats["brick"], 1.6, street_extras)
    # Alley walls stop at 2.6 m, so the upper corners of the alley view were still background.
    panel("wall_alley_west_upper", (0.22, 9.40, 16.00), (-1.70, 7.30, 10.70), mats["brick"], 1.6)
    panel("wall_alley_east_upper", (0.22, 9.40, 16.00), (1.70, 7.30, 10.70), mats["brick"], 1.6)


# Layout lights stay as point sources. The pale boxes that marked them read as cubes on the alley end.
WHITECHAPEL_PALE_LIGHTS = {
    "light_floor_alley",
    "light_floor_alley_far",
    "light_floor_street",
    "light_floor_street_far",
}


def add_whitechapel_lantern(scene: Scene, mats: dict, name: str, wall_point, outward) -> None:
    """Wall lantern: iron plate, bracket, cap, and a glowing lamp body."""
    extras = {"part": "prop", "dressed_trim": True, "whitechapel_lantern": True}
    wx, wy, wz = wall_point
    ox, oy, oz = outward
    iron = mats["metal"]
    lamp = mats["lamp"]
    brass = mats["brass"]

    def box(part, size, offset):
        add_box(
            scene,
            f"{name}_{part}",
            size,
            (wx + ox * offset[0] + oz * offset[2], wy + offset[1], wz + oz * offset[0] - ox * offset[2]),
            0.0 if abs(ox) > 0.5 else 90.0,
            lamp if part == "glass" else brass if part == "finial" else iron,
            extras,
        )

    # Local offsets: x along the outward normal, z along the wall.
    box("plate", (0.05, 0.36, 0.20), (0.03, 0.12, 0.0))
    box("arm", (0.28, 0.045, 0.045), (0.18, 0.24, 0.0))
    box("hook", (0.035, 0.12, 0.035), (0.32, 0.16, 0.0))
    box("cap", (0.22, 0.05, 0.22), (0.32, 0.06, 0.0))
    box("glass", (0.16, 0.24, 0.16), (0.32, -0.10, 0.0))
    box("base", (0.20, 0.045, 0.20), (0.32, -0.24, 0.0))
    box("finial", (0.05, 0.06, 0.05), (0.32, 0.11, 0.0))
    for i, (sx, sz) in enumerate(((-0.07, -0.07), (-0.07, 0.07), (0.07, -0.07), (0.07, 0.07))):
        box(f"bar_{i}", (0.022, 0.24, 0.022), (0.32 + sx, -0.10, sz))


def add_whitechapel_lanterns(scene: Scene, mats: dict) -> None:
    # Inner faces of the alley walls, and the street end wall, so the fixtures sit on brick.
    add_whitechapel_lantern(scene, mats, "alley_lantern_near", (-1.59, 2.28, 10.50), (1.0, 0.0, 0.0))
    add_whitechapel_lantern(scene, mats, "alley_lantern_far", (1.59, 2.28, 15.09), (-1.0, 0.0, 0.0))
    extras = {"part": "prop", "dressed_trim": True, "whitechapel_lantern": True}
    add_box(scene, "alley_lamp_post_cap", (0.24, 0.05, 0.24), (-1.35, 2.46, 8.40), 0.0, mats["metal"], extras)
    add_box(scene, "alley_lamp_post_glass", (0.16, 0.26, 0.16), (-1.35, 2.30, 8.40), 0.0, mats["lamp"], extras)
    add_box(scene, "alley_lamp_post_base", (0.22, 0.04, 0.22), (-1.35, 2.15, 8.40), 0.0, mats["metal"], extras)
    add_box(scene, "alley_lamp_post_finial", (0.05, 0.07, 0.05), (-1.35, 2.52, 8.40), 0.0, mats["brass"], extras)
    add_whitechapel_lantern(scene, mats, "street_lantern_mid", (0.0, 2.42, 24.72), (0.0, 0.0, -1.0))
    add_whitechapel_lantern(scene, mats, "street_lantern_east", (3.92, 2.42, 24.72), (0.0, 0.0, -1.0))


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
        if slug == "whitechapel_apothecary" and module["id"] in WHITECHAPEL_PALE_LIGHTS:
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
            scene.add_empty(module["id"], module["position"], extras)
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
        add_whitechapel_wall_closures(scene, mats)
        add_whitechapel_lanterns(scene, mats)
        add_whitechapel_hearth(scene, mats)
        add_whitechapel_hearth_floor(scene, mats)
        add_whitechapel_hearth_right_wall(scene, mats)
        add_whitechapel_hearth_back_wall(scene, mats)
    elif slug == "baker_street_221b":
        add_fireplace(scene, mats, "parlor_hearth", (-2.3, hearth_center_z(-10.22, 1.88)), 2.90, 1.88, 0.0)
    elif slug == "scotland_yard":
        add_yard_masonry(scene, layout["modules"], mats)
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
