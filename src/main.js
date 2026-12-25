import * as THREE from "three";
import { applyEffects, choicePrompt, conditionsPass, lineSpeaker, loadGameData, optionText, speakerName } from "./data.js";
import { readSave, writeSave } from "./save.js";
import { blocked, buildMap, groundY, makeActor, onFloor, setKnownAssets } from "./world.js";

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
  travel: document.querySelector("#travel"),
  toast: document.querySelector("#toast"),
  btnNew: document.querySelector("#btn-new"),
  btnContinue: document.querySelector("#btn-continue"),
  btnSave: document.querySelector("#btn-save"),
  btnLoad: document.querySelector("#btn-load"),
};

const keys = new Set();
const heldUntilUp = new Set();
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
  setKnownAssets(assetPaths(game.data.manifest));
  if (readSave()) els.btnContinue.hidden = false;
  resize();
  bindUi();
  renderer.setAnimationLoop(frame);
  exposeDebug();
}

function assetPaths(manifest) {
  const paths = [];
  for (const item of manifest.assets || []) {
    if (item.path) paths.push(item.path);
    if (item.file) paths.push(item.file);
    for (const file of item.files || []) paths.push(file);
  }
  return paths.filter(Boolean).map((path) => (path.startsWith("/") ? path : `/${path}`));
}

function bindUi() {
  els.btnNew.addEventListener("click", () => startNew());
  els.btnContinue.addEventListener("click", () => loadGame());
  els.btnSave.addEventListener("click", () => saveGame());
  els.btnLoad.addEventListener("click", () => loadGame());
  window.addEventListener("resize", resize);
  window.addEventListener("keydown", (event) => {
    if (event.repeat || heldUntilUp.has(event.code)) return;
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
    } else if (game.mode === "travel" && event.code === "Escape") {
      closeTravel();
    } else if (game.mode === "play" && event.code === "KeyE") {
      tryInteract();
    }
  });
  window.addEventListener("keyup", (event) => {
    heldUntilUp.delete(event.code);
    keys.delete(event.code);
  });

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
    if (!dragging || game.mode === "talk" || game.mode === "travel") return;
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
  closeTravel();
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
  closeTravel();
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
      y: game.player.position.y,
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
  for (const code of keys) heldUntilUp.add(code);
  keys.clear();
  game.map = await buildMap(mapId, threeScene);
  game.player = await makeActor(playerCharId(mapId), { coat: 0x3d4a3a, accent: 0x2a2420, height: 1.52 });
  game.player.position.set(position[0], position[1] || 0, position[2]);
  game.player.position.y = groundY(position[0], position[2], position[1] || 0, game.map.floors);
  game.yaw = yaw;
  game.camYaw = yaw;
  game.mapId = mapId;
  threeScene.add(game.player);

  refreshPlace();

  for (const talk of mapDef.talk || []) {
    const sceneId = talkSceneId(talk) || talk.scene_id;
    const scene = sceneId ? game.data.scenes[sceneId] : null;
    const mesh = await makeActor(talk.char_id, colorsFor(talk.char_id));
    mesh.position.set(talk.position[0], talk.position[1] || 0, talk.position[2]);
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
  return open?.id || null;
}

function refreshPlace() {
  const mapDef = game.data.play.maps[game.mapId];
  const talk = (mapDef?.talk || [])[0];
  const sceneId = talk ? talkSceneId(talk) : mapDef?.title_from_scene;
  const story = sceneId ? game.data.scenes[sceneId] : null;
  els.place.textContent = story?.location || mapDef?.title_from_scene || game.mapId;
}

function playerCharId(mapId) {
  const hatless = new Set([
    "whitechapel",
    "baker_street_221b_night",
    "royal_opera_dressing_room",
    "moriarty_salon_anteroom",
    "royal_opera_seamstress_room",
  ]);
  return hatless.has(mapId) ? "char_mc_hatless" : "char_mc";
}

function colorsFor(charId) {
  if (charId === "char_npc_harold") return { coat: 0x4a3b32, accent: 0x2c2824, height: 1.7 };
  if (charId === "char_joan") return { coat: 0x3a4554, accent: 0x1e242c, height: 1.68 };
  if (charId === "char_charlotte") return { coat: 0x2f3540, accent: 0x1a1c20, height: 1.74 };
  if (charId === "char_clara") return { coat: 0x5a4638, accent: 0x2a2420, height: 1.64 };
  if (charId === "char_lestrade") return { coat: 0x343840, accent: 0x1c1e22, height: 1.76 };
  if (charId === "char_irene") return { coat: 0x5a3040, accent: 0x2a1820, height: 1.7 };
  if (charId === "char_npc_vance") return { coat: 0x3e4038, accent: 0x24261f, height: 1.66 };
  if (charId === "char_moran") return { coat: 0x3a4034, accent: 0x1e221c, height: 1.8 };
  if (charId === "char_judith") return { coat: 0x3a3048, accent: 0x1c1824, height: 1.68 };
  if (charId === "char_mycroft") return { coat: 0x3a3834, accent: 0x1c1a18, height: 1.82 };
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
}

