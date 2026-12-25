#!/usr/bin/env python3
"""Load the playable story catalogs and scene files.

Reads the contract files in documented order, opens each scene file named by
runtime.json, and fails if a required file or scene is missing. R5_S04 and
R6_S05 are stops from play_stops.json. This script does not print dialogue.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

STORY = Path(__file__).resolve().parent
REPO = STORY.parent.parent

LOAD_ORDER = (
    "manifest.json",
    "runtime.json",
    "locations.json",
    "order.json",
    "links.json",
    "conditions.json",
    "actions.json",
    "effects.json",
    "cast.json",
    "cast_fallback.json",
    "play_stops.json",
    "save_schema.json",
)

REQUIRED_STOPS = ("R5_S04", "R6_S05")

REQUIRED_FIELDS = {
    "manifest.json": (
        "schema",
        "project_code",
        "entry_scene_id",
        "first_choice_node_id",
        "location_aliases",
        "converted_scene_ids",
        "scenes",
        "files",
    ),
    "runtime.json": (
        "entry_scene_id",
        "first_choice_node_id",
        "location_aliases",
        "scene_count",
        "play_order",
        "scenes",
    ),
    "locations.json": ("aliases", "scenes", "locations"),
    "order.json": ("ordered_scene_count", "volumes", "routes"),
    "links.json": ("link_count", "links"),
    "conditions.json": ("condition_count", "conditions"),
    "actions.json": ("action_count", "action_keys", "actions"),
    "effects.json": ("scene_count", "effect_count", "schema_variants", "scenes"),
    "cast.json": ("speaker_count", "speakers", "speaker_labels_without_id"),
    "cast_fallback.json": ("generic_roles", "speakers", "dedicated_mesh_speaker_ids"),
    "play_stops.json": ("counts", "stops"),
    "save_schema.json": ("fields", "flag_id", "item_id"),
}

RUNTIME_SCENE_FIELDS = (
    "scene_id",
    "scene_file",
    "location_id",
    "speakers",
    "order",
    "flag_effects",
    "other_effects",
)


def fail(message: str) -> None:
    print(f"FAIL {message}")
    raise SystemExit(1)


def load_json(path: Path):
    if not path.is_file():
        fail(f"required file is missing: {path.relative_to(REPO) if path.is_relative_to(REPO) else path}")
    try:
        with path.open(encoding="utf-8") as fh:
            return json.load(fh)
    except json.JSONDecodeError as exc:
        fail(f"required file is not valid JSON: {path.name}: {exc.msg}")


def require_fields(name: str, doc: dict, fields: tuple[str, ...]) -> None:
    if not isinstance(doc, dict):
        fail(f"{name} is not an object")
    missing = [field for field in fields if field not in doc]
    if missing:
        fail(f"{name} is missing fields: {', '.join(missing)}")


def scene_path_for(scene_file: str) -> Path:
    path = Path(scene_file)
    if path.is_absolute():
        return path
    return REPO / path


def missing_scene_stops(play_stops: dict) -> set[str]:
    stops: set[str] = set()
    for row in play_stops.get("stops") or []:
        if not isinstance(row, dict):
            continue
        if row.get("kind") == "missing_scene" and isinstance(row.get("scene_id"), str):
            stops.add(row["scene_id"])
    return stops


def named_scene_ids(runtime: dict, locations: dict, links: dict) -> set[str]:
    named: set[str] = set()
    for scene in runtime.get("scenes") or []:
        order = scene.get("order") or {}
        next_id = order.get("next_scene_id")
        if isinstance(next_id, str):
            named.add(next_id)
    for row in locations.get("scenes") or []:
        next_id = row.get("next_scene_id")
        if isinstance(next_id, str):
            named.add(next_id)
    for row in links.get("links") or []:
        next_id = row.get("next_scene_id")
        if isinstance(next_id, str):
            named.add(next_id)
    return named


def open_scene(scene_id: str, scene_file: str) -> dict:
    path = scene_path_for(scene_file)
    if not path.is_file():
        fail(f"scene file is missing: {scene_file}")
    scene = load_json(path)
    if not isinstance(scene, dict):
        fail(f"scene file is not an object: {scene_file}")
    stored_id = scene.get("scene_id")
    if stored_id != scene_id:
        fail(f"{scene_file} scene_id is {stored_id}, expected {scene_id}")
    if "nodes" not in scene:
        fail(f"{scene_id} is missing nodes")
    return scene


def main() -> int:
    loaded: dict[str, dict] = {}
    for name in LOAD_ORDER:
        doc = load_json(STORY / name)
        require_fields(name, doc, REQUIRED_FIELDS[name])
        loaded[name] = doc

    manifest = loaded["manifest.json"]
    runtime = loaded["runtime.json"]
    locations = loaded["locations.json"]
    links = loaded["links.json"]
    play_stops = loaded["play_stops.json"]

    stops = missing_scene_stops(play_stops)
    for scene_id in REQUIRED_STOPS:
        if scene_id not in stops:
            fail(f"play_stops.json does not list missing-scene stop {scene_id}")
        if (STORY / "scenes" / f"{scene_id}.json").is_file():
            fail(f"{scene_id} is a stop and must not be opened as a scene file")

    scenes = runtime.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        fail("runtime.json scenes is empty")

    opened = 0
    opened_ids: list[str] = []
    for row in scenes:
        if not isinstance(row, dict):
            fail("runtime.json scene row is not an object")
        missing = [field for field in RUNTIME_SCENE_FIELDS if field not in row]
        if missing:
            fail(f"runtime.json scene row is missing fields: {', '.join(missing)}")
        scene_id = row["scene_id"]
        scene_file = row["scene_file"]
        if not isinstance(scene_id, str) or not isinstance(scene_file, str):
            fail("runtime.json scene_id or scene_file is missing")
        if scene_id in REQUIRED_STOPS:
            fail(f"{scene_id} is a stop and must not be opened")
        open_scene(scene_id, scene_file)
        opened += 1
        opened_ids.append(scene_id)

    expected = runtime.get("scene_count")
    if expected != opened:
        fail(f"opened {opened} scenes, runtime.json scene_count is {expected}")

    converted = set(manifest.get("converted_scene_ids") or [])
    if converted and converted != set(opened_ids):
        fail("runtime.json scene ids do not match manifest.json converted_scene_ids")

    entry = manifest.get("entry_scene_id")
    if entry not in opened_ids:
        fail(f"entry scene {entry} was not opened")

    for scene_id in named_scene_ids(runtime, locations, links):
        if scene_id in opened_ids or scene_id in stops:
            continue
        fail(f"named scene {scene_id} has no scene file and is not a play stop")

    print(
        "PASS "
        f"scenes={opened} "
        f"stops={','.join(REQUIRED_STOPS)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
