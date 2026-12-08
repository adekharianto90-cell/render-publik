// BuTiniShort — story config.
// PLACEHOLDER story = the Bu Tini reference video (orange-battery clock).
// The VO is the reference video's own audio (public/vo-butini.mp3, 88.72 s);
// the composition is 100 s (3000 frames), so the last ~11 s are a silent tail.
// HOW TO MAKE A 29 NOV VIDEO (modular — no code changes beyond these files):
//   1. Replace STORY.scenes below with the new story's 10 scenes (pick
//      prop + propState + clockTime per scene; see riset-29-nov-2026.md).
//   2. Replace captions.ts with captions timed to the new VO.
//   3. Replace the VO file (STORY.voFile) in remotion/public/.
//   4. Render a 10 s proof scene, check the frame, then render full via
//      GitHub Actions (render-butini.yml).
// The world (butini.ts) already models all six mystery props:
//   jamJeruk | gelas | sendok | tape | tanaman | kain
// and the analog wall clock (clockTime, e.g. "06:30") for the 29 Nov stories.
// CAMERA (user, 27 Nov 20:03 WIB): "Untuk setiap jeda menggunakan frame
// gambar yang berbeda" + "Angle kamera juga berpindah pindah" — every scene
// carries a `shots` list (shots[0] = the base `cam` framing). butini.ts cuts
// hard between shots at every VO pause (caption gaps >= 0.2 s, min shot
// 1.2 s), so the framing/angle changes several times inside each scene:
// close-up <-> medium <-> wide, front / side / low / high. A scene with no
// VO gets one mid-scene cut. Shots are part of the scene config, so a new
// 29 Nov story just lists its own shots per scene.
import { CAPTIONS, captionAt } from "./captions";

export const FPS = 30;
export const SCENE_FRAMES = 300;
export type PropKind = "jamJeruk" | "gelas" | "sendok" | "tape" | "tanaman" | "kain";
export type PropState = "segar" | "layu" | "gagal";
export type LightKind = "pagi" | "siang" | "sore" | "malam";
export type Expr = "calm" | "worried" | "suspicious" | "angry" | "smile" | "sad" | "shock";
export type CharSpec = {
  key: string; // tini | fajar | wati | sari | ninik | slamet
  x: number;
  y?: number; // lift behind the counter so the mouth clears the prop
  z?: number; // default -0.3 (behind the counter); 2.2 = in front of the stall
  ry?: number;
  expr?: Expr;
  action?: string; // idle | holdLimes | point | nod | shakeHead | armsCrossed | lookClock | wave | leanIn
};
export type CamDef = { pos: [number, number, number]; target: [number, number, number]; push?: number };
export type SceneDef = {
  id: number;
  name: string;
  light: LightKind;
  chars: CharSpec[];
  prop: PropKind;
  propState: PropState;
  digitalTime?: string | null; // orange-clock digits (placeholder story)
  clockTime?: string | null; // analog wall clock (29 Nov stories)
  hand?: "in" | "take" | null; // hand entering from the top of frame
  handX?: number;
  handShot?: number; // ROUND 3: shot index during which the hand descends (scene 2 shot B); without it the hand descends over the whole scene
  cam: CamDef; // shot A (opening framing)
  shots?: CamDef[]; // all shots for this scene, shots[0] must equal cam
};

