import * as THREE from "three";
import { GLTFLoader } from "./vendor/loaders/GLTFLoader.js";

const canvas = document.getElementById("view");
const sceneSelect = document.getElementById("scene");
const beatSelect = document.getElementById("beat");
const gizmoToggle = document.getElementById("gizmos");
const markerList = document.getElementById("markers");

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x1a1816);
scene.fog = new THREE.Fog(0x1a1816, 18, 42);

const camera = new THREE.PerspectiveCamera(55, 1, 0.05, 120);
const hemi = new THREE.HemisphereLight(0xc9d2dc, 0x3a2a20, 0.42);
const key = new THREE.DirectionalLight(0xffe2b8, 0.48);
key.position.set(6, 10, 4);
scene.add(hemi, key);

function applyRoomLights(mapScene, night) {
  hemi.intensity = night ? 0.14 : 0.42;
  key.intensity = night ? 0.16 : 0.48;
  key.color.set(night ? 0x8ea0b8 : 0xffe2b8);
  mapScene.traverse((obj) => {
    const extras = obj.userData || {};
    if (extras.kind !== "light") return;
    const color = extras.color || [1, 0.84, 0.48];
    const intensity = (extras.intensity || 1.6) * (night ? 0.45 : 1);
    const distance = extras.distance || 8;
    const lamp = new THREE.PointLight(
      new THREE.Color(color[0], color[1], color[2]),
      intensity,
      distance,
      1.6
    );
    lamp.position.set(0, -0.05, 0);
    obj.add(lamp);
  });
}

const loader = new GLTFLoader();
const root = new THREE.Group();
scene.add(root);

const orbit = {
  target: new THREE.Vector3(0, 1.2, 0),
  radius: 8,
  theta: 0.7,
  phi: 1.15,
  dragging: false,
  lastX: 0,
  lastY: 0,
};

