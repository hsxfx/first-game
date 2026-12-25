"""Whole-room dress for the 221B Baker Street sitting room.

Collision, marker ids, and marker positions stay in the layout JSON.
This pass replaces the parlor shell finishes and furniture together.
"""

from __future__ import annotations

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
}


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
        (1, 1, 1),
        texture=scene.texture(wall / "wallpaper_olive.jpg"),
        normal=scene.texture(wall / "wallpaper_nor.jpg"),
        rough_tex=scene.texture(wall / "wallpaper_rough.jpg"),
        roughness=1,
        double_sided=True,
    )
    mats["parlor_floor"] = scene.material_pbr(
        "parlor_floor",
        (0.62, 0.52, 0.42),
        texture=scene.texture(ROOT / "assets/third_party/polyhaven/textures/dark_wooden_planks/diff.jpg"),
        normal=scene.texture(ROOT / "assets/third_party/polyhaven/textures/dark_wooden_planks/nor.jpg"),
        rough_tex=scene.texture(ROOT / "assets/third_party/polyhaven/textures/dark_wooden_planks/rough.jpg"),
        roughness=1,
        double_sided=True,
    )
    mats["ceiling_dark"] = scene.material_pbr("ceiling_dark", (0.16, 0.13, 0.11), roughness=0.92, double_sided=True)
    mats["cornice"] = scene.material_pbr(
        "cornice",
        (0.22, 0.14, 0.09),
        texture=scene.texture(ROOT / "assets/third_party/polyhaven/textures/oak_wood_planks/diff.jpg"),
        roughness=0.7,
        double_sided=True,
    )
    mats["rug"] = scene.material_pbr(
        "rug",
        (1, 1, 1),
        texture=scene.texture(wall / "rug_pattern.jpg"),
        roughness=0.92,
        double_sided=True,
    )
    mats["curtain"] = scene.material_pbr(
        "curtain",
        (1, 1, 1),
        texture=scene.texture(wall / "curtain.jpg"),
        roughness=0.88,
        double_sided=True,
    )
    mats["plaid"] = scene.material_pbr(
        "plaid",
        (1, 1, 1),
        texture=scene.texture(wall / "plaid.jpg"),
        roughness=0.9,
        double_sided=True,
    )
    mats["fog"] = scene.material_pbr("fog", (0.48, 0.54, 0.58), roughness=1, emissive=(0.10, 0.12, 0.14), double_sided=True)
    mats["fog_brick"] = scene.material_pbr("fog_brick", (0.28, 0.24, 0.22), roughness=0.95, double_sided=True)
    mats["lit_pane"] = scene.material_pbr("lit_pane", (0.85, 0.62, 0.32), roughness=0.4, emissive=(0.45, 0.28, 0.08), double_sided=True)
    mats["amber"] = scene.material_pbr("amber", (0.72, 0.38, 0.08), roughness=0.18, alpha=0.72, emissive=(0.18, 0.07, 0.01))
    mats["tube_glass"] = scene.material_pbr("tube_glass", (0.75, 0.82, 0.78), roughness=0.08, alpha=0.28)
    mats["wax"] = scene.material_pbr("wax", (0.55, 0.08, 0.06), roughness=0.45, double_sided=True)
    mats["gold"] = scene.material_pbr("gold", (0.83, 0.64, 0.22), metallic=0.85, roughness=0.28, double_sided=True)
    mats["coal_glow"] = scene.material_pbr("coal_glow", (0.35, 0.12, 0.04), roughness=0.7, emissive=(0.55, 0.16, 0.03), double_sided=True)
    mats["sconce_glow"] = scene.material_pbr("sconce_glow", (1.0, 0.78, 0.42), roughness=0.35, emissive=(0.7, 0.42, 0.12), double_sided=True)
    mats["tile"] = scene.material_pbr("tile", (0.42, 0.28, 0.22), roughness=0.7, double_sided=True)
    mats["hearth_black"] = scene.material_pbr("hearth_black", (0.07, 0.05, 0.04), roughness=0.92, double_sided=True)


