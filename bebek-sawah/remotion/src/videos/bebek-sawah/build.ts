// Static scenery: merged batches (one mesh per material), box-section strands rebuilt along a path every frame
// (chains, rails), and the town on both banks: gabled houses with painted facades, church, mill + chimneys, quay,
// hills and CC0 Kenney props (trees, lanterns, stalls, hedges).
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { D0, PLOT_L, PLOT_R, BUND_Y, COOP_AT } from "./story";
import { brick, rng, ctex, rep, facadeHD, roofHD, stoneHD, beamHD, planksHD } from "./paint";
import { twoTone } from "./shade";

export type Kit = Record<string, THREE.Object3D>;
export const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// ---------------- materials (shared, cached) ----------------
const mats = new Map<string, THREE.Material>();
/** materials whose Strands are built as real interlocking chain links (MAT pass) instead of a textured box tube */
const CHAIN_MATS = new WeakSet<THREE.Material>();
export const lam = (key: string, make: () => THREE.MeshLambertMaterialParameters) => {
  let m = mats.get(key) as THREE.MeshLambertMaterial | undefined;
  if (!m) {
    if (key === "chainHD") {
      // MAT pass: the chain material (world.ts) becomes slate blue-grey iron with a soft painted-metal highlight;
      // its Strands switch to link geometry, so links read in close-ups (bank f1780, overhead f1650)
      const c = twoTone(new THREE.MeshPhongMaterial({ color: "#7a8490", specular: "#6c727b", shininess: 30 }));
      CHAIN_MATS.add(c);
      m = c as unknown as THREE.MeshLambertMaterial;
    } else m = twoTone(new THREE.MeshLambertMaterial(make()));
    mats.set(key, m);
  }
  return m;
};
const lamOf = new Map<string, THREE.MeshLambertMaterial>();

// ---------------- water ripples + rice sway (user 12 Des) ----------------
// One shared ripple field: world.ts writes duck/snail positions + strength into uSrc every
// frame; the paddy water shader draws expanding rings + moving light from it, and the rice
// leaf shader sways in the wind with amplitude boosted by the same field — so rice near a
// passing duck shakes harder, then settles. Cause and effect share one parameter.
export const RIPPLE_N = 18;
export const RIPPLE = {
  uTime: { value: 0 },
  uSrc: { value: Array.from({ length: RIPPLE_N }, () => new THREE.Vector4(0, 0, 0, 0)) }, // x, z, strength, phase
};
const RIPPLE_GLSL = /* glsl */ `
uniform float uTime;
uniform vec4 uSrc[${RIPPLE_N}];
float rippleAt(vec2 p) {
  float r = 0.0;
  for (int i = 0; i < ${RIPPLE_N}; i++) {
    float d = distance(p, uSrc[i].xy);
    r += uSrc[i].z * sin(d * 9.0 - uTime * 7.0 + uSrc[i].w) * exp(-d * 0.85);
  }
  return r;
}`;
type Shader = { uniforms: Record<string, unknown>; vertexShader: string; fragmentShader: string };
const chainShader = (m: THREE.MeshLambertMaterial, tag: string, fn: (sh: Shader) => void) => {
  const prev = m.onBeforeCompile.bind(m);
  const prevKey = m.customProgramCacheKey.bind(m);
  m.onBeforeCompile = (sh, renderer) => { prev(sh, renderer); Object.assign(sh.uniforms, RIPPLE); fn(sh as unknown as Shader); };
  m.customProgramCacheKey = () => prevKey() + tag;
};
/** rice leaves/panicles: gentle wind sway (phase varies per clump) + ripple-driven shake */
const riceSway = (m: THREE.MeshLambertMaterial) => {
  if ((m as unknown as { __sway?: boolean }).__sway) return m;
  (m as unknown as { __sway?: boolean }).__sway = true;
  chainShader(m, "|riceSway1", (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\n" + RIPPLE_GLSL)
      .replace("#include <begin_vertex>", /* glsl */ `#include <begin_vertex>
      {
        float hf = clamp((position.y - 0.03) / 0.7, 0.0, 1.0); hf *= hf; // base planted, tips move
        float ph = position.x * 1.7 + position.z * 2.3; // per-clump phase, never uniform
        float wind = sin(uTime * 1.7 + ph) + 0.6 * sin(uTime * 2.9 + ph * 1.7);
        float rip = clamp(rippleAt(position.xz), -1.2, 1.2);
        transformed.x += (0.026 * wind + 0.045 * rip) * hf;
        transformed.z += (0.016 * cos(uTime * 1.3 + ph) + 0.03 * rip) * hf;
      }`);
  });
  return m;
};
/** paddy water: small surface waves + expanding rings from ducks/snails + moving light bands */
const waterRipple = (m: THREE.MeshLambertMaterial) => {
  if ((m as unknown as { __rip?: boolean }).__rip) return m;
  (m as unknown as { __rip?: boolean }).__rip = true;
  chainShader(m, "|waterRipple3", (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\n" + RIPPLE_GLSL + "\nvarying vec2 vWp;")
      .replace("#include <begin_vertex>", /* glsl */ `#include <begin_vertex>
      {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWp = wp.xz;
        transformed.y += 0.006 * sin(wp.x * 3.1 + uTime * 1.6) * sin(wp.z * 2.3 - uTime * 1.1)
          + 0.011 * clamp(rippleAt(wp.xz), -1.2, 1.2);
      }`);
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", "#include <common>\n" + RIPPLE_GLSL + "\nvarying vec2 vWp;")
      .replace("#include <color_fragment>", /* glsl */ `#include <color_fragment>
      {
        float rip = clamp(rippleAt(vWp), -1.0, 1.4);
        float band = sin(vWp.x * 2.1 + vWp.y * 3.7 + uTime * 1.4) * sin(vWp.y * 1.3 - uTime * 0.9);
        // brighten crests, barely darken troughs (many ducks must not muddy the water)
        diffuseColor.rgb *= 1.0 + 0.04 * band + (rip > 0.0 ? 0.14 * rip : 0.045 * rip);
        diffuseColor.rgb += vec3(0.09, 0.12, 0.13) * smoothstep(0.5, 0.95, rip); // sunlit ring crests
      }`);
  });
  return m;
};
// the nature kit ships a teal palette; our valley wants storybook greens and browns
const GREENS = ["#62ae4c", "#56a447", "#72b853"];
const RECOLOR: Record<string, string> = { grass: "#6aab4f", leafsDark: "#4a9142", woodBark: "#8a5a3c", woodInner: "#e8cfa4", wood: "#a8724a",
  woodDark: "#7a4f33", dirt: "#8a6a4a", stone: "#b7b4ad" };
/** Kenney GLB materials -> Lambert, so the whole world shares one lighting model */
const toLambert = (m: THREE.Material) => {
  let l = lamOf.get(m.uuid);
  if (!l) {
    const s = m as THREE.MeshStandardMaterial;
    const col = m.name === "leafsGreen" ? GREENS[lamOf.size % 3] : RECOLOR[m.name];
    l = twoTone(new THREE.MeshLambertMaterial({ color: col ? new THREE.Color(col) : s.color?.clone() ?? new THREE.Color("#ffffff"), map: s.map ?? null, side: s.side, alphaTest: s.alphaTest }));
    lamOf.set(m.uuid, l);
  }
  return l;
};

// ---------------- geometry pieces ----------------
const f32 = (a: THREE.BufferAttribute | THREE.InterleavedBufferAttribute) => {
  const out = new Float32Array(a.count * a.itemSize);
  for (let i = 0; i < a.count; i++) for (let k = 0; k < a.itemSize; k++) out[i * a.itemSize + k] = a.getComponent(i, k);
  return new THREE.Float32BufferAttribute(out, a.itemSize);
};
/** quad a,b,c,d counter-clockwise seen from its front; uv (u0,v0) at a, (u1,v1) at c */
export const quad = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3, d: THREE.Vector3, u1 = 1, v1 = 1, u0 = 0, v0 = 0) => {
  const g = new THREE.BufferGeometry();
  const n = new THREE.Vector3().subVectors(b, a).cross(new THREE.Vector3().subVectors(d, a)).normalize();
  g.setAttribute("position", new THREE.Float32BufferAttribute([a, b, c, a, c, d].flatMap((v) => [v.x, v.y, v.z]), 3));
  g.setAttribute("normal", new THREE.Float32BufferAttribute([0, 1, 2, 3, 4, 5].flatMap(() => [n.x, n.y, n.z]), 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute([u0, v0, u1, v0, u1, v1, u0, v0, u1, v1, u0, v1], 2));
  return g;
};
export const tri = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3) => {
  const g = new THREE.BufferGeometry();
  const n = new THREE.Vector3().subVectors(b, a).cross(new THREE.Vector3().subVectors(c, a)).normalize();
  g.setAttribute("position", new THREE.Float32BufferAttribute([a, b, c].flatMap((v) => [v.x, v.y, v.z]), 3));
  g.setAttribute("normal", new THREE.Float32BufferAttribute([0, 1, 2].flatMap(() => [n.x, n.y, n.z]), 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, 0.5, 1], 2));
  return g;
};
/** axis box from min to max, texture tiled every `tile` metres (0 = one image per face) */
export const boxGeo = (min: THREE.Vector3, max: THREE.Vector3, tile = 0, bottom = false) => {
  const [x0, y0, z0] = [min.x, min.y, min.z], [x1, y1, z1] = [max.x, max.y, max.z];
  const t = (a: number) => (tile ? a / tile : 1);
  const w = x1 - x0, h = y1 - y0, d = z1 - z0;
  const faces = [
    quad(V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1), t(w), t(h)),
    quad(V(x1, y0, z0), V(x0, y0, z0), V(x0, y1, z0), V(x1, y1, z0), t(w), t(h)),
    quad(V(x0, y0, z0), V(x0, y0, z1), V(x0, y1, z1), V(x0, y1, z0), t(d), t(h)),
    quad(V(x1, y0, z1), V(x1, y0, z0), V(x1, y1, z0), V(x1, y1, z1), t(d), t(h)),
    quad(V(x0, y1, z1), V(x1, y1, z1), V(x1, y1, z0), V(x0, y1, z0), t(w), t(d)),
  ];
  if (bottom) faces.push(quad(V(x0, y0, z0), V(x1, y0, z0), V(x1, y0, z1), V(x0, y0, z1), t(w), t(d)));
  return mergeGeometries(faces, false);
};

/** collects pieces by material and merges them into one static mesh per material */
export class Batch {
  private g = new Map<THREE.Material, THREE.BufferGeometry[]>();
  add(geo: THREE.BufferGeometry, mat: THREE.Material, m?: THREE.Matrix4) {
    const src = geo.index ? geo.toNonIndexed() : geo;
    const x = new THREE.BufferGeometry();
    x.setAttribute("position", f32(src.attributes.position));
    if (src.attributes.normal) x.setAttribute("normal", f32(src.attributes.normal)); else x.computeVertexNormals();
    x.setAttribute("uv", src.attributes.uv ? f32(src.attributes.uv) : new THREE.Float32BufferAttribute(new Float32Array(src.attributes.position.count * 2), 2));
    if (m) x.applyMatrix4(m);
    const l = this.g.get(mat);
    if (l) l.push(x); else this.g.set(mat, [x]);
  }
  addObject(o: THREE.Object3D, m: THREE.Matrix4) {
    o.updateMatrixWorld(true);
    o.traverse((c) => {
      const mesh = c as THREE.Mesh;
      if (!mesh.isMesh) return;
      this.add(mesh.geometry, toLambert(Array.isArray(mesh.material) ? mesh.material[0] : mesh.material), new THREE.Matrix4().multiplyMatrices(m, mesh.matrixWorld));
    });
  }
  build(parent: THREE.Object3D, cast = true) {
    for (const [mat, list] of this.g) {
      const mesh = new THREE.Mesh(mergeGeometries(list, false), mat);
      mesh.castShadow = cast; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false;
      parent.add(mesh);
    }
    this.g.clear();
  }
}

