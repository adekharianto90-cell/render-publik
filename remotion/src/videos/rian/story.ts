// Rian / Larangan Mandi Setelah Pukul 5 Sore — 108.76 s Indonesian narration short.
// Timeline timed to ~/rian-short/voice/words.json (faster-whisper "small", id, word timings,
// hand-fixed to the script spelling). Shot boundaries sit on VO segment starts (see NOTES.md).
// Camera grammar from the skill: continuous slow push-ins, symmetric smootherstep glides 18-40 f,
// big reframes are cuts, impacts are 7-frame kicks flipping sign every frame, no hand-held float.
// Village staging (D0 = ground): square (0, D0, 46), well (3, D0, 47), bathroom hut (-5.5, D0, 53),
// clock post (-2.5, D0, 47.5), village-head spot (5, D0, 58). Cameras look mostly +z (into the
// town) so the river bridge stays out of frame.
export const FPS = 30;
export const TOTAL = 3263; // round(108.76 * 30)
export const D0 = 6.0;
export const HALF = 27;
export const FILES = [-1.65, -0.55, 0.55, 1.65];
export const ROW_GAP = 1.3;
export const COUNT = 74;
export const PARK: V3 = [70, D0, -75];
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;
const lin = (pts: [number, number][], x: number) => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) {
    const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
    return y0 + ((y1 - y0) * (x - x0)) / (x1 - x0);
  }
  return pts[pts.length - 1][1];
};

// ---------------- stubs kept so the copied world.ts / cast.ts compile unchanged ----------------
// The bridge physics is unused in Rian (no marching column, no collapse); the world still poses the
// bridge in the background, so these must exist with the bridge names.
export const front = (_tau: number) => 0;
export const marchPhase = (tau: number) => ((tau % 1) + 1) % 1;
export const SNAP = 43.2, DROP0 = 9999, DROP1 = 9999;
export const amp = (_tau: number) => 0;
export const stomp = (_tau: number) => 1;
export const shapeZ = (_z: number) => 0;
export const dropW = (_z: number) => 0;
export const dropU = (_tau: number) => 0;
export const DROP_H = 6.6;
export type BridgeState = { bounce: number; drop: number; snap: number; collapsed: boolean };
export const deckY = (_z: number, _b: BridgeState) => D0;
export const ANCHOR: V3 = [-2.7, D0 + 0.62, -37];
export const snapEnd = (_snap: number): V3 => [ANCHOR[0], ANCHOR[1], ANCHOR[2]];

// ---------------- village staging ----------------
export const WELL: V3 = [3.0, D0, 47];
export const HUT: V3 = [-5.5, D0, 53];
export const CLOCK_POST: V3 = [2.0, D0, 45.5]; // away from Rian (-2, 47) so its board never frames his head
export const HEAD_SPOT: V3 = [5.0, D0, 58];
export const BUCKET: V3 = [-4.2, D0, 50.6]; // in front of the hut door, not inside it
/** Rian's mark in front of the hut door (hut front wall is at z = 51.25; z = 51.8 was INSIDE the hut). */
export const RIAN_HUT: V3 = [-5.5, D0, 50.4];

// ---------------- shots ----------------
export type Light = "day" | "golden" | "night";
export type Crowd = "village" | "rush" | "bath" | "well" | "run" | "head" | "flashback" | "lock" | "night" | "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number; towns?: boolean };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 147, light: "day", crowd: "village", tau: (t) => t, towns: true },
  { id: 2, a: 147, b: 287, light: "day", crowd: "village", tau: (t) => t },
  { id: 3, a: 287, b: 433, light: "day", crowd: "village", tau: (t) => t },
  { id: 4, a: 433, b: 591, light: "day", crowd: "village", tau: (t) => t },
  { id: 5, a: 591, b: 737, light: "day", crowd: "village", tau: (t) => t },
  { id: 6, a: 737, b: 981, light: "day", crowd: "rush", tau: (t) => t },
  { id: 7, a: 981, b: 1129, light: "golden", crowd: "none", tau: (t) => t },
  { id: 8, a: 1129, b: 1296, light: "golden", crowd: "bath", tau: (t) => t },
  { id: 9, a: 1296, b: 1444, light: "golden", crowd: "well", tau: (t) => t },
  { id: 10, a: 1444, b: 1725, light: "golden", crowd: "well", tau: (t) => t },
  { id: 11, a: 1725, b: 1951, light: "golden", crowd: "run", tau: (t) => t },
  { id: 12, a: 1951, b: 2236, light: "day", crowd: "head", tau: (t) => t },
  { id: 13, a: 2236, b: 2689, light: "golden", crowd: "flashback", tau: (t) => t },
  { id: 14, a: 2689, b: 3024, light: "day", crowd: "lock", tau: (t) => t },
  { id: 15, a: 3024, b: TOTAL, light: "night", crowd: "night", tau: (t) => t },
];
/** crossfades at place/time changes; a white 4-frame flash after the hook (end of shot 1) */
export const XFADE: Record<number, number> = { 7: 8, 12: 8, 13: 8, 14: 8, 15: 8 };
export const FLASH_AT = 147;

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

