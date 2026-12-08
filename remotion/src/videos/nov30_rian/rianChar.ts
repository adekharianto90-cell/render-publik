// RianShort characters for the Nov 30 worlds (restyle 28 Nov 2026).
// The characters are drawn with rian/toon.ts bodyFront — the SAME code that
// draws Rian — onto a canvas texture on a billboard card (the same card
// geometry Rian's cast uses: 600 x 1000 design units, SU = 0.00216).
// That is what makes them Rian characters, not Bu Tini cutouts: superellipse
// "bean" heads (seeded shape), bean torsos, single-stroke limbs with ink-dot
// hands, thick-thin plum outline, soft painted crescents, deadpan lidded
// eyes. The card yaws to face the camera every frame (like rian/world.ts).
// Mouths never move: expressions are fixed poses, never lip-sync.
// Movement model (user, 28 Nov 2026, 09:00 WIB — "cepat dan lugas"):
// the Nov 29 videos were "sudah bagus" BUT the characters moved like
// banana leaves in the wind — slow, floating, swaying. So: NO slow
// sinusoidal sway / drift / breathing bob anywhere. Poses change
// POSE-TO-POSE, firmly and fast: 4 extreme poses per action; inside a
// shot the character travels from keys[k] to keys[k+1] in the FIRST 30%
// of the shot (ease in-out), then HOLDS the end pose for the remaining
// 70%. Hammer strikes (pukul/tebang) snap: raise fast, strike down fast,
// hold at the impact. Blink is a discrete 4-frame event (Rian's LID
// pattern). Feet stay planted between pose changes — nothing floats.
import * as THREE from "three";
import { Pen, bodyFront, type Outfit, type Expr as RianExpr, type FrontOpts } from "../rian/toon";

export const RIAN_SU = 0.00216;
/** head centre above the soles, adult + stout builds (measured from
 *  bodyFront: head centre canvas y = 309 of 1000, soles at 975). */
export const RIAN_HEAD_Y = 1.44;
/** half the head width on the card (head path W = 236 units). */
export const RIAN_HEAD_R = 0.26;
/** the drawn character is 777 design units tall (crown 198 .. soles 975). */
export const RIAN_CHAR_H = 777 * RIAN_SU;

/** old Bu Tini Expr -> Rian Expr. "smile" uses smile_closed (closed arc),
 *  never Rian's "grin" (open teeth). "shock" is Rian's own gasp face
 *  (wide eyes + small open O) — a fixed pose, never animated as speech;
 *  it is part of the RianShort character system the user asked for. */
export const mapExpr = (e: string): RianExpr => {
  switch (e) {
    case "worried": return "nervous";
    case "suspicious":
    case "angry":
    case "sad": return "stern";
    case "smile": return "smile_closed";
    case "shock": return "shock";
    default: return "neutral";
  }
};

