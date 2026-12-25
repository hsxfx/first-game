#!/usr/bin/env python3
"""Walk converted story links and write reachability counts.

Starts at the first scene of each volume and route in order.json, follows
links.json inside a scene, continues through order.json and locations.json
next pointers and through a scene_file link when the scene ends, applies
flag writes from effects.json, honors conditions.json when a flag is set,
and stops at play_stops.json. Does not print dialogue.
"""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict, deque
from pathlib import Path

STORY = Path(__file__).resolve().parent
REPORT = STORY / "walk_report.json"
SCENE_RE = re.compile(r"^(V\d+_S\d+|R\d+_S\d+)")


def load_json(path: Path):
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def canon_flag_id(flag_id: str) -> str:
    if flag_id.startswith("flag:"):
        flag_id = flag_id[5:]
    if "=" in flag_id:
        flag_id = flag_id.split("=", 1)[0]
    return flag_id


def scene_of_node(node_id: str | None) -> str | None:
    if not isinstance(node_id, str):
        return None
    match = SCENE_RE.match(node_id)
    return match.group(1) if match else None


def flag_is_set(flags: dict, flag_id: str) -> bool:
    key = canon_flag_id(flag_id)
    if key not in flags:
        return False
    value = flags[key]
    return value not in (False, None, 0, "")


def apply_flag(flags: dict, flag_id: str, value) -> None:
    raw = flag_id
    if isinstance(raw, str) and raw.startswith("flag:") and "=" in raw:
        name, stored = raw[5:].split("=", 1)
        flags[name] = stored
        return
    key = canon_flag_id(flag_id)
    flags[key] = True if value is None else value


def apply_effects(rows: list[dict], flags: dict, items: set[str], clues: set[str]) -> None:
    for row in rows:
        flag_id = row.get("flag_id")
        if isinstance(flag_id, str) and flag_id:
            apply_flag(flags, flag_id, row.get("value"))
        stored = row.get("stored")
        if isinstance(stored, dict):
            item_id = stored.get("item_id")
            if isinstance(item_id, str) and item_id:
                items.add(item_id)
            nested = stored.get("effects")
            if isinstance(nested, dict) and isinstance(nested.get("item_id"), str):
                items.add(nested["item_id"])
        elif isinstance(stored, str):
            if stored.startswith("item:"):
                items.add(stored[5:])
                items.add(stored)
            elif stored.startswith("clue:"):
                clues.add(stored[5:])
                clues.add(stored)


def item_held(items: set[str], item_id: str) -> bool:
    return item_id in items or f"item:{item_id}" in items or item_id.removeprefix("item:") in items


def clue_held(clues: set[str], clue_id: str) -> bool:
    return clue_id in clues or f"clue:{clue_id}" in clues


def flag_clause_ok(flags: dict, flag_id: str, expected) -> bool:
    if not flag_is_set(flags, flag_id):
        return False
    if expected is None:
        return True
    return flags.get(canon_flag_id(flag_id)) == expected


def condition_allows(condition, flags: dict, items: set[str], clues: set[str], written_flags: set[str]) -> bool:
    """Honor a stored condition. Flag checks apply when the walk can read that flag."""
    if not isinstance(condition, dict) or not condition:
        return True

    fallback = condition.get("fallback_visible") is True
    flag_failed = False

    if isinstance(condition.get("flag"), str):
        if not flag_is_set(flags, condition["flag"]):
            flag_failed = True

    clauses = condition.get("all")
    if isinstance(clauses, list):
        for clause in clauses:
            if not isinstance(clause, dict) or not isinstance(clause.get("flag"), str):
                continue
            expected = clause["equals"] if "equals" in clause else True
            if not flag_clause_ok(flags, clause["flag"], expected):
                flag_failed = True

    if flag_failed and not fallback:
        return False

    if isinstance(condition.get("has_item"), str) and not item_held(items, condition["has_item"]):
        return False
    if isinstance(condition.get("has_clue"), str) and not clue_held(clues, condition["has_clue"]):
        return False

    skip = {"flag", "all", "location", "has_item", "has_clue", "fallback_visible"}
    for key, value in condition.items():
        if key in skip:
            continue
        if isinstance(value, str) and value.startswith(">="):
            continue
        if key in written_flags or key in flags:
            if not flag_clause_ok(flags, key, value):
                return False
    return True


