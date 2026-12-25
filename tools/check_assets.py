#!/usr/bin/env python3
"""Check map files, marker ids, and the opening scene index."""

import json
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def glb_markers(path):
    data = open(path, "rb").read()
    json_len = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20 : 20 + json_len])
    markers = {}
    for node in gltf.get("nodes", []):
        extras = node.get("extras") or {}
        marker_id = extras.get("marker_id")
        kind = extras.get("kind")
        if marker_id and kind in ("spawn", "stand", "exit"):
            markers[marker_id] = kind
    return markers


def glb_marker_names(path):
    return list(glb_markers(path))


def check_opening(missing):
    path = os.path.join(ROOT, "data", "maps", "opening.json")
    if not os.path.exists(path):
        missing.append("missing data/maps/opening.json")
        return 0
    opening = json.load(open(path, encoding="utf-8"))
    scenes = opening.get("scenes") or []
    listed = set()
    for scene in scenes:
        scene_id = scene.get("scene_id") or "?"
        listed.add(scene_id)
        glb = scene.get("glb")
        if not glb or not os.path.exists(os.path.join(ROOT, glb)):
            missing.append(f"{scene_id} missing glb {glb}")
            continue
        markers = glb_markers(os.path.join(ROOT, glb))
        spawn = scene.get("spawn")
        if not spawn or markers.get(spawn) != "spawn":
            missing.append(f"{scene_id} missing spawn {spawn}")
        stands = scene.get("stands") or []
        if not stands:
            missing.append(f"{scene_id} missing stand")
        for stand in stands:
            marker = stand.get("marker") or stand.get("id")
            if not marker or marker not in markers:
                missing.append(f"{scene_id} missing stand {stand.get('id') or marker}")
            mesh = stand.get("mesh")
            if not mesh or not os.path.exists(os.path.join(ROOT, mesh)):
                missing.append(f"{scene_id} missing mesh {mesh}")
        exits = scene.get("exits") or []
        if not exits:
            missing.append(f"{scene_id} missing exit")
        for exit_id in exits:
            if markers.get(exit_id) != "exit":
                missing.append(f"{scene_id} missing exit {exit_id}")
    staging_dir = os.path.join(ROOT, "data", "staging")
    for name in sorted(os.listdir(staging_dir)):
        if not name.endswith(".json"):
            continue
        staging = json.load(open(os.path.join(staging_dir, name), encoding="utf-8"))
        scene_id = staging.get("scene_id")
        if scene_id and (scene_id.startswith("V01_") or scene_id.startswith("V02_")) and scene_id not in listed:
            missing.append(f"opening index missing scene {scene_id}")
    return len(scenes)


def main():
    manifest = json.load(open(os.path.join(ROOT, "assets", "manifest.json"), encoding="utf-8"))
    missing = []
    for asset in manifest["assets"]:
        if not asset.get("source") or not asset.get("license"):
            missing.append(f"license missing: {asset.get('id')}")
        for rel in asset.get("files", []):
            if not os.path.exists(os.path.join(ROOT, rel)):
                missing.append(rel)
    seen = {}
    maps_dir = os.path.join(ROOT, "assets", "maps")
    for name in os.listdir(maps_dir):
        if not name.endswith(".glb"):
            continue
        for marker in glb_marker_names(os.path.join(maps_dir, name)):
            if marker in seen:
                missing.append(f"duplicate marker {marker}")
            seen[marker] = name
    staging_dir = os.path.join(ROOT, "data", "staging")
    for name in os.listdir(staging_dir):
        staging = json.load(open(os.path.join(staging_dir, name), encoding="utf-8"))
        if staging["player_spawn"] not in seen:
            missing.append(f"missing spawn {staging['player_spawn']}")
        for stand in staging["stands"]:
            if stand["marker"] not in seen:
                missing.append(f"missing stand {stand['marker']}")
            char_glb = os.path.join(ROOT, "assets", "characters", f"{stand['character']}.glb")
            if not os.path.exists(char_glb):
                missing.append(f"missing character {stand['character']}")
    scene_count = check_opening(missing)
    if missing:
        print("FAIL")
        for item in missing:
            print(" ", item)
        sys.exit(1)
    print(f"ok: {len(manifest['assets'])} assets, {len(seen)} markers, {scene_count} opening scenes")


if __name__ == "__main__":
    main()
