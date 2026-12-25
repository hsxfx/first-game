# Story data contract

Runtime files for 《雾都暗蚀：绯烬共犯》 v2.2. Load `manifest.json` first.

## Client load

The playable client reads these files in this order. Paths are under `data/story/`. After `runtime.json`, open the scene file named by that scene's `scene_file`. Dialogue, choice prompts, and option text stay in `scenes/<scene_id>.json`.

`R5_S04` and `R6_S05` are stops. Neither has a scene file. Three flags are read and never written: `r3_s08_fold_clue_found`, `r3_s08_grey_wax_note`, and `r3_s09_hijack_confirmed`. Those stops are in `play_stops.json`.

1. `manifest.json` — `schema`, `project_code`, `entry_scene_id`, `first_choice_node_id`, `location_aliases`, `converted_scene_ids`, `scenes`, and `files` (`runtime`, `locations`, `order`, `effects`, `cast`, `cast_fallback`, `flags`, `gaps`, `scenes_dir`, `contract`, `checker`). Start at `entry_scene_id`.
2. `runtime.json` — `entry_scene_id`, `first_choice_node_id`, `location_aliases`, `scene_count`, `play_order` (`group`, `kind`, `scene_ids`), and `scenes`. Each scene uses `scene_id`, `scene_file`, `location_id`, `speakers`, `order`, `flag_effects`, and `other_effects`. Each speaker uses `speaker_id`, `speaker_label`, `placeholder_mesh`, `mesh_id`, `fallback_role`, `generic_mesh_id`, `needs_dedicated_placeholder`, and `mesh_status`. `order` uses `group`, `kind`, `position`, `next_scene_id`, and `link_basis`. Each effect row uses `node_id`, `choice_id`, `flag_id`, `flag_id_field`, `value`, `value_present`, `schema_variant`, and `stored`. Open `scene_file` for `entry_node_id`, `nodes`, `lines`, `choices`, and `next_scene_id`. A node uses `node_id`, `type`, `text`, `next_node_id`, `speaker_id`, `speaker_label`, `options`, and `prompt`. An option uses `choice_id`, `text`, `conditions`, `effects`, and `next_node_id`.
3. `locations.json` — `aliases`, `scenes`, and `locations`. Each scene row uses `scene_id`, `location_id`, `location`, `speakers`, and `next_scene_id`. Each location uses `location_id` and `appearances` (`scene_id`, `location`, `time`, `bg_asset_id`). A scene with no `location_id` stays in `scenes`.
4. `order.json` — `ordered_scene_count`, `volumes`, and `routes`. Each group uses `id`, `kind`, `scene_order`, and `links`. Each link uses `from`, `to`, `basis`, and `script_next_scene_id`. A `script` link is the only order link the converted scene itself names.
5. `links.json` — `link_count` and `links`. Each row uses `scene_id`, `node_id`, `choice_id`, `link_kind`, and either `next_node_id` with `next_node_present`, or `next_scene_id`. `link_kind` is `node`, `choice`, or `scene`.
6. `conditions.json` — `condition_count` and `conditions`. Each row uses `scene_id`, `node_id`, `choice_id`, `owner`, and `conditions`, copied as the scene file stores it.
7. `actions.json` — `action_count`, `action_keys`, and `actions`. Each row uses `scene_id`, `node_id`, `choice_id`, `action_key`, and `action_value`. A scene with no stored action key is omitted.
8. `effects.json` — `scene_count`, `effect_count`, `schema_variants`, and `scenes`. Each scene uses `scene_id`, `effect_count`, and `effects`. Each effect row uses `scene_id`, `node_id`, `choice_id`, `flag_id`, `flag_id_field`, `value`, `value_present`, `schema_variant`, and `stored`. Apply `stored` as written.
9. `cast.json` — `speaker_count`, `speakers`, and `speaker_labels_without_id`. Each speaker uses `speaker_id`, `speaker_labels`, `scenes`, `placeholder_mesh`, and `meshes`. A mesh uses `mesh_id`, `branch`, and `file`.
10. `cast_fallback.json` — `generic_roles`, `speakers`, and `dedicated_mesh_speaker_ids`. Each generic role uses `role`, `generic_mesh_id`, and `branches` (`branch`, `file`). Each speaker uses `speaker_id`, `role`, `placeholder_mesh`, `generic_mesh_id`, `generic_mesh_branches`, and `needs_dedicated_placeholder`.
11. `play_stops.json` — `counts` and `stops`. Each stop uses `kind`. A `missing_scene` stop uses `scene_id` and `pointed_by`. An `unwritten_flag_read` stop uses `flag_id`, `scene_id`, `node_id`, `choice_id`, and `read_field`. A `group_end` stop uses `scene_id`, `group`, and `group_kind`.
12. `save_schema.json` — `fields`, `flag_id`, and `item_id`. Each field uses `field`, `persist`, `source_key`, and, for `flags` and `items`, `id_key`. The client persists `scene_id`, `node_id`, `flags`, `items`, `scene_ids`, and `choice_ids`. `flag_id` and `item_id` list the ids a save may store. The file does not store current story values.

