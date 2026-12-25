export async function loadJson(path) {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`无法读取 ${path}`);
  return res.json();
}

async function loadJsonOptional(path) {
  try {
    return await loadJson(path);
  } catch {
    return null;
  }
}

export async function loadGameData() {
  const play = await loadJson("/data/world/play.json");
  const storyManifest = await loadJsonOptional("/data/story/manifest.json");
  const index = (await loadJsonOptional("/data/story/index.json")) || { scenes: {} };
  const scenes = {};

  const paths = new Set();
  for (const path of Object.values(index.scenes || {})) paths.add(path);
  for (const map of Object.values(play.maps || {})) {
    if (map.title_from_scene) paths.add(`data/story/scenes/${map.title_from_scene}.json`);
    for (const talk of map.talk || []) {
      if (talk.scene_id) paths.add(`data/story/scenes/${talk.scene_id}.json`);
      for (const step of talk.scenes || []) {
        const sceneId = typeof step === "string" ? step : step?.id;
        if (sceneId) paths.add(`data/story/scenes/${sceneId}.json`);
      }
    }
  }
  if (storyManifest?.entry_scene_id) {
    paths.add(`data/story/scenes/${storyManifest.entry_scene_id}.json`);
  }

  for (const path of paths) {
    const doc = await loadJsonOptional("/" + String(path).replace(/^\//, ""));
    if (!doc) continue;
    const scene = normalizeScene(doc);
    if (scene.scene_id) scenes[scene.scene_id] = scene;
  }

  const manifest = (await loadJsonOptional("/assets/manifest.json")) || { assets: [] };
  return {
    index,
    storyManifest,
    play,
    scenes,
    manifest,
    entryScene: storyManifest?.entry_scene_id || index.entry_scene || "V01_S01",
  };
}

export function normalizeScene(doc) {
  const block = Array.isArray(doc.scenes) ? doc.scenes[0] : doc;
  const nodes = {};
  for (const node of block.nodes || doc.nodes || []) nodes[node.node_id] = node;
  return {
    scene_id: doc.scene_id || block.scene_id,
    title: block.title || doc.title || doc.scene_id,
    location: block.meta?.location || doc.meta?.location || "",
    location_id: doc.location_id || block.meta?.location_id || "",
    cast: block.meta?.cast || doc.meta?.cast || [],
    entry: doc.entry_node_id || block.entry_node_id,
    next_scene_id: doc.next_scene_id || null,
    nodes,
  };
}

export function lineSpeaker(node) {
  if (!node) return "";
  if (node.speaker_label) return node.speaker_label;
  if (node.speaker_name) return node.speaker_name;
  if (node.speaker) return node.speaker;
  return "";
}

export function speakerName(scene, charId) {
  for (const node of Object.values(scene.nodes)) {
    if (node.speaker_id === charId || node.actor_id === charId) {
      return lineSpeaker(node) || charId;
    }
  }
  return charId;
}

export function conditionsPass(conditions, flags) {
  if (!conditions) return true;
  if (!Array.isArray(conditions)) {
    if (typeof conditions === "object" && Object.keys(conditions).length === 0) return true;
    return false;
  }
  if (conditions.length === 0) return true;
  return conditions.every((cond) => {
    if (!cond || typeof cond !== "object") return false;
    const id = cond.flag_id || cond.flag;
    if (!id) return false;
    const expected = Object.prototype.hasOwnProperty.call(cond, "value") ? cond.value : true;
    return flags[id] === expected;
  });
}

export function choicePrompt(node) {
  if (!node) return "";
  return node.prompt || node.text || "";
}

export function optionText(option) {
  if (!option) return "";
  return option.text || option.label || "";
}

export function applyEffects(effects, flags, items) {
  if (!effects) return;
  if (!Array.isArray(effects) && typeof effects === "object") {
    const nested = effects.flags && typeof effects.flags === "object" ? effects.flags : effects;
    for (const [flagId, value] of Object.entries(nested)) {
      if (flagId === "flags") continue;
      flags[flagId] = value;
    }
    return;
  }
  if (!Array.isArray(effects)) return;
  for (const effect of effects) {
    if (!effect || typeof effect !== "object") continue;
    const flagId = effect.flag_id || effect.key;
    if ((effect.type === "flag" || effect.type === "set_flag" || (!effect.type && flagId)) && flagId) {
      flags[flagId] = Object.prototype.hasOwnProperty.call(effect, "value") ? effect.value : true;
    } else if (effect.item_id && items) {
      items[effect.item_id] = effect.state ?? effect.action ?? effect.value ?? true;
    }
  }
}
