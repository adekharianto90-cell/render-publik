// Timeline of the bebek sawah short. Beat times LOCKED to voice/words.json onsets (12 Des 2026):
// VO multi-suara 119.32 s (Bodi narator, Charon=Slamet, Puck=Karso), TOTAL 3580 frame.
// Camera grammar inherited from benih-padi: slow push-ins, smootherstep glides, hard cuts on
// big reframes, no hand-held float.
export const FPS = 30;
export const TOTAL = 3580; // 119.333 s, ceil(119.317*30)
export const D0 = 0;
export type V3 = [number, number, number];

// ---- world layout (shared with build.ts / cast.ts / world.ts) ----
// Two paddy plots side by side: Slamet left, Karso right, centre bund (pematang) between.
export const PLOT_L = { x0: -7.6, x1: -0.45, z0: -8.5, z1: 5.5 }; // Slamet
export const PLOT_R = { x0: 0.45, x1: 7.6, z0: -8.5, z1: 5.5 };  // Karso
export const BUND_Y = 0.32;                                        // bund top height
export const COOP_AT: V3 = [-3.15, BUND_Y, 6.15];                   // duck coop on the front bund
export const HERO_DUCK: V3 = [-2.25, 0, 2.25];                       // close-up duck eating a snail
export const SLAMET_AT: V3 = [-1.5, BUND_Y, 5.95];                // by the coop gate
export const KARSO_AT: V3 = [2.1, BUND_Y, 5.95];                   // laughing on his front bund
export const DIAGRAM_AT: V3 = [0.7, 3.05, -1.5];

// ---- beat estimates (seconds) ----
export const B = {
  hookEnd: 3.1,        // after "Nanti padinya habis." -> white flash
  release: 18.5,       // ducks walk out (world t0 = release-6 = 12.5 "membuka pintu kandang")
  karsoLaugh: 23.2,    // cast laugh starts karsoLaugh-4 = 19.2 ("tertawa sampai memegang perut")
  reveal: 43.6,        // "yang habis keongnya"
  payoff: 54.5,        // "98 berdiri utuh"
  doubleLine: [67.64, 72.94] as const,
  explain: 72.94,      // diagram "Bebek itu penjaga sawah"
  dose: 89.8,          // "Dosisnya 15 sampai 30"
  twist: 99.76,        // "Karso akhirnya meniru"
  peck: 105.44,        // Karso shock "kok bulirnya yang dipatuki"
  close: 117.12,       // closing question
};

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;

// ---------------- shots ----------------
export type Light = "day" | "golden" | "night";
export type Crowd = "release" | "duckcu" | "plots" | "diagram" | "twist" | "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number };
const F = (s: number) => Math.round(s * FPS);
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: F(40.16), light: "day", crowd: "release", tau: (t) => t },
  { id: 2, a: F(40.16), b: F(52.7), light: "day", crowd: "duckcu", tau: (t) => t },
  { id: 3, a: F(52.7), b: F(72.94), light: "day", crowd: "plots", tau: (t) => t },
  { id: 4, a: F(72.94), b: F(99.76), light: "day", crowd: "diagram", tau: (t) => t },
  { id: 5, a: F(99.76), b: TOTAL, light: "day", crowd: "twist", tau: (t) => t },
];
export const XFADE: Record<number, number> = { 4: 8, 5: 8 };
export const FLASH_AT = F(B.hookEnd);

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- camera (machinery inherited from benih-padi) ----------------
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
const pushK = (f: number, f0: number, rate: number, punch = 0, n = 35) => {
  const x = Math.max(0, f - f0);
  let s = rate * x;
  if (punch > rate) for (let i = 0; i < Math.min(x, n); i++) s += (punch - rate) * Math.max(0, Math.min(1, (i + 0.5) / 8, (n - i - 0.5) / 8));
  return Math.exp(-s);
};
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });

