"""Minimal glTF 2.0 / GLB writer. Original project code, MIT."""

from __future__ import annotations

import json
import math
import struct
from typing import Iterable


def _pad4(data: bytes, fill: bytes = b"\x00") -> bytes:
    pad = (4 - (len(data) % 4)) % 4
    return data + fill * pad


class MeshBuffer:
    def __init__(self) -> None:
        self.positions: list[float] = []
        self.normals: list[float] = []
        self.indices: list[int] = []

    def add_tri(self, a, b, c, normal) -> None:
        base = len(self.positions) // 3
        for p in (a, b, c):
            self.positions.extend(p)
            self.normals.extend(normal)
        self.indices.extend((base, base + 1, base + 2))

    def add_quad(self, a, b, c, d, normal) -> None:
        self.add_tri(a, b, c, normal)
        self.add_tri(a, c, d, normal)


def box_mesh(sx: float, sy: float, sz: float) -> MeshBuffer:
    """Axis-aligned box centered on origin. Sizes are full extents."""
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    mesh = MeshBuffer()
    faces = [
        ((-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz), (0, 0, 1)),
        ((hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz), (0, 0, -1)),
        ((-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz), (0, 1, 0)),
        ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz), (0, -1, 0)),
        ((hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (1, 0, 0)),
        ((-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz), (-1, 0, 0)),
    ]
    for a, b, c, d, n in faces:
        mesh.add_quad(a, b, c, d, n)
    return mesh


def cylinder_mesh(radius: float, height: float, segments: int = 12) -> MeshBuffer:
    mesh = MeshBuffer()
    hy = height / 2
    ring_b = []
    ring_t = []
    for i in range(segments):
        ang = (i / segments) * math.tau
        x, z = math.cos(ang) * radius, math.sin(ang) * radius
        ring_b.append((x, -hy, z))
        ring_t.append((x, hy, z))
    for i in range(segments):
        j = (i + 1) % segments
        nx = math.cos(((i + 0.5) / segments) * math.tau)
        nz = math.sin(((i + 0.5) / segments) * math.tau)
        mesh.add_quad(ring_b[i], ring_b[j], ring_t[j], ring_t[i], (nx, 0, nz))
        mesh.add_tri((0, hy, 0), ring_t[i], ring_t[j], (0, 1, 0))
        mesh.add_tri((0, -hy, 0), ring_b[j], ring_b[i], (0, -1, 0))
    return mesh


def wedge_mesh(sx: float, sy: float, sz: float) -> MeshBuffer:
    """Right-triangular prism, useful for stair cheeks and roof pitches."""
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    mesh = MeshBuffer()
    a = (-hx, -hy, -hz)
    b = (hx, -hy, -hz)
    c = (hx, -hy, hz)
    d = (-hx, -hy, hz)
    e = (-hx, hy, -hz)
    f = (hx, hy, -hz)
    mesh.add_quad(a, b, c, d, (0, -1, 0))
    mesh.add_quad(a, e, f, b, (0, 0, -1))
    mesh.add_tri(d, c, f, (0, 0.7, 0.7))
    mesh.add_tri(d, f, e, (0, 0.7, 0.7))
    mesh.add_tri(a, d, e, (-1, 0, 0))
    mesh.add_tri(b, f, c, (1, 0, 0))
    return mesh


def transform_mesh(mesh: MeshBuffer, pos, yaw_deg: float = 0.0) -> MeshBuffer:
    yaw = math.radians(yaw_deg)
    cy, sy = math.cos(yaw), math.sin(yaw)
    out = MeshBuffer()
    px, py, pz = pos
    for i in range(0, len(mesh.positions), 3):
        x, y, z = mesh.positions[i : i + 3]
        rx = x * cy + z * sy
        rz = -x * sy + z * cy
        out.positions.extend((rx + px, y + py, rz + pz))
        nx, ny, nz = mesh.normals[i : i + 3]
        out.normals.extend((nx * cy + nz * sy, ny, -nx * sy + nz * cy))
    out.indices = list(mesh.indices)
    return out


