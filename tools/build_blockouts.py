#!/usr/bin/env python3
"""Build editable opening blockouts and placeholder characters.

Reads source/layouts/*.json, writes GLB maps, OBJ sources, character GLBs,
staging files, and the asset manifest. Original geometry only. MIT.
"""

from __future__ import annotations

import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

from gltf_export import (  # noqa: E402
    GltfScene,
    box_mesh,
    cylinder_mesh,
    transform_mesh,
    wedge_mesh,
    write_obj,
)

PALETTE = {
    "brick": (0.42, 0.24, 0.20),
    "brick_dark": (0.28, 0.16, 0.14),
    "plaster": (0.62, 0.56, 0.48),
    "floor": (0.28, 0.22, 0.18),
    "wood": (0.36, 0.24, 0.14),
    "wood_dark": (0.22, 0.14, 0.10),
    "stone": (0.45, 0.44, 0.42),
    "wet": (0.30, 0.32, 0.34),
    "slate": (0.22, 0.24, 0.28),
    "iron": (0.18, 0.18, 0.20),
    "lamp": (0.78, 0.62, 0.28),
    "ember": (0.72, 0.32, 0.12),
    "glass": (0.55, 0.62, 0.66, 0.45),
    "paper": (0.72, 0.68, 0.58),
    "cloth": (0.32, 0.28, 0.26),
    "marker_spawn": (0.20, 0.70, 0.35),
    "marker_stand": (0.85, 0.55, 0.15),
    "marker_exit": (0.20, 0.72, 0.98),
    "fog": (0.55, 0.58, 0.60, 0.18),
}


def hex_rgb(value: str):
    value = value.lstrip("#")
    rgb = tuple(int(value[i : i + 2], 16) / 255 for i in (0, 2, 4))
    if len(value) == 8:
        return rgb + (int(value[6:8], 16) / 255,)
    return rgb


def color_of(entry) -> tuple:
    if isinstance(entry, str) and entry.startswith("#"):
        return hex_rgb(entry)
    if isinstance(entry, str) and entry in PALETTE:
        return PALETTE[entry]
    if isinstance(entry, (list, tuple)):
        return tuple(entry)
    return PALETTE["plaster"]


def mesh_for(module: dict):
    kind = module.get("kind", "box")
    size = module.get("size", [1, 1, 1])
    if kind == "box":
        return box_mesh(*size)
    if kind == "cylinder":
        radius = module.get("radius", size[0] / 2)
        height = module.get("height", size[1])
        return cylinder_mesh(radius, height, module.get("segments", 12))
    if kind == "wedge":
        return wedge_mesh(*size)
    raise ValueError(f"unknown module kind {kind}")


def add_marker_gizmo(scene: GltfScene, marker: dict) -> None:
    kind = marker.get("kind", "stand")
    if kind == "spawn":
        color = PALETTE["marker_spawn"]
    elif kind == "exit":
        color = PALETTE["marker_exit"]
    else:
        color = PALETTE["marker_stand"]
    mat = scene.material(color, f"gizmo_{kind}")
    pos = marker["position"]
    # Small post so spawn/stand ids are visible in a blockout pass.
    # Exit posts are taller so the doorway marker reads at map scale.
    height = 0.55 if kind == "exit" else 0.08
    radius = 0.08 if kind == "exit" else 0.06
    post = transform_mesh(cylinder_mesh(radius, height, 8), (pos[0], pos[1] + height / 2, pos[2]))
    scene.add_mesh_node(f"gizmo_{marker['id']}", post, mat, {"marker_id": marker["id"], "gizmo": True})


