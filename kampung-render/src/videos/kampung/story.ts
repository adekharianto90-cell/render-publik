// Dunia Kampung — Indonesian village world in the cartoon-3d-short style
// (flat bean-head characters in a painted 3D world with ink lines).
// 7 shots x 120 f = 840 f (28 s) showcase timeline: establishing wide,
// road + warung, sawah + pematang + saluran, river + arched bridge,
// villagers close at the warung, golden-hour wide with lamps lit.
// Geography (D0 = ground): black asphalt road along z at x in [-3.2, 3.2];
// river along x at z in [-56, -40] crossed by an arched bridge; houses both
// sides facing the road; warung east at z = 32; musholla west at z = 30;
// sawah (yellow rice) east x in [9.6, 69.6], z in [-6, 26] with an
// irrigation channel at x in [7.4, 8.6] flowing south to the river.
export const FPS = 30;
export const TOTAL = 840;
export const D0 = 6.0;
export type V3 = [number, number, number];

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const easeOut = (u: number) => 1 - (1 - clamp01(u)) ** 4;

// ---------------- village geography (shared by build / world / cast) ----------------
export const ROAD_HALF = 3.2;
export const RIVER = { z0: -56, z1: -40, waterY: D0 - 2.2 };
export const BRIDGE = { z0: -58, z1: -38, arch: 2.4 };
/** bridge deck height over the river (road level at both ends, arched in the middle) */
export const deckYAt = (z: number) => {
  const u = clamp01((z - BRIDGE.z0) / (BRIDGE.z1 - BRIDGE.z0));
  return D0 + BRIDGE.arch * Math.sin(Math.PI * u);
};
export const WARUNG: V3 = [8.2, D0, 32];       // front (counter) faces -x toward the road, front wall x = 5.7
export const MUSHOLLA: V3 = [-11, D0, 30];     // front faces +x toward the road, front wall x = -7.5
export const WELL: V3 = [-6.2, D0, 36.5];      // sumur in the musholla yard
export const SAWAH = { x0: 9.6, x1: 69.6, z0: -6, z1: 26 };
export const CHANNEL = { x0: 7.4, x1: 8.6, z0: -38, z1: 28 };
export const GAPURA_Z = 72;                    // village gate arch over the road

/** motorbike traffic (shared by world.ts body + cast.ts rider):
 *  shot 2: approaches the warung fast, SKID-STOPS in front of it (rear wheel
 *  locked, body leaning, nose diving, then a firm stop + settle);
 *  shot 4: crosses the arched bridge northbound;
 *  shot 6: rides home at golden hour.
 *  y = road/deck surface, wheel = true axle angle (distance / tyre radius
 *  0.31, frozen while skidding), skid = 0..1 friction intensity for dust,
 *  antic = 0..1 rider anticipation just before braking. */
