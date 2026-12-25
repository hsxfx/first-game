import * as THREE from "three";
import { applyEffects, choicePrompt, conditionsPass, lineSpeaker, loadGameData, optionText, speakerName } from "./data.js";
import { readSave, writeSave } from "./save.js";
import { blocked, buildMap, makeActor, setKnownAssets } from "./world.js";

const canvas = document.querySelector("#view");
const els = {
  title: document.querySelector("#title"),
  place: document.querySelector("#place"),
  prompt: document.querySelector("#prompt"),
  flags: document.querySelector("#flags"),
  talk: document.querySelector("#talk"),
  who: document.querySelector("#talk-who"),
  text: document.querySelector("#talk-text"),
  choices: document.querySelector("#talk-choices"),
  hint: document.querySelector("#talk-hint"),
  toast: document.querySelector("#toast"),
  btnNew: document.querySelector("#btn-new"),
  btnContinue: document.querySelector("#btn-continue"),
  btnSave: document.querySelector("#btn-save"),
  btnLoad: document.querySelector("#btn-load"),
};

const keys = new Set();
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const camera = new THREE.PerspectiveCamera(55, 1, 0.1, 80);
const threeScene = new THREE.Scene();
threeScene.background = new THREE.Color(0x243038);
threeScene.fog = new THREE.Fog(0x243038, 14, 42);

const game = {
  data: null,
  mode: "title",
  mapId: "whitechapel",
  map: null,
  player: null,
  actors: [],
  yaw: 0,
  camYaw: 0,
  camPitch: 0.32,
  flags: {},
  items: {},
  completed: new Set(),
  dialogue: null,
  focus: null,
};

const PLAYER_RADIUS = 0.32;
const WALK = 3.4;

boot().catch((err) => {
  els.title.innerHTML = "";
  const p = document.createElement("p");
  p.textContent = err.message || String(err);
  els.title.append(p);
  console.error(err);
});

async function boot() {
  game.data = await loadGameData();
  setKnownAssets((game.data.manifest.assets || []).map((item) => item.path || item.file).filter(Boolean).map((path) => path.startsWith("/") ? path : `/${path}`));
  if (readSave()) els.btnContinue.hidden = false;
  resize();
  bindUi();
  renderer.setAnimationLoop(frame);
  exposeDebug();
}