// shot 1: wide paddy hook -> MS Slamet + coop as ducks enter -> Karso laughing
const S1a = (f: number) => dolly([0.6, 3.4, 16.5], [-0.4, 0.7, -1.5], pushK(f, 0, 0.00035), { fov: 47 });
const S1b = (f: number) => dolly([0.9, 1.75, 12.9], [-2.2, 0.95, 3.6], pushK(f, F(12.5), 0.00035), { fov: 40 });
const S1c = (f: number) => dolly([4.0, 1.7, 9.7], [2.1, 1.05, 5.6], pushK(f, F(B.karsoLaugh), 0.00035), { fov: 38, roll: -0.03 });
// shot 2: CU hero duck pecking snail -> wider left plot full of ducks
const S2a = (f: number) => dolly([-4.45, 0.95, 5.3], [-2.05, 0.3, 2.4], pushK(f, F(40.16), 0.00035), { fov: 38 });
const S2b = (f: number) => dolly([-3.4, 2.9, 11.5], [-3.9, 0.35, -0.5], pushK(f, F(48.6), 0.00035), { fov: 42 });
// shot 3: both plots wide -> lush left CU (punch) -> patchy right CU -> wide double line
const S3a = (f: number) => dolly([0, 2.6, 14.0], [0, 0.95, -0.6], pushK(f, F(52.7), 0.00035), { fov: 46 });
const S3b = (f: number) => dolly([-3.7, 2.2, 9.6], [-4.0, 0.5, 0.5], pushK(f, F(54.5), 0.00035), { fov: 40 });
const S3c = (f: number) => dolly([3.7, 2.2, 9.6], [4.0, 0.5, 0.5], pushK(f, F(59.6), 0.00035), { fov: 40, roll: 0.03 });
const S3d = (f: number) => dolly([0, 3.2, 14.0], [0, 0.65, 0.5], pushK(f, F(B.doubleLine[0]), 0.00035), { fov: 45 });
// shot 4: diagram board straight on
const S4a = (f: number) => dolly([0.7, 3.05, 7.2], [DIAGRAM_AT[0], 3.05, DIAGRAM_AT[2]], pushK(f, F(72.94), 0.00035), { fov: 44 });
const S4b = (f: number) => dolly([0.35, 3.0, 6.8], [DIAGRAM_AT[0] - 0.2, 3.03, DIAGRAM_AT[2]], pushK(f, F(89.8), 0.00035), { fov: 44, roll: -0.025 });
// shot 5: Karso + flowering plot ducks pecking grains -> closing wide Slamet + ducks
const S5a = (f: number) => dolly([5.7, 1.95, 13.6], [2.85, 1.0, 4.3], pushK(f, F(99.76), 0.00035), { fov: 40 });
const S5b = (f: number) => dolly([-0.8, 3.1, 15.5], [-1.8, 0.8, 0.5], pushK(f, F(B.close), 0.00035), { fov: 46 });

const CAMS: Record<number, Key[]> = {
  1: [
    { f: 0, s: S1a },
    { f: F(12.5), dur: 16, s: S1b },
    { f: F(19.0), cut: true, s: S1c },
    { f: F(25.9), cut: true, s: S1b },
    { f: F(28.6), dur: 15, s: S1a },
  ],
  2: [
    { f: F(40.16), s: S2a },
    { f: F(48.6), dur: 16, s: S2b },
  ],
  3: [
    { f: F(52.7), s: S3a },
    { f: F(54.5), dur: 15, s: S3b },
    { f: F(59.6), dur: 15, s: S3c },
    { f: F(B.doubleLine[0]), dur: 15, s: S3d },
  ],
  4: [
    { f: F(72.94), s: S4a },
    { f: F(89.8), dur: 18, s: S4b },
  ],
  5: [
    { f: F(99.76), s: S5a },
    { f: F(B.close), dur: 18, s: S5b },
  ],
};

export const camAt = (id: number, f: number): Cam => run(CAMS[id], f);
export const keyEnd = (id: number, f: number) => {
  let e = 0;
  for (const k of CAMS[id]) if (f >= k.f) e = k.f + (k.cut ? 0 : k.dur ?? 24);
  return Math.max(f, e);
};

// ---------------- lens ----------------
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
export const DOF: Dof[] = [
  { f: 0, cInf: 0 },
  { f: F(12.5), dur: 16, cInf: 10, focus: () => [-1.9, 0.9, 4.8] },
  { f: F(19.0), cInf: 10, focus: () => [KARSO_AT[0], 1.35, KARSO_AT[2]] },
  { f: F(40.16), cInf: 14, focus: () => [HERO_DUCK[0], 0.3, HERO_DUCK[2]] },
  { f: F(48.6), dur: 16, cInf: 8, focus: () => [-3.9, 0.4, 0] },
  { f: F(52.7), cInf: 8, focus: () => [0, 0.5, 0] },
  { f: F(54.5), dur: 15, cInf: 11, focus: () => [-4.0, 0.5, 0.5] },
  { f: F(59.6), dur: 15, cInf: 11, focus: () => [4.0, 0.5, 0.5] },
  { f: F(B.doubleLine[0]), dur: 15, cInf: 6, focus: () => [0, 0.7, 0.5] },
  { f: F(72.94), cInf: 0 },
  { f: F(99.76), cInf: 11, focus: () => [3.7, 0.9, 2.6] },
  { f: F(B.close), dur: 18, cInf: 0 },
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

export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [];