// ---------------- strands: box-section tube along a path, rebuilt in place ----------------
// chain-link template (MAT pass): a stadium-shaped ring tube in link space (x along the chain, y in the ring plane,
// z across), NS centre-line samples x NR tube sides, smooth normals (clean ink silhouettes, no facet creases)
const LNS = 16, LNR = 6;
type LinkT = { p: Float32Array; n: Float32Array; idx: number[]; pitch: number };
const linkTemplate = (h: number): LinkT => {
  const ow = h * 0.85, rb = ow * 0.14, ol = ow * 1.62, rc = ow / 2 - rb, hl = ol / 2 - rb - rc;
  const p = new Float32Array(LNS * LNR * 3), n = new Float32Array(LNS * LNR * 3), idx: number[] = [];
  for (let j = 0; j < LNS; j++) {
    const th = (2 * Math.PI * (j + 0.5)) / LNS, nx = Math.cos(th), ny = Math.sin(th);
    const cx = rc * nx + Math.sign(nx) * hl, cy = rc * ny;
    for (let k = 0; k < LNR; k++) {
      const ph = (2 * Math.PI * k) / LNR, cp = Math.cos(ph), sp = Math.sin(ph), o = (j * LNR + k) * 3;
      p[o] = cx + rb * cp * nx; p[o + 1] = cy + rb * cp * ny; p[o + 2] = rb * sp;
      n[o] = cp * nx; n[o + 1] = cp * ny; n[o + 2] = sp;
      const a = j * LNR + k, b = j * LNR + ((k + 1) % LNR), c = ((j + 1) % LNS) * LNR + ((k + 1) % LNR), d = ((j + 1) % LNS) * LNR + k;
      idx.push(a, d, c, a, c, b); // outward winding
    }
  }
  return { p, n, idx, pitch: ol - 4 * rb };
};

export class Strand {
  mesh: THREE.Mesh;
  private pos: Float32Array; private nor: Float32Array; private uv: Float32Array;
  private lt: LinkT | null = null; private maxLinks = 0;
  constructor(public n: number, public w: number, public h: number, mat: THREE.Material, public tile = 1, cast = true) {
    const g = new THREE.BufferGeometry();
    if (CHAIN_MATS.has(mat)) {
      // link mode: up to maxLinks interlocking links laid along the path every frame (draw range = links used)
      const lt = (this.lt = linkTemplate(h)), nv = LNS * LNR;
      this.maxLinks = 440;
      this.pos = new Float32Array(this.maxLinks * nv * 3); this.nor = new Float32Array(this.maxLinks * nv * 3); this.uv = new Float32Array(this.maxLinks * nv * 2);
      const idx = new Uint32Array(this.maxLinks * lt.idx.length);
      for (let l = 0; l < this.maxLinks; l++) for (let i = 0; i < lt.idx.length; i++) idx[l * lt.idx.length + i] = lt.idx[i] + l * nv;
      g.setAttribute("position", new THREE.BufferAttribute(this.pos, 3));
      g.setAttribute("normal", new THREE.BufferAttribute(this.nor, 3));
      g.setAttribute("uv", new THREE.BufferAttribute(this.uv, 2));
      g.setIndex(new THREE.BufferAttribute(idx, 1));
      g.setDrawRange(0, 0);
    } else {
      this.pos = new Float32Array(n * 12); this.nor = new Float32Array(n * 12); this.uv = new Float32Array(n * 8);
      g.setAttribute("position", new THREE.BufferAttribute(this.pos, 3));
      g.setAttribute("normal", new THREE.BufferAttribute(this.nor, 3));
      g.setAttribute("uv", new THREE.BufferAttribute(this.uv, 2));
      const idx: number[] = [];
      for (let i = 0; i < n - 1; i++) for (let k = 0; k < 4; k++) {
        const a = i * 4 + k, b = i * 4 + ((k + 1) % 4), c = (i + 1) * 4 + ((k + 1) % 4), d = (i + 1) * 4 + k;
        idx.push(a, b, c, a, c, d);
      }
      g.setIndex(idx);
    }
    this.mesh = new THREE.Mesh(g, mat);
    this.mesh.frustumCulled = false; this.mesh.castShadow = cast; this.mesh.receiveShadow = true;
  }
  private T = new THREE.Vector3(); private S = new THREE.Vector3(); private N = new THREE.Vector3();
  /** link mode: links every `pitch` along the polyline, centred, alternating ring plane (vertical / horizontal) */
  private setLinks(pts: THREE.Vector3[], lt: LinkT) {
    const { T, S, N } = this, nv = LNS * LNR;
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i].distanceTo(pts[i - 1]));
    const total = cum[cum.length - 1], count = Math.max(0, Math.min(this.maxLinks, Math.floor(total / lt.pitch)));
    const s0 = (total - (count - 1) * lt.pitch) / 2;
    let seg = 1;
    for (let l = 0; l < count; l++) {
      const s = s0 + l * lt.pitch;
      while (seg < pts.length - 1 && cum[seg] < s) seg++;
      const a = pts[seg - 1], b = pts[seg], u = (s - cum[seg - 1]) / Math.max(1e-6, cum[seg] - cum[seg - 1]);
      const px = a.x + (b.x - a.x) * u, py = a.y + (b.y - a.y) * u, pz = a.z + (b.z - a.z) * u;
      T.subVectors(b, a).normalize();
      S.set(-T.z, 0, T.x); // T x up
      if (S.lengthSq() < 1e-6) S.set(1, 0, 0);
      S.normalize(); N.crossVectors(S, T).normalize();
      const odd = l % 2 === 1;
      // ring plane: (T, N) for even links, (T, S) for odd links; z (thickness) across it
      const yx = odd ? S.x : N.x, yy = odd ? S.y : N.y, yz = odd ? S.z : N.z;
      const zx = odd ? -N.x : S.x, zy = odd ? -N.y : S.y, zz = odd ? -N.z : S.z;
      const base = l * nv * 3;
      for (let v = 0; v < nv * 3; v += 3) {
        const x = lt.p[v], y = lt.p[v + 1], z = lt.p[v + 2], o = base + v;
        this.pos[o] = px + T.x * x + yx * y + zx * z;
        this.pos[o + 1] = py + T.y * x + yy * y + zy * z;
        this.pos[o + 2] = pz + T.z * x + yz * y + zz * z;
        const nx = lt.n[v], ny = lt.n[v + 1], nz = lt.n[v + 2];
        this.nor[o] = T.x * nx + yx * ny + zx * nz;
        this.nor[o + 1] = T.y * nx + yy * ny + zy * nz;
        this.nor[o + 2] = T.z * nx + yz * ny + zz * nz;
      }
    }
    const g = this.mesh.geometry;
    g.setDrawRange(0, count * lt.idx.length);
    g.attributes.position.needsUpdate = true; g.attributes.normal.needsUpdate = true;
  }
  set(pts: THREE.Vector3[]) {
    if (this.lt) { this.setLinks(pts, this.lt); return; }
    const { T, S, N } = this;
    let len = 0;
    for (let i = 0; i < this.n; i++) {
      const p = pts[Math.min(i, pts.length - 1)];
      const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
      T.subVectors(b, a).normalize();
      S.crossVectors(T, V(0, 1, 0));
      if (S.lengthSq() < 1e-6) S.set(1, 0, 0);
      S.normalize(); N.crossVectors(S, T).normalize();
      if (i) len += p.distanceTo(pts[Math.min(i - 1, pts.length - 1)]);
      for (let k = 0; k < 4; k++) {
        const sx = k === 0 || k === 3 ? -1 : 1, sy = k < 2 ? -1 : 1, j = (i * 4 + k) * 3;
        this.pos[j] = p.x + S.x * sx * this.w / 2 + N.x * sy * this.h / 2;
        this.pos[j + 1] = p.y + S.y * sx * this.w / 2 + N.y * sy * this.h / 2;
        this.pos[j + 2] = p.z + S.z * sx * this.w / 2 + N.z * sy * this.h / 2;
        const nx = S.x * sx + N.x * sy, ny = S.y * sx + N.y * sy, nz = S.z * sx + N.z * sy, nl = Math.hypot(nx, ny, nz);
        this.nor[j] = nx / nl; this.nor[j + 1] = ny / nl; this.nor[j + 2] = nz / nl;
        this.uv[(i * 4 + k) * 2] = k / 4; this.uv[(i * 4 + k) * 2 + 1] = len / this.tile;
      }
    }
    const g = this.mesh.geometry;
    g.attributes.position.needsUpdate = true; g.attributes.normal.needsUpdate = true; g.attributes.uv.needsUpdate = true;
  }
}

// ---------------- set dressing around the lens ----------------
/** a sight line of the film: from the lens toward the shot's subject, `len` along d (d has unit forward component) */
export type Ray = { o: THREE.Vector3; d: THREE.Vector3; len: number; core: boolean };
let sight: Ray[] = [];
/** does any sight line pass through this box? (centre lines only for small props, so they can still frame a shot) */
const inTheWay = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, coreOnly = false) => {
  for (const { o, d, len, core } of sight) {
    if (coreOnly && !core) continue;
    let t0 = 0, t1 = len;
    for (const [oo, dd, a, b] of [[o.x, d.x, x0, x1], [o.y, d.y, y0, y1], [o.z, d.z, z0, z1]]) {
      if (Math.abs(dd) < 1e-9) { if (oo < a || oo > b) t0 = Infinity; continue; }
      const ta = (a - oo) / dd, tb = (b - oo) / dd;
      t0 = Math.max(t0, Math.min(ta, tb)); t1 = Math.min(t1, Math.max(ta, tb));
    }
    if (t0 <= t1) return true;
  }
  return false;
};

// ---------------- cartoon vegetation (MAT pass) ----------------
// Kenney's faceted low-poly trees and box hedges -> rounded storybook shapes: clustered smooth spheres for canopies
// (the two-tone sun term gives each lobe a lit cap and a cool belly), tapered trunks, rounded-box hedges. Smooth
// normals mean the world ink draws clean silhouettes and lobe-to-lobe folds instead of a crease on every facet.
type VegKind = "round" | "fat" | "tall" | "cone" | "bush" | "hedge";
const VEG: Record<string, VegKind> = {
  tree_oak: "round", tree_default: "round", tree_detailed: "round", tree_fat: "fat", "tree-high-round": "tall", tree: "tall",
  tree_cone: "cone", plant_bushLarge: "bush", plant_bushDetailed: "bush", plant_bush: "bush", hedge: "hedge",
};
const LEAF = ["#234f24", "#1e4722", "#29592a", "#214e25", "#1a3f20"]; // deep leafy green like reference guava canopy
/** canopy paint (equal px per metre on a unit sphere: 256 around x 128 pole to pole): light crown, darker belly,
 *  soft leaf-clump dabs (kept low contrast: the two-tone sun term does the main modelling) */