function movePlayer(dx, dz) {
  const p = game.player.position;
  const nx = p.x + dx;
  const nz = p.z + dz;
  if (!blocked(nx, p.z, PLAYER_RADIUS, game.map.colliders, p.y) && onFloor(nx, p.z, game.map.floors)) p.x = nx;
  if (!blocked(p.x, nz, PLAYER_RADIUS, game.map.colliders, p.y) && onFloor(p.x, nz, game.map.floors)) p.z = nz;
  p.y = groundY(p.x, p.z, p.y, game.map.floors);
}

function updateFocus() {
  const p = game.player.position;
  let best = null;
  let bestDist = Infinity;
  for (const actor of game.actors) {
    if (!talkSceneId(actor)) continue;
    const dist = Math.hypot(actor.mesh.position.x - p.x, actor.mesh.position.z - p.z);
    if (dist <= actor.radius && dist < bestDist) {
      best = actor;
      bestDist = dist;
    }
  }
  game.focus = best;
  if (onPad()) {
    const ready = readyExits();
    els.prompt.hidden = ready.length === 0;
    els.prompt.textContent = ready.length === 1 ? `E ${exitLabel(ready[0])}` : ready.length ? "E 选择去处" : "";
  } else if (best && talkSceneId(best)) {
    els.prompt.hidden = false;
    els.prompt.textContent = `E 与${best.name}交谈`;
  } else {
    els.prompt.hidden = true;
  }
}

function onPad() {
  const mapDef = game.data.play.maps[game.mapId];
  const pad = mapDef?.exit_pad;
  if (!pad || !game.player) return false;
  const p = game.player.position;
  return Math.hypot(pad.position[0] - p.x, pad.position[2] - p.z) <= pad.radius;
}

function readyExits() {
  const mapDef = game.data.play.maps[game.mapId];
  const seen = new Set();
  const ready = [];
  for (const exit of mapDef.exits || []) {
    if (exit.requires_scene && !game.completed.has(exit.requires_scene)) continue;
    if (seen.has(exit.to_map)) continue;
    seen.add(exit.to_map);
    ready.push(exit);
  }
  return ready;
}

function exitLabel(exit) {
  const dest = game.data.play.maps[exit.to_map];
  const story = dest ? game.data.scenes[dest.title_from_scene] : null;
  return story?.location ? `前往 ${story.location}` : "离开";
}

let exitLock = false;

async function travel(exit) {
  exitLock = true;
  closeTravel();
  const dest = game.data.play.maps[exit.to_map];
  await enterMap(exit.to_map, dest.player_spawn.position, dest.player_spawn.yaw || 0);
  writeSave(snapshot());
  toast(exitLabel(exit));
  exitLock = false;
}

function openTravel(exits) {
  game.mode = "travel";
  els.prompt.hidden = true;
  els.travel.hidden = false;
  els.travel.innerHTML = "";
  for (const exit of exits) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = exitLabel(exit);
    button.addEventListener("click", () => travel(exit));
    els.travel.append(button);
  }
}

function closeTravel() {
  if (game.mode === "travel") game.mode = "play";
  els.travel.hidden = true;
  els.travel.innerHTML = "";
}

function tryInteract() {
  if (onPad()) {
    const ready = readyExits();
    if (ready.length === 1) travel(ready[0]);
    else if (ready.length > 1) openTravel(ready);
    return;
  }
  if (game.focus && talkSceneId(game.focus)) {
    openTalk(talkSceneId(game.focus), null, game.focus);
  }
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
  target.y = game.player.position.y + 1.35;
  if (game.mode === "talk" && game.dialogue?.actor) {
    const other = game.dialogue.actor.mesh.position;
    const mid = target.clone().lerp(new THREE.Vector3(other.x, other.y + 1.35, other.z), 0.5);
    const side = new THREE.Vector3(Math.cos(game.camYaw), 0, Math.sin(game.camYaw));
    camera.position.copy(mid).add(side.multiplyScalar(2.6)).add(new THREE.Vector3(0, 1.3, 0));
    camera.lookAt(mid);
    return;
  }
  const cp = Math.cos(game.camPitch);
  let dist = 0.85;
  for (let probe = 0.85; probe <= 4.4; probe += 0.2) {
    const x = target.x + Math.sin(game.camYaw) * probe * cp;
    const y = target.y + Math.sin(game.camPitch) * probe + 0.4;
    const z = target.z + Math.cos(game.camYaw) * probe * cp;
    if (game.map && (blocked(x, z, 0.28, game.map.colliders, game.player.position.y) || y > game.player.position.y + 2.55)) break;
    dist = probe;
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
        mapGlb: Boolean(game.map?.fromGlb),
        playerGlb: Boolean(game.player?.userData?.fromGlb),
        player: game.player
          ? { x: game.player.position.x, y: game.player.position.y, z: game.player.position.z, yaw: game.yaw }
          : null,
        camYaw: game.camYaw,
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
