// Timeline "Kambing Diikat Bergilir di Bawah Pohon Mangga" (~110 s, belum VO: beat estimasi).
// Kamera kata pemicu: kambing/mangga/rumput/kotoran/kulit batang -> close-up cepat;
// kebun -> zoom out dari atas; kambing keluar kandang -> close-up berjalan; tanpa objek ->
// orbit 90 derajat; malam -> visual malam tanpa karakter; perbandingan -> bagus lalu jelek.
// TANPA papan payoff/diagram, tanpa caption kata kunci.
export const FPS = 30;
export const TOTAL = 2721; // 90.700 s (VO terkunci)
export const D0 = 0;
export type V3 = [number, number, number];
export const PLOT_L = { x0: -7.6, x1: -0.45, z0: -8.5, z1: 5.5 };
export const PLOT_R = { x0: 0.45, x1: 7.6, z0: -8.5, z1: 5.5 };
export const BUND_Y = 0.32;
export const COOP_AT: V3 = [-5.6, 0, 5.9];
export const COOP_FLOOR_Y = 0.95;
export const HERO_TREE: V3 = [-2.2, 0, 1.5];
export const HERO_GOAT: V3 = [-1.15, 0, 2.75];
export const TWIST_TREE: V3 = [2.2, 0, 1.5];
export const TWIST_GOAT: V3 = [3.35, 0, 2.75]; // mundur dari batang: moncong dekat kulit, tidak menembus
export const LASTRI_AT: V3 = [-1.5, BUND_Y, 6.2];
export const SARDI_AT: V3 = [2.1, BUND_Y, 6.2];
export const BASKET_AT: V3 = [-0.55, BUND_Y, 6.25]; // di timur Lastri, jauh dari kaki rampa/jalur kambing
export const TREES_L: [number, number][] = [[-5.6, 1.5], [-2.2, 1.5], [-5.6, -3.4], [-2.2, -3.4], [-3.9, -7.2]];
export const TREES_R: [number, number][] = [[2.2, 1.5], [5.6, 1.5], [2.2, -3.4], [5.6, -3.4], [3.9, -7.2]];
export const B = {
  hookEnd: 4.38, sardiLaugh: 4.58, rotate: 7.16, lastriTalk: 15.36, exit: 18.50,
  graze: 22.48, clean: 25.12, droppings: 31.92, night: 38.98, nightEnd: 44.42,
  compare: 44.42, payoff: 54.20, twist: 66.00, bark: 75.84, wilt: 77.08,
  advice: 83.84, close: 87.90,
};
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;
export type Light = "day" | "golden" | "night";
export type Crowd = "release" | "herocu" | "compare" | "twist" | "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number };
const F = (s: number) => Math.round(s * FPS);
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: F(31.92), light: "day", crowd: "release", tau: (t) => t },
  { id: 2, a: F(31.92), b: F(44.42), light: "day", crowd: "herocu", tau: (t) => t },
  { id: 3, a: F(44.42), b: F(66.00), light: "day", crowd: "compare", tau: (t) => t },
  { id: 4, a: F(66.00), b: TOTAL, light: "day", crowd: "twist", tau: (t) => t },
];
export const XFADE: Record<number, number> = { 3: 8, 4: 8 };
export const lightAt = (id: number, f: number): Light =>
  f >= F(B.night) && f < F(B.nightEnd) ? "night" : SHOTS[id - 1].light;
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
const WIDE = still([-0.7, 3.1, 15.6], [-1.1, 1.0, -1.2], 47);
const GOAT_CU = still([2.6, 2.0, 8.6], [-1.3, 0.7, 2.6], 38);
const MANGO_CU = still([0.9, 3.1, 7.6], [-2.3, 2.7, 1.4], 38);
const SARDI_CU = still([4.0, 1.7, 9.7], [2.1, 1.05, 5.6], 38);
const LASTRI_MS = still([-0.15, 1.6, 10.7], [-1.95, 0.95, 5.3], 40);
const KEBUN_TOP = still([0, 16.5, 10.5], [0, 0, -1.8], 50);
const KEBUN_TOP_LO = still([0, 11.5, 13.0], [0, 0, -0.6], 48);
const COOP_CU = still([-0.6, 2.4, 11.2], [-5.2, 1.2, 5.8], 40);
const EXIT_CU = still([-0.4, 2.2, 11.6], [-3.8, 0.7, 5.4], 38);
const WALK_CU = still([1.4, 2.4, 10.2], [-2.6, 0.6, 3.6], 38);
const RUMPUT_CU = still([2.2, 1.6, 7.6], [-1.35, 0.45, 2.9], 36);
const BERSIH_CU = still([1.9, 3.4, 8.6], [-2.2, 0.15, 1.5], 40);
const KOTORAN_ORBIT = orbit([-2.65, 0.15, 2.95], 2.3, 1.15, -50, 70, 31.92, 35.45, 40);
const MANGO_BAGUS_CU = still([1.2, 3.3, 8.2], [-2.6, 2.6, 0.8], 40);
const MANGO_JELEK_CU = still([-1.2, 3.0, 8.2], [2.6, 2.3, 0.8], 40);
const BASKET_ORBIT = orbit([-0.55, 0.75, 6.25], 1.9, 1.5, -55, 65, 54.20, 58.13, 40);
const KULIT_CU = still([7.2, 1.6, 3.2], [2.7, 0.9, 1.9], 37);
const MERANA_CU = still([-0.6, 3.2, 8.8], [2.3, 2.4, 1.2], 40);
const CAMS: Record<number, Key[]> = {
  1: [
    { f: 0, s: WIDE },
    { f: F(0.44), dur: FAST, s: GOAT_CU },
    { f: F(2.19), dur: FAST, s: MANGO_CU },
    { f: F(4.58), dur: FAST, s: SARDI_CU },
    { f: F(7.16), dur: 16, s: KEBUN_TOP },
    { f: F(11.77), dur: FAST, s: GOAT_CU },
    { f: F(15.36), dur: FAST, s: LASTRI_MS },
    { f: F(18.50), dur: FAST, s: COOP_CU },
    { f: F(19.74), dur: FAST, s: EXIT_CU },
    { f: F(21.24), dur: FAST, s: WALK_CU },
    { f: F(22.48), dur: FAST, s: RUMPUT_CU },
    { f: F(23.80), dur: FAST, s: GOAT_CU },
    { f: F(25.12), dur: 14, s: BERSIH_CU },
    { f: F(29.09), orbit: true, s: orbit([LASTRI_AT[0], 1.05, LASTRI_AT[2]], 5.2, 1.9, 0, 90, 29.09, 31.92, 40) },
  ],
  2: [
    { f: F(31.92), s: KOTORAN_ORBIT },
    { f: F(35.45), dur: FAST, s: GOAT_CU },
    { f: F(38.98), dur: FAST, s: COOP_CU },
    { f: F(41.70), orbit: true, s: orbit([0, 0.9, 0.5], 14.5, 4.8, 0, 42, 41.70, 44.42, 47) },
  ],
  3: [
    { f: F(44.42), s: MANGO_BAGUS_CU },
    { f: F(48.87), dur: FAST, s: MANGO_JELEK_CU },
    { f: F(51.53), dur: FAST, s: SARDI_CU },
    { f: F(54.20), dur: 10, s: BASKET_ORBIT },
    { f: F(58.13), dur: FAST, s: MANGO_BAGUS_CU },
    { f: F(61.58), dur: 14, s: KEBUN_TOP_LO },
    { f: F(64.03), orbit: true, s: orbit([SARDI_AT[0], 1.05, SARDI_AT[2]], 5.2, 1.9, 0, 90, 64.03, 66.00, 40) },
  ],
  4: [
    { f: F(66.00), s: SARDI_CU },
    { f: F(70.22), dur: FAST, s: KULIT_CU },
    { f: F(75.84), dur: 10, s: KULIT_CU },
    { f: F(76.55), dur: FAST, s: MERANA_CU },
    { f: F(77.08), dur: FAST, s: SARDI_CU },
    { f: F(80.46), dur: FAST, s: MERANA_CU },
    { f: F(83.84), dur: FAST, s: LASTRI_MS },
    { f: F(86.28), dur: FAST, s: GOAT_CU },
    { f: F(87.90), dur: 14, s: KEBUN_TOP_LO },
    { f: F(89.65), dur: FAST, s: LASTRI_MS },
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
  { f: 0, cInf: 6 }, { f: F(0.44), dur: 12, cInf: 10 }, { f: F(7.16), dur: 16, cInf: 0 },
  { f: F(18.50), dur: 12, cInf: 10 }, { f: F(22.48), dur: 12, cInf: 12 }, { f: F(31.92), dur: 10, cInf: 12 },
  { f: F(38.98), dur: 12, cInf: 6 }, { f: F(44.42), dur: 10, cInf: 11 }, { f: F(54.20), dur: 10, cInf: 12 },
  { f: F(70.22), dur: 10, cInf: 12 }, { f: F(87.90), dur: 14, cInf: 0 },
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