const leafTex = (i: number) => ctex("leafHD" + i, 256, 128, (g, r) => {
  const base = new THREE.Color(LEAF[i]), top = base.clone().offsetHSL(0.01, 0.02, 0.045), bot = base.clone().offsetHSL(-0.01, 0.0, -0.05);
  const gr = g.createLinearGradient(0, 0, 0, 128);
  gr.addColorStop(0, "#" + top.getHexString()); gr.addColorStop(0.42, "#" + base.getHexString()); gr.addColorStop(1, "#" + bot.getHexString());
  g.fillStyle = gr; g.fillRect(0, 0, 256, 128);
  for (let k = 0; k < 60; k++) {
    const x = r() * 256, y = 10 + r() * 108, rad = 4 + r() * 11, light = y < 64 ? r() < 0.7 : r() < 0.25;
    for (const ox of [-256, 0, 256]) {
      g.strokeStyle = light ? "rgba(190,230,150,0.14)" : "rgba(15,50,20,0.18)"; g.lineWidth = 3; g.lineCap = "round";
      g.beginPath(); g.arc(x + ox, y + rad * 0.6, rad, Math.PI * 1.15, Math.PI * 1.85); g.stroke();
    }
  }
  // big-leaf dabs: bold oval leaf strokes with a centre vein, so lobes read leafy up close
  for (let k = 0; k < 34; k++) {
    const x = r() * 256, y = 8 + r() * 112, len = 9 + r() * 15, a = r() * 6.28, light = y < 70;
    g.save(); g.translate(x, y); g.rotate(a);
    for (const ox of [-256, 0, 256]) {
      g.fillStyle = light ? "rgba(150,210,120,0.07)" : "rgba(10,40,16,0.10)";
      g.beginPath(); g.ellipse(ox, 0, len, len * 0.42, 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = "rgba(215,245,170,0.10)"; g.lineWidth = 1.6;
      g.beginPath(); g.moveTo(ox - len, 0); g.lineTo(ox + len, 0); g.stroke();
    }
    g.restore();
  }
});
const leafMat = (i: number) => lam("leafHD" + i, () => ({ map: leafTex(i) }));
const barkMat = () => lam("barkHD", () => ({ color: "#8f5d3b" }));
const vegGeo = new Map<string, THREE.BufferGeometry>();
const lobeGeo = (q: number) => {
  const k = "lobe" + q;
  let g = vegGeo.get(k);
  if (!g) { g = new THREE.SphereGeometry(1, [20, 14, 10][q], [14, 10, 7][q]); vegGeo.set(k, g); }
  return g;
};
const trunkGeo = () => {
  let g = vegGeo.get("trunk");
  if (!g) { g = new THREE.CylinderGeometry(0.6, 1, 1, 10, 1, true).translate(0, 0.5, 0); vegGeo.set("trunk", g); }
  return g;
};
/** rounded box (exact: inner box + radius), unit size along x, smooth normals; used for hedges */
const hedgeGeo = () => {
  let g = vegGeo.get("hedge");
  if (!g) {
    g = new THREE.BoxGeometry(1, 1, 1, 18, 10, 10);
    const p = g.attributes.position as THREE.BufferAttribute, n = g.attributes.normal as THREE.BufferAttribute;
    // per-axis rounding radii in unit space (~0.35 m at the ends, ~0.45 m on top / sides at 3.3 x 1.56 x 1.17 m);
    // flat bottom (it sits on the lawn)
    const R = [0.106, 0.29, 0.385], v = new THREE.Vector3(), e = new THREE.Vector3(), q = [0, 0, 0];
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i);
      for (let a = 0; a < 3; a++) {
        const c = v.getComponent(a), lim = a === 1 && c < 0 ? 0.5 : 0.5 - R[a];
        q[a] = THREE.MathUtils.clamp(c, -lim, lim); e.setComponent(a, (c - q[a]) / R[a]);
      }
      const L = e.length();
      if (L < 1e-6) continue;
      e.divideScalar(L);
      p.setXYZ(i, q[0] + e.x * R[0], q[1] + e.y * R[1], q[2] + e.z * R[2]);
      const nn = new THREE.Vector3(e.x / R[0], e.y / R[1], e.z / R[2]).normalize();
      n.setXYZ(i, nn.x, nn.y, nn.z);
    }
    g.translate(0, 0.5, 0);
    vegGeo.set("hedge", g);
  }
  return g;
};
const yawQ = (a: number) => new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), a);
/** half-width of a cartoon plant of kind k and height h (for the sight-line test) */
const vegRad = (k: VegKind, h: number) => (k === "hedge" ? 1.7 : k === "bush" ? 0.85 * h : k === "tall" ? 0.2 * h : k === "cone" ? 0.27 * h : k === "fat" ? 0.44 * h : 0.39 * h);
/** add one cartoon plant to a batch: base at (x, y, z), height h, q = lobe detail (0 near .. 2 far) */
const addVeg = (b: Batch, k: VegKind, x: number, y: number, z: number, h: number, seed: number, q = 0) => {
  const r = rng(Math.abs(Math.floor(seed)) % 200000 + 7), U = (a: number, c: number) => a + (c - a) * r();
  const leaf = leafMat(k === "cone" ? 4 : k === "hedge" ? 1 : Math.floor(r() * 4)), lobe = lobeGeo(q), yaw = r() * 6.28;
  const put = (px: number, py: number, pz: number, rad: number, sy = 0.9, sxz = 1) =>
    b.add(lobe, leaf, new THREE.Matrix4().compose(V(x + px, y + py, z + pz), yawQ(r() * 6.28), V(rad * sxz, rad * sy, rad)));
  const trunk = (th: number, tr: number) =>
    b.add(trunkGeo(), barkMat(), new THREE.Matrix4().compose(V(x, y - 0.15, z), yawQ(yaw), V(tr, th + 0.15, tr)));
  const ring = (n: number, dist: number, r0: number, r1: number, cy: number, dy: number) => {
    const a0 = r() * 6.28;
    for (let i = 0; i < n; i++) {
      const a = a0 + (i * 6.28) / n + U(-0.35, 0.35), dd = dist * U(0.85, 1.12);
      put(Math.cos(a) * dd, cy + U(-dy, dy), Math.sin(a) * dd, U(r0, r1), U(0.72, 0.85), U(1.0, 1.15));
    }
  };
  if (k === "round" || k === "fat") {
    const f = k === "fat";
    trunk((f ? 0.42 : 0.5) * h, 0.06 * h);
    const cy = (f ? 0.56 : 0.62) * h;
    // big-leaf foliage: flattened, off-round clumps (not neon balls) with a lighter top cap
    put(0, cy, 0, (f ? 0.3 : 0.27) * h, 0.78, 1.1);
    ring(f ? 9 : 8, (f ? 0.25 : 0.21) * h, (f ? 0.14 : 0.12) * h, (f ? 0.19 : 0.17) * h, cy - 0.05 * h, 0.07 * h);
    put(U(-0.06, 0.06) * h, cy + (f ? 0.15 : 0.16) * h, U(-0.06, 0.06) * h, (f ? 0.2 : 0.18) * h, 0.7, 0.95);
  } else if (k === "tall") {
    trunk(0.34 * h, 0.045 * h);
    put(0, 0.47 * h, 0, 0.17 * h, 1.3);
    put(U(-0.03, 0.03) * h, 0.65 * h, U(-0.03, 0.03) * h, 0.15 * h, 1.3);
    put(0, 0.82 * h, 0, 0.11 * h, 1.25);
    ring(3, 0.1 * h, 0.1 * h, 0.12 * h, 0.55 * h, 0.06 * h);
  } else if (k === "cone") {
    trunk(0.2 * h, 0.05 * h);
    put(0, 0.3 * h, 0, 0.26 * h, 0.62);
    put(0, 0.5 * h, 0, 0.2 * h, 0.66);
    put(0, 0.68 * h, 0, 0.14 * h, 0.75);
    put(0, 0.84 * h, 0, 0.08 * h, 1.0);
  } else if (k === "bush") {
    put(0, 0.46 * h, 0, 0.5 * h);
    ring(3, 0.42 * h, 0.32 * h, 0.38 * h, 0.32 * h, 0.04 * h);
  } else { // hedge segment, 3.3 m along local x
    b.add(hedgeGeo(), leaf, new THREE.Matrix4().compose(V(x, y - 0.06, z), new THREE.Quaternion(), V(3.3, h + 0.06, Math.max(0.9, h * 0.78))));
  }
};

// ---------------- painted cloth banner (MAT round 3) ----------------
// The Kenney banner is one flat face of the saturated colour atlas: in golden light it kept a uniform, hot red and
// read as pasted on. Ours is a hanging cloth with real folds (smooth normals, so the two-tone light rolls across
// them), a swallow-tail hem, a muted crimson (sat ~-25 %) with an ochre border and a diamond like the tower flags.
const BANNER_COL: Record<string, string> = { "banner-red": "#b8553a", "banner-green": "#4f8a5a" }; // warm red: no purple in shade
const FOLD = 0.27, CLOTH_W = 1.1, CLOTH_H = 2.6; // fold period across the cloth, cloth size (m)
const bannerTex = (col: string) => ctex("bannerHD" + col, 256, 700, (g) => {
  const W = 256, H = 700, base = new THREE.Color(col);
  const gr = g.createLinearGradient(0, 0, 0, H);
  gr.addColorStop(0, "#" + base.clone().offsetHSL(0, 0, 0.04).getHexString()); gr.addColorStop(1, "#" + base.clone().offsetHSL(0, 0, -0.06).getHexString());
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  for (let x = 0; x < W; x++) { // painted fold shading, in phase with the geometry folds
    const s = Math.sin((x / W) * (CLOTH_W / FOLD) * Math.PI * 2);
    g.fillStyle = s > 0 ? `rgba(255,235,215,${0.1 * s})` : `rgba(60,15,15,${-0.12 * s})`; g.fillRect(x, 0, 1, H);
  }
  g.fillStyle = "#" + base.clone().offsetHSL(0, -0.05, -0.12).getHexString(); g.fillRect(0, 0, W, 54); // top hem
  g.strokeStyle = "#d1aa5c"; g.lineWidth = 9; g.strokeRect(20, 66, W - 40, H - 86);                 // ochre border
  g.strokeStyle = "rgba(60,30,20,0.45)"; g.lineWidth = 2; g.strokeRect(14, 60, W - 28, H - 74); g.strokeRect(26, 72, W - 52, H - 98);
  g.fillStyle = "#d1aa5c"; g.fillRect(0, 46, W, 8);
  const cx = W / 2, cy = 250; // emblem: diamond (the tower flags' motif) on a light disc
  g.fillStyle = "#efe2c2"; g.beginPath(); g.arc(cx, cy, 62, 0, Math.PI * 2); g.fill();
  g.strokeStyle = "rgba(60,30,20,0.55)"; g.lineWidth = 3; g.stroke();
  g.fillStyle = "#d1aa5c"; g.beginPath(); g.moveTo(cx, cy - 46); g.lineTo(cx + 34, cy); g.lineTo(cx, cy + 46); g.lineTo(cx - 34, cy); g.closePath(); g.fill();
  g.strokeStyle = "rgba(60,30,20,0.6)"; g.lineWidth = 2.5; g.stroke();
});
const bannerGeo = () => {
  let geo = vegGeo.get("banner");
  if (!geo) {
    const w = CLOTH_W, hh = CLOTH_H, notch = 0.42;
    geo = new THREE.PlaneGeometry(w, hh, 16, 20).translate(0, -hh / 2, 0); // top edge at y = 0
    const p = geo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), t = -y / hh; // 0 top .. 1 bottom
      p.setY(i, y + notch * (1 - Math.abs(x) / (w / 2)) * t * t);                              // swallow-tail hem
      p.setZ(i, (0.025 + 0.055 * t) * Math.sin((x / FOLD) * Math.PI * 2 + 0.6) + 0.04 * t * t); // folds deepen downwards
    }
    geo.computeVertexNormals();
    vegGeo.set("banner", geo);
  }
  return geo;
};
/** gonfalon on a pole where the Kenney banner plate stood: its plate hung 0.4 x scale beside the placement point,
 *  facing local +-x, so the pole goes there (same framing) and the cloth faces that way */
const bannerProp = (b: Batch, name: string, x0: number, y: number, z0: number, h: number, yaw0: number) => {
  const off = 0.4 * (h / 0.84), x = x0 + Math.cos(yaw0) * off, z = z0 - Math.sin(yaw0) * off, yaw = yaw0 + Math.PI / 2;
  if (inTheWay(x - 0.7, x + 0.7, y, y + h, z - 0.7, z + 0.7, true)) return;
  const col = BANNER_COL[name] ?? "#b4524b";
  const M = (px: number, py: number, pz: number) => new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z).multiply(new THREE.Matrix4().makeTranslation(px, py, pz));
  const pole = lam("bannerPole", () => ({ color: "#6e4b33" })), gold = lam("bannerGold", () => ({ color: "#c9a24e" }));
  b.add(new THREE.CylinderGeometry(0.045, 0.06, h, 10).translate(0, h / 2, 0), pole, M(0, 0, 0));
  b.add(new THREE.SphereGeometry(0.1, 14, 10), gold, M(0, h + 0.06, 0));
  b.add(new THREE.CylinderGeometry(0.03, 0.03, CLOTH_W + 0.2, 8).rotateZ(Math.PI / 2), pole, M(0, h - 0.18, 0.06));
  for (const s of [-1, 1]) b.add(new THREE.SphereGeometry(0.045, 10, 8), gold, M(s * (CLOTH_W / 2 + 0.12), h - 0.18, 0.06));
  b.add(bannerGeo(), lam("bannerHD" + col, () => ({ map: bannerTex(col), side: THREE.DoubleSide })), M(0, h - 0.2, 0.1));
};

// ---------------- Kenney props ----------------
const boxes = new Map<THREE.Object3D, THREE.Box3>();
/** place a Kenney model with its base on y, scaled to height h (left out when it would stand in front of the lens).
 *  Trees, bushes and hedges are drawn as cartoon vegetation, banners as painted cloth instead (MAT pass). */
export const prop = (b: Batch, kit: Kit, name: string, x: number, y: number, z: number, h: number, yaw = 0) => {
  if (name.startsWith("banner")) { bannerProp(b, name, x, y, z, h, yaw); return; }
  const vk = VEG[name];
  if (vk) {
    const rad = vegRad(vk, h);
    if (inTheWay(x - rad, x + rad, y, y + h, z - rad, z + rad, true)) return;
    const d = Math.hypot(x, z);
    addVeg(b, vk, x, y, z, h, x * 92.7 + z * 31.3 + yaw * 1000, d > 200 ? 2 : Math.abs(z) > 45 && d > 60 ? 1 : 0);
    return;
  }
  const o = kit[name];
  if (!o) return;
  let box = boxes.get(o);
  if (!box) { box = new THREE.Box3().setFromObject(o); boxes.set(o, box); }
  const s = h / Math.max(0.01, box.max.y - box.min.y), r = Math.max(box.max.x - box.min.x, box.max.z - box.min.z) * s * 0.5;
  if (inTheWay(x - r, x + r, y, y + h, z - r, z + r, true)) return;
  b.addObject(o, new THREE.Matrix4().compose(V(x, y - box.min.y * s, z), new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), yaw), V(s, s, s)));
};

