// Our cast as lit flat sprites in the 3D world. Each frame every character asks for a drawing (a key + a draw call);
// the pool keeps one canvas per distinct drawing, so soldiers marching in step share canvases (7 head shapes x 4
// outfits). Characters are yaw-only billboards shaded by cardShade() (scene tint, bright floor, side gradient toward
// the sun, painted crescent in the drawing); standing ones get a soft multiply contact blob. Effects are unlit cards.
// Cards, effects and blobs live on the NOINK layer so the world ink pass never outlines their quads.
import * as THREE from "three";
import {
  Pen, bodyFront, bodySide, townsfolk, RIAN, ELDER, WOMAN, fxBurst, fxSplash, fxStars, fxCreak, fxRing, fxShadow, fxContact,
  Outfit, Expr, FrontOpts, SideOpts,
} from "./toon";
import {
  FPS, D0, SHOTS, V3, smooth, clamp01, BridgeState, WELL, HUT, RIAN_HUT, CLOCK_POST, HEAD_SPOT, BUCKET,
} from "./story";
import { LIGHTS } from "./lights";
import { NOINK } from "./ink";
import { cardShade, blobMaterial, CARD_K } from "./cardshade";

// ---------------- canvas pool ----------------
type Entry = { cv: HTMLCanvasElement; tex: THREE.CanvasTexture; w: number; h: number };
export type Req = { key: string; w: number; h: number; k: number; draw: (p: Pen) => void; tex?: THREE.CanvasTexture };
const makeEntry = (w: number, h: number): Entry => {
  const cv = document.createElement("canvas");
  cv.width = w; cv.height = h;
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  return { cv, tex, w, h };
};
export class Pool {
  private live = new Map<string, Entry>();
  private free: Entry[] = [];
  private reqs: Req[] = [];
  req(key: string, w: number, h: number, k: number, draw: (p: Pen) => void) {
    const r: Req = { key: `${w}x${h}|${key}`, w, h, k, draw };
    this.reqs.push(r);
    return r;
  }
  flush() {
    const want = new Map<string, Req[]>();
    for (const r of this.reqs) { const l = want.get(r.key); if (l) l.push(r); else want.set(r.key, [r]); }
    for (const [key, e] of this.live) if (!want.has(key)) { this.live.delete(key); this.free.push(e); }
    for (const [key, rs] of want) {
      let e = this.live.get(key);
      if (!e) {
        const r = rs[0], i = this.free.findIndex((x) => x.w === r.w && x.h === r.h);
        e = i >= 0 ? this.free.splice(i, 1)[0] : makeEntry(r.w, r.h);
        const g = e.cv.getContext("2d")!;
        g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, e.w, e.h); g.setTransform(r.k, 0, 0, r.k, 0, 0);
        r.draw(new Pen(g));
        e.tex.needsUpdate = true;
        this.live.set(key, e);
      }
      for (const r of rs) r.tex = e.tex;
    }
    this.reqs = [];
  }
}

// ---------------- sprite meshes ----------------
const blank = (() => { const c = document.createElement("canvas"); c.width = c.height = 2; return new THREE.CanvasTexture(c); })();
export const SU = 0.00216; // metres per design unit: 1000 units = 2.16 m
export const SU_SWING = 2.3 / 1830; // swing canvas: rope of 1830 units = 2.3 m
const BODY = (() => { const g = new THREE.PlaneGeometry(600 * SU, 1000 * SU); g.translate(0, (975 - 500) * SU, 0); return g; })();
const CARD = new THREE.PlaneGeometry(1, 1);
/** world roots that hold actors (to find the scene's sun when world.ts does not pass it) */
const ROOTS = new Set<THREE.Object3D>();

/** lit flat character: cardShade() material, receives shadows (dims to the bright floor only), casts its silhouette
 *  when world.ts says so (golden). Drawn after the contact blobs (renderOrder 1). */
