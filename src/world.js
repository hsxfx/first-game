import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const loader = new GLTFLoader();
let knownAssets = new Set();

export function setKnownAssets(paths) {
  knownAssets = new Set(paths.filter(Boolean));
}

export async function buildMap(mapId, scene) {
  const root = new THREE.Group();
  root.name = mapId;
  const colliders = [];
  const glb = await tryLoad(`/assets/maps/${mapId}.glb`)
    || (mapId === "baker_221b" ? await tryLoad("/assets/maps/221b.glb") : null)
    || (mapId === "221b" ? await tryLoad("/assets/maps/baker_221b.glb") : null);
  if (glb) {
    root.add(glb);
    colliders.push(...collidersFromObject(glb));
  } else if (mapId === "baker_221b" || mapId === "221b") {
    colliders.push(...blockBaker(root));
  } else {
    colliders.push(...blockWhitechapel(root));
  }
  addLights(root, mapId);
  scene.add(root);
  return { root, colliders };
}

export async function makeActor(charId, colors) {
  const glb = await tryLoad(`/assets/chars/${charId}.glb`);
  if (glb) {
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
  const hemi = new THREE.HemisphereLight(mapId === "baker_221b" ? 0xd5dde6 : 0xb7c4ce, 0x3a3228, 1.15);
  const sun = new THREE.DirectionalLight(0xffe2c4, mapId === "baker_221b" ? 1.25 : 0.9);
  sun.position.set(4, 8, 3);
  sun.castShadow = true;
  const lamp = new THREE.PointLight(0xffc27a, mapId === "baker_221b" ? 8 : 14, 16, 1.6);
  lamp.position.set(0, 2.3, mapId === "baker_221b" ? -0.4 : -0.2);
  root.add(hemi, sun, lamp);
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

function collidersFromObject(object) {
  const colliders = [];
  object.updateWorldMatrix(true, true);
  object.traverse((obj) => {
    if (!obj.isMesh) return;
    const box3 = new THREE.Box3().setFromObject(obj);
    if (box3.max.y < 0.4) return;
    colliders.push({
      minx: box3.min.x,
      maxx: box3.max.x,
      minz: box3.min.z,
      maxz: box3.max.z,
    });
  });
  return colliders;
}

export function blocked(x, z, radius, colliders) {
  for (const c of colliders) {
    const nx = Math.max(c.minx, Math.min(x, c.maxx));
    const nz = Math.max(c.minz, Math.min(z, c.maxz));
    const dx = x - nx;
    const dz = z - nz;
    if (dx * dx + dz * dz < radius * radius) return true;
  }
  return false;
}
