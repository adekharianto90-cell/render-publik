// RianShort camera grammar for the Nov 30 worlds (restyle 28 Nov 2026).
// Replaces the Bu Tini 3-shot grammar (hard cuts every ~2.3 s at VO gaps).
// Rian's grammar (rian/story.ts): LONG shots ~7 s, slow steady push-ins
// (exponential dolly), big reframes as cuts, small reframes as 24-frame
// smootherstep glides, 7-frame impact kicks (sign flips every frame,
// decays to 0), no hand-held float, no Dutch, no over-shoulder.
// Crossfades at place/time changes live in the tsx as a dip-to-background
// overlay (a true A/B crossfade would need a second WebGL canvas for the
// whole render; the dip reads the same at 8 frames).
import * as THREE from "three";

export type V3 = [number, number, number];
export type CamDef = { pos: V3; target: V3; push?: number; noPush?: boolean };
export type SceneCam = {
  cam: CamDef;
  shots?: CamDef[];
  chars: { x: number; y?: number; z?: number }[];
  /** Opt-in live-action mode (Dec 4 rework, 1 Des 2026): use ALL
   *  non-risky shots in sequence with hard cuts every ~2-4 s.
   *  OFF by default — every existing composition keeps the old
   *  2-shot grammar untouched. */
  multi?: boolean;
};

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
/** Rian's smootherstep glide. */
export const glide = (u: number) => { const x = clamp01(u); return x * x * x * (x * (6 * x - 15) + 10); };
/** Rian's slow exponential push-in: k = exp(-rate * frames since shot start). */
const pushK = (frames: number, rate = 0.0022) => Math.exp(-rate * Math.max(0, frames));

export type ShotPlan = {
  shot: CamDef;
  start: number; // local frame where this shot starts
  len: number;
  glideFrom?: CamDef; // set when the reframe is a glide, not a cut
  glideLen?: number;
};

/** Is a character uncomfortably close to this camera (a flat card that
 *  close fills the frame) or standing between the camera and its target
 *  (over-the-shoulder)? Either makes the shot unusable. Tested on the HEAD
 *  (y + 1.44) and torso (y + 0.9) — the head is what blocks the frame:
 *  the detik-85 defect in the old 1900 video was a head 0.7 m from the
 *  lens (Slamet's peci filling half the frame, Agus cut at the edge).
 *  Three guards keep it from flagging legitimate framings:
 *  (a) SUBJECT — a character standing AT the target (< 1.0 m from it) is
 *      the subject, so a close camera is a deliberate close-up, not a
 *      looming obstruction (e.g. 2200 scene 5: Joko at the bamboo he
 *      inspects, camera 3.4 m away, head 0.62 m from the target).
 *  (b) IN-FRAME — a point more than 30 deg off the view axis is outside
 *      the 46 deg vertical FOV (23 deg half) plus head radius, i.e. not
 *      visible at all (e.g. 0700 scene 6: Rian 1.89 m from the tub
 *      close-up lens but 59 deg off-axis, outside the frame).
 *  (c) RANGE — the between-camera-and-target test only applies within
 *      4 m of the lens: in a WIDE shot the characters stand 6–9 m away
 *      ON the sight line because they ARE the subject.
 *  Exported for the geometry audit (scripts/audit-nov30-shots.mjs). */