export class Actor {
  mesh: THREE.Mesh; mat: THREE.MeshLambertMaterial; dmat: THREE.MeshDepthMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D, geo: THREE.BufferGeometry = BODY) {
    this.mat = cardShade(new THREE.MeshLambertMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide }));
    this.mat.alphaToCoverage = false; // A2C + MSAA left 1 px sky-depth seams on blurred far cards (POST)
    this.dmat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(geo, this.mat);
    this.mesh.customDepthMaterial = this.dmat;
    // rim width is in output pixels: tell the card shader the render height (1920 = 1080 x 1920 frame)
    this.mesh.onBeforeRender = (r) => { const rt = r.getRenderTarget(); CARD_K.uPx.value = (rt ? rt.height : r.domElement.height) / 1920; };
    this.mesh.castShadow = false; this.mesh.receiveShadow = true; this.mesh.visible = false;
    this.mesh.rotation.order = "YXZ"; this.mesh.renderOrder = 1; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
    ROOTS.add(parent);
  }
  bind() { const t = this.r?.tex; if (t) { this.mat.map = t; this.dmat.map = t; } }
}
/** unlit effect card: hard cut-out (ink drawings), soft see-through (dust, mist) or a multiply ground blob */
export class Fx {
  mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; soft: THREE.MeshBasicMaterial; blob: THREE.MeshBasicMaterial; r: Req | null = null;
  constructor(parent: THREE.Object3D) {
    this.mat = new THREE.MeshBasicMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide });
    this.mat.alphaToCoverage = false; // A2C + MSAA left 1 px sky-depth seams on blurred far cards (POST)
    this.soft = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, side: THREE.DoubleSide });
    this.blob = blobMaterial(blank);
    this.mesh = new THREE.Mesh(CARD, this.mat);
    this.mesh.visible = false; this.mesh.layers.set(NOINK);
    parent.add(this.mesh);
  }
  use(soft: boolean) { this.mesh.material = soft ? this.soft : this.mat; }
  bind() {
    const t = this.r?.tex;
    if (!t) return;
    if (this.r!.key.includes("|blob|")) {
      // no mipmaps: at grazing views the mip chain averages the blob with its white surround and it fades out
      if (t.generateMipmaps) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.needsUpdate = true; }
      this.blob.map = t; this.mesh.material = this.blob; this.mesh.renderOrder = 0.5;
    }
    else { this.mat.map = t; this.soft.map = t; this.mesh.renderOrder = 0; }
  }
}

// ---------------- placements ----------------
export type Place = {
  key: string; draw: (p: Pen) => void; x: number; y: number; z: number;
  scale?: number; mirror?: boolean; yaw?: number; geo?: "body" | "swing"; roll?: number; size?: [number, number, number];
};
export type FxPlace = { key: string; cw: number; ch: number; draw: (p: Pen) => void; x: number; y: number; z: number; w: number; h: number; flat?: boolean; rot?: number; soft?: boolean };
/** sun = world direction TOWARD the sun (optional: when absent the scene's shadow-casting light is used) */
export type CamInfo = { pos: THREE.Vector3; right: THREE.Vector3; sun?: THREE.Vector3 };

const hh = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
const q = (v: number, n = 120) => Math.round(v * n) / n;
const FOLK = [0, 1, 2, 3, 4, 5].map((v) => townsfolk(v));
const vOf = (i: number) => (i * 7 + (i >> 2)) % 4;
/** head-shape seed: 7 shapes, so marching soldiers in step still share canvases */
const seedOf = (i: number) => ((i * 5 + 3) % 7) + 1;
/** drawing resolution by distance: [canvas w, h, scale from the 600 x 1000 design]; sized for the 1440 x 2560 final */
const tier = (d: number): [number, number, number] =>
  d < 3.2 ? [1800, 3000, 3.0] : d < 6.5 ? [1080, 1800, 1.8] : d < 16 ? [480, 800, 0.8] : [240, 400, 0.4];