def entry_node_id(scene_id: str) -> str:
    path = STORY / "scenes" / f"{scene_id}.json"
    scene = load_json(path)
    entry = scene.get("entry_node_id")
    if isinstance(entry, str) and entry:
        return entry
    nodes = scene.get("nodes") or []
    if nodes and isinstance(nodes[0], dict) and isinstance(nodes[0].get("node_id"), str):
        return nodes[0]["node_id"]
    raise SystemExit(f"FAIL {scene_id} has no entry node")


def group_rows(order: dict) -> list[tuple[str, str, dict]]:
    rows = []
    for kind, bucket in (("volume", order.get("volumes") or {}), ("route", order.get("routes") or {})):
        for group_id, group in bucket.items():
            rows.append((group_id, kind, group))
    return rows


def walk_group(
    group_id: str,
    kind: str,
    group: dict,
    links_by_scene: dict,
    scene_next: dict,
    location_next: dict,
    order_next: dict,
    scene_file_next: dict,
    choices_by_node: dict,
    conditions: dict,
    effects_by_choice: dict,
    stops: list[dict],
    written_flags: set[str],
    relevant_flags: set[str],
    relevant_items: set[str],
    relevant_clues: set[str],
    converted: set[str],
) -> dict:
    scene_order = list(group.get("scene_order") or [])
    if not scene_order:
        raise SystemExit(f"FAIL {group_id} has no scene_order")
    start = scene_order[0]
    if start not in converted:
        raise SystemExit(f"FAIL {group_id} start scene {start} has no scene file")

    missing_stops = {
        row["scene_id"]: row
        for row in stops
        if row.get("kind") == "missing_scene" and isinstance(row.get("scene_id"), str)
    }
    flag_stops = [row for row in stops if row.get("kind") == "unwritten_flag_read"]
    group_ends = {
        row["scene_id"]: row
        for row in stops
        if row.get("kind") == "group_end" and row.get("group") == group_id
    }

    reached: set[str] = set()
    hit_stops: list[dict] = []
    hit_keys: set[tuple] = set()

    def record_stop(row: dict) -> None:
        key = (
            row.get("kind"),
            row.get("scene_id"),
            row.get("flag_id"),
            row.get("choice_id"),
        )
        if key in hit_keys:
            return
        hit_keys.add(key)
        hit_stops.append(
            {
                "kind": row.get("kind"),
                "scene_id": row.get("scene_id"),
                "flag_id": row.get("flag_id"),
                "choice_id": row.get("choice_id"),
            }
        )

    start_node = entry_node_id(start)
    queue = deque([(start, start_node, {}, set(), set())])
    seen = set()

    while queue:
        scene_id, node_id, flags, items, clues = queue.popleft()
        state_key = (
            scene_id,
            node_id,
            tuple(sorted((key, flags[key]) for key in relevant_flags if key in flags)),
            tuple(sorted(item for item in items if item in relevant_items or item.removeprefix("item:") in relevant_items)),
            tuple(sorted(clue for clue in clues if clue in relevant_clues or clue.removeprefix("clue:") in relevant_clues)),
        )
        if state_key in seen:
            continue
        seen.add(state_key)
        reached.add(scene_id)

        for stop in flag_stops:
            if stop.get("scene_id") == scene_id and stop.get("node_id") == node_id:
                record_stop(stop)

        node_links = links_by_scene.get(scene_id, {}).get(node_id) or {}
        choice_rows = choices_by_node.get((scene_id, node_id)) or []

        def end_scene(end_flags: dict, end_items: set[str], end_clues: set[str]) -> None:
            continuations = []
            for source in (
                scene_next.get(scene_id),
                location_next.get(scene_id),
                order_next.get(scene_id),
                scene_file_next.get(scene_id),
            ):
                if isinstance(source, str) and source not in continuations:
                    continuations.append(source)
            if not continuations:
                if scene_id in group_ends:
                    record_stop(group_ends[scene_id])
                return
            for nxt_scene in continuations:
                if nxt_scene in missing_stops or nxt_scene not in converted:
                    if nxt_scene in missing_stops:
                        record_stop(missing_stops[nxt_scene])
                    continue
                queue.append((nxt_scene, entry_node_id(nxt_scene), end_flags, end_items, end_clues))

        def follow_node(nxt: str, next_flags: dict, next_items: set[str], next_clues: set[str]) -> bool:
            dest_scene = scene_of_node(nxt)
            if dest_scene and dest_scene != scene_id:
                if dest_scene in missing_stops or dest_scene not in converted:
                    if dest_scene in missing_stops:
                        record_stop(missing_stops[dest_scene])
                else:
                    queue.append((dest_scene, nxt, next_flags, next_items, next_clues))
                return False
            queue.append((scene_id, nxt, next_flags, next_items, next_clues))
            return True

        if choice_rows:
            stayed = False
            allowed = False
            for choice in choice_rows:
                choice_id = choice.get("choice_id")
                condition = conditions.get((scene_id, node_id, choice_id))
                if not condition_allows(condition, flags, items, clues, written_flags):
                    continue
                allowed = True
                next_flags = dict(flags)
                next_items = set(items)
                next_clues = set(clues)
                apply_effects(
                    effects_by_choice.get((scene_id, node_id, choice_id)) or [],
                    next_flags,
                    next_items,
                    next_clues,
                )
                nxt = choice.get("next_node_id")
                if isinstance(nxt, str) and follow_node(nxt, next_flags, next_items, next_clues):
                    stayed = True
                else:
                    end_scene(next_flags, next_items, next_clues)
            if not allowed:
                end_scene(flags, items, clues)
            elif not stayed:
                pass
        else:
            nxt = node_links.get("next_node_id")
            if isinstance(nxt, str) and follow_node(nxt, flags, items, clues):
                pass
            else:
                if isinstance(nxt, str):
                    dest_scene = scene_of_node(nxt)
                    if dest_scene in missing_stops:
                        record_stop(missing_stops[dest_scene])
                end_scene(flags, items, clues)

    ordered = set(scene_order)
    reached_in_group = [scene_id for scene_id in scene_order if scene_id in reached]
    unreached = [scene_id for scene_id in scene_order if scene_id not in reached]
    extra = sorted(scene_id for scene_id in reached if scene_id not in ordered)
    return {
        "group": group_id,
        "kind": kind,
        "start_scene_id": start,
        "scenes_reached": len(reached_in_group),
        "scenes_unreached": len(unreached),
        "stops_hit": len(hit_stops),
        "reached_scene_ids": reached_in_group,
        "unreached_scene_ids": unreached,
        "stops": hit_stops,
        "reached_outside_group": extra,
    }


