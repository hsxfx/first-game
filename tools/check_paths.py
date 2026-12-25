#!/usr/bin/env python3
"""Check that each scene spawn can walk to its stands, and that door gaps fit a person."""

from __future__ import annotations

import json
import math
import os
import sys
from collections import deque

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RADIUS = 0.28
STEP = 0.18
MAX_STEP = 0.40
PERSON_H = 1.60
STAND_REACH = 0.78
MIN_DOOR = 0.90
TALK_RADIUS = 0.75


def local_from_world(dx, dz, yaw_deg):
    yaw = math.radians(yaw_deg or 0)
    cy, sy = math.cos(yaw), math.sin(yaw)
    return dx * cy - dz * sy, dx * sy + dz * cy


def footprint(module):
    kind = module.get("kind", "box")
    px, py, pz = module["position"]
    if kind == "cylinder":
        radius = module.get("radius", 0.2)
        height = module.get("height", 1.0)
        return {
            "kind": "cyl",
            "x": px,
            "z": pz,
            "r": radius,
            "y0": py - height / 2,
            "y1": py + height / 2,
            "role": module.get("role", ""),
            "part": module.get("part", ""),
            "id": module["id"],
        }
    sx, sy, sz = module["size"]
    return {
        "kind": "box",
        "x": px,
        "z": pz,
        "hx": sx / 2,
        "hz": sz / 2,
        "yaw": module.get("yaw", 0),
        "y0": py - sy / 2,
        "y1": py + sy / 2,
        "role": module.get("role", ""),
        "part": module.get("part", ""),
        "id": module["id"],
    }


def contains(fp, x, z, pad=0.0):
    if fp["kind"] == "cyl":
        return (x - fp["x"]) ** 2 + (z - fp["z"]) ** 2 <= (fp["r"] + pad) ** 2
    lx, lz = local_from_world(x - fp["x"], z - fp["z"], fp["yaw"])
    return abs(lx) <= fp["hx"] + pad and abs(lz) <= fp["hz"] + pad


MARKED_ROLES = ("walkable", "blocking")


def walk_surface(fp):
    return fp["role"] == "walkable"


def blocks(fp, walk_y):
    if fp["role"] == "walkable":
        return False
    # Ceilings, windows, and light fixtures stay solid marks, and they do not close a walk.
    if fp.get("part") in ("ceiling", "window", "light"):
        return False
    if fp["id"].startswith(("gizmo", "door_jamb", "door_lintel")):
        return False
    if fp["y1"] <= walk_y + 0.30:
        return False
    if fp["y0"] >= walk_y + PERSON_H:
        return False
    return fp["role"] == "blocking"