function applyCamera() {
  const { radius, theta, phi, target } = orbit;
  camera.position.set(
    target.x + radius * Math.sin(phi) * Math.sin(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.cos(theta)
  );
  camera.lookAt(target);
}

canvas.addEventListener("pointerdown", (e) => {
  orbit.dragging = true;
  orbit.lastX = e.clientX;
  orbit.lastY = e.clientY;
  canvas.setPointerCapture(e.pointerId);
});
canvas.addEventListener("pointerup", () => {
  orbit.dragging = false;
});
canvas.addEventListener("pointermove", (e) => {
  if (!orbit.dragging) return;
  orbit.theta -= (e.clientX - orbit.lastX) * 0.005;
  orbit.phi = Math.min(1.5, Math.max(0.15, orbit.phi + (e.clientY - orbit.lastY) * 0.005));
  orbit.lastX = e.clientX;
  orbit.lastY = e.clientY;
});
canvas.addEventListener("wheel", (e) => {
  orbit.radius = Math.min(28, Math.max(2.2, orbit.radius + e.deltaY * 0.01));
}, { passive: true });

function resize() {
  const w = canvas.clientWidth;
  const h = canvas.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / Math.max(h, 1);
  camera.updateProjectionMatrix();
}
window.addEventListener("resize", resize);

function loadGltf(url) {
  return new Promise((resolve, reject) => loader.load(url, resolve, undefined, reject));
}

function clearRoot() {
  while (root.children.length) {
    const child = root.children.pop();
    child.traverse((obj) => {
      if (obj.geometry) obj.geometry.dispose();
    });
  }
}

function markerNodes(mapScene) {
  const found = [];
  mapScene.traverse((obj) => {
    const extras = obj.userData || {};
    if (extras.marker_id && extras.kind) found.push(obj);
  });
  return found;
}

let catalog = null;
let currentScene = null;

function beatsFor(staging) {
  const beats = [{ id: "opening", label: "Opening stands", stands: staging.stands.filter((s) => !s.marker.includes("alley") && !s.marker.includes("upstairs") && !s.marker.includes("lower") && !s.marker.includes("carriage") && !s.marker.includes("stair")) }];
  staging.stands.forEach((stand, i) => {
    beats.push({ id: stand.id, label: stand.id, stands: [stand] });
  });
  beats.push({ id: "all", label: "All stands", stands: staging.stands });
  return beats;
}

async function showScene(sceneId, beatId) {
  currentScene = catalog.scenes.find((s) => s.scene_id === sceneId);
  const beats = beatsFor(currentScene);
  if (![...beatSelect.options].some((o) => o.value === beatId)) {
    beatSelect.innerHTML = "";
    beats.forEach((b) => {
      const opt = document.createElement("option");
      opt.value = b.id;
      opt.textContent = b.label;
      beatSelect.appendChild(opt);
    });
  }
  beatSelect.value = beatId || beats[0].id;
  const beat = beats.find((b) => b.id === beatSelect.value) || beats[0];

  clearRoot();
  const mapGltf = await loadGltf("../" + currentScene.map);
  root.add(mapGltf.scene);
  const night = String(currentScene.location_id || "").includes("night");
  applyRoomLights(mapGltf.scene, night);

  const markers = markerNodes(mapGltf.scene);
  markerList.innerHTML = markers
    .map((m) => `<div>${m.userData.marker_id}</div>`)
    .join("");

  const showGizmos = gizmoToggle.checked;
  mapGltf.scene.traverse((obj) => {
    if (obj.userData && obj.userData.gizmo) obj.visible = showGizmos;
  });

  const box = new THREE.Box3().setFromObject(mapGltf.scene);
  const center = box.getCenter(new THREE.Vector3());
  const size = box.getSize(new THREE.Vector3());
  orbit.target.copy(center);
  orbit.target.y = Math.max(1.4, center.y);
  orbit.radius = Math.max(size.x, size.y, size.z) * 0.85;
  orbit.phi = 0.72;
  orbit.theta = 0.95;
  mapGltf.scene.traverse((obj) => {
    if (obj.name && obj.name.startsWith("ceiling_")) obj.visible = false;
  });

  const cache = {};
  for (const stand of beat.stands) {
    const marker = markers.find((m) => m.userData.marker_id === stand.marker);
    if (!marker) continue;
    if (!cache[stand.character]) {
      cache[stand.character] = await loadGltf("../assets/characters/" + stand.character + ".glb");
    }
    const figure = cache[stand.character].scene.clone(true);
    figure.position.copy(marker.getWorldPosition(new THREE.Vector3()));
    figure.quaternion.copy(marker.getWorldQuaternion(new THREE.Quaternion()));
    root.add(figure);
  }
}

async function boot() {
  catalog = await fetch("../data/catalog.json").then((r) => r.json());
  catalog.scenes.forEach((s) => {
    const opt = document.createElement("option");
    opt.value = s.scene_id;
    opt.textContent = s.scene_id + " · " + s.location_id;
    sceneSelect.appendChild(opt);
  });
  sceneSelect.addEventListener("change", () => showScene(sceneSelect.value));
  beatSelect.addEventListener("change", () => showScene(sceneSelect.value, beatSelect.value));
  gizmoToggle.addEventListener("change", () => showScene(sceneSelect.value, beatSelect.value));
  resize();
  const params = new URLSearchParams(location.search);
  const startScene = params.get("scene") || catalog.scenes[0].scene_id;
  if ([...sceneSelect.options].some((o) => o.value === startScene)) {
    sceneSelect.value = startScene;
  }
  await showScene(sceneSelect.value, params.get("beat") || undefined);
  applyCamera();
  renderer.render(scene, camera);
  document.body.dataset.ready = "1";
  renderer.setAnimationLoop(() => {
    applyCamera();
    renderer.render(scene, camera);
  });
}

boot().catch((err) => {
  markerList.textContent = String(err);
  console.error(err);
});
