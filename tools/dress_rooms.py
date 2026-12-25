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
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEX = ROOT / "assets" / "third_party" / "polyhaven" / "textures"
MODELS = ROOT / "assets" / "third_party" / "polyhaven" / "models"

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
    },
    "baker_street_221b": {
        "armchair",
        "armchair_back",
        "sofa",
        "tea_table",
        "prop_teapot",
        "vials_delivered",
    },
    "scotland_yard": {
        "duty_desk",
        "yard_lamp_post",
        "yard_lamp_head",
        "prop_duty_ledger",
    },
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
        {"model": "book_encyclopedia_set_01", "name": "counter_ledger", "pos": (0.95, 0.95, 0.58), "yaw": 90, "scale": (1, 1, 1)},
        {"model": "chemistry_set", "name": "counter_chemistry", "pos": (1.18, 0.95, 0.86), "yaw": 20, "scale": (1, 1, 1)},
        {"model": "painted_wooden_cabinet", "name": "shop_cabinet", "pos": (-2.72, 0.38, -0.15), "yaw": 90, "scale": (1, 1, 1)},
    ],
    "baker_street_221b": [
        {"model": "ArmChair_01", "name": "parlor_armchair", "pos": (-1.30, 2.90, -9.35), "yaw": 200, "scale": (1, 1, 1)},
        {"model": "Sofa_01", "name": "parlor_sofa", "pos": (1.75, 2.90, -8.85), "yaw": 180, "scale": (1.05, 1, 1)},
        {"model": "CoffeeTable_01", "name": "parlor_tea_table", "pos": (-0.20, 2.90, -8.45), "yaw": 0, "scale": (0.72, 0.92, 0.72)},
        {"model": "SchoolDesk_01", "name": "parlor_desk", "pos": (2.45, 2.90, -7.85), "yaw": 90, "scale": (1.15, 0.86, 1)},
        {"model": "wooden_bookshelf_worn", "name": "parlor_shelf", "pos": (2.85, 2.90, -6.35), "yaw": -90, "scale": (1, 1, 1)},
        {"model": "book_encyclopedia_set_01", "name": "tea_books", "pos": (-0.05, 3.36, -8.40), "yaw": 15, "scale": (1, 1, 1)},
        {"model": "mantel_clock_01", "name": "mantel_clock", "pos": (-2.30, 4.52, -9.85), "yaw": 0, "scale": (1, 1, 1)},
        {"model": "vintage_oil_lamp", "name": "parlor_lamp", "pos": (2.55, 3.55, -6.5), "yaw": 0, "scale": (0.7, 0.7, 0.7)},
        {"model": "painted_wooden_cabinet", "name": "parlor_cabinet", "pos": (-2.95, 3.28, -6.15), "yaw": 90, "scale": (1, 1, 1)},
    ],
    "scotland_yard": [
        {"model": "painted_wooden_table", "name": "duty_desk_mesh", "pos": (1.32, 0.0, 6.15), "yaw": 0, "scale": (0.70, 0.82, 0.78)},
        {"model": "street_lamp_01", "name": "yard_street_lamp", "pos": (2.60, 0.0, 9.40), "yaw": 0, "scale": (0.72, 0.72, 0.72)},
        {"model": "book_encyclopedia_set_01", "name": "duty_ledger_mesh", "pos": (1.42, 0.79, 6.15), "yaw": 10, "scale": (1, 1, 1)},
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

    def material_pbr(self, name: str, color, *, texture: int | None = None, normal: int | None = None, rough_tex: int | None = None, metallic=0.0, roughness=0.8, alpha=1.0, emissive=None, double_sided=False) -> int:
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


def transform(positions, normals, pos, yaw_deg):
    yaw = math.radians(yaw_deg or 0)
    cy, sy = math.cos(yaw), math.sin(yaw)
    out_p, out_n = [], []
    px, py, pz = pos
    for i in range(0, len(positions), 3):
        x, y, z = positions[i : i + 3]
        out_p.extend((x * cy + z * sy + px, y + py, -x * sy + z * cy + pz))
        nx, ny, nz = normals[i : i + 3]
        out_n.extend((nx * cy + nz * sy, ny, -nx * sy + nz * cy))
    return out_p, out_n


def material_key(module: dict) -> str:
    color = module.get("color", "plaster")
    if module.get("id") == "floor_duty":
        return "wood_floor"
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
    metal = maps("metal_plate")
    leather = maps("brown_leather")
    mats["brick"] = scene.material_pbr("brick", (1, 1, 1), texture=brick[0], normal=brick[1], rough_tex=brick[2], roughness=1, double_sided=True)
    mats["plaster"] = scene.material_pbr("plaster", (0.92, 0.86, 0.76), texture=plaster[0], normal=plaster[1], roughness=0.92, double_sided=True)
    mats["wood"] = scene.material_pbr("wood", (1, 1, 1), texture=wood[0], normal=wood[1], rough_tex=wood[2], roughness=1, double_sided=True)
    mats["wood_floor"] = scene.material_pbr("wood_floor", (1, 1, 1), texture=floor[0], normal=floor[1], rough_tex=floor[2], roughness=1, double_sided=True)
    mats["stone"] = scene.material_pbr("stone", (1, 1, 1), texture=stone[0], normal=stone[1], rough_tex=stone[2], roughness=1, double_sided=True)
    mats["metal"] = scene.material_pbr("metal", (0.55, 0.55, 0.57), texture=metal[0], normal=metal[1], metallic=0.35, roughness=0.48, double_sided=True)
    mats["lamp"] = scene.material_pbr("lamp", (0.85, 0.72, 0.42), texture=metal[0], normal=metal[1], metallic=0.2, roughness=0.4, emissive=(0.55, 0.38, 0.12), double_sided=True)
    mats["leather"] = scene.material_pbr("leather", (1, 1, 1), texture=leather[0], normal=leather[1], rough_tex=leather[2], roughness=0.7, double_sided=True)
    mats["paper"] = scene.material_pbr("paper", (0.86, 0.82, 0.72), texture=plaster[0], roughness=0.9, double_sided=True)
    mats["ember"] = scene.material_pbr("ember", (0.45, 0.16, 0.05), roughness=0.6, emissive=(0.7, 0.22, 0.05), double_sided=True)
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


def add_box(scene: Scene, name: str, size, position, yaw, material: int, extras=None) -> None:
    arrays = box_arrays(*size, tile=1.2)
    positions, normals = transform(arrays[0], arrays[1], position, yaw)
    scene.add_mesh(name, positions, normals, arrays[2], arrays[3], material, extras)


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


def add_stair_stringers(scene: Scene, modules: list[dict], material: int) -> None:
    for index, steps in enumerate(stair_runs(modules)):
        first, last = steps[0], steps[-1]
        x = first["position"][0]
        z0 = first["position"][2]
        z1 = last["position"][2]
        width = first["size"][0]
        length = abs(z1 - z0) + first["size"][2]
        height = last["position"][1] + last["size"][1] / 2
        zmid = (z0 + z1) / 2
        for side, dx in (("l", -width / 2 - 0.04), ("r", width / 2 + 0.04)):
            add_box(
                scene,
                f"stair_stringer_{index}_{side}",
                (0.06, height, length),
                (x + dx, height / 2, zmid),
                0,
                material,
                {"part": "stair_trim", "dressed_trim": True},
            )
        for step_i, (lower, upper) in enumerate(zip(steps, steps[1:])):
            riser_h = max(0.04, upper["position"][1] - lower["position"][1] - lower["size"][1] / 2)
            z = (lower["position"][2] + upper["position"][2]) / 2
            y = lower["position"][1] + lower["size"][1] / 2 + riser_h / 2
            add_box(
                scene,
                f"stair_riser_{index}_{step_i}",
                (width - 0.02, riser_h, 0.04),
                (x, y, z),
                0,
                material,
                {"part": "stair_trim", "dressed_trim": True},
            )


def dress(slug: str) -> None:
    layout = json.loads((ROOT / "source" / "layouts" / f"{slug}.json").read_text())
    scene = Scene(layout["id"])
    mats = build_materials(scene)
    hidden = HIDE[slug]
    for module in layout["modules"]:
        if module["id"] in hidden:
            continue
        kind = module.get("kind", "box")
        size = module.get("size", [1, 1, 1])
        if kind == "cylinder":
            arrays = cylinder_arrays(module.get("radius", size[0] / 2), module.get("height", size[1]))
        else:
            tile = 0.7 if material_key(module) == "plaster" else 1.6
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
    add_stair_stringers(scene, layout["modules"], mats["wood"])
    for item in PLACEMENTS[slug]:
        append_gltf(scene, MODELS / item["model"], item["name"], item["pos"], item["yaw"], item["scale"])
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
    for slug in FINISHED:
        dress(slug)


if __name__ == "__main__":
    main()
