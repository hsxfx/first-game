#!/usr/bin/env python3
"""Check converted story catalogs and scene text.

Fails when a converted scene is missing from the manifest, locations.json,
order.json, or effects.json, or when a dialogue line or choice text differs
from the stored scene file.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

STORY = Path(__file__).resolve().parent


def load_json(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def catalog_ids(manifest, locations, order, effects):
    manifest_ids = list(manifest.get("converted_scene_ids") or [])
    location_ids = [row.get("scene_id") for row in locations.get("scenes") or []]
    order_ids = []
    for block in list((order.get("volumes") or {}).values()) + list((order.get("routes") or {}).values()):
        order_ids.extend(block.get("scene_order") or [])
    effect_ids = [row.get("scene_id") for row in effects.get("scenes") or []]
    return {
        "manifest.json": manifest_ids,
        "locations.json": location_ids,
        "order.json": order_ids,
        "effects.json": effect_ids,
    }


def node_map(scene):
    return {
        node.get("node_id"): node
        for node in scene.get("nodes") or []
        if isinstance(node, dict) and node.get("node_id")
    }


def check_scene_text(scene_id: str, scene: dict, failures: list[str]) -> tuple[int, int]:
    nodes = node_map(scene)
    line_count = 0
    choice_count = 0

    for line in scene.get("lines") or []:
        line_count += 1
        node_id = line.get("node_id")
        node = nodes.get(node_id)
        if node is None:
            failures.append(f"{scene_id}: dialogue line {node_id} is not in the stored scene nodes")
            continue
        if line.get("text") != node.get("text"):
            failures.append(
                f"{scene_id}: dialogue line {node_id} text differs from the stored scene file"
            )

    for choice in scene.get("choices") or []:
        node_id = choice.get("node_id")
        node = nodes.get(node_id)
        if node is None:
            failures.append(f"{scene_id}: choice {node_id} is not in the stored scene nodes")
            continue
        if choice.get("prompt") != node.get("prompt"):
            failures.append(
                f"{scene_id}: choice {node_id} prompt differs from the stored scene file"
            )
        stored_options = {
            option.get("choice_id"): option
            for option in node.get("options") or []
            if isinstance(option, dict)
        }
        for option in choice.get("options") or []:
            choice_count += 1
            choice_id = option.get("choice_id")
            stored = stored_options.get(choice_id)
            if stored is None:
                failures.append(
                    f"{scene_id}: choice text {choice_id} is not in the stored scene file"
                )
                continue
            if option.get("text") != stored.get("text"):
                failures.append(
                    f"{scene_id}: choice text {choice_id} differs from the stored scene file"
                )

    # nodes are the stored graph. A line or choice missing from those arrays is also a mismatch.
    line_ids = {line.get("node_id") for line in scene.get("lines") or []}
    choice_ids = {choice.get("node_id") for choice in scene.get("choices") or []}
    for node_id, node in nodes.items():
        is_choice = node.get("type") == "choice" or "options" in node
        if is_choice and node_id not in choice_ids:
            failures.append(f"{scene_id}: stored choice {node_id} is missing from choices")
        if not is_choice and node_id not in line_ids:
            failures.append(f"{scene_id}: stored dialogue line {node_id} is missing from lines")

    return line_count, choice_count


def source_nodes(raw: dict):
    scenes = raw.get("scenes")
    scene = scenes[0] if isinstance(scenes, list) and scenes and isinstance(scenes[0], dict) else raw
    if isinstance(scene.get("nodes"), list):
        return scene["nodes"]
    if isinstance(raw.get("nodes"), list):
        return raw["nodes"]
    return []


def source_line_text(node: dict):
    return node.get("text")


def source_prompt(node: dict):
    if "prompt" in node:
        return node.get("prompt")
    if "text" in node:
        return node.get("text")
    return None


def source_option_text(option: dict):
    if "text" in option:
        return option.get("text")
    if "label" in option:
        return option.get("label")
    return None


def check_against_source(scene_id: str, scene: dict, source_dir: Path, failures: list[str]) -> None:
    source_path = source_dir / f"{scene_id}.json"
    if not source_path.exists():
        failures.append(f"{scene_id}: source scene file is missing from {source_dir}")
        return
    raw = load_json(source_path)
    nodes = {
        node.get("node_id"): node
        for node in source_nodes(raw)
        if isinstance(node, dict) and node.get("node_id")
    }
    for line in scene.get("lines") or []:
        node = nodes.get(line.get("node_id"))
        if node is None or line.get("text") != source_line_text(node):
            failures.append(
                f"{scene_id}: dialogue line {line.get('node_id')} differs from the source scene"
            )
    for choice in scene.get("choices") or []:
        node = nodes.get(choice.get("node_id"))
        if node is None or choice.get("prompt") != source_prompt(node):
            failures.append(
                f"{scene_id}: choice {choice.get('node_id')} prompt differs from the source scene"
            )
            continue
        raw_options = node.get("options") if "options" in node else node.get("choices") or []
        source_options = {}
        for option in raw_options:
            if not isinstance(option, dict):
                continue
            choice_id = option.get("choice_id") if "choice_id" in option else option.get("option_id")
            source_options[choice_id] = source_option_text(option)
        for option in choice.get("options") or []:
            choice_id = option.get("choice_id")
            if choice_id not in source_options or option.get("text") != source_options[choice_id]:
                failures.append(
                    f"{scene_id}: choice text {choice_id} differs from the source scene"
                )


def main() -> int:
    parser = argparse.ArgumentParser(description="Check converted story catalogs and scene text.")
    parser.add_argument(
        "--source",
        type=Path,
        default=None,
        help="Optional directory of original scene JSON. When set, stored dialogue and choice text must match those files.",
    )
    args = parser.parse_args()

    failures: list[str] = []
    manifest = load_json(STORY / "manifest.json")
    locations = load_json(STORY / "locations.json")
    order = load_json(STORY / "order.json")
    effects = load_json(STORY / "effects.json")

    scene_files = sorted((STORY / "scenes").glob("*.json"))
    file_ids = [path.stem for path in scene_files]
    converted = list(dict.fromkeys(list(manifest.get("converted_scene_ids") or []) + file_ids))

    catalogs = catalog_ids(manifest, locations, order, effects)
    for scene_id in converted:
        scene_path = STORY / "scenes" / f"{scene_id}.json"
        if not scene_path.exists():
            failures.append(f"{scene_id}: stored scene file is missing")
        for name, ids in catalogs.items():
            if scene_id not in ids:
                failures.append(f"{scene_id}: missing from {name}")

    manifest_paths = set(manifest.get("scenes") or [])
    line_count = 0
    choice_count = 0
    for scene_id in converted:
        scene_path = STORY / "scenes" / f"{scene_id}.json"
        if not scene_path.exists():
            continue
        expected = f"data/story/scenes/{scene_id}.json"
        if manifest_paths and expected not in manifest_paths:
            failures.append(f"{scene_id}: missing from manifest.json scenes")
        scene = load_json(scene_path)
        if scene.get("scene_id") != scene_id:
            failures.append(f"{scene_id}: stored scene file scene_id is {scene.get('scene_id')}")
        lines, choices = check_scene_text(scene_id, scene, failures)
        line_count += lines
        choice_count += choices
        if args.source is not None:
            check_against_source(scene_id, scene, args.source, failures)

    if failures:
        print(f"FAIL {len(failures)}")
        for item in failures:
            print(item)
        return 1

    print(
        "PASS "
        f"scenes={len(converted)} "
        f"lines={line_count} "
        f"choices={choice_count} "
        f"source={'checked' if args.source is not None else 'not requested'}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
