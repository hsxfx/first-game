"""Whole-room dress for the 221B Baker Street sitting room.

Collision, marker ids, and marker positions stay in the layout JSON.
This pass replaces the parlor shell finishes and furniture together.
"""

from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "assets" / "third_party" / "polyhaven" / "models"
MINT = ROOT / "assets" / "third_party" / "mint"
GRAB3D = ROOT / "assets" / "third_party" / "grab3d"
GENERATED = ROOT / "assets" / "generated" / "baker_street"

FLOOR = 2.90
PARLOR_WALLS = {
    "wall_parlor_west",
    "wall_parlor_east",
    "wall_parlor_back",
    "wall_parlor_front_l",
    "wall_parlor_front_r",
}

# Native floor offsets for meshes whose origin is not on the floor.
MINT_MIN_Y = {
    "leather_armchair": -0.5917,
    "wingback_armchair": -0.9436,
    "writing_desk": -0.7300,
    "ladder_back_chair": -0.953,
    "wooden_bookshelf": -0.950,
    "window_curtains": -0.947,
    "tufted_leather_sofa": -0.352,
    "stack_of_books": -0.700,
    "wooden_test_tube_rack": -0.595,
    "glass_test_tube": -0.953,
    "quill_inkwell": -0.951,
    "glass_ink_bottle": -0.954,
    "open_hardcover_book": -0.186,
    "paper_envelope": -0.951,
    "gold_coin": -0.948,
    "tea_cup_saucer": -0.483,
    "amber_reagent_bottle": -0.951,
    "glass_whiskey_bottle": -0.947,
    "coal_ore_rock": -0.614,
    "campfire_grill_grate": -0.348,
    "brick_chimney": -0.950,
    "victorian_street_lamp": -0.952,
    "brass_wall_sconce": -0.171,
    "mint_mantel_clock": -0.054,
}

# Shelf tops on the worn Poly Haven bookcase, metres above the floor, before scale.
SHELF_TOPS = (0.39, 0.67, 0.96, 1.28, 1.66)
CASE_SCALE = 1.12
BOOK_COLORS = (
    (0.46, 0.16, 0.12),
    (0.18, 0.30, 0.22),
    (0.16, 0.20, 0.36),
    (0.50, 0.36, 0.18),
    (0.32, 0.20, 0.12),
    (0.14, 0.13, 0.12),
    (0.62, 0.50, 0.30),
    (0.28, 0.22, 0.16),
    (0.22, 0.32, 0.30),
    (0.54, 0.24, 0.16),
    (0.36, 0.28, 0.20),
    (0.24, 0.18, 0.28),
    (0.58, 0.46, 0.28),
    (0.20, 0.24, 0.18),
)


def baker_material_key(module: dict, key: str) -> str:
    mid = module.get("id")
    if mid in PARLOR_WALLS:
        return "wallpaper"
    if mid == "ceiling_parlor":
        return "ceiling_dark"
    if mid == "floor_parlor":
        return "parlor_floor"
    return key


def prepare_baker_layout(layout: dict) -> None:
    """Recolor parlor shell pieces in memory so wall fills match the wallpaper."""
    import dress_rooms

    dress_rooms.BAKER_IMPORT = True
    for module in layout["modules"]:
        mid = module.get("id")
        if mid in PARLOR_WALLS or mid == "wall_parlor_back":
            module["color"] = "wallpaper"
        elif mid == "ceiling_parlor":
            module["color"] = "ceiling_dark"


def add_baker_materials(scene, mats: dict) -> None:
    wall = GENERATED
    mats["wallpaper"] = scene.material_pbr(
        "wallpaper",
        (0.78, 0.72, 0.60),
        texture=scene.texture(wall / "wallpaper_olive.jpg"),
        normal=scene.texture(wall / "wallpaper_nor.jpg"),
        rough_tex=scene.texture(wall / "wallpaper_rough.jpg"),
        roughness=1,
        double_sided=True,
    )
    mats["parlor_floor"] = scene.material_pbr(
        "parlor_floor",
        (0.42, 0.34, 0.26),
        texture=scene.texture(ROOT / "assets/third_party/polyhaven/textures/dark_wooden_planks/diff.jpg"),
        normal=scene.texture(ROOT / "assets/third_party/polyhaven/textures/dark_wooden_planks/nor.jpg"),
        rough_tex=scene.texture(ROOT / "assets/third_party/polyhaven/textures/dark_wooden_planks/rough.jpg"),
        roughness=1,
        double_sided=True,
    )
    mats["ceiling_dark"] = scene.material_pbr("ceiling_dark", (0.06, 0.05, 0.04), roughness=0.94, double_sided=True)
    mats["cornice"] = scene.material_pbr(
        "cornice",
        (0.16, 0.10, 0.07),
        texture=scene.texture(wall / "walnut.jpg"),
        roughness=0.62,
        double_sided=True,
    )
    mats["mantel_wood"] = scene.material_pbr(
        "mantel_wood",
        (1.18, 0.96, 0.74),
        texture=scene.texture(wall / "walnut.jpg"),
        roughness=0.48,
        double_sided=True,
    )
    mats["mantel_recess"] = scene.material_pbr(
        "mantel_recess",
        (0.72, 0.52, 0.36),
        texture=scene.texture(wall / "walnut.jpg"),
        roughness=0.56,
        double_sided=True,
    )
    mats["rug"] = scene.material_pbr(
        "rug",
        (1.0, 0.96, 0.92),
        texture=scene.texture(wall / "rug_pattern.jpg"),
        roughness=0.92,
        double_sided=True,
    )
    mats["curtain"] = scene.material_pbr(
        "curtain",
        (1, 1, 1),
        texture=scene.texture(wall / "curtain.jpg"),
        roughness=0.9,
        double_sided=True,
    )
    mats["plaid"] = scene.material_pbr(
        "plaid",
        (1, 1, 1),
        texture=scene.texture(wall / "plaid.jpg"),
        roughness=0.92,
        double_sided=True,
    )
    mats["fog"] = scene.material_pbr("fog", (0.62, 0.66, 0.70), roughness=1, emissive=(0.16, 0.18, 0.20), double_sided=True)
    mats["fog_street"] = scene.material_pbr(
        "fog_street",
        (0.86, 0.88, 0.90),
        texture=scene.texture(wall / "fog_street.jpg"),
        roughness=1,
        emissive=(0.10, 0.11, 0.12),
        emissive_texture=scene.texture(wall / "fog_street.jpg"),
        double_sided=True,
    )
    mats["book_spines"] = scene.material_pbr(
        "book_spines",
        (1.15, 1.10, 1.02),
        texture=scene.texture(wall / "book_spines.jpg"),
        roughness=0.74,
        double_sided=True,
    )
    mats["paper_marked"] = scene.material_pbr(
        "paper_marked",
        (1, 1, 1),
        texture=scene.texture(wall / "paper_marked.jpg"),
        roughness=0.9,
        double_sided=True,
    )
    # Opaque coal flames. Pale translucent shells and clipped yellow tongues both read as cards.
    mats["baker_flame_outer"] = scene.material_pbr("baker_flame_outer", (0.32, 0.06, 0.012), roughness=0.78, emissive=(0.18, 0.035, 0.006), double_sided=True)
    mats["baker_flame_mid"] = scene.material_pbr("baker_flame_mid", (0.50, 0.13, 0.025), roughness=0.70, emissive=(0.24, 0.06, 0.010), double_sided=True)
    mats["baker_flame_inner"] = scene.material_pbr("baker_flame_inner", (0.66, 0.24, 0.04), roughness=0.62, emissive=(0.30, 0.09, 0.014), double_sided=True)
    mats["fog_veil"] = scene.material_pbr("fog_veil", (0.74, 0.77, 0.80), roughness=1, alpha=0.06, double_sided=True)
    mats["fog_brick"] = scene.material_pbr(
        "fog_brick",
        (0.42, 0.32, 0.28),
        texture=scene.texture(ROOT / "assets/third_party/polyhaven/textures/red_brick_03/diff.jpg"),
        roughness=0.95,
        double_sided=True,
    )
    mats["fog_roof"] = scene.material_pbr("fog_roof", (0.22, 0.20, 0.19), roughness=0.9, double_sided=True)
    mats["lit_pane"] = scene.material_pbr("lit_pane", (0.78, 0.58, 0.30), roughness=0.4, emissive=(0.35, 0.20, 0.06), double_sided=True)
    mats["amber"] = scene.material_pbr("amber", (0.70, 0.28, 0.03), roughness=0.16, alpha=0.96, emissive=(0.08, 0.025, 0.004))
    mats["tube_glass"] = scene.material_pbr("tube_glass", (0.82, 0.90, 0.88), roughness=0.03, alpha=0.22, double_sided=True)
    mats["wax"] = scene.material_pbr("wax", (0.62, 0.06, 0.05), roughness=0.42, double_sided=True)
    mats["gold"] = scene.material_pbr("gold", (0.83, 0.64, 0.22), metallic=0.85, roughness=0.28, double_sided=True)
    mats["coal_glow"] = scene.material_pbr("coal_glow", (0.32, 0.08, 0.02), roughness=0.58, emissive=(0.55, 0.14, 0.02), double_sided=True)
    mats["tuft_button"] = scene.material_pbr("tuft_button", (0.28, 0.14, 0.07), roughness=0.48, double_sided=True)
    mats["tuft_dimple"] = scene.material_pbr("tuft_dimple", (0.12, 0.06, 0.03), roughness=0.62, double_sided=True)
    mats["sconce_glow"] = scene.material_pbr("sconce_glow", (1.0, 0.72, 0.28), roughness=0.28, emissive=(0.85, 0.42, 0.08), double_sided=True)
    mats["glass_chimney"] = scene.material_pbr("glass_chimney", (0.86, 0.90, 0.84), roughness=0.04, alpha=0.16, double_sided=True)
    mats["brass"] = scene.material_pbr("baker_brass", (0.72, 0.54, 0.24), metallic=0.82, roughness=0.32, double_sided=True)
    mats["baker_glass"] = scene.material_pbr("baker_glass", (0.78, 0.82, 0.84), metallic=0.02, roughness=0.22, alpha=0.10)
    mats["tile"] = scene.material_pbr(
        "tile",
        (0.46, 0.26, 0.18),
        texture=scene.texture(ROOT / "assets/third_party/polyhaven/textures/red_brick_03/diff.jpg"),
        normal=scene.texture(ROOT / "assets/third_party/polyhaven/textures/red_brick_03/nor.jpg"),
        roughness=0.84,
        double_sided=True,
    )
    mats["hearth_black"] = scene.material_pbr("hearth_black", (0.03, 0.025, 0.02), roughness=0.94, double_sided=True)
    mats["fire_glow"] = scene.material_pbr("fire_glow", (0.48, 0.12, 0.02), roughness=0.48, emissive=(0.62, 0.18, 0.03), double_sided=True)
    mats["iron"] = scene.material_pbr("iron", (0.012, 0.011, 0.010), metallic=0.04, roughness=0.92, double_sided=True)
    mats["paper_plain"] = scene.material_pbr(
        "paper_plain",
        (1, 1, 1),
        texture=scene.texture(wall / "paper_marked.jpg"),
        roughness=0.9,
        double_sided=True,
    )
    mats["page"] = scene.material_pbr("page", (0.78, 0.72, 0.58), roughness=0.88, double_sided=True)
    mats["box_case"] = scene.material_pbr(
        "box_case",
        (0.30, 0.20, 0.12),
        texture=scene.texture(ROOT / "assets/third_party/polyhaven/textures/oak_wood_planks/diff.jpg"),
        roughness=0.7,
        double_sided=True,
    )
    for i, color in enumerate(BOOK_COLORS):
        mats[f"book_{i}"] = scene.material_pbr(f"book_{i}", color, roughness=0.78, double_sided=True)