def _place(scene, folder: Path, name: str, pos, yaw: float, scale, min_y: float = 0.0) -> None:
    from dress_rooms import append_gltf

    if isinstance(scale, (int, float)):
        scale = (scale, scale, scale)
    y = pos[1] - min_y * scale[1]
    append_gltf(scene, folder, name, (pos[0], y, pos[2]), yaw, scale)


def _books(scene, name, ids, pos, yaw, scale=0.9, lean=0, flat=False) -> None:
    from dress_rooms import place_books

    place_books(
        scene,
        {"books": ids, "name": name, "pos": pos, "yaw": yaw, "gap": 0.003, "lean": lean, "scale": scale, "flat": flat},
    )


def _shelf_row(scene, name, origin, yaw, count, scale=0.92, lean=2) -> None:
    ids = tuple((i * 3 + 1) % 20 for i in range(count))
    _books(scene, name, ids, origin, yaw, scale=scale, lean=lean)


def add_baker_street_room(scene, layout, mats) -> None:
    from dress_rooms import add_box, add_cylinder, add_hearth_flames

    extras = {"part": "parlor_dress", "dressed_trim": True}
    view = {"part": "window_view", "dressed_trim": True}

    # East wall is a solid collision slab. Draw a wallpaper wall with two sash openings.
    add_box(scene, "parlor_east_below", (0.10, 0.88, 6.04), (3.47, FLOOR + 0.44, -7.20), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_east_above", (0.10, 0.78, 6.04), (3.47, 5.71, -7.20), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_east_pier_n", (0.10, 1.52, 1.15), (3.47, 4.54, -5.05), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_east_mullion", (0.10, 1.52, 0.42), (3.47, 4.54, -7.20), 0, mats["wallpaper"], extras)
    add_box(scene, "parlor_east_pier_s", (0.10, 1.52, 1.15), (3.47, 4.54, -9.35), 0, mats["wallpaper"], extras)

    # Cornice, skirting, and the patterned rug.
    for name, size, pos in (
        ("cornice_west", (0.10, 0.12, 6.10), (-3.46, 6.02, -7.20)),
        ("cornice_east", (0.10, 0.12, 6.10), (3.46, 6.02, -7.20)),
        ("cornice_back", (6.90, 0.12, 0.10), (0.0, 6.02, -10.16)),
        ("cornice_front", (6.90, 0.12, 0.10), (0.0, 6.02, -4.22)),
        ("skirt_west", (0.06, 0.12, 6.04), (-3.48, FLOOR + 0.06, -7.20)),
        ("skirt_east", (0.06, 0.12, 6.04), (3.48, FLOOR + 0.06, -7.20)),
        ("skirt_back", (6.90, 0.12, 0.06), (0.0, FLOOR + 0.06, -10.16)),
        ("skirt_front_l", (2.50, 0.12, 0.06), (-2.25, FLOOR + 0.06, -4.22)),
        ("skirt_front_r", (2.10, 0.12, 0.06), (2.45, FLOOR + 0.06, -4.22)),
    ):
        add_box(scene, name, size, pos, 0, mats["cornice"], extras)
    add_box(scene, "parlor_rug", (5.2, 0.025, 4.4), (-0.25, FLOOR + 0.018, -8.05), 0, mats["rug"], extras)

    _add_windows(scene, mats, extras, view)
    _add_hearth(scene, mats, extras)
    add_hearth_flames(scene, mats, "parlor_hearth", (-2.30, -9.78), FLOOR + 0.22, 1.35, 0.0)

    # Bookcases: left wall and back wall, packed.
    shelf_scale = 1.12
    _place(scene, MODELS / "wooden_bookshelf_worn", "left_bookcase", (-3.18, FLOOR, -6.55), 90, shelf_scale)
    _place(scene, MODELS / "wooden_bookshelf_worn", "back_bookcase", (0.55, FLOOR, -9.88), 0, shelf_scale)
    shelf_ys = (0.12, 0.42, 0.72, 1.05, 1.42, 1.78)
    for i, sy in enumerate(shelf_ys):
        _shelf_row(scene, f"left_books_{i}", (-2.98, FLOOR + sy * shelf_scale, -5.88), 90, 32, scale=0.98, lean=3 if i % 2 else -2)
        _shelf_row(scene, f"back_books_{i}", (-0.18, FLOOR + sy * shelf_scale, -9.62), 0, 32, scale=0.98, lean=-3 if i % 2 else 2)
    _books(scene, "back_top_papers", (4, 9, 14), (-0.15, FLOOR + 2.05 * shelf_scale, -9.70), 8, scale=1.05, flat=True)
    add_box(scene, "back_case_box", (0.28, 0.16, 0.20), (0.85, FLOOR + 2.12 * shelf_scale, -9.78), 8, mats["cornice"], extras)
    add_box(scene, "hanging_plan", (0.02, 0.34, 0.42), (0.15, FLOOR + 1.22, -9.58), 0, mats["paper"], extras)
    add_box(scene, "wall_picture", (0.02, 0.28, 0.22), (1.55, 4.55, -10.14), 0, mats["cornice"], extras)
    add_box(scene, "wall_note_a", (0.01, 0.16, 0.12), (1.78, 4.72, -10.14), 6, mats["paper"], extras)
    add_box(scene, "wall_note_b", (0.01, 0.14, 0.11), (1.92, 4.48, -10.14), -8, mats["paper"], extras)

    # Seating. Wing chair is Charlotte's hearth seat. Center chair keeps the plaid throw.
    _place(
        scene,
        MINT / "wingback_armchair",
        "hearth_wing_chair",
        (-1.28, FLOOR, -9.28),
        90,
        0.62,
        MINT_MIN_Y["wingback_armchair"],
    )
    _place(
        scene,
        MINT / "leather_armchair",
        "center_armchair",
        (0.42, FLOOR, -8.95),
        200,
        0.62,
        MINT_MIN_Y["leather_armchair"],
    )
    add_box(scene, "plaid_throw", (0.42, 0.04, 0.55), (0.28, FLOOR + 0.48, -8.78), 200, mats["plaid"], extras)
    _place(scene, MODELS / "sofa_02", "parlor_sofa", (1.85, FLOOR, -8.85), 0, (1.0, 1.0, 1.0))
    _stack_papers(scene, mats, "hearth_papers", (-2.05, FLOOR, -8.72), extras)
    _stack_papers(scene, mats, "sofa_newspapers", (1.15, FLOOR, -8.15), extras)
    _books(scene, "chair_floor_books", (2, 6, 11, 16), (0.95, FLOOR + 0.02, -9.55), 12, scale=1.05, flat=True)

    # Violin table and a separate delivery table for the three wax-sealed tubes.
    table_scale = (0.78, 0.82, 0.78)
    _place(scene, MODELS / "round_wooden_table_02", "violin_table", (1.15, FLOOR, -7.95), 15, table_scale)
    violin_top = FLOOR + 0.746 * table_scale[1]
    _place(scene, GRAB3D / "violin", "parlor_violin", (1.12, violin_top + 0.01, -7.92), 70, 0.92)
    delivery_scale = (0.72, 0.68, 0.72)
    _place(scene, MODELS / "round_wooden_table_02", "delivery_table", (-0.22, FLOOR, -8.42), 0, delivery_scale)
    delivery_top = FLOOR + 0.746 * delivery_scale[1]
    for i, dx in enumerate((-0.10, 0.0, 0.10)):
        add_cylinder(scene, f"delivery_tube_{i}", 0.018, 0.11, (-0.22 + dx, delivery_top + 0.055, -8.42), mats["tube_glass"], extras)
        add_cylinder(scene, f"delivery_amber_{i}", 0.013, 0.07, (-0.22 + dx, delivery_top + 0.045, -8.42), mats["amber"], extras)
        add_cylinder(scene, f"delivery_wax_{i}", 0.020, 0.012, (-0.22 + dx, delivery_top + 0.112, -8.42), mats["wax"], extras)
    _place(scene, GENERATED, "cold_tea", (-0.38, delivery_top, -8.28), 20, 1.0)

    # Writing desk in front of the right window.
    desk_scale = 0.78
    desk_yaw = 90
    _place(scene, MINT / "writing_desk", "writing_desk", (2.95, FLOOR, -6.55), desk_yaw, desk_scale, MINT_MIN_Y["writing_desk"])
    desk_top = 4.015
    _place(scene, MODELS / "dining_chair_02", "desk_chair", (2.22, FLOOR, -6.55), 90, 1.0)
    _dress_desk(scene, mats, extras, desk_top)

    # Window sill books on the left sash.
    _books(scene, "sill_books", (3, 8, 13), (3.28, FLOOR + 0.90, -8.55), 90, scale=0.85, flat=True)

    _add_matches(scene, mats, extras)
    _add_sconce(scene, mats, extras, "sconce_left", (-3.42, FLOOR + 1.68, -8.55), 90)
    _add_sconce(scene, mats, extras, "sconce_right", (-1.15, FLOOR + 1.68, -10.12), 0)
    _add_lights(scene)


def _stack_papers(scene, mats, name, origin, extras) -> None:
    from dress_rooms import add_box

    x, y, z = origin
    for i in range(5):
        add_box(scene, f"{name}_{i}", (0.28, 0.018, 0.22), (x, y + 0.02 + i * 0.02, z), 8 * i, mats["paper"], extras)
    add_box(scene, f"{name}_news", (0.32, 0.012, 0.24), (x + 0.02, y + 0.13, z), -12, mats["paper"], extras)


def _add_matches(scene, mats, extras) -> None:
    from dress_rooms import add_cylinder

    sticks = (
        (-1.62, -9.42, 20, 0.045),
        (-1.55, -9.38, 70, 0.038),
        (-1.70, -9.36, -15, 0.042),
        (-1.58, -9.48, 110, 0.030),
        (-1.66, -9.46, 40, 0.028),
    )
    for i, (x, z, yaw, length) in enumerate(sticks):
        add_cylinder(scene, f"broken_match_{i}", 0.004, length, (x, FLOOR + 0.03, z), mats["cornice"], extras, yaw=yaw, pitch=90)


def _dress_desk(scene, mats, extras, top: float) -> None:
    from dress_rooms import add_box, add_cylinder

    # Desk long axis runs along Z after yaw 90. Local left-to-right is along Z.
    z0 = -6.55
    x = 2.92
    _books(scene, "desk_books", (1, 5, 9), (x - 0.08, top, z0 - 0.42), 90, scale=0.95)
    _books(scene, "desk_flat_book", (12,), (x + 0.02, top, z0 - 0.28), 100, scale=1.0, flat=True)
    add_cylinder(scene, "desk_ink_bottle", 0.018, 0.05, (x - 0.06, top + 0.025, z0 - 0.12), mats["tube_glass"], extras)
    add_box(scene, "desk_notebook", (0.16, 0.012, 0.22), (x + 0.02, top + 0.01, z0 + 0.02), 8, mats["paper"], extras)
    add_box(scene, "desk_pen", (0.01, 0.008, 0.12), (x + 0.04, top + 0.02, z0 + 0.02), 20, mats["cornice"], extras)
    # Amber tube rack.
    add_box(scene, "tube_rack", (0.08, 0.02, 0.28), (x - 0.02, top + 0.02, z0 + 0.28), 0, mats["cornice"], extras)
    for i, dz in enumerate((-0.09, -0.03, 0.03, 0.09)):
        add_cylinder(scene, f"desk_tube_{i}", 0.014, 0.09, (x - 0.02, top + 0.07, z0 + 0.28 + dz), mats["tube_glass"], extras)
        add_cylinder(scene, f"desk_amber_{i}", 0.010, 0.055, (x - 0.02, top + 0.06, z0 + 0.28 + dz), mats["amber"], extras)
    add_cylinder(scene, "desk_cork_bottle", 0.016, 0.07, (x + 0.08, top + 0.035, z0 + 0.30), mats["amber"], extras)
    add_box(scene, "desk_inkwell", (0.045, 0.035, 0.045), (x + 0.06, top + 0.02, z0 + 0.46), 0, mats["tube_glass"], extras)
    add_cylinder(scene, "desk_quill", 0.004, 0.12, (x + 0.06, top + 0.09, z0 + 0.46), mats["paper"], extras, pitch=18)
    add_cylinder(scene, "desk_ink_dark", 0.016, 0.04, (x - 0.08, top + 0.02, z0 + 0.48), mats["cornice"], extras)
    add_box(scene, "desk_papers", (0.18, 0.01, 0.24), (x + 0.04, top + 0.012, z0 + 0.62), -6, mats["paper"], extras)
    _books(scene, "desk_end_books", (2, 7, 15), (x - 0.06, top, z0 + 0.78), 90, scale=0.9)
    from dress_rooms import MODELS as PH

    _place(scene, PH / "vintage_oil_lamp", "desk_oil_lamp", (x - 0.02, top, z0 + 0.48), 0, 0.62)


def _add_hearth(scene, mats, extras) -> None:
    from dress_rooms import add_box, add_cylinder

    cx, cz = -2.30, -9.95
    # Carved surround, arched tile fireback, coal grate, hearth slab.
    add_box(scene, "mantel_jamb_l", (0.16, 1.22, 0.28), (cx - 0.82, FLOOR + 0.61, cz), 0, mats["cornice"], extras)
    add_box(scene, "mantel_jamb_r", (0.16, 1.22, 0.28), (cx + 0.82, FLOOR + 0.61, cz), 0, mats["cornice"], extras)
    add_box(scene, "mantel_frieze", (1.92, 0.22, 0.30), (cx, FLOOR + 1.28, cz), 0, mats["cornice"], extras)
    add_box(scene, "mantel_shelf", (2.10, 0.08, 0.40), (cx, FLOOR + 1.42, cz + 0.02), 0, mats["cornice"], extras)
    add_box(scene, "fireback", (1.28, 1.02, 0.08), (cx, FLOOR + 0.64, cz - 0.02), 0, mats["hearth_black"], extras)
    add_box(scene, "fire_arch", (1.05, 0.18, 0.10), (cx, FLOOR + 1.12, cz - 0.04), 0, mats["brick"], extras)
    add_box(scene, "hearth_slab", (1.70, 0.05, 0.55), (cx, FLOOR + 0.03, cz + 0.38), 0, mats["stone"], extras)
    add_box(scene, "coal_grate", (0.78, 0.08, 0.32), (cx, FLOOR + 0.16, cz + 0.08), 0, mats["metal"], extras)
    for i, dx in enumerate((-0.22, -0.08, 0.06, 0.20)):
        add_box(scene, f"coal_lump_{i}", (0.10, 0.07, 0.08), (cx + dx, FLOOR + 0.22, cz + 0.06), 15 * i, mats["coal"], extras)
    # Fire tools and scuttle to the right of the opening.
    add_cylinder(scene, "tool_stand", 0.03, 0.55, (cx + 1.05, FLOOR + 0.28, cz + 0.28), mats["metal"], extras)
    add_cylinder(scene, "poker", 0.008, 0.52, (cx + 1.02, FLOOR + 0.30, cz + 0.28), mats["brass"], extras)
    add_cylinder(scene, "tongs", 0.008, 0.48, (cx + 1.08, FLOOR + 0.28, cz + 0.30), mats["metal"], extras)
    add_box(scene, "coal_scuttle", (0.22, 0.20, 0.18), (cx + 1.22, FLOOR + 0.12, cz + 0.42), 12, mats["metal"], extras)

    shelf_y = FLOOR + 1.48
    # Mantel, left to right: sovereign, pipe, lens, wax letter, books, clock, bottle.
    add_cylinder(scene, "mantel_sovereign", 0.018, 0.004, (cx - 0.88, shelf_y, cz + 0.08), mats["gold"], extras)
    add_cylinder(scene, "mantel_pipe_stem", 0.006, 0.12, (cx - 0.68, shelf_y + 0.01, cz + 0.10), mats["cornice"], extras, yaw=80, pitch=90)
    add_cylinder(scene, "mantel_pipe_bowl", 0.016, 0.03, (cx - 0.60, shelf_y + 0.02, cz + 0.10), mats["cornice"], extras)
    _place(scene, MODELS / "magnifying_glass_01", "mantel_lens", (cx - 0.38, shelf_y, cz + 0.06), 0, 0.85)
    add_box(scene, "mantel_letter", (0.14, 0.01, 0.10), (cx - 0.16, shelf_y + 0.008, cz + 0.08), 8, mats["paper"], extras)
    add_cylinder(scene, "mantel_seal", 0.016, 0.006, (cx - 0.16, shelf_y + 0.016, cz + 0.08), mats["wax"], extras)
    _books(scene, "mantel_books", (4, 10), (cx + 0.02, shelf_y, cz + 0.02), 0, scale=0.72)
    _place(scene, MODELS / "mantel_clock_01", "mantel_clock", (cx + 0.38, shelf_y + 0.054, cz + 0.04), 0, 1.0)
    add_cylinder(scene, "mantel_bottle", 0.022, 0.10, (cx + 0.72, shelf_y + 0.05, cz + 0.08), mats["tube_glass"], extras)

    # Pinned papers, no invented writing.
    for i, (dx, dy, yaw) in enumerate(((-0.55, 1.85, -6), (-0.28, 1.98, 4), (0.05, 1.82, -3), (0.32, 2.02, 7), (0.58, 1.78, -5), (-0.10, 2.15, 2))):
        add_box(scene, f"pinned_note_{i}", (0.12, 0.16, 0.008), (cx + dx, FLOOR + dy, -10.14), yaw, mats["paper"], extras)


def _add_windows(scene, mats, extras, view) -> None:
    from dress_rooms import add_box, add_cylinder

    for i, z in enumerate((-8.55, -6.35)):
        # Frame, muntins, deep sill.
        add_box(scene, f"sash_{i}_l", (0.08, 1.58, 0.06), (3.42, 4.54, z - 0.68), 0, mats["cornice"], extras)
        add_box(scene, f"sash_{i}_r", (0.08, 1.58, 0.06), (3.42, 4.54, z + 0.68), 0, mats["cornice"], extras)
        add_box(scene, f"sash_{i}_b", (0.10, 0.06, 1.42), (3.40, 3.78, z), 0, mats["cornice"], extras)
        add_box(scene, f"sash_{i}_t", (0.08, 0.06, 1.42), (3.42, 5.30, z), 0, mats["cornice"], extras)
        add_box(scene, f"sash_{i}_meet", (0.06, 0.05, 1.36), (3.42, 4.54, z), 0, mats["cornice"], extras)
        for k, dz in enumerate((-0.34, 0.0, 0.34)):
            add_box(scene, f"sash_{i}_v{k}", (0.04, 1.46, 0.025), (3.43, 4.54, z + dz), 0, mats["cornice"], extras)
        for k, dy in enumerate((-0.36, 0.36)):
            add_box(scene, f"sash_{i}_h{k}", (0.04, 0.025, 1.32), (3.43, 4.54 + dy, z), 0, mats["cornice"], extras)
        add_box(scene, f"sash_{i}_glass", (0.02, 1.46, 1.32), (3.46, 4.54, z), 0, mats["window_glass"], extras)
        add_box(scene, f"sill_{i}", (0.28, 0.05, 1.50), (3.32, 3.76, z), 0, mats["cornice"], extras)
        # Tied-back curtains and a swagged valance.
        add_box(scene, f"curtain_{i}_l", (0.14, 2.35, 0.36), (3.22, 4.48, z - 0.88), 0, mats["curtain"], extras)
        add_box(scene, f"curtain_{i}_r", (0.14, 2.35, 0.36), (3.22, 4.48, z + 0.88), 0, mats["curtain"], extras)
        add_box(scene, f"valance_{i}", (0.16, 0.34, 2.05), (3.24, 5.62, z), 0, mats["curtain"], extras)
        add_box(scene, f"swag_{i}", (0.12, 0.22, 1.15), (3.20, 5.42, z), 0, mats["curtain"], extras)
        add_cylinder(scene, f"tie_{i}_l", 0.025, 0.04, (3.22, 4.15, z - 0.78), mats["brass"], extras, pitch=90)
        add_cylinder(scene, f"tie_{i}_r", 0.025, 0.04, (3.22, 4.15, z + 0.78), mats["brass"], extras, pitch=90)

    # Fog street outside the east wall: roofs, chimneys, lit panes, one gas lamp.
    add_box(scene, "fog_backdrop", (0.08, 5.2, 9.0), (7.6, 4.5, -7.3), 0, mats["fog"], view)
    add_box(scene, "fog_roof", (1.6, 0.16, 6.6), (5.9, 3.85, -7.3), 0, mats["fog_brick"], view)
    add_box(scene, "fog_wall", (0.18, 2.6, 6.4), (6.7, 2.7, -7.3), 0, mats["fog_brick"], view)
    for i, z in enumerate((-9.1, -7.5, -5.9)):
        add_box(scene, f"fog_chimney_{i}", (0.38, 1.05, 0.38), (6.05, 4.45, z), 0, mats["soot"], view)
        add_box(scene, f"fog_pot_{i}a", (0.14, 0.28, 0.14), (5.96, 5.05, z - 0.08), 0, mats["soot"], view)
        add_box(scene, f"fog_pot_{i}b", (0.14, 0.28, 0.14), (6.14, 5.05, z + 0.08), 0, mats["soot"], view)
    add_box(scene, "fog_window_a", (0.05, 0.48, 0.36), (6.58, 3.35, -8.2), 0, mats["lit_pane"], view)
    add_box(scene, "fog_window_b", (0.05, 0.48, 0.36), (6.58, 3.35, -6.2), 0, mats["lit_pane"], view)
    _place(scene, MODELS / "street_lamp_01", "fog_street_lamp", (5.15, 1.55, -6.45), 90, 0.78)
    add_box(scene, "fog_lamp_glow", (0.16, 0.22, 0.16), (5.15, 4.55, -6.45), 0, mats["sconce_glow"], view)


def _add_sconce(scene, mats, extras, name, pos, yaw) -> None:
    from dress_rooms import add_box, add_cylinder

    x, y, z = pos
    add_box(scene, f"{name}_plate", (0.04, 0.16, 0.10), (x, y, z), yaw, mats["brass"], extras)
    add_cylinder(scene, f"{name}_cup", 0.035, 0.05, (x + (0.08 if yaw == 90 else 0), y - 0.02, z + (0.0 if yaw == 90 else 0.08)), mats["brass"], extras)
    add_cylinder(scene, f"{name}_chimney", 0.045, 0.18, (x + (0.10 if yaw == 90 else 0), y + 0.08, z + (0.0 if yaw == 90 else 0.10)), mats["tube_glass"], extras)
    add_box(scene, f"{name}_flame", (0.035, 0.08, 0.035), (x + (0.10 if yaw == 90 else 0), y + 0.05, z + (0.0 if yaw == 90 else 0.10)), 0, mats["sconce_glow"], extras)


def _add_lights(scene) -> None:
    lights = (
        ("light_parlor_fire", (-2.30, 3.45, -9.70), [1.0, 0.55, 0.22], 0.85, 6.5),
        ("light_parlor_sconce_l", (-3.20, 4.62, -8.55), [1.0, 0.78, 0.42], 0.7, 4.5),
        ("light_parlor_sconce_r", (-1.15, 4.62, -9.95), [1.0, 0.78, 0.42], 0.7, 4.5),
        ("light_parlor_desk", (2.85, 3.85, -6.05), [1.0, 0.82, 0.48], 0.75, 4.2),
        ("light_parlor_window", (3.10, 4.70, -7.40), [0.72, 0.80, 0.88], 0.8, 6.0),
        ("light_parlor_street", (5.70, 4.35, -6.55), [1.0, 0.72, 0.35], 0.55, 5.0),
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
