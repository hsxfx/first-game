#!/usr/bin/env python3
"""Check V03–V05 walk paths, door gaps, and exit markers.

Floors are layered, so a ground room under an upper floor stays walkable.
Exit markers must sit in a reachable doorway and outside stand talk radii.
"""

from __future__ import annotations

import json
import math
import sys
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RADIUS = 0.25
STEP = 0.10
PERSON_H = 1.70
MIN_DOOR_W = 0.70
MIN_DOOR_H = 1.80
TALK_RADIUS = 2.4
WALK_ROLES = {"floor", "step"}
BLOCK_ROLES = {"wall", "prop", "mass", "door"}


def unmarked_modules(layout):
    """A module must be a walkable floor or stair, or a blocking solid."""
    issues = []
    for module in layout.get("modules") or []:
        role = module.get("role")
        if role not in WALK_ROLES and role not in BLOCK_ROLES:
            issues.append(f"unmarked module {module.get('id')} role {role!r}")
    return issues
WATER_IDS = {"water", "drop"}


def yaw_axes(yaw_deg):
    yaw = math.radians(yaw_deg or 0.0)
    return math.cos(yaw), math.sin(yaw)


def module_size(module):
    if "size" in module:
        return module["size"]
    radius = module.get("radius", 0.2)
    height = module.get("height", 1.0)
    return [radius * 2, height, radius * 2]


def box_half(module):
    sx, sy, sz = module_size(module)
    return sx / 2, sy / 2, sz / 2


def point_in_box(x, z, module, inflate):
    px, _, pz = module["position"]
    hx, _, hz = box_half(module)
    cy, sy = yaw_axes(module.get("yaw", 0))
    dx, dz = x - px, z - pz
    lx = dx * cy - dz * sy
    lz = dx * sy + dz * cy
    return abs(lx) <= hx + inflate and abs(lz) <= hz + inflate


def point_in_cyl(x, z, module, inflate):
    px, _, pz = module["position"]
    radius = module.get("radius", module_size(module)[0] / 2)
    return (x - px) ** 2 + (z - pz) ** 2 <= (radius + inflate) ** 2


def y_span(module):
    py = module["position"][1]
    hy = module_size(module)[1] / 2
    return py - hy, py + hy


def blocks_body(module, floor_y):
    bottom, top = y_span(module)
    if top <= floor_y + 0.28:
        return False
    if bottom >= floor_y + PERSON_H:
        return False
    return True


def covers(x, z, module):
    if module.get("kind") == "cylinder":
        return point_in_cyl(x, z, module, 0.02)
    return point_in_box(x, z, module, 0.02)


def floor_heights(x, z, floors):
    found = []
    for module in floors:
        if module.get("id") in WATER_IDS:
            continue
        if not covers(x, z, module):
            continue
        top = round(y_span(module)[1], 3)
        if top not in found:
            found.append(top)
    found.sort()
    return found


def occupied(x, z, obstacles, floor_y, inflate):
    for module in obstacles:
        if not blocks_body(module, floor_y):
            continue
        if module.get("kind") == "cylinder":
            if point_in_cyl(x, z, module, inflate):
                return module["id"]
        elif point_in_box(x, z, module, inflate):
            return module["id"]
    return None


def load_maps():
    staging = []
    for path in sorted((ROOT / "data" / "staging").glob("V0[345]_*.json")):
        staging.append(json.loads(path.read_text()))
    layouts = {}
    for path in (ROOT / "source" / "layouts").glob("*.json"):
        layout = json.loads(path.read_text())
        layouts[layout["slug"]] = layout
    return staging, layouts


def grid_bounds(floors):
    xs, zs = [], []
    for module in floors:
        if module.get("id") in WATER_IDS:
            continue
        px, _, pz = module["position"]
        hx, _, hz = box_half(module)
        rad = math.hypot(hx, hz)
        xs.extend((px - rad, px + rad))
        zs.extend((pz - rad, pz + rad))
    return min(xs) - 0.4, max(xs) + 0.4, min(zs) - 0.4, max(zs) + 0.4


def build_walk(layout):
    floors = [m for m in layout["modules"] if m.get("role") in WALK_ROLES]
    obstacles = [m for m in layout["modules"] if m.get("role") in BLOCK_ROLES]
    minx, maxx, minz, maxz = grid_bounds(floors)
    nx = int(math.ceil((maxx - minx) / STEP)) + 1
    nz = int(math.ceil((maxz - minz) / STEP)) + 1
    walk = {}
    by_cell = defaultdict(list)
    for ix in range(nx):
        for iz in range(nz):
            x = minx + ix * STEP
            z = minz + iz * STEP
            for fy in floor_heights(x, z, floors):
                if occupied(x, z, obstacles, fy, RADIUS):
                    continue
                key = (ix, iz, fy)
                walk[key] = fy
                by_cell[(ix, iz)].append(fy)
    return {
        "minx": minx,
        "minz": minz,
        "walk": walk,
        "by_cell": by_cell,
        "floors": floors,
        "obstacles": obstacles,
    }


def cell_of(grid, x, z):
    ix = int(round((x - grid["minx"]) / STEP))
    iz = int(round((z - grid["minz"]) / STEP))
    return ix, iz