export function shotRisky(cam: CamDef, chars: { x: number; y?: number; z?: number }[]): boolean {
  const d: V3 = [cam.target[0] - cam.pos[0], cam.target[1] - cam.pos[1], cam.target[2] - cam.pos[2]];
  const L2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
  const Ld = Math.sqrt(L2) || 1;
  const dist = (a: V3, b: V3) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const visible = (p: V3) => {
    const v: V3 = [p[0] - cam.pos[0], p[1] - cam.pos[1], p[2] - cam.pos[2]];
    const Lv = Math.hypot(v[0], v[1], v[2]) || 1;
    const cos = (v[0] * d[0] + v[1] * d[1] + v[2] * d[2]) / (Lv * Ld);
    return cos > Math.cos((30 * Math.PI) / 180);
  };
  for (const c of chars) {
    const head: V3 = [c.x, (c.y ?? 0) + 1.44, c.z ?? -0.15];
    const torso: V3 = [c.x, (c.y ?? 0) + 0.9, c.z ?? -0.15];
    // (a) the character stands at the target: they are the subject
    if (dist(head, cam.target) < 1.0) continue;
    // (b) + near check: only a VISIBLE head/torso close to the lens looms
    if (visible(head) && dist(head, cam.pos) < 2.0) return true;
    if (visible(torso) && dist(torso, cam.pos) < 1.4) return true;
    // (c) character between camera and target (s in (0.05, 0.90)) and
    // within 4 m of the lens
    if (L2 === 0) continue;
    for (const [p, lat] of [[head, 0.6], [torso, 0.7]] as const) {
      if (!visible(p) || dist(p, cam.pos) > 4.0) continue;
      const s = ((p[0] - cam.pos[0]) * d[0] + (p[1] - cam.pos[1]) * d[1] + (p[2] - cam.pos[2]) * d[2]) / L2;
      if (s <= 0.05 || s >= 0.9) continue;
      const q: V3 = [cam.pos[0] + s * d[0], cam.pos[1] + s * d[1], cam.pos[2] + s * d[2]];
      if (dist(p, q) < lat) return true;
    }
  }
  return false;
}

/** Plan a scene's shots: shot 1 = shots[0] from frame 0; at most one
 *  mid-scene reframe at 55% to the safest later shot (never an
 *  over-the-shoulder one). Small reframes glide over 24 frames, big ones
 *  cut. Scenes shorter than 240 frames get a single shot.
 *  MULTI mode (scene.multi, live-action rework 1 Des 2026): EVERY
 *  non-risky shot is used in order, cuts evenly spaced so each shot
 *  lasts ~2-4 s (never shorter than 60 frames); tiny moves glide
 *  12 frames, real reframes cut hard. Scenes shorter than 120 frames
 *  stay single-shot. */
export function planShots(scene: SceneCam, sceneLen: number, shot2Override?: number): ShotPlan[] {
  const shots = scene.shots ?? [scene.cam];
  if (shots.length < 2) return [{ shot: shots[0], start: 0, len: sceneLen }];
  if (scene.multi) {
    if (sceneLen < 120) return [{ shot: shots[0], start: 0, len: sceneLen }];
    // keep only safe shots (shot 1 is the scene's opening framing)
    const safe = [shots[0]];
    for (let i = 1; i < shots.length; i++) {
      if (!shotRisky(shots[i], scene.chars)) safe.push(shots[i]);
    }
    if (safe.length < 2) return [{ shot: shots[0], start: 0, len: sceneLen }];
    // cap the shot count so no shot is shorter than ~60 frames (2 s)
    const n = Math.min(safe.length, Math.max(2, Math.floor(sceneLen / 60)));
    const used = safe.slice(0, n);
    const plans: ShotPlan[] = [];
    for (let k = 0; k < n; k++) {
      const start = k === 0 ? 0 : Math.round((sceneLen * k) / n);
      const end = k === n - 1 ? sceneLen : Math.round((sceneLen * (k + 1)) / n);
      const prev = k === 0 ? undefined : used[k - 1];
      const move = prev
        ? Math.hypot(used[k].pos[0] - prev.pos[0], used[k].pos[1] - prev.pos[1], used[k].pos[2] - prev.pos[2])
        : 0;
      plans.push({
        shot: used[k],
        start,
        len: end - start,
        glideFrom: prev && move < 1.0 ? prev : undefined,
        glideLen: prev && move < 1.0 ? 12 : 0,
      });
    }
    return plans;
  }
  if (sceneLen < 240) return [{ shot: shots[0], start: 0, len: sceneLen }];
  const reframeAt = Math.round(sceneLen * 0.55);
  let idx = shot2Override ?? -1;
  if (idx < 1 || idx >= shots.length) {
    idx = -1;
    for (let i = 1; i < shots.length; i++) {
      if (!shotRisky(shots[i], scene.chars)) { idx = i; break; }
    }
    if (idx < 0) {
      // Every later shot is risky (a head too close to the lens or
      // between camera and target — e.g. 1230 scene 5, where Sinta's
      // head is 1.28 m from the sawi close-up lens). NEVER cut to a
      // known-bad framing: stay on the wide for the whole scene instead.
      // The push-in still moves the camera, so the shot is not frozen.
      return [{ shot: shots[0], start: 0, len: sceneLen }];
    }
  }
  const second = shots[idx];
  const move = Math.hypot(
    second.pos[0] - shots[0].pos[0], second.pos[1] - shots[0].pos[1], second.pos[2] - shots[0].pos[2],
  );
  const glideLen = move < 2.0 ? 24 : 0;
  return [
    { shot: shots[0], start: 0, len: reframeAt },
    { shot: second, start: reframeAt, len: sceneLen - reframeAt, glideFrom: glideLen ? shots[0] : undefined, glideLen },
  ];
}

