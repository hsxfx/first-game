import * as THREE from "three";
import { GLTFLoader } from "./vendor/loaders/GLTFLoader.js";
import { clone as cloneSkinned } from "./vendor/utils/SkeletonUtils.js";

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
scene.add(hemi, key, key.target);

const DRESSED_MAPS = new Set([
  "assets/maps/whitechapel_apothecary.glb",
  "assets/maps/baker_street_221b.glb",
  "assets/maps/scotland_yard.glb",
]);
const fill = new THREE.DirectionalLight(0xd5deea, 0.0);
fill.position.set(-5, 4, -3);
scene.add(fill, fill.target);

function applyRoomLights(mapScene, night, dressed, mapPath) {
  if (dressed) {
    // Whitechapel and Scotland Yard keep one key and one fill.
    // 221B fixtures carry their own point lights onto the nearby walls.
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = night ? 1.05 : 1.18;
    scene.fog.near = 40;
    scene.fog.far = 80;
    hemi.intensity = 0;
    key.intensity = night ? 1.2 : 1.55;
    key.color.set(night ? 0xb7c4d6 : 0xffe1c2);
    key.position.set(4.5, 7.5, 3.2);
    fill.intensity = night ? 0.7 : 1.05;
    fill.color.set(night ? 0x8ea0b8 : 0xd5deea);
    if (mapPath === "assets/maps/baker_street_221b.glb") {
      renderer.toneMappingExposure = night ? 1.02 : 1.12;
      key.intensity = night ? 0.42 : 0.55;
      fill.intensity = night ? 0.22 : 0.32;
      hemi.intensity = night ? 0.18 : 0.30;
      mapScene.updateMatrixWorld(true);
      mapScene.traverse((obj) => {
        const extras = obj.userData || {};
        if (extras.kind !== "light") return;
        const color = extras.color || [1, 0.84, 0.48];
        const intensity = (extras.intensity || 1.6) * (night ? 0.55 : 1);
        const distance = extras.distance || 8;
        const lamp = new THREE.PointLight(
          new THREE.Color(color[0], color[1], color[2]),
          intensity,
          distance,
          1.55
        );
        // Dressed fixture meshes are baked in world space, so the node origin is not the lamp.
        const world = new THREE.Vector3();
        if (obj.isMesh && obj.geometry) {
          obj.geometry.computeBoundingBox();
          obj.geometry.boundingBox.getCenter(world);
          obj.localToWorld(world);
        } else {
          obj.getWorldPosition(world);
        }
        // Nudge wall lanterns into the room so the plaster beside the glass stays readable.
        const inward = {
          light_floor_street: [0, 0, -0.28],
          light_floor_street_far: [0, 0, -0.28],
          light_floor_hall: [0.32, 0, 0],
          light_hall_east: [-0.32, 0, 0],
          light_landing: [0, 0, 0.28],
          light_parlor_west: [0.34, 0, 0],
          light_parlor_west_hearth: [0.34, 0, 0],
          light_parlor_east: [-0.34, 0, 0],
          light_parlor_east_back: [-0.34, 0, 0],
        }[obj.name];
        if (inward) world.add(new THREE.Vector3(inward[0], inward[1], inward[2]));
        obj.worldToLocal(world);
        lamp.position.copy(world);
        obj.add(lamp);
      });
    }
    return;
  }
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.toneMappingExposure = 1;
  scene.fog.near = 18;
  scene.fog.far = 42;
  fill.intensity = 0;
  hemi.intensity = night ? 0.14 : 0.42;
  key.intensity = night ? 0.16 : 0.48;
  key.color.set(night ? 0x8ea0b8 : 0xffe2b8);
  key.position.set(6, 10, 4);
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

function orbitPosition(theta) {
  const { radius, phi, target } = orbit;
  return new THREE.Vector3(
    target.x + radius * Math.sin(phi) * Math.sin(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.cos(theta)
  );
}

function applyCamera() {
  camera.position.copy(orbitPosition(orbit.theta));
  camera.lookAt(orbit.target);
}

function clearDressedCamera(mapScene) {
  const meshes = [];
  mapScene.traverse((obj) => {
    if (obj.isMesh && !(obj.userData && obj.userData.gizmo)) meshes.push(obj);
  });
  const ray = new THREE.Raycaster();
  for (let i = 0; i < 24; i++) {
    const theta = 0.15 + i * (Math.PI / 12);
    const pos = orbitPosition(theta);
    const offset = pos.clone().sub(orbit.target);
    const dist = offset.length();
    ray.set(orbit.target, offset.normalize());
    const hits = ray.intersectObjects(meshes, false);
    if (!hits.length || hits[0].distance > dist - 0.35) {
      orbit.theta = theta;
      return;
    }
  }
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
  const dressed = DRESSED_MAPS.has(currentScene.map);
  applyRoomLights(mapGltf.scene, night, dressed, currentScene.map);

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
  if (dressed) {
    const focus = [];
    for (const stand of beat.stands) {
      const marker = markers.find((m) => m.userData.marker_id === stand.marker);
      if (marker) focus.push(marker.getWorldPosition(new THREE.Vector3()));
    }
    if (focus.length) {
      // Frame the first stand. Averaging street and upstairs stands lands the camera in a stairwell.
      orbit.target.copy(focus[0]);
      orbit.target.y = focus[0].y + 1.2;
      orbit.radius = 3.1;
      orbit.phi = 1.22;
      orbit.theta = 0.7;
      clearDressedCamera(mapGltf.scene);
    }
  }
  mapGltf.scene.traverse((obj) => {
    if (obj.name && obj.name.startsWith("ceiling_")) obj.visible = dressed;
  });

  const cache = {};
  for (const stand of beat.stands) {
    const marker = markers.find((m) => m.userData.marker_id === stand.marker);
    if (!marker) continue;
    if (!cache[stand.character]) {
      cache[stand.character] = await loadGltf("../assets/characters/" + stand.character + ".glb");
    }
    const figure = cloneSkinned(cache[stand.character].scene);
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
  if (params.get("gizmos") === "0") gizmoToggle.checked = false;
  const startScene = params.get("scene") || catalog.scenes[0].scene_id;
  if ([...sceneSelect.options].some((o) => o.value === startScene)) {
    sceneSelect.value = startScene;
  }
  await showScene(sceneSelect.value, params.get("beat") || undefined);
  if (params.get("cam")) {
    const [tx, ty, tz, theta, phi, radius] = params.get("cam").split(",").map(Number);
    orbit.target.set(tx, ty, tz);
    orbit.theta = theta;
    orbit.phi = phi;
    orbit.radius = radius;
  }
  applyCamera();
  renderer.render(scene, camera);
  document.body.dataset.ready = "1";
  renderer.setAnimationLoop(() => {
    applyCamera();
    key.target.position.copy(orbit.target);
    key.target.updateMatrixWorld();
    if (fill.intensity > 0) {
      fill.position.copy(camera.position);
      fill.target.position.copy(orbit.target);
      fill.target.updateMatrixWorld();
    }
    renderer.render(scene, camera);
  });
}

boot().catch((err) => {
  markerList.textContent = String(err);
  console.error(err);
});