def main() -> int:
    order = load_json(STORY / "order.json")
    locations = load_json(STORY / "locations.json")
    links_doc = load_json(STORY / "links.json")
    effects_doc = load_json(STORY / "effects.json")
    conditions_doc = load_json(STORY / "conditions.json")
    play_stops = load_json(STORY / "play_stops.json")
    runtime = load_json(STORY / "runtime.json")

    location_next = {}
    for row in locations.get("scenes") or []:
        if isinstance(row.get("next_scene_id"), str):
            location_next[row["scene_id"]] = row["next_scene_id"]

    order_next = {}
    scene_file_next = {}
    for bucket in (order.get("volumes") or {}, order.get("routes") or {}):
        for group in bucket.values():
            for link in group.get("links") or []:
                src = link.get("from")
                dest = link.get("to")
                if isinstance(src, str) and isinstance(dest, str):
                    order_next[src] = dest
                    if link.get("basis") == "scene_file":
                        scene_file_next[src] = dest

    converted = {row["scene_id"] for row in runtime.get("scenes") or []}
    stops = list(play_stops.get("stops") or [])

    links_by_scene: dict[str, dict[str, dict]] = defaultdict(dict)
    choices_by_node: dict[tuple[str, str], list[dict]] = defaultdict(list)
    scene_next: dict[str, str] = {}
    for row in links_doc.get("links") or []:
        scene_id = row.get("scene_id")
        if row.get("link_kind") == "node":
            links_by_scene[scene_id][row.get("node_id")] = row
        elif row.get("link_kind") == "choice":
            choices_by_node[(scene_id, row.get("node_id"))].append(row)
        elif row.get("link_kind") == "scene" and isinstance(row.get("next_scene_id"), str):
            scene_next[scene_id] = row["next_scene_id"]

    conditions = {}
    for row in conditions_doc.get("conditions") or []:
        conditions[(row.get("scene_id"), row.get("node_id"), row.get("choice_id"))] = row.get("conditions")

    effects_by_choice: dict[tuple, list[dict]] = defaultdict(list)
    written_flags: set[str] = set()
    for scene in effects_doc.get("scenes") or []:
        for row in scene.get("effects") or []:
            effects_by_choice[(row.get("scene_id"), row.get("node_id"), row.get("choice_id"))].append(row)
            flag_id = row.get("flag_id")
            if isinstance(flag_id, str) and flag_id:
                written_flags.add(canon_flag_id(flag_id))

    relevant_flags: set[str] = set()
    relevant_items: set[str] = set()
    relevant_clues: set[str] = set()
    skip = {"flag", "all", "location", "has_item", "has_clue", "fallback_visible"}
    for condition in conditions.values():
        if not isinstance(condition, dict):
            continue
        if isinstance(condition.get("flag"), str):
            relevant_flags.add(canon_flag_id(condition["flag"]))
        for clause in condition.get("all") or []:
            if isinstance(clause, dict) and isinstance(clause.get("flag"), str):
                relevant_flags.add(canon_flag_id(clause["flag"]))
        if isinstance(condition.get("has_item"), str):
            relevant_items.add(condition["has_item"])
            relevant_items.add(condition["has_item"].removeprefix("item:"))
        if isinstance(condition.get("has_clue"), str):
            relevant_clues.add(condition["has_clue"])
            relevant_clues.add(condition["has_clue"].removeprefix("clue:"))
        for key, value in condition.items():
            if key in skip:
                continue
            if isinstance(value, str) and value.startswith(">="):
                continue
            if key in written_flags:
                relevant_flags.add(canon_flag_id(key))

    groups = []
    for group_id, kind, group in group_rows(order):
        groups.append(
            walk_group(
                group_id,
                kind,
                group,
                links_by_scene,
                scene_next,
                location_next,
                order_next,
                scene_file_next,
                choices_by_node,
                conditions,
                effects_by_choice,
                stops,
                written_flags,
                relevant_flags,
                relevant_items,
                relevant_clues,
                converted,
            )
        )

    report = {
        "schema": "fog-scarlet-runtime-1",
        "project_code": "FOG_SCARLET_V22",
        "source": {
            "order": "data/story/order.json",
            "links": "data/story/links.json",
            "locations": "data/story/locations.json",
            "effects": "data/story/effects.json",
            "conditions": "data/story/conditions.json",
            "play_stops": "data/story/play_stops.json",
        },
        "rules": {
            "start": "Each volume and route walk starts at the first scene_order id.",
            "links": "Inside a scene the walk follows links.json. When the scene ends it continues through the next pointer in order.json and locations.json, and through a scene_file link.",
            "flags": "Choosing an option applies that option's effects.json flag writes.",
            "conditions": "A flag condition is honored when that flag is set. fallback_visible keeps the option available when the flag is unset.",
            "stops": "The walk stops at play_stops.json missing scenes, unwritten flag reads it reaches, and group ends.",
            "no_dialogue": "This report does not contain dialogue text.",
        },
        "groups": groups,
        "counts": {
            "groups": len(groups),
            "scenes_reached": sum(row["scenes_reached"] for row in groups),
            "scenes_unreached": sum(row["scenes_unreached"] for row in groups),
            "stops_hit": sum(row["stops_hit"] for row in groups),
        },
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        "PASS "
        f"groups={report['counts']['groups']} "
        f"reached={report['counts']['scenes_reached']} "
        f"unreached={report['counts']['scenes_unreached']} "
        f"stops={report['counts']['stops_hit']}"
    )
    for row in groups:
        print(
            f"{row['group']} "
            f"reached={row['scenes_reached']} "
            f"unreached={row['scenes_unreached']} "
            f"stops={row['stops_hit']}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
