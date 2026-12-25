#!/usr/bin/env python3
"""Check converted story catalogs and scene text.

Fails when a converted scene is missing from the manifest, locations.json,
order.json, or effects.json, or when a dialogue line or choice text differs
from the stored scene file. Also fails when the play graph has a gap that
gaps.json does not record, when a choice or goto destination names a scene
with no scene file and gaps.json does not record that destination, or when
runtime.json disagrees with the catalogs. Also fails when a flag read,
an unlisted flag write, or an effects.json row with no scene or node is
missing from flag_gaps.json. Also fails when play_stops.json does not match
gaps.json and flag_gaps.json. Also fails when a scene condition is missing
from conditions.json, or when a conditions.json row does not match the scene
file. Also fails when a scene link is missing from links.json, when a
links.json row does not match the scene file, or when a link target names a
scene with no scene file and that scene is not in gaps.json or play_stops.json.
Also fails when a scene action is missing from actions.json, or when an
actions.json row does not match the scene file. Also fails when
save_schema.json names a flag or item id that no converted scene or
effects.json row uses.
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


def canon_flag_id(flag_id):
    if isinstance(flag_id, str) and flag_id.startswith("flag:"):
        return flag_id[5:]
    return flag_id


def scene_flag_writes() -> list[dict]:
    writes: list[dict] = []
    seen: set[tuple[str, str, str, str]] = set()

    def add(scene_id, node_id, choice_id, flag_id, write_field) -> None:
        if not isinstance(flag_id, str) or not flag_id:
            return
        key = (scene_id, node_id or "", choice_id or "", canon_flag_id(flag_id))
        if key in seen:
            return
        seen.add(key)
        writes.append({
            "scene_id": scene_id,
            "node_id": node_id,
            "choice_id": choice_id,
            "flag_id": canon_flag_id(flag_id),
            "write_field": write_field,
        })

    for scene_id in sorted(scene_file_ids()):
        scene = load_json(STORY / "scenes" / f"{scene_id}.json")
        for node in scene.get("nodes") or []:
            if not isinstance(node, dict):
                continue
            for option in node.get("options") or []:
                if not isinstance(option, dict):
                    continue
                node_id = node.get("node_id")
                choice_id = option.get("choice_id")
                add(scene_id, node_id, choice_id, option.get("flag"), "option.flag")
                add(scene_id, node_id, choice_id, option.get("flag_id"), "option.flag_id")
                effects = option.get("effects")
                if isinstance(effects, list):
                    items = effects
                elif isinstance(effects, (dict, str)):
                    items = [effects]
                else:
                    items = []
                for item in items:
                    if isinstance(item, str):
                        if item.startswith(("clue:", "item:", "risk:")):
                            continue
                        add(scene_id, node_id, choice_id, item, "effects[]")
                    elif isinstance(item, dict):
                        add(scene_id, node_id, choice_id, item.get("flag_id"), "effects.flag_id")
                        if item.get("type") in ("flag", "set_flag"):
                            add(scene_id, node_id, choice_id, item.get("key"), "key")
                        add(scene_id, node_id, choice_id, item.get("flag"), "flag")
                        if isinstance(item.get("set_flags"), list):
                            for flag_id in item["set_flags"]:
                                add(scene_id, node_id, choice_id, flag_id, "set_flags[]")
                        elif isinstance(item.get("set_flags"), dict):
                            for flag_id in item["set_flags"]:
                                add(scene_id, node_id, choice_id, flag_id, "set_flags")
                        if isinstance(item.get("flags_set"), list):
                            for flag_id in item["flags_set"]:
                                add(scene_id, node_id, choice_id, flag_id, "flags_set[]")
                        if isinstance(item.get("flags"), dict):
                            for flag_id in item["flags"]:
                                add(scene_id, node_id, choice_id, flag_id, "flags")
                        if item.get("type") == "item":
                            continue
                        structural = {"set_flags", "flags_set", "flags", "flag", "flag_id", "key", "type", "value", "item_id", "action", "state"}
                        if not any(key in item for key in ("set_flags", "flags_set", "flags", "flag_id", "flag", "type", "key")):
                            for flag_id in item:
                                add(scene_id, node_id, choice_id, flag_id, "effects key")
                        elif "flag_id" in item and "type" not in item:
                            for flag_id in item:
                                if flag_id not in structural:
                                    add(scene_id, node_id, choice_id, flag_id, "effects key")
    return writes


def scene_flag_reads(written_ids: set[str]) -> list[dict]:
    reads: list[dict] = []
    skip = {"flag", "all", "location", "has_item", "has_clue", "fallback_visible"}
    for scene_id in sorted(scene_file_ids()):
        scene = load_json(STORY / "scenes" / f"{scene_id}.json")
        for node in scene.get("nodes") or []:
            if not isinstance(node, dict):
                continue
            for option in node.get("options") or []:
                if not isinstance(option, dict) or not isinstance(option.get("conditions"), dict):
                    continue
                conditions = option["conditions"]
                found: list[tuple[str, str]] = []
                if isinstance(conditions.get("flag"), str):
                    found.append((conditions["flag"], "conditions.flag"))
                for item in conditions.get("all") or []:
                    if isinstance(item, dict) and isinstance(item.get("flag"), str):
                        found.append((item["flag"], "conditions.all.flag"))
                for key, value in conditions.items():
                    if key in skip:
                        continue
                    if isinstance(value, str) and value.startswith(">="):
                        continue
                    if key in written_ids:
                        found.append((key, "conditions." + key))
                for flag_id, read_field in found:
                    reads.append({
                        "scene_id": scene_id,
                        "node_id": node.get("node_id"),
                        "choice_id": option.get("choice_id"),
                        "flag_id": flag_id,
                        "read_field": read_field,
                    })
    return reads


def computed_flag_gaps(effects: dict) -> list[dict]:
    writes = scene_flag_writes()
    written_ids = {row["flag_id"] for row in writes}
    listed = set()
    for scene in effects.get("scenes") or []:
        for row in scene.get("effects") or []:
            if row.get("flag_id"):
                listed.add((
                    row.get("scene_id"),
                    row.get("node_id"),
                    row.get("choice_id"),
                    canon_flag_id(row.get("flag_id")),
                ))

    gaps: list[dict] = []
    for row in scene_flag_reads(written_ids):
        if row["flag_id"] not in written_ids:
            gaps.append({
                "kind": "flag_read_unwritten",
                "scene_id": row["scene_id"],
                "node_id": row["node_id"],
                "choice_id": row["choice_id"],
                "flag_id": row["flag_id"],
                "read_field": row["read_field"],
                "detail": "A scene reads a flag that no converted scene writes.",
            })
    for row in writes:
        key = (row["scene_id"], row["node_id"], row["choice_id"], row["flag_id"])
        if key not in listed:
            gaps.append({
                "kind": "flag_write_unlisted",
                "scene_id": row["scene_id"],
                "node_id": row["node_id"],
                "choice_id": row["choice_id"],
                "flag_id": row["flag_id"],
                "write_field": row["write_field"],
                "detail": "A scene file writes a flag that effects.json does not list.",
            })

    scene_ids = scene_file_ids()
    nodes_by_scene: dict[str, set[str]] = {}
    for scene in effects.get("scenes") or []:
        scene_id = scene.get("scene_id")
        for row in scene.get("effects") or []:
            node_id = row.get("node_id")
            if scene_id not in scene_ids:
                gaps.append({
                    "kind": "effect_row_missing_target",
                    "scene_id": scene_id,
                    "node_id": node_id,
                    "choice_id": row.get("choice_id"),
                    "reason": "scene",
                    "detail": "An effects.json row names a scene that has no scene file.",
                })
                continue
            if scene_id not in nodes_by_scene:
                stored = load_json(STORY / "scenes" / f"{scene_id}.json")
                nodes_by_scene[scene_id] = {
                    node.get("node_id")
                    for node in stored.get("nodes") or []
                    if isinstance(node, dict) and node.get("node_id")
                }
            if node_id not in nodes_by_scene[scene_id]:
                gaps.append({
                    "kind": "effect_row_missing_target",
                    "scene_id": scene_id,
                    "node_id": node_id,
                    "choice_id": row.get("choice_id"),
                    "reason": "node",
                    "detail": "An effects.json row names a node that does not exist in the scene file.",
                })
    return gaps


def recorded_gap_rows(doc: dict, kind: str) -> list[dict]:
    return [row for row in doc.get("gaps") or [] if row.get("kind") == kind]


def expected_play_stops(gaps_doc: dict, flag_gaps_doc: dict) -> dict:
    """Play stops taken from gaps.json and flag_gaps.json. No new ids or reasons."""
    missing: dict[str, dict] = {}

    def missing_row(scene_id: str) -> dict:
        row = missing.get(scene_id)
        if row is None:
            row = {
                "kind": "missing_scene",
                "scene_id": scene_id,
                "pointed_by": [],
                "gap_reasons": [],
            }
            missing[scene_id] = row
        return row

    def add_reason(row: dict, kind: str, detail: str | None) -> None:
        reason = {"kind": kind, "detail": detail}
        if detail and reason not in row["gap_reasons"]:
            row["gap_reasons"].append(reason)

    for gap in recorded_gap_rows(gaps_doc, "next_pointer_missing_scene"):
        scene_id = gap.get("next_scene_id")
        if not scene_id:
            continue
        row = missing_row(scene_id)
        pointer = {
            "scene_id": gap.get("scene_id"),
            "pointer_kind": "next_pointer",
            "sources": list(gap.get("sources") or []),
        }
        if pointer not in row["pointed_by"]:
            row["pointed_by"].append(pointer)
        add_reason(row, gap.get("kind"), gap.get("detail"))

    for gap in recorded_gap_rows(gaps_doc, "destination_missing_scene"):
        scene_id = gap.get("named_scene_id")
        if not scene_id:
            continue
        row = missing_row(scene_id)
        pointer = {
            "scene_id": gap.get("scene_id"),
            "pointer_kind": gap.get("destination_kind"),
            "owner": gap.get("owner"),
            "destination": gap.get("destination"),
        }
        if pointer not in row["pointed_by"]:
            row["pointed_by"].append(pointer)
        add_reason(row, gap.get("kind"), gap.get("detail"))

    for gap in recorded_gap_rows(gaps_doc, "gap_source_recheck"):
        scene_id = gap.get("next_scene_id")
        if scene_id in missing:
            add_reason(missing[scene_id], gap.get("kind"), gap.get("detail"))

    for gap in recorded_gap_rows(gaps_doc, "destination_source_recheck"):
        scene_id = gap.get("scene_id")
        if scene_id in missing:
            add_reason(missing[scene_id], gap.get("kind"), gap.get("detail"))

    flag_stops = []
    for gap in recorded_gap_rows(flag_gaps_doc, "flag_read_unwritten"):
        flag_stops.append({
            "kind": "unwritten_flag_read",
            "flag_id": gap.get("flag_id"),
            "scene_id": gap.get("scene_id"),
            "node_id": gap.get("node_id"),
            "choice_id": gap.get("choice_id"),
            "read_field": gap.get("read_field"),
            "gap_reason": gap.get("detail"),
        })

    end_stops = []
    rechecks = {
        (row.get("scene_id"), row.get("group")): row
        for row in recorded_gap_rows(gaps_doc, "group_end_source_recheck")
    }
    for gap in recorded_gap_rows(gaps_doc, "group_end_without_continuation"):
        reasons = [{"kind": gap.get("kind"), "detail": gap.get("detail")}]
        recheck = rechecks.get((gap.get("scene_id"), gap.get("group")))
        if recheck and recheck.get("detail"):
            reasons.append({"kind": recheck.get("kind"), "detail": recheck.get("detail")})
        end_stops.append({
            "kind": "group_end",
            "scene_id": gap.get("scene_id"),
            "group": gap.get("group"),
            "group_kind": gap.get("group_kind"),
            "gap_reasons": reasons,
        })

    missing_stops = [missing[scene_id] for scene_id in sorted(missing)]
    return {
        "schema": "fog-scarlet-runtime-1",
        "project_code": "FOG_SCARLET_V22",
        "for": "playable client",
        "matched_with": ["data/story/gaps.json", "data/story/flag_gaps.json"],
        "counts": {
            "missing_scene": len(missing_stops),
            "unwritten_flag_read": len(flag_stops),
            "group_end": len(end_stops),
        },
        "stops": missing_stops + flag_stops + end_stops,
    }


def condition_is_if(value) -> bool:
    """An if-condition is a stored conditions value that is not empty."""
    return value not in (None, [], {}, "")


def scene_conditions() -> list[dict]:
    rows: list[dict] = []
    seen: set[tuple] = set()

    def add(scene_id, node_id, choice_id, owner, conditions) -> None:
        if not condition_is_if(conditions):
            return
        key = (scene_id, node_id, choice_id, owner)
        if key in seen:
            return
        seen.add(key)
        rows.append({
            "scene_id": scene_id,
            "node_id": node_id,
            "choice_id": choice_id,
            "owner": owner,
            "conditions": conditions,
        })

    for scene_id in sorted(scene_file_ids()):
        scene = load_json(STORY / "scenes" / f"{scene_id}.json")
        for node in scene.get("nodes") or []:
            if not isinstance(node, dict):
                continue
            node_id = node.get("node_id")
            if "conditions" in node:
                add(scene_id, node_id, None, "node", node.get("conditions"))
            for option in node.get("options") or []:
                if isinstance(option, dict) and "conditions" in option:
                    add(scene_id, node_id, option.get("choice_id"), "choice", option.get("conditions"))
        for choice in scene.get("choices") or []:
            if not isinstance(choice, dict):
                continue
            node_id = choice.get("node_id")
            if "conditions" in choice:
                add(scene_id, node_id, None, "node", choice.get("conditions"))
            for option in choice.get("options") or []:
                if isinstance(option, dict) and "conditions" in option:
                    add(scene_id, node_id, option.get("choice_id"), "choice", option.get("conditions"))
    return rows


def scene_links() -> list[dict]:
    rows: list[dict] = []
    for scene_id in sorted(scene_file_ids()):
        scene = load_json(STORY / "scenes" / f"{scene_id}.json")
        for node in scene.get("nodes") or []:
            if not isinstance(node, dict) or not node.get("node_id"):
                continue
            node_id = node.get("node_id")
            rows.append({
                "scene_id": scene_id,
                "node_id": node_id,
                "choice_id": None,
                "link_kind": "node",
                "next_node_id": node.get("next_node_id") if "next_node_id" in node else None,
                "next_node_present": "next_node_id" in node,
            })
            for option in node.get("options") or []:
                if not isinstance(option, dict):
                    continue
                rows.append({
                    "scene_id": scene_id,
                    "node_id": node_id,
                    "choice_id": option.get("choice_id"),
                    "link_kind": "choice",
                    "next_node_id": option.get("next_node_id") if "next_node_id" in option else None,
                    "next_node_present": "next_node_id" in option,
                })
        if scene.get("next_scene_id"):
            rows.append({
                "scene_id": scene_id,
                "node_id": None,
                "choice_id": None,
                "link_kind": "scene",
                "next_scene_id": scene.get("next_scene_id"),
            })
    return rows


def link_key(row: dict) -> tuple:
    return (
        row.get("scene_id"),
        row.get("node_id"),
        row.get("choice_id"),
        row.get("link_kind"),
    )


def documented_scene_ids(gaps_doc: dict, play_stops: dict) -> set[str]:
    found: set[str] = set()

    def walk(value) -> None:
        if isinstance(value, str):
            named = named_scene_id(value)
            if named:
                found.add(named)
        elif isinstance(value, dict):
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)

    walk(gaps_doc)
    walk(play_stops)
    return found


def check_links(gaps_doc: dict, failures: list[str]) -> None:
    path = STORY / "links.json"
    if not path.exists():
        failures.append("links.json is missing")
        return
    recorded = load_json(path).get("links") or []
    expected = scene_links()
    recorded_map = {}
    for row in recorded:
        if not isinstance(row, dict):
            failures.append("links.json has a row that is not an object")
            continue
        recorded_map[link_key(row)] = row
    expected_map = {link_key(row): row for row in expected}
    for key, row in expected_map.items():
        stored = recorded_map.get(key)
        if stored is None:
            failures.append(
                f"{row.get('scene_id')}: link {row.get('node_id')} {row.get('choice_id')} is missing from links.json"
            )
        elif stored != row:
            failures.append(
                f"{row.get('scene_id')}: links.json row {row.get('node_id')} {row.get('choice_id')} does not match the scene file"
            )
    for key, row in recorded_map.items():
        if key not in expected_map:
            failures.append(
                f"{row.get('scene_id')}: links.json row {row.get('node_id')} {row.get('choice_id')} does not match the scene file"
            )

    play_path = STORY / "play_stops.json"
    play_stops = load_json(play_path) if play_path.exists() else {}
    documented = documented_scene_ids(gaps_doc, play_stops)
    scene_ids = scene_file_ids()
    for row in expected:
        target = row.get("next_scene_id") if row.get("link_kind") == "scene" else row.get("next_node_id")
        named = named_scene_id(target) if isinstance(target, str) else None
        if row.get("link_kind") == "scene" and isinstance(target, str):
            named = target
        if named and named not in scene_ids and named not in documented:
            failures.append(
                f"{row.get('scene_id')}: link target {target} names a scene with no scene file and is missing from gaps.json and play_stops.json"
            )


def is_action_key(key) -> bool:
    return isinstance(key, str) and (key in ("action", "state") or key.endswith("_action"))


def collect_action_fields(value, found: list[tuple]) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if is_action_key(key):
                found.append((key, item))
            elif key not in ("text", "source_text", "prompt", "label"):
                collect_action_fields(item, found)
    elif isinstance(value, list):
        for item in value:
            collect_action_fields(item, found)


def scene_actions() -> list[dict]:
    rows: list[dict] = []
    seen: set[tuple] = set()

    def add(scene_id, node_id, choice_id, key, value) -> None:
        marker = (scene_id, node_id, choice_id, key, json.dumps(value, ensure_ascii=False, sort_keys=True))
        if marker in seen:
            return
        seen.add(marker)
        rows.append({
            "scene_id": scene_id,
            "node_id": node_id,
            "choice_id": choice_id,
            "action_key": key,
            "action_value": value,
        })

    for scene_id in sorted(scene_file_ids()):
        scene = load_json(STORY / "scenes" / f"{scene_id}.json")
        owners = []
        for node in scene.get("nodes") or []:
            if isinstance(node, dict):
                owners.append(node)
        for choice in scene.get("choices") or []:
            if isinstance(choice, dict):
                owners.append(choice)
        for owner in owners:
            node_id = owner.get("node_id")
            node_fields: list[tuple] = []
            node_body = {key: value for key, value in owner.items() if key != "options"}
            collect_action_fields(node_body, node_fields)
            for key, value in node_fields:
                add(scene_id, node_id, None, key, value)
            for option in owner.get("options") or []:
                if not isinstance(option, dict):
                    continue
                option_fields: list[tuple] = []
                collect_action_fields(option, option_fields)
                for key, value in option_fields:
                    add(scene_id, node_id, option.get("choice_id"), key, value)
    return rows


def action_key(row: dict) -> tuple:
    return (
        row.get("scene_id"),
        row.get("node_id"),
        row.get("choice_id"),
        row.get("action_key"),
        json.dumps(row.get("action_value"), ensure_ascii=False, sort_keys=True),
    )


def used_flag_ids(effects: dict) -> set[str]:
    ids: set[str] = set()
    writes = scene_flag_writes()
    for row in writes:
        if isinstance(row.get("flag_id"), str) and row["flag_id"]:
            ids.add(row["flag_id"])
            ids.add(canon_flag_id(row["flag_id"]))
    written = {row["flag_id"] for row in writes}
    for row in scene_flag_reads(written):
        if isinstance(row.get("flag_id"), str) and row["flag_id"]:
            ids.add(row["flag_id"])
            ids.add(canon_flag_id(row["flag_id"]))
    for scene in effects.get("scenes") or []:
        for row in scene.get("effects") or []:
            flag_id = row.get("flag_id")
            if isinstance(flag_id, str) and flag_id:
                ids.add(flag_id)
                ids.add(canon_flag_id(flag_id))
    return ids


def used_item_ids(effects: dict) -> set[str]:
    ids: set[str] = set()

    def walk(value) -> None:
        if isinstance(value, dict):
            for key in ("item_id", "has_item"):
                item_id = value.get(key)
                if isinstance(item_id, str) and item_id:
                    ids.add(item_id)
            for key, item in value.items():
                if isinstance(key, str) and key.startswith("item:"):
                    ids.add(key)
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
        elif isinstance(value, str) and value.startswith("item:"):
            ids.add(value)

    for scene_id in scene_file_ids():
        walk(load_json(STORY / "scenes" / f"{scene_id}.json"))
    walk(effects)
    return ids


def named_schema_ids(value, key_name: str) -> list[str]:
    found: list[str] = []

    def walk(node) -> None:
        if isinstance(node, dict):
            for key, item in node.items():
                if key == key_name:
                    if isinstance(item, str) and item:
                        found.append(item)
                    elif isinstance(item, list):
                        for entry in item:
                            if isinstance(entry, str) and entry:
                                found.append(entry)
                walk(item)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(value)
    return found


def check_save_schema(effects: dict, failures: list[str]) -> None:
    path = STORY / "save_schema.json"
    if not path.exists():
        failures.append("save_schema.json is missing")
        return
    schema = load_json(path)
    used_flags = used_flag_ids(effects)
    used_items = used_item_ids(effects)
    for flag_id in named_schema_ids(schema, "flag_id"):
        if flag_id not in used_flags and canon_flag_id(flag_id) not in used_flags:
            failures.append(
                f"save_schema.json names flag id {flag_id} that no converted scene or effects row uses"
            )
    for item_id in named_schema_ids(schema, "item_id"):
        if item_id not in used_items:
            failures.append(
                f"save_schema.json names item id {item_id} that no converted scene or effects row uses"
            )


def check_actions(failures: list[str]) -> None:
    path = STORY / "actions.json"
    if not path.exists():
        failures.append("actions.json is missing")
        return
    recorded = load_json(path).get("actions") or []
    expected = scene_actions()
    recorded_map = {}
    for row in recorded:
        if not isinstance(row, dict):
            failures.append("actions.json has a row that is not an object")
            continue
        recorded_map[action_key(row)] = row
    expected_map = {action_key(row): row for row in expected}
    for key, row in expected_map.items():
        stored = recorded_map.get(key)
        if stored is None:
            failures.append(
                f"{row.get('scene_id')}: action {row.get('node_id')} {row.get('choice_id')} {row.get('action_key')} is missing from actions.json"
            )
        elif stored != row:
            failures.append(
                f"{row.get('scene_id')}: actions.json row {row.get('node_id')} {row.get('choice_id')} does not match the scene file"
            )
    for key, row in recorded_map.items():
        if key not in expected_map:
            failures.append(
                f"{row.get('scene_id')}: actions.json row {row.get('node_id')} {row.get('choice_id')} does not match the scene file"
            )


def check_conditions(failures: list[str]) -> None:
    path = STORY / "conditions.json"
    if not path.exists():
        failures.append("conditions.json is missing")
        return
    recorded = load_json(path).get("conditions") or []
    expected = scene_conditions()
    recorded_keys = {
        (row.get("scene_id"), row.get("node_id"), row.get("choice_id"), row.get("owner")): row
        for row in recorded
        if isinstance(row, dict)
    }
    for row in expected:
        key = (row["scene_id"], row["node_id"], row["choice_id"], row["owner"])
        stored = recorded_keys.get(key)
        if stored is None:
            failures.append(
                f"{row['scene_id']}: condition {row['node_id']} {row['choice_id']} is missing from conditions.json"
            )
        elif stored.get("conditions") != row["conditions"]:
            failures.append(
                f"{row['scene_id']}: conditions.json row {row['node_id']} {row['choice_id']} does not match the scene file"
            )
    expected_keys = {
        (row["scene_id"], row["node_id"], row["choice_id"], row["owner"])
        for row in expected
    }
    for row in recorded:
        if not isinstance(row, dict):
            failures.append("conditions.json has a row that is not an object")
            continue
        key = (row.get("scene_id"), row.get("node_id"), row.get("choice_id"), row.get("owner"))
        if key not in expected_keys:
            failures.append(
                f"{row.get('scene_id')}: conditions.json row {row.get('node_id')} {row.get('choice_id')} does not match the scene file"
            )


def check_play_stops(gaps_doc: dict, failures: list[str]) -> None:
    path = STORY / "play_stops.json"
    if not path.exists():
        failures.append("play_stops.json is missing")
        return
    flag_path = STORY / "flag_gaps.json"
    if not flag_path.exists():
        failures.append("flag_gaps.json is missing")
        return
    recorded = load_json(path)
    expected = expected_play_stops(gaps_doc, load_json(flag_path))
    if recorded.get("counts") != expected["counts"]:
        failures.append("play_stops.json counts do not match gaps.json and flag_gaps.json")
    if recorded.get("stops") != expected["stops"]:
        failures.append("play_stops.json stops do not match gaps.json and flag_gaps.json")


def check_flag_gaps(effects: dict, failures: list[str]) -> None:
    path = STORY / "flag_gaps.json"
    if not path.exists():
        failures.append("flag_gaps.json is missing")
        return
    recorded = load_json(path).get("gaps") or []
    for gap in computed_flag_gaps(effects):
        if gap not in recorded:
            failures.append(
                f"{gap.get('scene_id')}: flag gap {gap.get('kind')} is missing from flag_gaps.json"
            )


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
    check_flag_gaps(effects, failures)
    check_play_stops(gaps_doc, failures)
    check_conditions(failures)
    check_links(gaps_doc, failures)
    check_actions(failures)
    check_save_schema(effects, failures)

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
