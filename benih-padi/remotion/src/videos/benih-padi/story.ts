// Timeline of the benih padi short: shots timed to the voice words
// (~/benih-padi-air-garam/voice/words.json, VO Bodi 121.13 s) and the camera grammar measured in the
// reference study: continuous slow push-ins; symmetric ease-in-out moves ~23 f, peak ~15 px/f at 720p;
// big reframes are cuts; impacts are 7-frame kicks that flip sign every frame; no hand-held float.
// Every visual reaction lands 0-3 frames before its word (beat constants below are word onsets, seconds).
export const FPS = 30;
export const TOTAL = 3650; // 121.67 s: voice ends 121.02 s + closing tail
export const D0 = 0; // village ground level (m)
export type V3 = [number, number, number];

// ---- world layout (shared with world.ts / cast.ts) ----
export const HOUSE_AT: V3 = [0, 0, -14];      // house front faces +z (toward the yard)
export const BALE_AT: V3 = [-5.4, 0, -4.5];     // wooden bale, cream roof
export const BUCKET_AT: V3 = [0.8, 0, 2.5];   // hero bucket: salt water, floating egg, seeds
export const BED_DARMA: V3 = [-3.2, 0, 5.0];  // lush even seedling bed
export const BED_JONO: V3 = [3.2, 0, 5.0];    // patchy seedling bed
export const FENCE_JONO: V3 = [6.9, 0, 0.5];    // where Jono laughs over the fence
export const DIAGRAM_AT: V3 = [0, 2.75, 0];    // flat 2D diagram board (shot 6)

// ---- beat word onsets (seconds, from words.json) ----
export const B = {
  hookEnd: 2.5,        // after "Benih itu sudah hampa." -> white flash
  walkStart: 3.0,      // "Musim tanam tiba di desa."
  actionStart: 12.18,  // "Tapi pagi itu Darma tidak membuang karungnya."
  saltPour: [20.0, 22.9] as const,   // "Garam dituang sedikit demi sedikit sambil diaduk."
  eggIn: 23.16,        // "Telur dimasukkan."
  eggSunk: 24.56,      // "Tenggelam."
  eggRise: [25.56, 29.7] as const,   // "Tambah garam lagi, telur mulai terangkat..."
  seedPour: [30.66, 32.5] as const,  // "Baru ia menuang benih ke dalam larutan."
  seedSink: 32.92,     // "Sebagian tenggelam."
  seedFloat: 34.22,    // "Sebagian mengapung."
  discard: [35.52, 36.7] as const,   // "Yang mengapung ia buang."
  jonoLaugh: 37.18,    // "Pak Jono, tetangga sebelah, tertawa dari balik pagar."
  jonoSow: [45.28, 48.2] as const,   // "Jono menebar benihnya langsung, tanpa seleksi."
  night: 48.96,        // "Malamnya ember Darma jadi omongan sekampung."
  rinse: 54.92,        // "Benih yang tenggelam ia tiriskan, ia bilas..."
  beds: 63.72,         // "Tujuh hari kemudian bedengan Darma hijau merata."
  n83: 68.48,          // "delapan puluh tiga tumbuh"
  jonoBed: 70.26,      // "Bedengan Jono bolong-bolong."
  n56: 73.04,          // "cuma lima puluh enam yang tumbuh"
  doubleLine: [75.08, 80.1] as const, // "Untungnya... Sayangnya, Jono tidak pakai telur."
  explain: 80.32,      // "Telur adalah timbangannya."
  dose: 103.1,         // "Dosisnya lima sampai enam sendok per liter air."
  twist: 105.9,        // "Besoknya Jono meniru."
  twistPour: [108.92, 110.9] as const, // "ia menuang garam sebungkus penuh"
  shrivel: 111.26,     // "Benihnya keriput, tak satu pun tumbuh."
  close: 117.4,        // "Benih di lumbungmu, sudah dites apung, atau langsung disebar?"
};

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
void lin;

// ---- Darma's walk in shot 1: stands with the sack for the hook, walks the path during the setting,
// arrives by the bucket as the action starts (12.18 s) ----
export const darmaPos = (t: number): [number, number] => {
  const u = smooth((t - B.walkStart) / 8.6);
  return [-0.7 + 0.55 * u, 8.5 - 5.2 * u]; // ends at (-0.15, 3.3): sack hangs clear of the bucket (0.8, 2.5)
};
export const darmaWalking = (t: number) => t > B.walkStart && t < B.walkStart + 8.6;

