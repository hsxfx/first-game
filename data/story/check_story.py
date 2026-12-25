#!/usr/bin/env python3
"""Check converted story catalogs and scene text.

Fails when a converted scene is missing from the manifest, locations.json,
order.json, or effects.json, or when a dialogue line or choice text differs
from the stored scene file. Also fails when the play graph has a gap that
gaps.json does not record, when a choice or goto destination names a scene
with no scene file and gaps.json does not record that destination, or when
runtime.json disagrees with the catalogs.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SCENE_ID_RE = re.compile(r"^(V\d+_S\d+|R\d+_S\d+)")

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


def scene_file_ids() -> set[str]:
    return {path.stem for path in (STORY / "scenes").glob("*.json")}


def play_groups(order: dict) -> tuple[dict[str, str], list[tuple[str, str, str]], list[str]]:
    group_of: dict[str, str] = {}
    ends: list[tuple[str, str, str]] = []
    ordered: list[str] = []
    for kind, blocks in (("volume", order.get("volumes") or {}), ("route", order.get("routes") or {})):
        for group_id, block in blocks.items():
            seq = list(block.get("scene_order") or [])
            ordered.extend(seq)
            for scene_id in seq:
                group_of[scene_id] = group_id
            if seq:
                ends.append((group_id, kind, seq[-1]))
    return group_of, ends, ordered


def next_pointers(locations: dict, order: dict, scene_ids: set[str]) -> list[tuple[str, str, str]]:
    pointers: list[tuple[str, str, str]] = []
    for row in locations.get("scenes") or []:
        if row.get("next_scene_id"):
            pointers.append(("locations.json", row.get("scene_id"), row["next_scene_id"]))
    for scene_id in sorted(scene_ids):
        scene = load_json(STORY / "scenes" / f"{scene_id}.json")
        if scene.get("next_scene_id"):
            pointers.append((f"scenes/{scene_id}.json", scene_id, scene["next_scene_id"]))
    for block in list((order.get("volumes") or {}).values()) + list((order.get("routes") or {}).values()):
        for link in block.get("links") or []:
            if link.get("to"):
                pointers.append(("order.json", link.get("from"), link["to"]))
            if link.get("script_next_scene_id"):
                pointers.append(("order.json", link.get("from"), link["script_next_scene_id"]))
        for row in block.get("scenes") or []:
            if row.get("script_next_scene_id"):
                pointers.append(("order.json", row.get("scene_id"), row["script_next_scene_id"]))
    return pointers


def computed_play_gaps(locations: dict, order: dict, runtime: dict, cast: dict) -> list[dict]:
    scene_ids = scene_file_ids()
    group_of, ends, ordered = play_groups(order)
    gaps: list[dict] = []

    def add(row: dict) -> None:
        if row not in gaps:
            gaps.append(row)

    pointers = next_pointers(locations, order, scene_ids)
    missing: dict[tuple[str, str], set[str]] = {}
    for source, scene_id, next_id in pointers:
        if next_id not in scene_ids:
            missing.setdefault((scene_id, next_id), set()).add(source)
    for (scene_id, next_id), sources in sorted(missing.items()):
        add({
            "kind": "next_pointer_missing_scene",
            "scene_id": scene_id,
            "next_scene_id": next_id,
            "sources": sorted(sources),
            "detail": "A next pointer names a scene id that has no scene file.",
        })

    for scene_id in sorted(scene_ids - set(ordered)):
        add({
            "kind": "scene_unreached_by_play_order",
            "scene_id": scene_id,
            "detail": "A scene file is not reached by order.json play order.",
        })

    for _source, scene_id, next_id in pointers:
        group = group_of.get(scene_id)
        if group and group_of.get(next_id) != group:
            add({
                "kind": "next_pointer_leaves_group",
                "scene_id": scene_id,
                "group": group,
                "next_scene_id": next_id,
                "continuation": next_id in scene_ids and group_of.get(next_id) == group,
                "detail": "A next pointer leaves the volume or route and that target has no continuation in the play order.",
            })

    location_rows = {row.get("scene_id"): row for row in locations.get("scenes") or []}
    for group_id, kind, last in ends:
        scene = load_json(STORY / "scenes" / f"{last}.json")
        loc_next = (location_rows.get(last) or {}).get("next_scene_id")
        if not scene.get("next_scene_id") and not loc_next:
            add({
                "kind": "group_end_without_continuation",
                "scene_id": last,
                "group": group_id,
                "group_kind": kind,
                "detail": "Play order ends this volume or route and no next pointer continues it.",
            })

    cast_ids = {row.get("speaker_id") for row in cast.get("speakers") or []}
    cast_labels = set()
    for row in cast.get("speakers") or []:
        cast_labels.update(row.get("speaker_labels") or [])
    for row in cast.get("speaker_labels_without_id") or []:
        if row.get("speaker_label"):
            cast_labels.add(row["speaker_label"])
    location_ids = set(locations.get("locations") or {})
    for scene in runtime.get("scenes") or []:
        location_id = scene.get("location_id")
        if location_id and location_id not in location_ids:
            add({
                "kind": "runtime_location_missing",
                "scene_id": scene.get("scene_id"),
                "location_id": location_id,
                "detail": "runtime.json references a location id that has no location row.",
            })
        for speaker in scene.get("speakers") or []:
            speaker_id = speaker.get("speaker_id")
            label = speaker.get("speaker_label")
            if speaker_id and speaker_id not in cast_ids:
                add({
                    "kind": "runtime_speaker_missing",
                    "scene_id": scene.get("scene_id"),
                    "speaker_id": speaker_id,
                    "detail": "runtime.json references a speaker id that has no cast row.",
                })
            elif not speaker_id and label and label not in cast_labels:
                add({
                    "kind": "runtime_speaker_missing",
                    "scene_id": scene.get("scene_id"),
                    "speaker_label": label,
                    "detail": "runtime.json references a speaker label that has no cast row.",
                })
    return gaps


def named_scene_id(destination) -> str | None:
    if not isinstance(destination, str) or not destination:
        return None
    match = SCENE_ID_RE.match(destination)
    return match.group(1) if match else None


def destination_rows() -> list[dict]:
    rows: list[dict] = []
    seen: set[tuple[str, str, str, str]] = set()
    for scene_id in sorted(scene_file_ids()):
        scene = load_json(STORY / "scenes" / f"{scene_id}.json")
        node_ids = {
            node.get("node_id")
            for node in scene.get("nodes") or []
            if isinstance(node, dict) and node.get("node_id")
        }

        def add(kind: str, owner: str, destination) -> None:
            key = (kind, scene_id, owner or "", destination if isinstance(destination, str) else "")
            if key in seen:
                return
            seen.add(key)
            rows.append({
                "kind": kind,
                "scene_id": scene_id,
                "owner": owner,
                "destination": destination,
            })

        for choice in scene.get("choices") or []:
            for option in choice.get("options") or []:
                if isinstance(option, dict):
                    add("choice", option.get("choice_id"), option.get("next_node_id"))
        for node in scene.get("nodes") or []:
            if not isinstance(node, dict) or node.get("type") == "choice":
                continue
            destination = node.get("next_node_id")
            if not isinstance(destination, str) or destination in node_ids or destination == "END":
                continue
            add("goto", node.get("node_id"), destination)
        for line in scene.get("lines") or []:
            destination = line.get("next_node_id") if isinstance(line, dict) else None
            if not isinstance(destination, str) or destination in node_ids or destination == "END":
                continue
            add("goto", line.get("node_id"), destination)
    return rows


def computed_missing_destinations() -> list[dict]:
    scene_ids = scene_file_ids()
    gaps: list[dict] = []
    for row in destination_rows():
        named = named_scene_id(row.get("destination"))
        if not named or named in scene_ids:
            continue
        gaps.append({
            "kind": "destination_missing_scene",
            "scene_id": row.get("scene_id"),
            "owner": row.get("owner"),
            "destination_kind": row.get("kind"),
            "destination": row.get("destination"),
            "named_scene_id": named,
            "detail": "A choice or goto destination names a scene that has no scene file.",
        })
    return gaps


def check_play_graph(manifest, locations, order, runtime, cast, gaps_doc, failures: list[str]) -> None:
    scene_ids = scene_file_ids()
    runtime_ids = [row.get("scene_id") for row in runtime.get("scenes") or []]
    if runtime_ids != list(manifest.get("converted_scene_ids") or []) and set(runtime_ids) != set(manifest.get("converted_scene_ids") or []):
        failures.append("runtime.json scene ids differ from manifest.json")
    location_rows = {row.get("scene_id"): row for row in locations.get("scenes") or []}
    for row in runtime.get("scenes") or []:
        scene_id = row.get("scene_id")
        scene_file = row.get("scene_file")
        expected = f"data/story/scenes/{scene_id}.json"
        if scene_file != expected or scene_id not in scene_ids:
            failures.append(f"{scene_id}: runtime.json scene_file does not point at the stored scene file")
        loc = location_rows.get(scene_id) or {}
        if row.get("location_id") != loc.get("location_id"):
            failures.append(f"{scene_id}: runtime.json location_id differs from locations.json")
        order_row = row.get("order") or {}
        if order_row.get("next_scene_id") and order_row.get("next_scene_id") not in scene_ids:
            failures.append(f"{scene_id}: runtime.json next pointer has no scene file")

    recorded = gaps_doc.get("gaps") or []
    for gap in computed_play_gaps(locations, order, runtime, cast):
        if gap not in recorded:
            failures.append(
                f"{gap.get('scene_id')}: play gap {gap.get('kind')} is missing from gaps.json"
            )
    for gap in computed_missing_destinations():
        if gap not in recorded:
            failures.append(
                f"{gap.get('scene_id')}: destination {gap.get('destination')} names a scene with no scene file and is missing from gaps.json"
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
    runtime = load_json(STORY / "runtime.json")
    cast = load_json(STORY / "cast.json")
    gaps_doc = load_json(STORY / "gaps.json")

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

    check_play_graph(manifest, locations, order, runtime, cast, gaps_doc, failures)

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
