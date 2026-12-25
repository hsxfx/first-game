#!/usr/bin/env python3
"""Place one exit marker on each V03–V05 map.

The marker sits in a doorway a person can reach from spawn, outside stand talk
radii. Spawn and stand ids stay unchanged. Original layout data. MIT.
"""

from __future__ import annotations

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLACE_CLEAR = 2.46
sys.path.insert(0, str(ROOT / "tools"))

from check_walk_paths import (  # noqa: E402
    TALK_RADIUS,
    build_walk,
    flood,
    load_maps,
    nearest_walk,
    node_xz,
)

# Open maps have a mouth, gate, path end, or jetty head instead of a door leaf.
OPENINGS = {
    "black_tor_hut": (0.0, 0.55),
    "meiringen_abbey_inn_attic": (0.0, 0.55),
    "meiringen_post_office_loft": (0.0, 0.55),
    "reichenbach_north_ridge_shed": (0.0, 0.55),
    "diogenes_back_corridor": (0.0, 4.70),
    "diogenes_tea_gallery": (0.0, 4.70),
    "opera_cloakroom": (0.0, 4.70),
    "scotland_yard_evidence_corridor": (0.0, 4.70),
    "paddington_freight_shed": (0.0, 1.40),
    "grimpen_causeway": (0.20, 5.20),
    "grimpen_mire_trail": (0.20, 5.20),
    "grimpen_mire_wall": (0.20, 5.20),
    "reichenbach_falls_cliff": (0.0, 5.60),
    "reichenbach_mule_path": (0.0, 5.60),
    "reichenbach_north_cliff": (0.0, 5.60),
    "southbank_barge_wharf": (0.0, -4.55),
    "dover_west_breakwater_shed": (0.0, -4.55),
    "dartmoor_tin_mine": (0.0, -2.20),
    "baker_street_221b": (0.45, 2.40),
    "southbank_clinic": (0.0, 1.15),
    "moriarty_salon_inner": (0.0, 2.7),
    "princetown_post": (3.6, 4.35),
    "thames_culvert_gate": (0.0, -3.6),
    "baskerville_backyard_gate": (0.0, -3.85),
}


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def wall_gap_center(layout: dict, door: dict) -> tuple[float, float] | None:
    """Return the center of the wall opening nearest a swung door leaf."""
    walls = [m for m in layout["modules"] if m.get("role") == "wall" and "lintel" not in m["id"]]
    if not walls:
        return None
    wall = min(
        walls,
        key=lambda m: math.hypot(m["position"][0] - door["position"][0], m["position"][2] - door["position"][2]),
    )
    size = wall.get("size", [1, 1, 1])
    along_x = size[0] >= size[2]
    plane = wall["position"][2] if along_x else wall["position"][0]
    samples = []
    for i in range(-40, 41):
        along = (wall["position"][0] if along_x else wall["position"][2]) + i * 0.1
        x, z = (along, plane) if along_x else (plane, along)
        covered = False
        for other in walls:
            px, _, pz = other["position"]
            sx, _, sz = other.get("size", [1, 1, 1])
            if along_x and abs(z - pz) <= sz / 2 + 0.05 and abs(x - px) <= sx / 2 + 0.02:
                covered = True
                break
            if not along_x and abs(x - px) <= sx / 2 + 0.05 and abs(z - pz) <= sz / 2 + 0.02:
                covered = True
                break
        samples.append((along, covered))
    best = None
    run = []
    door_along = door["position"][0] if along_x else door["position"][2]
    for along, covered in samples + [(0, True)]:
        if not covered:
            run.append(along)
            continue
        if len(run) >= 6:
            center = (run[0] + run[-1]) / 2
            width = run[-1] - run[0]
            score = (abs(center - door_along), -width)
            if best is None or score < best[0]:
                best = (score, center)
        run = []
    if best is None:
        return None
    center = best[1]
    if along_x:
        return center, plane
    return plane, center


def opening_for(layout: dict) -> tuple[float, float]:
    slug = layout["slug"]
    if slug in OPENINGS:
        return OPENINGS[slug]
    lintels = [m for m in layout["modules"] if "lintel" in m["id"] or m["id"].endswith("_head")]
    doors = [
        m
        for m in layout["modules"]
        if m.get("role") == "door" and not any(token in m["id"] for token in ("jamb", "head", "surround", "grille"))
    ]
    if lintels and doors:
        door = doors[0]
        lintel = min(
            lintels,
            key=lambda m: math.hypot(m["position"][0] - door["position"][0], m["position"][2] - door["position"][2]),
        )
        return lintel["position"][0], lintel["position"][2]
    if lintels:
        return lintels[0]["position"][0], lintels[0]["position"][2]
    if doors:
        gap = wall_gap_center(layout, doors[0])
        if gap:
            return gap
        return doors[0]["position"][0], doors[0]["position"][2]
    raise RuntimeError(f"no doorway on {slug}")


def stand_clearance(x, z, y, stands):
    best = 1e9
    nearest = None
    for stand in stands:
        if abs(stand["position"][1] - y) >= 1.2:
            continue
        dist = math.hypot(x - stand["position"][0], z - stand["position"][2])
        if dist < best:
            best = dist
            nearest = stand
    return best, nearest