/** a Kenney model as its own object (two-tone materials), base at y = 0, scaled to height h (no sight-line test:
 *  used for the CAM agent's FOREGROUND framing objects, which are meant to stand in front of the lens) */
export const kitClone = (kit: Kit, name: string, h: number): THREE.Object3D | null => {
  const vk = VEG[name];
  if (vk) { // cartoon plant as its own object (MAT pass), base at y = 0
    const vb = new Batch(), grp = new THREE.Group();
    addVeg(vb, vk, 0, 0, 0, h, name.length * 977 + h * 131, 0);
    vb.build(grp, false);
    grp.traverse((x) => { const m = x as THREE.Mesh; if (m.isMesh) { m.castShadow = false; m.receiveShadow = true; m.matrixAutoUpdate = true; } });
    return grp;
  }
  const o = kit[name];
  if (!o) return null;
  let box = boxes.get(o);
  if (!box) { box = new THREE.Box3().setFromObject(o); boxes.set(o, box); }
  const c = o.clone(true), s = h / Math.max(0.01, box.max.y - box.min.y);
  c.traverse((x) => {
    const m = x as THREE.Mesh;
    if (m.isMesh) { m.material = toLambert(Array.isArray(m.material) ? m.material[0] : m.material); m.castShadow = false; m.receiveShadow = true; }
  });
  const g = new THREE.Group();
  c.position.y = -box.min.y * s; c.scale.setScalar(s);
  g.add(c);
  return g;
};

// ---------------- houses ----------------
type Style = { wall: string; shutter: string; roof: string; timber?: boolean; brick?: boolean };
// MAT pass: warm ochre / cream / sandstone / salmon walls + one blue-grey (the old pinks, whites and grey-blues read
// lavender: the two-tone shade multiplies by a blue-violet, so a near-neutral albedo turns lilac on every shaded face)
// round 3: saturation -35 % on every wall (neutral warm grey / beige; the salmon became a warm greige)
// round 4: the pale greiges still read lavender-grey in shade -> a muted brick / cream / ochre / terracotta spread
const STYLES: Style[] = [
  { wall: "#ecdab2", shutter: "#3f6fb5", roof: "#d27a62" },              // cream
  { wall: "#d8a95f", shutter: "#2f6a43", roof: "#b8644f" },              // ochre
  { wall: "#c47a5c", shutter: "#2f5f6a", roof: "#8f97a8" },              // muted brick-red plaster
  { wall: "#efdcb8", shutter: "#2f5f6a", roof: "#c9775a", timber: true }, // cream timber frame
  { wall: "#ddbd78", shutter: "#5a3b2a", roof: "#d27a62" },              // straw ochre
  { wall: "#cc9a6c", shutter: "#3f6fb5", roof: "#8e7aa0" },              // terracotta sand
  { wall: "#e2c49a", shutter: "#8c3b4a", roof: "#c9775a" },              // warm sandstone
  { wall: "#e3d2b8", shutter: "#2f6a43", roof: "#8f97a8", brick: true },
];
const roofMat = (col: string) => lam("roof" + col, () => ({ map: roofHD(col, col === "#8f97a8"), side: THREE.DoubleSide }));

/** gabled house: front facade (local +z) at width w, depth d, wall height h, ridge along local x (left out if it blocks a shot) */
export const house = (b: Batch, x: number, z: number, yaw: number, w: number, d: number, h: number, si: number, y = D0) => {
  const across = Math.abs(Math.sin(yaw)) > 0.5, hx = (across ? d : w) / 2 + 0.6, hz = (across ? w : d) / 2 + 0.6;
  if (inTheWay(x - hx, x + hx, y, y + h + d * 0.42 + 1.2, z - hz, z + hz)) return;
  const st = STYLES[si % STYLES.length];
  const m = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z);
  const front = lam(`hf${si}_${w}_${h}`, () => ({ map: facadeHD(`hf${si}_${w}_${h}`, w, h, { ...st, door: true }) }));
  const side = lam(`hs${si}_${h}`, () => ({ map: facadeHD(`hs${si}_${h}`, 8, h, st) }));
  const wall = lam("wall" + st.wall, () => ({ color: st.brick ? "#c8643f" : st.wall }));
  const hw = w / 2, hd = d / 2, rh = d * 0.42, o = 0.35;
  b.add(quad(V(-hw, 0, hd), V(hw, 0, hd), V(hw, h, hd), V(-hw, h, hd)), front, m);
  b.add(quad(V(hw, 0, -hd), V(-hw, 0, -hd), V(-hw, h, -hd), V(hw, h, -hd)), side, m);
  b.add(quad(V(-hw, 0, -hd), V(-hw, 0, hd), V(-hw, h, hd), V(-hw, h, -hd)), side, m);
  b.add(quad(V(hw, 0, hd), V(hw, 0, -hd), V(hw, h, -hd), V(hw, h, hd)), side, m);
  b.add(tri(V(-hw, h, -hd), V(-hw, h, hd), V(-hw, h + rh, 0)), wall, m);
  b.add(tri(V(hw, h, hd), V(hw, h, -hd), V(hw, h + rh, 0)), wall, m);
  const ru = (w + 2 * o) / 4, rv = Math.hypot(hd + o, rh) / 4, rm = roofMat(st.roof);
  b.add(quad(V(-hw - o, h - 0.25, hd + o), V(hw + o, h - 0.25, hd + o), V(hw + o, h + rh, 0), V(-hw - o, h + rh, 0), ru, rv), rm, m);
  b.add(quad(V(hw + o, h - 0.25, -hd - o), V(-hw - o, h - 0.25, -hd - o), V(-hw - o, h + rh, 0), V(hw + o, h + rh, 0), ru, rv), rm, m);
  const cx = hw * 0.45 * (si % 2 ? 1 : -1);
  b.add(boxGeo(V(cx - 0.4, h + rh * 0.3, -hd * 0.35 - 0.4), V(cx + 0.4, h + rh + 1.1, -hd * 0.35 + 0.4), 2), lam("chim", () => ({ map: rep(brick(), 1, 1) })), m);
  houseDetail(b, m, w, d, h, rh, cx);
};

// round 4: real 3D relief on every house (was a flat window-textured box): stone plinth, cornice under the eaves,
// window sills + lintel hoods matching facadeHD's window layout, front door step + door hood, chimney cap and pot
const UB = new THREE.BoxGeometry(1, 1, 1);
const trimM = () => lam("trimStone", () => ({ color: "#efe3c8" }));
const capM = () => lam("chimCap", () => ({ color: "#9a8778" }));
const plinthM = () => lam("plinthHD", () => ({ map: stoneHD("copeHD") }));
const ub = (b: Batch, mat: THREE.Material, m: THREE.Matrix4, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) =>
  b.add(UB, mat, m.clone().multiply(new THREE.Matrix4().compose(V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), new THREE.Quaternion(), V(x1 - x0, y1 - y0, z1 - z0))));
const houseDetail = (b: Batch, m: THREE.Matrix4, w: number, d: number, h: number, rh: number, chx: number) => {
  const hw = w / 2, hd = d / 2, tm = trimM(), floors = Math.max(1, Math.floor(h / 2.8));
  b.add(boxGeo(V(-hw - 0.07, -0.05, -hd - 0.07), V(hw + 0.07, 0.45, hd + 0.07), 2), plinthM(), m);          // plinth
  ub(b, tm, m, -hw - 0.12, hw + 0.12, h - 0.52, h - 0.25, hd, hd + 0.17);                                   // cornice front
  ub(b, tm, m, -hw - 0.12, hw + 0.12, h - 0.52, h - 0.25, -hd - 0.17, -hd);                                 // cornice back
  for (const s of [-1, 1]) ub(b, tm, m, s < 0 ? -hw - 0.17 : hw, s < 0 ? -hw : hw + 0.17, h - 0.52, h - 0.25, -hd - 0.12, hd + 0.12);
  // windows: facadeHD puts nWin = floor(width / 2.2) per floor at (i + 0.5) / nWin, sill line fl * 2.8 + 0.9 m
  const wins = (len: number, door: boolean, at: (u: number) => [number, number], out: [number, number]) => {
    const n = Math.max(1, Math.floor(len / 2.2));
    for (let fl = 0; fl < floors; fl++) for (let i = 0; i < n; i++) {
      const [px, pz] = at((i + 0.5) / n), yb = fl * 2.8 + 0.9;
      if (door && fl === 0 && i === Math.floor(n / 2)) {
        const along = (k: number) => [px + out[1] * k, pz - out[0] * k] as const; // along the wall (perpendicular to out)
        const [ax, az] = along(-0.82), [bx, bz] = along(0.82), [cx2, cz2] = along(-0.78), [dx2, dz2] = along(0.78);
        ub(b, plinthM(), m, Math.min(ax, bx, ax + out[0] * 0.5), Math.max(ax, bx, ax + out[0] * 0.5), 0, 0.2, Math.min(az, bz, az + out[1] * 0.5), Math.max(az, bz, az + out[1] * 0.5)); // step
        ub(b, tm, m, Math.min(cx2, dx2, cx2 + out[0] * 0.34), Math.max(cx2, dx2, cx2 + out[0] * 0.34), 2.3, 2.44, Math.min(cz2, dz2, cz2 + out[1] * 0.34), Math.max(cz2, dz2, cz2 + out[1] * 0.34)); // hood
        continue;
      }
      for (const [y0, y1, dep, half] of [[yb - 0.2, yb - 0.08, 0.14, 0.6], [yb + 1.33, yb + 1.43, 0.08, 0.55]] as const) {
        const ax = px - out[1] * half, az = pz + out[0] * half, bx = px + out[1] * half, bz = pz - out[0] * half;
        ub(b, tm, m, Math.min(ax, bx, ax + out[0] * dep), Math.max(ax, bx, ax + out[0] * dep), y0, y1, Math.min(az, bz, az + out[1] * dep), Math.max(az, bz, az + out[1] * dep));
      }
    }
  };
  wins(w, true, (u) => [-hw + u * w, hd], [0, 1]);            // front (+z), u from -x to +x
  wins(8, false, (u) => [hw - u * w, -hd], [0, -1]);          // back: side texture (8 m layout) stretched over w
  wins(8, false, (u) => [-hw, -hd + u * d], [-1, 0]);         // left side (-x): side texture is always the 8 m layout
  wins(8, false, (u) => [hw, hd - u * d], [1, 0]);            // right side (+x)
  // chimney cap + pot
  const cz = -hd * 0.35, top = h + rh + 1.1;
  ub(b, capM(), m, chx - 0.52, chx + 0.52, top, top + 0.16, cz - 0.52, cz + 0.52);
  b.add(new THREE.CylinderGeometry(0.13, 0.16, 0.42, 10).translate(0, 0.21, 0), lam("chimPot", () => ({ color: "#b8684a" })), m.clone().multiply(new THREE.Matrix4().makeTranslation(chx, top + 0.16, cz)));
};

// ---------------- painted extras ----------------
const chapelTex = () => ctex("chapel", 512, 512, (g) => {
  g.fillStyle = "#e9e0cc"; g.fillRect(0, 0, 512, 512);
  g.fillStyle = "rgba(0,0,0,.06)"; for (let y = 0; y < 512; y += 32) g.fillRect(0, y, 512, 2);
  for (const cx of [128, 384]) {
    g.fillStyle = "#33406b"; g.strokeStyle = "rgba(40,30,40,.85)"; g.lineWidth = 6;
    g.beginPath(); g.moveTo(cx - 40, 430); g.lineTo(cx - 40, 190); g.arc(cx, 190, 40, Math.PI, 0); g.lineTo(cx + 40, 430); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "rgba(160,200,255,.35)"; g.fillRect(cx - 30, 200, 16, 220);
    g.strokeStyle = "#d9c9a0"; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, 160); g.lineTo(cx, 430); g.moveTo(cx - 40, 300); g.lineTo(cx + 40, 300); g.stroke();
  }
});
const clockTex = () => ctex("clock", 256, 256, (g) => {
  g.fillStyle = "#f7f1e1"; g.strokeStyle = "#221f2e"; g.lineWidth = 12;
  g.beginPath(); g.arc(128, 128, 112, 0, 7); g.fill(); g.stroke();
  g.lineCap = "round";
  for (let i = 0; i < 12; i++) { const a = (i * Math.PI) / 6; g.lineWidth = 8; g.beginPath(); g.moveTo(128 + 80 * Math.cos(a), 128 + 80 * Math.sin(a)); g.lineTo(128 + 96 * Math.cos(a), 128 + 96 * Math.sin(a)); g.stroke(); }
  g.lineWidth = 12; g.beginPath(); g.moveTo(128, 128); g.lineTo(128, 62); g.stroke();
  g.lineWidth = 9; g.beginPath(); g.moveTo(128, 128); g.lineTo(178, 150); g.stroke();
});
/** round 4: St George's cross (England, 1831): white field, red cross (the old red + yellow diamond read as Vietnam's flag) */
export const flagTex = () => ctex("flagStGeorge", 256, 160, (g) => {
  g.fillStyle = "#f4f0e6"; g.fillRect(0, 0, 256, 160);
  g.fillStyle = "#c8323a"; g.fillRect(0, 62, 256, 36); g.fillRect(110, 0, 36, 160);
  g.fillStyle = "rgba(120,100,90,0.10)"; g.fillRect(0, 150, 256, 10); // soft hem shade
});

