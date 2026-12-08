// DarnoShortV2 story — "Pak Darno dan Ember Hijau" (kampung-story-short).
// v2: characters MOVE. Same beats, timings, captions and payoff numbers as
// v1 (TOTAL 104.33 dtk = 3130 frame, 1080x1920, 30 fps). What changed:
// the backgrounds are CLEAN plates (people removed from the approved
// stills: darno-bg1/2/3.jpg) and the stickmen are drawn in code
// (Stickman.tsx) and animated pose-to-pose per beat. Beat 5 keeps the
// original still4 (no people in it) with a code mango dropping in.
// VO Bodi asli: 5 file, total 104.33 dtk, span kata 0.00-104.18 dtk
// (word timings: faster-whisper small, id — lihat captions.ts di ../darno).
// VO di repo hanya placeholder bisu public/vo-darno.mp3; VO asli
// di-mux lokal setelah unduh render.
// Payoff numbers exact: 25 buah/hari, 750 buah, 750 x Rp4.000 =
// Rp3.000.000, modal Rp40.000, untung Rp2.960.000.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "../darno/captions";
import { Pose } from "./Stickman";

export const FPS = 30;
export const TOTAL = 3130;
export const DARNO_V2_FRAMES = TOTAL;

export type Beat = {
  id: number;
  name: string;
  start: number;
  end: number;
  still: string; // clean background plate
  night: boolean;
};

export const BEATS: Beat[] = [
  { id: 1, name: "hook: aturan kampung, ember hijau diletakkan", start: 0, end: 16.44, still: "darno-bg1.jpg", night: false },
  { id: 2, name: "eskalasi: mangga jatuh, tetangga curiga", start: 16.44, end: 42.63, still: "darno-bg2.jpg", night: false },
  { id: 3, name: "balasan: jaring, mengintip malam, pasrah", start: 42.63, end: 64.52, still: "darno-bg2.jpg", night: true },
  { id: 4, name: "payoff: 25/hari, 750 buah, Rp3 JT", start: 64.52, end: 93.78, still: "darno-bg3.jpg", night: false },
  { id: 5, name: "closing: ember hijau masih di sana", start: 93.78, end: 104.33, still: "darno-bg1.jpg", night: false },
  // Beat 5 memakai bg1 (bukan still4): still4 punya satu mangga BEKU
  // di udara — di v2 mangga jatuh digerakkan di kode, jadi latarnya
  // harus bersih dari mangga beku. bg1: halaman bersih, ember kosong,
  // dahan mangga di atas — callback yang sama.
];

export const STORY = {
  title: "Pak Darno dan Ember Hijau #viral",
  voFile: "vo-darno.mp3",
};

export const beatAt = (t: number): Beat => {
  for (const b of BEATS) if (t >= b.start && t < b.end) return b;
  return BEATS[BEATS.length - 1];
};

// Shot ~3 dtk di dalam satu beat: push-in 1.00 -> 1.06, pan kecil
// bergantian arah per shot (sama seperti v1 — kamera ikut bergerak,
// karakternya juga bergerak di dalam frame).
export const shotAt = (t: number): { still: string; scale: number; tx: number; ty: number; night: boolean } => {
  const beat = beatAt(t);
  const shotLen = 3;
  const shotIndex = Math.floor((t - beat.start) / shotLen);
  const shotStart = beat.start + shotIndex * shotLen;
  const shotEnd = Math.min(shotStart + shotLen, beat.end);
  const p = Math.min(1, Math.max(0, (t - shotStart) / Math.max(0.01, shotEnd - shotStart)));
  const dir = shotIndex % 2 === 0 ? 1 : -1;
  return {
    still: beat.still,
    scale: 1 + 0.06 * p,
    tx: dir * 14 * p,
    ty: -10 * p,
    night: beat.night,
  };
};

// ---- Pose keyframes -----------------------------------------------------
// A keyframe is a pose the character snaps to with an ease-out over
// `dur` seconds, then HOLDS. No slow sinusoidal sway: every move is a
// decisive pose-to-pose change, held at the end. Times are seconds
// inside the beat.
export type Keyframe = { at: number; dur?: number; pose: Partial<Pose> };
export const easeOut = (p: number) => 1 - Math.pow(1 - p, 3);
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;

const NUM_KEYS: (keyof Pose)[] = ["x", "y", "armL", "armR", "legL", "legR", "headRot", "headDy", "crouch"];

export const poseAt = (kfs: Keyframe[], base: Pose, bt: number): Pose => {
  let cur: Pose = { ...base };
  for (let i = 0; i < kfs.length; i++) {
    const kf = kfs[i];
    if (bt < kf.at) break;
    const dur = kf.dur ?? 0.7;
    const p = easeOut(Math.min(1, (bt - kf.at) / dur));
    // "from" is the previous keyframe's final pose, merged over the base.
    const prev: Pose = i === 0 ? base : { ...base, ...kfs.slice(0, i).reduce((acc, k) => ({ ...acc, ...k.pose }), {} as Partial<Pose>) };
    const merged: Pose = { ...prev };
    const m = merged as unknown as Record<string, number | boolean>;
    for (const k of NUM_KEYS) {
      const target = kf.pose[k];
      if (typeof target === "number") m[k] = lerp(prev[k] as number, target, p);
    }
    if (typeof kf.pose.sit === "boolean" && p >= 1) merged.sit = kf.pose.sit;
    cur = merged;
    if (p < 1) break;
  }
  return cur;
};

// Walking legs: two decisive steps per second while walking (not a sway —
// the legs snap between step poses and hold briefly). Returns leg angles
// for a walk phase starting at `walkStart` (beat seconds).
export const walkLegs = (bt: number, walkStart: number): { legL: number; legR: number; armL: number; armR: number; bob: number } => {
  const phase = Math.floor((bt - walkStart) / 0.45) % 2;
  const step = phase === 0 ? 1 : -1;
  return { legL: 32 * step, legR: -32 * step, armL: -24 * step, armR: 24 * step, bob: 6 };
};

export { CAPTIONS, captionAt, KEYWORDS, keywordAt };