// ---------------- shots ----------------
export type Light = "day" | "golden" | "night";
export type Crowd = "yard" | "bucket" | "fence" | "night" | "beds" | "diagram" | "twist" | "none";
export type ShotDef = { id: number; a: number; b: number; light: Light; crowd: Crowd; tau: (t: number) => number };
const F = (s: number) => Math.round(s * FPS);
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: F(12.1), light: "day", crowd: "yard", tau: (t) => t },        // hook + setting
  { id: 2, a: F(12.1), b: F(37.0), light: "day", crowd: "bucket", tau: (t) => t }, // salt, egg, seeds
  { id: 3, a: F(37.0), b: F(48.6), light: "day", crowd: "fence", tau: (t) => t },  // Jono laughs, sows
  { id: 4, a: F(48.6), b: F(63.5), light: "night", crowd: "night", tau: (t) => t },// night gossip, rinse/soak
  { id: 5, a: F(63.5), b: F(80.2), light: "day", crowd: "beds", tau: (t) => t },   // 83 vs 56, double line
  { id: 6, a: F(80.2), b: F(105.8), light: "day", crowd: "diagram", tau: (t) => t },// explanation diagram
  { id: 7, a: F(105.8), b: TOTAL, light: "day", crowd: "twist", tau: (t) => t },   // salt pack, closing
];
/** crossfades (frames) at place/time changes; a white 4-frame flash after the hook */
export const XFADE: Record<number, number> = { 4: 8, 5: 8, 6: 8, 7: 8 };
export const FLASH_AT = F(B.hookEnd); // just after "Benih itu sudah hampa."

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
/** layers to draw at frame f: base shot, plus the next shot fading in during a crossfade */
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- camera ----------------
// Grammar (motion.md): every move is a symmetric smootherstep glide of 18-40 f; a reframe bigger than about
// half a frame width or 40 % zoom is a hard cut on its key frame. Glides are centred on the old key frame.
// Holds push in (dolly toward the look point or a fov zoom): 0.15-0.35 %/f, ~0.6 %/f for ~35 f on punch words.
// Rolls of 4-8 deg over >= 18 f on emphasis beats, held tilt <= 0.07 rad.
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type Shot = Partial<Cam> & { pos: V3; look: V3 };
type Key = { f: number; dur?: number; cut?: boolean; s: (f: number) => Shot };
/** reference camera ease: symmetric smootherstep (attack = release, ~10 f each on a 23 f move) */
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
/** push-in factor since f0: the subject grows ~rate per frame; `punch` raises it (with 8 f soft edges) for the first n frames */
const pushK = (f: number, f0: number, rate: number, punch = 0, n = 35) => {
  const x = Math.max(0, f - f0);
  let s = rate * x;
  if (punch > rate) for (let i = 0; i < Math.min(x, n); i++) s += (punch - rate) * Math.max(0, Math.min(1, (i + 0.5) / 8, (n - i - 0.5) / 8));
  return Math.exp(-s);
};
/** dolly push: camera slides toward the look point by factor k */
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });
/** zoom push (camera stays put, for lenses next to houses / fences): tan(fov/2) shrinks by k */
const zoom = (pos: V3, look: V3, fov: number, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos, look, fov: (360 / Math.PI) * Math.atan(Math.tan((fov * Math.PI) / 360) * k), ...rest });
void zoom;
/** a roll-only move on top of an existing framing */
const rolled = (s: (f: number) => Shot, roll: number) => (f: number): Shot => ({ ...s(f), roll });
void rolled;