// ---- pose keyframes (Rian FrontOpts space) ---------------------------------
export type PoseKey = {
  look?: number; tilt?: number; headTilt?: number; wave?: number;
  shiftX?: number; bobY?: number;
};
export const ACTION_KEYS: Record<string, PoseKey[]> = {
  idle: [
    { look: 0.5, tilt: 0.02, headTilt: 0.04 },
    { look: -0.5, tilt: -0.02, headTilt: -0.03 },
    { look: 0.2, tilt: 0.05, headTilt: 0.08, shiftX: 0.06 },
    { look: -0.2, tilt: 0, headTilt: -0.05, shiftX: -0.04 },
  ],
  nod: [
    { headTilt: 0.1, tilt: 0.04, bobY: 0.02 },
    { headTilt: -0.06, tilt: -0.03, bobY: -0.02 },
    { headTilt: 0.12, tilt: 0.05, bobY: 0.03 },
    { headTilt: 0, tilt: 0, bobY: 0 },
  ],
  shakeHead: [
    { look: 0.8, headTilt: 0.08 },
    { look: -0.8, headTilt: -0.08 },
    { look: 0.7, headTilt: 0.1 },
    { look: -0.7, headTilt: -0.06 },
  ],
  point: [
    { look: 0.7, tilt: 0.06, wave: 0.55, headTilt: 0.05 },
    { look: 0.8, tilt: 0.08, wave: 0.7, headTilt: 0.02 },
    { look: 0.4, tilt: 0.03, wave: 0.4, headTilt: 0.08 },
    { look: 0.6, tilt: 0.05, wave: 0.6, headTilt: 0 },
  ],
  armsCrossed: [
    { look: 0.6, tilt: 0.08, headTilt: 0.06 },
    { look: -0.6, tilt: -0.05, headTilt: -0.05 },
    { look: 0.3, tilt: 0.1, headTilt: 0.1 },
    { look: -0.3, tilt: 0.06, headTilt: -0.08 },
  ],
  lookClock: [
    { look: 0.4, tilt: -0.05, headTilt: 0.12 },
    { look: -0.4, tilt: -0.02, headTilt: 0.08 },
    { look: 0.2, tilt: -0.06, headTilt: 0.15 },
    { look: 0, tilt: -0.03, headTilt: 0.1 },
  ],
  wave: [
    { wave: 0.35, look: 0.3, tilt: 0.03 },
    { wave: 0.85, look: -0.2, tilt: -0.02 },
    { wave: 0.5, look: 0.4, tilt: 0.04 },
    { wave: 0.9, look: 0, tilt: 0 },
  ],
  leanIn: [
    { tilt: 0.14, look: 0.3, headTilt: 0.05 },
    { tilt: 0.02, look: -0.2, headTilt: -0.02 },
    { tilt: 0.12, look: 0.5, headTilt: 0.08 },
    { tilt: 0.05, look: 0, headTilt: 0 },
  ],
  celup: [
    { tilt: 0.12, wave: 0.3, look: 0.2 },
    { tilt: 0.16, wave: 0.5, look: 0.3, bobY: -0.02 },
    { tilt: 0.06, wave: 0.2, look: -0.2 },
    { tilt: 0.14, wave: 0.45, look: 0.1, bobY: 0.01 },
  ],
  siram: [
    { wave: 0.45, tilt: 0.08, look: 0.3 },
    { wave: 0.65, tilt: 0.1, look: 0.5, bobY: -0.01 },
    { wave: 0.35, tilt: 0.05, look: 0 },
    { wave: 0.6, tilt: 0.09, look: 0.4 },
  ],
  petik: [
    { wave: 0.2, tilt: 0.04, look: 0.2 },
    { wave: 0.85, tilt: -0.04, headTilt: -0.1, look: 0.4 },
    { wave: 0.6, tilt: 0.06, headTilt: 0.05, look: -0.2 },
    { wave: 0.3, tilt: 0.02, look: 0.1 },
  ],
  pukul: [
    { tilt: 0.05, look: 0.3 },
    { tilt: 0.1, look: 0.5 },
    { tilt: 0.03, look: -0.2 },
    { tilt: 0.08, look: 0.2 },
  ],
  tebang: [
    { tilt: 0.08, look: 0.3 },
    { tilt: 0.12, look: 0.5 },
    { tilt: 0.04, look: -0.2 },
    { tilt: 0.1, look: 0.2 },
  ],
};

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
/** Hammer strike profile over one cycle (ph 0..1): 0 = raised, 1 = struck.
 *  Decisive, not sinusoidal: raise fast (0–30%), hold raised (30–40%),
 *  strike down fast (40–55%), hold at the impact (55–100%). */
const strikeSnap = (ph: number) => {
  if (ph < 0.3) return 1 - smooth(ph / 0.3);
  if (ph < 0.4) return 0;
  if (ph < 0.55) return smooth((ph - 0.4) / 0.15);
  return 1;
};
/** Strike cycle value, n strikes evenly over the scene (u = scene 0..1). */
const strike = (u: number, n: number) => strikeSnap((n * u) % 1);
/** Rian blink: 4 frames [half, shut, shut, half] every ~53 frames. */
const blinkAt = (f: number, seed: number) => {
  const k = (f + seed * 13) % 53;
  return k < 4 ? [0.5, 1, 1, 0.5][k] : 0;
};

