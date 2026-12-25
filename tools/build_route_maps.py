#!/usr/bin/env python3
"""Build route blockout maps, new placeholder figures, and staging.

Reused opening maps stay as copied meshes. New places are original geometry.
MIT. No majo-no-tabitabi models and no 2D portraits as 3D.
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
    write_obj,
)
from route_lights import lights_for  # noqa: E402
from route_props import props_for  # noqa: E402
from route_places import (  # noqa: E402
    NEW_CHARACTERS,
    PLACES,
    REUSE_NOTES,
    REUSE_SCENES,
    REUSED_CAST,
    REUSED_MAPS,
    SPEAKERS,
    character_for,
)

PALETTE = {
    "brick": (0.42, 0.24, 0.20),
    "plaster": (0.62, 0.56, 0.48),
    "floor": (0.28, 0.22, 0.18),
    "wood": (0.36, 0.24, 0.14),
    "stone": (0.45, 0.44, 0.42),
    "wet": (0.30, 0.32, 0.34),
    "iron": (0.18, 0.18, 0.20),
    "lamp": (0.78, 0.62, 0.28),
    "water": (0.18, 0.24, 0.28),
    "marker_spawn": (0.20, 0.70, 0.35),
    "marker_stand": (0.85, 0.55, 0.15),
    "marker_exit": (0.25, 0.55, 0.85),
    "paper": (0.72, 0.68, 0.58),
    "glass": (0.55, 0.62, 0.66),
    "cloth": (0.32, 0.28, 0.26),
    "slate": (0.22, 0.24, 0.28),
    "ember": (0.72, 0.32, 0.12),
}


def color_of(entry):
    if isinstance(entry, str) and entry.startswith("#"):
        value = entry.lstrip("#")
        return tuple(int(value[i : i + 2], 16) / 255 for i in (0, 2, 4))
    if isinstance(entry, str) and entry in PALETTE:
        return PALETTE[entry]
    if isinstance(entry, (list, tuple)):
        return tuple(entry)
    return PALETTE["plaster"]


def mesh_for(module):
    kind = module.get("kind", "box")
    size = module.get("size", [1, 1, 1])
    if kind == "box":
        return box_mesh(*size)
    if kind == "cylinder":
        return cylinder_mesh(module.get("radius", size[0] / 2), module.get("height", size[1]), module.get("segments", 12))
    raise ValueError(kind)


def add_marker_gizmo(scene, marker):
    kind = marker.get("kind", "stand")
    if kind == "spawn":
        color = PALETTE["marker_spawn"]
    elif kind == "exit":
        color = PALETTE["marker_exit"]
    else:
        color = PALETTE["marker_stand"]
    mat = scene.material(color, f"gizmo_{kind}")
    pos = marker["position"]
    post = transform_mesh(cylinder_mesh(0.06, 0.08, 8), (pos[0], pos[1] + 0.04, pos[2]))
    scene.add_mesh_node(f"gizmo_{marker['id']}", post, mat, {"marker_id": marker["id"], "gizmo": True})


def build_map(layout, out_glb, out_obj):
    scene = GltfScene(layout["id"])
    named = []
    for module in layout["modules"]:
        mesh = transform_mesh(mesh_for(module), module["position"], module.get("yaw", 0))
        mat = scene.material(color_of(module.get("color", "plaster")), module["id"])
        extras = {
            "module_id": module["id"],
            "editable": True,
            "role": module.get("role", "blockout"),
        }
        if module.get("walk"):
            extras["walk"] = module["walk"]
        scene.add_mesh_node(
            module["id"],
            mesh,
            mat,
            extras,
        )
        named.append((module["id"], mesh))
    lights = layout.get("lights") or []
    if lights:
        scene.asset_extras["lighting"] = lights[0].get("mood", "day")
    for light in lights:
        scene.add_light(
            light["id"],
            light["position"],
            light,
            {"kind": "light", "lighting_mood": light.get("mood", "day"), "light_id": light["id"]},
        )
    marker_ids = []
    for marker in layout["markers"]:
        scene.add_empty(
            marker["id"],
            marker["position"],
            {
                "marker_id": marker["id"],
                "kind": marker["kind"],
                "scene_id": marker.get("scene_id"),
                "character_id": marker.get("character_id"),
                "label": marker.get("label", marker["id"]),
            },
            marker.get("yaw", 0),
        )
        add_marker_gizmo(scene, marker)
        marker_ids.append(marker["id"])
    os.makedirs(os.path.dirname(out_glb), exist_ok=True)
    with open(out_glb, "wb") as fh:
        fh.write(scene.to_glb())
    write_obj(out_obj, named)
    return marker_ids


def box(mid, size, pos, color, role="blockout"):
    return {"id": mid, "kind": "box", "size": size, "position": pos, "color": color, "role": role}


def cylinder(mid, radius, height, pos, color, role="prop"):
    return {
        "id": mid,
        "kind": "cylinder",
        "radius": radius,
        "height": height,
        "size": [radius * 2, height, radius * 2],
        "position": pos,
        "color": color,
        "role": role,
    }


def template(kind):
    """Return modules and named anchors: spawn, table, left, right, far."""
    if kind == "vehicle":
        modules = [
            box("floor", [2.4, 0.08, 4.6], [0, -0.04, 0], "wood", "floor"),
            box("wall_l", [0.08, 1.8, 4.6], [-1.2, 0.9, 0], "wood", "wall"),
            box("wall_r", [0.08, 1.8, 4.6], [1.2, 0.9, 0], "wood", "wall"),
            box("wall_f", [2.4, 1.8, 0.08], [0, 0.9, -2.3], "wood", "wall"),
            box("wall_b", [2.4, 1.1, 0.08], [0, 0.55, 2.3], "wood", "wall"),
            box("seat_l", [0.7, 0.4, 1.2], [-0.55, 0.28, -0.4], "wood", "prop"),
            box("seat_r", [0.7, 0.4, 1.2], [0.55, 0.28, 0.8], "wood", "prop"),
            cylinder("lamp", 0.06, 0.12, [0, 1.6, 0], "lamp"),
        ]
        anchors = {"spawn": [0, 0, 1.6], "table": [0, 0, 0.2], "left": [-0.55, 0, -0.4], "right": [0.55, 0, 0.8], "far": [0, 0, -1.5]}
        return modules, anchors
    if kind == "alley":
        modules = [
            box("floor", [4.2, 0.1, 12.0], [0, -0.05, 0], "wet", "floor"),
            box("wall_l", [0.2, 3.2, 12.0], [-2.1, 1.6, 0], "brick", "wall"),
            box("wall_r", [0.2, 3.2, 12.0], [2.1, 1.6, 0], "brick", "wall"),
            box("stall", [1.4, 1.1, 0.8], [-1.1, 0.55, -2.2], "wood", "prop"),
            box("canopy", [1.8, 0.08, 1.4], [-1.0, 2.2, -2.2], "wood", "prop"),
            cylinder("lamp", 0.07, 2.4, [1.4, 1.2, 1.5], "iron"),
            box("lamp_head", [0.18, 0.18, 0.18], [1.4, 2.4, 1.5], "lamp", "prop"),
        ]
        anchors = {"spawn": [0, 0, 4.2], "table": [-0.4, 0, -1.6], "left": [-1.0, 0, -2.0], "right": [1.1, 0, -1.4], "far": [0.2, 0, -4.6]}
        return modules, anchors
    if kind == "dock":
        modules = [
            box("quay", [8.0, 0.16, 6.0], [0, -0.08, 1.2], "stone", "floor"),
            box("water", [10.0, 0.08, 4.0], [0, -0.2, -3.6], "water", "water"),
            box("pier", [2.2, 0.12, 4.4], [0, 0.02, -2.4], "wood", "floor"),
            box("shed", [3.2, 2.4, 2.6], [-2.2, 1.2, 2.2], "brick", "wall"),
            box("shed_floor", [3.0, 0.08, 2.4], [-2.2, 0.04, 2.2], "wood", "floor"),
            box("crate", [0.8, 0.7, 0.8], [1.6, 0.4, 1.4], "wood", "prop"),
            cylinder("bollard", 0.12, 0.7, [1.1, 0.35, -1.2], "iron"),
            cylinder("lamp", 0.07, 2.6, [2.6, 1.3, 2.4], "iron"),
            box("lamp_head", [0.18, 0.18, 0.18], [2.6, 2.6, 2.4], "lamp", "prop"),
        ]
        anchors = {"spawn": [0.2, 0, 3.4], "table": [1.4, 0, 1.2], "left": [-1.6, 0, 2.0], "right": [0.1, 0, -1.6], "far": [0, 0, -3.4]}
        return modules, anchors
    if kind == "tunnel":
        modules = [
            box("floor", [3.2, 0.1, 10.0], [0, -0.05, 0], "wet", "floor"),
            box("wall_l", [0.2, 2.4, 10.0], [-1.6, 1.2, 0], "brick", "wall"),
            box("wall_r", [0.2, 2.4, 10.0], [1.6, 1.2, 0], "brick", "wall"),
            box("arch", [3.2, 0.2, 10.0], [0, 2.4, 0], "brick", "wall"),
            box("grate", [2.4, 1.6, 0.08], [0, 0.8, -4.6], "iron", "prop"),
            cylinder("lamp", 0.06, 0.2, [0.8, 2.0, 1.0], "lamp"),
        ]
        anchors = {"spawn": [0, 0, 3.6], "table": [0, 0, 0.4], "left": [-0.7, 0, 0.2], "right": [0.7, 0, -0.6], "far": [0, 0, -3.6]}
        return modules, anchors
    if kind == "tower":
        modules = [
            box("floor", [5.0, 0.12, 5.0], [0, -0.06, 0], "stone", "floor"),
            box("wall_n", [5.0, 4.2, 0.2], [0, 2.1, -2.5], "brick", "wall"),
            box("wall_s", [5.0, 4.2, 0.2], [0, 2.1, 2.5], "brick", "wall"),
            box("wall_e", [0.2, 4.2, 5.0], [2.5, 2.1, 0], "brick", "wall"),
            box("wall_w", [0.2, 4.2, 5.0], [-2.5, 2.1, 0], "brick", "wall"),
            box("stair", [1.2, 1.6, 2.4], [-1.4, 0.8, 0.2], "wood", "prop"),
            box("loft", [2.4, 0.1, 2.0], [1.0, 2.2, -0.8], "wood", "floor"),
            cylinder("bell", 0.35, 0.5, [1.0, 2.6, -0.8], "iron"),
        ]
        anchors = {"spawn": [0, 0, 1.6], "table": [0.8, 0, 0.4], "left": [-0.6, 0, 0.2], "right": [1.0, 0, -0.6], "far": [0.2, 0, -1.6]}
        return modules, anchors
    # interior and cellar
    wall = "brick" if kind == "cellar" else "plaster"
    floor = "stone" if kind == "cellar" else "wood"
    h = 2.4 if kind == "cellar" else 3.0
    modules = [
        box("floor", [6.0, 0.1, 5.2], [0, -0.05, 0], floor, "floor"),
        box("wall_n", [6.0, h, 0.16], [0, h / 2, -2.6], wall, "wall"),
        box("wall_s", [6.0, h, 0.16], [0, h / 2, 2.6], wall, "wall"),
        box("wall_e", [0.16, h, 5.2], [3.0, h / 2, 0], wall, "wall"),
        box("wall_w", [0.16, h, 5.2], [-3.0, h / 2, 0], wall, "wall"),
        box("table", [1.6, 0.72, 0.8], [0, 0.36, -0.4], "wood", "prop"),
        box("shelf", [1.8, 1.6, 0.3], [-2.4, 0.8, -1.6], "wood", "prop"),
        cylinder("lamp", 0.06, 0.16, [0.2, h - 0.3, 0], "lamp"),
    ]
    if kind == "cellar":
        modules.append(box("iron_door", [1.1, 2.0, 0.08], [0, 1.0, 2.5], "iron", "prop"))
        modules.append(cylinder("brazier", 0.22, 0.4, [1.6, 0.2, -1.4], "iron"))
    anchors = {"spawn": [0, 0, 1.7], "table": [0, 0, 0.4], "left": [-1.1, 0, -0.3], "right": [1.1, 0, -0.3], "far": [0.2, 0, -1.7]}
    return modules, anchors


def figure_parts(spec):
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
    leg_h = h * 0.46
    for side, x in (("l", -hip * 0.28), ("r", hip * 0.28)):
        parts.append((f"leg_{side}", transform_mesh(cylinder_mesh(0.055, leg_h, 8), (x, leg_h / 2, 0)), cloth))
        parts.append((f"boot_{side}", transform_mesh(box_mesh(0.10, 0.08, 0.22), (x, 0.04, 0.03)), boot))
    parts.append(("pelvis", transform_mesh(box_mesh(hip, 0.16, 0.18), (0, leg_h + 0.06, 0)), cloth))
    torso_h = h * 0.28
    torso_y = leg_h + 0.14 + torso_h / 2
    parts.append(("torso", transform_mesh(box_mesh(shoulder, torso_h, 0.20), (0, torso_y - stoop * 0.15, stoop * 0.08)), cloth))
    arm_h = h * 0.32
    for side, x in (("l", -shoulder * 0.58), ("r", shoulder * 0.58)):
        parts.append((f"arm_{side}", transform_mesh(cylinder_mesh(0.04, arm_h, 8), (x, torso_y - 0.02, stoop * 0.05)), cloth))
        parts.append((f"hand_{side}", transform_mesh(box_mesh(0.07, 0.08, 0.05), (x, torso_y - arm_h / 2 - 0.02, 0.02)), skin))
    neck_y = torso_y + torso_h / 2 + 0.04
    head_y = neck_y + head_r + 0.02 - stoop * 0.2
    parts.append(("head", transform_mesh(cylinder_mesh(head_r, head_r * 1.7, 10), (0, head_y, stoop * 0.12)), skin))
    parts.append((
        "hair",
        transform_mesh(
            cylinder_mesh(head_r * 1.05, spec.get("hair_height", 0.12), 10),
            (0, head_y + head_r * 0.7, stoop * 0.1 - spec.get("hair_back", 0.0)),
        ),
        hair,
    ))
    if spec.get("hat"):
        hat = spec["hat"]
        parts.append(("hat_brim", transform_mesh(cylinder_mesh(hat.get("brim", 0.16), 0.02, 12), (0, head_y + head_r * 0.85, stoop * 0.12)), color_of(hat.get("color", "#3a3028"))))
        parts.append(("hat_crown", transform_mesh(cylinder_mesh(hat.get("crown", 0.10), hat.get("height", 0.10), 12), (0, head_y + head_r * 0.85 + hat.get("height", 0.10) / 2, stoop * 0.12)), color_of(hat.get("color", "#3a3028"))))
    if spec.get("cape"):
        parts.append(("coat_back", transform_mesh(box_mesh(shoulder * 1.05, h * 0.38, 0.04), (0, torso_y - 0.05, -0.12)), cloth))
    return parts


def build_character(char_id, spec):
    scene = GltfScene(char_id)
    named = []
    for name, mesh, color in figure_parts(spec):
        mat = scene.material(color, f"{char_id}_{name}")
        scene.add_mesh_node(name, mesh, mat, {"character_id": char_id, "part": name})
        named.append((name, mesh))
    scene.add_empty(f"root_{char_id}", (0, 0, 0), {"character_id": char_id, "kind": "character_root", "height_m": spec["height"]})
    glb = os.path.join(ROOT, "assets", "characters", f"{char_id}.glb")
    obj = os.path.join(ROOT, "source", "obj", f"{char_id}.obj")
    os.makedirs(os.path.dirname(glb), exist_ok=True)
    os.makedirs(os.path.dirname(obj), exist_ok=True)
    with open(glb, "wb") as fh:
        fh.write(scene.to_glb())
    write_obj(obj, named)


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


OLD_SPEAKERS = {
    "MEG": "char_mc",
    "meg": "char_mc",
    "char_mc": "char_mc",
    "JUDITH": "char_judith",
    "char_judith": "char_judith",
    "CHARLOTTE": "char_charlotte",
    "char_charlotte": "char_charlotte",
    "JOAN": "char_joan",
    "joan": "char_joan",
    "char_joan": "char_joan",
    "IRENE": "char_irene",
    "irene": "char_irene",
    "char_irene": "char_irene",
    "CLARA": "char_clara",
    "char_clara": "char_clara",
    "LESTRADE": "char_lestrade",
    "MYCROFT": "char_mycroft",
    "mycroft": "char_mycroft",
    "char_mycroft": "char_mycroft",
    "MORAN": "char_moran",
    "moran": "char_moran",
    "EVELYN": "char_npc_vance",
    "VANCE": "char_npc_vance",
    "OLD_HAROLD": "char_npc_harold",
    "harold": "char_npc_harold",
    "char_harold": "char_npc_harold",
    "hudson": "char_npc_hudson",
}
OLD_HINTS = (
    (("COACH", "CAB", "CARRIAGE", "driver"), "char_npc_coachman"),
    (("DOCK", "BARGE", "BOAT", "PILOT", "FERRY", "WHARF", "TUG", "LOCK", "SLUICE", "PORT", "PIER"), "char_npc_dockhand"),
    (("GUARD", "WATCH", "CONSTABLE", "INSPECTOR", "POLICE", "SENTRY", "GENDARME", "PATROL"), "char_npc_guard"),
    (("SHOP", "PAWN", "BOOK", "STALL", "WATCHMAKER", "LAUNDRESS"), "char_npc_shopkeeper"),
    (("PRINT", "TYPESET"), "char_npc_printer"),
    (("OFFICER", "CUSTOMS", "AUDIT", "HOME_OFFICE", "CLERK", "SECRETARY", "COURIER", "REGISTRAR"), "char_npc_clerk"),
)


def old_character_for(speaker):
    if not speaker:
        return "char_npc_clerk"
    if speaker in OLD_SPEAKERS:
        return OLD_SPEAKERS[speaker]
    upper = speaker.upper()
    for hints, char_id in OLD_HINTS:
        if any(h.upper() in upper for h in hints):
            return char_id
    return "char_npc_clerk"


PERSON_RADIUS = 0.28
MARKER_PAD = 0.30
DOOR_GAP = 0.9
PATH_STEP = 0.1
TALK_RADIUS = 2.4
EXIT_GAP = 1.2
WALK_FLOOR = "floor"
WALK_SOLID = "solid"
WALK_MARKS = (WALK_FLOOR, WALK_SOLID)
WALKABLE_ROLES = ("floor", "water")


def module_bounds(module):
    pos = module["position"]
    if module.get("kind") == "cylinder":
        radius = module.get("radius", module.get("size", [0.2, 1, 0.2])[0] / 2)
        height = module.get("height", module.get("size", [0, 1, 0])[1])
        return (
            pos[0] - radius,
            pos[0] + radius,
            pos[1] - height / 2,
            pos[1] + height / 2,
            pos[2] - radius,
            pos[2] + radius,
        )
    sx, sy, sz = module["size"]
    return (
        pos[0] - sx / 2,
        pos[0] + sx / 2,
        pos[1] - sy / 2,
        pos[1] + sy / 2,
        pos[2] - sz / 2,
        pos[2] + sz / 2,
    )


def walk_mark_for(module):
    """Walkable floor for ground and water. Every other module is a blocking solid."""
    role = module.get("role") or ""
    return WALK_FLOOR if role in WALKABLE_ROLES else WALK_SOLID


def mark_walk(module):
    module["walk"] = walk_mark_for(module)
    return module


def mark_modules(modules):
    for module in modules:
        mark_walk(module)
    return modules


def unmarked_walk(module):
    return module.get("walk") not in WALK_MARKS


def blocks_walk(module):
    mark = module.get("walk")
    if mark == WALK_FLOOR:
        return False
    if mark == WALK_SOLID or mark:
        _x0, _x1, y0, y1, _z0, _z1 = module_bounds(module)
        return y1 > 0.28 and y0 < 1.7
    # Copied opening maps have no walk mark. Keep the role rule for those meshes.
    role = module.get("role") or ""
    if role in WALKABLE_ROLES:
        return False
    _x0, _x1, y0, y1, _z0, _z1 = module_bounds(module)
    return y1 > 0.28 and y0 < 1.7


def is_movable(module):
    role = module.get("role") or ""
    return role in ("prop", "door")


def open_dock_shed(modules):
    """Open the solid dock shed so the left stand is inside a room with a door gap.

    The left stand sits inside the solid shed wall. Props cannot free it.
    Wall panels stay, and the quay-facing gap is 1.2 m with the leaf parked clear.
    """
    opened = []
    gap = 1.2
    for module in modules:
        if module.get("id") != "shed" or module.get("role") != "wall":
            opened.append(module)
            continue
        cx, _cy, cz = module["position"]
        sx, sy, sz = module["size"]
        thick = 0.16
        x0, x1 = cx - sx / 2, cx + sx / 2
        z0, z1 = cz - sz / 2, cz + sz / 2
        gap_z0 = 2.0 - gap / 2
        gap_z1 = 2.0 + gap / 2
        color = module.get("color", "brick")
        opened.extend([
            box("shed_wall_w", [thick, sy, sz], [x0 + thick / 2, sy / 2, cz], color, "wall"),
            box("shed_wall_n", [sx, sy, thick], [cx, sy / 2, z1 - thick / 2], color, "wall"),
            box("shed_wall_s", [sx, sy, thick], [cx, sy / 2, z0 + thick / 2], color, "wall"),
            box("shed_wall_e_s", [thick, sy, max(0.2, gap_z0 - z0)], [x1 - thick / 2, sy / 2, (z0 + gap_z0) / 2], color, "wall"),
            box("shed_wall_e_n", [thick, sy, max(0.2, z1 - gap_z1)], [x1 - thick / 2, sy / 2, (gap_z1 + z1) / 2], color, "wall"),
            box("shed_door_leaf", [0.08, 2.0, 0.7], [x1 + 0.7, 1.0, z0 - 0.15], "wood", "door"),
        ])
    return opened


def is_door_leaf(module):
    if not is_movable(module):
        return False
    mid = module.get("id") or ""
    if module.get("role") == "door":
        return True
    return any(token in mid for token in ("door", "gate", "leaf")) and "wheel" not in mid and "plate" not in mid


def overlaps_xz(module, other):
    ax0, ax1, _ay0, _ay1, az0, az1 = module_bounds(module)
    bx0, bx1, _by0, _by1, bz0, bz1 = module_bounds(other)
    return ax0 < bx1 and ax1 > bx0 and az0 < bz1 and az1 > bz0


def covers_marker(module, marker, pad=MARKER_PAD):
    x0, x1, _y0, _y1, z0, z1 = module_bounds(module)
    px, pz = marker["position"][0], marker["position"][2]
    return x0 - pad <= px <= x1 + pad and z0 - pad <= pz <= z1 + pad


def hits_immovable(module, modules):
    for other in modules:
        if other is module or is_movable(other) or not blocks_walk(other):
            continue
        if overlaps_xz(module, other):
            return True
    return False


def map_limits(modules):
    xs, zs = [], []
    for module in modules:
        x0, x1, _y0, _y1, z0, z1 = module_bounds(module)
        xs.extend((x0, x1))
        zs.extend((z0, z1))
    return min(xs), max(xs), min(zs), max(zs)


def inside_map(module, limits):
    minx, maxx, minz, maxz = limits
    x0, x1, _y0, _y1, z0, z1 = module_bounds(module)
    return x0 >= minx - 0.05 and x1 <= maxx + 0.05 and z0 >= minz - 0.05 and z1 <= maxz + 0.05


def placement_ok(module, modules, markers, limits):
    if not inside_map(module, limits):
        return False
    if hits_immovable(module, modules):
        return False
    return not any(covers_marker(module, marker) for marker in markers)


def candidate_offsets(max_shift=4.2, step=0.15):
    offsets = [(0.0, 0.0)]
    steps = int(max_shift / step)
    for ring in range(1, steps + 1):
        dist = ring * step
        for ix in range(-ring, ring + 1):
            for iz in range(-ring, ring + 1):
                if max(abs(ix), abs(iz)) != ring:
                    continue
                offsets.append((round(ix * step, 3), round(iz * step, 3)))
        offsets.append((dist, 0.0))
    offsets.sort(key=lambda item: item[0] * item[0] + item[1] * item[1])
    return offsets


OFFSETS = candidate_offsets()


def blocked_cells(modules, bounds, step, radius, ignore_ids=None):
    minx, maxx, minz, maxz = bounds
    nx = int(round((maxx - minx) / step)) + 1
    nz = int(round((maxz - minz) / step)) + 1
    blocked = set()
    ignore_ids = ignore_ids or set()
    obstacles = []
    for module in modules:
        if module.get("id") in ignore_ids or not blocks_walk(module):
            continue
        x0, x1, _y0, _y1, z0, z1 = module_bounds(module)
        obstacles.append((x0 - radius, x1 + radius, z0 - radius, z1 + radius))
    for ix in range(nx):
        x = minx + ix * step
        for iz in range(nz):
            z = minz + iz * step
            if any(x0 <= x <= x1 and z0 <= z <= z1 for x0, x1, z0, z1 in obstacles):
                blocked.add((ix, iz))
    return blocked, nx, nz


def reachable_from(start, blocked, nx, nz):
    if start is None or start in blocked:
        return set()
    seen = {start}
    queue = [start]
    while queue:
        ix, iz = queue.pop()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (ix + dx, iz + dz)
            if 0 <= nxt[0] < nx and 0 <= nxt[1] < nz and nxt not in seen and nxt not in blocked:
                seen.add(nxt)
                queue.append(nxt)
    return seen


def walk_bounds(modules):
    minx, maxx, minz, maxz = map_limits(modules)
    return (minx - 0.2, maxx + 0.2, minz - 0.2, maxz + 0.2)


def cell_of(x, z, bounds, step=PATH_STEP):
    minx, _maxx, minz, _maxz = bounds
    return int(round((x - minx) / step)), int(round((z - minz) / step))


def scene_failures(modules, markers, ignore_ids=None):
    unmarked = [module.get("id") for module in modules if unmarked_walk(module)]
    if unmarked and any(not unmarked_walk(module) for module in modules):
        return [(None, "unmarked module", unmarked[0])]
    bounds = walk_bounds(modules)
    blocked, nx, nz = blocked_cells(modules, bounds, PATH_STEP, PERSON_RADIUS, ignore_ids)
    scenes = {}
    for marker in markers:
        scenes.setdefault(marker.get("scene_id"), []).append(marker)
    failures = []
    for scene_id, scene_markers in scenes.items():
        if not scene_id:
            continue
        spawn = next((m for m in scene_markers if m.get("kind") == "spawn"), None)
        if not spawn:
            failures.append((scene_id, "missing spawn", None))
            continue
        start = cell_of(spawn["position"][0], spawn["position"][2], bounds)
        seen = reachable_from(start, blocked, nx, nz)
        if start in blocked or not seen:
            failures.append((scene_id, "spawn blocked", spawn["id"]))
        for stand in scene_markers:
            if stand.get("kind") != "stand":
                continue
            goal = cell_of(stand["position"][0], stand["position"][2], bounds)
            if goal in blocked:
                failures.append((scene_id, "stand blocked", stand["id"]))
            elif goal not in seen:
                failures.append((scene_id, "stand unreachable", stand["id"]))
    return failures


def relocate_module(module, modules, markers, limits, improve=False):
    origin = [module["position"][0], module["position"][1], module["position"][2]]
    before = len(scene_failures(modules, markers)) if improve else None
    fallback = None
    for dx, dz in OFFSETS:
        module["position"][0] = round(origin[0] + dx, 3)
        module["position"][2] = round(origin[2] + dz, 3)
        if not placement_ok(module, modules, markers, limits):
            continue
        if fallback is None:
            fallback = (module["position"][0], module["position"][2])
        if not improve or len(scene_failures(modules, markers)) < before:
            return True
    if fallback is not None and not improve:
        module["position"][0], module["position"][2] = fallback
        return True
    module["position"][0], module["position"][1], module["position"][2] = origin
    return False


def clear_marker_overlaps(modules, markers):
    limits = map_limits(modules)
    for module in modules:
        if not is_movable(module) or not blocks_walk(module):
            continue
        if any(covers_marker(module, marker) for marker in markers):
            relocate_module(module, modules, markers, limits, improve=False)


def open_paths(modules, markers):
    limits = map_limits(modules)
    for _ in range(48):
        failures = scene_failures(modules, markers)
        if not failures:
            return
        blocker = None
        for module in modules:
            if not is_movable(module) or not blocks_walk(module):
                continue
            trial = scene_failures(modules, markers, {module["id"]})
            if len(trial) < len(failures):
                blocker = module
                break
        if blocker is None:
            # Two props can seal a path together, so move the nearest movable and try again.
            goals = [item[2] for item in failures if item[2]]
            best = None
            for module in modules:
                if not is_movable(module) or not blocks_walk(module):
                    continue
                cx, _cy, cz = module["position"]
                for marker in markers:
                    if marker.get("id") not in goals:
                        continue
                    dist = (cx - marker["position"][0]) ** 2 + (cz - marker["position"][2]) ** 2
                    if best is None or dist < best[0]:
                        best = (dist, module)
            if not best:
                return
            blocker = best[1]
        moved = relocate_module(blocker, modules, markers, limits, improve=True)
        if not moved:
            moved = relocate_module(blocker, modules, markers, limits, improve=False)
        if not moved:
            return


def passage_width(modules, door):
    """Clear width beside a door leaf, ignoring that leaf."""
    x0, x1, _y0, _y1, z0, z1 = module_bounds(door)
    thin_x = (x1 - x0) <= (z1 - z0)
    # Sample across the long axis of the leaf and measure the open run.
    if thin_x:
        axis_vals = [z0 + i * 0.05 for i in range(int((z1 - z0) / 0.05) + 1)]
        fixed = (x0 + x1) / 2
    else:
        axis_vals = [x0 + i * 0.05 for i in range(int((x1 - x0) / 0.05) + 1)]
        fixed = (z0 + z1) / 2
    open_run = 0.0
    best = 0.0
    for value in axis_vals:
        x, z = (fixed, value) if thin_x else (value, fixed)
        blocked = False
        for module in modules:
            if module is door or not blocks_walk(module):
                continue
            mx0, mx1, _my0, _my1, mz0, mz1 = module_bounds(module)
            if mx0 <= x <= mx1 and mz0 <= z <= mz1:
                blocked = True
                break
        if blocked:
            best = max(best, open_run)
            open_run = 0.0
        else:
            open_run += 0.05
    return max(best, open_run)


def open_door_gaps(modules, markers):
    limits = map_limits(modules)
    for door in modules:
        if not is_door_leaf(door) or not blocks_walk(door):
            continue
        if passage_width(modules, door) + 1e-6 >= DOOR_GAP:
            continue
        relocate_module(door, modules, markers, limits, improve=False)


def stand_distance(position, markers):
    stands = [marker for marker in markers if marker.get("kind") == "stand"]
    if not stands:
        return 99.0
    return min(
        ((position[0] - stand["position"][0]) ** 2 + (position[2] - stand["position"][2]) ** 2) ** 0.5
        for stand in stands
    )


def replace_wall(modules, wall_id, pieces):
    replaced = []
    found = False
    for module in modules:
        if module.get("id") == wall_id:
            replaced.extend(pieces)
            found = True
        else:
            replaced.append(module)
    if not found:
        raise SystemExit(f"missing wall {wall_id}")
    return replaced


def wall_gap_pieces(wall, axis, center, gap, leaf_id):
    cx, cy, cz = wall["position"]
    sx, sy, sz = wall["size"]
    color = wall.get("color", "plaster")
    half = gap / 2
    pieces = []
    if axis == "x":
        x0, x1 = cx - sx / 2, cx + sx / 2
        left = center - half - x0
        right = x1 - (center + half)
        if left < 0.2 or right < 0.2:
            return None
        pieces.append(box(f"{wall['id']}_a", [left, sy, sz], [x0 + left / 2, cy, cz], color, "wall"))
        pieces.append(box(f"{wall['id']}_b", [right, sy, sz], [x1 - right / 2, cy, cz], color, "wall"))
        pieces.append(box(leaf_id, [0.08, min(2.0, sy), 0.7], [cx, min(1.0, sy / 2), cz + (0.55 if cz >= 0 else -0.55)], "wood", "door"))
        exit_pos = [center, 0.0, cz - 0.42 if cz >= 0 else cz + 0.42]
    else:
        z0, z1 = cz - sz / 2, cz + sz / 2
        near = center - half - z0
        far = z1 - (center + half)
        if near < 0.2 or far < 0.2:
            return None
        pieces.append(box(f"{wall['id']}_a", [sx, sy, near], [cx, cy, z0 + near / 2], color, "wall"))
        pieces.append(box(f"{wall['id']}_b", [sx, sy, far], [cx, cy, z1 - far / 2], color, "wall"))
        pieces.append(box(leaf_id, [0.7, min(2.0, sy), 0.08], [cx + (0.55 if cx >= 0 else -0.55), min(1.0, sy / 2), cz], "wood", "door"))
        exit_pos = [cx - 0.42 if cx >= 0 else cx + 0.42, 0.0, center]
    return pieces, exit_pos


def open_wall_door(modules, wall_id, axis, markers, leaf_id):
    wall = next(module for module in modules if module.get("id") == wall_id)
    cx, _cy, cz = wall["position"]
    sx, _sy, sz = wall["size"]
    span0 = (cx - sx / 2) if axis == "x" else (cz - sz / 2)
    span1 = (cx + sx / 2) if axis == "x" else (cz + sz / 2)
    best = None
    center = span0 + 0.2 + EXIT_GAP / 2
    while center <= span1 - 0.2 - EXIT_GAP / 2 + 1e-6:
        built = wall_gap_pieces(wall, axis, center, EXIT_GAP, leaf_id)
        if built:
            _pieces, exit_pos = built
            clear = stand_distance(exit_pos, markers)
            if clear > TALK_RADIUS and (best is None or clear > best[0]):
                best = (clear, center, built)
        center += 0.1
    if not best:
        return None
    pieces, exit_pos = best[2]
    return replace_wall(modules, wall_id, pieces), exit_pos


def extend_vehicle_end(modules, end, shift):
    """Push one vehicle end outward by shift meters. Stands stay where they are."""
    if shift <= 0:
        return modules
    floor = next(module for module in modules if module.get("id") == "floor")
    wall_id = "wall_b" if end == "rear" else "wall_f"
    wall = next(module for module in modules if module.get("id") == wall_id)
    sign = 1 if end == "rear" else -1
    floor["size"][2] = round(floor["size"][2] + shift, 3)
    floor["position"][2] = round(floor["position"][2] + sign * shift / 2, 3)
    for side_id in ("wall_l", "wall_r"):
        side = next(module for module in modules if module.get("id") == side_id)
        side["size"][2] = round(side["size"][2] + shift, 3)
        side["position"][2] = round(side["position"][2] + sign * shift / 2, 3)
    wall["position"][2] = round(wall["position"][2] + sign * shift, 3)
    return modules


def add_quay_gate(modules, markers):
    quay = next(module for module in modules if module.get("id") == "quay")
    qx, _qy, qz = quay["position"]
    sx, _sy, sz = quay["size"]
    candidates = []
    for x in (qx - sx / 2 + 0.35, qx + sx / 2 - 0.35):
        z = qz - sz / 2 + 0.4
        while z <= qz + sz / 2 - 0.4:
            candidates.append([round(x, 3), 0.0, round(z, 3)])
            z += 0.1
    for z in (qz - sz / 2 + 0.35, qz + sz / 2 - 0.35):
        x = qx - sx / 2 + 0.4
        while x <= qx + sx / 2 - 0.4:
            candidates.append([round(x, 3), 0.0, round(z, 3)])
            x += 0.1
    best = max(candidates, key=lambda pos: stand_distance(pos, markers))
    if stand_distance(best, markers) <= TALK_RADIUS:
        raise SystemExit("no quay gate clears stand talk radii")
    # Gate faces outward. Posts leave a 1.2 m gap along the edge.
    if abs(best[0] - qx) >= abs(best[2] - qz):
        post_dx, post_dz = 0.0, EXIT_GAP / 2 + 0.08
        post_size = [0.16, 2.2, 0.16]
    else:
        post_dx, post_dz = EXIT_GAP / 2 + 0.08, 0.0
        post_size = [0.16, 2.2, 0.16]
    modules = list(modules)
    modules.append(box("quay_gate_a", post_size, [best[0] - post_dx, 1.1, best[2] - post_dz], "iron", "wall"))
    modules.append(box("quay_gate_b", post_size, [best[0] + post_dx, 1.1, best[2] + post_dz], "iron", "wall"))
    modules.append(box("quay_gate_lintel", [abs(post_dx) * 2 + 0.16, 0.12, abs(post_dz) * 2 + 0.16], [best[0], 2.2, best[2]], "iron", "wall"))
    modules.append(box("quay_gate_leaf", [0.08, 1.8, 0.7], [best[0] + 0.7, 0.9, best[2] - 0.9], "wood", "door"))
    return modules, best


def place_route_exit(kind, modules, markers, slug):
    """Open a doorway and return modules plus one exit marker in that doorway."""
    leaf_id = f"{slug}_door_leaf"
    exit_pos = None
    if kind in ("interior", "cellar", "tower"):
        walls = [("wall_s", "x"), ("wall_e", "z"), ("wall_w", "z"), ("wall_n", "x")]
        for wall_id, axis in walls:
            opened = open_wall_door(modules, wall_id, axis, markers, leaf_id)
            if opened:
                modules, exit_pos = opened
                break
    elif kind == "vehicle":
        # Prefer the end farther from the stands, then extend it if the cabin is too short.
        rear = next(module for module in modules if module.get("id") == "wall_b")
        front = next(module for module in modules if module.get("id") == "wall_f")
        rear_score = stand_distance([0.0, 0.0, rear["position"][2] - 0.42], markers)
        front_score = stand_distance([0.0, 0.0, front["position"][2] + 0.42], markers)
        end = "rear" if rear_score >= front_score else "front"
        wall_id = "wall_b" if end == "rear" else "wall_f"
        opened = open_wall_door(modules, wall_id, "x", markers, leaf_id)
        shift = 0.2
        while not opened and shift <= 2.4:
            modules = extend_vehicle_end(modules, end, 0.2)
            opened = open_wall_door(modules, wall_id, "x", markers, leaf_id)
            shift += 0.2
        if not opened:
            raise SystemExit(f"no vehicle doorway clears talk radii on {slug}")
        modules, exit_pos = opened
    elif kind == "dock":
        modules, exit_pos = add_quay_gate(modules, markers)
    elif kind in ("alley", "tunnel"):
        floor = next(module for module in modules if module.get("role") == "floor")
        z_far = floor["position"][2] + floor["size"][2] / 2 - 0.45
        z_near = floor["position"][2] - floor["size"][2] / 2 + 0.45
        choices = [[0.0, 0.0, round(z_far, 3)], [0.0, 0.0, round(z_near, 3)]]
        exit_pos = max(choices, key=lambda pos: stand_distance(pos, markers))
        if stand_distance(exit_pos, markers) <= TALK_RADIUS:
            raise SystemExit(f"no {kind} mouth clears talk radii on {slug}")
    else:
        raise SystemExit(f"no exit rule for {kind}")
    if exit_pos is None:
        raise SystemExit(f"no doorway clears talk radii on {slug}")
    marker = {
        "id": f"exit_{slug}_door",
        "kind": "exit",
        "label": f"Doorway exit from {slug}",
        "position": [round(exit_pos[0], 3), 0.0, round(exit_pos[2], 3)],
        "yaw": 0,
    }
    return modules, marker


def clear_blocking_props(modules, markers):
    """Move props and door leaves off spawn and stand points. Walls and markers stay put."""
    clear_marker_overlaps(modules, markers)
    open_paths(modules, markers)
    clear_marker_overlaps(modules, markers)
    open_door_gaps(modules, markers)
    clear_marker_overlaps(modules, markers)
    open_paths(modules, markers)
    return modules


# Speakers that gained a mesh after the first stand pass. Add a new stand only
# when the scene does not already seat that character and a free point exists.
EXTRA_SPEAKER_STANDS = {
    "R3_S22": {
        "character": "char_npc_umbrella_gent",
        "position": [-0.8, 0.0, 1.8],
        "yaw": 180,
    },
    "R3_S21": {
        "character": "char_npc_french_tail",
        "position": [0.0, 0.0, -3.4],
        "yaw": 180,
    },
    "R4_S09": [
        {
            "character": "char_npc_mole",
            "position": [-0.8, 0.0, 1.8],
            "yaw": 180,
        },
        {
            "character": "char_npc_captain",
            "position": [0.1, 0.0, 0.4],
            "yaw": 180,
        },
    ],
}


def stand_position_clear(modules, markers, position):
    for module in modules:
        if blocks_walk(module) and covers_marker(module, {"position": position}):
            return False
    for marker in markers:
        if marker.get("kind") not in ("spawn", "stand", "exit"):
            continue
        other = marker["position"]
        if math.hypot(position[0] - other[0], position[2] - other[2]) < 0.55:
            return False
    return True


def add_extra_speaker_stands(markers, scene_ids, modules):
    """Add a stand for a named speaker when the scene still has that mesh unstaged.

    Existing stand ids and positions stay unchanged. If no free point is clear,
    the mesh stays in the cast only.
    """
    for scene_id in scene_ids:
        specs = EXTRA_SPEAKER_STANDS.get(scene_id)
        if not specs:
            continue
        if isinstance(specs, dict):
            specs = [specs]
        for spec in specs:
            stands = [m for m in markers if m.get("scene_id") == scene_id and m.get("kind") == "stand"]
            if any(stand.get("character_id") == spec["character"] for stand in stands):
                continue
            if not stand_position_clear(modules, [m for m in markers if m.get("scene_id") in (scene_id, None)], spec["position"]):
                continue
            sid = slug_scene(scene_id)
            markers.append({
                "id": f"stand_{sid}_{spec['character']}",
                "kind": "stand",
                "scene_id": scene_id,
                "character_id": spec["character"],
                "label": f"{spec['character']} stand for {scene_id}",
                "position": list(spec["position"]),
                "yaw": spec["yaw"],
            })


def reused_stand_failures(layout, staging):
    markers = {marker["id"]: marker for marker in layout["markers"]}
    spawn = markers.get(staging["player_spawn"])
    if not spawn:
        return ["missing spawn"]
    bounds = walk_bounds(layout["modules"])
    blocked, nx, nz = blocked_cells(layout["modules"], bounds, PATH_STEP, PERSON_RADIUS)
    start = cell_of(spawn["position"][0], spawn["position"][2], bounds)
    seen = reachable_from(start, blocked, nx, nz)
    failures = []
    if start in blocked or not seen:
        failures.append("spawn blocked")
    for stand in staging["stands"]:
        if stand["marker"] == staging["player_spawn"]:
            continue
        marker = markers.get(stand["marker"])
        if not marker:
            failures.append(f"missing {stand['marker']}")
            continue
        goal = cell_of(marker["position"][0], marker["position"][2], bounds)
        if goal in blocked:
            failures.append(f"{stand['marker']} is blocked")
        elif goal not in seen:
            failures.append(f"{stand['marker']} is unreachable")
    return failures


def reused_stands_reachable(layout, staging):
    return not reused_stand_failures(layout, staging)


def route_row_from_staging(staging, layout):
    if staging.get("reused_opening_map"):
        stands = []
        for stand in staging["stands"]:
            if stand["marker"] == staging["player_spawn"]:
                continue
            stands.append({
                "id": stand["marker"],
                "character": stand["character"],
                "mesh": f"assets/characters/{stand['character']}.glb",
            })
    else:
        stands = []
        for marker in layout["markers"]:
            if marker.get("kind") != "stand" or marker.get("scene_id") != staging["scene_id"]:
                continue
            stands.append({
                "id": marker["id"],
                "character": marker["character_id"],
                "mesh": f"assets/characters/{marker['character_id']}.glb",
            })
    return {
        "map": staging["map"],
        "spawn": staging["player_spawn"],
        "stands": stands,
        "exits": [marker["id"] for marker in layout["markers"] if marker.get("kind") == "exit"],
    }


def remap_stands(markers, scene_ids, speakers):
    """Keep marker ids and positions. Point each stand at the named placeholder."""
    for scene_id in scene_ids:
        stands = [m for m in markers if m.get("scene_id") == scene_id and m.get("kind") == "stand"]
        needed = []
        seen = set()
        for speaker in speakers.get(scene_id, []):
            char_id = character_for(speaker)
            if char_id == "char_mc" or char_id in seen:
                continue
            seen.add(char_id)
            needed.append(char_id)
        claimed = set()
        open_stands = []
        for stand in stands:
            current = stand.get("character_id")
            if current in needed and current not in claimed:
                claimed.add(current)
                continue
            open_stands.append(stand)
        waiting = [char_id for char_id in needed if char_id not in claimed]
        for stand, char_id in zip(open_stands, waiting):
            stand["character_id"] = char_id
            stand["label"] = f"{char_id} stand for {scene_id}"


def scene_speakers(scene_id):
    # Story JSON is not on this branch. Speakers are resolved at build time
    # from a sidecar written by the catalog step if present.
    path = os.path.join(ROOT, "data", "route_speakers.json")
    if os.path.exists(path):
        data = json.load(open(path, encoding="utf-8"))
        return data.get(scene_id, [])
    return []


def slug_scene(scene_id):
    return scene_id.lower()


def main():
    speakers = {}
    story_dir = os.environ.get("ROUTE_STORY_SCENES")
    if story_dir and os.path.isdir(story_dir):
        for name in os.listdir(story_dir):
            if not name.startswith("R") or not name.endswith(".json"):
                continue
            scene = json.load(open(os.path.join(story_dir, name), encoding="utf-8"))
            ids = []
            for node in scene.get("nodes") or []:
                sid = node.get("speaker_id")
                label = node.get("speaker_label")
                token = sid
                if not token and isinstance(label, str) and label not in ("NARRATOR", "narrator"):
                    if label.startswith("NPC_") or label in SPEAKERS or label in ("PORTER", "VANCE"):
                        token = label
                if token and token not in ids and token not in ("NARRATOR", "narrator"):
                    ids.append(token)
            speakers[scene.get("scene_id") or name[:-5]] = ids
        write_json(os.path.join(ROOT, "data", "route_speakers.json"), speakers)

    place_by_scene = {}
    for place in PLACES:
        for scene_id in place["scenes"]:
            if scene_id in place_by_scene:
                raise SystemExit(f"duplicate scene {scene_id}")
            place_by_scene[scene_id] = ("new", place)
    for scene_id, slug in REUSE_SCENES.items():
        if scene_id in place_by_scene:
            raise SystemExit(f"reuse overlaps new map: {scene_id}")
        place_by_scene[scene_id] = ("reuse", slug)

    expected = [f"R{r}_S{s:02d}" for r in range(1, 7) for s in range(1, 40)]
    # Only converted scenes are required; caller checks coverage against story data.

    layouts = []
    for place in PLACES:
        modules, anchors = template(place["kind"])
        modules = list(modules) + props_for(place["slug"])
        if place["kind"] == "dock":
            modules = open_dock_shed(modules)
        prior_path = os.path.join(ROOT, "source", "layouts", f"{place['slug']}.json")
        prior_markers = None
        if os.path.exists(prior_path):
            with open(prior_path, encoding="utf-8") as fh:
                prior_markers = json.load(fh).get("markers")
        markers = []
        for scene_id in place["scenes"]:
            sid = slug_scene(scene_id)
            spawn_id = f"spawn_{sid}_player"
            markers.append({
                "id": spawn_id,
                "kind": "spawn",
                "scene_id": scene_id,
                "character_id": "char_mc",
                "label": f"Player spawn for {scene_id}",
                "position": anchors["spawn"],
                "yaw": 180,
            })
            cast = [s for s in speakers.get(scene_id, []) if character_for(s) != "char_mc"]
            slots = [("left", anchors["left"], 20), ("right", anchors["right"], 200), ("far", anchors["far"], 180)]
            used = set()
            for i, speaker in enumerate(cast[:3]):
                char_id = character_for(speaker)
                if char_id in used:
                    continue
                used.add(char_id)
                slot, pos, yaw = slots[min(i, 2)]
                markers.append({
                    "id": f"stand_{sid}_{char_id}",
                    "kind": "stand",
                    "scene_id": scene_id,
                    "character_id": char_id,
                    "label": f"{char_id} stand for {scene_id}",
                    "position": pos,
                    "yaw": yaw,
                })
            if not used:
                markers.append({
                    "id": f"stand_{sid}_char_mc_table",
                    "kind": "stand",
                    "scene_id": scene_id,
                    "character_id": "char_mc",
                    "label": f"Player stand for {scene_id}",
                    "position": anchors["table"],
                    "yaw": 0,
                })
        if prior_markers:
            markers = [marker for marker in prior_markers if marker.get("kind") != "exit"]
            remap_stands(markers, place["scenes"], speakers)
        add_extra_speaker_stands(markers, place["scenes"], modules)
        modules, exit_marker = place_route_exit(place["kind"], modules, markers, place["slug"])
        markers.append(exit_marker)
        clearance_markers = list(markers)
        for scene_id in place["scenes"]:
            clearance_markers.append({
                "id": exit_marker["id"],
                "kind": "stand",
                "scene_id": scene_id,
                "position": exit_marker["position"],
            })
        modules = clear_blocking_props(modules, clearance_markers)
        mark_modules(modules)
        layout = {
            "id": place["id"],
            "slug": place["slug"],
            "title": place["title"],
            "units": "meters",
            "up": "Y",
            "notes": f"Route blockout. Scenes: {', '.join(place['scenes'])}.",
            "modules": modules,
            "markers": markers,
            "lights": lights_for(place["slug"], modules),
        }
        write_json(os.path.join(ROOT, "source", "layouts", f"{place['slug']}.json"), layout)
        layouts.append(layout)

    map_markers = {}
    for layout in layouts:
        slug = layout["slug"]
        markers = build_map(
            layout,
            os.path.join(ROOT, "assets", "maps", f"{slug}.glb"),
            os.path.join(ROOT, "source", "obj", f"{slug}.obj"),
        )
        map_markers[slug] = markers

    for char_id, spec in NEW_CHARACTERS.items():
        build_character(char_id, spec)

    staging_dir = os.path.join(ROOT, "data", "staging")
    os.makedirs(staging_dir, exist_ok=True)
    scenes_out = []
    coverage = []
    for scene_id in sorted(place_by_scene):
        kind, ref = place_by_scene[scene_id]
        sid = slug_scene(scene_id)
        cast_speakers = speakers.get(scene_id, ["MEG"])
        cast = []
        for speaker in cast_speakers:
            cid = character_for(speaker)
            if cid not in cast:
                cast.append(cid)
        if "char_mc" not in cast:
            cast.insert(0, "char_mc")
        if kind == "new":
            slug = ref["slug"]
            location_id = ref["id"]
            spawn = f"spawn_{sid}_player"
            stands = [{"id": f"stand_{sid}_player_spawn", "marker": spawn, "character": "char_mc"}]
            for marker in next(p for p in layouts if p["slug"] == slug)["markers"]:
                if marker.get("scene_id") == scene_id and marker["kind"] == "stand":
                    stands.append({"id": marker["id"], "marker": marker["id"], "character": marker["character_id"]})
            reuse = False
            note = REUSE_NOTES.get(scene_id)
        else:
            slug = ref
            info = REUSED_MAPS[slug]
            location_id = info["id"]
            spawn = info["spawn"]
            stands = [{"id": f"stand_{sid}_player_spawn", "marker": spawn, "character": "char_mc"}]
            for marker_id, default_char in info["stands"]:
                stands.append({"id": f"stand_{sid}_{default_char}", "marker": marker_id, "character": default_char})
            reuse = True
            note = REUSE_NOTES.get(scene_id) or info["why"]
        staging = {
            "scene_id": scene_id,
            "location_id": location_id,
            "map": f"assets/maps/{slug}.glb",
            "reused_opening_map": reuse,
            "player_character": "char_mc",
            "player_spawn": spawn,
            "cast": cast,
            "stands": stands,
            "source_note": "Staging only. Script text is not copied into this repository.",
        }
        if note:
            staging["reuse_note"] = note
        write_json(os.path.join(staging_dir, f"{scene_id}.json"), staging)
        scenes_out.append(staging)
        coverage.append({
            "scene_id": scene_id,
            "map": staging["map"],
            "reused_opening_map": reuse,
            "location_id": location_id,
            "note": note,
        })

    catalog = {
        "maps": [],
        "characters": [],
        "scenes": scenes_out,
    }
    for slug, info in REUSED_MAPS.items():
        catalog["maps"].append({
            "id": info["id"],
            "slug": slug,
            "title": info["title"],
            "glb": f"assets/maps/{slug}.glb",
            "spawn": info["spawn"],
            "reused_from": "cursor/opening-blockout-maps-5ebf",
            "reuse": info["why"],
        })
    for place in PLACES:
        catalog["maps"].append({
            "id": place["id"],
            "slug": place["slug"],
            "title": place["title"],
            "glb": f"assets/maps/{place['slug']}.glb",
            "spawn": f"spawn_{slug_scene(place['scenes'][0])}_player",
            "scenes": place["scenes"],
        })
    for item in REUSED_CAST:
        catalog["characters"].append({
            "id": item["id"],
            "glb": f"assets/characters/{item['id']}.glb",
            "name": item["name"],
            "reused_from": "cursor/opening-blockout-maps-5ebf",
        })
    for char_id, spec in NEW_CHARACTERS.items():
        catalog["characters"].append({
            "id": char_id,
            "glb": f"assets/characters/{char_id}.glb",
            "name": spec["name"],
        })
    write_json(os.path.join(ROOT, "data", "catalog.json"), catalog)
    write_json(os.path.join(ROOT, "data", "route_coverage.json"), {
        "converted_route_scenes": len(coverage),
        "scenes": coverage,
    })

    assets = []
    for slug, info in REUSED_MAPS.items():
        assets.append({
            "id": info["id"],
            "kind": "map",
            "files": [f"assets/maps/{slug}.glb", f"source/obj/{slug}.obj", f"source/layouts/{slug}.json"],
            "source": "Same opening blockout mesh from cursor/opening-blockout-maps-5ebf, reused for route scenes at this place",
            "license": "MIT",
            "license_file": "LICENSE",
            "editable": True,
            "reused": True,
        })
    for layout in layouts:
        assets.append({
            "id": layout["id"],
            "kind": "map",
            "files": [
                f"assets/maps/{layout['slug']}.glb",
                f"source/obj/{layout['slug']}.obj",
                f"source/layouts/{layout['slug']}.json",
            ],
            "source": "original geometry authored in source/layouts, tools/route_props.py, and tools/build_route_maps.py",
            "license": "MIT",
            "license_file": "LICENSE",
            "editable": True,
            "markers": map_markers[layout["slug"]],
        })
    for item in REUSED_CAST:
        assets.append({
            "id": item["id"],
            "kind": "character_placeholder",
            "files": [f"assets/characters/{item['id']}.glb", f"source/obj/{item['id']}.obj"],
            "source": "Same opening placeholder from cursor/opening-blockout-maps-5ebf",
            "license": "MIT",
            "license_file": "LICENSE",
            "editable": True,
            "reused": True,
        })
    for char_id, spec in NEW_CHARACTERS.items():
        assets.append({
            "id": char_id,
            "kind": "character_placeholder",
            "files": [f"assets/characters/{char_id}.glb", f"source/obj/{char_id}.obj"],
            "source": "original mannequin geometry in tools/build_route_maps.py",
            "license": "MIT",
            "license_file": "LICENSE",
            "editable": True,
            "notes": spec["notes"],
        })
    assets.append({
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
    })
    route_scenes = {}
    reused_failures = []
    for staging in scenes_out:
        slug = staging["map"].split("/")[-1][:-4]
        if staging.get("reused_opening_map"):
            layout_path = os.path.join(ROOT, "source", "layouts", f"{slug}.json")
            with open(layout_path, encoding="utf-8") as fh:
                layout = json.load(fh)
            failures = reused_stand_failures(layout, staging)
            if failures:
                reused_failures.append({
                    "scene_id": staging["scene_id"],
                    "map": staging["map"],
                    "reason": "; ".join(failures),
                })
                continue
        else:
            layout = next(item for item in layouts if item["slug"] == slug)
        route_scenes[staging["scene_id"]] = route_row_from_staging(staging, layout)
    write_json(os.path.join(ROOT, "data", "maps", "routes.json"), {
        "stand_talk_radius": TALK_RADIUS,
        "person_radius": PERSON_RADIUS,
        "scenes": route_scenes,
        "reused_map_failures": reused_failures,
    })
    write_json(os.path.join(ROOT, "assets", "manifest.json"), {
        "project": "FOG_SCARLET_V22 route blockouts",
        "units": "meters",
        "up": "Y",
        "format": "glTF 2.0 binary (.glb)",
        "policy": [
            "Original geometry generated in this repository.",
            "No majo-no-tabitabi fan models.",
            "No 2D portraits used as 3D models.",
            "Opening maps and named-cast placeholders are reused when the route scene is the same place or person.",
        ],
        "assets": assets,
    })
    print(f"built {len(layouts)} new maps, reused {len(REUSED_MAPS)} opening maps, staged {len(scenes_out)} scenes")


if __name__ == "__main__":
    main()
