"""Simple original props that make each route blockout readable.

Props stay off the spawn and stand anchors. Geometry is boxes and cylinders only.
"""

from __future__ import annotations


def box(mid, size, pos, color, role="prop"):
    return {"id": mid, "kind": "box", "size": size, "position": pos, "color": color, "role": role}


def cylinder(mid, radius, height, pos, color, role="prop"):
    return {
        "id": mid,
        "kind": "cylinder",
        "radius": radius,
        "height": height,
        "size": [radius * 2, height, radius * 2],
        "position": pos,
        "color": color,
        "role": role,
    }


def _indoor(prefix, items):
    return items


# slug -> extra modules. Positions are chosen for the matching template.
PROPS = {
    "whitechapel_apothecary_cellar": [
        box("ledger_shelf", [1.4, 1.2, 0.28], [2.2, 0.7, -1.8], "wood"),
        box("account_book", [0.28, 0.04, 0.36], [0.3, 0.76, -0.4], "paper"),
        cylinder("coal_brazier", 0.28, 0.46, [-1.8, 0.23, -1.6], "iron"),
        box("iron_bolt_bar", [1.0, 0.08, 0.08], [0.0, 1.4, 2.42], "iron"),
        box("herb_jar", [0.16, 0.28, 0.16], [2.0, 1.4, -1.8], "glass"),
    ],
    "shadwell_tea_shed": [
        box("tea_stall", [1.6, 1.0, 1.1], [2.2, 0.55, 2.4], "wood"),
        cylinder("tea_urn", 0.16, 0.32, [2.2, 1.2, 2.4], "iron"),
        box("oilcloth_bale", [0.9, 0.5, 0.6], [-1.4, 0.3, 0.2], "cloth"),
        box("yard_cart", [1.4, 0.7, 0.8], [2.4, 0.4, -0.4], "wood"),
    ],
    "st_pancras_coal_shed": [
        box("coal_heap", [1.6, 0.7, 1.2], [2.3, 0.4, 0.2], "slate"),
        box("coal_sack", [0.5, 0.55, 0.4], [1.6, 0.32, 1.6], "cloth"),
        cylinder("shovel", 0.03, 1.1, [1.2, 0.55, 0.4], "wood"),
        box("ticket_board", [0.8, 0.6, 0.06], [-2.1, 1.4, 2.2], "paper"),
    ],
    "baker_alley_tea_shed": [
        box("tea_bench", [1.2, 0.45, 0.4], [1.3, 0.28, -3.2], "wood"),
        cylinder("tea_pot", 0.1, 0.16, [1.3, 0.58, -3.2], "iron"),
        box("telegraph_porch", [1.2, 2.2, 0.16], [-1.9, 1.1, 3.4], "wood"),
        box("wire_box", [0.4, 0.3, 0.3], [-1.5, 1.3, 3.2], "iron"),
    ],
    "black_anchor_yard": [
        box("brick_kiln", [1.4, 1.6, 1.2], [2.4, 0.85, 2.6], "brick"),
        box("sealed_crate", [0.7, 0.6, 0.7], [-0.6, 0.35, 0.4], "wood"),
        box("coal_chute", [0.5, 0.2, 1.6], [2.6, 0.3, -1.4], "iron"),
        cylinder("anchor", 0.18, 0.7, [-2.4, 0.4, -2.2], "iron"),
    ],
    "chandler_boat_shop": [
        box("chandler_counter", [1.8, 0.9, 0.5], [1.6, 0.5, 1.6], "wood"),
        cylinder("rope_coil", 0.28, 0.18, [-1.8, 0.12, 1.5], "cloth"),
        box("boat_hull", [1.8, 0.4, 0.6], [1.4, 0.25, -1.6], "wood"),
        cylinder("oar", 0.03, 1.6, [-2.2, 0.8, 0.2], "wood"),
    ],
    "clocktower_street_countinghouse": [
        box("counting_counter", [2.0, 1.0, 0.5], [0.0, 0.55, 1.7], "wood"),
        box("ledger_stack", [0.4, 0.16, 0.3], [0.4, 1.12, 1.7], "paper"),
        box("gallery_rail", [2.4, 0.08, 0.08], [0.0, 2.2, -1.8], "iron"),
        cylinder("clock_face", 0.28, 0.06, [2.2, 2.1, -2.4], "paper"),
    ],
    "whitehall_south_telegraph": [
        box("telegraph_desk", [1.4, 0.75, 0.6], [-1.5, 0.42, 1.5], "wood"),
        box("telegraph_key", [0.18, 0.08, 0.12], [-1.5, 0.84, 1.5], "iron"),
        cylinder("wire_spool", 0.12, 0.16, [-0.9, 0.88, 1.5], "wood"),
        box("pigeonholes", [1.2, 1.1, 0.22], [2.2, 1.3, -1.8], "wood"),
        box("cipher_slip", [0.22, 0.02, 0.3], [-1.3, 0.82, 1.4], "paper"),
    ],
    "pall_mall_watchmaker": [
        box("watch_counter", [1.6, 0.95, 0.5], [1.5, 0.52, 1.5], "wood"),
        cylinder("wall_clock", 0.26, 0.06, [0.0, 2.1, -2.45], "paper"),
        cylinder("pendulum", 0.04, 1.1, [-2.2, 1.2, -1.4], "iron"),
        box("gear_tray", [0.4, 0.06, 0.3], [1.5, 1.02, 1.5], "iron"),
    ],
    "victoria_marshalling_yard": [
        box("mail_van", [2.2, 1.8, 1.2], [2.2, 1.0, 2.4], "wood"),
        box("mail_sack", [0.45, 0.4, 0.35], [1.4, 0.25, 0.6], "cloth"),
        box("rail", [6.0, 0.06, 0.12], [0.0, 0.04, -1.6], "iron"),
        cylinder("water_tower", 0.45, 2.2, [-2.6, 1.2, -2.4], "iron"),
    ],
    "st_martin_clinic_cellar": [
        box("drug_cabinet", [1.2, 1.6, 0.32], [2.2, 0.9, -1.6], "wood"),
        cylinder("bottle_a", 0.05, 0.18, [2.0, 1.5, -1.5], "glass"),
        cylinder("bottle_b", 0.05, 0.22, [2.2, 1.52, -1.5], "glass"),
        box("sealed_packet", [0.24, 0.04, 0.18], [0.2, 0.76, -0.4], "paper"),
    ],
    "east_dock_lock": [
        cylinder("lock_wheel", 0.35, 0.08, [2.4, 1.1, 1.6], "iron"),
        box("lock_hut", [1.4, 1.8, 1.2], [-2.6, 1.0, 2.6], "brick"),
        box("iron_bridge", [2.4, 0.1, 0.8], [0.0, 0.5, -1.8], "iron"),
        box("barge_hatch", [1.1, 0.2, 0.8], [0.2, 0.2, -3.2], "wood"),
    ],
    "north_bank_coal_shed_7": [
        box("scale_platform", [1.6, 0.12, 1.2], [1.8, 0.1, 0.4], "iron"),
        cylinder("scale_post", 0.06, 1.2, [1.8, 0.7, 0.4], "iron"),
        box("coal_bin", [1.2, 0.8, 0.9], [-0.2, 0.45, -0.2], "slate"),
        box("shed_number", [0.4, 0.3, 0.04], [-2.1, 1.8, 2.2], "paper"),
    ],
    "postal_barge_wharf": [
        box("post_sack", [0.5, 0.4, 0.35], [2.2, 0.25, 1.8], "cloth"),
        box("steam_barge", [2.4, 0.5, 1.0], [0.2, 0.2, -3.4], "wood"),
        cylinder("funnel", 0.12, 0.7, [0.6, 0.7, -3.4], "iron"),
        box("wet_waybill", [0.28, 0.02, 0.36], [1.5, 0.78, 1.2], "paper"),
    ],
    "st_bartholomew_bell_tower": [
        cylinder("great_bell", 0.42, 0.6, [1.0, 2.7, -0.8], "iron"),
        cylinder("bell_rope", 0.03, 2.0, [0.4, 1.2, -0.4], "cloth"),
        box("beam", [3.6, 0.16, 0.16], [0.0, 2.3, -0.2], "wood"),
        box("ticket_niche", [0.4, 0.5, 0.16], [-2.2, 1.2, 1.4], "wood"),
    ],
    "north_bank_gas_meter": [
        cylinder("gas_meter", 0.38, 0.9, [1.8, 0.5, 1.4], "iron"),
        cylinder("pressure_gauge", 0.12, 0.08, [1.8, 1.1, 1.4], "paper"),
        box("pipe_run", [2.4, 0.1, 0.1], [0.2, 1.8, -2.2], "iron"),
        box("iron_door_plate", [1.0, 1.8, 0.06], [0.0, 0.95, 2.48], "iron"),
    ],
    "limehouse_drydock_office": [
        box("office_desk", [1.4, 0.75, 0.7], [1.5, 0.42, 1.4], "wood"),
        box("old_ledger", [0.32, 0.06, 0.42], [1.5, 0.84, 1.4], "paper"),
        box("barred_window", [1.2, 0.9, 0.06], [-2.4, 1.6, -2.45], "iron"),
        cylinder("inkwell", 0.04, 0.06, [1.2, 0.84, 1.3], "iron"),
    ],
    "four_wheeler_south_bank": [
        box("lead_ingot_crate", [0.5, 0.28, 0.36], [0.0, 0.2, -1.2], "wood"),
        box("lap_rug", [0.7, 0.06, 0.5], [-0.55, 0.52, -0.4], "cloth"),
        box("window_slot", [0.06, 0.4, 0.8], [-1.14, 1.2, 0.2], "glass"),
        cylinder("carriage_lamp", 0.06, 0.14, [1.05, 1.3, 1.6], "lamp"),
    ],
    "london_bridge_cold_store": [
        box("cold_door", [1.2, 2.0, 0.1], [-2.1, 1.05, 2.2], "iron"),
        box("lead_chest", [0.8, 0.5, 0.6], [1.8, 0.3, 0.2], "iron"),
        box("frost_crate", [0.7, 0.55, 0.7], [-1.2, 0.32, 0.6], "wood"),
        cylinder("hook", 0.04, 0.4, [0.8, 2.0, 1.4], "iron"),
    ],
    "city_transfer_yard": [
        box("transfer_crate", [0.8, 0.6, 0.8], [1.3, 0.35, -0.4], "wood"),
        box("handcart", [1.1, 0.5, 0.6], [-1.2, 0.3, 1.6], "wood"),
        box("waybill_board", [0.7, 0.5, 0.05], [-1.9, 1.5, -3.4], "paper"),
        cylinder("gas_lamp", 0.06, 2.2, [1.5, 1.1, 3.6], "iron"),
    ],
    "salt_warehouse_loft": [
        box("salt_sack", [0.5, 0.45, 0.35], [-1.8, 0.28, 1.5], "cloth"),
        box("loft_desk", [1.3, 0.74, 0.6], [1.5, 0.42, 1.4], "wood"),
        box("ink_bottle", [0.08, 0.1, 0.08], [1.3, 0.84, 1.3], "iron"),
        box("rafter", [5.4, 0.12, 0.12], [0.0, 2.6, 0.0], "wood"),
    ],
    "borough_print_shop": [
        box("press_bed", [1.5, 0.7, 0.9], [1.5, 0.4, 1.3], "iron"),
        box("wet_sheet", [0.4, 0.02, 0.5], [1.5, 0.78, 1.3], "paper"),
        cylinder("ink_roller", 0.06, 0.7, [1.1, 0.9, 1.3], "iron"),
        box("type_case", [0.8, 0.5, 0.4], [-1.8, 0.3, 1.4], "wood"),
    ],
    "waterloo_laundry_yard": [
        box("washtub", [0.7, 0.4, 0.7], [1.3, 0.25, -2.6], "wood"),
        box("soap_bar", [0.16, 0.06, 0.1], [1.3, 0.48, -2.6], "paper"),
        box("clothes_line", [2.4, 0.03, 0.03], [0.0, 2.0, 0.4], "cloth"),
        box("book_canopy", [1.4, 0.06, 1.0], [-1.0, 2.1, 3.2], "cloth"),
    ],
    "charing_cross_goods_shed": [
        box("goods_crate", [0.9, 0.7, 0.7], [1.2, 0.4, 0.6], "wood"),
        box("bookstall", [1.1, 1.0, 0.5], [-1.2, 0.55, -3.6], "wood"),
        box("iron_gate", [1.6, 1.8, 0.06], [0.0, 0.95, -5.4], "iron"),
        box("almanac", [0.2, 0.04, 0.28], [-1.2, 1.08, -3.6], "paper"),
    ],
    "charing_cross_rail_tunnel": [
        box("rail_left", [0.08, 0.06, 9.0], [-0.5, 0.04, 0.0], "iron"),
        box("rail_right", [0.08, 0.06, 9.0], [0.5, 0.04, 0.0], "iron"),
        cylinder("gas_meter", 0.22, 0.5, [1.0, 0.3, -2.4], "iron"),
        box("brick_arch_rib", [3.0, 0.12, 0.16], [0.0, 2.2, -1.5], "brick"),
    ],
    "bridge_pier_freight_gate": [
        box("loading_platform", [2.4, 0.4, 1.6], [2.0, 0.25, 0.2], "wood"),
        box("iron_river_gate", [2.2, 1.8, 0.1], [0.0, 0.95, -3.6], "iron"),
        box("plate_crate", [0.6, 0.4, 0.5], [1.6, 0.55, 0.2], "wood"),
        cylinder("capstan", 0.2, 0.5, [-2.4, 0.3, -1.2], "iron"),
    ],
    "sugar_factory_cellar": [
        box("sugar_vat", [1.1, 0.8, 1.1], [1.8, 0.45, 1.4], "iron"),
        box("oil_lamp", [0.12, 0.2, 0.12], [0.3, 0.84, -0.4], "lamp"),
        box("mother_plate", [0.3, 0.03, 0.4], [-0.2, 0.76, -0.4], "iron"),
        cylinder("pipe", 0.06, 1.6, [-2.3, 1.0, 0.4], "iron"),
    ],
    "southbank_pawn_backroom": [
        box("engraving_bench", [1.4, 0.75, 0.6], [1.5, 0.42, 1.4], "wood"),
        box("pawn_ledger", [0.3, 0.05, 0.4], [1.5, 0.84, 1.4], "paper"),
        cylinder("loupe", 0.05, 0.04, [1.2, 0.84, 1.3], "glass"),
        box("ticket_spike", [0.3, 0.2, 0.2], [-1.8, 0.85, 1.5], "iron"),
    ],
    "blackfriars_north_skiff": [
        box("skiff", [2.2, 0.35, 0.7], [0.2, 0.15, -3.3], "wood"),
        cylinder("punt_pole", 0.03, 2.0, [1.2, 1.0, -2.6], "wood"),
        box("unlit_lamp", [0.16, 0.22, 0.16], [2.2, 1.4, 1.6], "iron"),
        cylinder("mooring_ring", 0.1, 0.06, [1.4, 0.12, -1.6], "iron"),
    ],
    "north_bank_coal_culvert": [
        box("barge_deck", [2.6, 0.16, 1.2], [0.0, 0.1, -3.2], "wood"),
        box("culvert_mouth", [1.4, 1.2, 0.2], [-2.4, 0.6, -1.6], "brick"),
        box("coal_step", [1.2, 0.16, 0.5], [1.6, 0.1, -0.6], "stone"),
        cylinder("iron_pile", 0.1, 0.8, [2.4, 0.3, -2.0], "iron"),
    ],
    "drydock_ferry_hut": [
        box("drydock_wall", [3.2, 1.2, 0.3], [0.0, 0.5, -2.8], "stone"),
        box("ferry_hut", [1.5, 1.6, 1.2], [2.4, 0.9, 2.4], "wood"),
        box("plank_walk", [1.2, 0.08, 2.4], [-1.6, 0.08, -1.2], "wood"),
        cylinder("bollard_b", 0.12, 0.6, [-2.2, 0.35, 0.4], "iron"),
    ],
    "math_society_side_hall": [
        box("slate_board", [1.4, 1.0, 0.06], [0.0, 1.6, -2.45], "slate"),
        box("side_cabinet", [0.8, 1.4, 0.36], [2.2, 0.75, 1.5], "wood"),
        cylinder("silver_key_tray", 0.1, 0.04, [0.2, 0.76, -0.4], "iron"),
        box("chair", [0.4, 0.45, 0.4], [-1.4, 0.28, 1.2], "wood"),
    ],
    "red_lamp_pier": [
        cylinder("red_lamp_post", 0.06, 1.6, [1.8, 0.9, -1.4], "iron"),
        box("red_lamp", [0.2, 0.2, 0.2], [1.8, 1.8, -1.4], "ember"),
        box("heron_boat", [2.0, 0.35, 0.7], [0.0, 0.15, -3.4], "wood"),
        cylinder("buoy", 0.16, 0.3, [-2.2, 0.1, -2.8], "iron"),
    ],
    "rope_store_east": [
        cylinder("rope_coil_a", 0.32, 0.22, [2.2, 0.16, 1.6], "cloth"),
        cylinder("rope_coil_b", 0.28, 0.2, [1.6, 0.14, 2.0], "cloth"),
        box("punt", [1.8, 0.3, 0.6], [0.1, 0.12, -3.3], "wood"),
        box("store_door", [1.1, 1.8, 0.08], [-2.1, 0.95, 2.2], "wood"),
    ],
    "greenwich_flatboat": [
        box("thwart", [0.7, 0.08, 0.28], [-0.55, 0.42, 0.0], "wood"),
        cylinder("oar_port", 0.03, 1.8, [-0.9, 0.5, 0.2], "wood"),
        box("envelope", [0.22, 0.02, 0.3], [0.1, 0.5, 0.1], "paper"),
        box("signal_lamp", [0.12, 0.16, 0.12], [0.8, 1.2, -1.6], "lamp"),
    ],
    "greenwich_winch_shed": [
        cylinder("winch_drum", 0.32, 0.5, [1.8, 0.4, 1.4], "iron"),
        box("ledger_table", [1.2, 0.72, 0.6], [-1.4, 0.4, 1.3], "wood"),
        box("valve_wheel", [0.3, 0.3, 0.06], [-2.2, 1.3, -1.6], "iron"),
        cylinder("cable", 0.04, 1.4, [1.8, 0.8, 0.6], "cloth"),
    ],
    "greenwich_drain_culvert": [
        box("flood_water", [2.6, 0.08, 6.0], [0.0, 0.02, -1.0], "water"),
        box("gate_well", [1.2, 1.4, 1.2], [0.0, 0.6, -3.6], "brick"),
        cylinder("ladder", 0.04, 1.8, [1.1, 0.9, -3.2], "iron"),
        box("coal_quay_edge", [1.4, 0.3, 0.4], [-0.8, 0.2, 3.6], "stone"),
    ],
    "greenwich_coal_yard": [
        box("coal_stack", [1.8, 0.9, 1.3], [2.3, 0.5, 0.4], "slate"),
        box("herb_cart", [1.3, 0.7, 0.8], [-0.4, 0.4, 0.6], "wood"),
        box("berth_post", [0.16, 1.2, 0.16], [1.2, 0.6, -1.8], "wood"),
        box("barge_gunwale", [2.2, 0.2, 0.16], [0.0, 0.3, -3.4], "wood"),
    ],
    "saviour_culvert": [
        box("water_grate", [1.6, 1.4, 0.08], [0.0, 0.75, -4.4], "iron"),
        box("cache_niche", [0.4, 0.3, 0.24], [1.2, 0.4, -3.6], "brick"),
        cylinder("iron_ladder", 0.04, 2.0, [-1.1, 1.0, 2.4], "iron"),
        box("tide_mark", [0.3, 0.08, 0.04], [1.4, 0.6, 0.0], "wet"),
    ],
    "east_india_dock": [
        box("weigh_house", [1.6, 1.8, 1.4], [2.4, 1.0, 2.5], "brick"),
        box("chalk_crate", [0.6, 0.45, 0.5], [1.5, 0.28, 0.2], "wood"),
        box("outer_gate", [2.0, 2.0, 0.1], [0.0, 1.05, 4.4], "iron"),
        cylinder("quay_bollard", 0.14, 0.7, [-2.4, 0.4, -1.4], "iron"),
    ],
    "home_office_vault_anteroom": [
        box("brass_plate", [0.3, 0.2, 0.03], [0.0, 1.6, 2.48], "lamp"),
        box("sign_desk", [1.2, 0.74, 0.55], [1.5, 0.42, 1.4], "wood"),
        box("red_tape_box", [0.28, 0.12, 0.2], [1.5, 0.86, 1.4], "cloth"),
        box("vault_door", [1.2, 2.1, 0.1], [-2.3, 1.1, -1.4], "iron"),
    ],
    "north_bank_customs_archive": [
        box("archive_shelf", [1.6, 1.8, 0.3], [2.15, 1.0, -1.5], "wood"),
        box("ship_register", [0.34, 0.06, 0.44], [0.2, 0.76, -0.4], "paper"),
        box("side_corridor_rail", [0.08, 0.9, 1.6], [2.4, 0.5, 1.2], "iron"),
        cylinder("stamp", 0.04, 0.08, [-0.2, 0.78, -0.3], "wood"),
    ],
    "side_street_clinic": [
        box("medicine_cabinet", [1.1, 1.7, 0.32], [2.2, 0.95, -1.5], "wood"),
        cylinder("jar", 0.06, 0.16, [2.0, 1.6, -1.4], "glass"),
        box("exam_stool", [0.35, 0.45, 0.35], [-1.4, 0.28, 1.2], "wood"),
        box("red_edged_form", [0.24, 0.02, 0.32], [0.1, 0.76, -0.35], "paper"),
    ],
    "pall_mall_medical_carriage": [
        box("black_carriage", [1.6, 1.5, 2.2], [0.0, 0.85, -3.4], "wood"),
        cylinder("carriage_wheel", 0.32, 0.1, [-0.9, 0.32, -2.6], "iron"),
        box("news_kiosk", [0.8, 1.4, 0.6], [1.3, 0.75, 2.4], "wood"),
        box("folded_paper", [0.2, 0.02, 0.28], [1.3, 1.48, 2.4], "paper"),
    ],
    "diogenes_visitor_room": [
        box("visitor_chair", [0.5, 0.5, 0.5], [-1.5, 0.3, 1.2], "wood"),
        box("tea_table", [0.7, 0.5, 0.5], [1.4, 0.3, 1.2], "wood"),
        cylinder("silver_spoon", 0.02, 0.14, [1.4, 0.6, 1.2], "iron"),
        box("porter_desk", [1.0, 0.9, 0.4], [0.0, 0.5, 2.0], "wood"),
    ],
    "diogenes_cold_hall": [
        box("cold_hearth", [1.2, 0.8, 0.4], [0.0, 0.45, -2.2], "stone"),
        box("silent_chair", [0.5, 0.55, 0.5], [-1.6, 0.32, 0.4], "wood"),
        box("side_door", [0.9, 2.0, 0.08], [2.4, 1.05, 0.6], "wood"),
        cylinder("hall_lamp", 0.08, 0.16, [0.0, 2.5, 0.0], "lamp"),
    ],
    "whitehall_mail_sorting": [
        box("pigeonhole_wall", [2.2, 1.6, 0.28], [-1.6, 1.0, -1.8], "wood"),
        box("mail_bag", [0.45, 0.5, 0.3], [1.6, 0.3, 1.4], "cloth"),
        box("sorting_table", [1.4, 0.75, 0.7], [1.4, 0.42, -0.6], "wood"),
        box("rear_stair", [1.0, 1.2, 1.6], [-2.0, 0.6, 1.4], "wood"),
    ],
    "dover_mail_train": [
        box("luggage_rack", [1.8, 0.08, 0.3], [0.0, 1.5, -1.4], "iron"),
        box("seat_cushion", [0.65, 0.08, 1.0], [-0.55, 0.52, -0.4], "cloth"),
        box("window", [0.06, 0.5, 0.7], [1.14, 1.15, 0.2], "glass"),
        box("passenger_list", [0.2, 0.02, 0.28], [0.2, 0.5, 0.2], "paper"),
    ],
    "dover_pier_3": [
        box("rain_shed", [2.2, 0.08, 1.6], [1.6, 2.2, 1.4], "wood"),
        box("tackle_gallery", [1.6, 0.8, 0.8], [-0.4, 1.6, 2.2], "wood"),
        box("customs_crate", [0.7, 0.5, 0.6], [2.2, 0.3, 0.2], "wood"),
        box("telegraph_window", [0.7, 0.5, 0.06], [-2.1, 1.4, 2.2], "glass"),
    ],
    "folkestone_harbor": [
        box("ticket_hut", [1.2, 1.6, 1.0], [2.4, 0.9, 2.5], "wood"),
        box("gangway", [0.6, 0.08, 2.0], [0.0, 0.2, -2.6], "wood"),
        cylinder("harbour_lamp", 0.08, 2.0, [-2.6, 1.1, 1.2], "iron"),
        box("boat_hull", [2.2, 0.4, 0.8], [0.2, 0.15, -3.5], "wood"),
    ],
    "channel_packet_steerage": [
        box("bunk_rail", [1.6, 0.08, 0.08], [-0.4, 0.9, -1.2], "iron"),
        box("life_ring", [0.4, 0.4, 0.08], [1.0, 1.2, 1.4], "cloth"),
        cylinder("boiler_pipe", 0.08, 1.6, [0.9, 0.9, -1.6], "iron"),
        box("cabin_number", [0.2, 0.14, 0.03], [-1.1, 1.3, 0.4], "paper"),
    ],
    "calais_quarantine_shed": [
        box("quarantine_bench", [1.6, 0.45, 0.4], [1.4, 0.28, 1.4], "wood"),
        box("iron_gate", [1.2, 2.0, 0.08], [0.0, 1.05, 2.48], "iron"),
        box("number_board", [0.5, 0.3, 0.04], [-2.2, 1.6, -1.6], "paper"),
        cylinder("lamp_hook", 0.04, 0.3, [0.0, 2.3, 0.0], "iron"),
    ],
    "dunkirk_pier_3": [
        box("gangway", [0.5, 0.08, 1.8], [0.0, 0.16, -2.8], "wood"),
        box("stern_shelter", [1.4, 1.2, 1.0], [2.2, 0.7, -2.4], "wood"),
        box("cargo_tag", [0.16, 0.1, 0.02], [1.5, 0.8, 1.2], "paper"),
        cylinder("mooring_post", 0.12, 0.8, [-2.4, 0.4, -1.2], "wood"),
    ],
    "dunkirk_customs_yard": [
        box("weigh_beam", [1.6, 0.1, 0.1], [1.6, 1.2, 0.2], "iron"),
        box("timber_stack", [1.2, 0.8, 0.8], [-2.2, 0.45, -0.4], "wood"),
        box("mail_cart", [1.2, 0.8, 0.7], [0.4, 0.45, 2.2], "wood"),
        box("wax_seal_desk", [0.8, 0.7, 0.5], [1.8, 0.4, 1.8], "wood"),
    ],
    "south_dock_water_tower": [
        cylinder("cistern", 0.7, 0.8, [0.0, 2.4, -0.6], "iron"),
        box("cistern_gallery", [2.2, 0.1, 1.4], [0.0, 1.9, -0.6], "wood"),
        cylinder("feed_pipe", 0.08, 2.0, [1.4, 1.1, 1.2], "iron"),
        box("brick_stair", [1.0, 1.4, 1.6], [-1.5, 0.7, 0.8], "brick"),
    ],
    "city_bookshop": [
        box("book_shelf_a", [1.6, 1.8, 0.28], [-2.2, 1.0, -1.4], "wood"),
        box("book_shelf_b", [1.6, 1.8, 0.28], [2.2, 1.0, -1.4], "wood"),
        box("front_counter", [1.4, 0.9, 0.45], [0.0, 0.5, 1.7], "wood"),
        box("tea_shed_table", [0.6, 0.5, 0.6], [1.6, 0.3, 1.5], "wood"),
    ],
    "opera_carriage_shed": [
        box("carriage", [1.5, 1.4, 2.0], [0.0, 0.8, -3.2], "wood"),
        box("prop_crate", [0.8, 0.6, 0.6], [1.2, 0.35, 1.2], "wood"),
        box("score_box", [0.4, 0.2, 0.3], [1.2, 0.75, 1.2], "wood"),
        cylinder("shed_lamp", 0.06, 1.8, [-1.4, 0.9, 2.6], "iron"),
    ],
    "east_pier_gangway": [
        box("waiting_shed", [2.0, 1.8, 1.4], [-2.4, 1.0, 2.4], "wood"),
        box("gangway", [0.7, 0.08, 2.2], [0.0, 0.18, -2.6], "wood"),
        box("ticket_punch_post", [0.3, 1.0, 0.3], [1.6, 0.55, 1.6], "wood"),
        cylinder("pier_lamp", 0.07, 2.2, [2.6, 1.2, -0.4], "iron"),
    ],
    "channel_ferry": [
        box("cabin_bunk", [1.5, 0.3, 0.7], [-0.3, 0.4, -1.2], "cloth"),
        box("captain_desk", [0.7, 0.6, 0.4], [0.6, 0.4, 1.4], "wood"),
        box("porthole", [0.06, 0.28, 0.28], [1.14, 1.2, 0.0], "glass"),
        box("hatbox", [0.28, 0.22, 0.28], [-0.6, 0.55, 0.6], "cloth"),
    ],
    "calais_breakwater": [
        box("breakwater", [4.0, 0.8, 0.4], [0.0, 0.3, -3.6], "stone"),
        box("customs_porch", [1.6, 1.8, 1.2], [2.4, 1.0, 2.4], "wood"),
        cylinder("white_lamp", 0.08, 0.3, [1.6, 1.8, 1.6], "lamp"),
        box("hatbox_crate", [0.4, 0.3, 0.4], [-1.6, 0.2, 0.4], "cloth"),
    ],
    "calais_station": [
        box("luggage_scale", [0.8, 0.7, 0.6], [2.0, 0.4, 1.6], "iron"),
        box("ticket_gate", [1.4, 1.2, 0.08], [0.0, 0.7, -2.4], "iron"),
        box("mail_bag", [0.4, 0.4, 0.3], [-1.8, 0.25, 1.2], "cloth"),
        box("platform_edge", [6.0, 0.12, 0.3], [0.0, 0.06, -3.6], "stone"),
    ],
    "paris_express": [
        box("dining_hatch", [0.8, 1.0, 0.08], [0.0, 1.0, -2.2], "wood"),
        box("seat_back", [0.7, 0.7, 0.08], [-0.55, 0.8, -0.2], "cloth"),
        box("corridor_rail", [0.06, 0.06, 3.2], [1.0, 0.9, 0.2], "iron"),
        box("crest_card", [0.16, 0.02, 0.22], [0.2, 0.5, 0.3], "paper"),
    ],
    "paris_opera_cellar_box": [
        box("box_rail", [1.6, 0.08, 0.08], [0.0, 0.9, -1.6], "wood"),
        box("velvet_seat", [0.5, 0.4, 0.5], [-1.2, 0.25, -1.2], "cloth"),
        cylinder("gas_lamp", 0.06, 0.2, [1.6, 1.8, 0.4], "lamp"),
        box("cellar_arch", [1.4, 1.8, 0.12], [0.0, 1.0, 2.4], "brick"),
    ],
    "seine_culvert_barge": [
        box("coal_barge", [2.4, 0.4, 0.9], [0.0, 0.15, -3.4], "wood"),
        box("warehouse_step", [1.4, 0.2, 0.6], [2.0, 0.15, 0.4], "stone"),
        cylinder("culvert_pipe", 0.28, 1.2, [-2.4, 0.4, -1.2], "brick"),
        box("dark_lamp", [0.14, 0.18, 0.14], [1.4, 1.5, 2.0], "iron"),
    ],
    "whitehall_colonnade_box": [
        cylinder("column_a", 0.18, 2.6, [-2.2, 1.3, 1.6], "stone"),
        cylinder("column_b", 0.18, 2.6, [2.2, 1.3, 1.6], "stone"),
        box("dispatch_box", [0.4, 0.24, 0.28], [0.2, 0.86, -0.4], "wood"),
        box("west_hall_door", [1.0, 2.0, 0.08], [-2.4, 1.05, -1.2], "wood"),
    ],
    "blackfriars_arch": [
        box("bridge_pier", [0.6, 2.2, 0.6], [-1.1, 1.1, -2.4], "stone"),
        box("wet_step", [2.2, 0.14, 0.5], [0.0, 0.08, 2.6], "wet"),
        box("proof_sheet", [0.3, 0.02, 0.4], [0.4, 0.2, 0.2], "paper"),
        cylinder("arch_lamp", 0.06, 0.2, [0.8, 2.0, 1.0], "lamp"),
    ],
    "blackfriars_coal_ferry": [
        box("coal_shadow_pile", [1.4, 0.7, 1.0], [2.2, 0.4, 0.6], "slate"),
        box("ferry_cabin", [1.6, 1.0, 1.2], [0.0, 0.55, -3.0], "wood"),
        cylinder("green_lamp", 0.08, 0.2, [0.4, 1.2, -2.6], "glass"),
        box("galley_proof", [0.26, 0.02, 0.34], [1.4, 0.78, 1.2], "paper"),
    ],
    "fleet_street_press_cellar": [
        box("press_felt", [1.4, 0.12, 0.8], [1.4, 0.7, 1.2], "cloth"),
        box("type_forme", [0.5, 0.06, 0.4], [1.4, 0.8, 1.2], "iron"),
        box("coal_bin", [0.8, 0.6, 0.6], [-1.8, 0.35, 1.4], "slate"),
        box("air_grate", [0.6, 0.4, 0.06], [2.4, 1.8, -1.2], "iron"),
    ],
    "east_end_print_shop": [
        cylinder("roller_drum", 0.22, 0.9, [1.6, 0.5, 1.3], "iron"),
        box("type_case", [0.9, 0.6, 0.4], [-1.8, 0.35, 1.4], "wood"),
        box("wet_proof", [0.3, 0.02, 0.4], [0.2, 0.76, -0.4], "paper"),
        box("ink_slab", [0.4, 0.06, 0.3], [1.2, 0.8, 1.3], "iron"),
    ],
    "river_gate_paper_shed": [
        box("forme_rack", [1.2, 1.2, 0.3], [2.2, 0.7, 1.8], "wood"),
        box("paper_bundle", [0.5, 0.3, 0.4], [1.4, 0.2, 0.4], "paper"),
        box("handover_shelf", [1.0, 0.7, 0.4], [-0.2, 0.4, 2.2], "wood"),
        cylinder("wharf_lamp", 0.06, 1.8, [-2.4, 1.0, -0.6], "iron"),
    ],
    "yard_herb_stall": [
        box("herb_basket", [0.4, 0.25, 0.3], [-1.1, 1.2, -2.2], "cloth"),
        box("herb_basket_b", [0.35, 0.22, 0.28], [-0.6, 1.18, -2.1], "cloth"),
        box("rain_awning", [1.8, 0.05, 1.2], [-1.0, 2.3, -2.2], "cloth"),
        box("stone_step", [1.4, 0.16, 0.5], [0.0, 0.08, 3.4], "stone"),
    ],
    "yard_archive_tea_room": [
        box("tea_urn", [0.3, 0.4, 0.3], [1.6, 0.95, 1.5], "iron"),
        box("review_desk", [1.3, 0.74, 0.6], [-1.4, 0.42, 1.3], "wood"),
        box("file_box", [0.4, 0.3, 0.3], [-1.4, 0.9, 1.3], "wood"),
        box("corridor_rail", [0.08, 0.9, 2.0], [2.4, 0.5, 0.2], "iron"),
    ],
    "yard_evidence_room": [
        box("evidence_shelf", [1.8, 1.6, 0.32], [-2.2, 0.9, -1.4], "wood"),
        box("sealed_tin", [0.24, 0.16, 0.18], [0.2, 0.84, -0.4], "iron"),
        box("tag_board", [0.6, 0.4, 0.04], [2.2, 1.5, -1.6], "paper"),
        box("custody_desk", [1.1, 0.74, 0.5], [1.4, 0.42, 1.4], "wood"),
    ],
    "southbank_bonded_store": [
        box("bonded_crate", [0.8, 0.7, 0.8], [1.6, 0.4, 1.4], "wood"),
        box("lead_case", [0.4, 0.3, 0.3], [1.6, 0.9, 1.4], "iron"),
        box("drain_grate", [0.6, 0.04, 0.6], [-1.6, 0.04, 1.4], "iron"),
        cylinder("brass_key_hook", 0.04, 0.2, [-2.2, 1.4, 0.2], "lamp"),
    ],
    "southbank_ferry_slip": [
        box("slip_plank", [0.8, 0.08, 2.4], [0.0, 0.1, -2.4], "wood"),
        box("dark_barge", [2.2, 0.35, 0.8], [0.1, 0.12, -3.5], "wood"),
        cylinder("slip_bollard", 0.12, 0.7, [1.4, 0.4, -1.4], "iron"),
        box("tide_post", [0.12, 1.2, 0.12], [-2.2, 0.6, 0.2], "wood"),
    ],
    "rotherhithe_dock_gate": [
        box("dock_gate", [2.0, 2.0, 0.1], [0.0, 1.05, 4.2], "iron"),
        box("weigh_shed", [1.5, 1.6, 1.2], [2.4, 0.9, 2.4], "wood"),
        cylinder("caisson_ladder", 0.04, 1.6, [-2.2, 0.8, -1.6], "iron"),
        box("lead_tag", [0.16, 0.08, 0.02], [2.4, 1.5, 2.0], "paper"),
    ],
    "whitehall_audit_archive": [
        box("sealed_cabinet", [1.0, 1.8, 0.4], [2.2, 0.95, -1.5], "iron"),
        box("audit_desk", [1.3, 0.74, 0.6], [-1.4, 0.42, 1.3], "wood"),
        box("wax_seal", [0.1, 0.04, 0.1], [-1.2, 0.82, 1.2], "cloth"),
        box("flue_hatch", [0.5, 0.5, 0.06], [0.0, 2.4, -2.4], "iron"),
    ],
    "clara_lodgings": [
        box("curtain", [1.4, 1.6, 0.06], [0.0, 1.4, -2.45], "cloth"),
        box("sitting_sofa", [1.4, 0.45, 0.6], [-1.4, 0.28, 1.2], "cloth"),
        box("gas_lamp", [0.12, 0.2, 0.12], [1.8, 1.6, 1.6], "lamp"),
        box("porch_rail", [1.6, 0.08, 0.08], [0.0, 0.9, 2.3], "iron"),
    ],
    "southbank_contract_pawn": [
        box("office_desk", [1.4, 0.75, 0.7], [1.4, 0.42, 1.3], "wood"),
        box("loan_note", [0.24, 0.02, 0.32], [1.4, 0.84, 1.3], "paper"),
        box("iron_gate", [1.0, 1.8, 0.06], [-2.4, 0.95, 0.8], "iron"),
        box("deed_box", [0.36, 0.22, 0.28], [-1.6, 0.85, 1.5], "wood"),
    ],
    "yard_north_archive": [
        box("archive_stack", [1.8, 2.0, 0.32], [-2.2, 1.1, -1.4], "wood"),
        box("new_lock", [0.12, 0.16, 0.06], [2.3, 1.2, 0.4], "iron"),
        box("grey_wax", [0.1, 0.04, 0.1], [0.3, 0.76, -0.35], "cloth"),
        box("reading_stand", [0.6, 0.9, 0.4], [1.4, 0.5, 1.4], "wood"),
    ],
    "yard_west_copy_room": [
        box("iron_cabinet", [0.8, 1.6, 0.4], [2.2, 0.85, -1.4], "iron"),
        cylinder("charcoal_stove", 0.22, 0.5, [-1.8, 0.3, 1.4], "iron"),
        box("copy_desk", [1.2, 0.74, 0.55], [0.2, 0.42, 1.4], "wood"),
        box("scrap_tray", [0.3, 0.08, 0.24], [-1.8, 0.6, 1.4], "paper"),
    ],
    "customs_seal_hall": [
        box("long_table", [2.2, 0.75, 0.7], [0.0, 0.42, 1.3], "wood"),
        cylinder("charcoal_brazier", 0.2, 0.4, [1.8, 0.25, -1.4], "iron"),
        box("seal_ribbon", [0.3, 0.02, 0.08], [0.3, 0.82, 1.3], "cloth"),
        box("stair_rail", [0.08, 0.9, 1.4], [-2.4, 0.5, 1.2], "iron"),
    ],
    "black_goose_berth": [
        cylinder("mooring_pile", 0.14, 1.0, [1.6, 0.4, -1.6], "wood"),
        box("medicine_crate", [0.5, 0.35, 0.4], [1.6, 0.22, 1.4], "wood"),
        box("low_tide_step", [1.6, 0.12, 0.5], [0.0, 0.06, -2.2], "wet"),
        cylinder("berth_lamp", 0.06, 1.6, [-2.4, 0.9, 1.8], "iron"),
    ],
    "st_thomas_drug_store": [
        box("drug_shelf", [1.6, 1.6, 0.3], [-2.2, 0.9, -1.5], "wood"),
        box("smoke_brazier", [0.4, 0.4, 0.4], [1.8, 0.25, 1.4], "iron"),
        box("brick_bin", [0.7, 0.5, 0.5], [1.6, 0.3, -1.4], "brick"),
        cylinder("bottle", 0.05, 0.16, [-2.0, 1.5, -1.4], "glass"),
    ],
    "st_thomas_boiler_shed": [
        cylinder("boiler", 0.45, 1.2, [2.2, 0.7, 2.2], "iron"),
        box("coal_scoop", [0.3, 0.1, 0.5], [1.4, 0.12, 1.2], "iron"),
        box("unloading_bay", [2.0, 0.1, 1.4], [-0.4, 0.08, 2.2], "stone"),
        box("cart", [1.2, 0.6, 0.7], [-2.0, 0.35, 0.4], "wood"),
    ],
    "palmer_street_alley": [
        box("black_carriage", [1.5, 1.4, 2.0], [0.0, 0.8, -3.6], "wood"),
        cylinder("gas_lamp", 0.06, 2.2, [1.5, 1.1, 1.2], "iron"),
        box("pier_plank", [1.6, 0.08, 0.6], [-0.4, 0.08, 3.8], "wood"),
        box("tea_cup", [0.08, 0.06, 0.08], [-1.0, 1.16, -2.2], "paper"),
    ],
    "palmer_street_culvert": [
        box("grocery_crate", [0.6, 0.45, 0.5], [1.2, 0.28, 1.4], "wood"),
        box("wax_drawer", [0.4, 0.12, 0.3], [1.2, 0.56, 1.4], "wood"),
        box("culvert_mouth", [1.2, 1.0, 0.2], [0.0, 0.5, -5.2], "brick"),
        cylinder("iron_grate_bar", 0.04, 1.0, [0.3, 0.5, -5.1], "iron"),
    ],
    "upstream_coal_shed_3": [
        box("coal_shed", [1.8, 1.8, 1.4], [-2.4, 1.0, 2.4], "brick"),
        box("sluice_gate", [1.4, 1.2, 0.1], [0.0, 0.7, -3.2], "iron"),
        cylinder("timber_pile", 0.12, 0.9, [2.2, 0.4, -1.4], "wood"),
        box("seal_box", [0.28, 0.16, 0.22], [1.4, 0.8, 1.2], "wood"),
    ],
    "black_sparrow_berth": [
        box("stove_shed", [1.4, 1.4, 1.2], [2.3, 0.8, 2.3], "wood"),
        cylinder("cold_stove", 0.2, 0.5, [2.3, 0.3, 2.3], "iron"),
        box("ferry_stage", [1.2, 0.08, 1.6], [0.0, 0.1, -2.6], "wood"),
        cylinder("berth_pile", 0.12, 0.8, [-2.2, 0.35, -1.2], "wood"),
    ],
    "rotherhithe_salt_lane": [
        cylinder("salt_furnace", 0.4, 1.0, [2.2, 0.55, 1.8], "brick"),
        box("timber_stage", [1.8, 0.12, 1.2], [-1.2, 0.1, -1.6], "wood"),
        box("wax_crate", [0.45, 0.3, 0.35], [1.4, 0.2, 0.4], "wood"),
        cylinder("furnace_stack", 0.12, 1.4, [2.2, 1.6, 1.8], "iron"),
    ],
    "royal_medical_society": [
        box("reading_desk", [1.3, 0.74, 0.6], [1.4, 0.42, -1.2], "wood"),
        box("tea_service", [0.4, 0.12, 0.3], [1.4, 0.84, -1.2], "paper"),
        box("society_stair", [1.2, 1.4, 1.8], [-1.8, 0.7, 1.2], "wood"),
        box("front_step", [2.0, 0.16, 0.6], [0.0, 0.08, 2.4], "stone"),
    ],
    "unregistered_brick_warehouse": [
        box("ledger_rack", [1.2, 1.4, 0.3], [2.2, 0.8, -1.4], "wood"),
        box("iron_side_door", [1.0, 1.8, 0.08], [0.0, 0.95, 2.48], "iron"),
        box("drain_mouth", [0.8, 0.4, 0.3], [-1.8, 0.2, -2.2], "brick"),
        box("account_shelf", [0.8, 0.08, 0.3], [0.0, 0.8, -0.4], "paper"),
    ],
    "pall_mall_club_tea_room": [
        box("tea_table", [0.8, 0.6, 0.8], [1.4, 0.35, 1.2], "wood"),
        cylinder("cold_teapot", 0.1, 0.16, [1.4, 0.72, 1.2], "paper"),
        box("club_chair", [0.5, 0.5, 0.5], [-1.4, 0.3, 1.1], "cloth"),
        box("ledger", [0.3, 0.05, 0.4], [0.2, 0.76, -0.4], "paper"),
    ],
    "abandoned_coal_works": [
        box("ledger_hut", [1.4, 1.5, 1.2], [2.3, 0.85, 2.3], "wood"),
        box("iron_gallery", [2.4, 0.08, 0.6], [-1.4, 1.2, 0.4], "iron"),
        box("coal_step", [1.4, 0.16, 0.5], [0.0, 0.08, -2.0], "stone"),
        cylinder("river_pile", 0.1, 0.7, [1.2, 0.25, -2.6], "wood"),
    ],
    "treasury_warehouse_13": [
        box("iron_door_13", [1.4, 2.0, 0.1], [-2.1, 1.05, 2.2], "iron"),
        cylinder("lead_furnace", 0.35, 0.8, [2.2, 0.45, 1.6], "iron"),
        box("seal_press", [0.4, 0.3, 0.3], [1.4, 0.85, 1.2], "iron"),
        box("warehouse_porch", [2.0, 0.08, 1.0], [-2.0, 2.1, 2.2], "wood"),
    ],
    "treasury_north_alley": [
        box("postern_gate", [1.4, 2.0, 0.08], [0.0, 1.05, -5.4], "iron"),
        box("wet_flagstone", [1.2, 0.04, 0.8], [0.2, 0.04, 1.2], "wet"),
        cylinder("alley_lamp", 0.06, 2.2, [1.5, 1.1, -1.4], "iron"),
        box("mail_slot", [0.3, 0.08, 0.04], [0.4, 1.2, -5.3], "iron"),
    ],
    "whitehall_courtyard": [
        box("archive_desk", [1.3, 0.74, 0.6], [1.4, 0.42, 1.3], "wood"),
        box("key_board", [0.5, 0.4, 0.06], [-2.2, 1.5, -1.6], "wood"),
        cylinder("courtyard_column", 0.16, 2.4, [-2.2, 1.2, 1.6], "stone"),
        box("duty_lamp", [0.14, 0.18, 0.14], [1.8, 1.6, -1.6], "lamp"),
    ],
    "whitehall_stationery_vault": [
        box("stationery_cabinet", [1.2, 1.6, 0.36], [2.2, 0.9, -1.4], "wood"),
        box("account_rack", [1.4, 1.4, 0.28], [-2.2, 0.8, -1.4], "iron"),
        box("brick_stair", [1.0, 1.0, 1.4], [-1.6, 0.5, 1.4], "brick"),
        box("sealed_ledger", [0.3, 0.06, 0.4], [0.2, 0.76, -0.4], "paper"),
    ],
}