def choose_exit(grid, reach, opening, stands, spawn_y):
    ox, oz = opening
    candidates = []
    for node in reach:
        x, z = node_xz(grid, node)
        if abs(node[2] - spawn_y) > 0.8 and spawn_y < 1.0:
            continue
        dist = math.hypot(x - ox, z - oz)
        if dist > 1.15:
            continue
        clear, _stand = stand_clearance(x, z, node[2], stands)
        # Stay in the doorway. Stand clearance is handled by moving stands.
        candidates.append((-dist, clear, x, z, node[2]))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    _neg, clear, x, z, fy = candidates[0]
    return (clear >= PLACE_CLEAR, _neg, clear, x, z, fy)


def nudge_stands(layout, exit_x, exit_z, exit_y, grid, reach):
    """Move stands that sit inside the exit talk gap. Ids stay put."""
    moved = []
    stands = [m for m in layout["markers"] if m.get("kind") == "stand"]
    for stand in stands:
        if abs(stand["position"][1] - exit_y) >= 1.2:
            continue
        dist = math.hypot(stand["position"][0] - exit_x, stand["position"][2] - exit_z)
        if dist + 1e-6 >= PLACE_CLEAR:
            continue
        best = None
        for node in reach:
            if abs(node[2] - stand["position"][1]) >= 1.2:
                continue
            cx, cz = node_xz(grid, node)
            if math.hypot(cx - exit_x, cz - exit_z) + 1e-6 < PLACE_CLEAR:
                continue
            clash = False
            for other in layout["markers"]:
                if other["id"] == stand["id"] or other.get("kind") == "exit":
                    continue
                if abs(other["position"][1] - node[2]) >= 1.2:
                    continue
                if math.hypot(cx - other["position"][0], cz - other["position"][2]) < 0.55:
                    clash = True
                    break
            if clash:
                continue
            move = math.hypot(cx - stand["position"][0], cz - stand["position"][2])
            if best is None or move < best[0]:
                best = (move, cx, cz, node[2])
        if best is None:
            raise RuntimeError(f"could not clear {stand['id']} from exit on {layout['slug']}")
        stand["position"] = [round(best[1], 3), round(best[3], 3), round(best[2], 3)]
        moved.append(stand["id"])
    return moved


def yaw_out(opening, x, z):
    dx, dz = x - opening[0], z - opening[1]
    if math.hypot(dx, dz) < 0.05:
        return 0
    # yaw 0 faces -Z. Convert the outward vector to degrees.
    return int(round(math.degrees(math.atan2(dx, -dz))))


def main() -> None:
    staging, layouts = load_maps()
    by_slug = defaultdict(list)
    for item in staging:
        by_slug[Path(item["map"]).stem].append(item)

    report = []
    for slug, scenes in sorted(by_slug.items()):
        layout = layouts[slug]
        layout["markers"] = [m for m in layout["markers"] if m.get("kind") != "exit"]
        grid = build_walk(layout)
        markers = {m["id"]: m for m in layout["markers"]}
        starts = []
        spawn_y = 0.0
        for scene in scenes:
            spawn = markers[scene["player_spawn"]]
            spawn_y = spawn["position"][1]
            node, dist = nearest_walk(grid, spawn["position"][0], spawn["position"][2], spawn["position"][1])
            if node is None or dist > 0.45:
                raise RuntimeError(f"{scene['scene_id']} spawn has no walk cell")
            starts.append(node)
        reach = flood(grid, starts)
        opening = opening_for(layout)
        stands = [m for m in layout["markers"] if m.get("kind") == "stand"]
        choice = choose_exit(grid, reach, opening, stands, spawn_y)
        if choice is None:
            raise RuntimeError(f"{slug}: no reachable doorway cell near {opening}")
        _clear_ok, _neg, clear, x, z, fy = choice
        moved = []
        if clear + 1e-6 < PLACE_CLEAR:
            moved = nudge_stands(layout, x, z, fy, grid, reach)
            grid = build_walk(layout)
            stands = [m for m in layout["markers"] if m.get("kind") == "stand"]
            clear, _stand = stand_clearance(x, z, fy, stands)
            if clear + 1e-6 < TALK_RADIUS:
                raise RuntimeError(f"{slug}: exit still {clear:.2f}m from a stand")
        exit_id = f"exit_{slug}"
        layout["markers"].append(
            {
                "id": exit_id,
                "kind": "exit",
                "scene_id": None,
                "character_id": None,
                "label": f"{layout['title']} exit",
                "position": [round(x, 3), round(fy, 3), round(z, 3)],
                "yaw": yaw_out(opening, x, z),
                "radius": 1.6,
            }
        )
        write_json(ROOT / "source" / "layouts" / f"{slug}.json", layout)
        for scene in scenes:
            path = ROOT / "data" / "staging" / f"{scene['scene_id']}.json"
            data = json.loads(path.read_text())
            data["exit"] = exit_id
            write_json(path, data)
        report.append((slug, exit_id, round(x, 3), round(fy, 3), round(z, 3), round(clear, 2), moved))

    for slug, exit_id, x, y, z, clear, moved in report:
        extra = f" moved {', '.join(moved)}" if moved else ""
        print(f"{exit_id} @ ({x}, {y}, {z}) stand clearance {clear:.2f}m{extra}")
    print(f"placed {len(report)} exits")


if __name__ == "__main__":
    main()