def nearest_walk(grid, x, z, y_hint=0.0):
    ix, iz = cell_of(grid, x, z)
    best = None
    best_score = None
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            cell = (ix + dx, iz + dz)
            for fy in grid["by_cell"].get(cell, []):
                cx = grid["minx"] + cell[0] * STEP
                cz = grid["minz"] + cell[1] * STEP
                dist = math.hypot(cx - x, cz - z)
                if dist > 0.55:
                    continue
                score = (dist, abs(fy - y_hint))
                if best_score is None or score < best_score:
                    best_score = score
                    best = (cell[0], cell[1], fy)
    if best is None:
        return None, 1e9
    cx = grid["minx"] + best[0] * STEP
    cz = grid["minz"] + best[1] * STEP
    return best, math.hypot(cx - x, cz - z)


def reachable(grid, start, goal):
    if start not in grid["walk"] or goal not in grid["walk"]:
        return False
    seen = {start}
    q = deque([start])
    while q:
        ix, iz, fy = q.popleft()
        if (ix, iz, fy) == goal:
            return True
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cell = (ix + dx, iz + dz)
            for ny in grid["by_cell"].get(cell, []):
                nxt = (cell[0], cell[1], ny)
                if nxt in seen or abs(ny - fy) > 0.46:
                    continue
                seen.add(nxt)
                q.append(nxt)
    return False


def flood(grid, starts):
    seen = set()
    q = deque()
    for start in starts:
        if start in grid["walk"] and start not in seen:
            seen.add(start)
            q.append(start)
    while q:
        ix, iz, fy = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            cell = (ix + dx, iz + dz)
            for ny in grid["by_cell"].get(cell, []):
                nxt = (cell[0], cell[1], ny)
                if nxt in seen or abs(ny - fy) > 0.46:
                    continue
                seen.add(nxt)
                q.append(nxt)
    return seen


def node_xz(grid, node):
    return grid["minx"] + node[0] * STEP, grid["minz"] + node[1] * STEP


def wall_gap_width(walls, px, pz):
    solid = [m for m in walls if "lintel" not in m["id"]]
    if not solid:
        return None
    wall = min(solid, key=lambda m: math.hypot(m["position"][0] - px, m["position"][2] - pz))
    if math.hypot(wall["position"][0] - px, wall["position"][2] - pz) > 1.6:
        return None
    size = module_size(wall)
    along_x = size[0] >= size[2]
    plane = wall["position"][2] if along_x else wall["position"][0]
    best = 0.0
    run = 0.0
    for i in range(-50, 51):
        along = (px if along_x else pz) + i * 0.05
        x, z = (along, plane) if along_x else (plane, along)
        covered = False
        for other in solid:
            ox, _, oz = other["position"]
            sx, _, sz = module_size(other)
            if along_x and abs(z - oz) <= sz / 2 + 0.04 and abs(x - ox) <= sx / 2:
                covered = True
                break
            if not along_x and abs(x - ox) <= sx / 2 + 0.04 and abs(z - oz) <= sz / 2:
                covered = True
                break
        if covered:
            run = 0.0
        else:
            run += 0.05
            best = max(best, run)
    return best if best > 0 else None


def door_clearance(layout):
    issues = []
    modules = layout["modules"]
    doors = [m for m in modules if m.get("role") == "door"]
    walls = [m for m in modules if m.get("role") == "wall"]
    floors = [m for m in modules if m.get("role") in WALK_ROLES]
    obstacles = [m for m in modules if m.get("role") in BLOCK_ROLES]
    for door in doors:
        if any(token in door["id"] for token in ("jamb", "head", "surround", "frame")):
            continue
        sx, sy, sz = module_size(door)
        width = max(sx, sz)
        height = sy
        if min(sx, sz) > 0.28:
            if width + 1e-6 < MIN_DOOR_W or height + 1e-6 < MIN_DOOR_H:
                issues.append(
                    f"door {door['id']} opening {width:.2f}x{height:.2f} under {MIN_DOOR_W:.2f}x{MIN_DOOR_H:.2f}"
                )
            continue
        if height + 1e-6 < MIN_DOOR_H:
            issues.append(f"door {door['id']} height {height:.2f} under {MIN_DOOR_H:.2f}")
        # A swung leaf sits beside the opening. Measure the wall gap, not the leaf.
        px, _, pz = door["position"]
        gap = wall_gap_width(walls, px, pz)
        if gap is None:
            best = 0.0
            for axis in ("x", "z"):
                run = 0.0
                local_best = 0.0
                for i in range(-20, 21):
                    qx, qz = (px + i * 0.05, pz) if axis == "x" else (px, pz + i * 0.05)
                    heights = floor_heights(qx, qz, floors)
                    if heights and occupied(qx, qz, obstacles, heights[0], 0.22) is None:
                        run += 0.05
                        local_best = max(local_best, run)
                    else:
                        run = 0.0
                best = max(best, local_best)
            gap = best
        if gap + 1e-6 < MIN_DOOR_W:
            issues.append(f"door {door['id']} clear gap {gap:.2f}m under {MIN_DOOR_W:.2f}m")
    return issues