# Large signature pieces so the default viewer camera can tell the places apart.
# Kept off the shared spawn and stand anchors.
LANDMARKS = {
    "whitechapel_apothecary_cellar": [
        box("herb_rack", [1.5, 1.3, 0.28], [2.15, 0.75, 0.4], "wood"),
        cylinder("jar_a", 0.09, 0.28, [1.8, 1.52, 0.4], "glass"),
        cylinder("jar_b", 0.09, 0.34, [2.1, 1.55, 0.4], "glass"),
        cylinder("jar_c", 0.09, 0.26, [2.4, 1.51, 0.4], "glass"),
        box("coal_sack", [0.45, 0.4, 0.35], [-1.6, 0.22, 1.3], "cloth"),
    ],
    "shadwell_tea_shed": [
        box("tea_chest_stack", [1.1, 0.9, 0.8], [2.3, 0.5, 0.6], "wood"),
        cylinder("copper_urn", 0.22, 0.55, [-0.8, 0.35, -2.4], "iron"),
    ],
    "st_pancras_coal_shed": [
        box("coal_wagon", [1.8, 0.7, 1.1], [-2.2, 0.4, 0.4], "slate"),
        box("shed_sign", [0.9, 0.35, 0.06], [2.2, 1.8, 2.0], "paper"),
    ],
    "baker_alley_tea_shed": [
        box("telegraph_porch_sign", [1.0, 0.4, 0.06], [-1.9, 2.0, 3.2], "paper"),
        cylinder("wire_pole", 0.06, 2.6, [1.6, 1.3, -3.6], "wood"),
        box("wire_crossarm", [0.8, 0.06, 0.06], [1.6, 2.4, -3.6], "wood"),
    ],
    "black_anchor_yard": [
        box("anchor_stock", [0.9, 0.12, 0.12], [-2.3, 0.85, -2.0], "iron"),
        box("anchor_shank", [0.12, 1.1, 0.12], [-2.3, 0.55, -2.0], "iron"),
        box("kiln_mouth", [0.5, 0.45, 0.08], [2.4, 0.4, 1.95], "ember"),
    ],
    "chandler_boat_shop": [
        box("hung_oar_rack", [1.6, 0.08, 0.08], [0.2, 2.1, -2.3], "wood"),
        box("rope_shelf", [1.4, 0.9, 0.28], [2.15, 0.7, -0.4], "wood"),
    ],
    "clocktower_street_countinghouse": [
        cylinder("gallery_clock", 0.38, 0.08, [0.0, 2.3, -2.4], "paper"),
        box("clock_hand", [0.06, 0.28, 0.04], [0.0, 2.4, -2.34], "iron"),
    ],
    "whitehall_south_telegraph": [
        box("message_board", [1.6, 1.1, 0.08], [0.2, 1.7, -2.42], "paper"),
        box("wire_run", [2.4, 0.05, 0.05], [0.2, 2.3, -2.3], "iron"),
        box("sounder_box", [0.36, 0.16, 0.24], [-1.5, 0.9, 1.5], "iron"),
        cylinder("battery_jar", 0.08, 0.22, [-1.1, 0.92, 1.35], "glass"),
    ],
    "pall_mall_watchmaker": [
        cylinder("shop_clock", 0.4, 0.1, [0.0, 2.2, -2.42], "paper"),
        box("pendulum_case", [0.4, 1.8, 0.28], [-2.15, 1.0, -1.2], "wood"),
    ],
    "victoria_marshalling_yard": [
        box("mail_van_body", [2.4, 1.6, 1.3], [-0.2, 0.9, -2.6], "wood"),
        box("rail_pair", [6.2, 0.05, 0.7], [0.0, 0.03, -2.6], "iron"),
    ],
    "st_martin_clinic_cellar": [
        box("bottle_shelf", [1.4, 1.4, 0.26], [2.15, 0.8, 0.6], "wood"),
        cylinder("clinic_bottle", 0.07, 0.26, [2.0, 1.6, 0.6], "glass"),
        box("cot", [1.4, 0.35, 0.6], [-1.5, 0.2, 1.2], "cloth"),
    ],
    "east_dock_lock": [
        cylinder("lock_gate_wheel", 0.42, 0.1, [-0.8, 1.2, -1.4], "iron"),
        box("lock_gate", [2.2, 1.4, 0.12], [0.0, 0.7, -2.2], "iron"),
    ],
    "north_bank_coal_shed_7": [
        box("coal_heap_7", [1.8, 0.8, 1.2], [-2.2, 0.45, 0.2], "slate"),
        box("number_7", [0.5, 0.4, 0.05], [2.3, 1.9, 2.1], "paper"),
    ],
    "postal_barge_wharf": [
        box("mail_sack_pile", [0.9, 0.7, 0.6], [-2.2, 0.4, 0.4], "cloth"),
        cylinder("barge_funnel", 0.16, 0.9, [0.4, 0.7, -3.2], "iron"),
    ],
    "st_bartholomew_bell_tower": [
        cylinder("tower_bell", 0.5, 0.7, [1.0, 2.85, -0.8], "iron"),
        box("bell_yoke", [1.2, 0.12, 0.12], [1.0, 3.25, -0.8], "wood"),
    ],
    "north_bank_gas_meter": [
        cylinder("meter_drum", 0.5, 1.1, [-1.6, 0.6, 1.2], "iron"),
        box("gas_pipe", [2.6, 0.12, 0.12], [0.2, 2.0, -2.2], "iron"),
    ],
    "limehouse_drydock_office": [
        box("dock_chart", [1.1, 0.8, 0.04], [0.2, 1.7, -2.42], "paper"),
        box("barred_pane", [1.0, 0.8, 0.05], [2.2, 1.6, -2.4], "iron"),
    ],
    "four_wheeler_south_bank": [
        box("carriage_roof", [2.2, 0.08, 4.2], [0.0, 1.85, 0.0], "wood"),
        box("ingot_crate", [0.45, 0.28, 0.35], [0.0, 0.55, -1.3], "iron"),
    ],
    "london_bridge_cold_store": [
        box("cold_store_door", [1.4, 2.0, 0.1], [2.2, 1.05, 1.6], "iron"),
        box("ice_chest", [0.9, 0.6, 0.7], [-2.2, 0.35, 0.4], "glass"),
    ],
    "city_transfer_yard": [
        box("handcart_bed", [1.3, 0.2, 0.7], [1.3, 0.35, 1.6], "wood"),
        cylinder("cart_wheel", 0.22, 0.08, [1.3, 0.22, 2.0], "iron"),
    ],
    "salt_warehouse_loft": [
        box("salt_sack_row", [1.6, 0.55, 0.45], [-1.6, 0.3, -1.6], "cloth"),
        box("loft_rafter", [5.2, 0.14, 0.14], [0.0, 2.7, 1.2], "wood"),
    ],
    "borough_print_shop": [
        box("press_frame", [0.16, 1.4, 0.16], [1.5, 1.1, 1.3], "iron"),
        box("drying_sheet", [0.5, 0.7, 0.02], [-0.2, 1.8, -2.4], "paper"),
    ],
    "waterloo_laundry_yard": [
        box("washtub_a", [0.8, 0.5, 0.8], [1.2, 0.3, -3.4], "wood"),
        box("washtub_b", [0.7, 0.45, 0.7], [1.2, 0.28, -4.4], "wood"),
        box("sheet_a", [0.08, 1.1, 0.7], [-0.6, 1.5, 0.6], "paper"),
        box("sheet_b", [0.08, 1.0, 0.6], [0.2, 1.45, 0.6], "cloth"),
        box("sheet_c", [0.08, 1.15, 0.65], [1.0, 1.5, 0.6], "paper"),
    ],
    "charing_cross_goods_shed": [
        box("book_rack", [1.2, 1.3, 0.3], [1.3, 0.75, -3.2], "wood"),
        box("goods_gate", [1.8, 1.8, 0.08], [0.0, 1.0, -5.2], "iron"),
    ],
    "charing_cross_rail_tunnel": [
        box("rail_bed", [1.4, 0.08, 9.2], [0.0, 0.02, 0.0], "slate"),
        box("signal_lamp", [0.16, 0.2, 0.16], [1.1, 1.6, -2.8], "ember"),
    ],
    "bridge_pier_freight_gate": [
        box("freight_gate", [2.4, 2.0, 0.1], [0.0, 1.05, -3.8], "iron"),
        box("loading_deck", [2.2, 0.3, 1.4], [-2.2, 0.2, 0.6], "wood"),
    ],
    "sugar_factory_cellar": [
        cylinder("sugar_vat_b", 0.45, 0.9, [-1.6, 0.5, 1.3], "iron"),
        box("sugar_sack", [0.5, 0.45, 0.4], [1.6, 0.25, -1.5], "cloth"),
    ],
    "southbank_pawn_backroom": [
        box("pawn_cage", [1.2, 1.5, 0.08], [0.0, 1.2, -2.4], "iron"),
        box("ticket_board", [0.7, 0.5, 0.04], [2.15, 1.6, 0.4], "paper"),
    ],
    "blackfriars_north_skiff": [
        box("skiff_hull", [2.4, 0.4, 0.8], [0.2, 0.12, -3.2], "wood"),
        cylinder("skiff_pole", 0.04, 2.2, [1.3, 1.1, -2.4], "wood"),
    ],
    "north_bank_coal_culvert": [
        box("culvert_arch", [1.6, 1.4, 0.24], [-2.3, 0.7, -1.2], "brick"),
        box("coal_barge", [2.4, 0.35, 1.0], [0.2, 0.12, -3.3], "slate"),
    ],
    "drydock_ferry_hut": [
        box("drydock_step", [3.4, 0.8, 0.4], [0.0, 0.4, -3.0], "stone"),
        box("ferry_hut_roof", [1.7, 0.1, 1.4], [2.3, 1.8, 2.3], "wood"),
    ],
    "math_society_side_hall": [
        box("blackboard", [1.8, 1.2, 0.06], [0.0, 1.7, -2.42], "slate"),
        box("chalk_tray", [0.6, 0.06, 0.1], [0.0, 1.05, -2.35], "wood"),
    ],
    "red_lamp_pier": [
        cylinder("red_lamp_mast", 0.07, 2.0, [-2.2, 1.05, -1.6], "iron"),
        box("red_lamp_head", [0.28, 0.28, 0.28], [-2.2, 2.15, -1.6], "ember"),
    ],
    "rope_store_east": [
        cylinder("rope_coil_c", 0.4, 0.28, [-2.2, 0.18, 1.6], "cloth"),
        box("rope_wall", [1.4, 1.2, 0.2], [2.2, 0.8, 1.8], "cloth"),
    ],
    "greenwich_flatboat": [
        box("flatboat_thwart", [0.7, 0.08, 0.3], [-0.5, 0.46, -1.2], "wood"),
        cylinder("flatboat_oar", 0.035, 2.0, [-0.95, 0.55, 0.4], "wood"),
    ],
    "greenwich_winch_shed": [
        cylinder("winch_wheel", 0.45, 0.12, [1.7, 0.7, 1.2], "iron"),
        box("cable_drum", [0.7, 0.5, 0.7], [-2.1, 0.3, -1.2], "iron"),
    ],
    "greenwich_drain_culvert": [
        box("flood_sheet", [2.4, 0.06, 5.5], [0.0, 0.03, -1.2], "water"),
        box("gate_wheel_post", [0.16, 1.6, 0.16], [0.0, 0.9, -3.4], "iron"),
    ],
    "greenwich_coal_yard": [
        box("coal_stack_b", [1.8, 1.0, 1.3], [-2.3, 0.55, 0.2], "slate"),
        box("berth_post_b", [0.18, 1.4, 0.18], [2.2, 0.7, -1.8], "wood"),
    ],
    "saviour_culvert": [
        box("s14_grate", [1.8, 1.5, 0.08], [0.0, 0.8, -4.5], "iron"),
        box("culvert_water", [2.2, 0.05, 6.0], [0.0, 0.02, -0.4], "water"),
    ],
    "east_india_dock": [
        box("weigh_house_b", [1.6, 1.8, 1.3], [-2.4, 1.0, -0.2], "brick"),
        box("outer_gate_b", [2.2, 2.1, 0.1], [1.6, 1.1, 3.4], "iron"),
    ],
    "home_office_vault_anteroom": [
        box("vault_door_b", [1.3, 2.2, 0.12], [2.15, 1.15, -1.4], "iron"),
        box("anteroom_desk", [1.2, 0.75, 0.55], [-1.5, 0.42, 1.3], "wood"),
    ],
    "north_bank_customs_archive": [
        box("register_shelf", [1.5, 1.9, 0.3], [-2.15, 1.05, 0.8], "wood"),
        box("bound_register_a", [0.12, 0.32, 0.24], [-2.15, 1.7, 0.5], "paper"),
        box("bound_register_b", [0.12, 0.32, 0.24], [-2.15, 1.7, 0.8], "cloth"),
        box("bound_register_c", [0.12, 0.32, 0.24], [-2.15, 1.7, 1.1], "paper"),
        box("archive_label", [0.7, 0.28, 0.04], [0.0, 2.2, -2.42], "paper"),
    ],
    "side_street_clinic": [
        box("clinic_cabinet", [1.2, 1.7, 0.3], [-2.15, 0.95, 0.8], "wood"),
        box("exam_table", [1.4, 0.5, 0.6], [1.4, 0.3, 1.2], "cloth"),
    ],
    "pall_mall_medical_carriage": [
        box("medical_carriage", [1.6, 1.5, 2.2], [0.0, 0.85, -3.6], "slate"),
        cylinder("carriage_lamp", 0.08, 0.16, [0.7, 1.5, -2.5], "lamp"),
    ],
    "diogenes_visitor_room": [
        box("visitor_screen", [0.08, 1.6, 1.2], [-2.2, 0.9, 0.2], "cloth"),
        box("club_notice", [0.6, 0.4, 0.04], [2.15, 1.7, -1.6], "paper"),
    ],
    "diogenes_cold_hall": [
        box("cold_hearth_b", [1.4, 0.9, 0.4], [0.0, 0.5, -2.25], "stone"),
        box("hall_bench", [1.6, 0.4, 0.45], [1.5, 0.25, 1.3], "wood"),
    ],
    "whitehall_mail_sorting": [
        box("pigeonhole_bank", [1.8, 1.7, 0.28], [2.15, 0.95, -1.2], "wood"),
        box("mail_sack_b", [0.5, 0.55, 0.35], [-1.6, 0.3, 1.3], "cloth"),
    ],
    "dover_mail_train": [
        box("compartment_window", [0.06, 0.55, 0.8], [-1.14, 1.2, 0.4], "glass"),
        box("mail_pouch", [0.4, 0.3, 0.25], [0.0, 0.55, -1.6], "cloth"),
    ],
    "dover_pier_3": [
        box("pier_shed", [1.8, 1.6, 1.4], [-2.3, 0.9, 2.2], "wood"),
        box("customs_notice", [0.6, 0.4, 0.04], [2.2, 1.6, 2.0], "paper"),
    ],
    "folkestone_harbor": [
        box("ticket_porch", [1.4, 1.7, 1.1], [-2.3, 0.95, 2.3], "wood"),
        box("harbor_boat", [2.2, 0.4, 0.8], [1.6, 0.15, -3.3], "wood"),
    ],
    "channel_packet_steerage": [
        box("bunk_a", [1.5, 0.2, 0.6], [-0.2, 0.55, -1.5], "cloth"),
        box("bunk_b", [1.5, 0.2, 0.6], [-0.2, 1.15, -1.5], "cloth"),
        cylinder("boiler_stack", 0.12, 1.5, [0.85, 0.85, 1.4], "iron"),
    ],
    "calais_quarantine_shed": [
        box("quarantine_gate", [1.4, 2.0, 0.08], [0.0, 1.05, 2.42], "iron"),
        box("number_board_b", [0.7, 0.4, 0.04], [2.15, 1.6, -1.5], "paper"),
    ],
    "dunkirk_pier_3": [
        box("pier_gangway", [0.6, 0.08, 2.0], [0.0, 0.16, -2.8], "wood"),
        box("barge_cabin", [1.3, 1.0, 1.0], [-2.2, 0.55, -2.4], "wood"),
    ],
    "dunkirk_customs_yard": [
        box("scale_shed", [1.6, 1.5, 1.2], [-2.3, 0.85, 2.2], "wood"),
        box("weigh_platform", [1.4, 0.12, 1.1], [1.6, 0.1, -0.4], "iron"),
    ],
    "south_dock_water_tower": [
        cylinder("water_cistern", 0.75, 0.9, [0.0, 2.6, -0.6], "iron"),
        box("tower_stair", [1.0, 1.6, 1.4], [1.5, 0.8, 1.0], "brick"),
    ],
    "city_bookshop": [
        box("book_row_a", [1.4, 0.7, 0.22], [-2.15, 1.4, -1.2], "paper"),
        box("book_row_b", [1.4, 0.7, 0.22], [2.15, 1.4, -1.2], "cloth"),
        box("shop_counter", [1.6, 0.9, 0.45], [0.0, 0.5, 1.6], "wood"),
    ],
    "opera_carriage_shed": [
        box("opera_carriage", [1.6, 1.5, 2.1], [0.0, 0.85, -3.5], "wood"),
        box("prop_flat", [1.2, 1.6, 0.08], [1.3, 0.9, 2.2], "cloth"),
    ],
    "east_pier_gangway": [
        box("passenger_gangway", [0.8, 0.08, 2.4], [0.0, 0.18, -2.6], "wood"),
        box("waiting_bench", [1.2, 0.4, 0.4], [-2.2, 0.25, 0.4], "wood"),
    ],
    "channel_ferry": [
        box("ferry_bunk", [1.4, 0.25, 0.6], [-0.2, 0.7, -1.4], "cloth"),
        box("porthole_b", [0.06, 0.3, 0.3], [-1.14, 1.2, 0.2], "glass"),
    ],
    "calais_breakwater": [
        box("breakwater_wall", [4.2, 0.9, 0.4], [0.0, 0.4, -3.6], "stone"),
        box("customs_porch_b", [1.6, 1.8, 1.2], [-2.3, 1.0, 2.3], "wood"),
    ],
    "calais_station": [
        box("platform_edge_b", [6.0, 0.14, 0.35], [0.0, 0.06, -3.5], "stone"),
        box("freight_wagon", [1.8, 1.2, 1.1], [2.2, 0.7, -1.6], "wood"),
    ],
    "paris_express": [
        box("dining_hatch_b", [0.9, 1.0, 0.08], [0.0, 1.05, -2.15], "wood"),
        box("express_window", [0.06, 0.5, 0.7], [-1.14, 1.15, 0.3], "glass"),
    ],
    "paris_opera_cellar_box": [
        box("box_rail_b", [1.8, 0.1, 0.1], [0.0, 0.95, -1.8], "wood"),
        box("velvet_seat_b", [0.55, 0.45, 0.55], [1.3, 0.28, -1.2], "cloth"),
    ],
    "seine_culvert_barge": [
        box("seine_barge", [2.4, 0.4, 0.9], [0.0, 0.15, -3.3], "slate"),
        cylinder("culvert_mouth", 0.32, 1.0, [-2.3, 0.4, 0.2], "brick"),
    ],
    "whitehall_colonnade_box": [
        cylinder("column_c", 0.2, 2.6, [-2.2, 1.3, -1.4], "stone"),
        cylinder("column_d", 0.2, 2.6, [2.2, 1.3, -1.4], "stone"),
    ],
    "blackfriars_arch": [
        box("arch_pier_b", [0.7, 2.3, 0.7], [1.1, 1.15, -2.4], "stone"),
        box("wet_step_b", [2.4, 0.12, 0.5], [0.0, 0.06, 2.8], "wet"),
    ],
    "blackfriars_coal_ferry": [
        box("coal_pile_b", [1.5, 0.8, 1.1], [-2.2, 0.45, 0.4], "slate"),
        box("green_lamp_box", [0.2, 0.24, 0.2], [0.4, 1.3, -2.5], "glass"),
    ],
    "fleet_street_press_cellar": [
        box("press_bed_b", [1.5, 0.8, 0.9], [1.5, 0.45, -1.2], "iron"),
        box("coal_vault", [1.0, 0.7, 0.8], [-1.8, 0.4, 1.3], "slate"),
    ],
    "east_end_print_shop": [
        cylinder("type_drum", 0.28, 1.0, [-1.6, 0.55, -1.2], "iron"),
        box("proof_line", [1.2, 0.04, 0.4], [0.2, 0.78, -0.4], "paper"),
    ],
    "river_gate_paper_shed": [
        box("paper_stack", [0.8, 0.6, 0.6], [-2.2, 0.35, 1.6], "paper"),
        box("forme_rack_b", [1.2, 1.3, 0.28], [2.2, 0.75, -1.2], "wood"),
    ],
    "yard_herb_stall": [
        box("herb_bunch_a", [0.28, 0.55, 0.22], [-1.35, 1.45, -1.7], "cloth"),
        box("herb_bunch_b", [0.24, 0.6, 0.2], [-0.95, 1.48, -1.7], "cloth"),
        box("herb_bunch_c", [0.22, 0.5, 0.2], [-0.55, 1.42, -1.7], "paper"),
        box("stall_sign", [0.9, 0.32, 0.05], [-1.0, 2.05, -1.45], "paper"),
    ],
    "yard_archive_tea_room": [
        cylinder("tea_urn_b", 0.16, 0.4, [1.5, 1.0, 1.4], "iron"),
        box("file_shelf", [1.4, 1.5, 0.28], [-2.15, 0.85, -1.2], "wood"),
    ],
    "yard_evidence_room": [
        box("evidence_shelf_b", [1.5, 1.6, 0.28], [2.15, 0.9, 0.6], "wood"),
        box("sealed_tin_b", [0.28, 0.18, 0.2], [0.3, 0.86, -0.3], "iron"),
    ],
    "southbank_bonded_store": [
        box("bonded_stack", [1.1, 1.0, 0.9], [-1.8, 0.55, -1.2], "wood"),
        box("bond_seal", [0.3, 0.2, 0.04], [2.15, 1.5, 0.4], "cloth"),
    ],
    "southbank_ferry_slip": [
        box("slip_barge", [2.3, 0.35, 0.8], [0.1, 0.12, -3.4], "wood"),
        box("slip_plank_b", [0.7, 0.08, 2.2], [0.0, 0.1, -2.2], "wood"),
    ],
    "rotherhithe_dock_gate": [
        box("dock_gate_b", [2.2, 2.1, 0.1], [0.0, 1.1, 4.0], "iron"),
        cylinder("caisson_post", 0.12, 1.4, [-2.3, 0.7, -1.4], "iron"),
    ],
    "whitehall_audit_archive": [
        box("sealed_cabinet_b", [1.1, 1.9, 0.36], [-2.15, 1.0, 0.6], "iron"),
        box("audit_file", [0.3, 0.08, 0.4], [1.4, 0.86, 1.2], "paper"),
    ],
    "clara_lodgings": [
        box("sitting_curtain", [1.6, 1.7, 0.06], [0.0, 1.5, -2.42], "cloth"),
        box("lodging_sofa", [1.5, 0.45, 0.6], [1.4, 0.28, 1.2], "cloth"),
    ],
    "southbank_contract_pawn": [
        box("deed_cabinet", [0.9, 1.5, 0.36], [-2.15, 0.85, -1.2], "wood"),
        box("pawn_gate", [1.1, 1.8, 0.06], [2.2, 0.95, 0.6], "iron"),
    ],
    "yard_north_archive": [
        box("archive_stack_b", [1.6, 2.0, 0.3], [2.15, 1.1, 0.6], "wood"),
        box("reading_stand_b", [0.6, 0.95, 0.4], [-1.5, 0.52, 1.3], "wood"),
    ],
    "yard_west_copy_room": [
        box("iron_cabinet_b", [0.9, 1.7, 0.4], [-2.15, 0.9, -1.2], "iron"),
        cylinder("copy_stove", 0.24, 0.55, [1.6, 0.32, 1.3], "iron"),
    ],
    "customs_seal_hall": [
        box("seal_table", [2.0, 0.75, 0.7], [0.0, 0.42, -1.5], "wood"),
        cylinder("seal_brazier", 0.22, 0.45, [-1.8, 0.26, 1.3], "iron"),
    ],
    "black_goose_berth": [
        cylinder("goose_pile", 0.16, 1.2, [-2.3, 0.5, -1.4], "wood"),
        box("tide_step", [1.6, 0.12, 0.5], [0.2, 0.06, -2.4], "wet"),
    ],
    "st_thomas_drug_store": [
        box("drug_shelf_b", [1.5, 1.6, 0.28], [2.15, 0.9, 0.6], "wood"),
        cylinder("drug_bottle", 0.06, 0.22, [2.0, 1.8, 0.6], "glass"),
    ],
    "st_thomas_boiler_shed": [
        cylinder("boiler_drum", 0.5, 1.3, [-2.2, 0.75, 2.0], "iron"),
        box("coal_cart", [1.2, 0.55, 0.7], [1.6, 0.32, 0.4], "wood"),
    ],
    "palmer_street_alley": [
        box("fog_carriage", [1.5, 1.4, 2.0], [0.0, 0.8, -3.8], "slate"),
        cylinder("alley_gas_lamp", 0.06, 2.3, [-1.5, 1.15, 1.4], "iron"),
    ],
    "palmer_street_culvert": [
        box("grocery_stall", [1.1, 1.0, 0.6], [1.2, 0.55, -2.4], "wood"),
        box("culvert_grate", [1.2, 1.0, 0.1], [0.0, 0.55, -5.2], "iron"),
    ],
    "upstream_coal_shed_3": [
        box("coal_shed_3", [1.8, 1.8, 1.4], [2.3, 1.0, 2.3], "brick"),
        box("sluice_gate_b", [1.5, 1.3, 0.1], [0.0, 0.7, -3.3], "iron"),
    ],
    "black_sparrow_berth": [
        box("stove_shed_b", [1.4, 1.4, 1.2], [-2.3, 0.8, 2.2], "wood"),
        cylinder("cold_stove_b", 0.22, 0.55, [-2.3, 0.35, 2.2], "iron"),
    ],
    "rotherhithe_salt_lane": [
        cylinder("salt_furnace_b", 0.45, 1.1, [-2.2, 0.6, 1.8], "brick"),
        box("salt_stack", [0.8, 0.5, 0.6], [1.6, 0.3, 0.4], "paper"),
    ],
    "royal_medical_society": [
        box("society_desk", [1.4, 0.75, 0.6], [-1.5, 0.42, -1.2], "wood"),
        box("society_stair_b", [1.2, 1.4, 1.6], [1.8, 0.7, 1.2], "wood"),
    ],
    "unregistered_brick_warehouse": [
        box("brick_ledger_rack", [1.2, 1.5, 0.28], [-2.15, 0.85, 0.6], "wood"),
        box("cellar_drain", [0.8, 0.3, 0.3], [1.6, 0.15, -2.1], "brick"),
    ],
    "pall_mall_club_tea_room": [
        box("club_tea_table", [0.9, 0.6, 0.9], [-1.5, 0.35, 1.2], "wood"),
        cylinder("club_teapot", 0.12, 0.18, [-1.5, 0.74, 1.2], "paper"),
    ],
    "abandoned_coal_works": [
        box("works_hut", [1.5, 1.5, 1.2], [-2.3, 0.85, 2.2], "wood"),
        box("river_step", [1.6, 0.16, 0.5], [0.0, 0.08, -2.4], "stone"),
    ],
    "treasury_warehouse_13": [
        box("door_13", [1.4, 2.0, 0.1], [2.15, 1.05, 1.6], "iron"),
        cylinder("lead_furnace_b", 0.38, 0.85, [-2.1, 0.48, 1.4], "iron"),
    ],
    "treasury_north_alley": [
        box("postern_gate_b", [1.5, 2.0, 0.08], [0.0, 1.05, -5.3], "iron"),
        cylinder("treasury_lamp", 0.06, 2.2, [-1.5, 1.1, 1.2], "iron"),
    ],
    "whitehall_courtyard": [
        cylinder("court_column", 0.18, 2.5, [2.15, 1.25, -1.4], "stone"),
        box("duty_board", [0.7, 0.5, 0.05], [-2.15, 1.6, 0.6], "paper"),
    ],
    "whitehall_stationery_vault": [
        box("stationery_stack", [1.2, 1.5, 0.3], [2.15, 0.85, 0.8], "paper"),
        box("vault_stair", [1.0, 1.1, 1.3], [-1.6, 0.55, 1.3], "brick"),
    ],
}


def props_for(slug: str) -> list[dict]:
    if slug not in PROPS:
        raise KeyError(f"no props for {slug}")
    if slug not in LANDMARKS:
        raise KeyError(f"no landmark for {slug}")
    return list(PROPS[slug]) + list(LANDMARKS[slug])