// ---- framings (f -> camera); each pushes in from the frame its key starts ----
// shot 1 (yard): hook wide (Darma + sack foreground, house behind), then MS tracking the walk
const S1a = (f: number) => dolly([1.8, 2.6, 16.5], [-0.4, 1.25, -1], pushK(f, 0, 0.0012), { fov: 47 });
const S1b = (f: number) => { const [dx, dz] = darmaPos(T(f)); return dolly([dx + 1.3, 1.75, dz + 6.6], [dx + 0.2, 1.05, dz - 0.3], pushK(f, F(B.walkStart), 0.0008), { fov: 40 }); };
// shot 2 (bucket): MS Darma + bucket for the fetch, CU over the rim for egg/seeds, wider for the discard
const S2a = (f: number) => dolly([2.6, 1.8, 6.2], [0.5, 0.8, 2.2], pushK(f, F(12.1), 0.0018), { fov: 40 });
const S2b = (f: number) => dolly([2.4, 2.2, 5.9], [0.75, 0.55, 2.45], pushK(f, F(19.5), 0.0012), { fov: 40 });
const S2c = (f: number) => dolly([2.2, 2.25, 6.0], [0.75, 0.55, 2.45], pushK(f, F(30.0), 0.0012), { fov: 40 });
// shot 3 (fence day): MS Jono laughing over the fence, then cut to Jono scattering seed on his bed
const S3a = (f: number) => dolly([4.0, 1.5, 5.0], [FENCE_JONO[0], 1.3, FENCE_JONO[2]], pushK(f, F(37.0), 0.0025), { fov: 38, roll: -0.03 });
const S3b = (f: number) => dolly([5.9, 1.7, 8.8], [BED_JONO[0] + 0.2, 0.9, BED_JONO[2]], pushK(f, F(B.jonoSow[0]), 0.0022), { fov: 38 });
// shot 4 (night): wide starry yard, then MS Darma at the bucket for rinse/soak
const S4a = (f: number) => dolly([1.4, 2.6, 12.5], [0.5, 1.3, 1.0], pushK(f, F(48.6), 0.0015), { fov: 46 });
const S4b = (f: number) => dolly([2.6, 1.6, 6.0], [0.6, 0.9, 2.2], pushK(f, F(B.rinse), 0.0022), { fov: 40 });
// shot 5 (beds): wide both beds, CU Darma bed (punch on "83"), CU Jono bed, wide for the double line
const S5a = (f: number) => dolly([0, 3.4, 12.5], [0, 0.3, 5.0], pushK(f, F(63.5), 0.002), { fov: 44 });
const S5b = (f: number) => dolly([-2.4, 2.3, 10.2], [BED_DARMA[0], 0.5, BED_DARMA[2]], pushK(f, F(67.0), 0.0012, 0.005, 35), { fov: 40 });
const S5c = (f: number) => dolly([2.4, 2.3, 10.2], [BED_JONO[0], 0.5, BED_JONO[2]], pushK(f, F(B.jonoBed), 0.0012, 0.005, 35), { fov: 40, roll: 0.03 });
const S5d = (f: number) => dolly([0, 2.8, 11.5], [0, 0.6, 4.6], pushK(f, F(B.doubleLine[0]), 0.0018), { fov: 44 });
// shot 6 (diagram): straight at the flat board, slow push, closer + slight roll mid-explanation
const S6a = (f: number) => dolly([0, 2.75, 8.6], [DIAGRAM_AT[0], 2.75, DIAGRAM_AT[2]], pushK(f, F(80.2), 0.0009), { fov: 44 });
const S6b = (f: number) => dolly([-0.4, 2.65, 8.0], [DIAGRAM_AT[0] - 0.2, 2.7, DIAGRAM_AT[2]], pushK(f, F(95.0), 0.0009), { fov: 44, roll: -0.025 });
// shot 7 (twist): Jono dumps the salt pack on his bed; closing wide on Darma + lush bed
const S7a = (f: number) => dolly([5.8, 1.5, 7.7], [BED_JONO[0] + 0.6, 1.0, BED_JONO[2]], pushK(f, F(105.8), 0.0025), { fov: 38 });
const S7b = (f: number) => dolly([-0.4, 2.6, 13.5], [-2.0, 0.9, 3.2], pushK(f, F(B.close), 0.0012), { fov: 46 });

const CAMS: Record<number, Key[]> = {
  1: [
    { f: 0, s: S1a },
    { f: F(B.walkStart), dur: 30, s: S1b },
  ],
  2: [
    { f: F(12.1), s: S2a },
    { f: F(19.5), dur: 24, s: S2b }, // into the bucket CU as the salt pour starts
    { f: F(30.0), dur: 24, s: S2c }, // widen a touch for the seed pour + discard
  ],
  3: [
    { f: F(37.0), s: S3a },
    { f: F(B.jonoSow[0]), cut: true, s: S3b },
  ],
  4: [
    { f: F(48.6), s: S4a },
    { f: F(B.rinse), dur: 24, s: S4b },
  ],
  5: [
    { f: F(63.5), s: S5a },
    { f: F(67.0), dur: 24, s: S5b },
    { f: F(B.jonoBed), dur: 24, s: S5c },
    { f: F(B.doubleLine[0]), dur: 24, s: S5d },
  ],
  6: [
    { f: F(80.2), s: S6a },
    { f: F(95.0), dur: 30, s: S6b },
  ],
  7: [
    { f: F(105.8), s: S7a },
    { f: F(B.close), dur: 30, s: S7b },
  ],
};

