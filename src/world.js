import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const loader = new GLTFLoader();
let knownAssets = new Set();

export function setKnownAssets(paths) {
  knownAssets = new Set(paths.filter(Boolean));
}

const MAP_FILES = {
  whitechapel: ["assets/maps/whitechapel_apothecary.glb", "assets/maps/whitechapel.glb"],
  baker_221b: ["assets/maps/baker_street_221b.glb", "assets/maps/baker_221b.glb", "assets/maps/221b.glb"],
  baker_street_221b_night: ["assets/maps/baker_street_221b.glb"],
  scotland_yard_lestrade_backyard: ["assets/maps/scotland_yard.glb", "assets/maps/scotland_yard_lestrade_backyard.glb"],
  royal_opera_backstage: ["assets/maps/royal_opera_backstage.glb"],
  clerkenwell_brick_arch_teashed: ["assets/maps/clerkenwell_teashed.glb", "assets/maps/clerkenwell_brick_arch_teashed.glb"],
};

export async function buildMap(mapId, scene) {
  const root = new THREE.Group();
  root.name = mapId;
  const colliders = [];
  let floors = [];
  const glb = await loadFirst(MAP_FILES[mapId] || [`assets/maps/${mapId}.glb`]);
  if (glb) {
    hideGizmos(glb);
    root.add(glb);
    const surfaces = surfacesFromObject(glb);
    colliders.push(...surfaces.walls);
    floors = surfaces.floors;
  } else if (mapId === "baker_221b" || mapId === "221b" || mapId === "baker_street_221b_night") {
    colliders.push(...blockBaker(root));
  } else if (mapId === "whitechapel") {
    colliders.push(...blockWhitechapel(root));
  } else {
    colliders.push(...blockPlaceholder(root, mapId));
  }
  addLights(root, mapId);
  scene.add(root);
  return { root, colliders, floors, fromGlb: Boolean(glb) };
}

async function loadFirst(paths) {
  for (const path of paths) {
    const glb = await tryLoad(path.startsWith("/") ? path : `/${path}`);
    if (glb) {
      glb.userData.fromGlb = true;
      return glb;
    }
  }
  return null;
}

function hideGizmos(root) {
  root.traverse((obj) => {
    if (obj.name && obj.name.startsWith("gizmo_")) obj.visible = false;
  });
}

export async function makeActor(charId, colors) {
  const glb = await tryLoad(`/assets/characters/${charId}.glb`)
    || await tryLoad(`/assets/chars/${charId}.glb`);
  if (glb) {
    glb.userData.fromGlb = true;
    glb.traverse((obj) => {
      if (obj.isMesh) {
        obj.castShadow = true;
        obj.receiveShadow = true;
      }
    });
    return glb;
  }
  return placeholderPerson(colors);
}

export function placeholderPerson({ coat, accent, height = 1.62 }) {
  const group = new THREE.Group();
  const body = new THREE.Mesh(
    new THREE.CapsuleGeometry(0.28, height - 0.7, 4, 8),
    new THREE.MeshStandardMaterial({ color: coat, roughness: 0.85 }),
  );
  body.position.y = height * 0.48;
  body.castShadow = true;
  const head = new THREE.Mesh(
    new THREE.SphereGeometry(0.16, 12, 10),
    new THREE.MeshStandardMaterial({ color: 0xcbb39a, roughness: 0.7 }),
  );
  head.position.y = height - 0.12;
  head.castShadow = true;
  const hat = new THREE.Mesh(
    new THREE.CylinderGeometry(0.18, 0.2, 0.1, 10),
    new THREE.MeshStandardMaterial({ color: accent, roughness: 0.8 }),
  );
  hat.position.y = height + 0.02;
  group.add(body, head, hat);
  return group;
}

async function tryLoad(url) {
  if (!knownAssets.has(url)) return null;
  try {
    const res = await fetch(url);
    if (!res.ok) return null;
    const buffer = await res.arrayBuffer();
    const gltf = await loader.parseAsync(buffer, url.slice(0, url.lastIndexOf("/") + 1));
    return gltf.scene;
  } catch {
    return null;
  }
}