class GltfScene:
    def __init__(self, name: str) -> None:
        self.name = name
        self.meshes: list[dict] = []
        self.nodes: list[dict] = []
        self.materials: list[dict] = []
        self._mat_index: dict[tuple, int] = {}
        self.buffers_bin = bytearray()
        self.buffer_views: list[dict] = []
        self.accessors: list[dict] = []
        self.lights: list[dict] = []
        self.asset_extras: dict = {}

    def material(self, color: Iterable[float], name: str = "", emissive: Iterable[float] | None = None) -> int:
        rgba = tuple(float(c) for c in color)
        if len(rgba) == 3:
            rgba = rgba + (1.0,)
        glow = tuple(float(c) for c in emissive) if emissive else ()
        key = (rgba, name, glow)
        if key in self._mat_index:
            return self._mat_index[key]
        idx = len(self.materials)
        material = {
            "name": name or f"mat_{idx}",
            "pbrMetallicRoughness": {
                "baseColorFactor": list(rgba),
                "metallicFactor": 0.0,
                "roughnessFactor": 0.86,
            },
        }
        if glow:
            material["emissiveFactor"] = list(glow)
        if rgba[3] < 0.999:
            material["alphaMode"] = "BLEND"
        self.materials.append(material)
        self._mat_index[key] = idx
        return idx

    def _append_accessor(self, data: bytes, count: int, type_: str, component: int, target: int, minv=None, maxv=None) -> int:
        offset = len(self.buffers_bin)
        self.buffers_bin.extend(data)
        while len(self.buffers_bin) % 4:
            self.buffers_bin.append(0)
        view = {
            "buffer": 0,
            "byteOffset": offset,
            "byteLength": len(data),
            "target": target,
        }
        self.buffer_views.append(view)
        acc = {
            "bufferView": len(self.buffer_views) - 1,
            "componentType": component,
            "count": count,
            "type": type_,
        }
        if minv is not None:
            acc["min"] = minv
            acc["max"] = maxv
        self.accessors.append(acc)
        return len(self.accessors) - 1

    def add_mesh_node(self, name: str, mesh: MeshBuffer, material: int, extras: dict | None = None) -> int:
        pos = mesh.positions
        xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
        pos_acc = self._append_accessor(
            struct.pack(f"<{len(pos)}f", *pos),
            len(pos) // 3,
            "VEC3",
            5126,
            34962,
            [min(xs), min(ys), min(zs)],
            [max(xs), max(ys), max(zs)],
        )
        nrm = mesh.normals
        nrm_acc = self._append_accessor(
            struct.pack(f"<{len(nrm)}f", *nrm),
            len(nrm) // 3,
            "VEC3",
            5126,
            34962,
        )
        idx = mesh.indices
        # Use unsigned int indices.
        idx_acc = self._append_accessor(
            struct.pack(f"<{len(idx)}I", *idx),
            len(idx),
            "SCALAR",
            5125,
            34963,
        )
        self.meshes.append(
            {
                "name": name,
                "primitives": [
                    {
                        "attributes": {"POSITION": pos_acc, "NORMAL": nrm_acc},
                        "indices": idx_acc,
                        "material": material,
                    }
                ],
            }
        )
        node = {"name": name, "mesh": len(self.meshes) - 1}
        if extras:
            node["extras"] = extras
        self.nodes.append(node)
        return len(self.nodes) - 1

    def add_empty(self, name: str, translation, extras: dict | None = None, yaw_deg: float = 0.0) -> int:
        yaw = math.radians(yaw_deg)
        node = {
            "name": name,
            "translation": [float(translation[0]), float(translation[1]), float(translation[2])],
            "rotation": [0.0, math.sin(yaw / 2), 0.0, math.cos(yaw / 2)],
        }
        if extras:
            node["extras"] = extras
        self.nodes.append(node)
        return len(self.nodes) - 1

    def add_light(self, name: str, translation, light: dict) -> int:
        """Add a KHR_lights_punctual point light. Original export path, MIT."""
        index = len(self.lights)
        self.lights.append(
            {
                "name": name,
                "type": light.get("kind", "point"),
                "color": [float(c) for c in light["color"]],
                "intensity": float(light["intensity"]),
                "range": float(light.get("range", 0)),
            }
        )
        node = {
            "name": name,
            "translation": [float(translation[0]), float(translation[1]), float(translation[2])],
            "extensions": {"KHR_lights_punctual": {"light": index}},
            "extras": {
                "light_id": name,
                "role": "light",
                "lighting": light.get("lighting", "day"),
            },
        }
        self.nodes.append(node)
        return len(self.nodes) - 1

    def to_glb(self) -> bytes:
        extras = {"license": "MIT", "units": "meters", "up": "Y"}
        extras.update(self.asset_extras)
        gltf = {
            "asset": {
                "version": "2.0",
                "generator": "first-game original blockout exporter",
                "extras": extras,
            },
            "scene": 0,
            "scenes": [{"name": self.name, "nodes": list(range(len(self.nodes)))}],
            "nodes": self.nodes,
            "meshes": self.meshes,
            "materials": self.materials,
            "accessors": self.accessors,
            "bufferViews": self.buffer_views,
            "buffers": [{"byteLength": len(self.buffers_bin)}],
        }
        if self.lights:
            gltf["extensionsUsed"] = ["KHR_lights_punctual"]
            gltf["extensions"] = {"KHR_lights_punctual": {"lights": self.lights}}
        json_bytes = _pad4(json.dumps(gltf, separators=(",", ":")).encode("utf-8"), b" ")
        bin_bytes = _pad4(bytes(self.buffers_bin), b"\x00")
        total = 12 + 8 + len(json_bytes) + 8 + len(bin_bytes)
        header = struct.pack("<4sII", b"glTF", 2, total)
        json_chunk = struct.pack("<I4s", len(json_bytes), b"JSON") + json_bytes
        bin_chunk = struct.pack("<I4s", len(bin_bytes), b"BIN\x00") + bin_bytes
        return header + json_chunk + bin_chunk


def write_obj(path: str, named_meshes: list[tuple[str, MeshBuffer]]) -> None:
    lines = ["# Original blockout mesh. MIT. Editable source."]
    v_offset = 1
    for name, mesh in named_meshes:
        lines.append(f"o {name}")
        for i in range(0, len(mesh.positions), 3):
            x, y, z = mesh.positions[i : i + 3]
            lines.append(f"v {x:.5f} {y:.5f} {z:.5f}")
        for i in range(0, len(mesh.normals), 3):
            x, y, z = mesh.normals[i : i + 3]
            lines.append(f"vn {x:.5f} {y:.5f} {z:.5f}")
        for i in range(0, len(mesh.indices), 3):
            a, b, c = (mesh.indices[i + k] + v_offset for k in range(3))
            lines.append(f"f {a}//{a} {b}//{b} {c}//{c}")
        v_offset += len(mesh.positions) // 3
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