export const bridgeState = (_id: number, _t: number): BridgeState => ({ bounce: 0, drop: 0, snap: 0, collapsed: false });

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Shot = Partial<Cam> & { pos: V3; look: V3 };
type Key = { f: number; dur?: number; cut?: boolean; s: (f: number) => Shot };
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
const mix = (a: Cam, b: Cam, k: number): Cam => ({
  pos: a.pos.map((v, i) => v + (b.pos[i] - v) * k) as V3, look: a.look.map((v, i) => v + (b.look[i] - v) * k) as V3,
  fov: a.fov + (b.fov - a.fov) * k, roll: a.roll + (b.roll - a.roll) * k,
});
const full = (c: Shot): Cam => ({ fov: 40, roll: 0, ...c });
const run = (keys: Key[], f: number) => {
  let cur = full(keys[0].s(f));
  for (let i = 1; i < keys.length; i++) {
    const k = keys[i];
    if (f < k.f) break;
    cur = k.cut ? full(k.s(f)) : mix(cur, full(k.s(f)), glide((f - k.f) / (k.dur ?? 24)));
  }
  return cur;
};
const T = (f: number) => f / FPS;
const pushK = (f: number, f0: number, rate: number, punch = 0, n = 35) => {
  const x = Math.max(0, f - f0);
  let s = rate * x;
  if (punch > rate) for (let i = 0; i < Math.min(x, n); i++) s += (punch - rate) * Math.max(0, Math.min(1, (i + 0.5) / 8, (n - i - 0.5) / 8));
  return Math.exp(-s);
};
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });
const zoom = (pos: V3, look: V3, fov: number, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos, look, fov: (360 / Math.PI) * Math.atan(Math.tan((fov * Math.PI) / 360) * k), ...rest });
const rolled = (s: (f: number) => Shot, roll: number) => (f: number): Shot => ({ ...s(f), roll });

