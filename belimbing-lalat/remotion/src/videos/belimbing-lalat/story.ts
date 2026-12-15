// Timeline "Pak Tono Menggantung Botol Kosong di Pohon Belimbing" (~110 s, belum VO: beat estimasi
// dari SCRIPT.md, dirapatkan 118 -> 110 dtk; struktur B mudah di-retime setelah VO).
// Kamera kata pemicu: botol/belimbing/ulat/semprotan/kapas/petrogenol/bau/lalat -> close-up cepat;
// lalat masuk botol -> orbit botol; hujan -> visual hujan sungguhan; malam -> visual malam tanpa
// karakter; perbandingan -> bagus lalu jelek; penutup -> zoom out pekarangan dari atas.
// TANPA papan payoff/diagram, tanpa caption kata kunci (subtitle mengalir ditambah setelah VO).
export const FPS = 30;
export const TOTAL = 2876; // 95.867 s (VO terkunci) // 110.0 s sementara pra-VO
export const D0 = 0;
export type V3 = [number, number, number];
export const BUND_Y = 0;
export const TREE_L: V3 = [-2.6, 0, 0.8]; // pohon belimbing Pak Tono (kiri, sehat)
export const TREE_R: V3 = [2.6, 0, 0.8]; // pohon belimbing Pak Giman (kanan, busuk)
export const BOTTLE_T: V3 = [-1.35, 2.5, 2.6]; // titik gantung botol Tono (pivot ayun)
export const BOTTLE_G: V3 = [1.7, 2.48, 2.55]; // titik gantung botol Giman (tertutup, kosong)
export const BOTTLE_BODY_T: V3 = [-1.35, 1.9, 2.6]; // pusat badan botol Tono
export const HERO_FRUIT: V3 = [-3.35, 2.18, 2.05]; // belimbing kuning hero di dahan depan Tono
export const TONO_AT: V3 = [-1.45, 0, 4.6];
export const WATI_AT: V3 = [-2.85, 0, 4.6];
export const GIMAN_AT: V3 = [1.75, 0, 4.6];
export const BASKET_AT: V3 = [-2.15, 0, 5.05];
export const CUT_AT: V3 = [-0.95, 0.5, 3.1]; // tunggul + belimbing belah berulat
export const B = {
  hook: 0.00, gimanLaugh: 6.24, busuk: 9.46, semprot: 19.54, hujan: 22.10, hujanEnd: 26.76,
  tonoKapas: 26.76, petro: 29.52, bau: 34.26, lalat: 37.22, lalatMasuk: 39.88, air: 43.44,
  night: 46.86, nightEnd: 52.36, compare: 52.36, payoff: 60.62, tiru: 74.50, kosong: 76.46,
  sedih: 86.18, nasihat: 88.60, close: 92.16,
};
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;
export type Light = "day" | "golden" | "night" | "rain";
export type Crowd = "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number };
const F = (s: number) => Math.round(s * FPS);
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: TOTAL, light: "day", crowd: "none", tau: (t) => t },
];
export const XFADE: Record<number, number> = {};
export const lightAt = (id: number, f: number): Light => {
  void id;
  if (f >= F(B.hujan) && f < F(B.hujanEnd)) return "rain";
  if (f >= F(B.night) && f < F(B.nightEnd)) return "night";
  return "day";
};
export const FLASH_AT = F(B.gimanLaugh);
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
const FAST = 10; // slide cepat ~0,33 dtk lalu BERHENTI (framing Bebek, koreksi 14 Des)
const still = (pos: V3, look: V3, fov = 40, roll = 0) => () => dolly(pos, look, 1, { fov, roll });
const orbit = (c: V3, r: number, h: number, a0: number, a1: number, t0: number, t1: number, fov = 42) => (f: number): Shot => {
  const u = clamp01((f / FPS - t0) / Math.max(0.01, t1 - t0));
  const a = ((a0 + (a1 - a0) * glide(u)) * Math.PI) / 180;
  return { pos: [c[0] + Math.sin(a) * r, h, c[2] + Math.cos(a) * r], look: c, fov, roll: 0 };
};
const WIDE = still([-0.35, 3.4, 17.6], [-0.35, 2.1, 0.8], 41);
const BOTOL_CU = still([-0.55, 2.15, 5.2], [-1.35, 1.9, 2.6], 38);
const BELIMBING_CU = still([-2.0, 2.55, 5.9], [-3.35, 2.12, 2.05], 38);
const GIMAN_CU = still([3.5, 1.7, 8.3], [1.75, 1.0, 4.6], 38);
const TONO_MS = still([0.25, 1.7, 8.7], [-1.35, 1.0, 4.6], 40);
const CUT_CU = still([0.55, 1.45, 6.2], [-0.95, 0.68, 3.1], 37);
const LALAT_BUAH_CU = still([-1.75, 2.45, 5.7], [-3.2, 2.1, 2.1], 37);
const BUSUK_TANAH = still([4.6, 1.8, 7.4], [2.6, 0.25, 2.6], 40);
const SEMPROT_CU = still([3.4, 1.9, 9.2], [1.95, 1.25, 3.9], 39);
const SEMPROT_POHON = still([-1.6, 3.1, 9.0], [2.6, 2.1, 0.9], 40);
const HUJAN_WIDE = still([-0.55, 3.4, 17.2], [-0.55, 2.1, 0.6], 41);
const KAPAS_CU = still([-0.65, 2.1, 4.9], [-1.35, 1.95, 2.6], 37);
const TETES_CU = still([-0.7, 2.15, 4.6], [-1.35, 2.0, 2.6], 37);
const BAU_CU = still([0.3, 2.45, 7.0], [-1.35, 1.9, 2.6], 39);
const LALAT_ORBIT = orbit([-1.35, 1.9, 2.6], 3.5, 2.35, -38, 58, B.lalat, B.air, 39);
const AIR_CU = still([-0.65, 1.85, 4.8], [-1.35, 1.72, 2.6], 37);
const MALAM_WIDE = still([-0.3, 3.4, 17.2], [-0.3, 2.05, 0.6], 41);
const MALAM_BOTOL = still([-0.45, 2.35, 6.6], [-1.35, 1.9, 2.6], 39);
const BAGUS_CU = BELIMBING_CU;
const JELEK_CU = still([1.35, 2.7, 6.6], [2.95, 1.95, 1.7], 39);
const BOTOL_PENUH = KAPAS_CU;
const PANEN_MS = still([-0.7, 1.85, 10.2], [-2.1, 0.95, 4.7], 41);
const KERANJANG_ORBIT = orbit([-2.15, 0.55, 5.05], 2.5, 1.6, -52, 62, 64.54, 68.25, 40);
const TONO_WATI = still([-0.45, 1.75, 9.0], [-2.28, 1.0, 4.6], 41);
const GIMAN_BOTOL_WIDE = still([0.8, 2.45, 9.7], [1.25, 1.55, 2.7], 42);
const KOSONG_CU = still([0.75, 2.1, 5.2], [1.7, 1.88, 2.55], 37);
const KOSONG_CU2 = still([2.75, 2.05, 5.3], [1.7, 1.83, 2.55], 37);
const PENUTUP_TOP = still([0, 13.5, 11.5], [0, 0, 1.0], 48);
const GROUP_MS = still([-0.35, 2.9, 17.8], [-0.35, 1.9, 4.2], 42);
const CAMS: Record<number, Key[]> = {
  1: [
    { f: 0, s: WIDE },
    { f: F(1.34), dur: FAST, s: BOTOL_CU },
    { f: F(4.46), dur: FAST, s: BELIMBING_CU },
    { f: F(B.gimanLaugh), dur: FAST, s: GIMAN_CU },
    { f: F(8.16), dur: FAST, s: TONO_MS },
    { f: F(B.busuk), dur: FAST, s: CUT_CU },
    { f: F(12.72), dur: FAST, s: LALAT_BUAH_CU },
    { f: F(15.69), dur: FAST, s: BUSUK_TANAH },
    { f: F(B.semprot), dur: FAST, s: SEMPROT_CU },
    { f: F(20.95), dur: FAST, s: SEMPROT_POHON },
    { f: F(B.hujan), cut: true, s: HUJAN_WIDE },
    { f: F(B.tonoKapas), dur: FAST, s: TONO_MS },
    { f: F(28.17), dur: FAST, s: KAPAS_CU },
    { f: F(B.petro), dur: FAST, s: TETES_CU },
    { f: F(B.bau), dur: FAST, s: BAU_CU },
    { f: F(35.72), dur: FAST, s: TONO_MS },
    { f: F(B.lalat), dur: FAST, s: LALAT_ORBIT },
    { f: F(B.air), dur: FAST, s: AIR_CU },
    { f: F(45.37), dur: FAST, s: BOTOL_CU },
    { f: F(B.night), cut: true, s: MALAM_WIDE },
    { f: F(49.81), dur: FAST, s: MALAM_BOTOL },
    { f: F(B.compare), cut: true, s: BAGUS_CU },
    { f: F(54.87), dur: FAST, s: JELEK_CU },
    { f: F(57.30), dur: FAST, s: BOTOL_PENUH },
    { f: F(B.payoff), dur: FAST, s: PANEN_MS },
    { f: F(64.54), dur: FAST, s: KERANJANG_ORBIT },
    { f: F(68.25), dur: FAST, s: TONO_WATI },
    { f: F(71.43), dur: FAST, s: GIMAN_CU },
    { f: F(B.tiru), dur: FAST, s: GIMAN_CU },
    { f: F(75.71), dur: FAST, s: GIMAN_BOTOL_WIDE },
    { f: F(B.kosong), dur: FAST, s: KOSONG_CU },
    { f: F(80.16), dur: FAST, s: KOSONG_CU2 },
    { f: F(83.40), dur: FAST, s: BUSUK_TANAH },
    { f: F(B.sedih), dur: FAST, s: GIMAN_CU },
    { f: F(B.nasihat), dur: FAST, s: TONO_MS },
    { f: F(90.80), dur: FAST, s: BOTOL_CU },
    { f: F(B.close), dur: 16, s: PENUTUP_TOP },
    { f: F(94.42), dur: FAST, s: GROUP_MS },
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
  { f: 0, cInf: 5 }, { f: F(1.34), dur: 10, cInf: 11 }, { f: F(B.busuk), dur: 10, cInf: 12 },
  { f: F(B.hujan), cInf: 4 }, { f: F(28.17), dur: 10, cInf: 12 }, { f: F(B.lalat), dur: 10, cInf: 11 },
  { f: F(B.night), cInf: 5 }, { f: F(B.compare), cInf: 11 }, { f: F(64.54), dur: 10, cInf: 12 },
  { f: F(B.kosong), dur: 10, cInf: 12 }, { f: F(B.close), dur: 16, cInf: 0 },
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