function addLights(root, mapId) {
  const night = mapId.includes("night");
  const baker = mapId === "baker_221b" || mapId === "221b" || mapId === "baker_street_221b_night";
  const hemi = new THREE.HemisphereLight(night ? 0x8ea0b4 : baker ? 0xd5dde6 : 0xb7c4ce, 0x3a3228, night ? 0.7 : 1.15);
  const sun = new THREE.DirectionalLight(night ? 0x9eb4d0 : 0xffe2c4, night ? 0.45 : baker ? 1.25 : 0.9);
  sun.position.set(4, 8, 3);
  sun.castShadow = true;
  const lamp = new THREE.PointLight(0xffc27a, baker ? 8 : 14, 16, 1.6);
  lamp.position.set(0, 2.3, baker ? -0.4 : -0.2);
  root.add(hemi, sun, lamp);
}

function blockPlaceholder(root, mapId) {
  const colliders = [];
  const tone = toneFor(mapId);
  root.add(box(0, -0.05, 1.2, 16, 0.1, 22, tone.floor));
  wall(root, colliders, 0, 1.7, -8.2, 14.4, 3.4, 0.35, tone.wall);
  wall(root, colliders, -7.1, 1.7, 1.0, 0.35, 3.4, 18.6, tone.wall);
  wall(root, colliders, 7.1, 1.7, 1.0, 0.35, 3.4, 18.6, tone.wall);
  wall(root, colliders, -4.3, 1.7, 10.2, 5.6, 3.4, 0.35, tone.wall);
  wall(root, colliders, 4.3, 1.7, 10.2, 5.6, 3.4, 0.35, tone.wall);
  wall(root, colliders, 0, 3.05, 10.2, 3.2, 0.7, 0.35, tone.wall);
  wall(root, colliders, -3.4, 0.45, -5.4, 2.2, 0.9, 1.1, tone.prop);
  wall(root, colliders, 3.6, 0.55, -4.8, 1.4, 1.1, 1.4, tone.prop);
  const pad = box(0, 0.03, 8.3, 2.4, 0.06, 2.4, tone.pad);
  root.add(pad);
  return colliders;
}

function toneFor(mapId) {
  let hash = 0;
  for (let i = 0; i < mapId.length; i++) hash = (hash * 33 + mapId.charCodeAt(i)) >>> 0;
  return {
    floor: 0x2a2622 + (hash % 0x101008),
    wall: 0x3e3832 + (hash % 0x141210),
    prop: 0x4a3d32,
    pad: 0x6a5844,
  };
}

function blockWhitechapel(root) {
  const colliders = [];
  root.add(box(0, -0.05, 1.2, 10, 0.1, 14, 0x3a342c));
  // back room
  wall(root, colliders, 0, 1.5, -3.4, 8.2, 3, 0.3, 0x4a4036);
  wall(root, colliders, -4.1, 1.5, 0.6, 0.3, 3, 8.2, 0x433b33);
  wall(root, colliders, 4.1, 1.5, 0.6, 0.3, 3, 8.2, 0x433b33);
  wall(root, colliders, -2.5, 1.5, 4.6, 3.2, 3, 0.3, 0x3e3830);
  wall(root, colliders, 2.5, 1.5, 4.6, 3.2, 3, 0.3, 0x3e3830);
  // counter and stove as solid props
  wall(root, colliders, 1.6, 0.55, -2.3, 2.2, 1.1, 0.7, 0x5a4634);
  wall(root, colliders, -2.2, 0.45, -2.4, 1.1, 0.9, 0.9, 0x2c2824);
  // alley
  wall(root, colliders, -2.3, 1.6, 6.5, 0.3, 3.2, 4.2, 0x3a342e);
  wall(root, colliders, 2.3, 1.6, 6.5, 0.3, 3.2, 4.2, 0x3a342e);
  wall(root, colliders, 0, 1.6, 8.5, 4.8, 3.2, 0.3, 0x342f2a);
  const lamp = new THREE.Mesh(
    new THREE.CylinderGeometry(0.06, 0.08, 2.4, 8),
    new THREE.MeshStandardMaterial({ color: 0x2a2a28 }),
  );
  lamp.position.set(1.5, 1.2, 6.2);
  root.add(lamp);
  return colliders;
}

