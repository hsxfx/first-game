#!/usr/bin/env python3
"""Add V03–V05 blockout layouts, reused-map markers, and staging.

Reads converted story scenes for location ids and cast lists only.
Does not copy script dialogue. Original geometry. MIT.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STORY_BRANCH = "origin/cursor/opening-story-data-2ff0"

# Same physical place as an existing V01 map, even when the script id differs.
REUSE = {
    "LOC_whitechapel_apothecary": "whitechapel_apothecary",
    "LOC_WHITECHAPEL_BACKROOM": "whitechapel_apothecary",
    "loc_harold_apothecary_backroom": "whitechapel_apothecary",
    "loc_whitechapel_apothecary_backroom": "whitechapel_apothecary",
    "LOC_BAKER_ST_221B": "baker_street_221b",
    "loc_221b_living_room": "baker_street_221b",
    "loc_221b_sitting_room_night": "baker_street_221b",
    "loc_baker_street_221b_interior": "baker_street_221b",
    "loc_baker_street_221b_living_room": "baker_street_221b",
    "LOC_lestrade_study": "lestrade_study",
    "LOC_LESTRADE_STUDY": "lestrade_study",
    "LOC_moriarty_salon": "moriarty_salon_inner",
    "loc_mayfair_salon_inner": "moriarty_salon_inner",
    "LOC_MAYFAIR_SALON_STUDY": "moriarty_salon_inner",
    "LOC_diogenes_annex": "diogenes_annex_parlor",
    "LOC_DIOGENES_ANNEX": "diogenes_annex_parlor",
    "LOC_diogenes_side_room": "diogenes_annex_parlor",
    "loc_diogenes_outer_room": "diogenes_annex_parlor",
    "loc_southbank_clinic_night": "southbank_clinic",
    "loc_opera_wardrobe_basement": "royal_opera_dressing_room",
}

# Scene-level overrides when one location id covers two rooms.
SCENE_MAP = {
    "V04_S05": "lestrade_parlor",  # Lestrade house side parlor
    "V04_S16": "lestrade_study",  # night parlor and hidden-door study
}

# Location ids that share one new map.
NEW_MAPS = [
    {
        "slug": "whitechapel_apothecary_cellar",
        "id": "loc_whitechapel_apothecary_cellar",
        "title": "Whitechapel apothecary cellar strongroom",
        "kind": "cellar",
        "notes": "Underground bolted room under Harold's pharmacy.",
    },
    {
        "slug": "paddington_station_platform",
        "id": "LOC_paddington_station_platform",
        "title": "Paddington first-class platform and carriage porch",
        "kind": "platform",
        "notes": "Open platform, canopy, and southbound carriage door.",
    },
    {
        "slug": "paddington_freight_shed",
        "id": "loc_paddington_freight_shed",
        "title": "Paddington west freight shed and sooty platform",
        "kind": "shed",
        "notes": "Half-open goods shed west of the passenger platforms.",
    },
    {
        "slug": "baskerville_hall_parlor",
        "id": "LOC_baskerville_hall_parlor",
        "title": "Baskerville Hall stone-hearth parlor",
        "kind": "parlor",
        "notes": "Manor side parlor and later hearth sitting.",
    },
    {
        "slug": "baskerville_guest_room",
        "id": "LOC_baskerville_guest_room",
        "title": "Baskerville Hall upstairs guest room",
        "kind": "room",
        "notes": "Guest room desk under an oil lamp.",
    },
    {
        "slug": "baskerville_backyard_gate",
        "id": "LOC_baskerville_backyard_gate",
        "title": "Baskerville Hall backyard drain and iron gate",
        "kind": "yard",
        "notes": "Rear yard, drain, and old iron gate.",
    },
    {
        "slug": "baskerville_cellar",
        "id": "LOC_BASKERVILLE_CELLAR",
        "title": "Baskerville servant passage and conservatory cellar",
        "kind": "cellar",
        "notes": "Service passage down to the glasshouse cellar.",
    },
    {
        "slug": "grimpen_mire_wall",
        "id": "LOC_grimpen_mire_wall",
        "title": "Grimpen mire edge wall and ruined sheepfold",
        "kind": "moor",
        "notes": "Low stone wall and broken sheepfold at the mire edge.",
    },
    {
        "slug": "grimpen_mire_trail",
        "id": "LOC_grimpen_mire_trail",
        "title": "Grimpen mire stone-path fork",
        "kind": "moor",
        "notes": "Fork in the moor path above the mire.",
    },
    {
        "slug": "grimpen_causeway",
        "id": "LOC_GRIMPEN_CAUSEWAY",
        "title": "Grimpen ruined causeway and hunter post",
        "kind": "moor",
        "notes": "Broken stone causeway and a hunter hide.",
    },
    {
        "slug": "merripit_conservatory",
        "id": "LOC_merripit_conservatory",
        "title": "Merripit House glass conservatory and bog path",
        "kind": "glasshouse",
        "notes": "Glass house opening onto a marsh path.",
    },
    {
        "slug": "black_tor_hut",
        "id": "LOC_black_tor_hut",
        "title": "Black Tor ruined stone hut",
        "kind": "hut",
        "notes": "Half-roofed stone hut on the tor.",
    },
    {
        "slug": "dartmoor_tin_mine",
        "id": "LOC_DARTMOOR_TIN_MINE",
        "title": "Abandoned Dartmoor tin-mine mouth",
        "kind": "mine",
        "notes": "Mine mouth above the Grimpen mire.",
    },
    {
        "slug": "princetown_post",
        "id": "LOC_PRINCETOWN_POST",
        "title": "Princetown stone bridge and post office",
        "kind": "street",
        "notes": "Town bridge and the small post office.",
    },
    {
        "slug": "anchor_bell_backroom",
        "id": "LOC_anchor_bell_backroom",
        "title": "Anchor and Bell inn upstairs back room",
        "kind": "room",
        "notes": "Locked upstairs room at the south-bank inn.",
    },
    {
        "slug": "mayfair_underground_salon",
        "id": "LOC_mayfair_underground_salon",
        "title": "Mayfair underground auction hall",
        "kind": "hall",
        "notes": "Basement auction room under the Mayfair house.",
    },
    {
        "slug": "mayfair_conservatory_tea",
        "id": "loc_mayfair_conservatory_tea",
        "title": "Mayfair Moriarty glasshouse and tea room",
        "kind": "glasshouse",
        "notes": "Conservatory tea tables at the Mayfair house.",
    },
    {
        "slug": "mayfair_cellar_ledger",
        "id": "loc_mayfair_cellar_ledger",
        "title": "Mayfair cellar ledger room and cold hearth",
        "kind": "cellar",
        "notes": "Underground account room with a cold fireplace.",
    },
    {
        "slug": "southbank_barge_wharf",
        "id": "LOC_southbank_barge_wharf",
        "title": "Thames south barge wharf, berth 157",
        "kind": "wharf",
        "notes": "Open barge berth on the south bank.",
    },
    {
        "slug": "southwark_customs_pier",
        "id": "LOC_SOUTHWARK_CUSTOMS_PIER",
        "title": "Southwark customs pier warehouse and side passage",
        "kind": "warehouse",
        "notes": "Customs warehouse and side corridor on the pier.",
    },
    {
        "slug": "southbank_salt_warehouse",
        "id": "loc_southbank_salt_warehouse",
        "title": "South bank ruined salt warehouse and fog jetty",
        "kind": "warehouse",
        "notes": "Disused salt store and timber jetty at berth 3.",
    },
    {
        "slug": "southbank_print_warehouse",
        "id": "loc_southbank_print_warehouse",
        "title": "South bank print-works dark room",
        "kind": "cellar",
        "notes": "Closed dark room inside the old print warehouse.",
    },
    {
        "slug": "thames_culvert_gate",
        "id": "loc_thames_culvert_gate",
        "title": "Thames underground culvert iron gate",
        "kind": "culvert",
        "notes": "Brick culvert and iron sluice gate.",
    },
    {
        "slug": "scotland_yard_archive",
        "id": "LOC_SCOTLAND_YARD_ARCHIVE",
        "title": "Scotland Yard underground evidence archive",
        "kind": "archive",
        "notes": "Basement archive stacks under the Yard.",
    },
    {
        "slug": "scotland_yard_evidence_corridor",
        "id": "loc_scotland_yard_evidence_corridor",
        "title": "Scotland Yard evidence corridor and registry",
        "kind": "corridor",
        "notes": "Second-floor evidence corridor used again at the east wing.",
    },
    {
        "slug": "scotland_yard_east_wing",
        "id": "loc_scotland_yard_east_wing",
        "title": "Scotland Yard east wing outer office",
        "kind": "office",
        "notes": "Lestrade outer office and corridor archive window.",
    },
    {
        "slug": "scotland_yard_clocktower_vault",
        "id": "loc_scotland_yard_clocktower_vault",
        "title": "Scotland Yard clock-tower detention check room",
        "kind": "vault",
        "notes": "Ground room under the old clock tower.",
    },
    {
        "slug": "scotland_yard_record_annex",
        "id": "loc_scotland_yard_record_annex",
        "title": "Scotland Yard old-building record side hall",
        "kind": "archive",
        "notes": "Second-floor record hall in the old Yard building.",
    },
    {
        "slug": "covent_garden_box",
        "id": "LOC_COVENT_GARDEN_BOX",
        "title": "Royal Opera second-floor private box",
        "kind": "box",
        "notes": "Private box above the Covent Garden house.",
    },
    {
        "slug": "opera_cloakroom",
        "id": "loc_opera_cloakroom_night",
        "title": "Royal Opera underground cloakroom and prop passage",
        "kind": "corridor",
        "notes": "Night cloakroom and prop corridor under the opera.",
    },
    {
        "slug": "briony_lodge_upstairs",
        "id": "loc_briony_lodge_upstairs",
        "title": "Briony Lodge upstairs dressing table and desk",
        "kind": "room",
        "notes": "Upstairs private room at Briony Lodge.",
    },
    {
        "slug": "whitehall_cabinet",
        "id": "loc_whitehall_cabinet_night",
        "title": "Whitehall Home Office cold hall and archive closet",
        "kind": "office",
        "notes": "Night hall and locked archive closet.",
    },
    {
        "slug": "whitehall_teahouse",
        "id": "loc_whitehall_teahouse_secret",
        "title": "Pall Mall Whitehall side-corridor tea room",
        "kind": "room",
        "notes": "Small tea room at the end of the foreign-office passage.",
    },
    {
        "slug": "diogenes_inner_room",
        "id": "loc_diogenes_inner_room",
        "title": "Diogenes Club inner room",
        "kind": "parlor",
        "notes": "Inner club room, distinct from the annex sitting room.",
    },
    {
        "slug": "diogenes_back_corridor",
        "id": "LOC_DIOGENES_BACK_CORRIDOR",
        "also_ids": ["loc_diogenes_corridor_night"],
        "title": "Diogenes Club back corridor and warm side room",
        "kind": "corridor",
        "notes": "Back corridor warming room used by day and night ids.",
    },
    {
        "slug": "diogenes_tea_gallery",
        "id": "loc_diogenes_tea_gallery",
        "title": "Diogenes Club upstairs tea gallery",
        "kind": "corridor",
        "notes": "Tea gallery outside the upstairs silence hall.",
    },
    {
        "slug": "dover_old_customs_shed",
        "id": "loc_dover_old_customs_shed",
        "title": "Dover west-breakwater old customs brick store",
        "kind": "warehouse",
        "notes": "Old customs brick shed on the west breakwater.",
    },
    {
        "slug": "dover_west_breakwater_shed",
        "id": "loc_dover_west_breakwater_shed",
        "title": "Dover west-breakwater jetty and oil-lamp shed",
        "kind": "wharf",
        "notes": "Outer breakwater jetty and lamp shed.",
    },
    {
        "slug": "night_train_compartment",
        "id": "loc_basel_meiringen_night_train",
        "also_ids": ["loc_dover_london_night_comp"],
        "title": "Night first-class railway compartment",
        "kind": "train",
        "notes": "Shared compartment blockout for the Basel and Dover night trains.",
    },
    {
        "slug": "meiringen_englischer_hof_room",
        "id": "loc_meiringen_englischer_hof_room",
        "title": "Englischer Hof falls-facing guest room",
        "kind": "room",
        "notes": "Second-floor guest room facing the falls.",
    },
    {
        "slug": "meiringen_englischer_hof_suite",
        "id": "loc_meiringen_englischer_hof_suite",
        "title": "Englischer Hof upstairs suite",
        "kind": "parlor",
        "notes": "Larger upstairs suite at the same hotel.",
    },
    {
        "slug": "meiringen_post_office_loft",
        "id": "loc_meiringen_post_office_loft",
        "title": "Meiringen old post-office stable loft",
        "kind": "hut",
        "notes": "Stable loft and wooden gallery behind the old post office.",
    },
    {
        "slug": "meiringen_chalet_study",
        "id": "loc_meiringen_chalet_study",
        "title": "Meiringen rented chalet study",
        "kind": "room",
        "notes": "Closed study in the hillside rented chalet.",
    },
    {
        "slug": "meiringen_telegraph_office",
        "id": "loc_meiringen_telegraph_office",
        "title": "Meiringen telegraph and post counter",
        "kind": "office",
        "notes": "Town telegraph counter and side passage.",
    },
    {
        "slug": "meiringen_abbey_inn_attic",
        "id": "loc_meiringen_abbey_inn_attic",
        "title": "Meiringen abbey inn attic",
        "kind": "hut",
        "notes": "Attic room at the old abbey inn.",
    },
    {
        "slug": "reichenbach_north_ridge_shed",
        "id": "loc_reichenbach_north_ridge_shed",
        "title": "Reichenbach north ridge pines and abandoned shed",
        "kind": "hut",
        "notes": "Mountain path, pines, and a ruined wooden shed.",
    },
    {
        "slug": "reichenbach_mule_path",
        "id": "loc_reichenbach_mule_path_bend",
        "title": "Reichenbach mule path and timber bend",
        "kind": "cliff",
        "notes": "Wet stone mule path and wooden staging at the bend.",
    },
    {
        "slug": "reichenbach_north_cliff",
        "id": "loc_reichenbach_north_cliff_ledge",
        "title": "Reichenbach north pine cliff ledge",
        "kind": "cliff",
        "notes": "North-side ledge above the falls path.",
    },
    {
        "slug": "reichenbach_falls_cliff",
        "id": "loc_reichenbach_falls_cliff_gap",
        "title": "Reichenbach falls narrow cliff and broken rail",
        "kind": "cliff",
        "notes": "Narrow cliff path and the gap in the iron rail.",
    },
    {
        "slug": "zurich_vault_chamber",
        "id": "loc_zurich_vault_chamber",
        "title": "Zurich safe-deposit vault side chamber",
        "kind": "vault",
        "notes": "Underground side chamber off the vault.",
    },
    {
        "slug": "paris_gare_du_nord_lounge",
        "id": "loc_paris_gare_du_nord_lounge",
        "title": "Paris Gare du Nord private waiting room",
        "kind": "room",
        "notes": "Locked upstairs waiting compartment at the Paris station.",
    },
]

# Extra location ids that reuse a new map under another id.
NEW_ALIASES = {
    "loc_lestrade_study_night": "lestrade_study",
}

REUSE_SPOTS = {
    "whitechapel_apothecary": {
        "y": 0.0,
        "spawn": [0.0, 0.0, 1.7],
        "stands": [[0.55, 0.0, 0.15], [1.45, 0.0, 1.05], [-1.2, 0.0, -0.9], [-0.2, 0.0, -0.2]],
    },
    "baker_street_221b": {
        "y": 2.9,
        "spawn": [0.25, 2.9, -5.35],
        "stands": [[-1.25, 2.9, -9.05], [1.35, 2.9, -8.15], [-0.15, 2.9, -7.55], [2.05, 2.9, -7.35]],
    },
    "lestrade_study": {
        "y": 0.0,
        "spawn": [0.0, 0.15, 3.1],
        "stands": [[0.2, 0.0, 1.15], [-0.25, 0.0, -0.75], [1.15, 0.0, 1.4], [-1.1, 0.0, -0.2]],
    },
    "lestrade_parlor": {
        "y": 0.0,
        "spawn": [-1.3, 0.0, 0.5],
        "stands": [[-1.6, 0.0, -1.4], [1.2, 0.0, -0.15], [0.15, 0.0, 1.6], [0.4, 0.0, -0.8]],
    },
    "moriarty_salon_inner": {
        "y": 0.0,
        "spawn": [0.1, 0.0, 1.4],
        "stands": [[-0.35, 0.0, -0.55], [0.85, 0.0, -0.95], [2.2, 0.0, 0.45], [-1.6, 0.0, 0.3]],
    },
    "diogenes_annex_parlor": {
        "y": 0.0,
        "spawn": [0.0, 0.0, 1.5],
        "stands": [[1.1, 0.0, -0.15], [-1.4, 0.0, 1.0], [0.15, 0.0, -0.7], [-0.6, 0.0, 0.2]],
    },
    "southbank_clinic": {
        "y": 0.0,
        "spawn": [0.0, 0.0, 1.55],
        "stands": [[0.15, 0.0, -0.75], [1.1, 0.0, -1.65], [0.2, 0.0, -1.15], [-1.2, 0.0, 0.2]],
    },
    "royal_opera_dressing_room": {
        "y": 0.0,
        "spawn": [0.0, 0.0, 1.5],
        "stands": [[-1.3, 0.0, -1.15], [-0.25, 0.0, -0.55], [1.1, 0.0, -0.2], [0.6, 0.0, 0.7]],
    },
}

def location_props(slug: str) -> list[dict]:
    """Simple original props that make each new room read as its place."""
    props = {
        "paddington_station_platform": [
            box("dest_board", [0.12, 1.15, 2.2], [-5.0, 1.9, 1.9], "paper", "prop"),
            box("dest_post_l", [0.1, 1.3, 0.1], [-5.0, 0.95, 1.0], "iron", "prop"),
            box("dest_post_r", [0.1, 1.3, 0.1], [-5.0, 0.95, 2.8], "iron", "prop"),
            box("luggage_cart", [1.1, 0.7, 0.6], [4.6, 0.65, 1.6], "wood", "prop"),
            box("platform_no", [0.5, 0.5, 0.08], [6.8, 1.6, 2.5], "lamp", "prop"),
            cyl("milk_churn", 0.22, 0.7, [-6.4, 0.65, 1.2], "iron", "prop"),
        ],
        "paddington_freight_shed": [
            box("coal_heap", [1.8, 0.7, 1.4], [-2.4, 0.35, 2.4], "slate", "prop"),
            box("hand_truck", [0.7, 0.9, 0.5], [2.6, 0.45, 1.8], "iron", "prop"),
            box("signal_lamp", [0.22, 0.4, 0.22], [3.2, 1.4, -2.8], "lamp", "prop"),
            box("waybill_board", [1.2, 0.8, 0.08], [0.0, 1.7, -3.7], "paper", "prop"),
        ],
        "baskerville_hall_parlor": [
            box("stone_mantel", [2.2, 0.25, 0.4], [0.0, 1.45, -2.7], "stone", "prop"),
            box("gun_rack", [0.2, 1.4, 0.8], [-3.2, 1.3, -1.6], "wood_dark", "prop"),
            box("portrait", [0.9, 1.2, 0.08], [2.8, 1.9, -2.85], "cloth", "prop"),
            box("hound_block", [0.7, 0.55, 0.35], [2.4, 0.28, 1.8], "stone", "prop"),
        ],
        "baskerville_guest_room": [
            box("washstand", [0.7, 0.8, 0.45], [2.1, 0.4, 1.5], "wood", "prop"),
            box("travel_trunk", [0.9, 0.5, 0.55], [-2.0, 0.25, 1.5], "wood_dark", "prop"),
            box("oil_lamp_guest", [0.16, 0.35, 0.16], [-1.2, 0.96, -1.3], "lamp", "prop"),
            box("window_seat", [1.4, 0.4, 0.5], [0.2, 0.2, -2.0], "cloth", "prop"),
        ],
        "baskerville_backyard_gate": [
            box("kennel", [1.3, 0.9, 1.1], [-3.2, 0.45, 2.2], "wood", "prop"),
            box("water_butt", [0.7, 0.9, 0.7], [3.4, 0.45, 2.0], "wood_dark", "prop"),
            cyl("hitch_post", 0.1, 1.2, [2.2, 0.6, -2.6], "wood_dark", "prop"),
            box("drain_grate", [0.8, 0.06, 0.4], [0.4, 0.08, -2.4], "iron", "prop"),
        ],
        "baskerville_cellar": [
            box("wine_rack", [1.6, 1.5, 0.35], [-2.2, 0.75, 1.6], "wood_dark", "prop"),
            box("plant_pot_a", [0.4, 0.45, 0.4], [2.1, 0.22, 1.5], "brick", "prop"),
            box("plant_pot_b", [0.35, 0.4, 0.35], [2.5, 0.2, 1.1], "brick", "prop"),
            box("coal_scuttle", [0.4, 0.35, 0.3], [1.8, 0.18, -1.6], "iron", "prop"),
        ],
        "grimpen_mire_wall": [
            box("warning_post", [0.16, 1.3, 0.16], [2.4, 0.65, 2.2], "wood_dark", "prop"),
            box("broken_hurdle", [1.6, 0.7, 0.12], [-4.2, 0.4, 2.6], "wood", "prop"),
            box("bog_marker", [0.3, 0.9, 0.3], [3.6, 0.45, -2.4], "stone", "prop"),
        ],
        "grimpen_mire_trail": [
            box("fork_post", [0.14, 1.5, 0.14], [0.0, 0.75, 0.2], "wood_dark", "prop"),
            box("fork_arm_l", [0.9, 0.12, 0.08], [-0.45, 1.35, 0.2], "wood", "prop"),
            box("fork_arm_r", [0.9, 0.12, 0.08], [0.45, 1.2, 0.2], "wood", "prop"),
            box("stepping_stone", [0.6, 0.12, 0.5], [1.8, 0.06, 2.4], "stone", "prop"),
        ],
        "grimpen_causeway": [
            box("hunter_hide", [1.4, 1.1, 1.0], [-3.6, 0.55, 2.8], "wood_dark", "prop"),
            box("causeway_gap", [1.2, 0.2, 0.8], [1.6, 0.05, -2.8], "wet", "floor"),
            box("rifle_rest", [0.8, 0.5, 0.2], [-3.4, 0.7, 2.2], "wood", "prop"),
        ],
        "merripit_conservatory": [
            box("seed_bench", [2.2, 0.7, 0.6], [-2.6, 0.35, 1.8], "wood", "prop"),
            cyl("watering_can", 0.16, 0.4, [-1.4, 0.85, 1.8], "iron", "prop"),
            box("orchid_pot", [0.45, 0.5, 0.45], [3.0, 0.25, 1.6], "brick", "prop"),
            box("bog_mat", [1.6, 0.06, 1.2], [0.2, 0.04, 4.8], "wet", "prop"),
        ],
        "black_tor_hut": [
            box("cold_hearth", [1.1, 0.7, 0.4], [0.0, 0.35, -2.6], "stone", "prop"),
            box("stone_stack", [0.7, 0.6, 0.5], [-1.4, 0.3, -2.2], "stone", "prop"),
            box("blanket_roll", [0.7, 0.25, 0.3], [1.3, 0.15, 0.6], "cloth", "prop"),
        ],
        "dartmoor_tin_mine": [
            box("ore_cart", [1.2, 0.7, 0.8], [2.4, 0.4, 1.4], "iron", "prop"),
            box("rail_stub_l", [0.08, 0.08, 2.4], [2.1, 0.08, 0.2], "iron", "prop"),
            box("rail_stub_r", [0.08, 0.08, 2.4], [2.7, 0.08, 0.2], "iron", "prop"),
            box("spoil_heap", [1.6, 0.5, 1.2], [-2.8, 0.25, 1.6], "stone", "prop"),
        ],
        "princetown_post": [
            box("post_box", [0.45, 1.1, 0.4], [-3.4, 0.55, 2.8], "brick", "prop"),
            box("mail_sack", [0.5, 0.45, 0.4], [2.2, 0.22, 3.2], "cloth", "prop"),
            box("milestone", [0.35, 0.8, 0.25], [-1.8, 0.4, -2.6], "stone", "prop"),
        ],
        "anchor_bell_backroom": [
            box("inn_board", [1.1, 0.6, 0.08], [2.2, 1.8, -2.25], "wood", "prop"),
            box("tankard_table", [0.9, 0.7, 0.6], [1.6, 0.35, 1.4], "wood", "prop"),
            box("door_bar", [0.1, 0.1, 1.2], [2.35, 1.2, 1.7], "iron", "prop"),
            box("cot", [1.6, 0.4, 0.7], [-1.8, 0.2, 1.4], "cloth", "prop"),
        ],
        "mayfair_underground_salon": [
            box("easel", [0.7, 1.5, 0.12], [-3.6, 0.85, -2.4], "wood", "prop"),
            box("lot_card", [0.4, 0.5, 0.06], [-3.6, 1.3, -2.3], "paper", "prop"),
            box("rope_post_l", [0.1, 0.9, 0.1], [-1.6, 0.45, -1.6], "lamp", "prop"),
            box("rope_post_r", [0.1, 0.9, 0.1], [1.6, 0.45, -1.6], "lamp", "prop"),
            box("velvet_rope", [3.2, 0.06, 0.06], [0.0, 0.8, -1.6], "cloth", "prop"),
        ],
        "mayfair_conservatory_tea": [
            box("tea_service", [0.5, 0.12, 0.35], [1.4, 0.78, -0.4], "paper", "prop"),
            box("fern_pot_l", [0.5, 0.7, 0.5], [-3.2, 0.35, -2.2], "brick", "prop"),
            box("fern_pot_r", [0.5, 0.7, 0.5], [3.2, 0.35, -2.2], "brick", "prop"),
            box("tea_chair", [0.5, 0.8, 0.5], [2.2, 0.4, 0.4], "cloth", "prop"),
        ],
        "mayfair_cellar_ledger": [
            box("ledger_stack_a", [0.4, 0.25, 0.3], [-0.3, 0.9, -0.2], "paper", "prop"),
            box("ledger_stack_b", [0.35, 0.18, 0.28], [0.2, 0.86, -0.15], "paper", "prop"),
            box("iron_safe", [0.9, 1.2, 0.7], [2.2, 0.6, -1.8], "iron", "prop"),
            box("cold_hearth_ledger", [1.2, 1.0, 0.35], [0.0, 0.5, -2.2], "brick_dark", "prop"),
        ],
        "southbank_barge_wharf": [
            box("berth_board", [1.0, 0.45, 0.08], [-2.2, 1.3, 3.4], "paper", "prop"),
            cyl("rope_coil", 0.28, 0.18, [2.2, 0.4, 1.6], "cloth", "prop"),
            box("barge_hull", [3.2, 0.7, 1.4], [0.0, 0.1, -4.4], "wood_dark", "mass"),
            box("cargo_bale", [0.8, 0.55, 0.6], [-3.4, 0.5, 0.6], "cloth", "prop"),
        ],
        "southwark_customs_pier": [
            box("stamp_desk", [1.2, 0.8, 0.6], [-3.2, 0.4, 2.2], "wood", "prop"),
            box("seal_press", [0.35, 0.45, 0.3], [-3.2, 1.0, 2.2], "iron", "prop"),
            box("bonded_crate", [1.0, 0.9, 0.9], [3.4, 0.45, 2.0], "wood", "prop"),
            box("customs_board", [1.4, 0.6, 0.08], [0.0, 2.0, -3.8], "paper", "prop"),
        ],
        "southbank_salt_warehouse": [
            box("salt_sack_a", [0.7, 0.45, 0.45], [-3.4, 0.22, 2.2], "paper", "prop"),
            box("salt_sack_b", [0.7, 0.45, 0.45], [-2.6, 0.22, 2.4], "paper", "prop"),
            box("salt_bin", [1.4, 0.8, 0.8], [3.4, 0.4, 2.2], "wood", "prop"),
            box("jetty_plank", [1.8, 0.1, 0.4], [4.2, 0.2, -1.6], "wood", "prop"),
        ],
        "southbank_print_warehouse": [
            box("print_press", [1.1, 1.3, 0.8], [-1.8, 0.65, -1.6], "iron", "prop"),
            cyl("ink_drum", 0.28, 0.7, [2.0, 0.35, -1.6], "iron", "prop"),
            box("drying_rack", [1.6, 1.4, 0.12], [0.2, 1.0, 1.8], "wood", "prop"),
            box("type_case", [0.8, 0.2, 0.5], [1.6, 0.9, 0.6], "wood_dark", "prop"),
        ],
        "thames_culvert_gate": [
            cyl("sluice_wheel", 0.45, 0.12, [1.2, 1.5, -3.2], "iron", "prop"),
            box("channel", [1.2, 0.08, 6.0], [0.0, 0.02, 0.4], "slate", "floor"),
            box("gauge_board", [0.2, 1.2, 0.08], [-1.3, 0.8, -3.2], "paper", "prop"),
        ],
        "scotland_yard_archive": [
            box("evidence_box_a", [0.5, 0.35, 0.4], [0.8, 0.95, 0.4], "paper", "prop"),
            box("evidence_box_b", [0.45, 0.3, 0.35], [0.2, 0.92, 0.55], "paper", "prop"),
            box("tag_board", [1.0, 0.7, 0.06], [3.2, 1.7, -2.8], "paper", "prop"),
            box("sealed_crate", [0.8, 0.7, 0.6], [-3.0, 0.35, 2.0], "wood", "prop"),
        ],
        "scotland_yard_evidence_corridor": [
            box("registry_counter", [1.4, 0.9, 0.5], [0.0, 0.45, -4.4], "wood", "prop"),
            box("locker_bank", [0.4, 1.8, 1.6], [-1.3, 0.9, 2.4], "iron", "prop"),
            box("number_plate", [0.4, 0.25, 0.06], [1.4, 1.8, -4.8], "paper", "prop"),
        ],
        "scotland_yard_east_wing": [
            box("duty_board", [1.3, 0.9, 0.08], [-2.6, 1.8, -2.45], "paper", "prop"),
            box("nameplate", [0.7, 0.18, 0.06], [0.2, 1.3, -1.2], "lamp", "prop"),
            box("archive_sill", [1.2, 0.12, 0.3], [3.0, 1.0, -0.4], "wood", "prop"),
            box("visitor_bench", [1.4, 0.45, 0.4], [-2.2, 0.22, 1.6], "wood", "prop"),
        ],
        "scotland_yard_clocktower_vault": [
            box("clock_case", [0.8, 1.6, 0.4], [-1.8, 0.9, -1.8], "wood_dark", "prop"),
            cyl("clock_face", 0.28, 0.08, [-1.8, 1.5, -1.55], "paper", "prop"),
            box("detention_bench", [1.6, 0.45, 0.4], [1.4, 0.22, 1.4], "wood", "prop"),
            box("check_desk", [1.1, 0.75, 0.6], [0.0, 0.38, -1.4], "wood", "prop"),
        ],
        "scotland_yard_record_annex": [
            box("pigeonholes", [1.8, 1.6, 0.35], [-2.6, 1.0, -2.6], "wood", "prop"),
            box("card_index", [0.7, 0.4, 0.45], [1.6, 0.98, -1.2], "wood_dark", "prop"),
            box("bound_volume", [0.3, 0.12, 0.22], [0.4, 0.84, 0.4], "paper", "prop"),
        ],
        "covent_garden_box": [
            box("opera_glass_table", [0.5, 0.55, 0.4], [0.0, 0.28, 0.8], "wood", "prop"),
            box("programme_stand", [0.3, 0.7, 0.2], [1.5, 0.55, 0.9], "wood", "prop"),
            box("gilt_trim", [3.4, 0.08, 0.08], [0.0, 1.3, -1.7], "lamp", "prop"),
            box("box_curtain_r", [0.12, 2.2, 1.4], [1.9, 1.2, 0.4], "cloth", "prop"),
        ],
        "opera_cloakroom": [
            box("coat_hooks", [1.6, 0.12, 0.12], [-1.3, 1.7, 2.4], "wood", "prop"),
            box("costume_rack", [0.4, 1.6, 1.2], [3.4, 0.8, -2.2], "cloth", "prop"),
            box("prop_trunk", [0.9, 0.55, 0.6], [2.6, 0.28, -0.4], "wood_dark", "prop"),
            box("cloak_counter", [1.3, 0.9, 0.45], [0.0, 0.45, 3.6], "wood", "prop"),
        ],
        "briony_lodge_upstairs": [
            box("dressing_mirror", [0.8, 1.4, 0.08], [-2.2, 1.3, -2.2], "glass", "prop"),
            box("perfume_tray", [0.45, 0.08, 0.25], [-1.2, 0.82, -1.3], "lamp", "prop"),
            box("vanity_stool", [0.4, 0.45, 0.4], [-2.0, 0.22, -1.4], "cloth", "prop"),
            box("hat_box", [0.4, 0.3, 0.4], [2.0, 0.55, -0.6], "cloth", "prop"),
        ],
        "whitehall_cabinet": [
            box("dispatch_box", [0.45, 0.25, 0.3], [0.2, 0.92, -1.2], "cloth", "prop"),
            box("red_box", [0.4, 0.22, 0.28], [0.7, 0.9, -1.15], "brick", "prop"),
            box("umbrella_stand", [0.3, 0.7, 0.3], [-2.6, 0.35, 1.8], "iron", "prop"),
            box("archive_closet", [1.0, 2.0, 0.5], [2.6, 1.0, -2.1], "wood_dark", "prop"),
        ],
        "whitehall_teahouse": [
            cyl("tea_urn", 0.18, 0.45, [1.8, 1.0, -1.3], "iron", "prop"),
            box("folding_screen", [0.12, 1.6, 1.4], [-2.3, 0.8, 0.2], "cloth", "prop"),
            box("tea_tray", [0.5, 0.08, 0.35], [-1.2, 0.82, -1.3], "paper", "prop"),
        ],
        "diogenes_inner_room": [
            box("silence_board", [1.2, 0.6, 0.08], [0.0, 1.9, -2.85], "paper", "prop"),
            box("leather_chair_l", [0.7, 0.85, 0.7], [-2.4, 0.42, 1.4], "cloth", "prop"),
            box("leather_chair_r", [0.7, 0.85, 0.7], [2.4, 0.42, 1.4], "cloth", "prop"),
            box("club_clock", [0.4, 0.4, 0.1], [2.8, 2.2, -2.8], "lamp", "prop"),
        ],
        "diogenes_back_corridor": [
            box("warming_stove", [0.6, 1.1, 0.5], [3.4, 0.55, -2.2], "iron", "prop"),
            box("coat_rail", [1.2, 0.1, 0.1], [-1.3, 1.7, 3.2], "wood", "prop"),
            box("side_tea", [0.6, 0.7, 0.5], [3.0, 0.35, -1.4], "wood", "prop"),
        ],
        "diogenes_tea_gallery": [
            cyl("gallery_urn", 0.2, 0.5, [0.8, 0.7, -3.6], "iron", "prop"),
            box("gallery_rail", [0.08, 0.8, 4.0], [1.4, 0.6, 0.4], "wood", "prop"),
            box("tea_tray_gallery", [0.5, 0.08, 0.35], [0.2, 0.5, -3.5], "paper", "prop"),
            box("silence_plaque", [0.6, 0.35, 0.06], [0.0, 1.8, -4.9], "paper", "prop"),
        ],
        "dover_old_customs_shed": [
            box("customs_stamp", [0.3, 0.25, 0.25], [1.6, 0.95, -0.6], "iron", "prop"),
            cyl("brine_barrel", 0.35, 0.8, [-3.4, 0.4, 2.2], "wood", "prop"),
            box("bonded_seal_board", [1.2, 0.6, 0.08], [0.0, 1.9, -3.8], "paper", "prop"),
            box("rope_fender", [0.8, 0.3, 0.3], [3.4, 0.2, 2.4], "cloth", "prop"),
        ],
        "dover_west_breakwater_shed": [
            box("fog_bell", [0.4, 0.45, 0.4], [-3.8, 2.9, 2.4], "lamp", "prop"),
            cyl("hawser_coil", 0.32, 0.2, [2.4, 0.4, 1.8], "cloth", "prop"),
            box("lamp_can", [0.25, 0.35, 0.25], [-3.2, 0.45, 1.6], "iron", "prop"),
            box("breakwater_block", [1.4, 0.6, 0.8], [3.6, 0.4, -1.2], "stone", "prop"),
        ],
        "night_train_compartment": [
            box("window_blind", [0.06, 0.3, 1.4], [-1.12, 2.05, -0.6], "cloth", "prop"),
            box("corridor_lamp", [0.16, 0.2, 0.16], [0.0, 2.3, 2.4], "lamp", "prop"),
            box("valise", [0.5, 0.3, 0.35], [0.7, 2.3, -2.4], "cloth", "prop"),
            box("ticket_ledge", [0.5, 0.06, 0.2], [0.9, 1.1, 1.4], "wood", "prop"),
        ],
        "meiringen_englischer_hof_room": [
            box("hotel_wardrobe", [1.1, 1.9, 0.5], [2.2, 0.95, -1.8], "wood", "prop"),
            box("washstand_hof", [0.7, 0.8, 0.45], [-2.1, 0.4, 1.5], "wood", "prop"),
            box("falls_notice", [0.6, 0.4, 0.06], [0.4, 1.8, -2.25], "paper", "prop"),
        ],
        "meiringen_englischer_hof_suite": [
            box("writing_desk_suite", [1.3, 0.78, 0.65], [-2.4, 0.39, -1.8], "wood", "prop"),
            box("suite_chair", [0.6, 0.85, 0.6], [-2.4, 0.42, -0.9], "cloth", "prop"),
            box("balcony_rail", [2.2, 0.7, 0.1], [0.0, 0.9, 2.85], "iron", "prop"),
            box("hotel_lamp", [0.18, 0.4, 0.18], [0.1, 0.92, -0.4], "lamp", "prop"),
        ],
        "meiringen_post_office_loft": [
            box("hay_bale", [0.9, 0.55, 0.6], [-1.4, 0.28, 0.8], "cloth", "prop"),
            box("mail_sack_loft", [0.5, 0.45, 0.4], [1.4, 0.22, 0.6], "cloth", "prop"),
            box("loft_ladder", [0.4, 2.0, 0.12], [1.6, 1.0, -2.4], "wood", "prop"),
            box("stable_beam", [3.6, 0.16, 0.16], [0.0, 2.1, -1.2], "wood_dark", "prop"),
        ],
        "meiringen_chalet_study": [
            box("alpine_stove", [0.6, 1.2, 0.5], [2.2, 0.6, -1.8], "iron", "prop"),
            box("map_table", [1.2, 0.75, 0.8], [-1.85, 0.38, 1.15], "wood", "prop"),
            box("map_sheet", [0.9, 0.04, 0.6], [-1.85, 0.78, 1.15], "paper", "prop"),
            box("ski_pair", [0.12, 1.6, 0.08], [-2.3, 0.9, 1.6], "wood_dark", "prop"),
        ],
        "meiringen_telegraph_office": [
            box("telegraph_key", [0.35, 0.12, 0.25], [0.2, 0.9, -1.2], "iron", "prop"),
            box("pigeonholes_po", [1.4, 1.2, 0.3], [-2.4, 1.4, -2.2], "wood", "prop"),
            box("stamp_pad", [0.2, 0.06, 0.15], [0.6, 0.84, -1.15], "cloth", "prop"),
            box("parcel_shelf", [1.2, 0.1, 0.4], [2.4, 1.2, 1.4], "wood", "prop"),
        ],
        "meiringen_abbey_inn_attic": [
            box("attic_trunk", [0.9, 0.5, 0.55], [-1.4, 0.25, 0.6], "wood_dark", "prop"),
            box("attic_cot", [1.5, 0.35, 0.7], [1.2, 0.18, 0.8], "cloth", "prop"),
            box("dormer_shelf", [0.8, 0.1, 0.3], [0.0, 1.5, -2.7], "wood", "prop"),
        ],
        "reichenbach_north_ridge_shed": [
            box("firewood", [0.9, 0.5, 0.5], [-1.5, 0.25, 0.8], "wood", "prop"),
            box("second_pine", [0.25, 2.8, 0.25], [2.6, 1.4, -2.4], "wood_dark", "prop"),
            box("shed_door_leaf", [0.8, 1.6, 0.08], [1.4, 0.8, 0.4], "wood", "prop"),
        ],
        "reichenbach_mule_path": [
            box("mule_hitch", [0.16, 1.1, 0.16], [-1.2, 0.6, 2.4], "wood_dark", "prop"),
            box("timber_step", [1.6, 0.12, 0.5], [0.2, 0.2, 3.2], "wood", "prop"),
            box("path_stone", [0.7, 0.2, 0.5], [0.4, 0.15, -2.8], "stone", "prop"),
        ],
        "reichenbach_north_cliff": [
            box("lookout_stone", [1.0, 0.5, 0.8], [0.2, 0.3, -3.4], "stone", "prop"),
            box("north_pine_b", [0.25, 2.6, 0.25], [-1.4, 1.4, 2.6], "wood_dark", "prop"),
            box("ledge_rail", [0.08, 0.8, 2.4], [1.4, 0.6, -2.2], "iron", "prop"),
        ],
        "reichenbach_falls_cliff": [
            box("waterfall_sheet", [0.2, 3.4, 2.4], [3.2, 0.6, -2.4], "glass", "prop"),
            box("spray_rock", [0.8, 0.5, 0.6], [2.2, -0.4, -1.2], "stone", "prop"),
            box("rail_stub", [0.08, 0.7, 0.8], [1.5, 0.55, 4.2], "iron", "prop"),
        ],
        "zurich_vault_chamber": [
            box("safe_boxes", [1.6, 1.8, 0.4], [1.8, 0.9, -1.8], "iron", "prop"),
            box("box_label", [0.4, 0.2, 0.04], [1.8, 1.4, -1.55], "paper", "prop"),
            box("ledger_vault", [0.4, 0.08, 0.3], [0.4, 0.82, -0.2], "paper", "prop"),
            box("vault_stool", [0.4, 0.5, 0.4], [-1.6, 0.25, 1.2], "wood", "prop"),
        ],
        "paris_gare_du_nord_lounge": [
            box("timetable", [1.1, 0.8, 0.08], [2.2, 1.8, -2.25], "paper", "prop"),
            box("station_clock", [0.4, 0.4, 0.08], [-2.2, 2.2, -2.25], "lamp", "prop"),
            box("valise_paris", [0.55, 0.35, 0.3], [1.8, 0.18, 1.5], "cloth", "prop"),
            box("waiting_bench", [1.4, 0.45, 0.45], [-1.8, 0.22, 1.5], "wood", "prop"),
        ],
        "whitechapel_apothecary_cellar": [
            box("herb_jar_a", [0.18, 0.28, 0.18], [-1.6, 1.7, -2.1], "glass", "prop"),
            box("herb_jar_b", [0.18, 0.28, 0.18], [-1.2, 1.7, -2.1], "glass", "prop"),
            box("strongbox", [0.6, 0.4, 0.4], [2.0, 0.2, 1.5], "iron", "prop"),
            cyl("mortar", 0.12, 0.16, [0.2, 0.84, -0.2], "stone", "prop"),
        ],
    }
    if slug not in props:
        raise KeyError(f"missing location props for {slug}")
    return props[slug]


CHAR_LABEL = {
    "char_mc": "player",
    "char_mc_hatless": "player",
    "char_charlotte": "charlotte",
    "char_joan": "joan",
    "char_irene": "irene",
    "char_judith": "judith",
    "char_moriarty": "moriarty",
    "char_mycroft": "mycroft",
    "char_clara": "clara",
    "char_lestrade": "lestrade",
    "char_moran": "moran",
    "char_npc_harold": "harold",
    "char_npc_vance": "vance",
    "char_npc_clerk": "clerk",
    "char_npc_night_clerk": "clerk",
}


def mesh_character(character: str) -> str:
    """Night confidential clerk is a named speaker, not the generic clerk mesh."""
    if character == "char_npc_clerk":
        return "char_npc_night_clerk"
    return character


def box(mid, size, pos, color, role, yaw=None):
    item = {"id": mid, "kind": "box", "size": size, "position": pos, "color": color, "role": role}
    if yaw is not None:
        item["yaw"] = yaw
    return item


def cyl(mid, radius, height, pos, color, role):
    return {
        "id": mid,
        "kind": "cylinder",
        "size": [radius * 2, height, radius * 2],
        "radius": radius,
        "height": height,
        "position": pos,
        "color": color,
        "role": role,
    }


def room_shell(w, d, h, floor, wall, y0=0.0, ceiling=True, prefix=""):
    mods = [
        box(f"{prefix}floor", [w, 0.1, d], [0, y0 - 0.05, 0], floor, "floor"),
        box(f"{prefix}wall_w", [0.16, h, d], [-w / 2, y0 + h / 2, 0], wall, "wall"),
        box(f"{prefix}wall_e", [0.16, h, d], [w / 2, y0 + h / 2, 0], wall, "wall"),
        box(f"{prefix}wall_n", [w, h, 0.16], [0, y0 + h / 2, -d / 2], wall, "wall"),
        box(f"{prefix}wall_s_l", [w * 0.38, h, 0.16], [-w * 0.31, y0 + h / 2, d / 2], wall, "wall"),
        box(f"{prefix}wall_s_r", [w * 0.38, h, 0.16], [w * 0.31, y0 + h / 2, d / 2], wall, "wall"),
        box(f"{prefix}lintel", [w * 0.28, 0.4, 0.16], [0, y0 + h - 0.2, d / 2], wall, "wall"),
        box(f"{prefix}door", [1.05, 2.15, 0.08], [0.35, y0 + 1.08, d / 2 + 0.08], "wood_dark", "door", 18),
        box(f"{prefix}window", [1.2, 1.3, 0.08], [-w * 0.28, y0 + 1.7, -d / 2 + 0.1], "glass", "window"),
    ]
    if ceiling:
        mods.append(box(f"{prefix}ceiling_room", [w, 0.1, d], [0, y0 + h + 0.05, 0], "plaster", "ceiling"))
    return mods


def modules_for(kind: str) -> list[dict]:
    if kind == "room":
        mods = room_shell(5.6, 4.8, 3.1, "wood", "plaster")
        mods += [
            box("desk", [1.4, 0.78, 0.7], [-1.2, 0.39, -1.3], "wood", "prop"),
            box("chair", [0.5, 0.9, 0.5], [-1.2, 0.45, -0.5], "wood_dark", "prop"),
            box("lamp", [0.18, 0.42, 0.18], [-1.2, 0.99, -1.3], "lamp", "prop"),
            box("bed", [1.8, 0.45, 2.1], [1.5, 0.22, -0.8], "cloth", "prop"),
        ]
        return mods
    if kind == "parlor":
        mods = room_shell(7.2, 6.0, 3.3, "wood", "plaster")
        mods += [
            box("hearth", [1.6, 1.3, 0.45], [0, 0.65, -2.7], "brick", "prop"),
            box("ember", [0.7, 0.25, 0.2], [0, 0.3, -2.5], "ember", "prop"),
            box("table", [1.3, 0.72, 0.8], [0.1, 0.36, -0.4], "wood", "prop"),
            box("sofa", [1.8, 0.7, 0.7], [1.8, 0.35, -1.6], "cloth", "prop"),
            box("armchair", [0.7, 0.85, 0.7], [-1.7, 0.42, -1.5], "cloth", "prop"),
        ]
        return mods
    if kind == "office":
        mods = room_shell(6.4, 5.2, 3.2, "wood", "plaster")
        mods += [
            box("desk", [1.8, 0.8, 0.8], [0.2, 0.4, -1.2], "wood", "prop"),
            box("cabinet", [0.7, 1.8, 0.45], [-2.4, 0.9, -1.8], "wood_dark", "prop"),
            box("bench", [1.6, 0.45, 0.45], [1.8, 0.22, 1.2], "wood", "prop"),
            box("window_side", [1.1, 1.2, 0.08], [3.1, 1.7, -0.4], "glass", "window"),
        ]
        return mods
    if kind == "archive":
        mods = room_shell(7.4, 6.2, 3.0, "stone", "brick_dark")
        mods += [
            box("stack_a", [0.5, 2.2, 2.4], [-2.6, 1.1, -0.6], "wood_dark", "prop"),
            box("stack_b", [0.5, 2.2, 2.4], [-1.4, 1.1, -0.6], "wood_dark", "prop"),
            box("stack_c", [0.5, 2.2, 2.4], [2.4, 1.1, -0.6], "wood_dark", "prop"),
            box("table", [1.4, 0.78, 0.7], [0.3, 0.39, 0.4], "wood", "prop"),
        ]
        return mods
    if kind == "corridor":
        mods = [
            box("floor", [3.2, 0.1, 10.0], [0, -0.05, 0], "wood", "floor"),
            box("wall_w", [0.16, 3.1, 10.0], [-1.6, 1.55, 0], "plaster", "wall"),
            box("wall_e", [0.16, 3.1, 10.0], [1.6, 1.55, 0], "plaster", "wall"),
            box("wall_n", [3.2, 3.1, 0.16], [0, 1.55, -5.0], "plaster", "wall"),
            box("ceiling_corridor", [3.2, 0.1, 10.0], [0, 3.15, 0], "plaster", "ceiling"),
            box("side_room", [2.6, 0.1, 2.8], [2.9, -0.05, -2.2], "wood", "floor"),
            box("side_wall", [0.16, 3.0, 2.8], [4.2, 1.5, -2.2], "plaster", "wall"),
            box("bench", [1.2, 0.45, 0.4], [0.2, 0.22, -3.6], "wood", "prop"),
            box("lamp", [0.16, 0.3, 0.16], [0, 2.5, -1.0], "lamp", "prop"),
        ]
        return mods
    if kind == "cellar":
        mods = room_shell(6.0, 5.0, 2.6, "stone", "brick_dark")
        mods += [
            box("shelf", [2.2, 1.6, 0.4], [-1.5, 0.8, -2.1], "wood_dark", "prop"),
            box("crate", [0.7, 0.55, 0.7], [1.6, 0.28, -1.4], "wood", "prop"),
            box("table", [1.2, 0.75, 0.7], [0.2, 0.38, -0.2], "wood", "prop"),
            box("iron_door", [1.1, 2.1, 0.1], [0.2, 1.05, 2.55], "iron", "door"),
        ]
        return mods
    if kind == "vault":
        mods = room_shell(5.4, 4.6, 2.8, "stone", "iron")
        mods += [
            box("safe", [1.4, 1.8, 0.7], [-1.5, 0.9, -1.6], "iron", "prop"),
            box("table", [1.3, 0.78, 0.7], [0.4, 0.39, -0.2], "iron", "prop"),
            box("grille", [1.6, 2.0, 0.08], [1.6, 1.0, 2.2], "iron", "door"),
        ]
        return mods
    if kind == "hall":
        mods = room_shell(10.0, 8.0, 4.0, "stone", "brick")
        mods += [
            box("dais", [3.2, 0.25, 1.6], [0, 0.12, -2.6], "wood", "prop"),
            box("lot_table", [1.6, 0.8, 0.8], [0, 0.5, -2.5], "wood_dark", "prop"),
            box("bench_l", [2.4, 0.45, 0.5], [-2.4, 0.22, 0.4], "wood", "prop"),
            box("bench_r", [2.4, 0.45, 0.5], [2.4, 0.22, 0.4], "wood", "prop"),
            cyl("column_l", 0.22, 3.6, [-3.4, 1.8, -1.2], "stone", "mass"),
            cyl("column_r", 0.22, 3.6, [3.4, 1.8, -1.2], "stone", "mass"),
        ]
        return mods
    if kind == "glasshouse":
        mods = room_shell(8.0, 6.4, 3.6, "stone", "glass", ceiling=False)
        mods += [
            box("ceiling_glass_roof", [8.0, 0.08, 6.4], [0, 3.7, 0], "glass", "ceiling"),
            box("bench", [2.4, 0.7, 0.7], [-1.8, 0.35, -1.4], "wood", "prop"),
            box("tea_table", [1.2, 0.72, 1.2], [1.4, 0.36, -0.4], "wood", "prop"),
            box("path", [2.0, 0.08, 5.0], [0, -0.02, 4.6], "wet", "floor"),
            box("planter", [1.4, 0.5, 0.6], [2.6, 0.25, -2.2], "brick", "prop"),
        ]
        return mods
    if kind == "platform":
        return [
            box("platform", [18.0, 0.35, 6.0], [0, 0.12, 0], "stone", "floor"),
            box("track", [18.0, 0.12, 2.2], [0, -0.05, -4.0], "iron", "floor"),
            box("ceiling_canopy", [16.0, 0.16, 5.2], [0, 3.6, 0.2], "slate", "ceiling"),
            cyl("post_a", 0.12, 3.4, [-6.0, 1.7, 2.2], "iron", "prop"),
            cyl("post_b", 0.12, 3.4, [0.0, 1.7, 2.2], "iron", "prop"),
            cyl("post_c", 0.12, 3.4, [6.0, 1.7, 2.2], "iron", "prop"),
            box("carriage", [7.5, 3.2, 2.6], [1.5, 1.7, -3.6], "wood_dark", "mass"),
            box("carriage_door", [0.9, 2.1, 0.08], [1.5, 1.2, -2.25], "wood", "door"),
            box("bench", [1.8, 0.45, 0.5], [-4.5, 0.5, 1.4], "wood", "prop"),
            box("clock", [0.5, 0.5, 0.12], [0, 3.1, 2.5], "lamp", "prop"),
            box("fog", [16.0, 1.4, 8.0], [0, 1.2, 0], "fog", "fog"),
        ]
    if kind == "shed":
        return [
            box("yard", [12.0, 0.12, 9.0], [0, -0.04, 1.5], "wet", "floor"),
            box("shed_floor", [7.0, 0.12, 5.5], [0, -0.02, -1.2], "wood", "floor"),
            box("ceiling_shed_roof", [7.4, 0.14, 5.8], [0, 3.2, -1.2], "slate", "ceiling"),
            box("shed_back", [7.0, 3.1, 0.16], [0, 1.55, -3.9], "brick", "wall"),
            box("shed_w", [0.16, 3.1, 5.5], [-3.5, 1.55, -1.2], "brick", "wall"),
            box("crate_a", [1.1, 0.9, 1.1], [-1.8, 0.45, -1.6], "wood", "prop"),
            box("crate_b", [0.9, 0.7, 0.9], [1.6, 0.35, -0.6], "wood", "prop"),
            box("lamp", [0.2, 0.35, 0.2], [0.2, 2.6, -1.2], "lamp", "prop"),
            box("fog", [12.0, 1.2, 8.0], [0, 1.0, 1.0], "fog", "fog"),
        ]
    if kind == "yard":
        return [
            box("yard", [10.0, 0.12, 8.0], [0, -0.04, 0], "wet", "floor"),
            box("wall_back", [10.0, 2.4, 0.3], [0, 1.2, -4.0], "brick", "wall"),
            box("gate_l", [0.25, 2.2, 0.25], [-0.8, 1.1, -3.7], "iron", "prop"),
            box("gate_r", [0.25, 2.2, 0.25], [0.8, 1.1, -3.7], "iron", "prop"),
            box("gate", [1.5, 1.8, 0.08], [0, 1.0, -3.7], "iron", "door"),
            box("drain", [4.5, 0.12, 0.45], [0.4, 0.02, -2.4], "stone", "prop"),
            box("wall_side", [0.3, 2.2, 8.0], [-5.0, 1.1, 0], "brick", "wall"),
            box("fog", [10.0, 1.2, 8.0], [0, 1.0, 0], "fog", "fog"),
        ]
    if kind == "moor":
        return [
            box("ground", [16.0, 0.16, 14.0], [0, -0.06, 0], "wet", "floor"),
            box("mire", [8.0, 0.08, 5.0], [2.5, -0.02, -3.5], "slate", "floor"),
            box("wall", [6.0, 0.7, 0.4], [-2.5, 0.35, -1.2], "stone", "prop"),
            box("fold_a", [2.2, 0.9, 0.25], [-3.4, 0.45, 1.4], "stone", "prop"),
            box("fold_b", [0.25, 0.9, 2.0], [-2.4, 0.45, 2.2], "stone", "prop"),
            box("path", [1.4, 0.08, 8.0], [0.2, 0.0, 1.5], "stone", "floor"),
            box("post", [0.2, 1.1, 0.2], [1.6, 0.55, 0.4], "wood_dark", "prop"),
            box("fog", [16.0, 1.6, 14.0], [0, 1.1, 0], "fog", "fog"),
        ]
    if kind == "hut":
        return [
            box("ground", [10.0, 0.12, 8.0], [0, -0.04, 1.0], "wet", "floor"),
            box("hut_floor", [4.2, 0.1, 3.6], [0, -0.02, -1.2], "stone", "floor"),
            box("hut_w", [0.2, 2.2, 3.6], [-2.1, 1.1, -1.2], "stone", "wall"),
            box("hut_e", [0.2, 1.4, 3.6], [2.1, 0.7, -1.2], "stone", "wall"),
            box("hut_n", [4.2, 2.2, 0.2], [0, 1.1, -3.0], "stone", "wall"),
            box("ceiling_hut_roof", [3.2, 0.12, 2.4], [-0.3, 2.3, -1.4], "slate", "ceiling"),
            box("crate", [0.7, 0.5, 0.7], [0.8, 0.25, -1.6], "wood", "prop"),
            box("fog", [10.0, 1.3, 8.0], [0, 1.0, 0], "fog", "fog"),
        ]
    if kind == "mine":
        return [
            box("ground", [12.0, 0.14, 10.0], [0, -0.05, 1.0], "wet", "floor"),
            box("hill", [8.0, 3.2, 3.0], [0, 1.5, -3.4], "stone", "mass"),
            box("mouth", [2.2, 2.0, 1.4], [0, 1.0, -2.2], "brick_dark", "door"),
            box("timber_l", [0.2, 2.2, 0.2], [-1.2, 1.1, -1.6], "wood_dark", "prop"),
            box("timber_r", [0.2, 2.2, 0.2], [1.2, 1.1, -1.6], "wood_dark", "prop"),
            box("spoil", [2.4, 0.6, 1.6], [2.6, 0.25, -0.4], "stone", "prop"),
            box("fog", [12.0, 1.4, 10.0], [0, 1.0, 0], "fog", "fog"),
        ]
    if kind == "street":
        return [
            box("road", [12.0, 0.12, 8.0], [0, -0.04, 1.5], "wet", "floor"),
            box("bridge", [6.0, 0.35, 2.4], [0, 0.12, -1.2], "stone", "floor"),
            box("rail_l", [6.0, 0.7, 0.12], [0, 0.7, -2.3], "stone", "prop"),
            box("rail_r", [6.0, 0.7, 0.12], [0, 0.7, -0.1], "stone", "prop"),
            box("post_office", [4.2, 3.2, 3.4], [3.6, 1.6, 2.6], "brick", "mass"),
            box("po_door", [1.0, 2.1, 0.08], [3.6, 1.05, 4.35], "wood", "door"),
            box("lamp", [0.12, 2.6, 0.12], [-2.4, 1.3, 2.2], "iron", "prop"),
            box("lamp_head", [0.28, 0.3, 0.28], [-2.4, 2.7, 2.2], "lamp", "prop"),
            box("fog", [12.0, 1.3, 8.0], [0, 1.0, 1.0], "fog", "fog"),
        ]
    if kind == "wharf":
        return [
            box("quay", [12.0, 0.3, 6.0], [0, 0.1, 1.2], "stone", "floor"),
            box("water", [12.0, 0.08, 6.0], [0, -0.15, -4.2], "slate", "floor"),
            box("jetty", [2.2, 0.16, 5.0], [0, 0.12, -2.4], "wood", "floor"),
            box("bollard_a", [0.28, 0.6, 0.28], [-1.4, 0.45, 0.2], "iron", "prop"),
            box("bollard_b", [0.28, 0.6, 0.28], [1.4, 0.45, 0.2], "iron", "prop"),
            box("shed", [3.4, 2.6, 2.8], [-3.8, 1.4, 2.4], "brick", "mass"),
            box("lamp", [0.16, 0.4, 0.16], [-3.8, 2.9, 2.4], "lamp", "prop"),
            box("fog", [12.0, 1.4, 10.0], [0, 1.0, 0], "fog", "fog"),
        ]
    if kind == "warehouse":
        mods = room_shell(10.0, 8.0, 4.2, "wood", "brick", ceiling=True)
        mods += [
            box("gallery", [9.6, 0.12, 1.6], [0, 2.2, -2.8], "wood", "floor"),
            box("crate_a", [1.2, 1.0, 1.2], [-3.0, 0.5, -1.4], "wood", "prop"),
            box("crate_b", [1.0, 0.8, 1.0], [-1.6, 0.4, -0.4], "wood", "prop"),
            box("table", [1.6, 0.8, 0.8], [1.6, 0.4, -0.6], "iron", "prop"),
            box("side_pass", [2.2, 0.1, 4.0], [6.0, -0.05, 0.4], "stone", "floor"),
        ]
        return mods
    if kind == "culvert":
        return [
            box("floor", [3.4, 0.12, 10.0], [0, -0.04, 0], "wet", "floor"),
            box("wall_w", [0.3, 2.8, 10.0], [-1.7, 1.4, 0], "brick", "wall"),
            box("wall_e", [0.3, 2.8, 10.0], [1.7, 1.4, 0], "brick", "wall"),
            box("ceiling_arch", [3.4, 0.4, 10.0], [0, 2.9, 0], "brick", "ceiling"),
            box("gate", [2.6, 2.2, 0.1], [0, 1.1, -3.6], "iron", "door"),
            box("sill", [2.8, 0.2, 0.4], [0, 0.1, -3.4], "stone", "prop"),
            box("fog", [3.2, 1.2, 8.0], [0, 1.0, 0], "fog", "fog"),
        ]
    if kind == "box":
        mods = room_shell(4.2, 3.6, 2.8, "cloth", "cloth")
        mods += [
            box("rail", [3.6, 0.7, 0.12], [0, 0.9, -1.7], "wood", "prop"),
            box("seat_l", [0.7, 0.7, 0.7], [-1.0, 0.35, -0.4], "cloth", "prop"),
            box("seat_r", [0.7, 0.7, 0.7], [1.0, 0.35, -0.4], "cloth", "prop"),
            box("curtain", [0.12, 2.2, 1.4], [-1.9, 1.2, 0.4], "cloth", "prop"),
        ]
        return mods
    if kind == "train":
        return [
            box("floor", [2.4, 0.1, 6.2], [0, -0.05, 0], "wood", "floor"),
            box("wall_w", [0.1, 2.5, 6.2], [-1.2, 1.25, 0], "wood_dark", "wall"),
            box("wall_e", [0.1, 2.5, 6.2], [1.2, 1.25, 0], "wood_dark", "wall"),
            box("wall_n", [2.4, 2.5, 0.1], [0, 1.25, -3.1], "wood_dark", "wall"),
            box("wall_s", [2.4, 2.5, 0.1], [0, 1.25, 3.1], "wood_dark", "wall"),
            box("ceiling_train", [2.4, 0.08, 6.2], [0, 2.54, 0], "wood", "ceiling"),
            box("seat_l", [0.7, 0.55, 1.6], [-0.7, 0.28, -0.8], "cloth", "prop"),
            box("seat_r", [0.7, 0.55, 1.6], [0.7, 0.28, -0.8], "cloth", "prop"),
            box("window", [0.08, 0.9, 1.4], [-1.16, 1.5, -0.6], "glass", "window"),
            box("rack", [2.0, 0.08, 0.4], [0, 2.15, -2.4], "wood", "prop"),
            box("door", [0.08, 2.0, 0.8], [1.16, 1.0, 1.8], "wood", "door"),
        ]
    if kind == "cliff":
        return [
            box("path", [3.2, 0.18, 12.0], [0, 0.05, 0], "stone", "floor"),
            box("drop", [6.0, 0.2, 12.0], [4.4, -1.4, 0], "slate", "floor"),
            box("cliff", [2.4, 4.0, 12.0], [-2.6, 1.8, 0], "stone", "mass"),
            box("rail", [0.08, 0.9, 8.0], [1.5, 0.7, -0.4], "iron", "prop"),
            box("gap", [0.08, 0.9, 1.2], [1.5, 0.2, 3.4], "iron", "prop"),
            box("pine", [0.3, 3.2, 0.3], [-1.6, 1.6, -3.5], "wood_dark", "prop"),
            box("fog", [10.0, 1.8, 12.0], [0, 1.2, 0], "fog", "fog"),
        ]
    raise ValueError(kind)


def load_scenes() -> list[dict]:
    local = os.path.join(ROOT, "data", "story", "scenes")
    scenes = []
    names = []
    if os.path.isdir(local):
        names = sorted(n for n in os.listdir(local) if n.startswith(("V03_", "V04_", "V05_")))
        for name in names:
            with open(os.path.join(local, name), encoding="utf-8") as fh:
                scenes.append(json.load(fh))
        return scenes
    listing = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", STORY_BRANCH], cwd=ROOT, text=True
    ).splitlines()
    for path in listing:
        base = os.path.basename(path)
        if path.startswith("data/story/scenes/") and base.startswith(("V03_", "V04_", "V05_")):
            raw = subprocess.check_output(["git", "show", f"{STORY_BRANCH}:{path}"], cwd=ROOT)
            scenes.append(json.loads(raw))
    scenes.sort(key=lambda s: s["scene_id"])
    return scenes


def cast_of(scene: dict) -> list[str]:
    meta = scene.get("meta") or {}
    cast = [c for c in (meta.get("cast") or []) if c]
    if cast:
        return cast
    found = []
    for node in scene.get("nodes") or []:
        sid = node.get("speaker_id") or node.get("speaker")
        if isinstance(sid, str) and sid.startswith("char_") and sid not in found:
            found.append(sid)
    return found or ["char_mc"]


def hatless(scene: dict, character: str) -> str:
    if character != "char_mc":
        return character
    meta = scene.get("meta") or {}
    loc = str(meta.get("location") or "")
    hat = meta.get("hat_state_log")
    hat_s = hat if isinstance(hat, str) else json.dumps(hat, ensure_ascii=False) if hat else ""
    indoor = any(token in loc for token in ("室内", "密闭", "私密", "包厢", "车厢"))
    outdoor_keep = any(token in hat_s for token in ("全程", "绝不摘", "严禁摘帽", "室外"))
    removed = any(token in hat_s for token in ("摘", "免帽", "脱帽", "未戴"))
    if indoor and removed and not (outdoor_keep and "入" not in hat_s and "室内" not in hat_s):
        return "char_mc_hatless"
    if indoor and not outdoor_keep:
        return "char_mc_hatless"
    return "char_mc"


def slug_for_location(location_id: str) -> str:
    if location_id in SCENE_MAP.values():
        pass
    if location_id in REUSE:
        return REUSE[location_id]
    if location_id in NEW_ALIASES:
        return NEW_ALIASES[location_id]
    for spec in NEW_MAPS:
        ids = [spec["id"], *spec.get("also_ids", [])]
        if location_id in ids:
            return spec["slug"]
    raise KeyError(location_id)


def write_json(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def marker(mid, kind, scene_id, character, label, pos, yaw):
    return {
        "id": mid,
        "kind": kind,
        "scene_id": scene_id,
        "character_id": character,
        "label": label,
        "position": pos,
        "yaw": yaw,
    }


def offset(pos, i):
    return [round(pos[0] + (i % 3) * 0.08, 3), pos[1], round(pos[2] + (i % 4) * 0.07, 3)]


def add_reuse_markers(layouts: dict, scenes: list[dict]) -> None:
    alias_by_slug = {}
    for loc_id, slug in {**REUSE, **NEW_ALIASES}.items():
        alias_by_slug.setdefault(slug, []).append(loc_id)
    for slug, ids in alias_by_slug.items():
        layout = layouts[slug]
        also = list(layout.get("also_ids") or [])
        for loc_id in ids:
            if loc_id != layout["id"] and loc_id not in also:
                also.append(loc_id)
        if also:
            layout["also_ids"] = also

    for i, scene in enumerate(scenes):
        scene_id = scene["scene_id"]
        loc_id = scene.get("location_id") or (scene.get("meta") or {}).get("location_id")
        slug = SCENE_MAP.get(scene_id) or slug_for_location(loc_id)
        if slug not in REUSE_SPOTS:
            continue
        layout = layouts[slug]
        existing = {m["id"] for m in layout["markers"]}
        spots = REUSE_SPOTS[slug]
        cast = cast_of(scene)
        player = mesh_character(hatless(scene, "char_mc" if "char_mc" in cast else cast[0]))
        spawn_id = f"spawn_{scene_id.lower()}_player"
        if spawn_id not in existing:
            layout["markers"].append(
                marker(spawn_id, "spawn", scene_id, player, f"{scene_id} player spawn", offset(spots["spawn"], i), 180)
            )
        stand_chars = []
        for ch in cast:
            stand_chars.append(mesh_character(hatless(scene, ch) if ch == "char_mc" else ch))
        for j, ch in enumerate(stand_chars):
            label = CHAR_LABEL.get(ch, ch)
            stand_id = f"stand_{scene_id.lower()}_{label}"
            if stand_id in existing:
                continue
            pos = spots["stands"][j % len(spots["stands"])]
            layout["markers"].append(
                marker(stand_id, "stand", scene_id, ch, f"{scene_id} {label}", offset(pos, i + j), 0 if j else 180)
            )


def new_layout(spec: dict, scenes: list[dict]) -> dict:
    slug = spec["slug"]
    related = []
    ids = {spec["id"], *spec.get("also_ids", [])}
    for scene in scenes:
        loc_id = scene.get("location_id") or (scene.get("meta") or {}).get("location_id")
        if loc_id in ids or SCENE_MAP.get(scene["scene_id"]) == slug:
            related.append(scene)
    markers = []
    for i, scene in enumerate(related):
        scene_id = scene["scene_id"]
        cast = cast_of(scene)
        player = mesh_character(hatless(scene, "char_mc" if "char_mc" in cast else cast[0]))
        y = 0.0
        if spec["kind"] == "platform":
            y = 0.3
        if spec["kind"] == "wharf":
            y = 0.25
        markers.append(
            marker(
                f"spawn_{scene_id.lower()}_player",
                "spawn",
                scene_id,
                player,
                f"{scene_id} player spawn",
                offset([0.0, y, 2.1], i),
                180,
            )
        )
        stand_chars = [mesh_character(hatless(scene, ch) if ch == "char_mc" else ch) for ch in cast]
        ring = [
            [0.9, 0.0, -0.4],
            [-1.0, 0.0, -0.2],
            [0.2, 0.0, -1.2],
            [1.4, 0.0, 0.8],
            [-1.3, 0.0, 0.9],
        ]
        for j, ch in enumerate(stand_chars):
            pos = ring[j % len(ring)]
            markers.append(
                marker(
                    f"stand_{scene_id.lower()}_{CHAR_LABEL.get(ch, ch)}",
                    "stand",
                    scene_id,
                    ch,
                    f"{scene_id} {CHAR_LABEL.get(ch, ch)}",
                    offset([pos[0], y, pos[2]], i + j),
                    0,
                )
            )
    layout = {
        "id": spec["id"],
        "slug": slug,
        "title": spec["title"],
        "units": "meters",
        "up": "Y",
        "notes": spec["notes"],
        "modules": modules_for(spec["kind"]) + location_props(slug),
        "markers": markers,
    }
    if spec.get("also_ids"):
        layout["also_ids"] = spec["also_ids"]
    return layout


def staging_for(scene: dict) -> dict:
    scene_id = scene["scene_id"]
    loc_id = scene.get("location_id") or (scene.get("meta") or {}).get("location_id")
    slug = SCENE_MAP.get(scene_id) or slug_for_location(loc_id)
    cast = cast_of(scene)
    player = mesh_character(hatless(scene, "char_mc" if "char_mc" in cast else cast[0]))
    stands = []
    stand_chars = [mesh_character(hatless(scene, ch) if ch == "char_mc" else ch) for ch in cast]
    for ch in stand_chars:
        label = CHAR_LABEL.get(ch, ch)
        stands.append(
            {
                "id": f"stand_{scene_id.lower()}_{label}",
                "marker": f"stand_{scene_id.lower()}_{label}",
                "character": ch,
            }
        )
    public_cast = []
    for ch in cast:
        base = "char_mc" if ch == "char_mc" else mesh_character(ch)
        if base not in public_cast:
            public_cast.append(base)
    return {
        "scene_id": scene_id,
        "location_id": loc_id,
        "map": f"assets/maps/{slug}.glb",
        "player_character": player,
        "player_spawn": f"spawn_{scene_id.lower()}_player",
        "cast": public_cast,
        "stands": stands,
        "source_note": "Staging only. Script text is not copied into this repository.",
    }


PERSON_RADIUS = 0.26
DOOR_CLEAR_W = 0.78
DOOR_CLEAR_H = 1.85
WALK_ROLES = {"floor", "step"}
BLOCK_ROLES = {"wall", "prop", "mass", "door"}


def module_size(module: dict) -> list[float]:
    if "size" in module:
        return list(module["size"])
    radius = module.get("radius", 0.2)
    height = module.get("height", 1.0)
    return [radius * 2, height, radius * 2]


def _yaw_trig(module: dict) -> tuple[float, float]:
    yaw = math.radians(module.get("yaw") or 0.0)
    return math.cos(yaw), math.sin(yaw)


def point_hits(module: dict, x: float, z: float, inflate: float) -> bool:
    px, _, pz = module["position"]
    if module.get("kind") == "cylinder":
        radius = module.get("radius", module_size(module)[0] / 2)
        return (x - px) ** 2 + (z - pz) ** 2 <= (radius + inflate) ** 2
    hx, _, hz = (v / 2 for v in module_size(module))
    cy, sy = _yaw_trig(module)
    dx, dz = x - px, z - pz
    lx = dx * cy - dz * sy
    lz = dx * sy + dz * cy
    return abs(lx) <= hx + inflate and abs(lz) <= hz + inflate


def module_y_span(module: dict) -> tuple[float, float]:
    py = module["position"][1]
    hy = module_size(module)[1] / 2
    return py - hy, py + hy


def floor_top(layout: dict, x: float, z: float) -> float | None:
    best = None
    for module in layout["modules"]:
        if module.get("role") not in WALK_ROLES:
            continue
        if not point_hits(module, x, z, 0.02):
            continue
        top = module_y_span(module)[1]
        if best is None or top > best:
            best = top
    return best


def body_blocked(layout: dict, x: float, z: float, floor_y: float, inflate: float) -> str | None:
    for module in layout["modules"]:
        if module.get("role") not in BLOCK_ROLES:
            continue
        bottom, top = module_y_span(module)
        if top <= floor_y + 0.28 or bottom >= floor_y + 1.70:
            continue
        if point_hits(module, x, z, inflate):
            return module["id"]
    return None


def marker_free(layout: dict, x: float, z: float) -> bool:
    floor_y = floor_top(layout, x, z)
    if floor_y is None:
        return False
    return body_blocked(layout, x, z, floor_y, PERSON_RADIUS) is None


def _wall_covers_door(wall: dict, door: dict) -> bool:
    wx, wy, wz = wall["position"]
    px, py, pz = door["position"]
    ws = module_size(wall)
    if abs(wz - pz) < 0.55 and ws[0] >= ws[2]:
        return abs(px - wx) <= ws[0] / 2 + 0.02 and abs(py - wy) <= ws[1] / 2 + 0.4
    if abs(wx - px) < 0.55 and ws[2] > ws[0]:
        return abs(pz - wz) <= ws[2] / 2 + 0.02 and abs(py - wy) <= ws[1] / 2 + 0.4
    return False


def cut_door_openings(layout: dict) -> None:
    """Cut a person-sized gap where a door sits in a solid wall."""
    modules = layout["modules"]
    additions = []
    remove_ids = set()
    for door in modules:
        if door.get("role") != "door":
            continue
        if any(token in door["id"] for token in ("surround", "frame", "jamb", "grille")):
            continue
        size = module_size(door)
        if min(size[0], size[2]) > 0.28:
            continue
        gap_w = max(0.90, min(size[0], size[2]) if min(size[0], size[2]) > 0.2 else max(size[0], size[2]))
        gap_w = max(gap_w, 0.90)
        gap_h = max(DOOR_CLEAR_H, min(size[1], 2.20))
        for wall in list(modules):
            if wall.get("role") != "wall" or wall["id"] in remove_ids:
                continue
            if not _wall_covers_door(wall, door):
                continue
            wx, wy, wz = wall["position"]
            ws = module_size(wall)
            along_x = ws[0] >= ws[2]
            center = door["position"][0] if along_x else door["position"][2]
            wall_center = wx if along_x else wz
            wall_len = ws[0] if along_x else ws[2]
            left = wall_center - wall_len / 2
            right = wall_center + wall_len / 2
            gap_l = max(left + 0.08, center - gap_w / 2)
            gap_r = min(right - 0.08, center + gap_w / 2)
            if gap_r - gap_l < 0.78:
                continue
            bottom = wy - ws[1] / 2
            top = wy + ws[1] / 2
            remove_ids.add(wall["id"])
            pieces = []
            if gap_l - left > 0.08:
                span = gap_l - left
                pos_along = left + span / 2
                piece = dict(wall)
                piece["id"] = f"{wall['id']}_l"
                piece["size"] = [span, ws[1], ws[2]] if along_x else [ws[0], ws[1], span]
                piece["position"] = [pos_along, wy, wz] if along_x else [wx, wy, pos_along]
                pieces.append(piece)
            if right - gap_r > 0.08:
                span = right - gap_r
                pos_along = gap_r + span / 2
                piece = dict(wall)
                piece["id"] = f"{wall['id']}_r"
                piece["size"] = [span, ws[1], ws[2]] if along_x else [ws[0], ws[1], span]
                piece["position"] = [pos_along, wy, wz] if along_x else [wx, wy, pos_along]
                pieces.append(piece)
            lintel_bottom = bottom + gap_h
            if top - lintel_bottom > 0.08:
                lintel_h = top - lintel_bottom
                piece = dict(wall)
                piece["id"] = f"{wall['id']}_lintel"
                piece["size"] = [gap_r - gap_l, lintel_h, ws[2]] if along_x else [ws[0], lintel_h, gap_r - gap_l]
                piece["position"] = [
                    (gap_l + gap_r) / 2 if along_x else wx,
                    lintel_bottom + lintel_h / 2,
                    wz if along_x else (gap_l + gap_r) / 2,
                ]
                pieces.append(piece)
            additions.extend(pieces)
    if remove_ids:
        layout["modules"] = [m for m in modules if m["id"] not in remove_ids] + additions


def open_door_gaps(layout: dict) -> None:
    """Swing thin door leaves aside and keep each opening wide and tall enough for a person."""
    walls = [m for m in layout["modules"] if m.get("role") == "wall"]
    for door in layout["modules"]:
        if door.get("role") != "door":
            continue
        if any(token in door["id"] for token in ("surround", "frame", "jamb", "grille")):
            continue
        size = module_size(door)
        if min(size[0], size[2]) > 0.28:
            continue
        px, py, pz = door["position"]
        # Find the wall opening this leaf sits in.
        gap = None
        for wall in walls:
            wx, wy, wz = wall["position"]
            ws = module_size(wall)
            if abs(wz - pz) < 0.7 and ws[0] >= ws[2]:
                gap = ("x", wz, wall)
                break
            if abs(wx - px) < 0.7 and ws[2] > ws[0]:
                gap = ("z", wx, wall)
                break
        if gap is None:
            continue
        axis, plane, _wall = gap
        floors = [m for m in layout["modules"] if m.get("role") in WALK_ROLES]
        if floors:
            if axis == "x":
                interior = sum(m["position"][2] for m in floors) / len(floors)
            else:
                interior = sum(m["position"][0] for m in floors) / len(floors)
        else:
            interior = 0.0
        inward = 0.42 if interior >= plane else -0.42
        parked_yaw = 82 if axis == "x" else 8
        # Already parked beside the opening on the room side.
        if axis == "x" and abs(pz - (plane + inward)) < 0.12 and abs((door.get("yaw") or 0) - parked_yaw) < 5:
            continue
        if axis == "z" and abs(px - (plane + inward)) < 0.12 and abs((door.get("yaw") or 0) - parked_yaw) < 5:
            continue
        # Park the leaf beside the opening, swung into the room.
        if axis == "x":
            door["yaw"] = parked_yaw
            door["position"] = [round(px + 0.85, 3), py, round(plane + inward, 3)]
        else:
            door["yaw"] = parked_yaw
            door["position"] = [round(plane + inward, 3), py, round(pz + 0.85, 3)]

    for module in layout["modules"]:
        if module.get("role") != "wall" or "lintel" not in module["id"]:
            continue
        size = module_size(module)
        floor_y = 0.0
        bottom = module["position"][1] - size[1] / 2
        if bottom < floor_y + DOOR_CLEAR_H:
            lift = (floor_y + DOOR_CLEAR_H) - bottom
            module["position"][1] = round(module["position"][1] + lift, 3)


def shift_prop_clear(layout: dict, prop: dict) -> None:
    origin = list(prop["position"])
    for radius in (0.35, 0.6, 0.9, 1.2, 1.6):
        for step in range(12):
            ang = step * math.pi / 6
            x = origin[0] + math.cos(ang) * radius
            z = origin[2] + math.sin(ang) * radius
            prop["position"] = [round(x, 3), origin[1], round(z, 3)]
            if floor_top(layout, x, z) is None:
                continue
            # Prop center should sit on floor and not bury a marker.
            blocked = False
            for marker in layout["markers"]:
                if point_hits(prop, marker["position"][0], marker["position"][2], PERSON_RADIUS):
                    blocked = True
                    break
            if blocked:
                continue
            # Keep the prop out of walls.
            hit_wall = False
            for wall in layout["modules"]:
                if wall.get("role") == "wall" and point_hits(wall, x, z, 0.05):
                    hit_wall = True
                    break
            if not hit_wall:
                return
    prop["position"] = origin


def clear_marker_spots(layout: dict) -> None:
    for _pass in range(3):
        moved = False
        for marker in layout["markers"]:
            x, _, z = marker["position"]
            if marker_free(layout, x, z):
                continue
            floor_y = floor_top(layout, x, z)
            hit = None if floor_y is None else body_blocked(layout, x, z, floor_y, PERSON_RADIUS)
            prop = next((m for m in layout["modules"] if m["id"] == hit and m.get("role") == "prop"), None)
            if prop is not None:
                shift_prop_clear(layout, prop)
                moved = True
            if marker_free(layout, marker["position"][0], marker["position"][2]):
                continue
            # Keep the marker id. Move the stand onto the nearest clear floor.
            placed = False
            for radius in (0.2, 0.4, 0.6, 0.8, 1.1, 1.4):
                for step in range(16):
                    ang = step * math.pi / 8
                    nx = x + math.cos(ang) * radius
                    nz = z + math.sin(ang) * radius
                    if marker_free(layout, nx, nz):
                        fy = floor_top(layout, nx, nz) or 0.0
                        marker["position"] = [round(nx, 3), round(fy, 3), round(nz, 3)]
                        placed = True
                        break
                if placed:
                    break
        if not moved:
            break


def clear_walkways(layout: dict) -> None:
    cut_door_openings(layout)
    open_door_gaps(layout)
    clear_marker_spots(layout)


def main() -> None:
    scenes = load_scenes()
    if len(scenes) != 82:
        print(f"expected 82 converted V03-V05 scenes, found {len(scenes)}", file=sys.stderr)
        sys.exit(1)

    layouts = {}
    layout_dir = os.path.join(ROOT, "source", "layouts")
    for name in os.listdir(layout_dir):
        if name.endswith(".json"):
            with open(os.path.join(layout_dir, name), encoding="utf-8") as fh:
                layout = json.load(fh)
            layouts[layout["slug"]] = layout

    for spec in NEW_MAPS:
        layouts[spec["slug"]] = new_layout(spec, scenes)

    add_reuse_markers(layouts, scenes)

    used = set()
    for scene in scenes:
        loc_id = scene.get("location_id") or (scene.get("meta") or {}).get("location_id")
        used.add(SCENE_MAP.get(scene["scene_id"]) or slug_for_location(loc_id))
    for slug in used:
        clear_walkways(layouts[slug])
        for marker in layouts[slug]["markers"]:
            if marker.get("character_id") == "char_npc_clerk":
                marker["character_id"] = "char_npc_night_clerk"

    for slug, layout in layouts.items():
        write_json(os.path.join(layout_dir, f"{slug}.json"), layout)

    staging_dir = os.path.join(ROOT, "data", "staging")
    covered = []
    for scene in scenes:
        staging = staging_for(scene)
        write_json(os.path.join(staging_dir, f"{scene['scene_id']}.json"), staging)
        covered.append(staging["location_id"])

    missing = []
    known = set(REUSE) | set(NEW_ALIASES)
    for spec in NEW_MAPS:
        known.add(spec["id"])
        known.update(spec.get("also_ids") or [])
    for loc_id in sorted(set(covered)):
        if loc_id not in known and loc_id not in (
            "LOC_baker_street_221b",
            "LOC_baker_street_221b_night",
        ):
            # reused V01 primary ids are already layout ids
            primary = {layout["id"] for layout in layouts.values()}
            if loc_id not in primary:
                missing.append(loc_id)
    if missing:
        print("unmapped locations:", missing, file=sys.stderr)
        sys.exit(1)
    print(f"wrote {len(NEW_MAPS)} new layouts and {len(scenes)} staging files")


if __name__ == "__main__":
    main()
