// Dunia Kampung cast: villagers as lit flat bean-head cards in the 3D village.
// Same pool/actor/blob machinery as the bridge/rian compositions; staging below
// is the kampung crowd — walkers with foot-locked gait, warung dialogue face to
// face, farmer in the sawah, kids playing, elders on porches, motorbike rider.
// Supporters improvise: independent blinks, expressions and micro-motion,
// never synchronised, never frozen.
import * as THREE from "three";
import {
  Pen, bodyFront, bodySide, fxShadow, fxContact, fxPuff, Outfit, Expr, FrontOpts, SideOpts,
} from "./toon";
import {
  FPS, D0, SHOTS, V3, smooth, clamp01, WARUNG, MUSHOLLA, WELL, SAWAH, deckYAt, motorAt, trackZ,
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
const SWAPS: Record<number, number[]> = { 5: [17.4, 18.6] };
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


// ---------------- kampung outfits ----------------
const SKINS_K = ["#f5c9a0", "#e8b48a", "#d99e6e", "#c99067"];
const BU_SRI: Outfit = { jacket: "#2f8a7a", pants: "#2f8a7a", boots: "#4a3426", hat: "kerudung", cap: "#e87ab0", dress: "#2f8a7a", skin: SKINS_K[0] };
const IBU_BELI: Outfit = { jacket: "#c25a3a", pants: "#c25a3a", boots: "#4a3426", hat: "kerudung", cap: "#f2b63c", dress: "#c25a3a", skin: SKINS_K[1] };
const PAK_TANI: Outfit = { jacket: "#b85a30", pants: "#6e4b33", boots: "#3a2c22", hat: "cap", cap: "#c9a85c", skin: SKINS_K[3] };
const PAK_TANI2: Outfit = { jacket: "#3f6fb5", pants: "#4a4238", boots: "#3a2c22", hat: "cap", cap: "#8a6238", skin: SKINS_K[2] };
const PAK_RT: Outfit = { jacket: "#8c5a2e", pants: "#3b3f52", boots: "#4a3426", hat: "peci", moustache: "#e8e0d0", build: "stout", skin: SKINS_K[1] };
const IBU_SAPU: Outfit = { jacket: "#7b5ac9", pants: "#7b5ac9", boots: "#4a3426", hat: "kerudung", cap: "#5a8fc2", dress: "#7b5ac9", skin: SKINS_K[0] };
const PEMUDA: Outfit = { jacket: "#2e5aa8", pants: "#2c2c38", boots: "#26262c", hat: "cap", cap: "#c22e2e", skin: SKINS_K[1] };
const ANAK = (jacket: string, cap: string): Outfit => ({ jacket, pants: "#3b5b9a", boots: "#f4f1ea", hat: "cap", cap, build: "kid", skin: SKINS_K[0] });
const WARGA: Outfit[] = [
  { jacket: "#3f6fb5", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#1a1512", skin: SKINS_K[1] },
  { jacket: "#c25a7a", pants: "#c25a7a", boots: "#4a3426", hat: "kerudung", cap: "#f7f1e1", dress: "#c25a7a", skin: SKINS_K[0] },
  { jacket: "#e8e2d2", pants: "#5a4a38", boots: "#4a3426", hat: "peci", skin: SKINS_K[2] },
  { jacket: "#3f9e5f", pants: "#3f9e5f", boots: "#4a3426", hat: "kerudung", cap: "#e2453c", dress: "#3f9e5f", skin: SKINS_K[1] },
  { jacket: "#f08a2c", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#241a12", skin: SKINS_K[3] },
  { jacket: "#d9a441", pants: "#d9a441", boots: "#4a3426", hat: "kerudung", cap: "#2f8a7a", dress: "#d9a441", skin: SKINS_K[0] },
];
const who = (i: number, o: Outfit, okey: string): Who => ({ i, o, okey });

// ---------------- staging helpers ----------------
const stand = (cam: CamInfo, out: Stage, t: number, w: Who, x: number, z: number, expr: Expr,
  extra: Partial<FrontOpts> = {}, scale = 1, y = D0) => {
  out.places.push(person(cam, w, x, y, z, { side: false, mirror: false },
    { mode: "stand", expr, blink: lidAt(t, w.i), ...extra }, {}, scale));
  blob(out, x, y, z, scale);
};
/** walker along the road (ping-pong between z0..z1): gait phase from distance travelled
 *  (1 cycle = 0.8 m stride = foot locking, no sliding), counter-roll sway, own blink rhythm */
const walker = (cam: CamInfo, out: Stage, t: number, w: Who, x: number, z0: number, z1: number,
  speed: number, off: number, expr: Expr, scale = 1, bounce = 0) => {
  const span = z1 - z0, cyc = 2 * span;
  const dist = ((t * speed + off) % cyc + cyc) % cyc;
  const fwd = dist < span;
  const z = fwd ? z0 + dist : z1 - (dist - span);
  const dir = fwd ? 1 : -1;
  const onBridge = z > -58 && z < -38;
  const y = (onBridge ? deckYAt(z) + 0.045 : D0 + 0.03) + bounce * Math.abs(Math.sin(t * 7 + w.i));
  const view = viewOf(cam, x, z, 0, dir);
  const phase = dist / 0.8; // footfalls plant: phase locked to ground distance
  out.places.push(person(cam, w, x, y, z, view,
    { mode: "march", expr, phase, blink: lidAt(t, w.i), facing: dir as -1 | 1 },
    { mode: "march", expr, phase, blink: lidAt(t, w.i), stride: Math.max(0.25, view.fs) }, scale));
  blob(out, x, y, z, scale, 0.85);
  if (speed >= 1.0) { // foot dust: a puff kicked up at each footfall (phase 0 / 0.5), drifting back and fading
    const u = (dist / 0.4) % 1, big = Math.min(1.7, speed / 1.35);
    for (const [age, back] of [[u, 0.12], [u + 1, 0.55]] as const) {
      const a01 = Math.min(1, age * 0.62);
      out.fx.push({
        key: `dustK${Math.round(a01 * 20)}`, cw: 300, ch: 300, soft: true,
        x: x + (w.i % 3 - 1) * 0.05, y: y + 0.13 + age * 0.1, z: z - dir * (back + u * 0.3),
        w: (0.34 + age * 0.26) * big * scale, h: (0.27 + age * 0.2) * big * scale,
        draw: dustDraw(a01),
      });
    }
  }
};
/** tan dust puff (foot dust / skid dust): soft, low, never cotton-white */
const dustDraw = (a01: number) => (p: Pen) => {
  for (let i = 0; i < 5; i++) {
    const a = (160 + i * 55) * Math.PI / 180, d = 34 + 62 * a01, r = (30 + 18 * (i % 2)) * (1 - 0.55 * a01);
    p.ell(150 + d * Math.cos(a), 185 + d * 0.42 * Math.sin(a), r, r * 0.78, `rgba(214,190,158,${(0.62 * (1 - a01)).toFixed(3)})`, 0);
  }
};
const basketFx = (out: Stage, x: number, y: number, z: number) => {
  out.fx.push({
    key: "basketK", cw: 300, ch: 300, x, y, z, w: 0.62, h: 0.62,
    draw: (p) => {
      p.arc(150, 150, 78, 78, 180, 360, 13, "#8a6238");                       // handle
      p.poly([[62, 150], [238, 150], [216, 262], [84, 262]], "#c9a85c", 9); // basket body
      for (let i = 0; i < 4; i++) p.line([[78 + i * 8, 176 + i * 24], [222 - i * 8, 176 + i * 24]], "#a8724a", 7);
      p.ell(112, 138, 34, 26, "#3f9e5f", 7); p.ell(168, 130, 38, 30, "#5cb457", 7); p.ell(205, 144, 26, 20, "#e2453c", 7);
    },
  });
};
const birdsFx = (out: Stage, t: number, y: number, z: number) => {
  const x = -60 + ((t * 3.2) % 130);
  out.fx.push({
    key: `birdsK${Math.round(t * 6) % 4}`, cw: 400, ch: 160, x, y, z, w: 9, h: 3.6, soft: true,
    draw: (p) => {
      const flap = Math.sin(t * 9) * 16;
      for (const [bx, by, s] of [[90, 70, 1], [190, 45, 0.8], [280, 82, 0.9], [350, 55, 0.7]] as const) {
        p.arc(bx - 26 * s, by + flap * s, 30 * s, 20 * s, 200, 330, 7, "#2c3550");
        p.arc(bx + 26 * s, by + flap * s, 30 * s, 20 * s, 210, 340, 7, "#2c3550");
      }
    },
  });
};

/** everything with a face in shot `id` at time t — the village is alive in every shot;
 *  frustum culling in world.ts keeps only who is in frame */
export const stage = (id: number, t: number, cam: CamInfo): Stage => {
  const out: Stage = { places: [], fx: [] };
  LNAME = SHOTS[id - 1].light;
  findSun(cam, SUN);

  // ---- warung dialogue: Bu Sri behind the counter, Ibu facing her (berhadapan),
  // eyes on each other, reaction beat in shot 5 (grin -> laugh, blink-hidden swap) ----
  const laugh = id === 5 && t > 17.4 && t < 18.6;
  stand(cam, out, t, who(11, BU_SRI, "busri"), 5.32, WARUNG[2] + 1.35, laugh ? "laugh" : "grin",
    { look: -1, facing: -1, blink: lidAt(t, 11, SWAPS[id] ?? []), tilt: laugh ? -3 : Math.sin(t * 1.3) * 1.2 }, 1, D0 + 0.16);
  stand(cam, out, t, who(12, IBU_BELI, "ibubeli"), 4.72, WARUNG[2] - 1.05, laugh ? "grin" : "smile",
    { look: 1, facing: 1, blink: lidAt(t, 12, SWAPS[id] ?? []), tilt: Math.sin(t * 1.1 + 2) * 1.2 }, 1, D0 + 0.16);
  basketFx(out, 4.35, D0 + 0.72, WARUNG[2] - 1.65);
  // customer kid at the counter edge, pointing up at the snacks
  stand(cam, out, t, who(13, ANAK("#f2b63c", "#3f9e5f"), "anak3"), 4.55, WARUNG[2] + 2.75, "grin",
    { look: 1, facing: 1, wave: Math.sin(t * 5.2) * 0.7 }, 0.92, D0 + 0.16);

  // ---- road life: walkers both lanes, kids chasing on the shoulder ----
  walker(cam, out, t, who(21, WARGA[0], "w0"), 1.85, -30, 62, 1.35, 8, "neutral");
  walker(cam, out, t, who(22, WARGA[1], "w1"), -1.85, -24, 58, 1.2, 40, "smile");
  walker(cam, out, t, who(23, WARGA[2], "w2"), -2.25, 2, 66, 1.05, 18, "neutral");
  walker(cam, out, t, who(24, WARGA[4], "w4"), 2.3, -34, 30, 1.5, 20, "grin");
  if (id === 7) {
    // tracking shot: the camera travels with this kid (story S7); gait phase locked to ground distance.
    // ronde 3: run line moved camera-side (x = -1.55) so the yard/musholla fence rails
    // sit well behind the body and never slice across it
    const z = trackZ(t * FPS);
    for (const [w, dz, expr, sc] of [[who(31, ANAK("#e2453c", "#f2b63c"), "anak1"), 0, "laugh", 0.92],
      [who(32, ANAK("#3f7fc2", "#e2453c"), "anak2"), -2.0, "grin", 0.88]] as const) {
      const zz = z + dz, phase = (zz - 15) / 0.8;
      const view = viewOf(cam, -1.55, zz, 0, 1);
      const y = D0 + 0.03 + 0.05 * Math.abs(Math.sin(t * 8 + w.i));
      out.places.push(person(cam, w, -1.55, y, zz, view,
        { mode: "march", expr, phase, blink: lidAt(t, w.i), facing: 1 },
        { mode: "march", expr, phase, blink: lidAt(t, w.i), stride: Math.max(0.25, view.fs) }, sc));
      blob(out, -1.55, y, zz, sc, 0.85);
      const u = (((zz - 15) / 0.4) % 1 + 1) % 1; // foot dust at each footfall
      out.fx.push({ key: `dustK${Math.round(u * 12)}`, cw: 300, ch: 300, soft: true,
        x: -1.55, y: y + 0.12, z: zz - 0.2 - u * 0.35, w: 0.5 + u * 0.34, h: 0.4 + u * 0.26,
        draw: dustDraw(u * 0.62) });
    }
  } else {
    walker(cam, out, t, who(31, ANAK("#e2453c", "#f2b63c"), "anak1"), -2.55, 14, 44, 2.7, 4, "laugh", 0.92, 0.05);
    walker(cam, out, t, who(32, ANAK("#3f7fc2", "#e2453c"), "anak2"), -2.15, 14, 44, 2.7, 1.6, "grin", 0.88, 0.05);
  }
  // bridge walker (shot 4): crosses toward the village on the deck
  walker(cam, out, t, who(25, WARGA[3], "w3"), -2.2, -64, -20, 1.25, 26, "smile");

  // ---- porches and yards ----
  out.places.push(person(cam, who(41, PAK_RT, "pakrt"), -5.05, D0 + 0.18, 18.7, { side: false, mirror: false },
    { mode: "sit", expr: "smile", blink: lidAt(t, 41), look: Math.sin(t * 0.4) > 0 ? 1 : -1 }, {}, 1));
  blob(out, -5.05, D0 + 0.18, 18.7, 1, 0.7);
  stand(cam, out, t, who(42, IBU_SAPU, "ibusapu"), -5.9, 10.6, "neutral",
    { tilt: Math.sin(t * 2.4) * 7, facing: 1, look: 1 }); // sweeping the yard
  stand(cam, out, t, who(43, WARGA[5], "w5"), -6.4, -3.4, "smile", { wave: Math.sin(t * 3.4) * 0.8, facing: 1 }); // waving from her gate
  stand(cam, out, t, who(44, WARGA[2], "w2b"), -4.6, MUSHOLLA[2] - 2.2, "neutral", { facing: 1, look: 1 }); // by the musholla fence
  stand(cam, out, t, who(45, WARGA[1], "w1b"), WELL[0] + 1.5, WELL[2] + 0.6, "smile", { facing: -1, look: -1 }); // at the well

  // ---- sawah: farmer hoeing (anticipation + strike), farmer waving, kid on the foreground bund ----
  // ronde 3: hoeing farmer closer to the shot-3 camera + slightly larger so the hoe reads;
  // golden plot behind him for contrast; kid moved onto the near pematang (foreground life)
  const strike = 0.5 - 0.5 * Math.cos(t * 2.6 + 1.23); // eased raise -> strike (mid-swing readable at t = 10)
  stand(cam, out, t, who(51, PAK_TANI, "tani"), 22, -3, "neutral",
    { prop: ["hammer", strike], tilt: 6 + strike * 13, facing: 1, look: 1 }, 1.3, D0 + 0.07);
  stand(cam, out, t, who(52, PAK_TANI2, "tani2"), 27.5, 15.3, "grin",
    { wave: Math.sin(t * 4.2) * 0.85, facing: -1 }, 1, D0 + 0.4); // standing on the pematang, waving
  stand(cam, out, t, who(53, ANAK("#3f9e5f", "#f08a2c"), "anak4"), 17.5, -8.55, "laugh",
    { tilt: Math.sin(t * 3.1) * 3 }, 0.9, D0 + 0.36);

  // ---- motorbike rider (body + wheels posed in world.ts from the same motorAt) ----
  const mo = motorAt(t);
  if (mo.visible) {
    const expr: Expr = mo.skid > 0.12 ? "shock" : mo.stopped ? "grin" : mo.antic > 0.3 ? "nervous" : id === 6 ? "grin" : "neutral";
    const tilt = -8 * mo.antic + 9 * mo.skid; // anticipation crouch -> thrown back in the skid
    // ronde 5: pose "ride" khusus, anchor terukur dari GLB NMAX (grup lokal, di atas jalan):
    // grip (±0,325 m, 1,272 m), jok 0,912 m, dek 0,392 m. Kartu skala 0,95 ditaruh di
    // mo.y+0,376 -> kaki rata di dek, pinggul tepat di jok, tangan memegang grip.
    // Vibrasi mengikuti suspensi motor persis (world.ts sin(t*15.5)*0.009) supaya tangan
    // tidak lepas dari grip; roll kartu mengikuti lean motor saat skid (x1,3 karena pivot
    // kartu di dek, pivot motor di tanah; tanda negatif karena yaw kartu menghadap kamera
    // membalik arah lean di layar) supaya tangan+pinggul tetap nempel motor.
    const vib = mo.stopped ? 0 : Math.sin(t * 15.5) * 0.009;
    const rider = person(cam, who(61, PEMUDA, "pemuda"), mo.x, mo.y + 0.376 + vib, mo.z - 0.12 * mo.dir,
      { side: false, mirror: false },
      { mode: "ride", expr, blink: lidAt(t, 61), facing: mo.dir as -1 | 1, tilt }, {}, 0.95);
    rider.roll = -mo.roll * 1.3;
    out.places.push(rider);
    blob(out, mo.x, mo.y + 0.01, mo.z, 1.5, 0.9);
    if (mo.skid > 0.05) { // friction dust boiling off the locked rear wheel
      for (let k = 0; k < 4; k++) {
        const a01 = Math.min(1, k * 0.24 + (1 - mo.skid) * 0.3);
        out.fx.push({ key: `skidK${Math.round(a01 * 16)}`, cw: 300, ch: 300, soft: true,
          x: mo.x + (k % 2 ? 0.22 : -0.18), y: mo.y + 0.24 + k * 0.13, z: mo.z - mo.dir * (0.72 + k * 0.6),
          w: 0.8 + k * 0.5, h: 0.58 + k * 0.36, draw: dustDraw(a01) });
      }
    }
  }

  if (id === 1 || id === 6) birdsFx(out, t, D0 + 27, 62);
  void smooth; void clamp01; void SAWAH;
  return out;
};