// ---------------- light ----------------
const SUN = new THREE.Vector3(0.5, 0.75, -0.4).normalize();
const tmp = new THREE.Vector3();
let LNAME: "day" | "golden" | "night" = "day";
const sunOf = (root: THREE.Object3D) => {
  let s: THREE.DirectionalLight | null = null;
  root.traverse((o) => { if (!s && o instanceof THREE.DirectionalLight && o.castShadow) s = o; });
  return s as THREE.DirectionalLight | null;
};
/** the sun of the world that is calling: the attached root whose sun target sits on this camera's view axis */
const findSun = (cam: CamInfo, out: THREE.Vector3) => {
  if (cam.sun) return out.copy(cam.sun).normalize();
  let best: THREE.DirectionalLight | null = null, err = Infinity;
  for (const r of ROOTS) {
    if (!r.parent) continue;
    const s = sunOf(r);
    if (!s) continue;
    const d = tmp.copy(s.target.position).sub(cam.pos), e = Math.abs(d.dot(cam.right)) / (d.length() || 1);
    if (e < err) { err = e; best = s; }
  }
  return best ? out.copy(best.position).sub(best.target.position).normalize() : out;
};
/** canvas angle the sun comes FROM on an upright card facing the camera, in 45-degree steps (small texture cache) */
const light2D = (cam: CamInfo, mirror: boolean) => {
  const sx = SUN.dot(cam.right) * (mirror ? -1 : 1), sy = -SUN.y;
  return Math.round(Math.atan2(sy, sx) / (Math.PI / 4)) * (Math.PI / 4);
};

/** front / side view and mirroring for someone at (x, z) walking along (dx, dz); fs = foreshortening of the walk */
const viewOf = (cam: CamInfo, x: number, z: number, dx: number, dz: number) => {
  const tx = cam.pos.x - x, tz = cam.pos.z - z, tl = Math.hypot(tx, tz) || 1;
  const c = (tx * dx + tz * dz) / tl;
  return { side: c < 0.57, mirror: dx * cam.right.x + dz * cam.right.z < 0, fs: Math.round(Math.sqrt(Math.max(0, 1 - c * c)) * 20) / 20 };
};

// ---------------- life: blinks and reaction timing ----------------
/** reference expression and action changes land 0-3 f before the word onset */
const LEAD = 2 / FPS;
/** eyelid 0 open .. 1 shut. Reference: gaps 0.5-2.3 s, 4-frame blink half / shut / shut / half, plus a blink across
 *  every expression swap (the shut frames hide the swap) */
const LID = [0.5, 1, 1, 0.5];
const SWAPS: Record<number, number[]> = { 9: [43.2], 10: [48.14, 60.94], 11: [60.94], 15: [103.0] };
const lidAt = (t: number, i: number, swaps: number[] = []) => {
  const f = Math.round(t * FPS);
  for (const ts of swaps) { const k = f - Math.round((ts - LEAD) * FPS) + 1; if (k >= 0 && k < 4) return LID[k]; }
  let s = Math.round(-60 * hh(i, 9));
  for (let n = 0; s <= f && n < 400; n++) {
    const k = f - s;
    if (k >= 0 && k < 4) return LID[k];
    s += Math.round(15 + 54 * hh(i * 31 + n, 13)); // next blink 0.5-2.3 s later
  }
  return 0;
};
const fkey = (o: object) => JSON.stringify(o, (_k, v) => (typeof v === "number" ? q(v) : v));

type Who = { i: number; o: Outfit; okey: string };
/** one character drawing in the 600 x 1000 design space, sized by distance, lit from the scene's sun */
const person = (cam: CamInfo, who: Who, x: number, y: number, z: number, view: { side: boolean; mirror: boolean }, fo: FrontOpts, so: SideOpts, scale = 1): Place & { tierKey: string } => {
  const d = cam.pos.distanceTo(tmp.set(x, y + 1.2, z)) / scale;
  const [w, h, k] = tier(d);
  const mirror = view.side && view.mirror, light = light2D(cam, mirror), seed = seedOf(who.i);
  const f2: FrontOpts = { ...fo, light, seed }, s2: SideOpts = { ...so, light, seed };
  const key = view.side ? `S|${who.okey}|${fkey(s2)}` : `F|${who.okey}|${fkey(f2)}`;
  return {
    key, x, y, z, scale, mirror, tierKey: `${w}`,
    draw: (p) => (view.side ? bodySide(p, who.o, s2) : bodyFront(p, who.o, f2)),
    size: [w, h, k],
  };
};