def _place(scene, folder: Path, name: str, pos, yaw: float, scale, min_y: float = 0.0, pitch: float = 0.0) -> None:
    from dress_rooms import append_gltf

    if isinstance(scale, (int, float)):
        scale = (scale, scale, scale)
    y = pos[1] - min_y * scale[1]
    append_gltf(scene, folder, name, (pos[0], y, pos[2]), yaw, scale, pitch)


def _world(origin, yaw_deg, local):
    yaw = math.radians(yaw_deg)
    cy, sy = math.cos(yaw), math.sin(yaw)
    lx, ly, lz = local
    return (
        origin[0] + lx * cy + lz * sy,
        origin[1] + ly,
        origin[2] - lx * sy + lz * cy,
    )


def add_baker_street_room(scene, layout, mats) -> None:
    from dress_rooms import add_box

    extras = {"part": "parlor_dress", "dressed_trim": True}
    view = {"part": "window_view", "dressed_trim": True}

    # East wall is a solid collision slab. Draw a wallpaper wall with two sash openings.
    add_box(scene, "parlor_east_below", (0.10, 0.88, 6.04), (3.47, FLOOR + 0.44, -7.20), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_east_above", (0.10, 0.78, 6.04), (3.47, 5.71, -7.20), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_east_pier_n", (0.10, 1.52, 1.15), (3.47, 4.54, -5.05), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_east_mullion", (0.10, 1.52, 0.42), (3.47, 4.54, -7.20), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_east_pier_s", (0.10, 1.52, 1.15), (3.47, 4.54, -9.35), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_back_upper", (6.96, 2.20, 0.06), (0.0, 5.02, -10.18), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_west_liner", (0.04, 3.10, 6.04), (-3.50, 4.48, -7.20), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_ceiling_liner", (7.05, 0.04, 6.05), (0.0, 6.08, -7.20), 0, mats["ceiling_dark"], extras)

    for name, size, pos in (
        ("cornice_west", (0.12, 0.16, 6.10), (-3.44, 5.98, -7.20)),
        ("cornice_east", (0.12, 0.16, 6.10), (3.44, 5.98, -7.20)),
        ("cornice_back", (6.90, 0.16, 0.12), (0.0, 5.98, -10.14)),
        ("cornice_front", (6.90, 0.16, 0.12), (0.0, 5.98, -4.24)),
        ("skirt_west", (0.06, 0.16, 6.04), (-3.48, FLOOR + 0.08, -7.20)),
        ("skirt_east", (0.06, 0.16, 6.04), (3.48, FLOOR + 0.08, -7.20)),
        ("skirt_back", (6.90, 0.16, 0.06), (0.0, FLOOR + 0.08, -10.16)),
        ("skirt_front_l", (2.50, 0.16, 0.06), (-2.25, FLOOR + 0.08, -4.22)),
        ("skirt_front_r", (2.10, 0.16, 0.06), (2.45, FLOOR + 0.08, -4.22)),
    ):
        add_box(scene, name, size, pos, 0, mats["cornice"], extras)
    _add_rug(scene, mats, extras)

    _add_windows(scene, mats, extras, view)
    _add_hearth(scene, mats, extras)
    _add_bookcases(scene, mats, extras)
    _add_seating(scene, mats, extras)
    _add_tables(scene, mats, extras)
    _add_desk(scene, mats, extras)
    _add_matches(scene, mats, extras)
    # Both sconces flank the mantel on the fireplace wall.
    _add_sconce(scene, mats, extras, "sconce_left", (-3.28, FLOOR + 1.70, -10.08), 0)
    _add_sconce(scene, mats, extras, "sconce_right", (-1.22, FLOOR + 1.70, -10.08), 0)
    _add_lights(scene)


def _add_rug(scene, mats, extras) -> None:
    """One woven carpet. Box UVs tile every 1.2 m, which breaks the border and medallion."""
    sx, sy, sz = 5.5, 0.018, 4.6
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    cx, cy, cz = -0.20, FLOOR + 0.014, -8.05
    faces = (
        ([(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)], (0, 1, 0), ((0, 1), (1, 1), (1, 0), (0, 0))),
        ([(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)], (0, -1, 0), ((0, 0), (1, 0), (1, 1), (0, 1))),
        ([(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)], (0, 0, 1), ((0, 0), (1, 0), (1, 1), (0, 1))),
        ([(hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)], (0, 0, -1), ((0, 0), (1, 0), (1, 1), (0, 1))),
        ([(hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)], (1, 0, 0), ((0, 0), (1, 0), (1, 1), (0, 1))),
        ([(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)], (-1, 0, 0), ((0, 0), (1, 0), (1, 1), (0, 1))),
    )
    positions, normals, uvs, indices = [], [], [], []
    for corners, normal, face_uv in faces:
        base = len(positions) // 3
        for corner, uv in zip(corners, face_uv):
            positions.extend((corner[0] + cx, corner[1] + cy, corner[2] + cz))
            normals.extend(normal)
            uvs.extend(uv)
        indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    scene.add_mesh("parlor_rug", positions, normals, uvs, indices, mats["rug"], extras)


def _book_mesh(scene, mats, name, pos, yaw, lean, height, thick, depth, color_i) -> None:
    """One clothbound volume with a mapped spine, pale pages, and board edges."""
    from dress_rooms import transform

    extras = {"part": "book", "dressed_trim": True}
    hx, hy, hz = thick / 2, height / 2, depth / 2
    col, row = color_i % 8, (color_i // 8) % 4
    u0, u1 = col / 8 + 0.01, (col + 1) / 8 - 0.01
    v0, v1 = row / 4 + 0.02, (row + 1) / 4 - 0.02
    # Spine faces local +Z. Other faces sample the cloth edge of the same cell.
    faces = (
        ([(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)], (0, 0, 1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0))),
        ([(hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)], (0, 0, -1), ((u0, v1), (u0 + 0.01, v1), (u0 + 0.01, v0), (u0, v0))),
        ([(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)], (0, 1, 0), ((u0, v0), (u1, v0), (u1, v0 + 0.02), (u0, v0 + 0.02))),
        ([(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)], (0, -1, 0), ((u0, v1 - 0.02), (u1, v1 - 0.02), (u1, v1), (u0, v1))),
        ([(hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)], (1, 0, 0), ((u1 - 0.012, v1), (u1, v1), (u1, v0), (u1 - 0.012, v0))),
        ([(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)], (-1, 0, 0), ((u0, v1), (u0 + 0.012, v1), (u0 + 0.012, v0), (u0, v0))),
    )
    positions, normals, uvs, indices = [], [], [], []
    for corners, normal, face_uv in faces:
        base = len(positions) // 3
        for corner, uv in zip(corners, face_uv):
            positions.extend(corner)
            normals.extend(normal)
            uvs.extend(uv)
        indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    positions, normals = transform(positions, normals, pos, yaw, lean)
    scene.add_mesh(f"{name}_boards", positions, normals, uvs, indices, mats["book_spines"], extras)
    page_pos = (
        pos[0] + math.sin(math.radians(yaw)) * 0.003,
        pos[1],
        pos[2] + math.cos(math.radians(yaw)) * 0.003,
    )
    from dress_rooms import add_box

    add_box(
        scene,
        f"{name}_pages",
        (max(0.008, thick - 0.010), height - 0.014, depth - 0.014),
        page_pos,
        yaw,
        mats["page"],
        extras,
        pitch=lean,
    )


def _place_encyclopedia(scene, name, mesh_index, pos, yaw, scale) -> None:
    from dress_rooms import _import_gltf

    imported = _import_gltf(scene, MODELS / "book_encyclopedia_set_01")
    mesh = imported["mesh_map"][mesh_index % len(imported["mesh_map"])]
    half = math.radians(yaw) / 2.0
    if isinstance(scale, (int, float)):
        scale = (scale, scale, scale)
    scene.nodes.append(
        {
            "name": name,
            "mesh": mesh,
            "translation": [float(pos[0]), float(pos[1]), float(pos[2])],
            "rotation": [0.0, math.sin(half), 0.0, math.cos(half)],
            "scale": [float(scale[0]), float(scale[1]), float(scale[2])],
            "extras": {"dressed_prop": True, "source_model": "book_encyclopedia_set_01"},
        }
    )


def _sheet(scene, mats, name, size, pos, yaw, extras, pitch=0.0) -> None:
    """A paper sheet mapped edge to edge so the marks stay readable."""
    from dress_rooms import transform

    sx, sy, sz = size
    hx, hy, hz = sx / 2, max(sy, 0.004) / 2, sz / 2
    faces = (
        ([(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)], (0, 1, 0), ((0, 1), (1, 1), (1, 0), (0, 0))),
        ([(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)], (0, -1, 0), ((0, 0), (1, 0), (1, 1), (0, 1))),
        ([(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)], (0, 0, 1), ((0, 0), (1, 0), (1, 1), (0, 1))),
        ([(hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)], (0, 0, -1), ((0, 0), (1, 0), (1, 1), (0, 1))),
        ([(hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)], (1, 0, 0), ((0, 0), (1, 0), (1, 1), (0, 1))),
        ([(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)], (-1, 0, 0), ((0, 0), (1, 0), (1, 1), (0, 1))),
    )
    positions, normals, uvs, indices = [], [], [], []
    for corners, normal, face_uv in faces:
        base = len(positions) // 3
        for corner, uv in zip(corners, face_uv):
            positions.extend(corner)
            normals.extend(normal)
            uvs.extend(uv)
        indices.extend((base, base + 1, base + 2, base, base + 2, base + 3))
    positions, normals = transform(positions, normals, pos, yaw, pitch)
    scene.add_mesh(name, positions, normals, uvs, indices, mats["paper_marked"], extras)


def _pack_shelf(scene, mats, name, origin, yaw, shelf_y, width, seed, shelf_gap=0.30) -> None:
    """Pack mixed clothbound volumes. A shelf of one lifted encyclopedia set reads as a barcode."""
    cursor = -width / 2
    n = 0
    # Encyclopedia origin is the spine edge. Depth runs local -Z, so yaw+180 faces the room.
    while cursor < width / 2 - 0.024:
        lean = 8.0 if n % 11 == 4 else (-5.0 if n % 17 == 9 else 0.0)
        if n % 6 == 5:
            height_scale = min(1.05, (shelf_gap - 0.028) / 0.237) * (0.88 + 0.04 * ((seed + n) % 3))
            thick_scale = 0.86 + 0.10 * ((seed + n * 2) % 3)
            thick = 0.039 * thick_scale
            local = (cursor + thick / 2, shelf_y, 0.09)
            _place_encyclopedia(
                scene,
                f"{name}_bound_{n}",
                seed + n,
                _world(origin, yaw, local),
                yaw + 180 + lean,
                (thick_scale, height_scale, 1.0),
            )
            cursor += thick + 0.0015
        else:
            thick = 0.022 + 0.014 * ((seed + n) % 5)
            height = min(shelf_gap - 0.028, 0.175 + 0.028 * ((seed + n * 2) % 5))
            depth = 0.148 + 0.016 * ((seed + n) % 4)
            local = (cursor + thick / 2, shelf_y + height / 2, 0.052)
            _book_mesh(scene, mats, f"{name}_{n}", _world(origin, yaw, local), yaw, lean, height, thick, depth, seed + n * 3)
            cursor += thick + 0.0015
        n += 1
        if n > 64:
            break


def _add_bookcases(scene, mats, extras) -> None:
    from dress_rooms import add_box

    shelf_scale = (CASE_SCALE, CASE_SCALE, CASE_SCALE)
    left_origin = (-3.16, FLOOR, -6.55)
    back_origin = (0.62, FLOOR, -9.86)
    _place(scene, MODELS / "wooden_bookshelf_worn", "left_bookcase", left_origin, 90, shelf_scale)
    _place(scene, MODELS / "wooden_bookshelf_worn", "back_bookcase", back_origin, 0, shelf_scale)

    # Books sit on the measured shelf tops. Local +Z faces the room after placement yaw.
    pack_w = 1.46
    for case_name, origin, yaw in (("left", left_origin, 90), ("back", back_origin, 0)):
        tops = [top * CASE_SCALE for top in SHELF_TOPS] + [2.00 * CASE_SCALE]
        for i, local_top in enumerate(SHELF_TOPS):
            shelf_y = local_top * CASE_SCALE
            gap = tops[i + 1] - shelf_y
            _pack_shelf(
                scene,
                mats,
                f"{case_name}_shelf_{i}",
                origin,
                yaw,
                shelf_y + 0.01,
                pack_w,
                seed=i * 3 + (0 if case_name == "left" else 5),
                shelf_gap=gap,
            )
        top_y = 2.04 * CASE_SCALE
        box_pos = _world(origin, yaw, (-0.28, top_y + 0.09, 0.02))
        add_box(scene, f"{case_name}_case_box", (0.30, 0.16, 0.22), box_pos, yaw, mats["box_case"], extras)
        paper_pos = _world(origin, yaw, (0.22, top_y + 0.02, 0.04))
        _sheet(scene, mats, f"{case_name}_case_papers", (0.28, 0.03, 0.20), paper_pos, yaw + 6, extras)
        # A paper stack and a flat volume sit on the middle shelf without opening a gap in the row.
        mid = SHELF_TOPS[2] * CASE_SCALE
        _sheet(scene, mats, f"{case_name}_mid_papers", (0.16, 0.035, 0.14), _world(origin, yaw, (0.48, mid + 0.02, 0.08)), yaw + 6, extras)
        _book_mesh(scene, mats, f"{case_name}_mid_flat", _world(origin, yaw, (-0.50, mid + 0.016, 0.07)), yaw + 8, 0, 0.028, 0.16, 0.13, 4)

    # Back case: stacked papers, a hanging plan, and clipped notes.
    mid_y = 0.96 * CASE_SCALE
    stack = _world(back_origin, 0, (0.32, mid_y + 0.03, 0.06))
    _sheet(scene, mats, "back_mid_papers", (0.24, 0.04, 0.18), stack, 4, extras)
    plan = _world(back_origin, 0, (-0.42, mid_y + 0.16, 0.22))
    _sheet(scene, mats, "hanging_plan", (0.22, 0.18, 0.006), plan, 4, extras)
    _sheet(scene, mats, "case_note_a", (0.12, 0.16, 0.006), (1.42, FLOOR + 1.62, -9.52), 8, extras)
    _sheet(scene, mats, "case_note_b", (0.11, 0.14, 0.006), (1.48, FLOOR + 1.32, -9.52), -6, extras)
    _place(scene, MINT / "oval_picture_frame", "wall_picture", (1.85, FLOOR + 1.62, -10.10), 0, 0.85, -0.255)
    _sheet(scene, mats, "wall_note_a", (0.13, 0.17, 0.006), (2.12, FLOOR + 1.82, -10.12), 6, extras)
    _sheet(scene, mats, "wall_note_b", (0.12, 0.15, 0.006), (2.28, FLOOR + 1.55, -10.12), -8, extras)


def _wingback_surface():
    """Inner back and seat samples from the wingback mesh, in native metres."""
    import json
    import struct

    folder = MINT / "wingback_armchair"
    gltf = json.loads((folder / "wingback_armchair_1k.gltf").read_text())
    blob = (folder / "wingback_armchair.bin").read_bytes()

    def floats(index, ncomp):
        import numpy as np

        acc = gltf["accessors"][index]
        view = gltf["bufferViews"][acc["bufferView"]]
        offset = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        return np.frombuffer(blob, dtype=np.float32, count=acc["count"] * ncomp, offset=offset).reshape(-1, ncomp)

    return floats(0, 3), floats(1, 3)


def _nearest_surface(verts, norms, target, mask):
    import numpy as np

    pts = verts[mask]
    nrm = norms[mask]
    if len(pts) == 0:
        return None
    delta = pts - np.asarray(target, dtype=np.float32)
    index = int(np.argmin(np.sum(delta * delta, axis=1)))
    return pts[index], nrm[index]


def _tuft_chair(scene, mats, extras, name, origin, yaw, scale) -> None:
    """Buttoned leather on the measured wing-chair back and seat."""
    from dress_rooms import add_cylinder

    verts, norms = _wingback_surface()
    floor_y = origin[1] - MINT_MIN_Y["wingback_armchair"] * scale
    back = (norms[:, 2] > 0.35) & (verts[:, 1] > 0.04) & (verts[:, 1] < 0.82) & (abs(verts[:, 0]) < 0.40)
    seat = (norms[:, 1] > 0.50) & (verts[:, 1] > -0.10) & (verts[:, 1] < 0.08) & (abs(verts[:, 0]) < 0.34)
    n = 0
    for row, ly in enumerate((0.12, 0.26, 0.40, 0.54, 0.68)):
        cols = 4 if row % 2 == 0 else 3
        span = 0.16
        start = -0.24 if cols == 4 else -0.16
        for col in range(cols):
            hit = _nearest_surface(verts, norms, (start + col * span, ly, -0.28), back)
            if hit is None:
                continue
            point, normal = hit
            local = (
                float(point[0] + normal[0] * 0.012),
                float(point[1] + normal[1] * 0.012),
                float(point[2] + normal[2] * 0.012),
            )
            pos = _world((origin[0], floor_y, origin[2]), yaw, (local[0] * scale, local[1] * scale, local[2] * scale))
            add_cylinder(scene, f"{name}_dimple_{n}", 0.042 * scale, 0.012 * scale, pos, mats["tuft_dimple"], extras, yaw=yaw, pitch=90)
            add_cylinder(scene, f"{name}_tuft_{n}", 0.022 * scale, 0.020 * scale, pos, mats["tuft_button"], extras, yaw=yaw, pitch=90)
            n += 1
    for row, lz in enumerate((-0.02, 0.12, 0.26)):
        for col, lx in enumerate((-0.16, 0.0, 0.16)):
            hit = _nearest_surface(verts, norms, (lx, -0.04, lz), seat)
            if hit is None:
                continue
            point, normal = hit
            local = (
                float(point[0] + normal[0] * 0.010),
                float(point[1] + normal[1] * 0.010),
                float(point[2] + normal[2] * 0.010),
            )
            pos = _world((origin[0], floor_y, origin[2]), yaw, (local[0] * scale, local[1] * scale, local[2] * scale))
            add_cylinder(scene, f"{name}_seat_dimple_{row}_{col}", 0.036 * scale, 0.010 * scale, pos, mats["tuft_dimple"], extras)
            add_cylinder(scene, f"{name}_seat_{row}_{col}", 0.020 * scale, 0.018 * scale, pos, mats["tuft_button"], extras)


def _add_seating(scene, mats, extras) -> None:
    # Both plate chairs are matching brown tufted wing chairs. Charlotte's stand stays in the hearth seat.
    hearth = (-1.30, FLOOR, -9.18)
    center = (0.62, FLOOR, -8.38)
    _place(scene, MINT / "wingback_armchair", "hearth_wing_chair", hearth, 20, 0.66, MINT_MIN_Y["wingback_armchair"])
    _place(scene, MINT / "wingback_armchair", "center_armchair", center, 205, 0.66, MINT_MIN_Y["wingback_armchair"])
    _tuft_chair(scene, mats, extras, "hearth_wing_chair", hearth, 20, 0.66)
    _tuft_chair(scene, mats, extras, "center_armchair", center, 205, 0.66)
    # Plaid throw hangs over the center chair's left arm and seat.
    _drape_throw(scene, mats, extras)
    _place(scene, MINT / "tufted_leather_sofa", "parlor_sofa", (1.78, FLOOR, -9.12), 180, (1.05, 1.22, 1.08), MINT_MIN_Y["tufted_leather_sofa"])
    _stack_papers(scene, mats, "hearth_papers", (-2.20, FLOOR, -8.45), extras)
    _stack_papers(scene, mats, "sofa_newspapers", (1.05, FLOOR, -8.35), extras)
    _book_mesh(scene, mats, "floor_book_a", (-1.62, FLOOR + 0.02, -8.72), 16, 0, 0.03, 0.22, 0.16, 2)
    _book_mesh(scene, mats, "floor_book_b", (-1.60, FLOOR + 0.05, -8.72), 12, 0, 0.028, 0.20, 0.15, 5)
    _book_mesh(scene, mats, "floor_book_c", (-1.58, FLOOR + 0.08, -8.70), 20, 0, 0.032, 0.21, 0.16, 8)
    for i in range(4):
        _book_mesh(scene, mats, f"chair_floor_{i}", (1.05, FLOOR + 0.02 + i * 0.03, -9.42), 8, 0, 0.03, 0.22, 0.16, 3 + i)


def _drape_throw(scene, mats, extras) -> None:
    """One wool throw over the center chair seat and left arm, hanging to the floor."""
    from dress_rooms import transform

    origin = (0.62, FLOOR, -8.38)
    yaw = 205
    # Cloth sits on the seat, folds over the room-facing arm, and hangs where the wide camera can read it.
    cols, rows = 12, 16
    positions, normals, uvs, indices = [], [], [], []
    for row in range(rows):
        v = row / (rows - 1)
        for col in range(cols):
            u = col / (cols - 1)
            x = -0.22 + u * 0.50
            if v < 0.46:
                y = 0.66 + 0.025 * math.sin(u * math.pi)
                z = -0.06 + (v / 0.46) * 0.36
            elif v < 0.64:
                t = (v - 0.46) / 0.18
                x = 0.18 + t * 0.28 + u * 0.08
                y = 0.70 + 0.03 * math.sin(t * math.pi)
                z = 0.22 - t * 0.04
            else:
                t = (v - 0.64) / 0.36
                x = 0.46 + u * 0.06
                y = 0.70 - t * 0.52
                z = 0.16 + 0.025 * math.sin(u * 7.0 + t * 5.0)
            fold = 0.016 * math.sin(u * 12.0 + v * 8.0)
            positions.extend((x, y + fold, z))
            normals.extend((0.0, 1.0 if v < 0.64 else 0.2, 0.25 if v >= 0.64 else 0.0))
            uvs.extend((u * 1.6, v * 1.8))
    for row in range(rows - 1):
        for col in range(cols - 1):
            a = row * cols + col
            b = a + 1
            c = a + cols
            d = c + 1
            indices.extend((a, c, b, b, c, d))
    positions, normals = transform(positions, normals, origin, yaw, 0)
    scene.add_mesh("plaid_throw", positions, normals, uvs, indices, mats["plaid"], extras)


def _add_tables(scene, mats, extras) -> None:
    from dress_rooms import add_cylinder

    table_scale = (0.72, 0.78, 0.72)
    _place(scene, MODELS / "round_wooden_table_02", "violin_table", (1.08, FLOOR, -7.62), 15, table_scale)
    violin_top = FLOOR + 0.746 * table_scale[1]
    # Body along the table, scroll toward the window, bow beside it.
    _place(scene, GRAB3D / "violin", "parlor_violin", (1.08, violin_top + 0.012, -7.58), 18, 1.15)

    delivery_scale = (0.78, 0.70, 0.78)
    _place(scene, MODELS / "round_wooden_table_02", "delivery_table", (-0.20, FLOOR, -8.48), 0, delivery_scale)
    delivery_top = FLOOR + 0.746 * delivery_scale[1]
    # Hand-sized glass tubes. Native mesh is about 0.65 m across and 1.9 m tall,
    # so the upright scale is thinner than the height scale.
    tube_scale = (0.042, 0.118, 0.042)
    tube_h = 1.907 * tube_scale[1]
    for i, dx in enumerate((-0.11, 0.0, 0.11)):
        x = -0.20 + dx
        z = -8.34
        _place(scene, MINT / "glass_test_tube", f"delivery_tube_{i}", (x, delivery_top, z), 6 * i, tube_scale, MINT_MIN_Y["glass_test_tube"])
        add_cylinder(scene, f"delivery_amber_{i}", 0.010, tube_h * 0.74, (x, delivery_top + tube_h * 0.40, z), mats["amber"], extras)
        add_cylinder(scene, f"delivery_wax_{i}", 0.014, 0.012, (x, delivery_top + tube_h + 0.002, z), mats["wax"], extras)
        add_cylinder(scene, f"delivery_seal_{i}", 0.006, 0.010, (x, delivery_top + tube_h + 0.012, z), mats["wax"], extras)
    _place(scene, MINT / "tea_cup_saucer", "cold_tea", (-0.42, delivery_top, -8.56), 25, 0.072, MINT_MIN_Y["tea_cup_saucer"])


def _add_desk(scene, mats, extras) -> None:
    desk_scale = (0.78, 0.56, 0.74)
    _place(scene, MINT / "writing_desk", "writing_desk", (2.95, FLOOR, -6.55), 90, desk_scale, MINT_MIN_Y["writing_desk"])
    desk_top = FLOOR + 1.452 * desk_scale[1]
    _place(scene, MINT / "ladder_back_chair", "desk_chair", (2.28, FLOOR, -6.55), -90, 0.48, MINT_MIN_Y["ladder_back_chair"])
    # Drawer banks and brass drops so the desk reads as a writing desk from the room.
    from dress_rooms import add_box, add_cylinder

    for i, z in enumerate((-7.05, -6.05)):
        add_box(scene, f"desk_drawer_bank_{i}", (0.08, 0.42, 0.52), (2.52, FLOOR + 0.48, z), 0, mats["mantel_wood"], extras)
        for k, dy in enumerate((0.10, -0.08)):
            add_box(scene, f"desk_drawer_{i}_{k}", (0.02, 0.14, 0.44), (2.47, FLOOR + 0.48 + dy, z), 0, mats["cornice"], extras)
            add_cylinder(scene, f"desk_pull_{i}_{k}", 0.012, 0.05, (2.45, FLOOR + 0.48 + dy, z), mats["brass"], extras, pitch=90)
    _dress_desk(scene, mats, extras, desk_top)
    for i in range(3):
        _book_mesh(scene, mats, f"sill_book_{i}", (3.22, FLOOR + 0.90 + i * 0.028, -8.55), 90, 0, 0.026, 0.20, 0.15, 4 + i)


def _dress_desk(scene, mats, extras, top: float) -> None:
    from dress_rooms import add_box, add_cylinder

    z0 = -6.55
    x = 2.92
    for i in range(3):
        _book_mesh(scene, mats, f"desk_book_{i}", (x - 0.08, top + 0.015 + i * 0.03, z0 - 0.46), 90, 0, 0.028, 0.18, 0.14, i + 1)
    _book_mesh(scene, mats, "desk_flat_book", (x + 0.02, top + 0.016, z0 - 0.28), 100, 0, 0.03, 0.22, 0.16, 6)
    _place(scene, MINT / "glass_ink_bottle", "desk_ink_bottle", (x - 0.06, top, z0 - 0.12), 10, 0.048, MINT_MIN_Y["glass_ink_bottle"])
    _place(scene, MINT / "open_hardcover_book", "desk_notebook", (x + 0.02, top, z0 + 0.04), 8, 0.12, MINT_MIN_Y["open_hardcover_book"])
    add_box(scene, "desk_pen", (0.012, 0.008, 0.13), (x + 0.05, top + 0.02, z0 + 0.04), 18, mats["cornice"], extras)
    # The Mint rack atlas paints the tubes as flat colour blocks, so the rack is built here.
    add_box(scene, "desk_tube_rack", (0.08, 0.02, 0.28), (x - 0.02, top + 0.02, z0 + 0.30), 0, mats["cornice"], extras)
    add_box(scene, "desk_tube_rack_top", (0.07, 0.015, 0.28), (x - 0.02, top + 0.12, z0 + 0.30), 0, mats["cornice"], extras)
    add_box(scene, "desk_tube_rack_l", (0.02, 0.12, 0.02), (x - 0.02, top + 0.07, z0 + 0.17), 0, mats["cornice"], extras)
    add_box(scene, "desk_tube_rack_r", (0.02, 0.12, 0.02), (x - 0.02, top + 0.07, z0 + 0.43), 0, mats["cornice"], extras)
    desk_tube = (0.040, 0.108, 0.040)
    desk_tube_h = 1.907 * desk_tube[1]
    for i, dz in enumerate((-0.10, -0.05, 0.0, 0.05, 0.10)):
        _place(scene, MINT / "glass_test_tube", f"desk_tube_{i}", (x - 0.02, top + 0.02, z0 + 0.30 + dz), 0, desk_tube, MINT_MIN_Y["glass_test_tube"])
        add_cylinder(scene, f"desk_amber_{i}", 0.009, desk_tube_h * 0.72, (x - 0.02, top + 0.02 + desk_tube_h * 0.38, z0 + 0.30 + dz), mats["amber"], extras)
    _place(scene, MINT / "amber_reagent_bottle", "desk_cork_bottle", (x + 0.10, top, z0 + 0.44), 0, 0.058, MINT_MIN_Y["amber_reagent_bottle"])
    _place(scene, MINT / "quill_inkwell", "desk_quill", (x + 0.06, top, z0 + 0.54), 15, 0.072, MINT_MIN_Y["quill_inkwell"])
    _place(scene, MINT / "glass_whiskey_bottle", "desk_ink_dark", (x - 0.10, top, z0 + 0.52), 0, 0.048, MINT_MIN_Y["glass_whiskey_bottle"])
    _sheet(scene, mats, "desk_papers", (0.20, 0.006, 0.26), (x + 0.02, top + 0.008, z0 + 0.68), -8, extras)
    _sheet(scene, mats, "desk_papers_b", (0.18, 0.005, 0.24), (x + 0.05, top + 0.016, z0 + 0.70), 7, extras)
    _sheet(scene, mats, "desk_papers_c", (0.16, 0.005, 0.22), (x + 0.00, top + 0.023, z0 + 0.66), -3, extras)
    for i in range(3):
        _book_mesh(scene, mats, f"desk_end_{i}", (x - 0.06, top + 0.12, z0 + 0.82), 90, 0, 0.18, 0.026, 0.14, 7 + i)
    # Poly Haven lamp: brass font, cream chimney, visible flame. Scale keeps it a desk lamp.
    lx, lz = x + 0.02, z0 + 0.22
    _place(scene, MODELS / "vintage_oil_lamp", "desk_oil_lamp", (lx, top, lz), 20, 0.64)


def add_cylinder_flame(scene, mats, extras, pos) -> None:
    from dress_rooms import add_cylinder

    add_cylinder(scene, "desk_lamp_flame", 0.012, 0.045, (pos[0], pos[1], pos[2]), mats["sconce_glow"], extras)


def _stack_papers(scene, mats, name, origin, extras) -> None:
    from dress_rooms import add_box

    x, y, z = origin
    for i in range(5):
        _sheet(scene, mats, f"{name}_{i}", (0.30, 0.012, 0.23), (x, y + 0.02 + i * 0.014, z), 7 * i, extras)
    _sheet(scene, mats, f"{name}_news", (0.34, 0.008, 0.25), (x + 0.02, y + 0.10, z), -10, extras)


def _add_matches(scene, mats, extras) -> None:
    from dress_rooms import add_cylinder

    sticks = (
        (-1.70, -9.38, 20, 0.045),
        (-1.62, -9.34, 70, 0.038),
        (-1.78, -9.32, -15, 0.042),
        (-1.66, -9.44, 110, 0.030),
        (-1.74, -9.42, 40, 0.028),
    )
    for i, (x, z, yaw, length) in enumerate(sticks):
        add_cylinder(scene, f"broken_match_{i}", 0.0035, length, (x, FLOOR + 0.028, z), mats["cornice"], extras, yaw=yaw, pitch=90)


def _arch_mesh(scene, name, center, radius, thickness, depth, material, extras) -> None:
    """Half-ring fireback arch, opening toward the room."""
    from dress_rooms import transform

    positions, normals, uvs, indices = [], [], [], []
    segments = 14
    cx, cy, cz = center
    for i in range(segments + 1):
        ang = math.pi * i / segments
        for rad, zoff in ((radius, depth / 2), (radius, -depth / 2), (radius - thickness, depth / 2), (radius - thickness, -depth / 2)):
            x = cx + math.cos(ang) * rad
            y = cy + math.sin(ang) * rad
            positions.extend((x, y, cz + zoff))
            normals.extend((math.cos(ang), math.sin(ang), 0.0))
            uvs.extend((i / segments, rad))
    def vid(i, k):
        return i * 4 + k
    for i in range(segments):
        # outer face, inner face, front, back
        quads = (
            (vid(i, 0), vid(i + 1, 0), vid(i + 1, 1), vid(i, 1)),
            (vid(i, 2), vid(i, 3), vid(i + 1, 3), vid(i + 1, 2)),
            (vid(i, 0), vid(i, 2), vid(i + 1, 2), vid(i + 1, 0)),
            (vid(i, 1), vid(i + 1, 1), vid(i + 1, 3), vid(i, 3)),
        )
        for a, b, c, d in quads:
            indices.extend((a, b, c, a, c, d))
    scene.add_mesh(name, positions, normals, uvs, indices, material, extras)


def _add_hearth(scene, mats, extras) -> None:
    from dress_rooms import add_box, add_cylinder, flame_volume_arrays, transform

    cx, cz = -2.30, -9.98
    wood = mats["mantel_wood"]
    # Carved dark surround: jambs, flutes, capitals, paneled frieze, projecting shelf.
    add_box(scene, "mantel_jamb_l", (0.22, 1.22, 0.34), (cx - 0.90, FLOOR + 0.61, cz + 0.02), 0, wood, extras)
    add_box(scene, "mantel_jamb_r", (0.22, 1.22, 0.34), (cx + 0.90, FLOOR + 0.61, cz + 0.02), 0, wood, extras)
    add_box(scene, "mantel_reveal_l", (0.05, 1.05, 0.08), (cx - 0.76, FLOOR + 0.56, cz + 0.16), 0, wood, extras)
    add_box(scene, "mantel_reveal_r", (0.05, 1.05, 0.08), (cx + 0.76, FLOOR + 0.56, cz + 0.16), 0, wood, extras)
    for i, dx in enumerate((-0.05, 0.0, 0.05)):
        add_box(scene, f"mantel_flute_l_{i}", (0.018, 0.92, 0.02), (cx - 0.90 + dx, FLOOR + 0.58, cz + 0.19), 0, mats["mantel_recess"], extras)
        add_box(scene, f"mantel_flute_r_{i}", (0.018, 0.92, 0.02), (cx + 0.90 + dx, FLOOR + 0.58, cz + 0.19), 0, mats["mantel_recess"], extras)
    add_box(scene, "mantel_base_l", (0.30, 0.10, 0.38), (cx - 0.90, FLOOR + 0.05, cz + 0.02), 0, wood, extras)
    add_box(scene, "mantel_base_r", (0.30, 0.10, 0.38), (cx + 0.90, FLOOR + 0.05, cz + 0.02), 0, wood, extras)
    add_box(scene, "mantel_cap_l", (0.32, 0.08, 0.40), (cx - 0.90, FLOOR + 1.22, cz + 0.03), 0, wood, extras)
    add_box(scene, "mantel_cap_r", (0.32, 0.08, 0.40), (cx + 0.90, FLOOR + 1.22, cz + 0.03), 0, wood, extras)
    add_box(scene, "mantel_frieze", (2.08, 0.28, 0.36), (cx, FLOOR + 1.36, cz + 0.02), 0, wood, extras)
    add_box(scene, "mantel_panel", (0.62, 0.16, 0.03), (cx, FLOOR + 1.36, cz + 0.20), 0, mats["mantel_recess"], extras)
    add_box(scene, "mantel_panel_l", (0.32, 0.14, 0.025), (cx - 0.52, FLOOR + 1.36, cz + 0.20), 0, mats["mantel_recess"], extras)
    add_box(scene, "mantel_panel_r", (0.32, 0.14, 0.025), (cx + 0.52, FLOOR + 1.36, cz + 0.20), 0, mats["mantel_recess"], extras)
    add_box(scene, "mantel_shelf", (2.28, 0.07, 0.46), (cx, FLOOR + 1.54, cz + 0.06), 0, wood, extras)
    add_box(scene, "mantel_shelf_lip", (2.34, 0.025, 0.05), (cx, FLOOR + 1.50, cz + 0.28), 0, wood, extras)
    add_box(scene, "mantel_bed", (2.12, 0.035, 0.06), (cx, FLOOR + 1.22, cz + 0.20), 0, wood, extras)
    for i, dx in enumerate((-0.78, -0.52, -0.26, 0.0, 0.26, 0.52, 0.78)):
        add_box(scene, f"mantel_dentil_{i}", (0.07, 0.055, 0.045), (cx + dx, FLOOR + 1.26, cz + 0.20), 0, wood, extras)
    add_box(scene, "mantel_bracket_l", (0.08, 0.18, 0.12), (cx - 0.74, FLOOR + 1.38, cz + 0.18), 0, wood, extras)
    add_box(scene, "mantel_bracket_r", (0.08, 0.18, 0.12), (cx + 0.74, FLOOR + 1.38, cz + 0.18), 0, wood, extras)

    # Dark firebox with a readable arched brick fireback.
    add_box(scene, "fireback", (1.46, 1.16, 0.06), (cx, FLOOR + 0.60, cz - 0.02), 0, mats["hearth_black"], extras)
    add_box(scene, "fire_side_l", (0.08, 0.78, 0.30), (cx - 0.68, FLOOR + 0.42, cz + 0.06), 0, mats["tile"], extras)
    add_box(scene, "fire_side_r", (0.08, 0.78, 0.30), (cx + 0.68, FLOOR + 0.42, cz + 0.06), 0, mats["tile"], extras)
    add_box(scene, "fireback_brick", (1.22, 0.70, 0.04), (cx, FLOOR + 0.40, cz + 0.05), 0, mats["tile"], extras)
    _arch_mesh(scene, "fire_arch", (cx, FLOOR + 0.70, cz + 0.10), 0.64, 0.11, 0.12, mats["tile"], extras)
    _arch_mesh(scene, "fire_arch_lip", (cx, FLOOR + 0.70, cz + 0.16), 0.66, 0.045, 0.04, mats["hearth_black"], extras)
    add_box(scene, "hearth_slab", (1.86, 0.045, 0.64), (cx, FLOOR + 0.024, cz + 0.44), 0, mats["tile"], extras)

    # Iron coal basket, open at the front so the burning coal reads.
    add_box(scene, "grate_floor", (0.62, 0.016, 0.28), (cx, FLOOR + 0.10, cz + 0.14), 0, mats["iron"], extras)
    add_box(scene, "grate_back", (0.64, 0.16, 0.016), (cx, FLOOR + 0.18, cz + 0.02), 0, mats["iron"], extras)
    add_box(scene, "grate_side_l", (0.016, 0.16, 0.28), (cx - 0.31, FLOOR + 0.18, cz + 0.14), 0, mats["iron"], extras)
    add_box(scene, "grate_side_r", (0.016, 0.16, 0.28), (cx + 0.31, FLOOR + 0.18, cz + 0.14), 0, mats["iron"], extras)
    for i, dx in enumerate((-0.24, -0.12, 0.0, 0.12, 0.24)):
        add_box(scene, f"grate_bar_{i}", (0.012, 0.14, 0.012), (cx + dx, FLOOR + 0.16, cz + 0.28), 0, mats["iron"], extras)
        add_box(scene, f"grate_foot_{i}", (0.016, 0.08, 0.016), (cx + dx, FLOOR + 0.04, cz + 0.26), 0, mats["iron"], extras)
    # Keep the front rail below the coal so the burning bed and flame bodies stay visible.
    add_box(scene, "grate_rail", (0.66, 0.016, 0.016), (cx, FLOOR + 0.22, cz + 0.28), 0, mats["iron"], extras)
    add_box(scene, "grate_rail_low", (0.66, 0.012, 0.012), (cx, FLOOR + 0.12, cz + 0.28), 0, mats["iron"], extras)
    # Native coal mesh is nearly 1.9 m across. Scale near 0.055 makes a fist-sized lump.
    add_box(scene, "coal_bed", (0.52, 0.03, 0.22), (cx, FLOOR + 0.20, cz + 0.16), 0, mats["coal_glow"], extras)
    coals = (
        (-0.18, 0.16, 12, 0.058),
        (-0.08, 0.20, -20, 0.062),
        (0.06, 0.15, 30, 0.060),
        (0.16, 0.19, -8, 0.056),
        (0.00, 0.14, 40, 0.064),
        (-0.12, 0.22, 5, 0.054),
        (0.10, 0.22, -32, 0.052),
        (-0.20, 0.18, 18, 0.050),
        (0.02, 0.18, -6, 0.058),
        (0.18, 0.15, 22, 0.052),
        (-0.04, 0.15, 48, 0.055),
        (0.08, 0.20, -40, 0.050),
        (-0.14, 0.14, 8, 0.048),
        (0.12, 0.13, -14, 0.048),
        (-0.02, 0.23, 26, 0.046),
        (0.04, 0.16, -28, 0.052),
        (-0.10, 0.17, 14, 0.050),
        (0.14, 0.18, -18, 0.048),
    )
    for i, (dx, dz, yaw, scale) in enumerate(coals):
        _place(scene, MINT / "coal_ore_rock", f"coal_lump_{i}", (cx + dx, FLOOR + 0.20, cz + dz + 0.05), yaw, scale * 1.22, MINT_MIN_Y["coal_ore_rock"])
        if i % 2 == 0:
            add_box(scene, f"coal_ember_{i}", (0.022, 0.010, 0.016), (cx + dx, FLOOR + 0.215, cz + dz + 0.02), yaw, mats["coal_glow"], extras)
    flame_extras = {"part": "fireplace", "dressed_trim": True, "flame": True}
    flames = (
        # Nested volumes rising out of the coal, not a row of pale triangles.
        (0.00, 0.00, 0.070, 0.09, "baker_flame_inner", 1.4, 3, 0.2),
        (-0.07, 0.01, 0.058, 0.08, "baker_flame_mid", 1.8, 3, 1.1),
        (0.08, 0.00, 0.054, 0.07, "baker_flame_outer", 1.2, 3, 2.0),
        (-0.02, -0.01, 0.050, 0.08, "baker_flame_inner", 2.0, 3, 0.7),
        (0.04, 0.02, 0.046, 0.07, "baker_flame_mid", 1.6, 3, 1.6),
        (-0.11, 0.00, 0.040, 0.06, "baker_flame_outer", 1.3, 3, 2.4),
        (0.12, 0.01, 0.038, 0.06, "baker_flame_outer", 1.7, 3, 0.5),
        (-0.04, 0.01, 0.044, 0.07, "baker_flame_mid", 2.1, 3, 1.3),
        (0.02, 0.00, 0.048, 0.08, "baker_flame_inner", 1.1, 3, 1.8),
    )
    for i, (dx, dz, radius, height, mat_name, twist, lobes, seed) in enumerate(flames):
        arrays = flame_volume_arrays(radius, height, 20, twist, lobes, seed)
        positions, normals = transform(arrays[0], arrays[1], (cx + dx, FLOOR + 0.22, cz + 0.12 + dz), 8 * i, 0)
        scene.add_mesh(f"parlor_hearth_flame_{i}", positions, normals, arrays[2], arrays[3], mats[mat_name], flame_extras)

    add_cylinder(scene, "tool_stand", 0.026, 0.54, (cx + 1.14, FLOOR + 0.27, cz + 0.34), mats["iron"], extras)
    add_cylinder(scene, "poker", 0.007, 0.52, (cx + 1.10, FLOOR + 0.30, cz + 0.34), mats["brass"], extras)
    add_cylinder(scene, "tongs", 0.007, 0.48, (cx + 1.18, FLOOR + 0.28, cz + 0.36), mats["iron"], extras)
    add_box(scene, "coal_scuttle", (0.22, 0.18, 0.16), (cx + 1.36, FLOOR + 0.11, cz + 0.46), 12, mats["iron"], extras)
    add_cylinder(scene, "scuttle_handle", 0.007, 0.16, (cx + 1.36, FLOOR + 0.24, cz + 0.46), mats["iron"], extras, pitch=90)

    shelf_y = FLOOR + 1.56
    _place(scene, MINT / "gold_coin", "mantel_sovereign", (cx - 0.92, shelf_y, cz + 0.12), 0, 0.018, MINT_MIN_Y["gold_coin"], pitch=90)
    add_cylinder(scene, "mantel_pipe_stem", 0.008, 0.18, (cx - 0.70, shelf_y + 0.014, cz + 0.14), mats["cornice"], extras, yaw=80, pitch=90)
    add_cylinder(scene, "mantel_pipe_bowl", 0.022, 0.042, (cx - 0.58, shelf_y + 0.024, cz + 0.14), mats["hearth_black"], extras)
    _place(scene, MODELS / "magnifying_glass_01", "mantel_lens", (cx - 0.38, shelf_y, cz + 0.08), 0, 0.9)
    _place(scene, MINT / "paper_envelope", "mantel_letter", (cx - 0.14, shelf_y, cz + 0.10), 8, 0.078, MINT_MIN_Y["paper_envelope"], pitch=90)
    add_cylinder(scene, "mantel_seal", 0.015, 0.006, (cx - 0.14, shelf_y + 0.012, cz + 0.10), mats["wax"], extras)
    for i in range(3):
        _book_mesh(scene, mats, f"mantel_book_{i}", (cx + 0.08, shelf_y + 0.016 + i * 0.028, cz + 0.08), 0, 0, 0.026, 0.16, 0.12, 2 + i)
    _place(scene, MODELS / "mantel_clock_01", "mantel_clock", (cx + 0.42, shelf_y + 0.054, cz + 0.06), 0, 1.05)
    _place(scene, MINT / "glass_whiskey_bottle", "mantel_bottle", (cx + 0.76, shelf_y, cz + 0.10), 0, 0.072, MINT_MIN_Y["glass_whiskey_bottle"])

    for i, (dx, dy, yaw) in enumerate(((-0.55, 1.92, -6), (-0.28, 2.06, 4), (0.05, 1.90, -3), (0.32, 2.10, 7), (0.58, 1.86, -5), (-0.10, 2.22, 2))):
        _sheet(scene, mats, f"pinned_note_{i}", (0.15, 0.19, 0.006), (cx + dx, FLOOR + dy, -10.12), yaw, extras)


def _add_windows(scene, mats, extras, view) -> None:
    from dress_rooms import add_box, add_cylinder

    for i, z in enumerate((-8.55, -6.35)):
        add_box(scene, f"sash_{i}_l", (0.08, 1.62, 0.06), (3.40, 4.54, z - 0.70), 0, mats["cornice"], extras)
        add_box(scene, f"sash_{i}_r", (0.08, 1.62, 0.06), (3.40, 4.54, z + 0.70), 0, mats["cornice"], extras)
        add_box(scene, f"sash_{i}_b", (0.10, 0.06, 1.46), (3.38, 3.76, z), 0, mats["cornice"], extras)
        add_box(scene, f"sash_{i}_t", (0.08, 0.06, 1.46), (3.40, 5.32, z), 0, mats["cornice"], extras)
        add_box(scene, f"sash_{i}_meet", (0.06, 0.05, 1.40), (3.40, 4.54, z), 0, mats["cornice"], extras)
        for k, dz in enumerate((-0.34, 0.0, 0.34)):
            add_box(scene, f"sash_{i}_v{k}", (0.03, 1.50, 0.02), (3.42, 4.54, z + dz), 0, mats["cornice"], extras)
        for k, dy in enumerate((-0.36, 0.36)):
            add_box(scene, f"sash_{i}_h{k}", (0.03, 0.02, 1.36), (3.42, 4.54 + dy, z), 0, mats["cornice"], extras)
        add_box(scene, f"sash_{i}_glass", (0.008, 1.48, 1.34), (3.455, 4.54, z), 0, mats["baker_glass"], extras)
        add_box(scene, f"sill_{i}", (0.30, 0.05, 1.54), (3.28, 3.74, z), 0, mats["cornice"], extras)
        # Tied Mint drapes leave the fog view open. Stiff side boxes hid the folds.
        _place(scene, MINT / "window_curtains", f"window_curtains_{i}", (3.16, FLOOR, z), 90, (1.22, 1.32, 1.08), MINT_MIN_Y["window_curtains"])
        add_box(scene, f"valance_{i}", (0.12, 0.20, 2.05), (3.18, 5.72, z), 0, mats["curtain"], extras)
        add_cylinder(scene, f"tie_{i}_l", 0.018, 0.06, (3.14, 4.22, z - 0.78), mats["brass"], extras, pitch=90)
        add_cylinder(scene, f"tie_{i}_r", 0.018, 0.06, (3.14, 4.22, z + 0.78), mats["brass"], extras, pitch=90)
        add_cylinder(scene, f"tassel_{i}_l", 0.012, 0.10, (3.14, 4.08, z - 0.78), mats["brass"], extras)
        add_cylinder(scene, f"tassel_{i}_r", 0.012, 0.10, (3.14, 4.08, z + 0.78), mats["brass"], extras)

    # Painted fog street sits close enough to read through both sashes.
    _add_view_card(scene, mats, view)
    add_box(scene, "fog_veil_a", (0.02, 3.2, 6.4), (4.15, 4.55, -7.3), 0, mats["fog_veil"], view)
    add_box(scene, "fog_roof_line", (0.55, 0.08, 5.6), (4.95, 4.55, -7.30), 0, mats["fog_roof"], view)
    for i, z in enumerate((-8.85, -7.35, -5.85)):
        _place(scene, MINT / "brick_chimney", f"fog_chimney_{i}", (4.95, 4.58, z), 0, 0.28, MINT_MIN_Y["brick_chimney"])
    # Native lamp is 1.9 m. Scale 0.62 puts the lantern in the sash instead of filling it.
    _place(scene, MINT / "victorian_street_lamp", "fog_street_lamp", (4.72, 3.28, -6.38), 90, 0.62, MINT_MIN_Y["victorian_street_lamp"])
    add_box(scene, "fog_lamp_glow", (0.08, 0.10, 0.08), (4.72, 4.28, -6.38), 0, mats["sconce_glow"], view)


def _add_view_card(scene, mats, extras) -> None:
    """One fog-street painting mapped edge to edge, facing the windows."""
    x = 5.55
    y0, y1 = 3.05, 6.15
    z0, z1 = -10.20, -4.35
    corners = ((x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1))
    uvs = ((0, 1), (1, 1), (1, 0), (0, 0))
    positions, normals, uv, indices = [], [], [], []
    for corner, tex in zip(corners, uvs):
        positions.extend(corner)
        normals.extend((-1, 0, 0))
        uv.extend(tex)
    indices.extend((0, 1, 2, 0, 2, 3))
    scene.add_mesh("fog_street_card", positions, normals, uv, indices, mats["fog_street"], extras)


def _add_sconce(scene, mats, extras, name, pos, yaw) -> None:
    from dress_rooms import add_box, add_cylinder

    x, y, z = pos
    # Brass plate, arm, glass chimney, and flame. The Mint sconce is an industrial shade.
    if yaw == 90:
        add_box(scene, f"{name}_plate", (0.035, 0.22, 0.12), (x, y, z), 0, mats["brass"], extras)
        add_cylinder(scene, f"{name}_arm", 0.016, 0.22, (x + 0.12, y - 0.02, z), mats["brass"], extras, pitch=90)
        fx, fz = x + 0.24, z
    else:
        add_box(scene, f"{name}_plate", (0.14, 0.26, 0.04), (x, y, z), 0, mats["brass"], extras)
        add_cylinder(scene, f"{name}_arm", 0.016, 0.22, (x, y - 0.02, z + 0.12), mats["brass"], extras, yaw=90, pitch=90)
        fx, fz = x, z + 0.26
    add_cylinder(scene, f"{name}_cup", 0.062, 0.07, (fx, y - 0.02, fz), mats["brass"], extras)
    add_cylinder(scene, f"{name}_chimney", 0.052, 0.32, (fx, y + 0.16, fz), mats["glass_chimney"], extras)
    add_cylinder(scene, f"{name}_flame", 0.018, 0.10, (fx, y + 0.08, fz), mats["sconce_glow"], extras)
    add_cylinder(scene, f"{name}_flame_core", 0.009, 0.06, (fx, y + 0.09, fz), mats["baker_flame_inner"], extras)


def _add_lights(scene) -> None:
    lights = (
        ("light_parlor_fire", (-2.30, 3.42, -9.40), [1.0, 0.50, 0.18], 2.05, 5.2),
        ("light_parlor_sconce_l", (-3.02, 4.72, -9.78), [1.0, 0.76, 0.40], 1.85, 4.4),
        ("light_parlor_sconce_r", (-0.96, 4.72, -9.78), [1.0, 0.76, 0.40], 1.85, 4.4),
        ("light_parlor_desk", (2.90, 4.08, -6.32), [1.0, 0.78, 0.42], 1.70, 3.4),
        ("light_parlor_window", (2.72, 4.55, -7.45), [0.70, 0.78, 0.90], 1.35, 4.8),
        ("light_parlor_street", (4.72, 4.28, -6.38), [1.0, 0.72, 0.34], 0.62, 2.4),
        ("light_parlor_fill", (0.05, 4.70, -7.40), [0.86, 0.82, 0.76], 0.78, 6.6),
        ("light_parlor_seat", (0.20, 3.85, -8.20), [0.94, 0.82, 0.66], 0.62, 4.0),
    )
    for name, pos, color, intensity, distance in lights:
        scene.add_empty(
            name,
            pos,
            {
                "kind": "light",
                "light_kind": "window",
                "intensity": intensity,
                "distance": distance,
                "color": color,
                "part": "light",
            },
        )