Run `python3 data/story/load_story.py`. It loads the files above in that order, opens each scene file named by `runtime.json`, and fails if a required file or scene is missing. It treats `R5_S04` and `R6_S05` as stops from `play_stops.json`. It does not print dialogue.

Run `python3 data/story/walk_story.py`. Each volume and route starts at the first scene in `order.json`. Inside a scene the walk follows `links.json`. When the scene ends it continues through the next pointer in `order.json` and `locations.json`, and through a `scene_file` link. It applies flag writes from `effects.json`, honors `conditions.json` when a flag is set, and stops at `play_stops.json`. It writes `walk_report.json` with scenes reached, scenes in `order.json` that the walk never reaches, and stops hit. It does not print dialogue.

A volume scene is converted only when its release JSON `status` is `RELEASED`.

A route scene is converted when its file `status` is `RELEASED`, or when `00_PROJECT_INDEX.json` lists it in `released_scenes` or `released_route_scenes` and the file is not `PENDING_QA` and not a draft. If a listed route file has no `status` field, `qa_status` `RELEASED` is kept on the runtime scene. `PENDING_QA`, drafts, and route files the index does not list are recorded in `gaps.json` and are not converted.

Some route files store the choice id in `option_id`. The runtime `choice_id` copies that value, and `choice_id_field` records the source field. Some route options store the flag id in `flag` or in an effects object such as `{set_flags: [...]}`. Those effects are copied as written. If `entry_node_id` is absent, playback starts at the first source node and `gaps.json` records that.

## Files