def build_map(layout: dict, out_glb: str, out_obj: str) -> dict:
    scene = GltfScene(layout["id"])
    named = []
    for module in layout["modules"]:
        mesh = transform_mesh(mesh_for(module), module["position"], module.get("yaw", 0))
        fixture = module.get("role") == "light" or str(module.get("id", "")).startswith("light_fixture_")
        emissive = (0.55, 0.38, 0.12) if fixture else None
        if fixture and layout.get("lighting") == "night":
            emissive = (0.36, 0.20, 0.06)
        mat = scene.material(color_of(module.get("color", "plaster")), module["id"], emissive)
        extras = {
            "module_id": module["id"],
            "editable": True,
            "role": module.get("role", "blockout"),
        }
        scene.add_mesh_node(module["id"], mesh, mat, extras)
        named.append((module["id"], mesh))
    marker_ids = []
    for marker in layout["markers"]:
        extras = {
            "marker_id": marker["id"],
            "kind": marker["kind"],
            "scene_id": marker.get("scene_id"),
            "character_id": marker.get("character_id"),
            "label": marker.get("label", marker["id"]),
        }
        if marker.get("kind") == "exit":
            extras["radius"] = marker.get("radius", 1.6)
        scene.add_empty(marker["id"], marker["position"], extras, marker.get("yaw", 0))
        add_marker_gizmo(scene, marker)
        marker_ids.append(marker["id"])
    if layout.get("lighting"):
        scene.asset_extras["lighting"] = layout["lighting"]
    for light in layout.get("lights") or []:
        scene.add_light(light["id"], light["position"], light)
    os.makedirs(os.path.dirname(out_glb), exist_ok=True)
    with open(out_glb, "wb") as fh:
        fh.write(scene.to_glb())
    write_obj(out_obj, named)
    return {
        "id": layout["id"],
        "glb": os.path.relpath(out_glb, ROOT),
        "obj": os.path.relpath(out_obj, ROOT),
        "markers": marker_ids,
        "module_count": len(layout["modules"]),
    }


def figure_parts(spec: dict) -> list[tuple[str, object, tuple]]:
    """Simple original mannequin. Distinct silhouette, not a portrait bake."""
    h = spec["height"]
    shoulder = spec["shoulder"]
    hip = spec["hip"]
    head_r = spec.get("head_radius", 0.11)
    stoop = spec.get("stoop", 0.0)
    parts = []
    skin = color_of(spec.get("skin", "#c4a48a"))
    cloth = color_of(spec["cloth"])
    hair = color_of(spec["hair"])
    accent = color_of(spec.get("accent", spec["cloth"]))
    boot = color_of(spec.get("boot", "#2a221c"))

    # Legs
    leg_h = h * 0.46
    for side, x in (("l", -hip * 0.28), ("r", hip * 0.28)):
        mesh = transform_mesh(cylinder_mesh(0.055, leg_h, 8), (x, leg_h / 2, 0))
        parts.append((f"leg_{side}", mesh, cloth))
        boot_m = transform_mesh(box_mesh(0.10, 0.08, 0.22), (x, 0.04, 0.03))
        parts.append((f"boot_{side}", boot_m, boot))
    # Pelvis / torso
    pelvis = transform_mesh(box_mesh(hip, 0.16, 0.18), (0, leg_h + 0.06, 0))
    parts.append(("pelvis", pelvis, cloth))
    torso_h = h * 0.28
    torso_y = leg_h + 0.14 + torso_h / 2
    torso = transform_mesh(box_mesh(shoulder, torso_h, 0.20), (0, torso_y - stoop * 0.15, stoop * 0.08))
    parts.append(("torso", torso, cloth))
    # Arms
    arm_h = h * 0.32
    for side, x in (("l", -shoulder * 0.58), ("r", shoulder * 0.58)):
        arm = transform_mesh(cylinder_mesh(0.04, arm_h, 8), (x, torso_y - 0.02, stoop * 0.05))
        parts.append((f"arm_{side}", arm, cloth))
        glove = transform_mesh(box_mesh(0.07, 0.08, 0.05), (x, torso_y - arm_h / 2 - 0.02, 0.02))
        parts.append((f"hand_{side}", glove, accent if spec.get("gloves") else skin))
    # Neck / head
    neck_y = torso_y + torso_h / 2 + 0.04
    head_y = neck_y + head_r + 0.02 - stoop * 0.2
    head = transform_mesh(cylinder_mesh(head_r, head_r * 1.7, 10), (0, head_y, stoop * 0.12))
    parts.append(("head", head, skin))
    hair_m = transform_mesh(
        cylinder_mesh(head_r * 1.05, spec.get("hair_height", 0.12), 10),
        (0, head_y + head_r * 0.7, stoop * 0.1 - spec.get("hair_back", 0.0)),
    )
    parts.append(("hair", hair_m, hair))
    if spec.get("hat"):
        hat = spec["hat"]
        brim = transform_mesh(
            cylinder_mesh(hat.get("brim", 0.16), 0.02, 12),
            (0, head_y + head_r * 0.85, stoop * 0.12),
        )
        crown = transform_mesh(
            cylinder_mesh(hat.get("crown", 0.10), hat.get("height", 0.10), 12),
            (0, head_y + head_r * 0.85 + hat.get("height", 0.10) / 2, stoop * 0.12),
        )
        parts.append(("hat_brim", brim, color_of(hat.get("color", "#3a3028"))))
        parts.append(("hat_crown", crown, color_of(hat.get("color", "#3a3028"))))
    if spec.get("cape"):
        cape = transform_mesh(box_mesh(shoulder * 1.05, h * 0.38, 0.04), (0, torso_y - 0.05, -0.12))
        parts.append(("coat_back", cape, cloth))
    return parts