class Walk:
    def __init__(self, layout):
        self.fps = [footprint(module) for module in layout["modules"]]
        xs, zs = [], []
        for marker in layout["markers"]:
            xs.append(marker["position"][0])
            zs.append(marker["position"][2])
        for fp in self.fps:
            if fp["kind"] == "cyl":
                xs.extend((fp["x"] - fp["r"], fp["x"] + fp["r"]))
                zs.extend((fp["z"] - fp["r"], fp["z"] + fp["r"]))
            else:
                reach = fp["hx"] + fp["hz"]
                xs.extend((fp["x"] - reach, fp["x"] + reach))
                zs.extend((fp["z"] - reach, fp["z"] + reach))
        self.bounds = (min(xs) - 1, max(xs) + 1, min(zs) - 1, max(zs) + 1)

    def floor_y(self, x, z, prefer):
        tops = [fp["y1"] for fp in self.fps if walk_surface(fp) and contains(fp, x, z, 0.03)]
        if not tops:
            return None
        reachable = [top for top in tops if top <= prefer + MAX_STEP]
        if reachable:
            return max(reachable)
        return min(tops, key=lambda top: abs(top - prefer))

    def hit(self, x, z, walk_y, pad=RADIUS):
        for fp in self.fps:
            if blocks(fp, walk_y) and contains(fp, x, z, pad):
                return fp["id"]
        return None

    def surfaces(self, x, z):
        tops = []
        for fp in self.fps:
            if walk_surface(fp) and contains(fp, x, z, 0.03):
                tops.append(fp["y1"])
        return tops

    def open_at(self, x, z, prefer):
        height = self.floor_y(x, z, prefer)
        if height is None or self.hit(x, z, height):
            return None
        return height

    def open_heights(self, x, z, current):
        found = []
        for height in self.surfaces(x, z):
            if abs(height - current) > MAX_STEP:
                continue
            if self.hit(x, z, height):
                continue
            found.append(height)
        return found

    def flood(self, start):
        sx, sy, sz = start
        seed = None
        for ring in range(0, 8):
            for dx in range(-ring, ring + 1):
                for dz in range(-ring, ring + 1):
                    if ring and max(abs(dx), abs(dz)) != ring:
                        continue
                    x, z = sx + dx * STEP, sz + dz * STEP
                    height = self.open_at(x, z, sy)
                    if height is not None and abs(height - sy) <= 0.7:
                        seed = (round(x / STEP), round(z / STEP), height)
                        break
                if seed:
                    break
            if seed:
                break
        if seed is None:
            return None, "spawn blocked or off the floor"
        queue = deque([(seed[0], seed[1], seed[2])])
        seen = {(seed[0], seed[1], round(seed[2], 2))}
        reached = {(seed[0], seed[1]): [seed[2]]}
        minx, maxx, minz, maxz = self.bounds
        while queue:
            cx, cz, height = queue.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                nx, nz = cx + dx, cz + dz
                x, z = nx * STEP, nz * STEP
                if not (minx <= x <= maxx and minz <= z <= maxz):
                    continue
                for nxt in self.open_heights(x, z, height):
                    state = (nx, nz, round(nxt, 2))
                    if state in seen:
                        continue
                    seen.add(state)
                    reached.setdefault((nx, nz), []).append(nxt)
                    queue.append((nx, nz, nxt))
        return reached, None

    def can_reach(self, seen, goal):
        gx, gy, gz = goal
        for fp in self.fps:
            if fp.get("part") in ("wall", "mass") and blocks(fp, gy) and contains(fp, gx, gz, 0.02):
                return False, "marker inside " + fp["id"]
        for (cx, cz), heights in seen.items():
            x, z = cx * STEP, cz * STEP
            if (x - gx) ** 2 + (z - gz) ** 2 > STAND_REACH ** 2:
                continue
            if any(abs(height - gy) <= 0.7 for height in heights):
                return True, "ok"
        return False, "no path"


