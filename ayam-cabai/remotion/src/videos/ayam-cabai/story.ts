// Timeline "Ayam Dilepas di Kebun Cabai" (~110 s, belum ada VO: beat adalah estimasi naskah).
// Kamera kata pemicu (aturan pengguna 12 Des): ayam/cabai/ulat/telur -> close-up cepat;
// kebun -> zoom out dari atas; ayam keluar kandang -> close-up berjalan; tanpa objek ->
// orbit menyamping 90 derajat; malam -> visual malam tanpa karakter; perbandingan ->
// close-up yang bagus lalu pindah ke yang jelek. TANPA papan payoff/diagram, tanpa caption kata kunci.
export const FPS = 30;
export const TOTAL = 2746; // 91.533 s (VO terkunci)
export const D0 = 0;
export type V3 = [number, number, number];
export const PLOT_L = { x0: -7.6, x1: -0.45, z0: -8.5, z1: 5.5 }; // Wiryo
export const PLOT_R = { x0: 0.45, x1: 7.6, z0: -8.5, z1: 5.5 };  // Joyo
export const BUND_Y = 0.32;
export const COOP_AT: V3 = [-3.15, BUND_Y, 6.15];
export const HERO_CHICKEN: V3 = [-2.35, 0.18, 2.3];
export const WIRYO_AT: V3 = [-1.5, BUND_Y, 6.2];
export const JOYO_AT: V3 = [2.1, BUND_Y, 6.2];
export const EGG_BASKET_AT: V3 = [-1.85, BUND_Y, 6.25];
export const B = {
  hookEnd: 3.46, release: 13.20, joyoLaugh: 21.80, heroEat: 24.84, night: 36.36,
  compare: 42.42, eggs: 60.18, twist: 69.74, peckRed: 78.48, joyoCry: 80.60, close: 84.32,
};
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;
export type Light = "day" | "golden" | "night";
export type Crowd = "release" | "herocu" | "compare" | "twist" | "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number };
const F = (s: number) => Math.round(s * FPS);
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: F(24.84), light: "day", crowd: "release", tau: (t) => t },
  { id: 2, a: F(24.84), b: F(36.36), light: "day", crowd: "herocu", tau: (t) => t },
  { id: 3, a: F(36.36), b: F(69.74), light: "day", crowd: "compare", tau: (t) => t },
  { id: 4, a: F(69.74), b: TOTAL, light: "day", crowd: "twist", tau: (t) => t },
];
export const XFADE: Record<number, number> = { 3: 8, 4: 8 };
export const lightAt = (id: number, f: number): Light =>
  f >= F(B.night) && f < F(42.12) ? "night" : SHOTS[id - 1].light;
