#!/usr/bin/env python3
"""Check that every manifest file exists and every map marker id is unique."""

import json
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def glb_json(path):
    data = open(path, "rb").read()
    json_len = struct.unpack_from("<I", data, 12)[0]
    return json.loads(data[20 : 20 + json_len])


def glb_markers(path):
    gltf = glb_json(path)
    markers = []
    for node in gltf.get("nodes", []):
        extras = node.get("extras") or {}
        if extras.get("marker_id") and extras.get("kind") in ("spawn", "stand", "exit"):
            markers.append((extras["marker_id"], extras["kind"]))
    return markers


def glb_light_count(path):
    gltf = glb_json(path)
    lights = ((gltf.get("extensions") or {}).get("KHR_lights_punctual") or {}).get("lights") or []
    return len(lights)


def check_later_maps(missing):
    """A later scene must name a glb, spawn, stands, and exit that exist on that map."""
    index_path = os.path.join(ROOT, "data", "maps", "later.json")
    if not os.path.exists(index_path):
        missing.append("missing data/maps/later.json")
        return 0
    index = json.load(open(index_path, encoding="utf-8"))
    scenes = index.get("scenes") or {}
    staging_dir = os.path.join(ROOT, "data", "staging")
    expected = []
    for name in sorted(os.listdir(staging_dir)):
        if name.startswith(("V03_", "V04_", "V05_")) and name.endswith(".json"):
            expected.append(name[:-5])
    if len(expected) != 82:
        missing.append(f"expected 82 later staging scenes, found {len(expected)}")
    if sorted(scenes) != expected:
        missing.append("later.json scenes do not match the 82 converted V03-V05 staging files")
    for scene_id in expected:
        entry = scenes.get(scene_id)
        staging = json.load(open(os.path.join(staging_dir, scene_id + ".json"), encoding="utf-8"))
        if not isinstance(entry, dict):
            missing.append(f"{scene_id} missing from later.json")
            continue
        glb = entry.get("map")
        if not glb or not os.path.exists(os.path.join(ROOT, glb)):
            missing.append(f"{scene_id} missing glb {glb}")
            continue
        if glb_light_count(os.path.join(ROOT, glb)) < 1:
            missing.append(f"{scene_id} map {glb} has no lights")
        if glb != staging.get("map"):
            missing.append(f"{scene_id} glb {glb} does not match staging {staging.get('map')}")
        markers = {marker_id: kind for marker_id, kind in glb_markers(os.path.join(ROOT, glb))}
        spawn = entry.get("spawn")
        if not spawn or markers.get(spawn) != "spawn":
            missing.append(f"{scene_id} missing spawn {spawn}")
        elif spawn != staging.get("player_spawn"):
            missing.append(f"{scene_id} spawn {spawn} does not match staging")
        stands = entry.get("stands")
        if not stands:
            missing.append(f"{scene_id} missing stand")
            stands = []
        staging_stands = {stand["marker"]: stand["character"] for stand in staging.get("stands") or []}
        seen_stands = set()
        for stand in stands:
            stand_id = stand.get("id")
            seen_stands.add(stand_id)
            if not stand_id or markers.get(stand_id) != "stand":
                missing.append(f"{scene_id} missing stand {stand_id}")
            mesh = stand.get("mesh")
            if not mesh or not os.path.exists(os.path.join(ROOT, mesh)):
                missing.append(f"{scene_id} missing character mesh {mesh}")
            if stand_id in staging_stands and stand.get("character") != staging_stands[stand_id]:
                missing.append(f"{scene_id} stand {stand_id} character does not match staging")
        for stand_id in staging_stands:
            if stand_id not in seen_stands:
                missing.append(f"{scene_id} missing stand {stand_id}")
        exit_id = entry.get("exit")
        if not exit_id or markers.get(exit_id) != "exit":
            missing.append(f"{scene_id} missing exit {exit_id}")
        elif exit_id != staging.get("exit"):
            missing.append(f"{scene_id} exit {exit_id} does not match staging")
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
        for marker, _kind in glb_markers(os.path.join(maps_dir, name)):
            if marker in seen:
                missing.append(f"duplicate marker {marker}")
            seen[marker] = name
    staging_dir = os.path.join(ROOT, "data", "staging")
    for name in os.listdir(staging_dir):
        staging = json.load(open(os.path.join(staging_dir, name), encoding="utf-8"))
        if staging["player_spawn"] not in seen:
            missing.append(f"missing spawn {staging['player_spawn']}")
        if name.startswith(("V03_", "V04_", "V05_")):
            exit_id = staging.get("exit")
            if not exit_id or exit_id not in seen:
                missing.append(f"missing exit {exit_id or name}")
        for stand in staging["stands"]:
            if stand["marker"] not in seen:
                missing.append(f"missing stand {stand['marker']}")
            char_glb = os.path.join(ROOT, "assets", "characters", f"{stand['character']}.glb")
            if not os.path.exists(char_glb):
                missing.append(f"missing character {stand['character']}")
    later_count = check_later_maps(missing)
    if missing:
        print("FAIL")
        for item in missing:
            print(" ", item)
        sys.exit(1)
    print(f"ok: {len(manifest['assets'])} assets, {len(seen)} markers, {later_count} later scenes")


if __name__ == "__main__":
    main()
