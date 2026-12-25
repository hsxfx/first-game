#!/usr/bin/env python3
"""Add original point lights to the 59 V03–V05 maps.

Night maps are the later rooms whose converted scenes all start at 18:00 or
later, or before 06:00. Those lights are darker and warmer. Maps used by both
a day scene and a night scene keep the day light so the day scene stays
readable. Marker ids and positions are left unchanged. MIT.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYOUTS = ROOT / "source" / "layouts"
STAGING = ROOT / "data" / "staging"

# Maps whose every converted V03–V05 scene is a night scene.
NIGHT_MAPS = {
    "anchor_bell_backroom",
    "baker_street_221b",
    "baskerville_cellar",
    "baskerville_guest_room",
    "baskerville_hall_parlor",
    "black_tor_hut",
    "briony_lodge_upstairs",
    "covent_garden_box",
    "dartmoor_tin_mine",
    "diogenes_inner_room",
    "diogenes_tea_gallery",
    "dover_old_customs_shed",
    "dover_west_breakwater_shed",
    "grimpen_causeway",
    "grimpen_mire_trail",
    "grimpen_mire_wall",
    "lestrade_parlor",
    "lestrade_study",
    "mayfair_cellar_ledger",
    "mayfair_underground_salon",
    "meiringen_abbey_inn_attic",
    "meiringen_post_office_loft",
    "meiringen_telegraph_office",
    "moriarty_salon_inner",
    "night_train_compartment",
    "opera_cloakroom",
    "paddington_freight_shed",
    "royal_opera_dressing_room",
    "scotland_yard_archive",
    "scotland_yard_clocktower_vault",
    "southbank_barge_wharf",
    "southbank_clinic",
    "southbank_salt_warehouse",
    "southwark_customs_pier",
    "thames_culvert_gate",
    "whitechapel_apothecary",
    "whitehall_cabinet",
}


def later_slugs() -> list[str]:
    slugs = []
    seen = set()
    for path in sorted(STAGING.glob("V0[345]_*.json")):
        staging = json.loads(path.read_text(encoding="utf-8"))
        slug = Path(staging["map"]).stem
        if slug not in seen:
            seen.add(slug)
            slugs.append(slug)
    if len(slugs) != 59:
        raise SystemExit(f"expected 59 later maps, found {len(slugs)}")
    return slugs


def floor_top(module: dict) -> float:
    return module["position"][1] + module["size"][1] / 2


def half_extent(module: dict) -> tuple[float, float]:
    sx, _sy, sz = module["size"]
    yaw = math.radians(module.get("yaw", 0) or 0)
    # Axis-aligned bound of a yawed box.
    hx = abs(math.cos(yaw)) * sx / 2 + abs(math.sin(yaw)) * sz / 2
    hz = abs(math.sin(yaw)) * sx / 2 + abs(math.cos(yaw)) * sz / 2
    return hx, hz


def clusters(layout: dict) -> list[dict]:
    floors = [m for m in layout["modules"] if m.get("role") == "floor"]
    groups: dict[float, list] = {}
    for floor in floors:
        key = round(floor_top(floor) * 5) / 5
        groups.setdefault(key, []).append(floor)
    ceilings = [
        m
        for m in layout["modules"]
        if m.get("role") == "ceiling" or str(m.get("id", "")).startswith("ceiling")
    ]
    out = []
    for top, members in sorted(groups.items()):
        min_x = min(m["position"][0] - half_extent(m)[0] for m in members)
        max_x = max(m["position"][0] + half_extent(m)[0] for m in members)
        min_z = min(m["position"][2] - half_extent(m)[1] for m in members)
        max_z = max(m["position"][2] + half_extent(m)[1] for m in members)
        span_x = max_x - min_x
        span_z = max_z - min_z
        if span_x * span_z < 1.2 and len(groups) > 1:
            continue
        cx = (min_x + max_x) / 2
        cz = (min_z + max_z) / 2
        y = top + 2.15
        for ceiling in ceilings:
            bottom = ceiling["position"][1] - ceiling["size"][1] / 2
            if bottom > top + 1.6:
                y = min(y, bottom - 0.18)
        y = max(y, top + 1.85)
        out.append(
            {
                "center": (cx, y, cz),
                "span": max(span_x, span_z),
                "axis": "x" if span_x >= span_z else "z",
            }
        )
    if not out:
        spawn = next(m for m in layout["markers"] if m.get("kind") == "spawn")
        out.append({"center": (spawn["position"][0], spawn["position"][1] + 2.15, spawn["position"][2]), "span": 6.0, "axis": "x"})
    return out


def light_points(cluster: dict) -> list[tuple[float, float, float]]:
    cx, y, cz = cluster["center"]
    points = [(cx, y, cz)]
    if cluster["span"] > 9:
        offset = cluster["span"] * 0.28
        if cluster["axis"] == "x":
            points.append((cx - offset, y, cz))
            points.append((cx + offset, y, cz))
        else:
            points.append((cx, y, cz - offset))
            points.append((cx, y, cz + offset))
    return points


def fixture(light_id: str, position: tuple[float, float, float]) -> dict:
    return {
        "id": light_id.replace("light_", "light_fixture_"),
        "kind": "cylinder",
        "size": [0.16, 0.08, 0.16],
        "radius": 0.08,
        "height": 0.08,
        "position": [round(position[0], 3), round(position[1], 3), round(position[2], 3)],
        "color": "lamp",
        "role": "prop",
    }


def apply(layout: dict, night: bool) -> dict:
    layout["modules"] = [m for m in layout["modules"] if not str(m.get("id", "")).startswith("light_fixture_")]
    lighting = "night" if night else "day"
    color = [0.92, 0.62, 0.32] if night else [1.0, 0.90, 0.74]
    intensity = 9.0 if night else 16.0
    lights = []
    index = 0
    for cluster in clusters(layout):
        for point in light_points(cluster):
            index += 1
            light_id = f"light_{index}"
            pos = (round(point[0], 3), round(point[1], 3), round(point[2], 3))
            span = cluster["span"]
            lights.append(
                {
                    "id": light_id,
                    "kind": "point",
                    "position": [pos[0], pos[1], pos[2]],
                    "color": color,
                    "intensity": intensity,
                    "range": round(max(8.0, span * 0.9), 2),
                    "lighting": lighting,
                }
            )
            layout["modules"].append(fixture(light_id, pos))
    layout["lighting"] = lighting
    layout["lights"] = lights
    return layout


def main() -> None:
    night_maps = []
    day_maps = []
    for slug in later_slugs():
        path = LAYOUTS / f"{slug}.json"
        layout = json.loads(path.read_text(encoding="utf-8"))
        before = [(m["id"], m.get("kind"), list(m["position"]), m.get("yaw", 0)) for m in layout["markers"]]
        night = slug in NIGHT_MAPS
        apply(layout, night)
        after = [(m["id"], m.get("kind"), list(m["position"]), m.get("yaw", 0)) for m in layout["markers"]]
        if before != after:
            raise SystemExit(f"markers moved on {slug}")
        path.write_text(json.dumps(layout, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (night_maps if night else day_maps).append(slug)
        print(f"{slug}: {layout['lighting']} lights {len(layout['lights'])}")
    print(f"night maps: {len(night_maps)}")
    print(f"day maps: {len(day_maps)}")


if __name__ == "__main__":
    main()