// ---------------- village yard (benih padi) ----------------
// Indonesian village yard: house with tile roof, bale, bamboo fences, palms, round trees,
// dirt path, seedling beds, hero bucket. Replaces the 1831 English town (buildTown).

const dirtTex = () => ctex("dirtHD", 1024, 1024, (g, r) => {
  const S = 1024;
  g.fillStyle = "#c9a06b"; g.fillRect(0, 0, S, S);
  for (let i = 0; i < 22; i++) {
    const x = r() * S, y = r() * S, rad = 60 + r() * 180;
    g.fillStyle = r() > 0.5 ? "rgba(160,120,70,0.25)" : "rgba(220,180,120,0.22)";
    g.beginPath(); g.arc(x, y, rad, 0, Math.PI * 2); g.fill();
  }
  for (let i = 0; i < 650; i++) {
    const x = r() * S, y = r() * S;
    g.fillStyle = r() > 0.5 ? "rgba(120,85,45,0.35)" : "rgba(230,200,150,0.3)";
    g.beginPath(); g.arc(x, y, 1 + r() * 2.5, 0, Math.PI * 2); g.fill();
  }
  for (let i = 0; i < 60; i++) { // small pebbles
    const x = r() * S, y = r() * S;
    g.fillStyle = "rgba(150,130,110,0.5)";
    g.beginPath(); g.arc(x, y, 2 + r() * 3, 0, Math.PI * 2); g.fill();
  }
});

/** bamboo fence along a straight run: posts every 0.8 m + 3 rails */
const bambooFence = (b: Batch, x0: number, z0: number, x1: number, z1: number, h = 1.25) => {
  const dx = x1 - x0, dz = z1 - z0, len = Math.hypot(dx, dz), n = Math.max(2, Math.round(len / 0.8));
  const ux = dx / len, uz = dz / len, yaw = Math.atan2(dx, dz);
  const bamboo = lam("bamboo", () => ({ color: "#c8a86a" }));
  const bambooDark = lam("bambooDark", () => ({ color: "#a8894f" }));
  const m = new THREE.Matrix4().makeRotationY(yaw);
  for (let i = 0; i <= n; i++) {
    const x = x0 + ux * (len * i / n), z = z0 + uz * (len * i / n);
    b.add(new THREE.CylinderGeometry(0.045, 0.05, h, 8), bamboo, new THREE.Matrix4().makeTranslation(x, h / 2, z));
  }
  for (const ry of [0.35, 0.7, 1.05]) {
    b.add(boxGeo(V(-0.035, 0, -len / 2), V(0.035, 0.07, len / 2)), bambooDark,
      new THREE.Matrix4().makeTranslation((x0 + x1) / 2, ry, (z0 + z1) / 2).multiply(m));
  }
};

/** palm tree: straight ringed trunk + NEAT feather fronds (regular pinnate leaflets, no randomness),
 *  coconuts under the crown. User 11 Des: "apakah ada daun kelapa yang acak acakan begitu" — real
 *  coconut fronds are orderly feathers, so every leaflet pair is symmetric, evenly spaced along the
 *  rib, at a consistent forward angle, tapering to the tip. */
const palm = (b: Batch, x: number, z: number, h = 7, seed = 1) => {
  const trunk = lam("palmTrunk", () => ({ color: "#8a6a4a" }));
  const ringM = lam("palmRing", () => ({ color: "#6e5238" }));
  const ribMat = lam("palmRib", () => ({ color: "#4f9c34" }));
  const leafA = lam("palmLeafA", () => ({ color: "#3f8f33", side: THREE.DoubleSide }));
  const leafB = lam("palmLeafB", () => ({ color: "#4fa03c", side: THREE.DoubleSide }));
  const leafC = lam("palmLeafC", () => ({ color: "#357c2c", side: THREE.DoubleSide }));
  const cocoMat = lam("palmCoco", () => ({ color: "#7a5a34" }));
  b.add(new THREE.CylinderGeometry(0.16, 0.28, h, 10), trunk, new THREE.Matrix4().makeTranslation(x, h / 2, z));
  for (let i = 1; i < 7; i++) {
    const y = (h * i) / 7;
    b.add(new THREE.TorusGeometry(0.19 + 0.05 * (1 - i / 7), 0.03, 6, 12).rotateX(Math.PI / 2), ringM, new THREE.Matrix4().makeTranslation(x, y, z));
  }
  // crown bulb hides the frond bases
  b.add(new THREE.SphereGeometry(0.24, 10, 8), ribMat, new THREE.Matrix4().makeTranslation(x, h + 0.05, z));
  const rib = new THREE.CylinderGeometry(0.03, 0.016, 1, 5, 1, false); // scaled per segment
  // unit leaflet along +X: narrow tapered blade (width 1 in Z), tip bent gently down
  const leaflet = mergeGeometries([
    tri(V(0, 0, -0.5), V(0, 0, 0.5), V(0.55, -0.04, 0.2)),
    tri(V(0, 0, -0.5), V(0.55, -0.04, 0.2), V(0.55, -0.04, -0.2)),
    tri(V(0.55, -0.04, -0.2), V(0.55, -0.04, 0.2), V(1, -0.2, 0)),
  ], false);
  // three regular tiers: upper upright, middle arching, lower drooping; even azimuth spacing
  const tiers = [
    { n: 6, lift: 0.6, droop: 0.16, L: 2.4, off: 0.0, mat: leafB },
    { n: 7, lift: 0.36, droop: 0.42, L: 2.9, off: 0.45, mat: leafA },
    { n: 6, lift: 0.13, droop: 0.74, L: 2.65, off: 0.22, mat: leafC },
  ];
  const crownTurn = seed * 0.7; // palms differ by rotation only; inside, everything is regular
  for (const tier of tiers) {
    for (let i = 0; i < tier.n; i++) {
      const a = crownTurn + tier.off + (i / tier.n) * Math.PI * 2;
      const R = V(Math.cos(a), 0, Math.sin(a)); // outward
      const S = V(-Math.sin(a), 0, Math.cos(a)); // frond side vector (constant per frond)
      const L = tier.L;
      // quadratic bezier rib curve in (radial, height): arch up, then droop, tip below crown
      const c1: [number, number] = [0.42 * L, tier.lift * L];
      const c2: [number, number] = [0.94 * L, -tier.droop * L];
      const pt = (t: number) => {
        const u = 1 - t;
        const rad = 2 * u * t * c1[0] + t * t * c2[0];
        const yy = 2 * u * t * c1[1] + t * t * c2[1];
        return V(x + R.x * rad, h + 0.08 + yy, z + R.z * rad);
      };
      const tan = (t: number) => {
        const dr = 2 * (1 - 2 * t) * c1[0] + 2 * t * c2[0];
        const dy = 2 * (1 - 2 * t) * c1[1] + 2 * t * c2[1];
        return V(R.x * dr, dy, R.z * dr).normalize();
      };
      // rib segments along the curve
      const SEG = 10;
      for (let s = 0; s < SEG; s++) {
        const p0 = pt(s / SEG), p1 = pt((s + 1) / SEG);
        const d = p1.clone().sub(p0), len = d.length();
        const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.normalize());
        const taper = 1 - 0.55 * (s / SEG);
        b.add(rib, ribMat, new THREE.Matrix4().compose(p0.clone().add(p1).multiplyScalar(0.5), q, V(taper, len, taper)));
      }
      // leaflet PAIRS: evenly spaced, symmetric, consistent forward angle + V-fold, tapering length
      const PAIRS = 24;
      for (let k = 0; k < PAIRS; k++) {
        const t = 0.1 + (k / (PAIRS - 1)) * 0.89; // 0.10 .. 0.99 along the rib
        const P = pt(t), T = tan(t);
        const N = new THREE.Vector3().crossVectors(S, T).normalize(); // frond-plane up
        const profile = Math.pow(Math.sin(Math.PI * (0.08 + 0.84 * t)), 0.8); // longest mid-frond
        const len = 0.8 * profile;
        const wid = 0.11 * (0.55 + 0.45 * profile);
        const fwd = (58 - 26 * t) * Math.PI / 180; // leaflets angle toward the tip, more so near it
        for (const side of [1, -1]) {
          const D = T.clone().multiplyScalar(Math.cos(fwd))
            .addScaledVector(S, side * Math.sin(fwd))
            .addScaledVector(N, Math.sin(0.49)) // ~28 deg V-fold upward, same for every leaflet
            .normalize();
          const Y = N.clone().addScaledVector(D, -N.dot(D)).normalize();
          const Z = new THREE.Vector3().crossVectors(D, Y);
          const m = new THREE.Matrix4().makeBasis(D.multiplyScalar(len), Y, Z.multiplyScalar(wid));
          m.setPosition(P);
          b.add(leaflet, tier.mat, m);
        }
      }
    }
  }
  // regular ring of coconuts hanging just under the crown
  for (let i = 0; i < 6; i++) {
    const a = crownTurn + (i / 6) * Math.PI * 2;
    b.add(new THREE.SphereGeometry(0.14, 8, 6), cocoMat,
      new THREE.Matrix4().makeTranslation(x + Math.cos(a) * 0.26, h - 0.24, z + Math.sin(a) * 0.26));
  }
};

/** wooden bale (gazebo): 4 posts, plank floor, cream pyramid roof */
const bale = (b: Batch, x: number, z: number, yaw = 0) => {
  const m = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, 0, z);
  const wood = lam("baleWood", () => ({ map: beamHD() }));
  const floorM = lam("baleFloor", () => ({ map: planksHD() }));
  const roofM = lam("baleRoof", () => ({ color: "#f0e2c4", side: THREE.DoubleSide }));
  b.add(boxGeo(V(-1.6, 0.15, -1.6), V(1.6, 0.3, 1.6)), floorM, m);
  for (const [px, pz] of [[-1.4, -1.4], [1.4, -1.4], [-1.4, 1.4], [1.4, 1.4]] as const)
    b.add(boxGeo(V(px - 0.09, 0.3, pz - 0.09), V(px + 0.09, 2.4, pz + 0.09)), wood, m);
  const c = [[-1.9, -1.9], [1.9, -1.9], [1.9, 1.9], [-1.9, 1.9]];
  for (let i = 0; i < 4; i++) {
    const [ax, az] = c[i], [bx, bz] = c[(i + 1) % 4];
    b.add(tri(V(bx, 2.4, bz), V(ax, 2.4, az), V(0, 3.6, 0)), roofM, m);
  }
  b.add(boxGeo(V(-1.9, 2.35, -0.12), V(1.9, 2.5, 0.12)), wood, m);
};

/** seedling bed: raised soil rectangle + rice seedling tufts (crossed blade triangles, never cones).
 *  lush = dense even grid, tall fresh green; patchy = sparse gaps, shorter, part yellowing (Jono's bed). */