// ---- framings (f -> camera); each pushes in from the frame its key starts ----
const S1a = (f: number) => zoom([14, D0 + 9, 30], [0, D0 + 3, 55], 46, pushK(f, 0, 0.002));
const S2a = (f: number) => dolly([-6, D0 + 2, 40], [-2, D0 + 1.5, 47], pushK(f, 147, 0.002), { fov: 42 });
const S2b = (f: number) => dolly([-3, D0 + 1.8, 43], [-2, D0 + 1.5, 47], pushK(f, 220, 0.002), { fov: 40 });
const S3a = (f: number) => dolly([1.5, D0 + 1.6, 44], [-2, D0 + 1.5, 47], pushK(f, 287, 0.0025), { fov: 38 });
const S4a = (f: number) => dolly([0.8, D0 + 1.8, 45.5], [-2, D0 + 1.7, 47], pushK(f, 433, 0.003), { fov: 34 });
const S5a = (f: number) => dolly([-4, D0 + 2, 43], [-2, D0 + 1.4, 47], pushK(f, 591, 0.002), { fov: 40, roll: -0.03 });
const S6a = (f: number) => dolly([8, D0 + 3, 38], [0, D0 + 1.2, 50], pushK(f, 737, 0.002), { fov: 44 });
const S6b = (f: number) => dolly([2.0, D0 + 1.7, 42.4], [2.0, D0 + 1.7, 45.5], pushK(f, 790, 0.002), { fov: 36 }); // clock 16:50
const S6c = (f: number) => dolly([6, D0 + 2.5, 40], [0, D0 + 1.2, 50], pushK(f, 850, 0.002), { fov: 44 });
const S7a = (f: number) => dolly([6, D0 + 2.5, 40], [0, D0 + 1.5, 50], pushK(f, 981, 0.002), { fov: 42 });
const S8a = (f: number) => dolly([-2, D0 + 1.6, 50], [-5.5, D0 + 1.4, 50.4], pushK(f, 1129, 0.0025), { fov: 38 });
const S8b = (f: number) => dolly([-2.5, D0 + 1.6, 49.5], [-5.0, D0 + 1.0, 50.5], pushK(f, 1210, 0.002), { fov: 40 }); // bucket + pouring water
const S9a = (f: number) => dolly([-4, D0 + 1.7, 51], [3, D0 + 1.0, 47], pushK(f, 1296, 0.002), { fov: 40 });
const S10a = (f: number) => dolly([-3.5, D0 + 1.8, 50.5], [-5.5, D0 + 1.6, 50.4], pushK(f, 1444, 0.003, 0.006, 30), { fov: 34 }); // Rian freezes
const S10b = (f: number) => dolly([2.0, D0 + 1.7, 42.4], [2.0, D0 + 1.7, 45.5], pushK(f, 1580, 0.002), { fov: 36 }); // clock 18:05
const S11a = (f: number) => dolly([1, D0 + 2.2, 41], [-4, D0 + 1.2, 49.5], pushK(f, 1725, 0.002), { fov: 44 }); // Rian runs out of the hut, toward the street
const S11b = (f: number) => { const back = Math.max(0, f / FPS - 61.3) * 1.0; return dolly([2, D0 + 1.8, 42.5 - back], [-0.5, D0 + 1.1, 47], pushK(f, 1840, 0.002), { fov: 40, roll: 0.03 }); }; // camera retreats as Rian runs at it
const S12a = (f: number) => dolly([-5, D0 + 2, 52], [4, D0 + 1.5, 58], pushK(f, 1951, 0.002), { fov: 42 });
const S12b = (f: number) => dolly([-1, D0 + 1.7, 54], [5, D0 + 1.6, 58], pushK(f, 2090, 0.0025), { fov: 38 }); // elder telling the story
const S13a = (f: number) => dolly([-2, D0 + 2.6, 38], [1.5, D0 + 1.1, 45.2], pushK(f, 2236, 0.0015), { fov: 44 }); // far back: both figures + whole well in frame
const S13b = (f: number) => dolly([-1, D0 + 2.2, 39.5], [1.5, D0 + 1.1, 45.2], pushK(f, 2400, 0.0015), { fov: 42 }); // silhouette at the well
const S14a = (f: number) => dolly([-2, D0 + 1.7, 50], [-5.5, D0 + 1.5, 50.4], pushK(f, 2689, 0.0025), { fov: 38 });
const S14b = (f: number) => dolly([-1.5, D0 + 1.8, 49], [-5.5, D0 + 1.2, 50.6], pushK(f, 2850, 0.002), { fov: 38 }); // door lock — Rian + hut door + lock in frame
const S15a = (f: number) => dolly([-1, D0 + 1.8, 48], [-5.5, D0 + 1.0, 50.4], pushK(f, 3024, 0.002), { fov: 40 }); // night bucket
const S15b = (f: number) => dolly([-2, D0 + 1.6, 48.5], [-5.0, D0 + 0.9, 50.5], pushK(f, 3140, 0.002), { fov: 36 });