/** ground shadow under a standing / sitting card (review rounds 2-4), multiply, blue-violet: a TIGHT contact pool right under
 *  the feet (~.5 on screen at the core) so nobody floats, plus by day (cards cast no real shadow) a lighter soft tail
 *  stretched AWAY from the sun, length ~1.6 m / tan(sun elevation), capped. Golden: world.ts casts real card shadows. */
const CONTACT: Record<"day" | "golden" | "night", [number, number, number]> = { day: [0.2, 0.21, 0.33], golden: [0.24, 0.2, 0.33], night: [0.16, 0.17, 0.28] };
const TAIL: [number, number, number] = [0.42, 0.44, 0.62];
const toSrgb = (v: number) => { const c = clamp01(v); return c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055; };
const hexOf = (c: [number, number, number], k: number) => "#" + c.map((v) => Math.round(255 * toSrgb(1 - (1 - v) * k)).toString(16).padStart(2, "0")).join("");
const blob = (out: Stage, x: number, y: number, z: number, sc = 1, k = 1) => {
  const hl = Math.hypot(SUN.x, SUN.z) || 1, ox = -SUN.x / hl, oz = -SUN.z / hl, rot = Math.atan2(-ox, -oz);
  if (LNAME === "day") {
    const el = Math.asin(Math.min(0.99, Math.max(0.1, SUN.y)));
    const len = Math.min(2.4, Math.max(0.5, 1.6 / Math.tan(el))) * sc, h = len + 0.55 * sc, c = 0.3 * h; // feet at v = .2 of the card
    const tc = hexOf(TAIL, k);
    out.fx.push({ key: `blob|shadow|${tc}`, cw: 128, ch: 256, draw: (p) => fxShadow(p, tc), x: x + ox * c, y: y + 0.018, z: z + oz * c,
      w: 0.72 * sc, h, flat: true, rot });
  }
  const cc = hexOf(CONTACT[LNAME], k);
  out.fx.push({ key: `blob|contact|${cc}`, cw: 128, ch: 128, draw: (p) => fxContact(p, cc), x: x + ox * 0.03 * sc, y: y + 0.022, z: z + oz * 0.03 * sc,
    w: 0.52 * sc, h: 0.4 * sc, flat: true, rot });
};

export type Stage = { places: Place[]; fx: FxPlace[] };

// ---------------- crowd by shot ----------------
// Rian's cast: Rian (white tee, short black hair, large round head), the village head
// (elder, grey hair, stout), villagers (townsfolk), and the drowned woman as a dark
// silhouette at the well only — never a speaking character, mouths stay closed everywhere.

const RIAN_WHO: Who = { i: 1, o: RIAN, okey: "rian" };
const ELDER_WHO: Who = { i: 2, o: ELDER, okey: "elder" };
const WOMAN_WHO: Who = { i: 3, o: WOMAN, okey: "woman" };

const rianPlace = (cam: CamInfo, id: number, t: number, x: number, y: number, z: number, expr: Expr, mode: "march" | "stroll" | "stand" | "sit" | "fall", extra: Partial<FrontOpts> = {}): Place =>
  person(cam, RIAN_WHO, x, y, z, { side: false, mirror: false },
    { mode, expr, blink: lidAt(t, 1, SWAPS[id] ?? []), ...extra }, {});
const folkPlace = (cam: CamInfo, t: number, i: number, x: number, z: number, expr: Expr, scale = 1): Place =>
  person(cam, { i: i + 200, o: FOLK[i % 6], okey: `f${i % 6}` }, x, D0, z, { side: false, mirror: false },
    { mode: "stand", expr, blink: lidAt(t, i + 40) }, {}, scale);