function blockBaker(root) {
  const colliders = [];
  root.add(box(0, -0.05, 2.2, 12, 0.1, 20, 0x3c3a38));
  // street walls, deep enough for the follow camera
  wall(root, colliders, -3.4, 2.2, 5.4, 0.4, 4.4, 12, 0x5a534c);
  wall(root, colliders, 3.4, 2.2, 5.4, 0.4, 4.4, 12, 0x5a534c);
  wall(root, colliders, 0, 2.2, 11.4, 7.2, 4.4, 0.4, 0x4e4944);
  // facade with door gap
  wall(root, colliders, -2.3, 2.1, 2.2, 2.2, 4.2, 0.35, 0x6a5a4c);
  wall(root, colliders, 2.3, 2.1, 2.2, 2.2, 4.2, 0.35, 0x6a5a4c);
  wall(root, colliders, 0, 3.3, 2.2, 2.2, 1.6, 0.35, 0x6a5a4c);
  // parlor
  wall(root, colliders, 0, 1.6, -3.3, 7.2, 3.2, 0.3, 0x5c4e42);
  wall(root, colliders, -3.5, 1.6, -0.5, 0.3, 3.2, 5.6, 0x56483e);
  wall(root, colliders, 3.5, 1.6, -0.5, 0.3, 3.2, 5.6, 0x56483e);
  wall(root, colliders, -2.2, 1.5, 2.15, 2.4, 3, 0.28, 0x5c4e42);
  wall(root, colliders, 2.2, 1.5, 2.15, 2.4, 3, 0.28, 0x5c4e42);
  wall(root, colliders, 0.2, 0.4, -2.2, 1.6, 0.8, 0.7, 0x3f342c);
  const steps = box(0, 0.08, 2.7, 1.8, 0.16, 0.9, 0x6d675f);
  root.add(steps);
  return colliders;
}

function wall(root, colliders, x, y, z, sx, sy, sz, color) {
  root.add(box(x, y, z, sx, sy, sz, color));
  colliders.push({
    minx: x - sx / 2,
    maxx: x + sx / 2,
    minz: z - sz / 2,
    maxz: z + sz / 2,
  });
}

function box(x, y, z, sx, sy, sz, color) {
  const mesh = new THREE.Mesh(
    new THREE.BoxGeometry(sx, sy, sz),
    new THREE.MeshStandardMaterial({ color, roughness: 0.92 }),
  );
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function surfacesFromObject(object) {
  const walls = [];
  const floors = [];
  object.updateWorldMatrix(true, true);
  object.traverse((obj) => {
    if (!obj.isMesh || !obj.visible) return;
    if (obj.name && obj.name.startsWith("gizmo_")) return;
    const box3 = new THREE.Box3().setFromObject(obj);
    const height = box3.max.y - box3.min.y;
    const name = obj.name || "";
    const walkable = /(^|_)(floor|stair|step|steps|doormat|landing)(_|$|\d)/.test(name) || name === "shed_floor" || name === "coffee_shed";
    if (walkable && !/ceiling|roof/.test(name)) {
      floors.push({
        minx: box3.min.x,
        maxx: box3.max.x,
        minz: box3.min.z,
        maxz: box3.max.z,
        y: box3.max.y,
      });
      return;
    }
    // Blockout doors are ajar, and a few walls are solid boxes across the opening.
    if (/door|knocker/.test(name)) return;
    if (box3.max.y < 0.35) return;
    walls.push(wallBox(box3.min.x, box3.max.x, box3));
  });
  return { walls, floors };
}

function wallBox(minx, maxx, box3) {
  return {
    minx,
    maxx,
    minz: box3.min.z,
    maxz: box3.max.z,
    miny: box3.min.y,
    maxy: box3.max.y,
  };
}

export function onFloor(x, z, floors) {
  if (!floors || !floors.length) return true;
  return floors.some((floor) => x >= floor.minx - 0.05 && x <= floor.maxx + 0.05 && z >= floor.minz - 0.05 && z <= floor.maxz + 0.05);
}

export function groundY(x, z, currentY, floors) {
  if (!floors || !floors.length) return 0;
  let best = null;
  for (const floor of floors) {
    if (x < floor.minx - 0.05 || x > floor.maxx + 0.05 || z < floor.minz - 0.05 || z > floor.maxz + 0.05) continue;
    if (floor.y > currentY + 0.55) continue;
    if (best === null || floor.y > best) best = floor.y;
  }
  return best === null ? currentY : best;
}

export function blocked(x, z, radius, colliders, y = 0) {
  for (const c of colliders) {
    if (c.miny !== undefined && (y + 1.45 < c.miny || y + 0.25 > c.maxy)) continue;
    const nx = Math.max(c.minx, Math.min(x, c.maxx));
    const nz = Math.max(c.minz, Math.min(z, c.maxz));
    const dx = x - nx;
    const dz = z - nz;
    if (dx * dx + dz * dz < radius * radius) return true;
  }
  return false;
}
