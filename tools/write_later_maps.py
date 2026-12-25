#!/usr/bin/env python3
"""Write data/maps/later.json from existing V03–V05 staging and marker ids.

Does not move markers. Mesh paths point at the placeholder GLBs already in the repo.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "maps" / "later.json"


def main() -> None:
    scenes = {}
    for path in sorted((ROOT / "data" / "staging").glob("V0[345]_*.json")):
        staging = json.loads(path.read_text())
        stands = []
        for stand in staging["stands"]:
            character = stand["character"]
            stands.append(
                {
                    "id": stand["marker"],
                    "character": character,
                    "mesh": f"assets/characters/{character}.glb",
                }
            )
        scenes[staging["scene_id"]] = {
            "map": staging["map"],
            "spawn": staging["player_spawn"],
            "stands": stands,
            "exit": staging["exit"],
        }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "stand_talk_radius": 2.4,
        "person_radius": 0.25,
        "scenes": scenes,
    }
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT.relative_to(ROOT)} scenes {len(scenes)}")


if __name__ == "__main__":
    main()