/** wall clock face as a camera-facing card: hands at the given hour/minute (24 h clock). */
const clockDraw = (h: number, m: number) => (p: Pen) => {
  p.ell(200, 200, 185, 185, "#f7f1e1", 14);
  for (let i = 0; i < 12; i++) {
    const a = (i * Math.PI) / 6;
    p.line([[200 + 148 * Math.sin(a), 200 - 148 * Math.cos(a)], [200 + 168 * Math.sin(a), 200 - 168 * Math.cos(a)]], "#221f2e", 10);
  }
  const ha = ((((h % 12) + m / 60) / 12) * Math.PI * 2), ma = ((m / 60) * Math.PI * 2);
  p.line([[200, 200], [200 + 92 * Math.sin(ha), 200 - 92 * Math.cos(ha)]], "#221f2e", 18);
  p.line([[200, 200], [200 + 138 * Math.sin(ma), 200 - 138 * Math.cos(ma)]], "#221f2e", 13);
  p.dot(200, 200, 14);
};
const clockFx = (out: Stage, h: number, m: number) =>
  out.fx.push({ key: `clock${h}${m}`, cw: 400, ch: 400, draw: clockDraw(h, m), x: CLOCK_POST[0], y: D0 + 1.7, z: CLOCK_POST[2] - 0.35, w: 0.7, h: 0.7 });
const sandalsDraw = (p: Pen) => {
  for (const cx of [85, 215]) {
    p.ell(cx, 190, 52, 92, "#8a5a3a", 10);
    p.line([[cx - 42, 170], [cx, 130], [cx + 42, 170]], "#5a3a22", 14);
  }
};
/** dark shadow hanging over the well when the voice speaks (no face, no body — a presence only). */
const wellShadow = (out: Stage, t: number) => {
  const u = clamp01((t - 43.2) / 1.5);
  if (u <= 0) return;
  out.fx.push({ key: `wellshadow${Math.round(u * 20)}`, cw: 300, ch: 420, draw: (p) => fxCreak(p, 0.4), x: WELL[0], y: D0 + 1.6, z: WELL[2], w: 1.1, h: 1.5, soft: true });
};

