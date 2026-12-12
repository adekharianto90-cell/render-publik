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
/** user rule 12 Des 17:13: "saat malam visual langsung berganti ke malam" — night from the word
 *  "Malamnya" (33.20 s) until the reveal cut at 40.16 s, then straight back to day. */
export const lightAt = (id: number, f: number): Light =>
  f >= F(33.2) && f < F(40.16) ? "night" : SHOTS[id - 1].light;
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
type Key = { f: number; dur?: number; cut?: boolean; orbit?: boolean; s: (f: number) => Shot };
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
    cur = k.cut ? full(k.s(f)) : mix(cur, full(k.s(f)), glide((f - k.f) / (k.orbit ? 12 : k.dur ?? 24))); // orbit: snap onto the orbit path in 12f, then follow it exactly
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

// ---- camera grammar (user rules 12 Des 2026 17:13-17:14, locked to words.json onsets) ----
// "bebek" -> fast move to duck close-up; "sawah" -> fast zoom-out to the paddy from above;
// "keong" -> fast move to snail close-up; ducks leaving the coop -> close-up of ducks walking;
// no object named -> camera orbits 90 degrees sideways around the character; night word ->
// night visual; grown rice compared -> close-up good rice, then move to the bad rice;
// "telur" -> close-up orbiting the eggs in the basket. Fast moves: 10-14 frames, starting on
// the word onset (no slow push-in; pushK drift kept near zero).
const FAST = 12; // frames for a word-triggered move (0.4 s)
const still = (pos: V3, look: V3, fov = 40, roll = 0) => () => dolly(pos, look, 1, { fov, roll });
/** sideways orbit around a centre: angle a0->a1 (deg, 0 = camera south of centre looking north,
 *  +90 = camera east looking west) across [t0, t1] seconds. */
const orbit = (c: V3, r: number, h: number, a0: number, a1: number, t0: number, t1: number, fov = 42) => (f: number): Shot => {
  const u = clamp01((f / FPS - t0) / Math.max(0.01, t1 - t0));
  const a = ((a0 + (a1 - a0) * glide(u)) * Math.PI) / 180;
  return { pos: [c[0] + Math.sin(a) * r, h, c[2] + Math.cos(a) * r], look: c, fov, roll: 0 };
};

const WIDE = still([0.6, 3.4, 16.5], [-0.4, 0.7, -1.5], 47);
const SAWAH_TOP = still([0, 15.5, 10.0], [0, 0, -1.8], 50);          // "sawah": zoom out, paddy from above
const SAWAH_TOP_LO = still([0, 10.5, 12.5], [0, 0, -0.6], 48);
const COOP_CU = still([-3.15, 1.2, 1.7], [-3.15, 0.72, 5.9], 40);     // ducks at the coop gate
const EXIT_CU = still([-7.7, 1.65, 1.7], [-3.0, 0.5, 5.0], 38);    // ducks walking out down the ramp
const WALK_CU = still([-6.9, 1.35, 2.5], [-3.05, 0.45, 4.95], 38);       // tighter on the walking ducks
const RICE_YOUNG_CU = still([-5.5, 1.25, 5.6], [-4.15, 0.35, 1.7], 38);
const DUCK_PLOT_CU = still([-5.9, 1.15, 6.3], [-3.55, 0.32, 1.8], 38); // flock in Slamet's plot
const DUCK_CU = still([-4.45, 0.95, 5.3], [-2.05, 0.3, 2.4], 38);     // hero duck (shot 2)
const SNAIL_CU = still([-3.05, 0.72, 4.55], [-1.78, 0.16, 2.58], 36); // hero snail fills frame, duck behind
const KARSO_CU = still([4.0, 1.7, 9.7], [2.1, 1.05, 5.6], 38);
const SLAMET_MS = still([-0.15, 1.6, 10.7], [-1.95, 0.95, 5.3], 40);
const PADI_BAGUS_CU = still([-5.7, 1.45, 5.7], [-4.05, 0.55, 1.15], 38); // grown lush rice (Slamet)
const PADI_JELEK_CU = still([5.7, 1.45, 5.7], [4.05, 0.5, 1.15], 38);    // patchy eaten rice (Karso)
const EGG_ORBIT = orbit([-1.85, 0.55, 6.25], 1.7, 1.25, -55, 65, 66.0, 67.64, 40); // "telur": orbit the basket
const DIAGRAM = still([0.7, 3.05, 7.2], [DIAGRAM_AT[0], 3.05, DIAGRAM_AT[2]], 44);
const DIAG_SNAIL = still([2.0, 2.15, 2.6], [1.62, 2.1, -1.5], 40);
const DIAG_LINE = still([0.7, 1.55, 3.4], [0.7, 1.5, -1.5], 42);
const DIAG_RICE = still([-0.7, 3.3, 3.2], [-0.55, 3.25, -1.5], 40);
const TWIST = still([5.7, 1.95, 13.6], [2.85, 1.0, 4.3], 40);
const BULIR_CU = still([4.7, 1.3, 7.7], [3.35, 0.72, 3.1], 38);       // ducks pecking flowering panicles
const BULIR_XCU = still([4.35, 1.05, 6.2], [3.3, 0.78, 3.0], 36);

