#!/usr/bin/env python3
"""Check that every manifest file exists and every map marker id is unique."""

import json
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def glb_marker_names(path):
    data = open(path, "rb").read()
    json_len = struct.unpack_from("<I", data, 12)[0]
    gltf = json.loads(data[20 : 20 + json_len])
    names = []
    for node in gltf.get("nodes", []):
        extras = node.get("extras") or {}
        if extras.get("marker_id") and extras.get("kind") in ("spawn", "stand", "exit"):
            names.append(extras["marker_id"])
    return names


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
    routes_path = os.path.join(ROOT, "data", "maps", "routes.json")
    if os.path.exists(routes_path):
        routes = json.load(open(routes_path, encoding="utf-8"))
        for scene_id, scene in routes.get("scenes", {}).items():
            if scene["spawn"] not in seen:
                missing.append(f"routes missing spawn {scene_id}")
            for stand in scene.get("stands", []):
                if stand["id"] not in seen:
                    missing.append(f"routes missing stand {stand['id']}")
                if not os.path.exists(os.path.join(ROOT, stand["mesh"])):
                    missing.append(f"routes missing mesh {stand['mesh']}")
            for exit_id in scene.get("exits", []):
                if exit_id not in seen:
                    missing.append(f"routes missing exit {exit_id}")
    if missing:
        print("FAIL")
        for item in missing:
            print(" ", item)
        sys.exit(1)
    print(f"ok: {len(manifest['assets'])} assets, {len(seen)} markers")


if __name__ == "__main__":
    main()
