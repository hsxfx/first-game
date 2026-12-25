"""Original route-map lights. MIT.

Night maps are the new route places whose converted scenes all fall between
19:00 and 06:00. Mixed day and night maps keep the brighter reading light.
"""

from __future__ import annotations

# New maps only. Reused opening maps are not lit by this table.
NIGHT_MAPS = {
    "abandoned_coal_works",
    "black_sparrow_berth",
    "blackfriars_coal_ferry",
    "calais_quarantine_shed",
    "channel_packet_steerage",
    "clara_lodgings",
    "drydock_ferry_hut",
    "east_dock_lock",
    "east_end_print_shop",
    "east_pier_gangway",
    "fleet_street_press_cellar",
    "folkestone_harbor",
    "greenwich_drain_culvert",
    "greenwich_flatboat",
    "greenwich_winch_shed",
    "math_society_side_hall",
    "north_bank_coal_culvert",
    "north_bank_coal_shed_7",
    "opera_carriage_shed",
    "palmer_street_alley",
    "palmer_street_culvert",
    "paris_opera_cellar_box",
    "red_lamp_pier",
    "river_gate_paper_shed",
    "rope_store_east",
    "rotherhithe_salt_lane",
    "seine_culvert_barge",
    "st_martin_clinic_cellar",
    "st_thomas_boiler_shed",
    "st_thomas_drug_store",
    "upstream_coal_shed_3",
    "victoria_marshalling_yard",
}


def _bounds(modules):
    minx = minz = 1e9
    maxx = maxz = -1e9
    maxy = 2.4
    for module in modules:
        pos = module["position"]
        if module.get("kind") == "cylinder":
            hx = hz = float(module["radius"])
            hy = float(module["height"]) / 2
        else:
            size = module.get("size") or [1, 1, 1]
            hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        minx = min(minx, pos[0] - hx)
        maxx = max(maxx, pos[0] + hx)
        minz = min(minz, pos[2] - hz)
        maxz = max(maxz, pos[2] + hz)
        maxy = max(maxy, pos[1] + hy)
    return minx, maxx, minz, maxz, maxy


def lights_for(slug, modules):
    """Two simple lights: a room lamp and a softer fill."""
    night = slug in NIGHT_MAPS
    minx, maxx, minz, maxz, maxy = _bounds(modules)
    cx = (minx + maxx) / 2
    cz = (minz + maxz) / 2
    span = max(maxx - minx, maxz - minz, 4.0)
    height = min(max(2.15, maxy - 0.35), 3.4)
    if night:
        lamp = {
            "id": f"light_{slug}_lamp",
            "type": "point",
            "mood": "night",
            "color": [0.62, 0.70, 0.86],
            "intensity": 14.0,
            "range": round(span * 0.95, 2),
            "position": [round(cx, 3), round(height, 3), round(cz, 3)],
        }
        fill = {
            "id": f"light_{slug}_fill",
            "type": "point",
            "mood": "night",
            "color": [0.42, 0.48, 0.62],
            "intensity": 6.0,
            "range": round(span * 1.15, 2),
            "position": [round(cx + span * 0.18, 3), round(height * 0.72, 3), round(cz - span * 0.12, 3)],
        }
    else:
        lamp = {
            "id": f"light_{slug}_lamp",
            "type": "point",
            "mood": "day",
            "color": [1.0, 0.86, 0.68],
            "intensity": 22.0,
            "range": round(span * 1.05, 2),
            "position": [round(cx, 3), round(height, 3), round(cz, 3)],
        }
        fill = {
            "id": f"light_{slug}_fill",
            "type": "point",
            "mood": "day",
            "color": [0.78, 0.84, 0.92],
            "intensity": 10.0,
            "range": round(span * 1.25, 2),
            "position": [round(cx - span * 0.16, 3), round(height * 0.78, 3), round(cz + span * 0.1, 3)],
        }
    return [lamp, fill]
