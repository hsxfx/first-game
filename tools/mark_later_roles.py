#!/usr/bin/env python3
"""Mark every V03–V05 map module walkable or blocking.

The layout role field stays the contract: floor and step are walkable;
wall, prop, mass, and door are blocking. Ceilings, windows, fog volumes,
and lamp fixtures receive a blocking role. Fog and low lamp fixtures are
lifted above head height so a blocking mark does not close a walk or a
door gap. Marker ids and positions are left unchanged.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYOUTS = ROOT / "source" / "layouts"
STAGING = ROOT / "data" / "staging"

WALK_ROLES = {"floor", "step"}
BLOCK_ROLES = {"wall", "prop", "mass", "door"}
ROLE_MAP = {
    "ceiling": "mass",
    "window": "wall",
    "fog": "mass",
    "light": "prop",
}
HEAD_CLEAR = 1.78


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


def module_height(module: dict) -> float:
    if "size" in module:
        return module["size"][1]
    return module.get("height", 1.0)


def floor_top_under(layout: dict, x: float, z: float) -> float | None:
    best = None
    for module in layout["modules"]:
        if module.get("role") not in WALK_ROLES:
            continue
        px, _, pz = module["position"]
        sx, _, sz = module["size"] if "size" in module else (module.get("radius", 0.2) * 2, 0, module.get("radius", 0.2) * 2)
        if abs(x - px) <= sx / 2 + 0.05 and abs(z - pz) <= sz / 2 + 0.05:
            top = module["position"][1] + module_height(module) / 2
            if best is None or top > best:
                best = top
    return best


def lift_above_head(module: dict, floor_top: float) -> bool:
    height = module_height(module)
    bottom = module["position"][1] - height / 2
    need = floor_top + HEAD_CLEAR
    if bottom + 1e-6 >= need:
        return False
    module["position"][1] = round(need + height / 2, 3)
    return True


def mark(layout: dict) -> tuple[int, int]:
    changed = 0
    lifted = 0
    for module in layout["modules"]:
        role = module.get("role")
        if role in ROLE_MAP:
            module["role"] = ROLE_MAP[role]
            changed += 1
        if module.get("role") not in WALK_ROLES | BLOCK_ROLES:
            raise SystemExit(f"{layout['slug']} {module['id']} still unmarked")
    for module in layout["modules"]:
        if module["id"] == "fog" or module["id"].startswith("light_fixture_"):
            top = floor_top_under(layout, module["position"][0], module["position"][2])
            if top is None:
                top = 0.0
            if lift_above_head(module, top):
                lifted += 1
                if module["id"].startswith("light_fixture_"):
                    light_id = module["id"].replace("light_fixture_", "light_")
                    for light in layout.get("lights") or []:
                        if light["id"] == light_id:
                            light["position"][1] = module["position"][1]
    return changed, lifted


def main() -> None:
    marked = 0
    reassigned = 0
    lifted = 0
    for slug in later_slugs():
        path = LAYOUTS / f"{slug}.json"
        layout = json.loads(path.read_text(encoding="utf-8"))
        before = [(m["id"], list(m["position"]), m.get("yaw", 0)) for m in layout["markers"]]
        changed, raised = mark(layout)
        after = [(m["id"], list(m["position"]), m.get("yaw", 0)) for m in layout["markers"]]
        if before != after:
            raise SystemExit(f"markers moved on {slug}")
        path.write_text(json.dumps(layout, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        marked += len(layout["modules"])
        reassigned += changed
        lifted += raised
        print(f"{slug}: modules {len(layout['modules'])} reassigned {changed} lifted {raised}")
    print(f"modules marked: {marked}")
    print(f"roles reassigned: {reassigned}")
    print(f"volumes lifted: {lifted}")


if __name__ == "__main__":
    main()
