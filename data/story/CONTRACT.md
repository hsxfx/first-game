# Story data contract

Runtime files for 《雾都暗蚀：绯烬共犯》 v2.2. Load `manifest.json` first.

## Files

- `manifest.json` — entry scene, converted scene paths, location aliases
- `locations.json` — script `location_id` values and the aliases `whitechapel` and `221b`
- `flags.json` — flags and items written by converted choices
- `gaps.json` — missing ledger rows, unnamed next scenes, or missing source scenes
- `scenes/<scene_id>.json` — one released scene

## Start

1. Open the scene named by `manifest.entry_scene_id` (`V01_S01`).
2. Begin at that scene's `entry_node_id`.
3. Walk `nodes` in order of play, using `next_node_id`.

The first player choice is node `V01_S01_C1` in `scenes/V01_S01.json`.

## Lines and choices

`lines` holds every non-choice node. `choices` holds every choice node. `nodes` is the same graph in source order so a loader can follow links without joining the two arrays.

Line text, choice `prompt`, and option `text` are copied from the released script. Do not substitute other wording.

Speaker label:

- If the source node has `speaker_name`, `speaker_label` is that string.
- Else if it has `speaker`, `speaker_label` is that string.
- `speaker_label_field` records which source field was used.
- `speaker_id` and `actor_id` are copied when the source has them.

A choice option keeps its `choice_id`, `conditions`, `effects`, and `next_node_id`. Apply `effects` when the player picks that option. A flag effect sets `flag_id` to `value`. An item effect keeps the script `item_id` and `action`.

## Scene end

A node with `end_type` `scene_end` ends the scene.

`next_scene_id` is set only when `ending_anchor` names exactly one other scene id. If it is null, do not invent the next scene. See `gaps.json`.

## Locations

Use the script ids:

- Whitechapel opening: `LOC_whitechapel_apothecary` (alias `whitechapel`)
- 221B opening: `LOC_baker_street_221b` (alias `221b`)

`LOC_baker_street_221b_night` is a different script id. It is not the `221b` alias.

Each location lists the converted scenes that use it, with that scene's own `location`, `time`, and `bg_asset_id`.

## Flags

`flags.json` lists every flag or item written by a converted choice. If `ledger` is null, the flag id still comes from the script, and `gaps.json` records that `flag_tracking_table.json` had no row for it.
