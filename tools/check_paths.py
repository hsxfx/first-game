#!/usr/bin/env python3
"""Walk checks for route maps.

New route maps must mark every module as walkable floor or blocking solid.
An unmarked new-map module fails. Door gaps stay walkable. Copied opening
maps keep their role-based walk rule.
"""

from __future__ import annotations

import json
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

from build_route_maps import (  # noqa: E402
    DOOR_GAP,
    PATH_STEP,
    PERSON_RADIUS,
    WALK_MARKS,
    blocked_cells,
    cell_of,
    module_bounds,
    reachable_from,
    unmarked_walk,
    walk_bounds,
)
from route_places import PLACES  # noqa: E402


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def glb_module_walks(path):
    data = open(path, "rb").read()
    json_len = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20 : 20 + json_len])
    marks = {}
    for node in gltf.get("nodes", []):
        extras = node.get("extras") or {}
        module_id = extras.get("module_id")
        if module_id:
            marks[module_id] = extras.get("walk")
    return marks


def wall_openings(modules):
    """Gaps between wall pieces that share a wall line, including quay gates."""
    walls = []
    for module in modules:
        if module.get("role") != "wall":
            continue
        x0, x1, y0, y1, z0, z1 = module_bounds(module)
        if not (y1 > 0.28 and y0 < 1.7):
            continue
        walls.append((module["id"], x0, x1, z0, z1))
    groups = {}
    for mid, x0, x1, z0, z1 in walls:
        if (z1 - z0) <= (x1 - x0) + 1e-6:
            groups.setdefault(("z", round((z0 + z1) / 2, 2)), []).append((x0, x1, mid, (z0 + z1) / 2))
        if (x1 - x0) <= (z1 - z0) + 1e-6:
            groups.setdefault(("x", round((x0 + x1) / 2, 2)), []).append((z0, z1, mid, (x0 + x1) / 2))
    openings = []
    for (axis, _plane), spans in groups.items():
        spans = sorted(spans)
        for left, right in zip(spans, spans[1:]):
            gap = right[0] - left[1]
            if gap <= 0.2 or gap >= 3.0:
                continue
            center = (left[1] + right[0]) / 2
            if axis == "z":
                openings.append((gap, center, left[3], f"{left[2]}..{right[2]}"))
            else:
                openings.append((gap, left[3], center, f"{left[2]}..{right[2]}"))
    return openings


def opening_clear_width(modules, label):
    """Walkable width left in a wall opening after solids inside the gap."""
    from build_route_maps import blocks_walk

    left_id, right_id = label.split("..")
    left = next(module for module in modules if module["id"] == left_id)
    right = next(module for module in modules if module["id"] == right_id)
    lx0, lx1, _ly0, _ly1, lz0, lz1 = module_bounds(left)
    rx0, rx1, _ry0, _ry1, rz0, rz1 = module_bounds(right)
    if abs(((lx0 + lx1) / 2) - ((rx0 + rx1) / 2)) >= abs(((lz0 + lz1) / 2) - ((rz0 + rz1) / 2)):
        axis = "x"
        if (lx0 + lx1) / 2 < (rx0 + rx1) / 2:
            gap0, gap1 = lx1, rx0
        else:
            gap0, gap1 = rx1, lx0
        plane0, plane1 = min(lz0, rz0), max(lz1, rz1)
    else:
        axis = "z"
        if (lz0 + lz1) / 2 < (rz0 + rz1) / 2:
            gap0, gap1 = lz1, rz0
        else:
            gap0, gap1 = rz1, lz0
        plane0, plane1 = min(lx0, rx0), max(lx1, rx1)
    step = 0.02
    blocked = 0
    value = gap0
    while value <= gap1 + 1e-9:
        px, pz = (value, (plane0 + plane1) / 2) if axis == "x" else ((plane0 + plane1) / 2, value)
        hit = False
        for module in modules:
            if module["id"] in (left_id, right_id) or not blocks_walk(module):
                continue
            x0, x1, _y0, _y1, z0, z1 = module_bounds(module)
            if axis == "x":
                hit = x0 < px < x1 and z0 < plane1 and z1 > plane0
            else:
                hit = z0 < pz < z1 and x0 < plane1 and x1 > plane0
            if hit:
                break
        if hit:
            blocked += 1
        value += step
    return (gap1 - gap0) - blocked * step


def reach_failures(layout, spawn_id, goals):
    markers = {marker["id"]: marker for marker in layout["markers"]}
    spawn = markers.get(spawn_id)
    if not spawn:
        return [f"missing spawn {spawn_id}"]
    bounds = walk_bounds(layout["modules"])
    blocked, nx, nz = blocked_cells(layout["modules"], bounds, PATH_STEP, PERSON_RADIUS)
    start = cell_of(spawn["position"][0], spawn["position"][2], bounds)
    seen = reachable_from(start, blocked, nx, nz)
    failures = []
    if start in blocked or not seen:
        failures.append(f"spawn blocked {spawn_id}")
    for goal_id in goals:
        marker = markers.get(goal_id)
        if not marker:
            failures.append(f"missing {goal_id}")
            continue
        goal = cell_of(marker["position"][0], marker["position"][2], bounds)
        if goal in blocked:
            failures.append(f"{goal_id} is blocked")
        elif goal not in seen:
            failures.append(f"{goal_id} is unreachable")
    return failures


def main():
    failures = []
    marked = 0
    for place in PLACES:
        slug = place["slug"]
        layout = load_json(os.path.join(ROOT, "source", "layouts", f"{slug}.json"))
        for module in layout["modules"]:
            if unmarked_walk(module):
                failures.append(f"unmarked module {slug}:{module.get('id')}")
            else:
                marked += 1
        glb_marks = glb_module_walks(os.path.join(ROOT, "assets", "maps", f"{slug}.glb"))
        for module in layout["modules"]:
            if glb_marks.get(module["id"]) not in WALK_MARKS:
                failures.append(f"unmarked map module {slug}:{module['id']}")
        for gap, _x, _z, label in wall_openings(layout["modules"]):
            clear = opening_clear_width(layout["modules"], label)
            if gap + 1e-6 < DOOR_GAP or clear + 1e-6 < DOOR_GAP:
                failures.append(f"door gap {slug}:{label} is {clear:.2f} m")

    routes = load_json(os.path.join(ROOT, "data", "maps", "routes.json"))
    for scene_id, scene in routes.get("scenes", {}).items():
        slug = scene["map"].split("/")[-1][:-4]
        layout = load_json(os.path.join(ROOT, "source", "layouts", f"{slug}.json"))
        staging = load_json(os.path.join(ROOT, "data", "staging", f"{scene_id}.json"))
        goals = []
        for stand in staging["stands"]:
            if stand["marker"] != staging["player_spawn"]:
                goals.append(stand["marker"])
        goals.extend(scene.get("exits", []))
        for item in reach_failures(layout, staging["player_spawn"], goals):
            failures.append(f"{scene_id} {item}")

    if failures:
        print("FAIL")
        for item in failures:
            print(" ", item)
        sys.exit(1)
    print(f"ok: {marked} new-map modules marked, {len(routes.get('scenes', {}))} scenes reachable")


if __name__ == "__main__":
    main()