const seedBed = (b: Batch, x: number, z: number, lush: boolean, seed = 1) => {
  const soil = lam("bedSoil", () => ({ color: "#7a5233" }));
  const soilDark = lam("bedSoilDark", () => ({ color: "#64401f" }));
  const sprout = lam("sprout", () => ({ color: "#55b047", side: THREE.DoubleSide }));
  const sproutLight = lam("sproutLight", () => ({ color: "#8fd46e", side: THREE.DoubleSide }));
  const sproutPale = riceSway(lam("sproutPale", () => ({ color: "#93a83f", side: THREE.DoubleSide })));
  b.add(boxGeo(V(x - 1.8, 0, z - 1.1), V(x + 1.8, 0.28, z + 1.1)), soil);
  for (let i = 0; i < 4; i++) b.add(boxGeo(V(x - 1.8, 0.28, z - 0.88 + i * 0.55), V(x + 1.8, 0.34, z - 0.72 + i * 0.55)), soilDark);
  const r = rng(seed * 331 + 7);
  // two-segment curved blade, pointed tip, fanned per blade (unit height)
  const bladeA = tri(V(-0.1, 0, 0), V(0.1, 0, 0), V(0.05, 0.55, 0.16));
  const bladeB = tri(V(0.1, 0, 0), V(0, 1, 0), V(0.05, 0.55, 0.16));
  const bladeC = tri(V(-0.1, 0, 0), V(0.05, 0.55, 0.16), V(0, 1, 0));
  for (let gx = 0; gx < 12; gx++) for (let gz = 0; gz < 6; gz++) {
    if (!lush && r() < 0.45) continue; // patchy: bare gaps
    const px = x - 1.55 + gx * 0.28 + (r() - 0.5) * 0.1, pz = z - 0.85 + gz * 0.34 + (r() - 0.5) * 0.1;
    const h = lush ? 0.26 + r() * 0.1 : 0.18 + r() * 0.1;
    const nb = lush ? 5 + Math.floor(r() * 5) : 4 + Math.floor(r() * 4);
    for (let k = 0; k < nb; k++) {
      const yaw = (k / nb) * Math.PI * 2 + r() * 0.6;
      const lean = 0.25 + r() * 0.5; // fan outward per blade
      const mat = !lush && r() < 0.4 ? sproutPale : r() < 0.5 ? sprout : sproutLight;
      const m = new THREE.Matrix4().compose(V(px, 0.32, pz),
        new THREE.Quaternion().setFromEuler(new THREE.Euler(lean, yaw, 0, "YXZ")), V(0.9 + r() * 0.2, h, 1));
      b.add(bladeA, mat, m); b.add(bladeB, mat, m); b.add(bladeC, mat, m);
    }
  }
};

/** hero bucket: open blue bucket, water surface, floating egg, floating + sunk golden seeds.
 *  Returns a group (world.ts toggles it per shot; hidden for the diagram shot). */
export const bucketProp = (): THREE.Group => {
  const g = new THREE.Group();
  const blue = lam("bucketBlue", () => ({ color: "#3f6fb5" }));
  const rimM = lam("bucketRim", () => ({ color: "#dfe8f2" }));
  const waterM = lam("bucketWater", () => ({ color: "#5f9db8" }));
  (waterM as THREE.MeshLambertMaterial).transparent = true;
  (waterM as THREE.MeshLambertMaterial).opacity = 0.45; // sunk seeds stay visible through it
  const eggM = lam("eggWhite", () => ({ color: "#f7f2e6" }));
  const seedM = lam("seedGold", () => ({ color: "#d9a441" }));
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.28, 0.45, 24, 1, true), blue);
  body.position.y = 0.225; body.castShadow = true; body.receiveShadow = true;
  const bottom = new THREE.Mesh(new THREE.CircleGeometry(0.28, 24).rotateX(-Math.PI / 2), blue);
  bottom.position.y = 0.01;
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.03, 8, 24).rotateX(Math.PI / 2), rimM);
  rim.position.y = 0.45; rim.castShadow = true;
  const water = new THREE.Mesh(new THREE.CircleGeometry(0.32, 24).rotateX(-Math.PI / 2), waterM);
  water.position.y = 0.4; water.receiveShadow = true;
  g.add(body, bottom, rim, water);
  const egg = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), eggM);
  egg.name = "egg";
  egg.scale.set(1, 1.25, 1); egg.position.set(0.08, 0.44, 0.05); egg.castShadow = true;
  g.add(egg);
  const seedGeo = new THREE.SphereGeometry(0.035, 8, 6);
  const floatSeeds = new THREE.Group(); floatSeeds.name = "floatSeeds";
  for (let i = 0; i < 7; i++) { // floating seeds on the surface
    const a = (i / 7) * Math.PI * 2 + 0.4;
    const s = new THREE.Mesh(seedGeo, seedM);
    s.scale.set(1, 1.6, 1);
    s.position.set(Math.cos(a) * 0.18, 0.42, Math.sin(a) * 0.18);
    floatSeeds.add(s);
  }
  g.add(floatSeeds);
  const sunkSeeds = new THREE.Group(); sunkSeeds.name = "sunkSeeds";
  for (let i = 0; i < 9; i++) { // sunk seeds on the bottom
    const a = (i / 9) * Math.PI * 2 + 0.2, rr = 0.08 + (i % 3) * 0.07;
    const s = new THREE.Mesh(seedGeo, seedM);
    s.scale.set(1, 1.6, 1);
    s.position.set(Math.cos(a) * rr, 0.05, Math.sin(a) * rr);
    sunkSeeds.add(s);
  }
  g.add(sunkSeeds);
  return g;
};

/** Indonesian village facade: cream plaster, brown wood windows (no shutters), rectangular plank door,
 *  vent blocks under the eaves. Canvas bottom = ground, same layout maths as facadeHD. */
const villageFacade = (key: string, wm: number, hm: number, wall: string, door: boolean) => {
  const PX = 72, W = Math.round(wm * PX), H = Math.round(hm * PX), m = (v: number) => v * PX;
  return ctex("vilFac" + key, W, H, (g, r) => {
    g.fillStyle = wall; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 26; i++) { // plaster blotches
      const x = r() * W, y = r() * H, rad = m(0.4 + r() * 1.1);
      g.fillStyle = r() > 0.5 ? "rgba(255,255,255,0.07)" : "rgba(140,105,65,0.06)";
      g.beginPath(); g.arc(x, y, rad, 0, Math.PI * 2); g.fill();
    }
    g.fillStyle = "rgba(90,70,50,0.30)"; g.fillRect(0, H - m(0.45), W, m(0.45)); // plinth band
    g.fillStyle = "rgba(90,70,50,0.4)"; g.fillRect(0, H - m(0.45), W, 2);
    // vent blocks under the eaves
    g.fillStyle = "rgba(80,60,40,0.55)";
    for (let x = m(0.35); x < W - m(0.3); x += m(0.55)) g.fillRect(x, m(0.18), m(0.28), m(0.16));
    const nWin = Math.max(1, Math.floor(wm / 2.2));
    const wood = "#6e4a2f", woodDark = "#54371f";
    for (let i = 0; i < nWin; i++) {
      const cx = ((i + 0.5) * W) / nWin;
      if (door && i === Math.floor(nWin / 2)) { // rectangular plank door
        const dw = m(1.05), dh = m(2.15), x0 = cx - dw / 2, y0 = H - dh;
        g.fillStyle = woodDark; g.fillRect(x0 - m(0.09), y0 - m(0.09), dw + m(0.18), dh + m(0.09));
        g.fillStyle = "#7d5533"; g.fillRect(x0, y0, dw, dh);
        for (let x = x0 + m(0.15); x < x0 + dw; x += m(0.15)) {
          g.fillStyle = "rgba(40,20,10,0.45)"; g.fillRect(x - 1, y0, 2, dh);
          g.fillStyle = "rgba(255,225,190,0.13)"; g.fillRect(x + 1, y0, 2, dh);
        }
        g.fillStyle = "rgba(40,20,10,0.35)"; g.fillRect(x0, y0 + m(0.35), dw, m(0.09)); g.fillRect(x0, H - m(0.45), dw, m(0.09));
        g.fillStyle = "#d9b04a"; g.beginPath(); g.arc(cx + dw / 3, H - dh / 2, m(0.04), 0, Math.PI * 2); g.fill();
        continue;
      }
      const ww = m(0.95), wh = m(1.3), x0 = cx - ww / 2, y0 = H - m(0.95) - wh, fr = m(0.08);
      g.fillStyle = wood; g.fillRect(x0 - fr, y0 - fr, ww + 2 * fr, wh + 2 * fr);
      const gl = g.createLinearGradient(0, y0, 0, y0 + wh);
      gl.addColorStop(0, "#a9c6d6"); gl.addColorStop(1, "#6d8aa0");
      g.fillStyle = gl; g.fillRect(x0, y0, ww, wh);
      g.fillStyle = "rgba(255,255,255,0.35)"; // diagonal shine
      g.beginPath(); g.moveTo(x0 + ww * 0.15, y0 + wh); g.lineTo(x0 + ww * 0.55, y0); g.lineTo(x0 + ww * 0.8, y0); g.lineTo(x0 + ww * 0.4, y0 + wh); g.closePath(); g.fill();
      g.fillStyle = woodDark; // cross muntins
      g.fillRect(cx - m(0.03), y0, m(0.06), wh); g.fillRect(x0, y0 + wh / 2 - m(0.03), ww, m(0.06));
      g.strokeStyle = "rgba(40,25,15,0.6)"; g.lineWidth = 2; g.strokeRect(x0 - fr, y0 - fr, ww + 2 * fr, wh + 2 * fr);
    }
  });
};

/** village house: cream/ochre walls, terracotta tile roof with wide eaves, no chimney, stone plinth + door step */
const villageHouse = (b: Batch, x: number, z: number, yaw: number, w: number, d: number, h: number, wall: string, roof: string) => {
  const m = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, 0, z);
  const front = lam("vilF" + wall + w, () => ({ map: villageFacade("F" + wall + w, w, h, wall, true) }));
  const side = lam("vilS" + wall + d, () => ({ map: villageFacade("S" + wall + d, d, h, wall, false) }));
  const wallM = lam("vilWall" + wall, () => ({ color: wall }));
  const hw = w / 2, hd = d / 2, rh = d * 0.4, o = 0.55;
  b.add(quad(V(-hw, 0, hd), V(hw, 0, hd), V(hw, h, hd), V(-hw, h, hd)), front, m);
  b.add(quad(V(hw, 0, -hd), V(-hw, 0, -hd), V(-hw, h, -hd), V(hw, h, -hd)), side, m);
  b.add(quad(V(-hw, 0, -hd), V(-hw, 0, hd), V(-hw, h, hd), V(-hw, h, -hd)), side, m);
  b.add(quad(V(hw, 0, hd), V(hw, 0, -hd), V(hw, h, -hd), V(hw, h, hd)), side, m);
  b.add(tri(V(-hw, h, -hd), V(-hw, h, hd), V(-hw, h + rh, 0)), wallM, m);
  b.add(tri(V(hw, h, hd), V(hw, h, -hd), V(hw, h + rh, 0)), wallM, m);
  const ru = (w + 2 * o) / 4, rv = Math.hypot(hd + o, rh) / 4, rm = roofMat(roof);
  b.add(quad(V(-hw - o, h - 0.18, hd + o), V(hw + o, h - 0.18, hd + o), V(hw + o, h + rh, 0), V(-hw - o, h + rh, 0), ru, rv), rm, m);
  b.add(quad(V(hw + o, h - 0.18, -hd - o), V(-hw - o, h - 0.18, -hd - o), V(-hw - o, h + rh, 0), V(hw + o, h + rh, 0), ru, rv), rm, m);
  b.add(boxGeo(V(-hw - 0.07, -0.05, -hd - 0.07), V(hw + 0.07, 0.45, hd + 0.07), 2), plinthM(), m); // plinth
  b.add(boxGeo(V(-0.85, 0, hd), V(0.85, 0.18, hd + 0.55), 2), plinthM(), m); // door step
  // ridge cap
  b.add(boxGeo(V(-hw - o, h + rh - 0.04, -0.14), V(hw + o, h + rh + 0.1, 0.14)), lam("ridge" + roof, () => ({ color: roof })), m);
};