const CAMS: Record<number, Key[]> = {
  1: [
    { f: 0, s: WIDE },
    { f: F(0.34), dur: FAST, s: COOP_CU },                       // "bebeknya" -> duck CU at coop gate
    { f: F(2.04), dur: FAST, s: RICE_YOUNG_CU },                 // "padinya" -> young rice CU
    { f: F(3.28), orbit: true, s: orbit([-0.2, 1.0, 5.9], 9.5, 2.7, 0, 55, 3.28, 5.5, 44) }, // no object: orbit characters
    { f: F(5.5), dur: 16, s: SAWAH_TOP },                        // "Sawah" -> zoom out from above
    { f: F(8.34), dur: FAST, s: RICE_YOUNG_CU },                 // "Bibitnya... airnya bening"
    { f: F(11.6), dur: FAST, s: COOP_CU },                       // "membuka pintu kandang"
    { f: F(12.5), dur: FAST, s: EXIT_CU },                       // ducks leave coop: CU walking to paddy
    { f: F(14.92), dur: FAST, s: WALK_CU },                      // "Dua puluh bebek berjalan"
    { f: F(16.56), dur: 14, s: SAWAH_TOP_LO },                   // "masuk ke sawah" -> zoom out above
    { f: F(17.02), dur: FAST, s: KARSO_CU },                     // Karso laughing
    { f: F(22.1), dur: 10, s: DUCK_PLOT_CU },                    // "dikasih bebek" -> duck CU
    { f: F(23.3), dur: 10, s: KARSO_CU },
    { f: F(25.94), dur: FAST, s: SLAMET_MS },                    // Slamet answers
    { f: F(27.42), dur: 10, s: DUCK_PLOT_CU },                   // "bebeknya tahu makanannya"
    { f: F(28.64), dur: FAST, s: KARSO_CU },                     // Karso sows snail poison
    { f: F(30.0), dur: FAST, s: SNAIL_CU },                      // "obat keong" -> snail CU
    { f: F(33.2), orbit: true, s: orbit([0, 0.7, 0.5], 14.5, 4.6, 0, 42, 33.2, 36.96, 47) }, // "Malamnya" -> night orbit
    { f: F(34.26), dur: FAST, s: COOP_CU },                 // night: "bebek Slamet" CU (night light)
    { f: F(37.64), dur: 14, s: SAWAH_TOP_LO },                   // night: "sawah... kolam bebek" from above
    { f: F(39.34), dur: 10, s: COOP_CU },                   // night duck CU to the reveal cut
  ],
  2: [
    { f: F(40.16), s: DUCK_CU },                                 // reveal: hero duck CU (day again)
    { f: F(43.6), dur: FAST, s: SNAIL_CU },                      // "yang habis keongnya" -> snail CU
    { f: F(45.68), dur: FAST, s: DUCK_CU },                      // "Bebek-bebek mematuk keong mas"
    { f: F(48.88), dur: FAST, s: RICE_YOUNG_CU },                // "memakan gulma di antara rumpun"
  ],
  3: [
    { f: F(52.72), dur: FAST, s: PADI_BAGUS_CU },                // grown rice: "98 berdiri utuh" good rice CU
    { f: F(56.18), dur: FAST, s: PADI_JELEK_CU },                // comparison: "Sawah Karso bolong-bolong" bad rice
    { f: F(61.94), dur: FAST, s: KARSO_CU },                     // "tidak membeli obat keong"
    { f: F(66.0), dur: 10, s: EGG_ORBIT },                       // "telur bebek" -> orbit eggs in basket
    { f: F(67.64), dur: FAST, s: DUCK_PLOT_CU },                 // "bebek tidak doyan daun padi"
    { f: F(70.54), orbit: true, s: orbit([KARSO_AT[0], 1.05, KARSO_AT[2]], 5.2, 1.9, 0, 90, 70.54, 72.94, 40) }, // no object: 90 deg orbit Karso
  ],
  4: [
    { f: F(72.94), s: DIAGRAM },                                 // "Bebek itu penjaga sawah" (board duck)
    { f: F(76.1), dur: FAST, s: DIAG_SNAIL },                    // "Keong mas" -> board snail CU
    { f: F(78.72), dur: FAST, s: DIAG_LINE },                    // "Kotorannya jadi pupuk" rule lines
    { f: F(84.66), dur: FAST, s: DIAG_RICE },                    // "Batang padi lebih kuat" board rice CU
    { f: F(86.44), orbit: true, s: orbit([DIAGRAM_AT[0], 2.6, DIAGRAM_AT[2]], 8.6, 3.1, 0, 90, 86.44, 89.8, 44) }, // no object: 90 deg orbit
    { f: F(89.8), dur: FAST, s: DIAGRAM },                       // "Dosisnya 15 sampai 30"
    { f: F(96.24), dur: FAST, s: DIAG_LINE },                    // "sebelum bulir padi terbentuk" red line
  ],
  5: [
    { f: F(99.76), s: KARSO_CU },                                // "Karso akhirnya meniru"
    { f: F(102.54), dur: FAST, s: BULIR_CU },                    // "melepas bebeknya" -> ducks in flowering rice
    { f: F(104.2), dur: 10, s: BULIR_XCU },                      // "sedang berbunga" panicle CU
    { f: F(104.88), dur: 10, s: KARSO_CU },                      // Karso shock
    { f: F(106.84), dur: FAST, s: BULIR_CU },                    // "Bebek yang lapar"
    { f: F(109.42), dur: 10, s: BULIR_XCU },                     // "Bulir muda dipatuk"
    { f: F(113.08), orbit: true, s: orbit([KARSO_AT[0], 1.05, KARSO_AT[2]], 5.6, 2.0, 0, 90, 113.08, 117.12, 42) }, // 90 deg orbit Karso
    { f: F(117.12), dur: 14, s: SAWAH_TOP_LO },                  // "Sawahmu dijaga obat" zoom out above
    { f: F(119.0), dur: 10, s: DUCK_PLOT_CU },                   // "...atau dijaga bebek" final duck CU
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
  { f: 0, cInf: 6 },
  { f: F(0.34), dur: 12, cInf: 10 },
  { f: F(5.5), dur: 16, cInf: 0 },
  { f: F(12.5), dur: 12, cInf: 10 },
  { f: F(17.02), dur: 12, cInf: 10 },
  { f: F(33.2), dur: 14, cInf: 6 },
  { f: F(40.16), cInf: 14 },
  { f: F(52.72), dur: 12, cInf: 11 },
  { f: F(66.0), dur: 10, cInf: 12 },
  { f: F(72.94), cInf: 0 },
  { f: F(99.76), cInf: 11 },
  { f: F(117.12), dur: 14, cInf: 0 },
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