// impact kicks: the image offset flips sign every frame (~3 px at 720p per unit), decays to 0 in 7 f.
// Only real impact: Jono dumps the whole salt pack ("sebungkus penuh", 109.9 s).
const KICKS: [number, number][] = [[109.9, 0.6]];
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
  const m = (3 / 640) * Math.tan((c.fov * Math.PI) / 360) * L * a; // metres at the look distance for 3 px x a
  return { ...c, look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.6 * m, c.look[2] + (d[0] / h) * m], roll: c.roll + a * 0.004 };
};
/** frame at which the current key's move has finished (for picking billboard views per key, not per frame) */
export const keyEnd = (id: number, f: number) => {
  let e = 0;
  for (const k of CAMS[id]) if (f >= k.f) e = k.f + (k.cut ? 0 : k.dur ?? 24);
  return Math.max(f, e);
};

// ---------------- lens: depth of field + foreground framing ----------------
/** Lens blur per shot (thin lens). cInf = blur-disc radius in px at 1080x1920 for things at infinity; 0 = all sharp.
 *  DOF on the close-ups (bucket, beds, salt pack) and character MS; wides and the flat diagram stay sharp. */
export type Dof = { f: number; dur?: number; cInf: number; focus?: (f: number) => V3 };
const darmaEyes = (f: number): V3 => { const [dx, dz] = darmaPos(T(f)); return [dx, 1.55, dz]; };
export const DOF: Dof[] = [
  { f: 0, cInf: 0 }, // yard wide: sharp
  { f: F(B.walkStart), dur: 30, cInf: 12, focus: darmaEyes }, // Darma MS with the sack
  { f: F(12.1), cInf: 10, focus: () => [0.6, 0.9, 2.2] }, // Darma + bucket MS
  { f: F(19.5), dur: 24, cInf: 14, focus: () => [BUCKET_AT[0], 0.4, BUCKET_AT[2]] }, // bucket CU
  { f: F(30.0), dur: 24, cInf: 12, focus: () => [BUCKET_AT[0], 0.5, BUCKET_AT[2]] },
  { f: F(37.0), cInf: 10, focus: () => [FENCE_JONO[0], 1.4, FENCE_JONO[2]] }, // Jono at the fence
  { f: F(B.jonoSow[0]), cInf: 12, focus: () => [BED_JONO[0] + 0.2, 0.9, BED_JONO[2]] }, // Jono sowing
  { f: F(48.6), cInf: 0 }, // night wide: sharp
  { f: F(B.rinse), dur: 24, cInf: 10, focus: () => [0.6, 0.9, 2.2] }, // Darma night MS
  { f: F(63.5), cInf: 10, focus: () => [0, 0.4, 5.0] }, // beds wide
  { f: F(67.0), dur: 24, cInf: 12, focus: () => [BED_DARMA[0], 0.4, BED_DARMA[2]] }, // lush bed CU
  { f: F(B.jonoBed), dur: 24, cInf: 12, focus: () => [BED_JONO[0], 0.4, BED_JONO[2]] }, // patchy bed CU
  { f: F(B.doubleLine[0]), dur: 24, cInf: 8, focus: () => [0, 0.6, 4.6] },
  { f: F(80.2), cInf: 0 }, // diagram: flat, sharp
  { f: F(105.8), cInf: 12, focus: () => [BED_JONO[0] + 0.6, 1.0, BED_JONO[2]] }, // salt pack
  { f: F(B.close), dur: 30, cInf: 0 }, // closing wide: sharp
];
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  const d = DOF[i], p = DOF[Math.max(0, i - 1)];
  const k = d.dur ? Math.min(1, (f - d.f) / d.dur) : 1;
  return { cInf: p.cInf + (d.cInf - p.cInf) * k, focus: d.focus };
};
/** what the lens focuses on (DOF): the DOF table's focus point, else the camera look point */
export const focusAt = (id: number, f: number): V3 => {
  const d = dofAt(f);
  return d.focus ? d.focus(f) : camAt(id, f).look;
};

/** near framing objects: visible while a <= f < b; kit = a GLB name accepted by build.ts prop().
 *  Kept empty: the Kenney kit GLBs do not exist in this repo, and a foreground bush cut by the frame edge
 *  reads as a "green ball" (readability trap). */
export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [];