/** small flower patch: short stems + flat petal-disc blossoms with a tiny leaf (not lollipop balls) */
const flowerPatch = (b: Batch, x: number, z: number, n: number, seed: number) => {
  const r = rng(seed * 613 + 3);
  const stem = lam("flowerStem", () => ({ color: "#3f7a30" }));
  const leafM = lam("flowerLeaf", () => ({ color: "#5c9a3c", side: THREE.DoubleSide }));
  const heads = ["#e8546a", "#f4d24a", "#f3a9bb", "#f7f3e8"].map((c) => lam("flower" + c, () => ({ color: c, side: THREE.DoubleSide })));
  const cores = ["#f4d24a", "#e8a13c", "#c96f2a", "#e8c24a"];
  const coreMats = cores.map((c) => lam("flowerCore" + c, () => ({ color: c })));
  const stemGeo = new THREE.CylinderGeometry(0.012, 0.016, 0.2, 5).translate(0, 0.1, 0);
  // petal disc: flat 6-petal rosette (unit radius, faces +y before tilt)
  const petal = () => {
    const pts: number[] = [], idx: number[] = [];
    for (let p = 0; p < 6; p++) {
      const a0 = (p / 6) * Math.PI * 2 + 0.15, a1 = ((p + 1) / 6) * Math.PI * 2 - 0.15, am = (a0 + a1) / 2, rr = 0.95;
      pts.push(0, 0, 0, Math.cos(a0) * 0.4, 0.03, Math.sin(a0) * 0.4, Math.cos(am) * rr, 0.05, Math.sin(am) * rr, Math.cos(a1) * 0.4, 0.03, Math.sin(a1) * 0.4);
      const o = p * 4;
      idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
    g.setIndex(idx); g.computeVertexNormals();
    return g;
  };
  const headGeo = petal(), coreGeo = new THREE.CircleGeometry(0.28, 10).rotateX(-Math.PI / 2);
  const leafGeo = tri(V(0, 0, 0), V(0.1, 0.05, 0), V(0.04, 0.16, 0));
  for (let i = 0; i < n; i++) {
    const px = x + (r() - 0.5) * 0.7, pz = z + (r() - 0.5) * 0.5, s = 0.8 + r() * 0.5;
    const yaw = r() * 6.28, tilt = 0.35 + r() * 0.55;
    b.add(stemGeo, stem, new THREE.Matrix4().compose(V(px, 0, pz), yawQ(yaw), V(1, s, 1)));
    b.add(leafGeo, leafM, new THREE.Matrix4().compose(V(px + 0.03, 0.1 * s, pz), yawQ(yaw + 2.2), V(s, s, s)));
    const hi = Math.floor(r() * heads.length) % heads.length;
    const hm = new THREE.Matrix4().compose(V(px, 0.2 * s + 0.02, pz),
      new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, yaw, 0, "YXZ")), V(0.075 * s, 1, 0.075 * s));
    b.add(headGeo, heads[hi], hm);
    b.add(coreGeo, coreMats[hi], new THREE.Matrix4().compose(V(px, 0.2 * s + 0.035, pz),
      new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt, yaw, 0, "YXZ")), V(0.075 * s, 1, 0.075 * s)));
  }
};

/** rice tufts in a flooded plot, imitating desa-tetap padi (assets/tanaman_padi.blend:
 *  Batang/Daun/Gabah planted in straight parallel rows): each clump = many long thin
 *  arching leaf ribbons fanning from the base in two tiers (inner upright, outer
 *  drooping), yellow-green mix, plus drooping golden panicles at the sides.
 *  lush = even rows; patchy = bare gaps + yellowing (Karso, eaten by snails). */
const ricePlot = (b: Batch, plot: { x0: number; x1: number; z0: number; z1: number },
  o: { h: number; lush: boolean; panicle?: boolean; seed: number }) => {
  const leafA = riceSway(lam("riceLeafA", () => ({ color: "#5fae3e", side: THREE.DoubleSide })));
  const leafB = riceSway(lam("riceLeafB", () => ({ color: "#86c84e", side: THREE.DoubleSide })));
  const leafC = riceSway(lam("riceLeafC", () => ({ color: "#b5c94e", side: THREE.DoubleSide }))); // yellow-green like desa-tetap
  const pale = riceSway(lam("sproutPale", () => ({ color: "#a8a844", side: THREE.DoubleSide })));
  const grain = riceSway(lam("grainGold", () => ({ color: "#eab54c" })));
  const grainPale = riceSway(lam("grainPale", () => ({ color: "#f6dc8a" })));
  // one arching leaf ribbon, unit height: 3 tapered segments curving forward (+z) and drooping at the tip
  const seg = (w0: number, w1: number, y0: number, y1: number, z0: number, z1: number) => [
    tri(V(-w0, y0, z0), V(w0, y0, z0), V(w1, y1, z1)),
    tri(V(-w0, y0, z0), V(w1, y1, z1), V(-w1, y1, z1)),
  ];
  const leafGeo = [
    ...seg(0.03, 0.026, 0, 0.42, 0, 0.05),
    ...seg(0.026, 0.018, 0.42, 0.78, 0.05, 0.2),
    ...seg(0.018, 0.001, 0.78, 1.0, 0.2, 0.46),
  ];
  const grainGeo = new THREE.SphereGeometry(0.024, 6, 5);
  const r = rng(o.seed * 977 + 13);
  // straight parallel rows like desa-tetap (no jitter), water visible between rows
  for (let gx = plot.x0 + 0.5; gx < plot.x1 - 0.25; gx += 0.8)
    for (let gz = plot.z0 + 0.55; gz < plot.z1 - 0.25; gz += 0.85) {
      if (!o.lush && r() < 0.48) continue; // eaten gaps
      const px = gx, pz = gz;
      const h = o.h * (0.9 + r() * 0.2) * (!o.lush && r() < 0.4 ? 0.62 : 1);
      const nb = o.lush ? 15 : 10;
      for (let k = 0; k < nb; k++) {
        const inner = k < nb * 0.45;
        const yaw = (k / nb) * Math.PI * 2 + r() * 0.5;
        const lean = inner ? 0.08 + r() * 0.18 : 0.38 + r() * 0.3; // outer tier arches out + droops
        const mat = !o.lush && r() < 0.45 ? pale : r() < 0.42 ? leafA : r() < 0.62 ? leafB : leafC;
        const m = new THREE.Matrix4().compose(V(px, 0.04, pz),
          new THREE.Quaternion().setFromEuler(new THREE.Euler(lean, yaw, 0, "YXZ")),
          V(1, h * (inner ? 1.05 : 0.92), 1));
        for (const gpart of leafGeo) b.add(gpart, mat, m);
      }
      if (o.panicle) { // drooping panicles hanging sideways, grains clustered along the arc
        for (let k = 0; k < 4; k++) {
          const a = (k / 4) * Math.PI * 2 + r() * 0.8;
          const dx = Math.cos(a), dz = Math.sin(a);
          for (let gi = 0; gi < 9; gi++) {
            const u = gi / 8;
            const spread = (r() - 0.5) * 0.07;
            b.add(grainGeo, gi % 2 ? grain : grainPale, new THREE.Matrix4().compose(
              V(px + dx * (0.1 + u * 0.3) - dz * spread, 0.04 + h * (0.96 - u * u * 0.34), pz + dz * (0.1 + u * 0.3) + dx * spread),
              new THREE.Quaternion().setFromEuler(new THREE.Euler(0.6, a, 0)), V(0.75, 1.8, 0.75)));
          }
        }
      }
    }
};

/** grass blade tufts along a bund run (individual blades, not cones) */
const bundGrass = (b: Batch, x0: number, z0: number, x1: number, z1: number, seed: number) => {
  const g1 = lam("bundGrassA", () => ({ color: "#5da244", side: THREE.DoubleSide }));
  const g2 = lam("bundGrassB", () => ({ color: "#79bd55", side: THREE.DoubleSide }));
  const blade = tri(V(-0.028, 0, 0), V(0.028, 0, 0), V(0.012, 1, 0.08));
  const r = rng(seed * 331 + 5);
  const len = Math.hypot(x1 - x0, z1 - z0), n = Math.floor(len / 0.16);
  for (let i = 0; i < n; i++) {
    const u = i / n, px = x0 + (x1 - x0) * u + (r() - 0.5) * 0.3, pz = z0 + (z1 - z0) * u + (r() - 0.5) * 0.3;
    for (let k = 0; k < 3; k++) {
      const m = new THREE.Matrix4().compose(V(px, BUND_Y - 0.02, pz),
        new THREE.Quaternion().setFromEuler(new THREE.Euler(0.2 + r() * 0.5, r() * 6.28, 0, "YXZ")),
        V(0.8, 0.09 + r() * 0.07, 1));
      b.add(blade, r() < 0.5 ? g1 : g2, m);
    }
  }
};

/** one duck, forward +Z, origin at the waterline. Head group named "head" for pecking.
 *  Readable at a glance: plump body, wing, upturned tail, neck + head, flat orange
 *  beak, orange legs with webbed feet. */
export const duckProp = (variant: number): THREE.Group => {
  const g = new THREE.Group();
  const bodyCols = ["#f4efe2", "#a9764f", "#e8ddc8", "#8a5f3d"];
  const wingCols = ["#ddd2ba", "#7d5535", "#c9b48e", "#6e4a2c"];
  const bodyM = lam("duckBody" + variant, () => ({ color: bodyCols[variant % 4] }));
  const wingM = lam("duckWing" + variant, () => ({ color: wingCols[variant % 4] }));
  const beakM = lam("duckBeak", () => ({ color: "#f08a1e" }));
  const legM = lam("duckLeg", () => ({ color: "#e87c1e" }));
  const eyeM = lam("duckEye", () => ({ color: "#1c1410" }));
  const add = (geo: THREE.BufferGeometry, mat: THREE.Material, x: number, y: number, z: number,
    sx = 1, sy = 1, sz = 1, rx = 0, ry = 0, rz = 0, parent: THREE.Object3D = g) => {
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(x, y, z); mesh.scale.set(sx, sy, sz); mesh.rotation.set(rx, ry, rz);
    mesh.castShadow = true; parent.add(mesh); return mesh;
  };
  // body: plump ellipsoid, breast up front, tail cone kicked up at the back
  add(new THREE.SphereGeometry(0.3, 18, 14), bodyM, 0, 0.17, 0, 0.92, 0.82, 1.45);
  add(new THREE.SphereGeometry(0.21, 14, 10), bodyM, 0, 0.22, 0.3, 0.95, 0.95, 1);
  add(new THREE.ConeGeometry(0.13, 0.34, 10), wingM, 0, 0.34, -0.46, 1, 1, 0.55, -0.9);
  // wings: flattened ellipsoids hugging the sides
  add(new THREE.SphereGeometry(0.24, 14, 10), wingM, -0.24, 0.24, -0.05, 0.32, 0.62, 1.35, 0, 0, 0.15);
  add(new THREE.SphereGeometry(0.24, 14, 10), wingM, 0.24, 0.24, -0.05, 0.32, 0.62, 1.35, 0, 0, -0.15);
  // head group pivots at the neck base so pecking dips the whole head + beak
  const head = new THREE.Group(); head.name = "head"; head.position.set(0, 0.34, 0.38); g.add(head);
  add(new THREE.CylinderGeometry(0.085, 0.11, 0.3, 10), bodyM, 0, 0.1, 0.02, 1, 1, 1, 0.35, 0, 0, head);
  add(new THREE.SphereGeometry(0.145, 16, 12), bodyM, 0, 0.3, 0.1, 0.92, 0.95, 1.05, 0, 0, 0, head);
  // duck bill: long, flat, wide spatula with a rounded tip, jutting forward from
  // the face (upper + slightly darker lower bill so the mouth line reads).
  // NOTE: the old cylinder scaled sy=0.42 on its length axis -> short thick stub.
  const billLowM = lam("duckBillLow", () => ({ color: "#d96f14" }));
  add(new THREE.SphereGeometry(0.1, 18, 12), beakM, 0, 0.285, 0.33, 0.88, 0.34, 1.45, 0.1, 0, 0, head);
  add(new THREE.SphereGeometry(0.1, 16, 10), billLowM, 0, 0.245, 0.325, 0.78, 0.22, 1.28, 0.1, 0, 0, head);
  // nostrils on top of the upper bill, near the base
  add(new THREE.SphereGeometry(0.012, 8, 6), eyeM, -0.032, 0.314, 0.3, 1, 0.4, 1.6, 0.1, 0, 0, head);
  add(new THREE.SphereGeometry(0.012, 8, 6), eyeM, 0.032, 0.314, 0.3, 1, 0.4, 1.6, 0.1, 0, 0, head);
  add(new THREE.SphereGeometry(0.026, 8, 6), eyeM, -0.105, 0.36, 0.16, 1, 1, 1, 0, 0, 0, head);
  add(new THREE.SphereGeometry(0.026, 8, 6), eyeM, 0.105, 0.36, 0.16, 1, 1, 1, 0, 0, 0, head);
  // orange legs + webbed feet (visible on the bund / in shallow water)
  for (const sx of [-0.11, 0.11]) {
    add(new THREE.CylinderGeometry(0.022, 0.022, 0.2, 6), legM, sx, -0.05, 0.02);
    const foot = tri(V(-0.07, 0, -0.03), V(0.07, 0, -0.03), V(0, 0, 0.17));
    const fm = new THREE.Mesh(foot, legM);
    fm.position.set(sx, -0.15, 0.02); fm.castShadow = true; g.add(fm);
    const foot2 = tri(V(-0.07, 0, -0.03), V(0, 0, 0.17), V(0.07, 0, -0.03));
    const fm2 = new THREE.Mesh(foot2, legM);
    fm2.position.set(sx, -0.148, 0.02); g.add(fm2);
  }
  return g;
};