export type MotorState = { visible: boolean; x: number; y: number; z: number; dir: number; pitch: number; roll: number; wheel: number; skid: number; antic: number; stopped: boolean; speed: number };
const motorBase = (x: number, z: number, dir: number): MotorState => {
  const onBridge = z > BRIDGE.z0 && z < BRIDGE.z1;
  const y = onBridge ? deckYAt(z) + 0.045 : D0 + 0.03;
  const slope = onBridge ? (deckYAt(z + 0.6) - deckYAt(z - 0.6)) / 1.2 : 0;
  return { visible: true, x, y, z, dir, pitch: -Math.atan(slope) * dir, roll: 0, wheel: 0, skid: 0, antic: 0, stopped: false, speed: 0 };
};
export const motorAt = (t: number): MotorState => {
  // shot 2 skid stop in front of the warung (east lane, southbound, stops z = 31.0,
  // just south of the counter so the skid reads big in the closer ronde-3 framing)
  if (t >= 4.1 && t <= 8.0) {
    const x = 1.9, dir = -1, v0 = 15.2 / 1.45; // approach speed ~10.5 m/s
    if (t < 5.55) { // fast approach with a breath of anticipation before braking
      const u = (t - 4.1) / 1.45, z = 50 - 15.2 * u;
      const m = motorBase(x, z, dir);
      m.wheel = -(50 - z) / 0.29;
      m.antic = clamp01((t - 5.3) / 0.25);
      m.speed = v0;
      return m;
    }
    if (t < 6.45) { // skid: speed bleeds off as v0*(1-u)^1.5 (continuous with approach), wheel locked
      const u = (t - 5.55) / 0.9;
      const z = 34.8 - 3.78 * (1 - (1 - u) ** 2.5);
      const m = motorBase(x, z, dir);
      m.wheel = -(50 - 34.8) / 0.29; // locked: angle frozen while the body still slides
      m.skid = Math.sin(Math.PI * Math.min(1, u * 1.15));
      m.roll = 0.17 * Math.sin(Math.PI * u);
      m.pitch = 0.07 * Math.sin(Math.PI * u);
      m.speed = v0 * (1 - u) ** 1.5;
      return m;
    }
    // firm stop + settle overshoot, parked in front of the warung
    const m = motorBase(x, 31.02, dir);
    m.wheel = -(50 - 34.8) / 0.29;
    m.roll = 0.05 * Math.exp(-(t - 6.45) * 5) * Math.sin((t - 6.45) * 14);
    m.stopped = true;
    return m;
  }
  // shot 4 bridge crossing (west lane northbound, left-hand traffic) + shot 6 ride home
  const runs = [
    { t0: 12.0, t1: 16.0, x: -1.35, z0: -68, z1: -28 },
    { t0: 20.0, t1: 24.0, x: -0.95, z0: -24, z1: 44 },
  ];
  for (const rn of runs) {
    if (t < rn.t0 || t > rn.t1) continue;
    const u = (t - rn.t0) / (rn.t1 - rn.t0);
    const z = rn.z0 + (rn.z1 - rn.z0) * u, dir = Math.sign(rn.z1 - rn.z0);
    const m = motorBase(rn.x, z, dir);
    m.wheel = (dir * (z - rn.z0)) / 0.29;
    m.speed = Math.abs(rn.z1 - rn.z0) / (rn.t1 - rn.t0);
    return m;
  }
  return { visible: false, x: 0, y: D0, z: 0, dir: 1, pitch: 0, roll: 0, wheel: 0, skid: 0, antic: 0, stopped: false, speed: 0 };
};

/** Veloz paten kita (mobil_mpv_chibi): melintas pelan di establishing (shot 1,
 *  lajur barat utara), pulang senja (shot 6, lajur timur selatan), selebihnya
 *  parkir di tepi halaman barat dekat gapura. Roda tepat di poros (r = 0.27 x skala). */
export type VelozState = { x: number; y: number; z: number; dir: number; wheel: number; moving: boolean; speed: number; pitch: number };
export const velozAt = (t: number): VelozState => {
  const R = 0.27 * 1.15;
  // ronde 3: establishing pass crosses the arched bridge (z = -36 at t = 2, just
  // north of it in the foreground) so the
  // red MPV reads big + clear in the foreground, never behind a kelapa crown;
  // golden pass closer to camera
  if (t < 4.0) {
    const z = -56 + t * 10;
    const onBridge = z > BRIDGE.z0 && z < BRIDGE.z1;
    const y = onBridge ? deckYAt(z) + 0.045 : D0 + 0.03;
    const slope = onBridge ? (deckYAt(z + 0.8) - deckYAt(z - 0.8)) / 1.6 : 0;
    return { x: -1.6, y, z, dir: 1, wheel: (z + 56) / R, moving: true, speed: 10, pitch: -Math.atan(slope) };
  }
  if (t >= 20.0 && t < 24.0) { const z = 46 - (t - 20) * 10.5; return { x: 1.6, y: D0 + 0.03, z, dir: -1, wheel: -(46 - z) / R, moving: true, speed: 10.5, pitch: 0 }; }
  return { x: -5.6, y: D0 + 0.02, z: 52, dir: 1, wheel: 12.4, moving: false, speed: 0, pitch: 0 };
};

// ---------------- shots ----------------
export type Light = "day" | "golden" | "night";
export type ShotDef = { id: number; a: number; b: number; light: Light; tau: (t: number) => number };
export const SHOTS: ShotDef[] = [
  { id: 1, a: 0, b: 120, light: "day", tau: (t) => t },
  { id: 2, a: 120, b: 240, light: "day", tau: (t) => t },
  { id: 3, a: 240, b: 360, light: "day", tau: (t) => t },
  { id: 4, a: 360, b: 480, light: "day", tau: (t) => t },
  { id: 5, a: 480, b: 600, light: "day", tau: (t) => t },
  { id: 6, a: 600, b: 720, light: "golden", tau: (t) => t },
  { id: 7, a: 720, b: TOTAL, light: "day", tau: (t) => t },
];
export const XFADE: Record<number, number> = { 6: 12 };
export const FLASH_AT = TOTAL + 100; // no hook flash in the world showcase

