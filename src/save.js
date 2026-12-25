export const SAVE_KEY = "fog_scarlet_save_v1";

export function emptySave() {
  return {
    version: 1,
    map: "whitechapel",
    player: { x: 0, y: 0, z: 3.4, yaw: 0 },
    flags: {},
    items: {},
    completed_scenes: [],
    dialogue: null,
  };
}

export function readSave() {
  try {
    const raw = localStorage.getItem(SAVE_KEY);
    if (!raw) return null;
    return normalizeSave(JSON.parse(raw));
  } catch {
    return null;
  }
}

export function writeSave(state) {
  const save = normalizeSave(state);
  localStorage.setItem(SAVE_KEY, JSON.stringify(save));
  return save;
}

export function normalizeSave(input) {
  const base = emptySave();
  if (!input || typeof input !== "object") return base;
  const player = input.player && typeof input.player === "object" ? input.player : {};
  const flags = {};
  if (input.flags && typeof input.flags === "object") {
    for (const [key, value] of Object.entries(input.flags)) {
      if (typeof key === "string") flags[key] = value;
    }
  }
  const items = {};
  if (input.items && typeof input.items === "object") {
    for (const [key, value] of Object.entries(input.items)) {
      if (typeof key === "string") items[key] = value;
    }
  }
  const completed = Array.isArray(input.completed_scenes)
    ? input.completed_scenes.filter((id) => typeof id === "string")
    : [];
  let dialogue = null;
  if (input.dialogue && typeof input.dialogue.scene_id === "string" && typeof input.dialogue.node_id === "string") {
    dialogue = { scene_id: input.dialogue.scene_id, node_id: input.dialogue.node_id };
  }
  return {
    version: 1,
    map: typeof input.map === "string" ? input.map : base.map,
    player: {
      x: num(player.x, base.player.x),
      y: num(player.y, 0),
      z: num(player.z, base.player.z),
      yaw: num(player.yaw, base.player.yaw),
    },
    flags,
    items,
    completed_scenes: completed,
    dialogue,
  };
}

function num(value, fallback) {
  return typeof value === "number" && Number.isFinite(value) ? value : fallback;
}
