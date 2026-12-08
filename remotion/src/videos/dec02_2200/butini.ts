// Dec02_2200 — teras rumah Bu Lastri, slot 22:00 Rabu 2 Des 2026.
// Dunia three.js (butini.ts) + komposisi (Dec02_2200.tsx); pola disalin
// dari dec01_1600/butini.ts (dapur) + sawit_badak/butini.ts (update loop).
// Dunia: teras kayu rumah Bu Lastri — lantai papan kayu, dinding plester
// krem, pintu rumah + jendela, tiang + balok pergola, lampu gantung kuning
// hangat, pot tanah liat + WIJAYA KUSUMA (prop utama), jam digital "22.00"
// (terbaca utuh di wide beat 2), bulan + bintang (malam), semak kebun.
// STYLE (dikunci 2 Des — hibrida RianShort + @RibutApaSih):
//   - Karakter: flat 2D cutout, kepala bulat SANGAT besar, badan kecil,
//     mata titik, outline hitam TEBAL, warna flat, mulut TERTUTUP
//     (tanpa lip-sync). Gerakan pose-to-pose CEPAT dan tegas, tahan di
//     pose akhir; HINDARI sway/drift sinus lambat.
//   - Lingkungan bertekstur + gradasi + depth (fg/mg/bg): kayu, tanah
//     liat, kelopak putih bergradasi, langit malam berbintang.
//   - Pencahayaan ikut waktu: siang cerah -> malam lampu teras kuning
//     hangat + cahaya bulan biru; pagi hangat keemasan.
//   - Seeded PRNG mulberry32 (seed 20261202) — JANGAN pakai Math.random()
//     tanpa seed di mana pun (anti-kedip).
// Bunga wijaya kusuma: 10 kelopak putih — kuncup (tegak menutup) ->
// mekar (terbuka datar) -> layu (terkulai + mengecil + menguning).
// Buka/tutup mengikuti timing beat 2 (mulai membuka pukul 22.00,
// t lokal 90-160) dan layu di akhir beat 3 + rusak-panas di beat 8.
// Ngengat besar: orbit deterministik mengelilingi bunga (beat 5, 7);
// kelelawar siluet melintas di langit (beat 5, 7); partikel wangi
// naik dari bunga (beat 5, 7).
import * as THREE from "three";
import { STORY, FPS, SCENE_STARTS, SCENE_FRAMES, TOTAL, type PropKind, type PropState } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";

export const BUTINI_FPS = FPS;
export const BUTINI_SCENE_FRAMES = SCENE_FRAMES;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };

const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const basic = (color: number) => new THREE.MeshBasicMaterial({ color });

const mesh = (geo: THREE.BufferGeometry, mat: THREE.Material) => new THREE.Mesh(geo, mat);

// ---------------------------------------------------------------- seeded random
// Deterministic PRNG (mulberry32). NEVER use Math.random() for world
// building: Remotion renders frames in parallel across several browser
// pages, and each page would roll DIFFERENT random textures — consecutive
// frames then alternate between two texture sets and the video visibly
// FLICKERS. A single module-level seeded generator makes every page
// build byte-identical textures.
function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(20261202);
function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const g = c.getContext("2d")!;
  draw(g, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function woodTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#6a4526";
    g.fillRect(0, 0, w, h);
    for (let p = 0; p < 4; p++) {
      const y = p * (h / 4);
      g.fillStyle = "#54331a";
      g.fillRect(0, y, w, 3);
      g.fillStyle = "#7d5533";
      g.fillRect(0, y + 3, w, 5);
    }
    for (let i = 0; i < 90; i++) {
      g.strokeStyle = `rgba(46,26,12,${0.12 + rnd() * 0.2})`;
      g.lineWidth = 1 + rnd() * 2;
      const y = rnd() * h;
      g.beginPath();
      g.moveTo(0, y);
      g.bezierCurveTo(w * 0.3, y + (rnd() - 0.5) * 8, w * 0.7, y + (rnd() - 0.5) * 8, w, y);
      g.stroke();
    }
  });
}