def door_gaps(layout):
    """Clear width through each passage, ignoring a door leaf parked open."""
    fps = [footprint(module) for module in layout["modules"]]
    issues = []
    skip = {"doormat", "door_surround", "lintel_back_door", "door_lintel", "door_jamb_l", "door_jamb_r"}
    for module in layout["modules"]:
        if module["id"] in skip or module.get("kind", "box") != "box":
            continue
        if module.get("part") != "door" and module.get("role") != "door" and "door" not in module["id"]:
            continue
        fp = footprint(module)
        if fp["y0"] > 2.0:
            continue
        cx, cz = module["position"][0], module["position"][2]
        nearby = [
            other
            for other in fps
            if other.get("part") in ("wall", "mass")
            and other["kind"] == "box"
            and (other["x"] - cx) ** 2 + (other["z"] - cz) ** 2 < 2.6 ** 2
            and other["y0"] < 2.0
        ]
        if not nearby:
            # A door with no wall beside it is an open passage.
            continue
        votes_x = sum(1 for wall in nearby if wall["hx"] >= wall["hz"])
        run_along_x = votes_x >= (len(nearby) - votes_x)
        # Measure on the wall plane nearest the door, not on a leaf parked to one side.
        if run_along_x:
            plane = min(nearby, key=lambda wall: abs(wall["z"] - cz))["z"]
            origin = (cx, plane)
            direction = (1.0, 0.0)
        else:
            plane = min(nearby, key=lambda wall: abs(wall["x"] - cx))["x"]
            origin = (plane, cz)
            direction = (0.0, 1.0)
        samples = []
        for i in range(-36, 37):
            x = origin[0] + direction[0] * i * 0.05
            z = origin[1] + direction[1] * i * 0.05
            blocked = False
            for other in fps:
                if other.get("part") not in ("wall", "mass"):
                    continue
                if other["y0"] > 2.0 or not blocks(other, 0.0):
                    continue
                if contains(other, x, z, 0.01):
                    blocked = True
                    break
            samples.append(blocked)
        best = 0.0
        run = 0.0
        for blocked in samples:
            if blocked:
                run = 0.0
            else:
                run += 0.05
                best = max(best, run)
        # The opening has to sit beside this door, not somewhere else on the map.
        if best + 1e-6 < MIN_DOOR:
            issues.append((module["id"], round(best, 2), False))
    return issues


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def main():
    layouts = {}
    folder = os.path.join(ROOT, "source", "layouts")
    for name in os.listdir(folder):
        if name.endswith(".json"):
            layout = load_json(os.path.join(folder, name))
            layouts[layout["slug"]] = layout

    failures = []
    for slug, layout in sorted(layouts.items()):
        for module in layout["modules"]:
            if module.get("role") not in MARKED_ROLES:
                failures.append(f"{slug} unmarked module {module['id']}")
    staging_dir = os.path.join(ROOT, "data", "staging")
    for name in sorted(os.listdir(staging_dir)):
        if not name.endswith(".json"):
            continue
        scene = load_json(os.path.join(staging_dir, name))
        slug = os.path.splitext(os.path.basename(scene["map"]))[0]
        layout = layouts[slug]
        markers = {marker["id"]: marker for marker in layout["markers"]}
        walk = Walk(layout)
        spawn = markers[scene["player_spawn"]]
        hit = walk.hit(spawn["position"][0], spawn["position"][2], spawn["position"][1], pad=0.16)
        if hit:
            failures.append(f"{scene['scene_id']} {slug} spawn {spawn['id']} inside {hit}")
        seen, err = walk.flood(spawn["position"])
        targets = []
        for marker_id in [scene["player_spawn"], *[stand["marker"] for stand in scene["stands"]]]:
            if marker_id not in targets:
                targets.append(marker_id)
        for marker_id in targets:
            marker = markers.get(marker_id)
            if marker is None:
                failures.append(f"{scene['scene_id']} missing marker {marker_id}")
                continue
            if err:
                failures.append(f"{scene['scene_id']} {slug} {marker_id}: {err}")
                continue
            ok, why = walk.can_reach(seen, marker["position"])
            if not ok:
                failures.append(f"{scene['scene_id']} {slug} {marker_id}: {why}")

    for slug, layout in sorted(layouts.items()):
        for door_id, width, _crossed in door_gaps(layout):
            failures.append(f"{slug} door {door_id} clear width {width}m")

    spawns_by_slug = {}
    for name in sorted(os.listdir(staging_dir)):
        if not name.endswith(".json"):
            continue
        scene = load_json(os.path.join(staging_dir, name))
        slug = os.path.splitext(os.path.basename(scene["map"]))[0]
        spawns_by_slug.setdefault(slug, []).append(scene["player_spawn"])

    for slug, layout in sorted(layouts.items()):
        exits = [marker for marker in layout["markers"] if marker["kind"] == "exit"]
        if not exits:
            failures.append(f"{slug} has no exit marker")
            continue
        stands = [marker for marker in layout["markers"] if marker["kind"] == "stand"]
        markers = {marker["id"]: marker for marker in layout["markers"]}
        walk = Walk(layout)
        for exit_marker in exits:
            pos = exit_marker["position"]
            if walk.hit(pos[0], pos[2], pos[1], pad=0.12):
                failures.append(f"{slug} {exit_marker['id']} blocked by {walk.hit(pos[0], pos[2], pos[1], pad=0.12)}")
            for stand in stands:
                dx = pos[0] - stand["position"][0]
                dz = pos[2] - stand["position"][2]
                dy = pos[1] - stand["position"][1]
                if (dx * dx + dz * dz) ** 0.5 < TALK_RADIUS and abs(dy) < 1.2:
                    failures.append(f"{slug} {exit_marker['id']} inside talk radius of {stand['id']}")
            reached = False
            for spawn_id in spawns_by_slug.get(slug, []):
                spawn = markers[spawn_id]
                seen, err = walk.flood(spawn["position"])
                if err:
                    continue
                ok, _why = walk.can_reach(seen, pos)
                if ok:
                    reached = True
                    break
            if spawns_by_slug.get(slug) and not reached:
                failures.append(f"{slug} {exit_marker['id']} is not reachable from a scene spawn")
        for spawn_id in spawns_by_slug.get(slug, []):
            spawn = markers[spawn_id]
            seen, err = walk.flood(spawn["position"])
            if err:
                failures.append(f"{slug} {spawn_id}: {err}")
                continue
            if not any(walk.can_reach(seen, exit_marker["position"])[0] for exit_marker in exits):
                failures.append(f"{slug} {spawn_id} cannot reach an exit")

    if failures:
        print(f"{len(failures)} path or door problems")
        for item in failures:
            print(" ", item)
        return 1
    print("spawn paths, door gaps, and exits clear")
    return 0


if __name__ == "__main__":
    sys.exit(main())