- `manifest.json` — entry scene, converted scene paths, location aliases
- `locations.json` — script `location_id` values and the aliases `whitechapel` and `221b`
- `order.json` — play order of converted scenes inside each volume and each route
- `effects.json` — every converted choice effect, stored as written, with schema variants
- `cast.json` — every speaker id used by a converted scene, the scenes it appears in, and whether a placeholder mesh exists on the blockout branches
- `cast_fallback.json` — generic placeholder roles for speaker ids that have no dedicated mesh
- `runtime.json` — load index for each converted scene: location id, speakers, order, and flag effects, pointing at the scene file
- `flags.json` — flags and items written by converted choices
- `gaps.json` — missing ledger rows, unnamed next scenes, missing source scenes, and play-graph gaps
- `flag_gaps.json` — flag reads that no converted scene writes, scene flag writes that `effects.json` does not list, and `effects.json` rows whose scene or node does not exist
- `play_stops.json` — stops the playable client should honor: a named scene with no scene file, a choice that reads a flag no source writes, and a volume or route end with no next pointer
- `conditions.json` — every converted node or choice if-condition, copied exactly from the scene file
- `links.json` — every converted node, its next node or choice target, and the next scene when the scene file names one
- `actions.json` — every converted node or choice that stores a non-dialogue action key, with the stored action value
- `save_schema.json` — save fields the playable client must persist
- `scenes/<scene_id>.json` — one released scene
- `load_story.py` — loads the contract files in order, opens each runtime scene file, and fails if a required file or scene is missing
- `walk_story.py` — walks each volume and route from its first `order.json` scene, follows `links.json`, and writes `walk_report.json`
- `walk_report.json` — scenes reached, scenes in `order.json` the walk never reaches, and stops hit
- `check_story.py` — fails if a converted scene is missing from the catalogs, if dialogue or choice text differs from the stored scene file, if a play-graph gap is missing from `gaps.json`, if a choice or goto destination names a scene with no scene file and that destination is missing from `gaps.json`, if a flag audit gap is missing from `flag_gaps.json`, if `play_stops.json` does not match `gaps.json` and `flag_gaps.json`, if a scene condition is missing from `conditions.json`, if a `conditions.json` row does not match the scene file, if a scene link is missing from `links.json`, if a `links.json` row does not match the scene file, if a link target names a scene with no scene file and that scene is not in `gaps.json` or `play_stops.json`, if a scene action is missing from `actions.json`, if an `actions.json` row does not match the scene file, or if `save_schema.json` names a flag or item id that no converted scene or `effects.json` row uses

## Start

1. Open the scene named by `manifest.entry_scene_id` (`V01_S01`).
2. Begin at that scene's `entry_node_id`.
3. Walk `nodes` in order of play, using `next_node_id`.

The first player choice is node `V01_S01_C1` in `scenes/V01_S01.json`.

## Lines and choices

`lines` holds every non-choice node. `choices` holds every choice node. `nodes` is the same graph in source order so a loader can follow links without joining the two arrays.

Run `python3 data/story/check_story.py`. It fails if a converted scene is missing from `manifest.json`, `locations.json`, `order.json`, or `effects.json`, or if a dialogue line or choice text differs from the stored scene file. Pass `--source` with the original scene directory to also compare that text with the source files. Do not rewrite dialogue to make the checker pass.

Line text, choice `prompt`, and option `text` are copied from the released script. Do not substitute other wording.

Speaker label:

- If the source node has `speaker_name`, `speaker_label` is that string.
- Else if it has `speaker`, `speaker_label` is that string.
- If that source string is empty, `speaker_label` is null and the empty source field is still copied.
- `speaker_label_field` records which source field was used.
- `speaker_id` and `actor_id` are copied when the source has them.

A choice option keeps its `choice_id`, `conditions`, `effects`, and `next_node_id`. If the script option also has `label`, that string is copied too. Apply `effects` when the player picks that option.

Choice wording:
- Prompt is the node `prompt` when that field exists. Some V03 choice nodes store the prompt in `text`; `prompt_field` records which field was used.
- Option display text is `text` when that field exists. Some V03 options store the wording only in `label`; `text_field` records which field was used.
- Some V03 choice nodes store options in `choices` rather than `options`. The runtime file always exposes them as `options`, copied from that source field.
- If a choice node has neither `prompt` nor `text`, `prompt` is null and `gaps.json` records it. Do not invent a prompt.

Some V03 nodes have no `type`. Runtime `type` is then taken from `box_type`, or set to `choice` when the node has choices. `source_type` is null on those nodes.

`conditions` is copied as written. It is usually a list, and in `V02_S03` it is an empty object.

`effects` is copied as written. Most effects are a list of objects: a flag effect sets `flag_id` to `value`, and an item effect keeps the script `item_id` plus `action` or `state`. Some effects use `type` `set_flag`, or `type` `flag`, with the flag id in `key` instead of `flag_id`. Some scenes store effects as an object: either `{flag_id: value}` or `{flags: {flag_id: value}}`. Apply the flag ids inside that object. Do not rewrite the object into a list.