function checkerTexture(c1: string, c2: string): THREE.CanvasTexture {
  return canvasTex(128, 128, (g, w, h) => {
    const s = 32;
    for (let y = 0; y < h / s; y++) {
      for (let x = 0; x < w / s; x++) {
        g.fillStyle = (x + y) % 2 ? c1 : c2;
        g.fillRect(x * s, y * s, s, s);
      }
    }
  });
}

// Dinding teras: plester krem hangat dengan bercak halus (seeded).
function plasterTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#efe0c2";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 10 + rnd() * 36;
      g.fillStyle = `rgba(${200 + rnd() * 30},${170 + rnd() * 25},${120 + rnd() * 20},${0.08 + rnd() * 0.12})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.7, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
  });
}

// Papan nama rumah: papan kayu, teks putih tebal satu baris.
function signRumahTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = "#5a3a1e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#ffffff";
    g.font = "900 84px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("RUMAH BU LASTRI", w / 2, h / 2 + 4);
  });
}

// Jam digital "22.00": digit putih raksasa di papan hijau gelap —
// HARUS TERBACA UTUH di shot lebar beat 2 (papan 2,0 x 0,95 m).
function clockDigitalTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 512, (g, w, h) => {
    g.fillStyle = "#123524";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#e8dcc0";
    g.lineWidth = 10;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#ffffff";
    g.font = "900 300px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("22.00", w / 2, h / 2 + 8);
  });
}

// ---------------------------------------------------------------- characters
// RIANSHORT CHARACTERS. Outfit Bu Lastri: kebaya hijau + sanggul
// (hat "hair", rambut hitam — sanggul = rambut disanggul di toon.ts);
// Ardi: kaos biru, rambut hitam pendek.
const LASTRI_OUTFIT = { jacket: "#2e7d4a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#1a1512", dress: "#2e7d4a", skin: "#f5c9a0" };
const ARDI_OUTFIT = { jacket: "#2a6ac8", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#1a1512", skin: "#f5c9a0" };
const SEED: Record<string, number> = { lastri: 3, ardi: 5 }; // head-shape seeds (1..7 = distinct bean heads)
// Kick 7 frame di awal beat 7 (twist "ratu malam", 60,98 dtk).
const KICKS: Kick[] = [[60.98, 0.9]];

// Buka/tutup bunga per adegan: open 0..1, wilt 0..1.
// S2: kuncup sampai t=90 (15,1 dtk, "Pukul sepuluh malam"), lalu membuka
// selama 70 frame; S3: mekar penuh lalu layu di 40% akhir; S6: menutup;
// S8: layu rusak-panas (terkulai + menguning).
function bloomFor(sceneId: number, t: number, u: number): { open: number; wilt: number } {
  switch (sceneId) {
    case 1: return { open: 0, wilt: 0 };
    case 2: return { open: t < 90 ? 0 : smooth((t - 90) / 70), wilt: 0 };
    case 3: return { open: 1, wilt: u > 0.6 ? smooth((u - 0.6) / 0.4) : 0 };
    case 4: return { open: 0, wilt: 0 };
    case 5: return { open: 1, wilt: 0 };
    case 6: return { open: 0.12, wilt: 0.15 };
    case 7: return { open: 1, wilt: 0 };
    case 8: return { open: 0.35, wilt: 0.7 };
    case 9: return { open: 1, wilt: 0 };
    default: return { open: 1, wilt: 0 };
  }
}

// ---------------------------------------------------------------- teras
// Layout (units): lantai y=0; dinding belakang z=-2.7 (tinggi 3,4 —
// langit + bulan + bintang terlihat DI ATAS dinding); pintu rumah
// (-2.4, 0..2.6); jendela (3.6, 1.9); jam digital (1.4, 2.6);
// papan "RUMAH BU LASTRI" (-2.4, 3.05); pot wijaya kusuma (0.2, 0, 1.0);
// tiang pergola (±3.6, z=1.6) + balok (y=3.35) + lampu gantung (0, 2.85, 1.6);
// Bu Lastri di dekat pintu (-1.35, -0.6); Ardi (1.35, 0.2).
// (r1: x ±1,9 membuat keduanya terpotong di tepi frame pada semua
// shot lebar — push-in Rian mempersempit framing ~24-30% selama shot;
// ±1,35 tetap di dalam frame sampai akhir shot, jarak kepala 2,82 m.)
function buildTeras(): {
  root: THREE.Group;
  bulb: THREE.Mesh;
  bulbLight: THREE.PointLight;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  clock: THREE.Group;
  winGlass: THREE.Mesh;
  stars: THREE.Group;
  moon: THREE.Group;
} {
  const root = new THREE.Group();
  const wood = woodTexture();
  const plaster = plasterTexture();

  // lantai teras papan kayu (tekstur diulang)
  const floorTex = woodTexture();
  floorTex.wrapS = floorTex.wrapT = THREE.RepeatWrapping;
  floorTex.repeat.set(4, 3);
  const floor = mesh(new THREE.PlaneGeometry(14, 11), new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.95 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, 0, 0.8);
  root.add(floor);

  // dinding belakang (plester krem hangat, tinggi 3,4)
  const wall = mesh(new THREE.BoxGeometry(12, 3.4, 0.25), new THREE.MeshStandardMaterial({ map: plaster, roughness: 1 }));
  wall.position.set(0, 1.7, -2.7);
  root.add(wall);
  // lis dinding bawah (wainscot kayu)
  const wains = mesh(new THREE.BoxGeometry(12, 0.7, 0.06), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  wains.position.set(0, 0.35, -2.56);
  root.add(wains);

  // pintu rumah (kayu jati gelap, dua panel + gagang kuningan)
  const doorFrame = mesh(new THREE.BoxGeometry(1.5, 2.8, 0.12), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  doorFrame.position.set(-2.4, 1.4, -2.58);
  root.add(doorFrame);
  const door = mesh(new THREE.BoxGeometry(1.24, 2.6, 0.06), std(0x4a2e18, 0.85));
  door.position.set(-2.4, 1.3, -2.52);
  root.add(door);
  for (const py of [0.75, 1.85]) {
    const panel = mesh(new THREE.BoxGeometry(0.9, 0.8, 0.03), std(0x5a3a22, 0.85));
    panel.position.set(-2.4, py, -2.48);
    root.add(panel);
  }
  const knob = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0xc8a03a, 0.5));
  knob.position.set(-1.95, 1.3, -2.47);
  root.add(knob);
  // tikar anyaman di depan pintu
  const mat = mesh(new THREE.PlaneGeometry(1.5, 0.9), new THREE.MeshStandardMaterial({ map: checkerTexture("#c8a468", "#8a6a3a"), roughness: 1 }));
  mat.rotation.x = -Math.PI / 2;
  mat.position.set(-2.4, 0.012, -1.5);
  root.add(mat);

  // jendela (kanan): bingkai kayu + kaca + jeruji + ambang
  const winFrame = mesh(new THREE.BoxGeometry(1.6, 1.7, 0.1), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  winFrame.position.set(3.6, 1.9, -2.55);
  root.add(winFrame);
  const winGlass = mesh(new THREE.PlaneGeometry(1.4, 1.5), basic(0xffd98a));
  winGlass.position.set(3.6, 1.9, -2.49);
  root.add(winGlass);
  for (const [bx, by, bw, bh] of [[3.6, 1.9, 0.06, 1.5], [3.6, 1.9, 1.4, 0.06]] as const) {
    const bar = mesh(new THREE.BoxGeometry(bw, bh, 0.04), std(0x4a2e1a, 0.9));
    bar.position.set(bx, by, -2.47);
    root.add(bar);
  }
  const sill = mesh(new THREE.BoxGeometry(1.8, 0.07, 0.22), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  sill.position.set(3.6, 1.0, -2.5);
  root.add(sill);

  // papan nama "RUMAH BU LASTRI" di atas pintu
  const boardFrame = mesh(new THREE.BoxGeometry(2.1, 0.56, 0.08), std(0x4a2e18));
  boardFrame.position.set(-2.4, 3.05, -2.58);
  root.add(boardFrame);
  const board = mesh(new THREE.PlaneGeometry(2.0, 0.46), new THREE.MeshStandardMaterial({ map: signRumahTexture(), roughness: 0.85 }));
  board.position.set(-2.4, 3.05, -2.53);
  root.add(board);

  // jam digital "22.00" di dinding (tengah-kanan, besar)
  const clock = new THREE.Group();
  const clockFrame = mesh(new THREE.BoxGeometry(2.1, 1.05, 0.08), std(0x222222, 0.7));
  clock.add(clockFrame);
  const clockFace = mesh(new THREE.PlaneGeometry(2.0, 0.95), new THREE.MeshStandardMaterial({ map: clockDigitalTexture(), roughness: 0.85 }));
  clockFace.position.z = 0.05;
  clock.add(clockFace);
  clock.position.set(1.4, 2.6, -2.55);
  root.add(clock);

  // tiang pergola + balok (atap terbuka — langit terlihat di atas dinding)
  for (const px of [-3.6, 3.6]) {
    const post = mesh(new THREE.BoxGeometry(0.18, 3.35, 0.18), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
    post.position.set(px, 1.675, 1.6);
    root.add(post);
  }
  const beam = mesh(new THREE.BoxGeometry(7.6, 0.22, 0.22), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  beam.position.set(0, 3.35, 1.6);
  root.add(beam);
  // lampu gantung kuning hangat di tengah balok
  const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.45, 6), basic(0x222222));
  cord.position.set(0, 3.12, 1.6);
  root.add(cord);
  const bulb = mesh(new THREE.SphereGeometry(0.11, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffe9b0 }));
  bulb.position.set(0, 2.85, 1.6);
  root.add(bulb);
  const bulbLight = new THREE.PointLight(0xffdf9a, 3.0, 8, 1.6);
  bulbLight.position.set(0, 2.7, 1.8);
  root.add(bulbLight);

  // pot tanaman hias di sisi teras (kiri-kanan)
  for (const [px, pz] of [[-3.2, 0.8], [3.2, 0.6]] as const) {
    const pot = mesh(new THREE.CylinderGeometry(0.3, 0.22, 0.4, 14), std(0xa85a34, 0.9));
    pot.position.set(px, 0.2, pz);
    root.add(pot);
    const bush = mesh(new THREE.SphereGeometry(0.34, 12, 10), std(0x3a7a2e, 0.95));
    bush.scale.y = 0.85;
    bush.position.set(px, 0.62, pz);
    root.add(bush);
    const bush2 = mesh(new THREE.SphereGeometry(0.2, 10, 8), std(0x4a8a35, 0.95));
    bush2.position.set(px + 0.18, 0.75, pz + 0.1);
    root.add(bush2);
  }
  // semak kebun di luar teras (siluet gelap, depth bg)
  for (const [bx, by, bz, br] of [[-5.0, 0.5, 3.8, 0.8], [5.2, 0.45, 3.2, 0.7], [-4.2, 0.4, 4.8, 0.6]] as const) {
    const b = mesh(new THREE.SphereGeometry(br, 12, 10), std(0x2a5a22, 0.95));
    b.scale.y = 0.7;
    b.position.set(bx, by, bz);
    root.add(b);
  }

  // langit malam: bintang + bulan (di atas dinding, z jauh)
  const stars = new THREE.Group();
  for (let i = 0; i < 70; i++) {
    const s = mesh(new THREE.CircleGeometry(0.025 + rnd() * 0.03, 8), basic(0xffffff));
    s.position.set(-8 + rnd() * 16, 3.6 + rnd() * 4.2, -8.5);
    stars.add(s);
  }
  root.add(stars);
  const moon = new THREE.Group();
  const moonDisc = mesh(new THREE.CircleGeometry(0.55, 24), basic(0xf5eeda));
  moon.add(moonDisc);
  for (const [cx, cy, cr] of [[-0.15, 0.12, 0.1], [0.18, -0.15, 0.07], [0.05, 0.3, 0.05]] as const) {
    const crater = mesh(new THREE.CircleGeometry(cr, 12), basic(0xd8cdb0));
    crater.position.set(cx, cy, 0.01);
    moon.add(crater);
  }
  moon.position.set(-4.5, 5.6, -8.5);
  root.add(moon);

  // cahaya: hemi + matahari/bulan + ambient
  const hemi = new THREE.HemisphereLight(0x8a9ac0, 0x2a2a3a, 0.7);
  root.add(hemi);
  const sun = new THREE.DirectionalLight(0x8a9ac0, 0.5);
  sun.position.set(-4, 6, 2);
  root.add(sun);
  const amb = new THREE.AmbientLight(0x3a4a6a, 0.5);
  root.add(amb);

  return { root, bulb, bulbLight, hemi, sun, amb, clock, winGlass, stars, moon };
}

// ---------------------------------------------------------------- wijaya kusuma
// Pot tanah liat + tanaman: batang, daun panjang, satu kuncup kecil
// (tetap tertutup — "kuncup lain"), dan bunga utama 10 kelopak putih
// + benang sari kuning. apply(open, wilt) mengatur kelopak per frame.
export type BungaHandle = {
  group: THREE.Group;
  apply: (open: number, wilt: number) => void;
};

function buildBunga(): BungaHandle {
  const group = new THREE.Group();
  group.position.set(0.2, 0, 1.0);
  // pot tanah liat
  const pot = mesh(new THREE.CylinderGeometry(0.42, 0.3, 0.5, 18), std(0xa85a34, 0.9));
  pot.position.y = 0.25;
  group.add(pot);
  const rim = mesh(new THREE.TorusGeometry(0.42, 0.04, 8, 24), std(0x8a4a28, 0.9));
  rim.rotation.x = Math.PI / 2;
  rim.position.y = 0.5;
  group.add(rim);
  const soil = mesh(new THREE.CircleGeometry(0.38, 18), std(0x3a2a1a, 1));
  soil.rotation.x = -Math.PI / 2;
  soil.position.y = 0.49;
  group.add(soil);
  // batang utama + daun panjang menjuntai
  const stem = mesh(new THREE.CylinderGeometry(0.03, 0.045, 0.65, 8), std(0x3a7a2e, 0.95));
  stem.position.y = 0.8;
  group.add(stem);
  const leafMat = std(0x2e6b26, 0.95);
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2 + 0.3;
    const leaf = mesh(new THREE.SphereGeometry(1, 10, 8), leafMat);
    leaf.scale.set(0.09, 0.015, 0.5);
    leaf.position.set(Math.cos(a) * 0.28, 0.72 + (i % 2) * 0.08, Math.sin(a) * 0.28);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.35;
    group.add(leaf);
  }
  // kuncup lain (kecil, tetap tertutup) di batang samping
  const budStem = mesh(new THREE.CylinderGeometry(0.02, 0.025, 0.3, 8), std(0x3a7a2e, 0.95));
  budStem.position.set(0.32, 0.62, 0.14);
  budStem.rotation.z = -0.5;
  group.add(budStem);
  const bud = mesh(new THREE.SphereGeometry(0.07, 10, 8), std(0x7a9a5a, 0.9));
  bud.scale.set(0.8, 1.6, 0.8);
  bud.position.set(0.4, 0.82, 0.16);
  group.add(bud);

  // bunga utama: pusat kuning + benang sari + 10 kelopak putih
  const head = new THREE.Group();
  head.position.y = 1.14;
  group.add(head);
  const center = mesh(new THREE.SphereGeometry(0.07, 12, 10), std(0xe8c33d, 0.7));
  center.scale.y = 0.6;
  head.add(center);
  const stamenMat = std(0xf2d95a, 0.6);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    const st = mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.16, 6), stamenMat);
    st.position.set(Math.cos(a) * 0.06, 0.07, Math.sin(a) * 0.06);
    st.rotation.z = Math.cos(a) * 0.5;
    st.rotation.x = -Math.sin(a) * 0.5;
    head.add(st);
    const tip = mesh(new THREE.SphereGeometry(0.014, 8, 6), basic(0xffe98a));
    tip.position.set(Math.cos(a) * 0.1, 0.13, Math.sin(a) * 0.1);
    head.add(tip);
  }
  const petalMat = new THREE.MeshStandardMaterial({ color: 0xf8f4e8, roughness: 0.75 });
  const petalWhite = new THREE.Color(0xf8f4e8);
  const petalWilt = new THREE.Color(0xcbb98f);
  const petals: THREE.Mesh[] = [];
  for (let i = 0; i < 10; i++) {
    const holder = new THREE.Group();
    holder.rotation.y = (i / 10) * Math.PI * 2;
    const p = mesh(new THREE.SphereGeometry(1, 12, 8), petalMat);
    p.scale.set(0.085, 0.014, 0.24);
    p.position.set(0, 0, 0.13);
    holder.add(p);
    head.add(holder);
    petals.push(p);
  }
  const tmpColor = new THREE.Color();
  const apply = (open: number, wilt: number) => {
    // kelopak: tertutup = ujung tegak ke atas (-1,35 rad), mekar = datar
    // (-0,12 rad), layu = terkulai ke bawah (+0,55 rad) + mengecil.
    const tilt = lerp(-1.35, -0.12, open) + wilt * 0.7;
    const s = 1 - wilt * 0.15;
    for (const p of petals) {
      p.rotation.x = tilt;
      p.scale.set(0.085 * s, 0.014 * s, 0.24 * s);
    }
    tmpColor.copy(petalWhite).lerp(petalWilt, wilt);
    petalMat.color.copy(tmpColor);
    head.scale.setScalar(1 + open * 0.15);
  };
  return { group, apply };
}

// ---------------------------------------------------------------- ngengat
// Ngengat besar: badan cokelat + dua sayap krem berbintik. Posisi orbit
// deterministik mengelilingi bunga (dari frame global f) — bukan drift.
// Skala 1,8 (r1: skala 1,0 hampir tak terlihat di shot lebar — hanya
// bercak cokelat kecil; di close-up f2100 sudah terbaca, 1,8x tetap wajar).
function buildNgengat(): { group: THREE.Group; wingL: THREE.Group; wingR: THREE.Group } {
  const group = new THREE.Group();
  group.scale.setScalar(1.8);
  const body = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0x6a4a2e, 0.9));
  body.scale.set(1, 1, 2.6);
  group.add(body);
  const headM = mesh(new THREE.SphereGeometry(0.035, 8, 6), std(0x4a3220, 0.9));
  headM.position.z = 0.14;
  group.add(headM);
  const wingMat = std(0xe8dcc0, 0.9);
  const mkWing = (side: number) => {
    const pivot = new THREE.Group();
    const w = mesh(new THREE.SphereGeometry(1, 10, 8), wingMat);
    w.scale.set(0.16, 0.012, 0.11);
    w.position.set(side * 0.16, 0, -0.02);
    pivot.add(w);
    const spot = mesh(new THREE.SphereGeometry(0.03, 8, 6), std(0x6a4a2e, 0.9));
    spot.scale.set(1, 0.4, 1);
    spot.position.set(side * 0.16, 0.012, -0.02);
    pivot.add(spot);
    group.add(pivot);
    return pivot;
  };
  const wingL = mkWing(-1);
  const wingR = mkWing(1);
  return { group, wingL, wingR };
}

// ---------------------------------------------------------------- kelelawar
// Siluet kelelawar jauh di langit: badan + dua sayap segitiga gelap.
function buildKelelawar(): { group: THREE.Group; wingL: THREE.Mesh; wingR: THREE.Mesh } {
  const group = new THREE.Group();
  const mat = basic(0x1a1a22);
  const body = mesh(new THREE.SphereGeometry(0.09, 8, 6), mat);
  body.scale.set(1, 0.7, 1.6);
  group.add(body);
  const wingGeo = new THREE.PlaneGeometry(0.5, 0.22);
  const wingL = mesh(wingGeo, mat);
  wingL.position.x = -0.3;
  group.add(wingL);
  const wingR = mesh(wingGeo, mat);
  wingR.position.x = 0.3;
  group.add(wingR);
  return { group, wingL, wingR };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x16233d);
  private lastri: RianChar;
  private ardi: RianChar;
  private bunga: BungaHandle;
  private ngengat: ReturnType<typeof buildNgengat>;
  private kelelawar: ReturnType<typeof buildKelelawar>;
  private scent: THREE.Mesh[];
  private teras: ReturnType<typeof buildTeras>;
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.teras = buildTeras();
    root.add(this.teras.root);

    // karakter (dibangun sekali, dipose per adegan):
    // lastri = Bu Lastri (kebaya hijau + sanggul),
    // ardi = Ardi (kaos biru, pemuda tetangga).
    this.lastri = new RianChar(LASTRI_OUTFIT, 3);
    this.ardi = new RianChar(ARDI_OUTFIT, 5);
    root.add(this.lastri.group);
    root.add(this.ardi.group);

    // prop utama: wijaya kusuma di pot tanah liat
    this.bunga = buildBunga();
    root.add(this.bunga.group);

    // ngengat + kelelawar (hanya beat 5 & 7)
    this.ngengat = buildNgengat();
    root.add(this.ngengat.group);
    this.kelelawar = buildKelelawar();
    root.add(this.kelelawar.group);

    // partikel wangi: titik cahaya hangat naik dari bunga (beat 5 & 7)
    this.scent = [];
    for (let i = 0; i < 12; i++) {
      const s = mesh(new THREE.SphereGeometry(0.02, 8, 6),
        new THREE.MeshBasicMaterial({ color: 0xfff6c8, transparent: true, opacity: 0.55 }));
      root.add(s);
      this.scent.push(s);
    }
  }

  private charByKey(key: string): RianChar {
    switch (key) {
      case "lastri": return this.lastri;
      case "ardi": return this.ardi;
      default: return this.ardi;
    }
  }

  private setLight(kind: string) {
    const W = this.teras;
    if (kind === "siang") {
      this.background.set(0x9fd4e8);
      W.hemi.intensity = 1.35; W.hemi.color.set(0xffffff); W.hemi.groundColor.set(0x8a7a5a);
      W.sun.intensity = 1.5; W.sun.color.set(0xfff8e8); W.sun.position.set(4, 6, 3);
      W.amb.intensity = 0.45; W.amb.color.set(0x8a7a68);
      W.bulbLight.intensity = 0.5;
      W.winGlass.material = basic(0xbfe3f0);
      W.stars.visible = false; W.moon.visible = false;
    } else if (kind === "pagi") {
      this.background.set(0xffe9b8);
      W.hemi.intensity = 1.15; W.hemi.color.set(0xfff2d8); W.hemi.groundColor.set(0x6a5a48);
      W.sun.intensity = 1.25; W.sun.color.set(0xffe8c0); W.sun.position.set(-5, 4.5, -1);
      W.amb.intensity = 0.45; W.amb.color.set(0x8a7a68);
      W.bulbLight.intensity = 1.0;
      W.winGlass.material = basic(0xffe9a8);
      W.stars.visible = false; W.moon.visible = false;
    } else {
      // malam (default): lampu teras kuning hangat + cahaya bulan biru
      this.background.set(0x16233d);
      W.hemi.intensity = 0.7; W.hemi.color.set(0x8a9ac0); W.hemi.groundColor.set(0x2a2a3a);
      W.sun.intensity = 0.5; W.sun.color.set(0x8a9ac0); W.sun.position.set(-4, 6, 2);
      W.amb.intensity = 0.5; W.amb.color.set(0x3a4a6a);
      W.bulbLight.intensity = 3.0;
      W.winGlass.material = basic(0xffd98a);
      W.stars.visible = true; W.moon.visible = true;
    }
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = clamp01(t / Math.max(1, sceneLen));
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    // Beat 2: siang di awal (kuncup rapat), malam mulai t=90
    // ("Pukul sepuluh malam", 15,1 dtk) — dip 8 frame di tsx menandai
    // pergantian ini (frame 453) dan batas beat (frame 363).
    const light = sceneId === 2 ? (t < 90 ? "siang" : "malam") : scene.light;
    this.setLight(light);

    // Rian camera: long shots, one mid-scene reframe at 55%
    // (glide if small, cut if big), slow exponential push-in, 7-frame
    // kicks at the twist. See ../nov30_rian/rianCam.ts.
    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter: RianChar.faceCamera() memakai
    // cam.position — kalau driveCam belakangan, faceCamera memakai posisi
    // kamera frame SEBELUMNYA (lag 1 frame di video; di renderStill tiap
    // still adalah halaman baru sehingga karakter menghadap arah yang
    // salah dan tampak seperti garis tipis).
    driveCam(cam, plan, t, f, KICKS);

    // sembunyikan semua karakter, tampilkan yang ada di adegan ini
    for (const c of [this.lastri, this.ardi]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY; // NO slow sinusoidal bob: poses change fast and hold, feet planted
      c.faceCamera(cam.position);
    }

    // bunga wijaya kusuma: buka/layu mengikuti adegan
    const { open, wilt } = bloomFor(sceneId, t, u);
    this.bunga.apply(open, wilt);

    // jam digital "22.00": hanya di beat 2 (siang -> malam)
    this.teras.clock.visible = sceneId === 2;

    // ngengat + kelelawar + partikel wangi: hanya beat 5 & 7 (malam)
    const nightBugs = sceneId === 5 || sceneId === 7;
    this.ngengat.group.visible = nightBugs;
    this.kelelawar.group.visible = nightBugs;
    if (nightBugs) {
      const a = f * 0.025 + sceneId;
      this.ngengat.group.position.set(
        0.2 + Math.cos(a) * 0.55,
        1.15 + Math.sin(f * 0.04) * 0.12,
        1.0 + Math.sin(a) * 0.55,
      );
      this.ngengat.group.rotation.y = -a;
      const flap = 0.25 + Math.sin(f * 0.55) * 0.55;
      this.ngengat.wingL.rotation.z = flap;
      this.ngengat.wingR.rotation.z = -flap;
      this.kelelawar.group.position.set(-7 + ((f * 0.03) % 14), 5.2 + Math.sin(f * 0.02) * 0.4, -6);
      this.kelelawar.wingL.rotation.z = Math.sin(f * 0.4) * 0.4;
      this.kelelawar.wingR.rotation.z = -Math.sin(f * 0.4) * 0.4;
    }
    this.scent.forEach((s, i) => {
      s.visible = nightBugs;
      if (!nightBugs) return;
      const ang = i * 2.4 + f * 0.008;
      s.position.set(
        0.2 + Math.cos(ang) * 0.28,
        1.15 + ((f * 0.006 + i * 0.13) % 1) * 0.85,
        1.0 + Math.sin(ang) * 0.28,
      );
    });

    void this.lastScene;
    this.lastScene = sceneId;
  }
}