const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: S1a }],
  2: [
    { f: 147, s: S2a },
    { f: 220, dur: 24, s: S2b },
  ],
  3: [{ f: 287, s: S3a }],
  4: [{ f: 433, s: S4a }],
  5: [{ f: 591, s: S5a }],
  6: [
    { f: 737, s: S6a },
    { f: 790, cut: true, s: S6b }, // cut to the clock on "pukul 4 lewat 50 menit"
    { f: 850, cut: true, s: S6c }, // cut back to the rush on "semua warga bergegas"
  ],
  7: [{ f: 981, s: S7a }],
  8: [
    { f: 1129, s: S8a },
    { f: 1210, dur: 24, s: S8b },
  ],
  9: [{ f: 1296, s: S9a }],
  10: [
    { f: 1444, s: S10a },
    { f: 1580, cut: true, s: S10b }, // cut to the clock on "Dia melihat jam dinding"
  ],
  11: [
    { f: 1725, s: S11a },
    { f: 1840, dur: 24, s: S11b },
  ],
  12: [
    { f: 1951, s: S12a },
    { f: 2090, dur: 24, s: S12b },
  ],
  13: [
    { f: 2236, s: S13a },
    { f: 2400, dur: 24, s: S13b },
  ],
  14: [
    { f: 2689, s: S14a },
    { f: 2850, cut: true, s: S14b }, // cut to the door on "mengunci pintu"
  ],
  15: [
    { f: 3024, s: S15a },
    { f: 3140, dur: 24, s: S15b },
  ],
};

// impact kicks: the image offset flips sign every frame, decays to 0 in 7 f.
// Voice from the well (43.2 s), "sekarang giliranku!" (62 s), door lock (99 s), bucket voice (103 s).
const KICKS: [number, number][] = [[43.2, 0.6], [62.0, 0.9], [99.0, 0.5], [103.0, 0.6]];
export const kickAt = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) {
    const n = Math.floor((t - t0) * FPS + 1e-6);
    if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
  }
  return a;
};
export const camAt = (id: number, f: number): Cam => {
  const c = run(CAMS[id], f), a = kickAt(T(f));
  if (!a) return c;
  const d: V3 = [c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]];
  const L = Math.hypot(...d), h = Math.hypot(d[0], d[2]) || 1;
  const m = (3 / 640) * Math.tan((c.fov * Math.PI) / 360) * L * a;
  return { ...c, look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.6 * m, c.look[2] + (d[0] / h) * m], roll: c.roll + a * 0.004 };
};
export const keyEnd = (id: number, f: number) => {
  let e = 0;
  for (const k of CAMS[id]) if (f >= k.f) e = k.f + (k.cut ? 0 : k.dur ?? 24);
  return Math.max(f, e);
};

// ---------------- lens: depth of field + foreground framing ----------------
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
const rianEyes = (): V3 => [-2, D0 + 1.6, 47];
const hutDoor = (): V3 => [-5.5, D0 + 1.4, 50.4];
const wellTop = (): V3 => [3, D0 + 1.2, 47];
export const DOF: Dof[] = [
  { f: 0, cInf: 0 },
  { f: 147, cInf: 5 },
  { f: 287, cInf: 10, focus: rianEyes },
  { f: 433, cInf: 14, focus: rianEyes },
  { f: 591, cInf: 10, focus: rianEyes },
  { f: 737, cInf: 0 },
  { f: 790, cInf: 12, focus: () => [2.0, D0 + 1.7, 45.5] },
  { f: 850, cInf: 0 },
  { f: 981, cInf: 5 },
  { f: 1129, cInf: 10, focus: hutDoor },
  { f: 1296, cInf: 12, focus: wellTop },
  { f: 1444, cInf: 14, focus: hutDoor },
  { f: 1580, cInf: 12, focus: () => [2.0, D0 + 1.7, 45.5] },
  { f: 1725, cInf: 0 },
  { f: 1951, cInf: 8, focus: () => [5, D0 + 1.6, 58] },
  { f: 2236, cInf: 10, focus: wellTop },
  { f: 2689, cInf: 10, focus: hutDoor },
  { f: 3024, cInf: 12, focus: () => [-5.2, D0 + 0.5, 50.6] },
];
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
export const focusAt = (id: number, f: number): V3 => {
  const d = dofAt(f);
  return d.focus ? d.focus(f) : camAt(id, f).look;
};

/** near framing objects: none for Rian — the street cameras are close to houses already;
 *  foreground props here would risk the cut-off-blob trap from the skill. */
export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [];