## Scene end

A node with `end_type` `scene_end` ends the scene.

`next_scene_id` is set only when `ending_anchor` explicitly continues into one scene with `衔接` or `指向`. A scene id mentioned only as an earlier reference is not a next scene. If `next_scene_id` is null, do not invent the next scene. See `gaps.json`.

## Play order

`order.json` lists converted scenes inside each volume and each route. It does not change scene `next_scene_id`.

- If the converted scene `next_scene_id` names the following scene in that order, the link `basis` is `script`.
- If the scene does not state that next scene, and the project timeline places both scenes, the link `basis` is `timeline`.
- If the timeline does not place one of the scenes, or the timeline list is not a play sequence, the link `basis` is `scene_file`. That order comes from the converted scene time or scene id. It is not a script link.

A script link is used only when the converted scene itself names the next scene.

## Locations

Use the script ids:

- Whitechapel opening: `LOC_whitechapel_apothecary` (alias `whitechapel`)
- 221B opening: `LOC_baker_street_221b` (alias `221b`)

`LOC_baker_street_221b_night` and `LOC_BAKER_ST_221B` are different script ids. They are not the `221b` alias. Route scenes keep the script location id as written, including lowercase ids such as `loc_whitechapel_apothecary_cellar`. Those ids are not the `whitechapel` alias.

Some released scenes store `location_id` on the scene object instead of `meta`. `locations.json` still uses that script id. Those scenes are listed in `gaps.json`.

Each location lists the converted scenes that use it, with that scene's own `location`, `time`, and `bg_asset_id`.

`locations.json` also has a `scenes` list with every converted scene id, its `location_id`, speakers copied from the script, and `next_scene_id` when the source names one. Scenes with no `location_id` are still in that list.

## Effects

`effects.json` lists every converted scene and each choice effect exactly as that scene file stores it. Each row names the node, the choice, the flag id and value when the stored effect has them, and the stored effect itself.

Schema variants stay distinct. A flag id in `key` is not rewritten to `flag_id`. A map is not rewritten into a list. A string effect keeps its stored text, including a `flag:`, `clue:`, `item:`, or `risk:` prefix. When the stored effect has no value, `value` is null and `value_present` is false.

No converted node stores its own `effects` field. Effects are on choice options. The `choices` array repeats the same options as `nodes`, and `effects.json` counts each option once.

## Flags

`flags.json` lists every flag or item written by a converted choice. If `ledger` is null, the flag id still comes from the script, and `gaps.json` records that `flag_tracking_table.json` had no row for it.

## Cast

`cast.json` lists every speaker id stored on a converted scene node or in that scene's `meta.cast`, the scenes where that id appears, and whether a placeholder mesh already exists.

A placeholder mesh counts when `cursor/opening-blockout-maps-5ebf`, `cursor/route-blockout-maps-f723`, or `cursor/v03-v05-blockout-maps-7476` has a `character_placeholder` whose id equals the speaker id. It also counts when the route branch `tools/route_places.py` `SPEAKERS` map explicitly assigns that speaker id to an existing placeholder. The route branch hint rules and clerk fallback are not a mesh for that speaker id.

A speaker label with no id is listed under `speaker_labels_without_id`. It is not given a new speaker id.

`cast_fallback.json` maps each speaker id that has no dedicated mesh to a generic role when the converted speaker label or the speaker id names a job. The roles are `clerk`, `dockhand`, `guard`, `driver`, `shopkeeper`, and `printer`. `driver` uses the existing `char_npc_coachman` placeholder. A personal-name label does not override a job word in the id. `narrator` and `NARRATOR` have no mesh. A speaker whose label or id is a personal name, or that names a specific figure and no job, is marked `needs_dedicated_placeholder`. No name or dialogue is added.

## Runtime

`runtime.json` is the file a playable client loads. It lists every converted scene with `scene_file`, `location_id`, speakers, play order, and flag effects.