def marker_block(layout, marker, grid):
    x, y, z = marker["position"]
    node, dist = nearest_walk(grid, x, z, y)
    if node is None or dist > 0.45:
        return "no walk cell under marker"
    fy = node[2]
    hit = occupied(x, z, grid["obstacles"], fy, 0.05)
    if hit:
        return f"marker inside {hit}"
    hit_r = occupied(x, z, grid["obstacles"], fy, RADIUS)
    if hit_r:
        return f"marker too close to {hit_r}"
    return None


def main():
    staging, layouts = load_maps()
    by_slug = defaultdict(list)
    for st in staging:
        by_slug[Path(st["map"]).stem].append(st)

    path_fails = []
    door_fails = []
    marker_fails = []
    exit_fails = []
    role_fails = []
    marked = 0
    for slug, scenes in sorted(by_slug.items()):
        layout = layouts[slug]
        for issue in unmarked_modules(layout):
            role_fails.append(f"{slug}: {issue}")
        marked += len(layout.get("modules") or [])
        grid = build_walk(layout)
        markers = {m["id"]: m for m in layout["markers"]}
        exits = [m for m in layout["markers"] if m.get("kind") == "exit"]
        stands = [m for m in layout["markers"] if m.get("kind") == "stand"]
        for issue in door_clearance(layout):
            door_fails.append(f"{slug}: {issue}")
        if len(exits) != 1:
            exit_fails.append(f"{slug}: expected 1 exit marker, found {len(exits)}")
            exit_node = None
        else:
            exit_marker = exits[0]
            issue = marker_block(layout, exit_marker, grid)
            if issue:
                marker_fails.append(f"{slug} {exit_marker['id']}: {issue}")
            exit_node, exit_dist = nearest_walk(
                grid, exit_marker["position"][0], exit_marker["position"][2], exit_marker["position"][1]
            )
            if exit_node is None or exit_dist > 0.45:
                exit_fails.append(f"{slug}: exit {exit_marker['id']} has no walk cell")
                exit_node = None
            else:
                for stand in stands:
                    dist = math.hypot(
                        exit_marker["position"][0] - stand["position"][0],
                        exit_marker["position"][2] - stand["position"][2],
                    )
                    # Talk radius is horizontal. Upper floors are a separate storey.
                    same_storey = abs(exit_marker["position"][1] - stand["position"][1]) < 1.2
                    if same_storey and dist + 1e-6 < TALK_RADIUS:
                        exit_fails.append(
                            f"{slug}: exit {exit_marker['id']} is {dist:.2f}m from {stand['id']}, inside talk radius {TALK_RADIUS:.1f}m"
                        )
        for st in scenes:
            spawn = markers[st["player_spawn"]]
            spawn_issue = marker_block(layout, spawn, grid)
            if spawn_issue:
                marker_fails.append(f"{slug} {spawn['id']}: {spawn_issue}")
            start, start_d = nearest_walk(grid, spawn["position"][0], spawn["position"][2], spawn["position"][1])
            if start is None or start_d > 0.45:
                path_fails.append(
                    f"{st['scene_id']} {slug}: spawn {st['player_spawn']} has no walk cell ({start_d:.2f})"
                )
                continue
            if exit_node is not None and not reachable(grid, start, exit_node):
                exit_fails.append(
                    f"{st['scene_id']} {slug}: {st['player_spawn']} cannot reach {exits[0]['id']}"
                )
            if st.get("exit") and exits and st["exit"] != exits[0]["id"]:
                exit_fails.append(f"{st['scene_id']}: staging exit {st['exit']} does not match {exits[0]['id']}")
            for stand in st["stands"]:
                marker = markers[stand["marker"]]
                stand_issue = marker_block(layout, marker, grid)
                if stand_issue:
                    marker_fails.append(f"{slug} {marker['id']}: {stand_issue}")
                goal, goal_d = nearest_walk(
                    grid, marker["position"][0], marker["position"][2], marker["position"][1]
                )
                if goal is None or goal_d > 0.45:
                    path_fails.append(
                        f"{st['scene_id']} {slug}: stand {stand['marker']} has no walk cell ({goal_d:.2f})"
                    )
                    continue
                if not reachable(grid, start, goal):
                    path_fails.append(
                        f"{st['scene_id']} {slug}: {st['player_spawn']} cannot reach {stand['marker']}"
                    )

    print(f"maps checked: {len(by_slug)} scenes: {len(staging)}")
    print(f"modules marked: {marked}")
    print(f"role fails: {len(role_fails)}")
    for line in role_fails:
        print(" ", line)
    print(f"path fails: {len(path_fails)}")
    for line in path_fails:
        print(" ", line)
    print(f"marker fails: {len(marker_fails)}")
    for line in marker_fails:
        print(" ", line)
    print(f"door fails: {len(door_fails)}")
    for line in door_fails:
        print(" ", line)
    print(f"exit fails: {len(exit_fails)}")
    for line in exit_fails:
        print(" ", line)
    if path_fails or marker_fails or door_fails or exit_fails or role_fails:
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