CHARACTERS = {
    "char_mc": {
        "name": "Meg Kane placeholder",
        "height": 1.55,
        "shoulder": 0.34,
        "hip": 0.30,
        "stoop": 0.04,
        "skin": "#c9a88c",
        "cloth": "#3a3330",
        "hair": "#8a3a22",
        "accent": "#1a1412",
        "gloves": True,
        "hair_height": 0.16,
        "hair_back": 0.04,
        "hat": {"brim": 0.15, "crown": 0.10, "height": 0.09, "color": "#4a4036"},
        "notes": "Petite adult silhouette, dark coat, copper hair, wool hat and gloves.",
    },
    "char_mc_hatless": {
        "name": "Meg Kane hatless placeholder",
        "height": 1.55,
        "shoulder": 0.34,
        "hip": 0.30,
        "stoop": 0.06,
        "skin": "#c9a88c",
        "cloth": "#3a3330",
        "hair": "#8a3a22",
        "accent": "#1a1412",
        "gloves": True,
        "hair_height": 0.18,
        "hair_back": 0.05,
        "notes": "Same figure without the street hat, for the pharmacy hearth beat.",
    },
    "char_npc_harold": {
        "name": "Old Harold placeholder",
        "height": 1.66,
        "shoulder": 0.40,
        "hip": 0.34,
        "stoop": 0.16,
        "skin": "#b89578",
        "cloth": "#4a3b2c",
        "hair": "#6a6258",
        "accent": "#3a3028",
        "hat": {"brim": 0.14, "crown": 0.11, "height": 0.08, "color": "#3d2c20"},
        "notes": "Older, stooped apothecary with a flat cap.",
    },
    "char_joan": {
        "name": "Joan Watson placeholder",
        "height": 1.70,
        "shoulder": 0.38,
        "hip": 0.34,
        "skin": "#cbb49a",
        "cloth": "#2c3330",
        "hair": "#3a2a22",
        "accent": "#243028",
        "hair_height": 0.12,
        "notes": "Upright adult silhouette in a dark house cardigan.",
    },
    "char_charlotte": {
        "name": "Charlotte Holmes placeholder",
        "height": 1.76,
        "shoulder": 0.36,
        "hip": 0.32,
        "skin": "#d2c0b0",
        "cloth": "#2a2430",
        "hair": "#1a1618",
        "accent": "#1a1618",
        "hair_height": 0.28,
        "hair_back": 0.06,
        "cape": True,
        "notes": "Tall indoor silhouette, long dark hair, no outdoor hat.",
    },
    "char_clara": {
        "name": "Clara Lestrade placeholder",
        "height": 1.60,
        "shoulder": 0.32,
        "hip": 0.30,
        "skin": "#d0b49c",
        "cloth": "#4a4038",
        "hair": "#3a2c24",
        "accent": "#d8cfc2",
        "hair_height": 0.10,
        "hat": {"brim": 0.16, "crown": 0.09, "height": 0.08, "color": "#cfc3b4"},
        "notes": "Young adult house silhouette with a lace bonnet.",
    },
    "char_irene": {
        "name": "Irene Adler placeholder",
        "height": 1.72,
        "shoulder": 0.35,
        "hip": 0.33,
        "skin": "#d2b8a4",
        "cloth": "#4a2030",
        "hair": "#2a1c18",
        "accent": "#2a1c18",
        "hair_height": 0.16,
        "notes": "Dressing-room silhouette, hatless, dark wine dress.",
    },
    "char_npc_vance": {
        "name": "Evelyn Vance placeholder",
        "height": 1.68,
        "shoulder": 0.34,
        "hip": 0.31,
        "skin": "#cbb49e",
        "cloth": "#3a3c40",
        "hair": "#1c1a1c",
        "accent": "#2a2c30",
        "hair_height": 0.10,
        "hat": {"brim": 0.13, "crown": 0.09, "height": 0.08, "color": "#3a3c40"},
        "notes": "Clerk silhouette with a small hard-brim hat.",
    },
    "char_moran": {
        "name": "Colonel Moran placeholder",
        "height": 1.82,
        "shoulder": 0.46,
        "hip": 0.38,
        "skin": "#c4a488",
        "cloth": "#3a342c",
        "hair": "#3a3228",
        "accent": "#2a241c",
        "hat": {"brim": 0.16, "crown": 0.11, "height": 0.09, "color": "#3a3228"},
        "cape": True,
        "notes": "Tall hunter silhouette with a soft hat and coat.",
    },
    "char_lestrade": {
        "name": "Inspector Lestrade placeholder",
        "height": 1.74,
        "shoulder": 0.42,
        "hip": 0.36,
        "skin": "#c4a890",
        "cloth": "#2a3038",
        "hair": "#3a342c",
        "accent": "#1c2026",
        "hat": {"brim": 0.15, "crown": 0.11, "height": 0.12, "color": "#1a1c20"},
        "cape": True,
        "notes": "Inspector coat and hard-brim bowler.",
    },
    "char_judith": {
        "name": "Judith Moriarty placeholder",
        "height": 1.70,
        "shoulder": 0.34,
        "hip": 0.32,
        "skin": "#d2c0b0",
        "cloth": "#2a2030",
        "hair": "#1a1418",
        "accent": "#3a3040",
        "hair_height": 0.14,
        "hat": {"brim": 0.18, "crown": 0.10, "height": 0.11, "color": "#2a2030"},
        "notes": "Adult silhouette with a wide dark hat and long skirt line.",
    },
    "char_mycroft": {
        "name": "Mycroft Holmes placeholder",
        "height": 1.80,
        "shoulder": 0.46,
        "hip": 0.40,
        "skin": "#cbb49a",
        "cloth": "#2c3034",
        "hair": "#2a2420",
        "accent": "#1c2024",
        "hat": {"brim": 0.16, "crown": 0.11, "height": 0.12, "color": "#3a3c40"},
        "cape": True,
        "notes": "Tall broad silhouette, dark coat, grey top hat.",
    },
    "char_moriarty": {
        "name": "Moriarty salon placeholder",
        "height": 1.70,
        "shoulder": 0.34,
        "hip": 0.32,
        "skin": "#d2c0b0",
        "cloth": "#241828",
        "hair": "#1a1418",
        "accent": "#3a2038",
        "hair_height": 0.14,
        "hat": {"brim": 0.20, "crown": 0.11, "height": 0.12, "color": "#2a1830"},
        "notes": "Same adult scale as the Judith placeholder, with a wider veiled hat for the public salon id.",
    },
    "char_npc_clerk": {
        "name": "Whitehall clerk placeholder",
        "height": 1.72,
        "shoulder": 0.36,
        "hip": 0.32,
        "skin": "#cbb49a",
        "cloth": "#2a3036",
        "hair": "#2a2420",
        "accent": "#1c2024",
        "hair_height": 0.08,
        "hat": {"brim": 0.14, "crown": 0.10, "height": 0.09, "color": "#2a3036"},
        "notes": "Generic office clerk silhouette with a short hard-brim hat.",
    },
    "char_npc_night_clerk": {
        "name": "Night confidential clerk placeholder",
        "height": 1.64,
        "shoulder": 0.33,
        "hip": 0.30,
        "stoop": 0.05,
        "skin": "#c4aa90",
        "cloth": "#3a3428",
        "hair": "#4a4034",
        "accent": "#6a5a38",
        "hair_height": 0.07,
        "notes": "Indoor night clerk, hatless, brown coat and a brass collar pin. Distinct from the generic clerk.",
    },
}