export type PoseOut = { opts: FrontOpts; shiftX: number; bobY: number; wave: number };

/** Interpolate an action's keyframes for one shot (shotIdx, lu = shot
 *  progress 0..1) and return the FrontOpts to draw + group offsets.
 *  `u` = scene progress 0..1 (drives the hammer strike cycle for
 *  pukul/tebang); `f` = global frame (drives the blink). */
export function poseOpts(
  action: string | undefined, shotIdx: number, lu: number, u: number, f: number, seed: number, expr: RianExpr,
): PoseOut {
  const keys = ACTION_KEYS[action ?? "idle"] ?? ACTION_KEYS.idle;
  const a = keys[shotIdx % keys.length];
  const b = keys[(shotIdx + 1) % keys.length];
  // CEPAT DAN LUGAS (user, 28 Nov 2026): the pose change completes in the
  // first 30% of the shot, then the end pose is HELD for the remaining
  // 70% — no slow drift across the shot like a leaf in the wind.
  const e = smooth(clamp01(lu / 0.30));
  const g = (x: number | undefined, y: number | undefined) => lerp(x ?? 0, y ?? 0, e);
  const wave = g(a.wave, b.wave);
  const opts: FrontOpts = {
    mode: "stand",
    expr,
    look: g(a.look, b.look),
    tilt: g(a.tilt, b.tilt),
    headTilt: g(a.headTilt, b.headTilt),
    blink: blinkAt(f, seed),
    seed,
  };
  if (wave > 0.01) opts.wave = wave;
  if (action === "pukul") opts.prop = ["hammer", strike(u, 3)];
  else if (action === "tebang") opts.prop = ["hammer", strike(u, 5)];
  return {
    opts,
    shiftX: g(a.shiftX, b.shiftX),
    bobY: g(a.bobY, b.bobY),
    wave,
  };
}

// ---- the character card -----------------------------------------------------
export class RianChar {
  readonly group = new THREE.Group();
  private outfit: Outfit;
  private seed: number;
  private canvas: HTMLCanvasElement;
  private tex: THREE.CanvasTexture;
  private lastKey = "";

  constructor(outfit: Outfit, seed: number) {
    this.outfit = outfit;
    this.seed = seed;
    this.canvas = document.createElement("canvas");
    this.canvas.width = 1080;
    this.canvas.height = 1800;
    this.tex = new THREE.CanvasTexture(this.canvas);
    this.tex.colorSpace = THREE.SRGBColorSpace;
    this.tex.anisotropy = 8;
    const geo = new THREE.PlaneGeometry(600 * RIAN_SU, 1000 * RIAN_SU);
    geo.translate(0, (975 - 500) * RIAN_SU, 0); // soles at y = 0
    const mat = new THREE.MeshLambertMaterial({ map: this.tex, alphaTest: 0.5, side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.renderOrder = 1;
    this.group.add(mesh);
    // tight contact shadow on the ground (Rian's blob equivalent)
    const shadow = new THREE.Mesh(
      new THREE.CircleGeometry(0.5, 24),
      new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.22, depthWrite: false }),
    );
    shadow.rotation.x = -Math.PI / 2;
    shadow.position.y = 0.015;
    this.group.add(shadow);
  }

  /** Redraw the card for these options — only when the quantized key
   *  changed since the last draw (Rian's Pool idea, per character). */
  draw(opts: FrontOpts) {
    const key = JSON.stringify(opts, (_k, v) => (typeof v === "number" ? Math.round(v * 50) / 50 : v));
    if (key === this.lastKey) return;
    this.lastKey = key;
    const g = this.canvas.getContext("2d")!;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, 1080, 1800);
    g.setTransform(1.8, 0, 0, 1.8, 0, 0); // 600 x 1000 design -> 1080 x 1800
    bodyFront(new Pen(g), this.outfit, opts);
    this.tex.needsUpdate = true;
  }

  /** Yaw-only billboard: face the camera (rian/world.ts does the same). */
  faceCamera(camPos: THREE.Vector3) {
    this.group.rotation.y = Math.atan2(camPos.x - this.group.position.x, camPos.z - this.group.position.z);
  }
}