/** everything with a face in shot `id` at time t */
export const stage = (id: number, t: number, b: BridgeState, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] };
  const s = SHOTS[id - 1];
  LNAME = s.light;
  findSun(cam, SUN);
  const spots: [number, number][] = [[-4.5, 45], [3, 48], [-1, 50], [5, 46], [-6, 48], [2, 52], [6, 50], [-4, 44]];
  if (id >= 1 && id <= 5) {
    // village square, day: Rian centre, villagers around him
    spots.forEach(([x, z], i) => {
      if (id === 3 && i > 1) return; // Rian MS: only two villagers behind
      if (id === 4) return; // Rian CU: alone
      out.places.push(folkPlace(cam, t, i, x, z, (["smile", "grin", "neutral", "smile_closed"] as Expr[])[i % 4]));
      blob(out, x, D0, z);
    });
    const expr: Expr = id === 3 ? "grin" : id === 4 ? (t < 16.5 ? "grin" : "stern") : id === 5 ? "neutral" : "smile";
    out.places.push(rianPlace(cam, id, t, -2, D0, 47, expr, "stand", id === 5 ? { look: 1 } : {}));
    blob(out, -2, D0, 47);
  }
  if (id === 6) {
    // 16:50 rush: villagers hurry across the street, Rian watches from the side
    for (let i = 0; i < 10; i++) {
      const x = -9 + i * 0.95 + (t - 24.57) * 1.6, z = 48 + (i % 3) * 1.6 - 1.6;
      if (x < -10 || x > 10) continue;
      const view = viewOf(cam, x, z, 1, 0);
      const who: Who = { i: i + 200, o: FOLK[i % 6], okey: `f${i % 6}` };
      const phase = ((t * 1.6 + i * 0.13) % 1 + 1) % 1;
      out.places.push(person(cam, who, x, D0, z, view, { mode: "march", expr: "nervous", blink: lidAt(t, i + 40), phase }, { mode: "march", phase, expr: "nervous", stomp: 1, stride: view.fs }));
      blob(out, x, D0, z);
    }
    out.places.push(rianPlace(cam, id, t, -6, D0, 46, "shock", "stand", { look: 1 }));
    blob(out, -6, D0, 46);
    if (t >= 26.3 && t < 28.4) clockFx(out, 16, 50); // "pukul 4 lewat 50 menit"
  }
  if (id === 7) {
    // dusk: Rian alone in the empty street, waiting until 6 p.m.
    out.places.push(rianPlace(cam, id, t, 0, D0, 48, "neutral", "stand", { look: -1 }));
    blob(out, 0, D0, 48);
  }
  if (id === 8) {
    // bathroom: Rian at the hut door, pouring water from the bucket
    out.places.push(rianPlace(cam, id, t, RIAN_HUT[0], D0, RIAN_HUT[2], t < 39.5 ? "smile_closed" : "grin", "stand"));
    blob(out, RIAN_HUT[0], D0, RIAN_HUT[2]);
    if (t > 39.0 && t < 42.5) {
      const u = (t - 39.0) / 3.5;
      out.fx.push({ key: `pour${Math.round(u * 30)}`, cw: 800, ch: 800, draw: (p) => fxSplash(p, Math.min(0.99, u)), x: BUCKET[0], y: D0 + 1.0, z: BUCKET[2], w: 1.6, h: 1.6 });
      out.fx.push({ key: `pring${Math.round(u * 30)}`, cw: 600, ch: 600, draw: (p) => fxRing(p, u), x: BUCKET[0], y: D0 + 0.03, z: BUCKET[2], w: 1.4, h: 1.4, flat: true });
    }
  }
  if (id === 9) {
    // the voice from the well: Rian freezes at the hut, camera on the well
    out.places.push(rianPlace(cam, id, t, RIAN_HUT[0], D0, RIAN_HUT[2], t < 43.2 ? "grin" : "shock", "stand", { look: 1 }));
    blob(out, RIAN_HUT[0], D0, RIAN_HUT[2]);
    wellShadow(out, t);
    if (t >= 43.2) out.fx.push({ key: `wring${Math.round(((t - 43.2) % 2.2) * 14)}`, cw: 600, ch: 600, draw: (p) => fxRing(p, ((t - 43.2) % 2.2) / 2.2), x: WELL[0], y: D0 + 1.02, z: WELL[2], w: 1.8, h: 1.8, flat: true });
  }
  if (id === 10) {
    // "Belum selesai mandinya?" — Rian frozen, then the clock: 18:05
    out.places.push(rianPlace(cam, id, t, RIAN_HUT[0], D0, RIAN_HUT[2], "shock", "stand", { look: 1 }));
    blob(out, RIAN_HUT[0], D0, RIAN_HUT[2]);
    if (t >= 52.67) clockFx(out, 18, 5);
  }
  if (id === 11) {
    // Rian runs out without his sandals — diagonally from the hut toward the street
    // (a lateral run can never fit a 9:16 frame: horizontal half-width is only ~0.22 x distance)
    const u = clamp01((t - 57.5) / 7.5);
    const x = -5.5 + 5.5 * u, z = 50.4 - 3.9 * u;
    const view = viewOf(cam, x, z, 0.82, -0.58);
    const phase = ((t * 2.4) % 1 + 1) % 1;
    out.places.push(person(cam, RIAN_WHO, x, D0, z, view, { mode: "march", expr: "shock", blink: lidAt(t, 1, SWAPS[id] ?? []), phase, tilt: 0.12 }, { mode: "march", phase, expr: "shock", stomp: 1.4, stride: view.fs }));
    blob(out, x, D0, z);
    if (t >= 65.0) out.fx.push({ key: "sandals", cw: 300, ch: 300, draw: sandalsDraw, x: -5.0, y: D0 + 0.15, z: 50.9, w: 0.7, h: 0.7, flat: true });
  }
  if (id === 12) {
    // next morning: Rian asks the village head, who tells the story
    const elderExpr: Expr = t < 74.54 ? "stern" : "neutral";
    out.places.push(person(cam, ELDER_WHO, HEAD_SPOT[0], D0, HEAD_SPOT[2], { side: false, mirror: false },
      { mode: "stand", expr: elderExpr, blink: lidAt(t, 2) }, {}));
    blob(out, HEAD_SPOT[0], D0, HEAD_SPOT[2]);
    out.places.push(rianPlace(cam, id, t, 3, D0, 57.5, t < 73.0 ? "nervous" : "relief", "stand", { look: 1 }));
    blob(out, 3, D0, 57.5);
  }
  if (id === 13) {
    // flashback, dusk: the woman at the well — a dark silhouette, face in shadow, never speaking.
    // She stands BESIDE the well (4.3, 47.8), not at its near edge, so the hanging bucket
    // does not sit on her head from the camera's viewpoint.
    out.places.push(person(cam, WOMAN_WHO, 2.2, D0, 45.2, { side: false, mirror: false },
      { mode: "stand", expr: "neutral", blink: 0 }, {}));
    blob(out, 2.2, D0, 45.2);
    out.places.push(rianPlace(cam, id, t, 0.8, D0, 44.8, "nervous", "stand", { look: 1 }));
    blob(out, 0.8, D0, 44.8);
    out.fx.push({ key: `fring${Math.round(((t % 2.2)) * 14)}`, cw: 600, ch: 600, draw: (p) => fxRing(p, (t % 2.2) / 2.2), x: WELL[0], y: D0 + 1.02, z: WELL[2], w: 1.8, h: 1.8, flat: true });
  }
  if (id === 14) {
    // Rian understands, then locks the bathroom door every time
    out.places.push(rianPlace(cam, id, t, RIAN_HUT[0], D0, RIAN_HUT[2], t < 92.8 ? "relief" : "smile", "stand"));
    blob(out, RIAN_HUT[0], D0, RIAN_HUT[2]);
    if (t >= 99.0 && t < 99.4) {
      const u = (t - 99.0) / 0.4;
      out.fx.push({ key: `lock${Math.round(u * 30)}`, cw: 500, ch: 500, draw: (p) => fxBurst(p, u), x: -4.8, y: D0 + 1.3, z: 51.0, w: 0.8, h: 0.8 });
    }
  }
  if (id === 15) {
    // night: the voice from inside the bucket
    out.places.push(rianPlace(cam, id, t, RIAN_HUT[0], D0, RIAN_HUT[2], t < 103.0 ? "neutral" : "shock", "stand", { look: -1 }));
    blob(out, RIAN_HUT[0], D0, RIAN_HUT[2]);
    if (t >= 103.0) {
      const u = ((t - 103.0) % 2.0) / 2.0;
      out.fx.push({ key: `bring${Math.round(u * 30)}`, cw: 600, ch: 600, draw: (p) => fxRing(p, u), x: BUCKET[0], y: D0 + 0.4, z: BUCKET[2], w: 1.2, h: 1.2, flat: true });
      out.fx.push({ key: `bstar${Math.round(u * 30)}`, cw: 420, ch: 210, draw: (p) => fxStars(p, u), x: BUCKET[0], y: D0 + 1.0, z: BUCKET[2], w: 0.7, h: 0.35 });
    }
  }
  return out;
};

// ---------------- one-off effects (kept for the copied world.ts; unused in Rian) ----------------
export const SIGN_AT: V3 = [2.25, D0, -30.9];
export const snapFx = (_tau: number, _at: V3, _out: Stage) => {};
export const splashFx = (_tau: number, _out: Stage) => {};
export const creakFx = (_t: number, _pts: V3[], _out: Stage, _size = 0.8) => {};
export { FPS };