export const FLASH_AT = F(B.hookEnd);
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};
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
    cur = k.cut ? full(k.s(f)) : mix(cur, full(k.s(f)), glide((f - k.f) / (k.orbit ? 12 : k.dur ?? 24)));
  }
  return cur;
};
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });
const FAST = 12;
const still = (pos: V3, look: V3, fov = 40, roll = 0) => () => dolly(pos, look, 1, { fov, roll });
const orbit = (c: V3, r: number, h: number, a0: number, a1: number, t0: number, t1: number, fov = 42) => (f: number): Shot => {
  const u = clamp01((f / FPS - t0) / Math.max(0.01, t1 - t0));
  const a = ((a0 + (a1 - a0) * glide(u)) * Math.PI) / 180;
  return { pos: [c[0] + Math.sin(a) * r, h, c[2] + Math.cos(a) * r], look: c, fov, roll: 0 };
};
const WIDE = still([-0.7, 2.9, 15.2], [-1.1, 0.75, -1.2], 47);
const KEBUN_TOP = still([0, 15.5, 10.0], [0, 0, -1.8], 50);
const KEBUN_TOP_LO = still([0, 10.5, 12.5], [0, 0, -0.6], 48);
const COOP_CU = still([-3.15, 1.7, 0.4], [-3.15, 0.8, 5.9], 40);
const EXIT_CU = still([1.6, 2.7, 11.2], [-2.7, 0.5, 5.5], 38);
const WALK_CU = still([-0.4, 3.1, 10.8], [-3.1, 0.4, 4.5], 38);
const CABAI_CU = still([-6.7, 2.55, 7.0], [-4.0, 0.85, 1.1], 38);
const FLOCK_CU = still([-6.9, 2.7, 7.6], [-3.6, 0.45, 1.6], 38);
const HERO_CU = still([-2.2, 2.95, 7.15], [-2.2, 0.35, 2.4], 38);
const ULAT_CU = still([-1.67, 2.75, 6.0], [-1.9, 0.3, 2.6], 36);
const JOYO_CU = still([4.0, 1.7, 9.7], [2.1, 1.05, 5.6], 38);
const WIRYO_MS = still([-0.15, 1.6, 10.7], [-1.95, 0.95, 5.3], 40);
const CABAI_BAGUS_CU = still([-6.7, 2.3, 6.6], [-4.05, 0.85, 0.9], 38);
const CABAI_JELEK_CU = still([6.7, 2.1, 6.6], [4.05, 0.65, 0.9], 38);
const EGG_ORBIT = orbit([-1.85, 0.62, 6.25], 1.7, 1.35, -55, 65, 60.18, 62.81, 40);
const MERAH_CU = still([5.6, 2.0, 8.6], [3.3, 0.6, 2.9], 38);
const MERAH_XCU = still([5.2, 1.6, 7.2], [3.3, 0.55, 2.95], 36);
const CAMS: Record<number, Key[]> = {
  1: [
    { f: 0, s: WIDE },
    { f: F(0.41), dur: FAST, s: COOP_CU },
    { f: F(2.04), dur: FAST, s: CABAI_CU },
    { f: F(3.65), orbit: true, s: orbit([-0.2, 1.0, 5.9], 9.5, 2.7, 0, 55, 3.65, 5.97, 44) },
    { f: F(5.97), dur: 16, s: KEBUN_TOP },
    { f: F(8.86), dur: FAST, s: CABAI_CU },
    { f: F(11.27), dur: FAST, s: COOP_CU },
    { f: F(13.20), dur: FAST, s: EXIT_CU },
    { f: F(17.11), dur: FAST, s: WALK_CU },
    { f: F(20.24), dur: 14, s: KEBUN_TOP_LO },
    { f: F(21.80), dur: FAST, s: JOYO_CU },
    { f: F(22.52), dur: 10, s: FLOCK_CU },
    { f: F(22.81), dur: 10, s: JOYO_CU },
    { f: F(23.18), dur: FAST, s: WIRYO_MS },
    { f: F(23.54), dur: 10, s: FLOCK_CU },
    { f: F(23.97), dur: FAST, s: CABAI_CU },
    { f: F(24.33), orbit: true, s: orbit([WIRYO_AT[0], 1.05, WIRYO_AT[2]], 5.2, 1.9, 0, 90, 36.5, 40.0, 40) },
  ],
  2: [
    { f: F(24.84), s: HERO_CU },
    { f: F(26.67), dur: FAST, s: ULAT_CU },
    { f: F(28.24), dur: FAST, s: HERO_CU },
    { f: F(30.08), dur: FAST, s: ULAT_CU },
    { f: F(31.91), dur: FAST, s: CABAI_CU },
    { f: F(33.48), dur: FAST, s: FLOCK_CU },
    { f: F(34.79), orbit: true, s: orbit([WIRYO_AT[0], 1.05, WIRYO_AT[2]], 5.2, 1.9, 0, 90, 59.0, 62.0, 40) },
  ],
  3: [
    { f: F(36.36), s: COOP_CU },
    { f: F(38.58), orbit: true, s: orbit([0, 0.7, 0.5], 14.5, 4.6, 0, 42, 38.58, 42.12, 47) },
    { f: F(42.12), dur: 10, s: CABAI_BAGUS_CU },
    { f: F(49.33), dur: FAST, s: CABAI_JELEK_CU },
    { f: F(55.25), dur: FAST, s: JOYO_CU },
    { f: F(60.18), dur: 10, s: EGG_ORBIT },
    { f: F(62.81), dur: FAST, s: FLOCK_CU },
    { f: F(65.56), orbit: true, s: orbit([JOYO_AT[0], 1.05, JOYO_AT[2]], 5.2, 1.9, 0, 90, 82.5, 86.0, 40) },
  ],
  4: [
    { f: F(69.74), s: JOYO_CU },
    { f: F(73.02), dur: FAST, s: MERAH_CU },
    { f: F(76.30), dur: 10, s: MERAH_XCU },
    { f: F(78.48), dur: 10, s: JOYO_CU },
    { f: F(79.89), dur: FAST, s: MERAH_CU },
    { f: F(81.40), dur: 10, s: MERAH_XCU },
    { f: F(82.46), dur: FAST, s: JOYO_CU },
    { f: F(84.32), dur: FAST, s: WIRYO_MS },
    { f: F(87.93), dur: 14, s: KEBUN_TOP_LO },
    { f: F(90.33), dur: 10, s: FLOCK_CU },
  ],
};
export const camAt = (id: number, f: number): Cam => run(CAMS[id], f);
export const keyEnd = (id: number, f: number) => {
  let e = 0;
  for (const k of CAMS[id]) if (f >= k.f) e = k.f + (k.cut ? 0 : k.dur ?? 24);
  return Math.max(f, e);
};
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
export const DOF: Dof[] = [
  { f: 0, cInf: 6 }, { f: F(0.41), dur: 12, cInf: 10 }, { f: F(5.97), dur: 16, cInf: 0 },
  { f: F(13.20), dur: 12, cInf: 10 }, { f: F(21.80), dur: 12, cInf: 10 }, { f: F(24.84), cInf: 14 },
  { f: F(36.36), cInf: 6 }, { f: F(42.12), dur: 10, cInf: 11 }, { f: F(60.18), dur: 10, cInf: 12 },
  { f: F(69.74), cInf: 11 }, { f: F(87.93), dur: 14, cInf: 0 },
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