/** golden apple snail: spiral shell (stacked rings) + slug body + eye stalks */
export const snailProp = (s = 1): THREE.Group => {
  const g = new THREE.Group();
  const shellM = lam("snailShell", () => ({ color: "#b07a35" }));
  const shellDark = lam("snailShellDark", () => ({ color: "#7d5322" }));
  const bodyM = lam("snailBody", () => ({ color: "#8a7a5c" }));
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 8), bodyM);
  body.scale.set(0.85, 0.45, 1.6); body.position.set(0, 0.03, 0.05); body.castShadow = true; g.add(body);
  const shell = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 12), shellM);
  shell.scale.set(1, 0.95, 0.82); shell.position.set(0, 0.11, -0.04); shell.castShadow = true; g.add(shell);
  // spiral rings on the shell side facing camera-right
  for (let i = 0; i < 3; i++) {
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.075 - i * 0.024, 0.013, 6, 18), shellDark);
    ring.position.set(0.085, 0.11, -0.04); ring.rotation.y = Math.PI / 2; g.add(ring);
    const ring2 = ring.clone(); ring2.position.x = -0.085; g.add(ring2);
  }
  for (const sx of [-0.035, 0.035]) {
    const stalk = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.01, 0.09, 5), bodyM);
    stalk.position.set(sx, 0.09, 0.17); stalk.rotation.x = -0.4; g.add(stalk);
    const eye = new THREE.Mesh(new THREE.SphereGeometry(0.016, 6, 5), shellDark);
    eye.position.set(sx, 0.135, 0.19); g.add(eye);
  }
  g.scale.setScalar(s);
  return g;
};

/** pink snail-egg cluster on a rice stem */
export const snailEggs = (): THREE.Group => {
  const g = new THREE.Group();
  const eggM = lam("snailEggs", () => ({ color: "#f26d9d" }));
  const r = rng(4242);
  for (let i = 0; i < 16; i++) {
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.022, 7, 6), eggM);
    e.position.set((r() - 0.5) * 0.07, i * 0.016, (r() - 0.5) * 0.07);
    g.add(e);
  }
  return g;
};

export type SawahParts = {
  ducks: THREE.Group[]; heroDuck: THREE.Group;
  snailsNear: THREE.Group; snailsRight: THREE.Group; eggs: THREE.Group;
  riceYoung: THREE.Group; riceMature: THREE.Group; riceFlower: THREE.Group;
};

/** the two paddy plots + bunds + coop + backdrop village + ducks/snails.
 *  Rice growth stages and snail groups are toggled per shot in world.ts. */
export const buildSawah = (root: THREE.Object3D, kit: Kit, rays: Ray[] = []): SawahParts => {
  const b = new Batch();
  sight = rays;
  void kit;
  const mud = lam("paddyMud", () => ({ color: "#6e4f30" }));
  const bundSoil = lam("bundSoil", () => ({ color: "#7a5a38" }));
  const bundTop = lam("bundTop", () => ({ color: "#69a84b" }));
  // mud + water per plot
  for (const plot of [PLOT_L, PLOT_R]) {
    b.add(boxGeo(V(plot.x0, -0.06, plot.z0), V(plot.x1, 0.02, plot.z1)), mud);
  }
  const waterM = waterRipple(lam("paddyWater", () => ({ color: "#7fc2d8" })));
  (waterM as THREE.MeshLambertMaterial).transparent = true;
  (waterM as THREE.MeshLambertMaterial).opacity = 0.82;
  for (const plot of [PLOT_L, PLOT_R]) {
    // segmented so the ripple vertex waves have geometry to bend
    const w = new THREE.Mesh(new THREE.PlaneGeometry(plot.x1 - plot.x0, plot.z1 - plot.z0, 72, 110).rotateX(-Math.PI / 2), waterM);
    w.position.set((plot.x0 + plot.x1) / 2, 0.07, (plot.z0 + plot.z1) / 2);
    w.receiveShadow = true;
    root.add(w);
  }
  // bunds: centre, front, back, sides (soil sides + grass top)
  const bund = (x0: number, z0: number, x1: number, z1: number) => {
    b.add(boxGeo(V(x0, -0.05, z0), V(x1, BUND_Y - 0.05, z1)), bundSoil);
    b.add(boxGeo(V(x0 - 0.03, BUND_Y - 0.05, z0 - 0.03), V(x1 + 0.03, BUND_Y, z1 + 0.03)), bundTop);
  };
  bund(-0.45, -9.3, 0.45, 6.4);          // centre
  bund(-8.4, 5.5, 8.4, 6.4);             // front
  bund(-8.4, -9.3, 8.4, -8.5);           // back
  bund(-8.4, -9.3, -7.6, 6.4);           // left
  bund(7.6, -9.3, 8.4, 6.4);             // right
  bundGrass(b, 0, -8.5, 0, 6.2, 1);
  bundGrass(b, -8.2, 5.95, 8.2, 5.95, 2);
  bundGrass(b, -8.0, -8.9, 8.0, -8.9, 3);
  // backdrop: house, saung (bale), palms (neat fronds, proven builder), round trees, fence
  villageHouse(b, 4.6, -15, -0.12, 8, 6, 3.6, "#f2e3c2", "#c96f4a");
  villageHouse(b, -9.5, -13.5, 0.3, 7, 6, 3.4, "#e8cf9e", "#b8644f");
  bale(b, -6.3, -11.2, 0.15);
  palm(b, -6.2, -9.8, 7.5, 1);
  palm(b, 6.8, -10.4, 8.5, 2);
  palm(b, -9.8, -4.5, 7, 3);
  palm(b, 10.2, -5.5, 7.8, 4);
  addVeg(b, "round", 1.8, 0, -11.8, 5.5, 21);
  addVeg(b, "fat", -3.4, 0, -12.6, 6, 22);
  addVeg(b, "tall", 9.6, 0, -12, 6.5, 23);
  addVeg(b, "round", -12, 0, -8, 7.5, 24);
  addVeg(b, "fat", 12.5, 0, -9, 8, 25);
  addVeg(b, "bush", -8.9, 0, 2.5, 1.0, 31);
  addVeg(b, "bush", 8.9, 0, 1.5, 1.05, 32);
  bambooFence(b, -13, -11.6, 13, -11.6);
  flowerPatch(b, -5.2, 6.15, 6, 80);
  flowerPatch(b, 5.6, 6.15, 6, 81);
  flowerPatch(b, -1.4, 6.2, 5, 82);
  // duck coop on the front bund: bamboo slats, thatch pyramid roof, ramp into the water
  {
    const [cx, cy, cz] = COOP_AT;
    const bamboo = lam("bamboo", () => ({ color: "#c8a86a" }));
    const bambooDark = lam("bambooDark", () => ({ color: "#a8894f" }));
    const thatch = lam("thatch", () => ({ color: "#b98f4e", side: THREE.DoubleSide }));
    const W2 = 0.85, D2 = 0.55, H = 0.85;
    for (let i = 0; i <= 10; i++) { // back + side slats (front stays open as the gate)
      const x = cx - W2 + (i / 10) * W2 * 2;
      b.add(boxGeo(V(x - 0.03, cy, cz + D2 - 0.03), V(x + 0.03, cy + H, cz + D2 + 0.03)), bamboo);
    }
    for (const sx of [-W2, W2]) for (let i = 0; i <= 6; i++) {
      const z = cz - D2 + (i / 6) * D2 * 2;
      b.add(boxGeo(V(cx + sx - 0.03, cy, z - 0.03), V(cx + sx + 0.03, cy + H, z + 0.03)), bamboo);
    }
    for (const ry of [0.18, 0.5, 0.82]) {
      b.add(boxGeo(V(cx - W2, cy + ry, cz + D2 - 0.04), V(cx + W2, cy + ry + 0.06, cz + D2 + 0.04)), bambooDark);
      b.add(boxGeo(V(cx - W2 - 0.04, cy + ry, cz - D2), V(cx - W2 + 0.04, cy + ry + 0.06, cz + D2)), bambooDark);
      b.add(boxGeo(V(cx + W2 - 0.04, cy + ry, cz - D2), V(cx + W2 + 0.04, cy + ry + 0.06, cz + D2)), bambooDark);
    }
    const c = [[-1.05, -0.75], [1.05, -0.75], [1.05, 0.75], [-1.05, 0.75]];
    for (let i = 0; i < 4; i++) {
      const [ax, az] = c[i], [bx, bz] = c[(i + 1) % 4];
      b.add(tri(V(cx + bx, cy + H + 0.05, cz + bz), V(cx + ax, cy + H + 0.05, cz + az), V(cx, cy + H + 0.62, cz)), thatch);
    }
    // ramp plank from the gate down into the water
    const ramp = boxGeo(V(-0.34, -0.03, -0.85), V(0.34, 0.03, 0.85));
    b.add(ramp, lam("baleFloor", () => ({ map: planksHD() })),
      new THREE.Matrix4().compose(V(cx, cy - 0.12, cz - D2 - 0.72),
        new THREE.Quaternion().setFromEuler(new THREE.Euler(0.3, 0, 0)), V(1, 1, 1)));
    // egg basket beside the coop
    b.add(new THREE.CylinderGeometry(0.22, 0.16, 0.2, 12, 1, true), bambooDark,
      new THREE.Matrix4().makeTranslation(cx + 1.3, cy + 0.1, cz + 0.1));
    const eggM = lam("eggWhite", () => ({ color: "#f7f2e6" }));
    const er = rng(777);
    for (let i = 0; i < 8; i++) {
      b.add(new THREE.SphereGeometry(0.058, 10, 8), eggM, new THREE.Matrix4().compose(
        V(cx + 1.3 + (er() - 0.5) * 0.22, cy + 0.21, cz + 0.1 + (er() - 0.5) * 0.3),
        new THREE.Quaternion(), V(1, 1.25, 1)));
    }
  }
  b.build(root);
  sight = [];

  // rice growth stages (toggled per shot)
  const mkRice = (build: (bb: Batch) => void) => {
    const g = new THREE.Group(); const bb = new Batch(); build(bb); bb.build(g); root.add(g); return g;
  };
  const riceYoung = mkRice((bb) => {
    ricePlot(bb, PLOT_L, { h: 0.42, lush: true, seed: 11 });
    ricePlot(bb, PLOT_R, { h: 0.42, lush: true, seed: 12 });
  });
  const riceMature = mkRice((bb) => {
    ricePlot(bb, PLOT_L, { h: 0.85, lush: true, seed: 21 });
    ricePlot(bb, PLOT_R, { h: 0.8, lush: false, seed: 22 });
  });
  const riceFlower = mkRice((bb) => {
    ricePlot(bb, PLOT_L, { h: 0.9, lush: true, panicle: true, seed: 31 });
    ricePlot(bb, PLOT_R, { h: 0.9, lush: true, panicle: true, seed: 32 });
  });

  // ducks: 1 hero + 15 flock (story says 20; 16 read clearly without crowding)
  const ducks: THREE.Group[] = [];
  const heroDuck = duckProp(0);
  root.add(heroDuck); ducks.push(heroDuck);
  for (let i = 0; i < 15; i++) {
    const d = duckProp(i + 1);
    root.add(d); ducks.push(d);
  }
  // snails: a few near the hero duck (close-up), many in Karso's plot; pink eggs on stems
  const snailsNear = new THREE.Group(); root.add(snailsNear);
  const heroSnail = snailProp(1.5); heroSnail.position.set(-1.72, 0.05, 2.62); heroSnail.rotation.y = -0.7;
  snailsNear.add(heroSnail);
  const s2 = snailProp(1.1); s2.position.set(-3.3, 0.05, 2.2); s2.rotation.y = 0.9; snailsNear.add(s2);
  const s3 = snailProp(0.9); s3.position.set(-2.0, 0.05, 1.9); s3.rotation.y = 2.2; snailsNear.add(s3);
  const snailsRight = new THREE.Group(); root.add(snailsRight);
  const sr = rng(2024);
  for (let i = 0; i < 22; i++) {
    const sn = snailProp(0.8 + sr() * 0.6);
    sn.position.set(1.1 + sr() * 6.0, 0.05, -7.5 + sr() * 12);
    sn.rotation.y = sr() * 6.28;
    snailsRight.add(sn);
  }
  const eggs = new THREE.Group(); root.add(eggs);
  for (const [ex, ez] of [[-3.15, 3.3], [-2.2, 2.35], [2.6, 3.4], [4.4, 1.2], [5.8, 4.0], [3.4, -1.5]] as const) {
    const e = snailEggs(); e.position.set(ex, 0.16, ez); eggs.add(e);
  }
  return { ducks, heroDuck, snailsNear, snailsRight, eggs, riceYoung, riceMature, riceFlower };
};