export const STORY: { title: string; voFile: string; scenes: SceneDef[] } = {
  title: "Jam Jeruk Bu Tini (placeholder — cerita referensi)",
  voFile: "vo-butini.mp3",
  scenes: [
    {
      id: 1, name: "close-up jam jeruk 06:59", light: "pagi", chars: [],
      prop: "jamJeruk", propState: "segar", digitalTime: "06:59", clockTime: null,
      cam: { pos: [-0.1, 1.55, 3.4], target: [-0.1, 1.18, 0.9], push: 0.06 },
      shots: [
        { pos: [-0.1, 1.55, 3.4], target: [-0.1, 1.18, 0.9], push: 0.06 },
        { pos: [0.0, 1.7, 3.45], target: [-0.12, 1.22, 0.9], push: 0.04 },
      ],
    },
    {
      id: 2, name: "Bu Tini pegang dua jeruk", light: "pagi",
      chars: [{ key: "tini", x: -0.1, y: 0.3, expr: "smile", action: "holdLimes" }],
      prop: "jamJeruk", propState: "segar", digitalTime: "07:00", clockTime: null,
      hand: "in", handX: 0.15, handShot: 1, // ROUND 3: giant hand descends in shot B (ref15.jpg)
      cam: { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.85, 5.5], target: [-0.1, 1.42, 0], push: 0.08 },
        { pos: [0.25, 1.62, 4.25], target: [0.08, 1.28, 0.4], push: 0.05 },
        { pos: [1.7, 1.9, 4.8], target: [-0.1, 1.45, 0], push: 0.06 },
        { pos: [-1.4, 1.3, 4.6], target: [0, 1.55, 0], push: 0.06 },
      ],
    },
    {
      id: 3, name: "Fajar curiga", light: "pagi",
      chars: [{ key: "fajar", x: 0, y: 0.3, expr: "suspicious", action: "armsCrossed" }],
      prop: "jamJeruk", propState: "segar", digitalTime: "07:00", clockTime: null,
      cam: { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.0], target: [0, 1.4, 0], push: 0.08 },
        { pos: [0, 1.65, 3.9], target: [0, 1.35, 0.2], push: 0.05 },
        { pos: [-1.6, 1.85, 4.6], target: [0, 1.42, 0], push: 0.06 },
      ],
    },
    {
      id: 4, name: "tiga ibu-ibu menggosip", light: "pagi",
      chars: [
        { key: "wati", x: -0.95, z: 2.2, ry: 0.3, expr: "worried", action: "leanIn" },
        { key: "sari", x: 0, z: 2.2, expr: "calm", action: "nod" },
        { key: "ninik", x: 0.95, z: 2.2, ry: -0.3, expr: "worried", action: "leanIn" },
      ],
      prop: "jamJeruk", propState: "segar", digitalTime: "07:00", clockTime: null,
      cam: { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
      shots: [
        { pos: [0, 1.7, 6.8], target: [0, 1.3, 1.6], push: 0.05 },
        { pos: [0, 1.6, 5.6], target: [-0.5, 1.25, 1.9], push: 0.05 },
        { pos: [1.4, 1.75, 5.8], target: [0.5, 1.28, 1.9], push: 0.05 },
        { pos: [0, 2.3, 6.4], target: [0, 1.2, 1.8], push: 0.04 },
      ],
    },
    {
      id: 5, name: "jeruk keriput, jam pucat", light: "sore", chars: [],
      prop: "jamJeruk", propState: "layu", digitalTime: "07:13", clockTime: null,
      cam: { pos: [-0.1, 1.55, 3.4], target: [-0.1, 1.18, 0.9], push: 0.06 },
      shots: [
        { pos: [-0.1, 1.55, 3.4], target: [-0.1, 1.18, 0.9], push: 0.06 },
        { pos: [1.1, 1.5, 3.2], target: [-0.1, 1.2, 0.9], push: 0.04 },
        { pos: [-0.1, 1.25, 3.8], target: [-0.1, 1.35, 0.9], push: 0.05 },
      ],
    },
    {
      id: 6, name: "Fajar mencabut jeruk", light: "siang",
      chars: [{ key: "fajar", x: 0.9, y: 0.3, ry: -0.4, expr: "smile" }],
      prop: "jamJeruk", propState: "segar", digitalTime: "07:13", clockTime: null,
      hand: "take", handX: 0.15,
      cam: { pos: [0, 1.8, 5.2], target: [0.1, 1.35, 0.5], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.2], target: [0.1, 1.35, 0.5], push: 0.06 },
        { pos: [0.15, 1.75, 4.7], target: [0.15, 1.32, 0.6], push: 0.05 },
        { pos: [-1.3, 1.85, 4.9], target: [0.3, 1.4, 0.5], push: 0.06 },
      ],
    },
    {
      id: 7, name: "jam padam, Bu Tini sedih", light: "sore",
      chars: [{ key: "tini", x: 0, y: 0.3, expr: "sad", action: "shakeHead" }],
      prop: "jamJeruk", propState: "gagal", digitalTime: null, clockTime: null,
      cam: { pos: [0, 1.8, 5.1], target: [0, 1.35, 0.2], push: 0.08 },
      shots: [
        { pos: [0, 1.8, 5.1], target: [0, 1.35, 0.2], push: 0.08 },
        { pos: [0, 1.65, 4.0], target: [0, 1.3, 0.3], push: 0.05 },
        { pos: [1.6, 1.85, 4.7], target: [0, 1.4, 0.2], push: 0.06 },
      ],
    },
    {
      id: 8, name: "Bu Tini pasang jeruk baru", light: "sore",
      chars: [{ key: "tini", x: 0, y: 0.3, expr: "calm", action: "leanIn" }],
      prop: "jamJeruk", propState: "segar", digitalTime: "07:13", clockTime: null,
      hand: "in", handX: 0.15,
      cam: { pos: [0, 1.8, 5.1], target: [0.1, 1.35, 0.5], push: 0.06 },
      shots: [
        { pos: [0, 1.8, 5.1], target: [0.1, 1.35, 0.5], push: 0.06 },
        { pos: [0.1, 1.68, 4.4], target: [-0.12, 1.3, 0.6], push: 0.05 },
        { pos: [-1.5, 1.8, 4.8], target: [0.1, 1.38, 0.5], push: 0.06 },
      ],
    },
    {
      id: 9, name: "close-up jeruk segar, jam menyala", light: "pagi", chars: [],
      prop: "jamJeruk", propState: "segar", digitalTime: "07:13", clockTime: null,
      cam: { pos: [-0.1, 1.55, 3.4], target: [-0.1, 1.18, 0.9], push: 0.06 },
      shots: [
        { pos: [-0.1, 1.55, 3.4], target: [-0.1, 1.18, 0.9], push: 0.06 },
        { pos: [0.0, 1.7, 3.45], target: [-0.12, 1.25, 0.9], push: 0.04 },
        { pos: [1.2, 1.45, 3.3], target: [-0.1, 1.22, 0.9], push: 0.05 },
        { pos: [-0.1, 1.2, 3.7], target: [-0.1, 1.35, 0.9], push: 0.05 },
      ],
    },
    {
      id: 10, name: "warung damai, Fajar menyuapi jam", light: "pagi",
      chars: [
        { key: "tini", x: -0.7, y: 0.3, expr: "smile" },
        { key: "fajar", x: 0.7, y: 0.3, expr: "smile", action: "nod" },
      ],
      prop: "jamJeruk", propState: "segar", digitalTime: "07:13", clockTime: null,
      cam: { pos: [0, 2.2, 8.0], target: [0, 1.45, 0], push: 0.05 },
      shots: [
        { pos: [0, 2.2, 8.0], target: [0, 1.45, 0], push: 0.05 },
        { pos: [0, 1.9, 6.4], target: [0, 1.4, 0], push: 0.05 },
      ],
    },
  ],
};

export const SCENES = STORY.scenes;
export const TOTAL = SCENES.length * SCENE_FRAMES; // 3000 frames = 100 s
export const sceneAt = (f: number): number => Math.min(SCENES.length, Math.floor(f / SCENE_FRAMES) + 1);
export { CAPTIONS, captionAt };