Dialogue stays in `scenes/<scene_id>.json`. `runtime.json` does not copy line text, choice prompts, or option text.

Each speaker with an id records whether a placeholder mesh already exists. If it does not, the speaker records `fallback_role` or `needs_dedicated_placeholder` from `cast_fallback.json`. A label with no speaker id is not given an invented id or role.

`order` is the play order from `order.json`. `flag_effects` are the `effects.json` rows that have a flag id. Other stored effects stay in `other_effects`.

## Play gaps

`gaps.json` also records play-graph gaps: a next pointer that names a scene with no scene file, a scene file that play order does not reach, a next pointer that leaves a volume or route with no continuation, a volume or route whose play order ends with no next pointer, and a speaker or location id in `runtime.json` that has no cast or location row. A missing named scene is converted only when the source file is released under the rules above. A volume or route end stays an end unless the source script names a continuation.

`gaps.json` also records a choice or goto destination that names a scene with no scene file.

`check_story.py` fails when one of those gaps is present and `gaps.json` does not record it, when a missing choice or goto destination is not recorded, or when `runtime.json` disagrees with the scene files, locations, or manifest.

## Flag gaps

`flag_gaps.json` records three audits of the converted scene files against `effects.json`: a flag a scene reads that no converted scene writes, a flag write in a scene file that `effects.json` does not list, and an `effects.json` row whose scene or node does not exist. A `flag:` prefix is the same flag id as the unprefixed id. Stat comparisons such as `>= 0` are not flag reads.

`check_story.py` fails when one of those flag gaps is present and `flag_gaps.json` does not record it.

## Play stops

`play_stops.json` lists the stops a playable client should honor. A missing-scene stop is a scene id a converted scene points to that has no scene file. The gap reason is copied from `gaps.json`. An unwritten-flag stop is a flag a choice reads that `flag_gaps.json` records as unread by any converted write. A group-end stop is a volume or route whose play order ends with no next pointer. `check_story.py` fails when `play_stops.json` does not match `gaps.json` and `flag_gaps.json`.

## Conditions

`conditions.json` records every converted scene node or choice that stores an if-condition. An empty list or empty object is not an if-condition. Each row keeps the scene id, the node id, the choice id when the condition is on a choice, and the `conditions` value exactly as the scene file stores it. Dialogue text is not copied. `check_story.py` fails when a scene if-condition is missing from `conditions.json`, or when a `conditions.json` row does not match the scene file.

## Links

`links.json` lists every converted scene node, the next node that node names, and each choice id with the choice target the scene file stores. When a scene file names a next scene, that scene id is listed too. Dialogue text is not copied. `check_story.py` fails when a scene link is missing from `links.json`, when a `links.json` row does not match the scene file, or when a link target names a scene with no scene file and that scene is not already in `gaps.json` or `play_stops.json`.

## Actions

`actions.json` records a converted node or choice when the scene file stores a non-dialogue action. An action key is `action`, `state`, or a key that ends in `_action`. Each row keeps the scene id, the node id, the choice id when the action is on a choice, the action key, and the action value exactly as the scene file stores it. Dialogue text is not copied. A scene with no such action is omitted. A node whose `type` is `action` is scene text, not one of these action keys. `check_story.py` fails when a scene action is missing from `actions.json`, or when an `actions.json` row does not match the scene file.

## Save schema

`save_schema.json` names the save fields the playable client must persist: `scene_id` for the current scene, `node_id` for the current node, `flags`, `items`, `scene_ids` for completed scenes, and `choice_ids` for choice ids already taken. Those names come from keys the converted scene files, `flags.json`, and `effects.json` already use. The file lists `flag_id` and `item_id` values only when a converted scene or `effects.json` row uses that id. It does not store a save's story values. `check_story.py` fails when `save_schema.json` names a flag or item id that no converted scene or `effects.json` row uses.