def build_character(char_id: str, spec: dict, out_glb: str, out_obj: str) -> dict:
    scene = GltfScene(char_id)
    named = []
    for name, mesh, color in figure_parts(spec):
        mat = scene.material(color, f"{char_id}_{name}")
        scene.add_mesh_node(name, mesh, mat, {"character_id": char_id, "part": name})
        named.append((name, mesh))
    scene.add_empty(
        f"root_{char_id}",
        (0, 0, 0),
        {"character_id": char_id, "kind": "character_root", "height_m": spec["height"]},
    )
    os.makedirs(os.path.dirname(out_glb), exist_ok=True)
    with open(out_glb, "wb") as fh:
        fh.write(scene.to_glb())
    write_obj(out_obj, named)
    return {
        "id": char_id,
        "glb": os.path.relpath(out_glb, ROOT),
        "obj": os.path.relpath(out_obj, ROOT),
        "height_m": spec["height"],
    }


def load_layouts() -> list[dict]:
    folder = os.path.join(ROOT, "source", "layouts")
    layouts = []
    for name in sorted(os.listdir(folder)):
        if name.endswith(".json"):
            with open(os.path.join(folder, name), encoding="utf-8") as fh:
                layouts.append(json.load(fh))
    return layouts


def write_json(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def main() -> None:
    layouts = load_layouts()
    maps = []
    for layout in layouts:
        slug = layout["slug"]
        maps.append(
            build_map(
                layout,
                os.path.join(ROOT, "assets", "maps", f"{slug}.glb"),
                os.path.join(ROOT, "source", "obj", f"{slug}.obj"),
            )
        )
    chars = []
    for char_id, spec in CHARACTERS.items():
        chars.append(
            build_character(
                char_id,
                spec,
                os.path.join(ROOT, "assets", "characters", f"{char_id}.glb"),
                os.path.join(ROOT, "source", "obj", f"{char_id}.obj"),
            )
        )

    manifest = {
        "project": "FOG_SCARLET_V22 opening blockouts",
        "units": "meters",
        "up": "Y",
        "format": "glTF 2.0 binary (.glb)",
        "policy": [
            "Original geometry generated in this repository.",
            "No majo-no-tabitabi fan models.",
            "No 2D portraits used as 3D models.",
            "No Kenney, KayKit, or MakeHuman meshes in this pass; placeholders are original and editable.",
        ],
        "assets": [],
    }
    for item in maps:
        manifest["assets"].append(
            {
                "id": item["id"],
                "kind": "map",
                "files": [item["glb"], item["obj"]],
                "source": "original geometry authored in source/layouts and tools/build_blockouts.py",
                "license": "MIT",
                "license_file": "LICENSE",
                "editable": True,
                "markers": item["markers"],
            }
        )
    for item in chars:
        spec = CHARACTERS[item["id"]]
        manifest["assets"].append(
            {
                "id": item["id"],
                "kind": "character_placeholder",
                "files": [item["glb"], item["obj"]],
                "source": "original mannequin geometry in tools/build_blockouts.py",
                "license": "MIT",
                "license_file": "LICENSE",
                "editable": True,
                "notes": spec["notes"],
            }
        )
    manifest["assets"].append(
        {
            "id": "viewer_three",
            "kind": "runtime_library",
            "files": [
                "viewer/vendor/three.module.js",
                "viewer/vendor/loaders/GLTFLoader.js",
                "viewer/vendor/utils/BufferGeometryUtils.js",
            ],
            "source": "three.js",
            "license": "MIT",
            "license_file": "assets/licenses/three-LICENSE.txt",
            "editable": False,
        }
    )
    write_json(os.path.join(ROOT, "assets", "manifest.json"), manifest)

    catalog = {
        "maps": [
            {
                "id": loc_id,
                "slug": layout["slug"],
                "title": layout["title"],
                "glb": f"assets/maps/{layout['slug']}.glb",
                "spawn": next(m["id"] for m in layout["markers"] if m["kind"] == "spawn"),
            }
            for layout in layouts
            for loc_id in [layout["id"], *layout.get("also_ids", [])]
        ],
        "characters": [
            {"id": cid, "glb": f"assets/characters/{cid}.glb", "name": spec["name"]}
            for cid, spec in CHARACTERS.items()
        ],
        "scenes": [],
    }
    staging_dir = os.path.join(ROOT, "data", "staging")
    if os.path.isdir(staging_dir):
        for name in sorted(os.listdir(staging_dir)):
            if name.endswith(".json"):
                with open(os.path.join(staging_dir, name), encoding="utf-8") as fh:
                    catalog["scenes"].append(json.load(fh))
    write_json(os.path.join(ROOT, "data", "catalog.json"), catalog)
    print(f"built {len(maps)} maps and {len(chars)} characters")


if __name__ == "__main__":
    main()
