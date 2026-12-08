// DarnoShort — "Pak Darno dan Ember Hijau" (kampung-story-short).
// Deadpan village comedy, stickman characters (large round white head,
// dot eyes, stick limbs) in the 4 approved stills.
// TOTAL 104.33 dtk = 3130 frame, 1080x1920, 30 fps.
// VO Bodi asli: 5 file, total 104.33 dtk (b01 16.44 + b02 26.19 +
// b03 21.89 + b04 29.26 + b05 10.55), span kata 0.00-104.18 dtk
// (word timings: faster-whisper small, id — lihat captions.ts).
// VO di repo hanya placeholder bisu public/vo-darno.mp3; VO asli
// di-mux lokal setelah unduh render.
// Stills: still per beat, hard cut per beat, Ken Burns push-in pelan
// 1.00 -> 1.06 per shot (~3 dtk), pan bergantian. Beat 3 (balasan,
// mengintip tengah malam) memakai still 2 yang sama dengan overlay
// malam biru — tidak ada still malam terpisah.
// Payoff numbers exact: 25 buah/hari, 750 buah, 750 x Rp4.000 =
// Rp3.000.000, modal Rp40.000, untung Rp2.960.000.
import { CAPTIONS, captionAt, KEYWORDS, keywordAt } from "./captions";

export const FPS = 30;
export const TOTAL = 3130;
export const DARNO_FRAMES = TOTAL;

export type Beat = {
  id: number;
  name: string;
  start: number;
  end: number;
  still: string;
  night: boolean;
};

export const BEATS: Beat[] = [
  { id: 1, name: "hook: aturan kampung, ember hijau diletakkan", start: 0, end: 16.44, still: "darno-still1.jpg", night: false },
  { id: 2, name: "eskalasi: mangga jatuh, tetangga curiga", start: 16.44, end: 42.63, still: "darno-still2.jpg", night: false },
  { id: 3, name: "balasan: jaring, mengintip malam, pasrah", start: 42.63, end: 64.52, still: "darno-still2.jpg", night: true },
  { id: 4, name: "payoff: 25/hari, 750 buah, Rp3 JT", start: 64.52, end: 93.78, still: "darno-still3.jpg", night: false },
  { id: 5, name: "closing: ember hijau masih di sana", start: 93.78, end: 104.33, still: "darno-still4.jpg", night: false },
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
// bergantian arah per shot supaya tidak statis.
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

export { CAPTIONS, captionAt, KEYWORDS, keywordAt };