function bindUi() {
  els.btnNew.addEventListener("click", () => startNew());
  els.btnContinue.addEventListener("click", () => loadGame());
  els.btnSave.addEventListener("click", () => saveGame());
  els.btnLoad.addEventListener("click", () => loadGame());
  window.addEventListener("resize", resize);
  window.addEventListener("keydown", (event) => {
    if (event.repeat) return;
    keys.add(event.code);
    if (event.code === "F5") {
      event.preventDefault();
      if (game.mode !== "title") saveGame();
    } else if (event.code === "F9") {
      event.preventDefault();
      loadGame();
    } else if (game.mode === "talk") {
      if (event.code === "KeyE" || event.code === "Enter") advanceTalk();
      if (event.code === "Digit1") choose(0);
      if (event.code === "Digit2") choose(1);
      if (event.code === "Digit3") choose(2);
    } else if (game.mode === "play" && event.code === "KeyE") {
      tryInteract();
    }
  });
  window.addEventListener("keyup", (event) => keys.delete(event.code));

  let dragging = false;
  let lastX = 0;
  let lastY = 0;
  canvas.addEventListener("pointerdown", (event) => {
    if (game.mode === "title") return;
    dragging = true;
    lastX = event.clientX;
    lastY = event.clientY;
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener("pointermove", (event) => {
    if (!dragging || game.mode === "talk") return;
    const dx = event.clientX - lastX;
    const dy = event.clientY - lastY;
    lastX = event.clientX;
    lastY = event.clientY;
    game.camYaw -= dx * 0.005;
    game.camPitch = clamp(game.camPitch + dy * 0.004, 0.08, 1.15);
  });
  canvas.addEventListener("pointerup", () => {
    dragging = false;
  });
  els.talk.addEventListener("click", (event) => {
    if (event.target.closest("button")) return;
    if (game.mode === "talk") advanceTalk();
  });
}

async function startNew() {
  game.flags = {};
  game.items = {};
  game.completed = new Set();
  game.dialogue = null;
  const start = game.data.play.start_map;
  const spawn = game.data.play.maps[start].player_spawn;
  await enterMap(start, spawn.position, spawn.yaw || 0);
  game.mode = "play";
  els.title.hidden = true;
  toast("已开始");
}

async function loadGame() {
  const save = readSave();
  if (!save) {
    toast("没有存档");
    return;
  }
  game.flags = { ...save.flags };
  game.items = { ...(save.items || {}) };
  game.completed = new Set(save.completed_scenes);
  await enterMap(save.map, [save.player.x, save.player.y, save.player.z], save.player.yaw);
  game.mode = "play";
  els.title.hidden = true;
  if (save.dialogue && game.data.scenes[save.dialogue.scene_id]) {
    openTalk(save.dialogue.scene_id, save.dialogue.node_id, null);
  }
  toast("已读取");
  refreshFlags();
}

function saveGame() {
  if (!game.player || game.mode === "title") return;
  writeSave(snapshot());
  toast("已保存");
}

function snapshot() {
  return {
    version: 1,
    map: game.mapId,
    player: {
      x: game.player.position.x,
      y: 0,
      z: game.player.position.z,
      yaw: game.yaw,
    },
    flags: { ...game.flags },
    items: { ...game.items },
    completed_scenes: [...game.completed],
    dialogue: game.dialogue
      ? { scene_id: game.dialogue.sceneId, node_id: game.dialogue.nodeId }
      : null,
  };
}

async function enterMap(mapId, position, yaw) {
  if (game.map) {
    threeScene.remove(game.map.root);
    dispose(game.map.root);
  }
  for (const actor of game.actors) {
    threeScene.remove(actor.mesh);
    dispose(actor.mesh);
  }
  game.actors = [];
  if (game.player) {
    threeScene.remove(game.player);
    dispose(game.player);
  }

  const mapDef = game.data.play.maps[mapId];
  if (!mapDef) throw new Error(`没有地图 ${mapId}`);
  game.mapId = mapId;
  game.map = await buildMap(mapId, threeScene);
  game.player = await makeActor("char_mc", { coat: 0x3d4a3a, accent: 0x2a2420, height: 1.52 });
  game.player.position.set(position[0], 0, position[2]);
  game.yaw = yaw;
  game.camYaw = yaw;
  threeScene.add(game.player);

  refreshPlace();

  for (const talk of mapDef.talk || []) {
    const sceneId = talkSceneId(talk) || talk.scene_id;
    const scene = sceneId ? game.data.scenes[sceneId] : null;
    const mesh = await makeActor(talk.char_id, colorsFor(talk.char_id));
    mesh.position.set(talk.position[0], 0, talk.position[2]);
    mesh.rotation.y = talk.yaw || 0;
    threeScene.add(mesh);
    game.actors.push({
      ...talk,
      mesh,
      name: scene ? speakerName(scene, talk.char_id) : talk.char_id,
    });
  }
  refreshFlags();
}

function talkSteps(talk) {
  if (Array.isArray(talk.scenes) && talk.scenes.length) {
    return talk.scenes.map((step) => (typeof step === "string" ? { id: step } : step));
  }
  return talk.scene_id ? [{ id: talk.scene_id }] : [];
}

function talkSceneId(talk) {
  const steps = talkSteps(talk).filter((step) => game.data.scenes[step.id]);
  const open = steps.find((step) => {
    if (game.completed.has(step.id)) return false;
    return !step.requires_scene || game.completed.has(step.requires_scene);
  });
  if (open) return open.id;
  const done = [...steps].reverse().find((step) => game.completed.has(step.id));
  return done?.id || steps[0]?.id || null;
}

function refreshPlace() {
  const mapDef = game.data.play.maps[game.mapId];
  const talk = (mapDef?.talk || [])[0];
  const sceneId = talk ? talkSceneId(talk) : mapDef?.title_from_scene;
  const story = sceneId ? game.data.scenes[sceneId] : null;
  els.place.textContent = story?.location || mapDef?.title_from_scene || game.mapId;
}

function colorsFor(charId) {
  if (charId === "char_npc_harold") return { coat: 0x4a3b32, accent: 0x2c2824, height: 1.7 };
  if (charId === "char_joan") return { coat: 0x3a4554, accent: 0x1e242c, height: 1.68 };
  if (charId === "char_charlotte") return { coat: 0x2f3540, accent: 0x1a1c20, height: 1.74 };
  return { coat: 0x555048, accent: 0x2a2824, height: 1.64 };
}

function frame() {
  const dt = Math.min(0.05, clockDelta());
  if (game.mode === "play") updatePlay(dt);
  updateCamera();
  renderer.render(threeScene, camera);
}

let lastTime = performance.now();
function clockDelta() {
  const now = performance.now();
  const dt = (now - lastTime) / 1000;
  lastTime = now;
  return dt;
}

function updatePlay(dt) {
  let ix = 0;
  let iz = 0;
  if (keys.has("KeyW")) iz -= 1;
  if (keys.has("KeyS")) iz += 1;
  if (keys.has("KeyA")) ix -= 1;
  if (keys.has("KeyD")) ix += 1;
  if (ix || iz) {
    const len = Math.hypot(ix, iz);
    ix /= len;
    iz /= len;
    const sin = Math.sin(game.camYaw);
    const cos = Math.cos(game.camYaw);
    const dx = (ix * cos + iz * sin) * WALK * dt;
    const dz = (-ix * sin + iz * cos) * WALK * dt;
    movePlayer(dx, dz);
    game.yaw = Math.atan2(dx, dz);
  }
  game.player.rotation.y = game.yaw;
  updateFocus();
  maybeExit();
}

function movePlayer(dx, dz) {
  const p = game.player.position;
  const nx = p.x + dx;
  const nz = p.z + dz;
  if (!blocked(nx, p.z, PLAYER_RADIUS, game.map.colliders)) p.x = nx;
  if (!blocked(p.x, nz, PLAYER_RADIUS, game.map.colliders)) p.z = nz;
}

function updateFocus() {
  const p = game.player.position;
  let best = null;
  let bestDist = Infinity;
  for (const actor of game.actors) {
    const dist = Math.hypot(actor.mesh.position.x - p.x, actor.mesh.position.z - p.z);
    if (dist <= actor.radius && dist < bestDist) {
      best = actor;
      bestDist = dist;
    }
  }
  game.focus = best;
  if (best) {
    els.prompt.hidden = false;
    els.prompt.textContent = `E 与${best.name}交谈`;
  } else {
    const exit = currentExit();
    if (exit && exitReady(exit)) {
      els.prompt.hidden = false;
      els.prompt.textContent = exitLabel(exit);
    } else {
      els.prompt.hidden = true;
    }
  }
}

function currentExit() {
  const mapDef = game.data.play.maps[game.mapId];
  const p = game.player.position;
  for (const exit of mapDef.exits || []) {
    const dist = Math.hypot(exit.position[0] - p.x, exit.position[2] - p.z);
    if (dist <= exit.radius) return exit;
  }
  return null;
}

function exitReady(exit) {
  return !exit.requires_scene || game.completed.has(exit.requires_scene);
}

function exitLabel(exit) {
  const dest = game.data.play.maps[exit.to_map];
  const story = dest ? game.data.scenes[dest.title_from_scene] : null;
  return story?.location ? `前往 ${story.location}` : "离开";
}

let exitLock = false;
async function maybeExit() {
  if (exitLock || game.mode !== "play") return;
  const exit = currentExit();
  if (!exit || !exitReady(exit)) return;
  exitLock = true;
  const dest = game.data.play.maps[exit.to_map];
  await enterMap(exit.to_map, dest.player_spawn.position, dest.player_spawn.yaw || 0);
  writeSave(snapshot());
  toast(exitLabel(exit));
  exitLock = false;
}

function tryInteract() {
  if (!game.focus) return;
  const sceneId = talkSceneId(game.focus);
  if (!sceneId) return;
  openTalk(sceneId, null, game.focus);
}

function openTalk(sceneId, nodeId, actor) {
  const scene = game.data.scenes[sceneId];
  if (!scene) return;
  game.mode = "talk";
  game.dialogue = {
    sceneId,
    nodeId: nodeId || scene.entry,
    actor,
  };
  els.prompt.hidden = true;
  renderTalk();
}

function renderTalk() {
  const scene = game.data.scenes[game.dialogue.sceneId];
  const node = scene.nodes[game.dialogue.nodeId];
  els.talk.hidden = false;
  els.choices.innerHTML = "";
  if (!node) {
    closeTalk(false);
    return;
  }
  if (node.type === "choice") {
    els.who.textContent = "";
    els.text.textContent = choicePrompt(node);
    els.hint.hidden = true;
    const options = (node.options || []).filter((opt) => conditionsPass(opt.conditions, game.flags));
    options.forEach((opt, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = `${index + 1}. ${optionText(opt)}`;
      button.addEventListener("click", (event) => {
        event.stopPropagation();
        choose(index);
      });
      els.choices.append(button);
    });
    game.dialogue.visibleOptions = options;
  } else {
    els.who.textContent = lineSpeaker(node);
    els.text.textContent = node.text || "";
    els.hint.hidden = false;
    game.dialogue.visibleOptions = [];
  }
  writeSave(snapshot());
}

function advanceTalk() {
  if (game.mode !== "talk" || !game.dialogue) return;
  const scene = game.data.scenes[game.dialogue.sceneId];
  const node = scene.nodes[game.dialogue.nodeId];
  if (!node || node.type === "choice") return;
  if (node.end_type === "scene_end" || !node.next_node_id) {
    closeTalk(true);
    return;
  }
  game.dialogue.nodeId = node.next_node_id;
  renderTalk();
}

function choose(index) {
  if (game.mode !== "talk" || !game.dialogue) return;
  const options = game.dialogue.visibleOptions || [];
  const opt = options[index];
  if (!opt) return;
  applyEffects(opt.effects, game.flags, game.items);
  game.dialogue.nodeId = opt.next_node_id;
  refreshFlags();
  renderTalk();
}

function closeTalk(completed) {
  if (completed && game.dialogue) game.completed.add(game.dialogue.sceneId);
  game.dialogue = null;
  game.mode = "play";
  els.talk.hidden = true;
  writeSave(snapshot());
  refreshFlags();
  refreshPlace();
}

function refreshFlags() {
  const names = Object.keys(game.flags).filter((key) => game.flags[key]);
  els.flags.textContent = names.length ? names.join(" · ") : "";
}

function updateCamera() {
  if (!game.player) {
    camera.position.set(0, 2, 6);
    camera.lookAt(0, 1, 0);
    return;
  }
  const target = game.player.position.clone();
  target.y = 1.35;
  if (game.mode === "talk" && game.dialogue?.actor) {
    const other = game.dialogue.actor.mesh.position;
    const mid = target.clone().lerp(new THREE.Vector3(other.x, 1.35, other.z), 0.5);
    const side = new THREE.Vector3(Math.cos(game.camYaw), 0, Math.sin(game.camYaw));
    camera.position.copy(mid).add(side.multiplyScalar(2.6)).add(new THREE.Vector3(0, 1.3, 0));
    camera.lookAt(mid);
    return;
  }
  const cp = Math.cos(game.camPitch);
  let dist = 4.4;
  while (dist > 1.4) {
    const x = target.x + Math.sin(game.camYaw) * dist * cp;
    const z = target.z + Math.cos(game.camYaw) * dist * cp;
    if (!game.map || !blocked(x, z, 0.25, game.map.colliders)) break;
    dist -= 0.3;
  }
  camera.position.set(
    target.x + Math.sin(game.camYaw) * dist * cp,
    target.y + Math.sin(game.camPitch) * dist + 0.4,
    target.z + Math.cos(game.camYaw) * dist * cp,
  );
  camera.lookAt(target);
}

function resize() {
  const w = window.innerWidth;
  const h = window.innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}

function toast(message) {
  els.toast.hidden = false;
  els.toast.textContent = message;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => {
    els.toast.hidden = true;
  }, 1400);
}

function dispose(object) {
  object.traverse((obj) => {
    if (obj.geometry) obj.geometry.dispose();
    if (obj.material) {
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      for (const mat of mats) mat.dispose();
    }
  });
}

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function exposeDebug() {
  window.__fog = {
    snapshot,
    startNew,
    saveGame,
    loadGame,
    advanceTalk,
    choose,
    tryInteract,
    teleport(x, z) {
      if (!game.player) return;
      game.player.position.x = x;
      game.player.position.z = z;
    },
    state() {
      return {
        mode: game.mode,
        map: game.mapId,
        player: game.player
          ? { x: game.player.position.x, z: game.player.position.z, yaw: game.yaw }
          : null,
        flags: { ...game.flags },
        completed: [...game.completed],
        dialogue: game.dialogue
          ? { scene_id: game.dialogue.sceneId, node_id: game.dialogue.nodeId }
          : null,
        prompt: els.prompt.hidden ? "" : els.prompt.textContent,
        text: els.text.textContent,
        who: els.who.textContent,
      };
    },
  };
}