// ---- impact kicks (rian/story.ts kickAt, same shape) -------------------------
export type Kick = [number, number]; // [timeSeconds, gain]
export function kickAt(t: number, kicks: Kick[], fps = 30): number {
  let a = 0;
  for (const [t0, g] of kicks) {
    const n = Math.floor((t - t0) * fps + 1e-6);
    if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
  }
  return a;
}

/** Drive the camera for local frame t in a planned scene. */
export function driveCam(
  cam: THREE.PerspectiveCamera,
  plan: ShotPlan[],
  tLocal: number,
  tGlobal: number,
  kicks: Kick[],
  fps = 30,
) {
  let cur = plan[plan.length - 1];
  for (const p of plan) if (tLocal >= p.start && tLocal < p.start + p.len) { cur = p; break; }
  let pos: V3 = [...cur.shot.pos];
  let target: V3 = [...cur.shot.target];
  // glide into the reframe (smootherstep over glideLen frames)
  if (cur.glideFrom && cur.glideLen && tLocal - cur.start < cur.glideLen) {
    const u = glide((tLocal - cur.start) / cur.glideLen);
    pos = [
      cur.glideFrom.pos[0] + (pos[0] - cur.glideFrom.pos[0]) * u,
      cur.glideFrom.pos[1] + (pos[1] - cur.glideFrom.pos[1]) * u,
      cur.glideFrom.pos[2] + (pos[2] - cur.glideFrom.pos[2]) * u,
    ];
    target = [
      cur.glideFrom.target[0] + (target[0] - cur.glideFrom.target[0]) * u,
      cur.glideFrom.target[1] + (target[1] - cur.glideFrom.target[1]) * u,
      cur.glideFrom.target[2] + (target[2] - cur.glideFrom.target[2]) * u,
    ];
  }
  // close-up pull-back (12%): edge props keep a margin (Bu Tini lesson)
  const dx = pos[0] - target[0], dy = pos[1] - target[1], dz = pos[2] - target[2];
  const dist = Math.hypot(dx, dy, dz);
  if (dist < 4.6) {
    pos = [target[0] + dx * 1.12, target[1] + dy * 1.12, target[2] + dz * 1.12];
  }
  // slow exponential push-in toward the target (Rian's dolly/pushK:
  // k = exp(-rate * frames); ~26% closer over a 165-frame shot).
  // noPush: a shot that must keep its full framing to the end (e.g. the
  // 1900 sandi-board close-up — the 2.0 m board only just fits, so the
  // push-in would crop its edges by the end of the shot).
  const k = cur.shot.noPush ? 1 : pushK(tLocal - cur.start, 0.0018);
  pos = [target[0] + (pos[0] - target[0]) * k, target[1] + (pos[1] - target[1]) * k, target[2] + (pos[2] - target[2]) * k];
  // impact kick: look-target offset + tiny roll, 7 frames
  const a = kickAt(tGlobal / fps, kicks, fps);
  const d: V3 = [target[0] - pos[0], target[1] - pos[1], target[2] - pos[2]];
  const L = Math.hypot(...d) || 1;
  const h = Math.hypot(d[0], d[2]) || 1;
  const fov = (cam.fov * Math.PI) / 180;
  const m = (3 / 640) * Math.tan(fov / 2) * L * a;
  const look: V3 = [target[0] - (d[2] / h) * m, target[1] + 0.6 * m, target[2] + (d[0] / h) * m];
  cam.position.set(pos[0], pos[1], pos[2]);
  cam.lookAt(look[0], look[1], look[2]);
  if (a) cam.rotateZ(a * 0.004);
}