export const shotAt = (f: number) => SHOTS.find((s) => f >= s.a && f < s.b) ?? SHOTS[SHOTS.length - 1];
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = XFADE[s.id];
    if (x && f >= s.a - x / 2 && f < s.a + x / 2) return [{ id: s.id - 1, alpha: 1 }, { id: s.id, alpha: (f - (s.a - x / 2) + 1) / (x + 1) }];
  }
  return [{ id: shotAt(f).id, alpha: 1 }];
};

// ---------------- camera (skill grammar: smootherstep glides, slow push-ins, no hand-held float) ----------------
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
const pushK = (f: number, f0: number, rate: number) => Math.exp(-rate * Math.max(0, f - f0));
const dolly = (pos: V3, look: V3, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos: [look[0] + (pos[0] - look[0]) * k, look[1] + (pos[1] - look[1]) * k, look[2] + (pos[2] - look[2]) * k], look, ...rest });
const zoom = (pos: V3, look: V3, fov: number, k: number, rest: Partial<Cam> = {}): Shot =>
  ({ pos, look, fov: (360 / Math.PI) * Math.atan(Math.tan((fov * Math.PI) / 360) * k), ...rest });

// framings: every hold creeps (push-in), hook shot 1 stable and slow
const S1 = (f: number) => zoom([-30, D0 + 20, -84], [14, D0 + 0.5, 18], 52, pushK(f, 0, 0.0016));
// ronde 3: shot 2 camera closer + wider so the skid stop reads big (motor centre-right,
// warung counter + sign still readable left); shot 3 lower/closer over the foreground
// ditch + bund + rice strip, farmer mid-frame
const S2 = (f: number) => dolly([-1.5, D0 + 2.2, 20.2], [3.35, D0 + 1.5, 32.3], pushK(f, 120, 0.0018), { fov: 55 });
const S3 = (f: number) => dolly([14, D0 + 4.4, -18.5], [23.5, D0 + 0.5, 9], pushK(f, 240, 0.0018), { fov: 48 });
const S4 = (f: number) => dolly([-13, D0 + 2.9, -30], [0.2, D0 + 0.6, -47], pushK(f, 360, 0.0018), { fov: 42 });
const S5 = (f: number) => dolly([0.2, D0 + 2.05, 26.2], [5.9, D0 + 1.55, 32.1], pushK(f, 480, 0.002), { fov: 40 });
const S6 = (f: number) => dolly([3.4, D0 + 3.6, -28], [-2.5, D0 + 2.0, 36], pushK(f, 600, 0.0016), { fov: 45 });

/** tracking-shot subject path (shot 7): kid runs north on the west shoulder, camera travels with him */
export const trackZ = (f: number) => 15 + ((f - 720) / 120) * 13.5;
const S7 = (f: number) => {
  const z = trackZ(f);
  return { pos: [3.9, D0 + 1.85, z - 4.7] as V3, look: [-1.5, D0 + 0.95, z + 0.4] as V3, fov: 42 };
};
const CAMS: Record<number, Key[]> = {
  1: [{ f: 0, s: S1 }],
  2: [{ f: 120, s: S2 }],
  3: [{ f: 240, s: S3 }],
  4: [{ f: 360, s: S4 }],
  5: [{ f: 480, s: S5 }],
  6: [{ f: 600, s: S6 }],
  7: [{ f: 720, s: S7 }],
};
export const camAt = (id: number, f: number): Cam => run(CAMS[id], f);

// ---------------- lens: depth of field ----------------
export type Dof = { f: number; cInf: number; focus?: (f: number) => V3 };
export const DOF: Dof[] = [
  { f: 0, cInf: 0 },
  { f: 120, cInf: 6 },
  { f: 240, cInf: 3.5, focus: () => [20, D0 + 0.9, 5] },
  { f: 360, cInf: 4 },
  { f: 480, cInf: 11, focus: () => [6.6, D0 + 1.5, 32] },
  { f: 600, cInf: 0 },
  { f: 720, cInf: 8, focus: (f) => [-1.55, D0 + 1.0, trackZ(f)] },
];
export const dofAt = (f: number) => {
  let i = 0; while (i + 1 < DOF.length && f >= DOF[i + 1].f) i++;
  return { cInf: DOF[i].cInf, focus: DOF[i].focus };
};
export const focusAt = (id: number, f: number): V3 => {
  const d = dofAt(f);
  return d.focus ? d.focus(f) : camAt(id, f).look;
};

/** no near framing props: the street cameras are already close to houses and palms */
export type Fg = { a: number; b: number; kit: string; pos: V3; s?: number; yaw?: number };
export const FOREGROUND: Fg[] = [];
