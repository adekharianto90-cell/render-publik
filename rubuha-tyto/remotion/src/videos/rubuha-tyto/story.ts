// Timeline "Pak Darso Memasang Rumah Kosong di Tengah Sawah, Tikusnya Hilang Sendiri" (~111 s pra-VO).
// Kamera kata pemicu Bebek V2: rumah kosong/rubuha/lubang/tikus/perangkap/racun/malai/karung ->
// close-up cepat lalu BERHENTI; sawah (lanskap) -> zoom out dari atas; malam disebut -> visual malam
// (karakter hilang, tyto berburu); perbandingan -> padi bagus dulu lalu yang rebah; tyto menyambar ->
// orbit kecil mengikuti sambaran lalu hold. TANPA caption kata kunci, TANPA papan payoff.
export const FPS = 30;
export const TOTAL = 2856; // 95.200 s (VO terkunci) // 111.0 s sementara pra-VO (di-retime dari VO asli)
export const D0 = 0;
export type V3 = [number, number, number];
export const BUND_Y = 0;
export const RUBUHA_AT: V3 = [-2.6, 0, 0.6];
export const RUBUHA_BOX: V3 = [-2.6, 4.6, 0.6];
export const PERCH_AT: V3 = [-2.6, 3.92, 1.55];
export const RUBUHA_W: V3 = [2.7, 0, 1.2];
export const DARSO_AT: V3 = [-0.95, 0, 5.7];
export const LASTRI_AT: V3 = [-2.35, 0, 5.7];
export const WARDI_AT: V3 = [1.55, 0, 5.7];
export const SACK_AT: V3 = [-1.75, 0, 6.25];
export const HERO_RICE: V3 = [-3.45, 0, 3.1];
export const BAD_RICE: V3 = [3.25, 0, 2.9];
export const TRAP_AT: V3 = [2.25, 0, 4.15];
export const B = {
  hook: 0.00, wardiLaugh: 5.78, tikus: 9.56, racun: 16.76, darsoRumah: 23.14,
  rubuha: 26.62, tytoTinggal: 33.80, night: 41.20, nightEnd: 55.38, sambar: 48.76,
  compare: 55.38, payoff: 61.52, tiru: 76.84, rendah: 79.44, sedih: 85.54,
  nasihat: 87.72, close: 92.40,
};
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;
export type Light = "day" | "golden" | "night" | "rain";
export type Crowd = "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number };
const F = (s: number) => Math.round(s * FPS);
export const SHOTS: ShotDef[] = [{ id: 1, a: 0, b: TOTAL, light: "day", crowd: "none", tau: (t) => t }];
export const XFADE: Record<number, number> = {};
export const lightAt = (id: number, f: number): Light => {
  void id;
  if (f >= F(B.night) && f < F(B.nightEnd)) return "night";
  return "day";
};
export const FLASH_AT = F(B.wardiLaugh);
export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => [{ id: shotAt(f).id, alpha: 1 }];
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
const FAST = 10;
const still = (pos: V3, look: V3, fov = 40, roll = 0) => () => dolly(pos, look, 1, { fov, roll });
const orbit = (c: V3, r: number, h: number, a0: number, a1: number, t0: number, t1: number, fov = 42) => (f: number): Shot => {
  const u = clamp01((f / FPS - t0) / Math.max(0.01, t1 - t0));
  const a = ((a0 + (a1 - a0) * glide(u)) * Math.PI) / 180;
  return { pos: [c[0] + Math.sin(a) * r, h, c[2] + Math.cos(a) * r], look: c, fov, roll: 0 };
};
const WIDE = still([-0.4, 4.1, 16.6], [-0.4, 2.3, 1.0], 42);
const RUBUHA_CU = still([-0.7, 4.75, 5.6], [-2.6, 4.55, 0.6], 38);
const SAWAH_TOP = still([0, 14.5, 13.8], [0, 0, 0.9], 48);
const WARDI_CU = still([3.4, 1.75, 9.6], [1.55, 1.05, 5.7], 38);
const DARSO_MS = still([0.1, 1.8, 9.9], [-1.15, 1.05, 5.7], 40);
const TIKUS_CU = still([1.7, 1.25, 8.8], [0.1, 0.35, 4.2], 37);
const MALAI_CU = still([1.7, 1.5, 6.4], [3.25, 0.55, 2.9], 38);
const TRAP_CU = still([3.7, 1.25, 7.8], [2.25, 0.35, 4.15], 38);
const RACUN_CU = still([0.9, 1.15, 8.2], [2.75, 0.4, 4.7], 38);
const LUBANG_CU = still([-1.55, 4.8, 3.9], [-2.6, 4.62, 0.95], 37);
const TIANG_MS = still([-5.6, 3.1, 8.6], [-2.6, 2.7, 0.6], 41);
const TYTO_CU = still([-1.05, 4.4, 5.9], [-2.6, 4.15, 1.55], 37);
const MALAM_WIDE = still([-0.4, 3.9, 15.4], [-0.4, 2.4, 1.0], 42);
const MALAM_TYTO = still([-0.7, 4.35, 6.9], [-2.6, 4.05, 1.55], 38);
const SAMBAR_ORBIT = orbit([-1.4, 2.5, 3.1], 6.4, 3.8, -34, 40, 50.00, 53.31, 40);
const TIKUS_MALAM = still([1.3, 1.0, 7.9], [0.1, 0.35, 4.4], 38);
const BAGUS_CU = still([-5.15, 1.65, 6.7], [-3.45, 0.75, 3.1], 38);
const JELEK_CU = MALAI_CU;
const PANEN_MS = still([-0.4, 1.95, 11.4], [-1.7, 0.95, 5.85], 41);
const KARUNG_ORBIT = orbit([-1.75, 0.55, 6.25], 2.9, 1.7, -50, 55, 67.27, 71.09, 40);
const DARSO_LASTRI = still([-0.5, 1.85, 10.4], [-1.75, 1.0, 5.7], 41);
const RENDAH_CU = still([1.05, 1.7, 5.1], [2.7, 1.32, 1.2], 37);
const RENDAH_CU2 = still([4.35, 1.6, 5.2], [2.7, 1.28, 1.2], 37);
const RENDAH_WIDE = still([0.7, 2.7, 10.6], [1.55, 1.25, 2.6], 42);
const GROUP_MS = still([-0.4, 3.7, 16.4], [-0.4, 2.0, 4.2], 42);
const CAMS: Record<number, Key[]> = {
  1: [
    { f: 0, s: WIDE },
    { f: F(1.33), dur: FAST, s: RUBUHA_CU },
    { f: F(3.73), dur: FAST, s: SAWAH_TOP },
    { f: F(B.wardiLaugh), dur: FAST, s: WARDI_CU },
    { f: F(7.97), dur: FAST, s: DARSO_MS },
    { f: F(B.tikus), dur: FAST, s: TIKUS_CU },
    { f: F(13.20), dur: FAST, s: MALAI_CU },
    { f: F(15.24), dur: FAST, s: SAWAH_TOP },
    { f: F(B.racun), dur: FAST, s: TRAP_CU },
    { f: F(19.68), dur: FAST, s: RACUN_CU },
    { f: F(21.50), dur: FAST, s: WARDI_CU },
    { f: F(B.darsoRumah), dur: FAST, s: DARSO_MS },
    { f: F(25.15), dur: FAST, s: RUBUHA_CU },
    { f: F(B.rubuha), dur: FAST, s: TIANG_MS },
    { f: F(30.30), dur: FAST, s: LUBANG_CU },
    { f: F(32.27), dur: FAST, s: SAWAH_TOP },
    { f: F(B.tytoTinggal), dur: FAST, s: TYTO_CU },
    { f: F(37.41), dur: FAST, s: LUBANG_CU },
    { f: F(39.26), dur: FAST, s: DARSO_MS },
    { f: F(B.night), cut: true, s: MALAM_WIDE },
    { f: F(44.32), dur: FAST, s: MALAM_TYTO },
    { f: F(46.95), dur: FAST, s: TIKUS_MALAM },
    { f: F(B.sambar), dur: FAST, s: MALAM_TYTO },
    { f: F(50.00), dur: FAST, s: SAMBAR_ORBIT },
    { f: F(53.31), dur: FAST, s: MALAM_TYTO },
    { f: F(B.compare), cut: true, s: BAGUS_CU },
    { f: F(58.36), dur: FAST, s: JELEK_CU },
    { f: F(60.12), dur: FAST, s: RUBUHA_CU },
    { f: F(B.payoff), dur: FAST, s: PANEN_MS },
    { f: F(67.27), dur: FAST, s: KARUNG_ORBIT },
    { f: F(71.09), dur: FAST, s: DARSO_LASTRI },
    { f: F(74.16), dur: FAST, s: WARDI_CU },
    { f: F(B.tiru), dur: FAST, s: WARDI_CU },
    { f: F(78.47), dur: FAST, s: RENDAH_WIDE },
    { f: F(B.rendah), dur: FAST, s: RENDAH_CU },
    { f: F(82.38), dur: FAST, s: RENDAH_CU2 },
    { f: F(84.10), dur: FAST, s: JELEK_CU },
    { f: F(B.sedih), dur: FAST, s: WARDI_CU },
    { f: F(B.nasihat), dur: FAST, s: DARSO_MS },
    { f: F(90.53), dur: FAST, s: RUBUHA_CU },
    { f: F(B.close), dur: 16, s: SAWAH_TOP },
    { f: F(93.94), dur: FAST, s: GROUP_MS },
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
  { f: 0, cInf: 5 }, { f: F(1.33), dur: 10, cInf: 11 }, { f: F(B.tikus), dur: 10, cInf: 12 },
  { f: F(B.rubuha), dur: 10, cInf: 10 }, { f: F(B.night), cInf: 6 }, { f: F(50.00), dur: 10, cInf: 10 },
  { f: F(B.compare), cInf: 11 }, { f: F(67.27), dur: 10, cInf: 12 }, { f: F(B.rendah), dur: 10, cInf: 12 },
  { f: F(B.close), dur: 16, cInf: 0 },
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
