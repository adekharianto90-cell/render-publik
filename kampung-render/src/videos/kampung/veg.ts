// Vegetasi ronde 2 (perintah pengguna: "Untuk tumbuhan ambil dari treegen
// dan SEI rotan"): GLB TreeGen (kelapa kartun flat/toon + LOD, mangga, sukun,
// pisang) dan GLB pisang Desa Sei Rotan dimuat lewat public/kampung/, lalu
// materialnya dikonversi ke two-tone Lambert dunia kampung (flat/toon paten)
// dengan vertex color + alphaTest daun dipertahankan, dan sway angin shader
// (mahkota/pohon bergoyang paten) yang membengkok ∝ tinggi² dengan fase per
// instance. Instancing prosedural paten: satu InstancedMesh per bagian mesh.
import * as THREE from "three";
import { twoTone } from "./shade";

export const WIND_U = { value: 0 };

type VegOpts = { swayAmp?: number; swayRef?: number; lift?: number; tint?: THREE.ColorRepresentation; leafBoost?: [number, number, number] };

/** GLB material (MeshStandard/Physical dari Blender/TreeGen) -> two-tone Lambert flat/toon. */
export const vegMat = (src: THREE.Material, geo: THREE.BufferGeometry, opts: VegOpts = {}) => {
  const s = src as THREE.MeshStandardMaterial;
  const hasColor = !!geo.getAttribute("color");
  const leaf = (s.alphaTest ?? 0) > 0 || (!!s.map && s.transparent) || /daun/i.test(s.name ?? ""); // ronde 5: daun kelapa/pisang tanpa alpha/tekstur tetap daun
  const baseCol = opts.tint ? new THREE.Color(opts.tint)
    : s.color ? s.color.clone() : new THREE.Color("#ffffff");
  if (leaf && !opts.tint) {
    const lb = opts.leafBoost ?? [1.7, 1.9, 1.45]; // daun TreeGen gelap; ronde 5 diturunkan agar tidak pucat tanpa outline
    baseCol.multiply(new THREE.Color(lb[0], lb[1], lb[2]));
  }
  const m = new THREE.MeshLambertMaterial({
    color: baseCol,
    ...(s.map ? { map: s.map } : {}),
    vertexColors: hasColor,
    alphaTest: leaf ? 0.42 : 0,
    side: leaf ? THREE.DoubleSide : THREE.FrontSide,
    fog: false, // ronde 3: pohon lereng bukit tidak boleh pucat berkabut (warna cerah paten)
    emissive: s.emissive ? s.emissive.clone().multiplyScalar(0.35) : new THREE.Color("#000000"),
  });
  twoTone(m, opts.lift ?? 0.85);
  const amp = opts.swayAmp ?? 0.05, ref = opts.swayRef ?? 6;
  const prev = m.onBeforeCompile;
  m.onBeforeCompile = (sh, renderer) => {
    prev?.(sh, renderer);
    sh.uniforms.uWind = WIND_U;
    sh.vertexShader = "uniform float uWind;\n" + sh.vertexShader.replace(
      "#include <begin_vertex>",
      `#include <begin_vertex>
       {
         float ph = 0.0;
         #ifdef USE_INSTANCING
           ph = instanceMatrix[3][0] * 0.37 + instanceMatrix[3][2] * 0.53;
         #endif
         float bend = pow(clamp(position.y / ${ref.toFixed(2)}, 0.0, 1.0), 2.0);
         transformed.x += sin(uWind * 1.25 + ph) * ${amp.toFixed(3)} * bend;
         transformed.z += cos(uWind * 0.97 + ph * 1.31) * ${(amp * 0.7).toFixed(3)} * bend;
       }`);
  };
  m.customProgramCacheKey = () => `vegSway_${amp.toFixed(3)}_${ref.toFixed(2)}_${(opts.lift ?? 0.85).toFixed(2)}`;
  return m;
};

/** Convert every mesh material in a loaded GLB scene to veg two-tone (in place, once). */
export const prepVeg = (scene: THREE.Object3D, opts: VegOpts = {}) => {
  scene.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    const conv = mats.map((mm) => vegMat(mm, mesh.geometry, opts));
    mesh.material = Array.isArray(mesh.material) ? conv : conv[0];
    mesh.castShadow = true;
    mesh.receiveShadow = true;
  });
  return scene;
};

type Part = { geo: THREE.BufferGeometry; mat: THREE.Material; local: THREE.Matrix4 };
const partsOf = (scene: THREE.Object3D): Part[] => {
  scene.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(scene.matrixWorld).invert();
  const parts: Part[] = [];
  scene.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    const local = new THREE.Matrix4().multiplyMatrices(inv, mesh.matrixWorld);
    const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    // multi-material groups: fall back to first material (our veg GLBs are single-material per mesh)
    parts.push({ geo: mesh.geometry, mat: mats[0], local });
  });
  return parts;
};

/** Procedural instancing paten: place N copies of a GLB plant, one InstancedMesh per part. */
export const instanceVeg = (root: THREE.Object3D, scene: THREE.Object3D, placements: THREE.Matrix4[],
  opts: { shadow?: boolean } = {}) => {
  if (!placements.length) return;
  for (const part of partsOf(scene)) {
    const inst = new THREE.InstancedMesh(part.geo, part.mat, placements.length);
    const m4 = new THREE.Matrix4();
    placements.forEach((p, i) => inst.setMatrixAt(i, m4.multiplyMatrices(p, part.local)));
    inst.castShadow = opts.shadow ?? true;
    inst.receiveShadow = true;
    inst.frustumCulled = false;
    root.add(inst);
  }
};

/** Placement matrix: position + yaw + uniform scale (+ optional lean toward +x before yaw). */
export const place = (x: number, y: number, z: number, scale: number, yaw = 0, lean = 0) =>
  new THREE.Matrix4().compose(
    new THREE.Vector3(x, y, z),
    new THREE.Quaternion().setFromEuler(new THREE.Euler(0, yaw, lean, "YXZ")),
    new THREE.Vector3(scale, scale, scale));
