// RibutRobloxShort — dunia desa + karakter BLOCKY ala Roblox.
// DASAR DUNIA: tes-dunia terverifikasi (test-dunia/src/videos/dunia_ribut/
// dunia.ts) — palet hex eksak, papan nama auto-fit, awan MeshBasicMaterial,
// hemisphere ground netral #a8a080, HDRI kloppenheim_06_puresky_1k via PMREM
// sebagai scene.environment (environmentIntensity 0,3), gedung koperasi
// "DESA MERAH PUTIH / DESA SUKAMAJU", menara jam 8 m (jam 10:10), gerobak
// seblak oranye atap kuning, alun-alun bata, gunung jauh berkabut.
// POLES (penilaian pengguna 30 Nov 15:22 "masih kurang halus"): tekstur PBR
// sungguhan Poly Haven (diffuse + normal + roughness + AO) di semua
// permukaan — rumput berhelai, kayu bergurat, genteng bertekstur, dinding
// plester halus; gunung berlekuk natural (displaced, smooth normals) +
// kabut (fog); awan gugusan bola halus; kanopi pohon bulat halus variatif;
// bayangan lembut PCFSoft; detail kecil (pot, batu, bunga, pagar, jendela
// berbingkai, gagang pintu); gerak halus dunia (awan hanyut, dedaunan
// bergoyang lembut, bendera berkibar) — goyangan HANYA untuk dunia, karakter
// tetap pose-to-pose cepat dan tegas.
// Palet RibutApaSih (pengguna 30 Nov 14:31, sampling frame referensi):
// langit #7ec8f0, rumput #69a32f, atap genteng merah terakota #c0392b,
// dinding krem/putih #f5d6aa, jalan bata cokelat muda, papan nama merah
// #d21f26 teks putih, aksen kuning #ffd21f / oranye #e67e22, kayu #8b5a2b.
// Tekstur Poly Haven (CC0): leafy_grass, brick_pavement_02, clay_roof_tiles
// (genteng merah ASLI — POLES-2, ganti grey_roof_tiles yang di-tint),
// brown_planks_05, clay_plaster (dinding). HDRI kloppenheim_06_puresky_1k
// (siang, PMREM env) + the_sky_is_on_fire_1k (beat 6, PMREM env). Pohon
// island_tree_01 TIDAK dipakai — pohon prosedural bola. Model glTF meja +
// bangku kayu warung.
// Gerakan pose-to-pose CEPAT dan tegas (transisi selesai di 30% pertama
// jendela, tahan 70% sisanya), TANPA sway/drift sinus lambat (karakter).
// Seeded PRNG mulberry32 — JANGAN pakai Math.random() (anti-kedip).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RGBELoader } from "three/addons/loaders/RGBELoader.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { staticFile } from "remotion";
import { BEATS, FPS, shotAt, beatAt } from "./story";
import { inRewind } from "./captions";

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
// Transisi pose-to-pose: 0 sebelum t0, naik 0->1 selama 30% pertama
// jendela (t1-t0), 1 setelahnya (tahan di pose akhir).
const seg = (u: number, t0: number, t1: number): number => {
  if (u <= t0) return 0;
  if (u >= t1) return 1;
  return smooth(((u - t0) / (t1 - t0)) / 0.3);
};

const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const basic = (color: number | string) => new THREE.MeshBasicMaterial({ color });

function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(20261130);

function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const g = c.getContext("2d")!;
  draw(g, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// ---- tekstur fallback prosedural (dipakai bila Poly Haven gagal) ----
function grassCanvas(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#5e8c23";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1600; i++) {
      g.fillStyle = `rgba(${70 + rnd() * 60},${140 + rnd() * 60},${30 + rnd() * 30},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 3 + rnd() * 5);
    }
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(${90 + rnd() * 40},${160 + rnd() * 40},${50 + rnd() * 30},0.25)`;
      g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 14 + rnd() * 30, 10 + rnd() * 20, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
  });
}
function brickCanvas(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#b98d5f";
    g.fillRect(0, 0, w, h);
    for (let row = 0; row < 8; row++) {
      for (let col = 0; col < 4; col++) {
        const x = col * 128 + (row % 2 ? 64 : 0);
        const y = row * 64;
        const v = 180 + rnd() * 50;
        g.fillStyle = `rgb(${v | 0},${(v * 0.72) | 0},${(v * 0.5) | 0})`;
        g.fillRect(x + 3, y + 3, 122, 58);
        g.fillStyle = "rgba(255,240,210,0.25)";
        g.fillRect(x + 3, y + 3, 122, 8);
      }
    }
  });
}
function roofCanvas(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#b8442a";
    g.fillRect(0, 0, w, h);
    for (let row = 0; row < 8; row++) {
      for (let col = 0; col < 8; col++) {
        const x = col * 64, y = row * 64;
        const v = 150 + rnd() * 60;
        g.fillStyle = `rgb(${v | 0},${(v * 0.42) | 0},${(v * 0.25) | 0})`;
        g.beginPath(); g.arc(x + 32, y + 32, 30, 0, Math.PI); g.fill();
        g.fillStyle = "rgba(255,180,120,0.3)";
        g.beginPath(); g.arc(x + 24, y + 22, 12, 0, Math.PI * 2); g.fill();
      }
    }
  });
}
function planksCanvas(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#8a6a42";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 42) {
      g.fillStyle = "rgba(60,40,20,0.5)"; g.fillRect(0, y, w, 4);
      g.fillStyle = "rgba(190,150,100,0.35)"; g.fillRect(0, y + 4, w, 3);
    }
    for (let i = 0; i < 60; i++) {
      g.fillStyle = `rgba(50,32,16,${0.12 + rnd() * 0.2})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 8 + rnd() * 20);
    }
  });
}
function plasterCanvas(): THREE.CanvasTexture {
  // plester halus: noise halus + bintik lembut (bukan warna datar)
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#efe6d2";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 5200; i++) {
      const v = 210 + rnd() * 45;
      g.fillStyle = `rgba(${v | 0},${(v * 0.96) | 0},${(v * 0.85) | 0},${0.25 + rnd() * 0.35})`;
      g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2, 1 + rnd() * 2);
    }
    for (let i = 0; i < 26; i++) {
      g.fillStyle = `rgba(190,175,150,${0.08 + rnd() * 0.1})`;
      g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 12 + rnd() * 30, 8 + rnd() * 20, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
  });
}
// ---------------------------------------------------------------- palet
// Hex eksak dari tes-dunia terverifikasi (sampling frame referensi).
export const PALETTE = {
  sky: "#7ec8f0",
  grass: "#69a32f",
  grassDark: "#4e8c23",
  grassLight: "#8cc24a",
  wallCream: "#f5d6aa",
  wallWhite: "#fff6e0",
  roof: "#c0392b",
  roofDark: "#93301f",
  signRed: "#d21f26",
  signYellow: "#ffd21f",
  cartOrange: "#e67e22",
  wood: "#8b5a2b",
  woodDark: "#5d4126",
  trunk: "#6b4423",
  leaf: "#5e8c23",
  leafLight: "#79b83a",
  leafDark: "#4a7a1e",
  door: "#7a4a21",
  glass: "#2e4a66",
  brickRoad: "#e8c88f",
  mountainNear: "#7fb0a0",
  mountainFar: "#8fb8c9",
  cloud: "#ffffff",
  sun: "#fff3b0",
};

function skyCanvas(fire: boolean): THREE.CanvasTexture {
  return canvasTex(64, 512, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, 0, h);
    if (fire) {
      grad.addColorStop(0, "#4a1408"); grad.addColorStop(0.55, "#c84a12"); grad.addColorStop(1, "#ffb03a");
    } else {
      grad.addColorStop(0, "#3d9be8"); grad.addColorStop(0.6, "#7ec8f0"); grad.addColorStop(1, "#d8f0ff");
    }
    g.fillStyle = grad; g.fillRect(0, 0, w, h);
  });
}
// Papan nama — auto-fit font (tes-dunia): kecilkan sampai teks muat,
// dua baris bila line2 diisi. Kanvas 1024x256 (rasio 4:1) cocok untuk
// papan 6,4x1,6 / 2,2x0,55 / 1,4x0,35.
function signTexture(line1: string, line2: string, bg: string, fg: string): THREE.CanvasTexture {
  return canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = bg;
    g.fillRect(0, 0, w, h);
    g.strokeStyle = fg; g.lineWidth = 10;
    g.strokeRect(14, 14, w - 28, h - 28);
    g.fillStyle = fg;
    g.textAlign = "center"; g.textBaseline = "middle";
    const fit = (text: string, start: number, maxW: number) => {
      let size = start;
      g.font = `900 ${size}px 'DejaVu Sans', Arial, sans-serif`;
      const tw = g.measureText(text).width;
      if (tw > maxW) size = Math.floor((size * maxW) / tw);
      g.font = `900 ${size}px 'DejaVu Sans', Arial, sans-serif`;
    };
    fit(line1, 108, 950);
    g.fillText(line1, w / 2, line2 ? h / 2 - 46 : h / 2);
    if (line2) {
      fit(line2, 62, 900);
      g.fillText(line2, w / 2, h / 2 + 62);
    }
  });
}
function glowTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    const grad = g.createRadialGradient(w / 2, h / 2, 4, w / 2, h / 2, w / 2);
    grad.addColorStop(0, "rgba(190,230,255,0.95)");
    grad.addColorStop(0.35, "rgba(90,180,255,0.5)");
    grad.addColorStop(1, "rgba(40,120,255,0)");
    g.fillStyle = grad; g.fillRect(0, 0, w, h);
  });
}
// Bayangan kontak LEMBUT (POLES-2): gradien radial hitam -> transparan,
// menggantikan lingkaran tepi keras (f2700: elips hitam keras di bawah
// karakter). Dipakai untuk disc bayangan tiap karakter + bayangan
// tertinggal beat 7.
function softShadowTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    const grad = g.createRadialGradient(w / 2, h / 2, 4, w / 2, h / 2, w / 2);
    grad.addColorStop(0, "rgba(0,0,0,0.85)");
    grad.addColorStop(0.55, "rgba(0,0,0,0.35)");
    grad.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = grad; g.fillRect(0, 0, w, h);
  });
}

// ---------------------------------------------------------------- karakter blocky
export type BlockyOpts = {
  shirt: number; pants: number; skin?: number; hair?: number;
  scale?: number; hairStyle?: "flat" | "spiky" | "bun" | "cap";
  skirt?: boolean;
};
export type BlockyPose = {
  armL?: [number, number]; armR?: [number, number]; // [rotX, rotZ]
  legL?: number; legR?: number; // rotX
  headTiltX?: number; headTiltZ?: number;
  tiltX?: number; tiltZ?: number; // badan
  y?: number; ry?: number;
};

const FACE_W = 256;
function drawFace(g: CanvasRenderingContext2D, skin: string, expr: string) {
  g.fillStyle = skin; g.fillRect(0, 0, FACE_W, FACE_W);
  // pipi
  g.fillStyle = "rgba(255,120,120,0.35)";
  g.beginPath(); g.ellipse(62, 168, 20, 12, 0, 0, Math.PI * 2); g.fill();
  g.beginPath(); g.ellipse(194, 168, 20, 12, 0, 0, Math.PI * 2); g.fill();
  g.fillStyle = "#141414";
  g.strokeStyle = "#141414"; g.lineWidth = 7; g.lineCap = "round";
  if (expr === "laugh") {
    // mata tertawa (busur terbalik)
    g.beginPath(); g.arc(82, 118, 16, Math.PI, 0); g.stroke();
    g.beginPath(); g.arc(174, 118, 16, Math.PI, 0); g.stroke();
    // mulut terbuka senyum lebar
    g.fillStyle = "#7a2018";
    g.beginPath(); g.ellipse(128, 178, 34, 22, 0, 0, Math.PI); g.fill();
    g.fillStyle = "#141414";
    g.beginPath(); g.ellipse(128, 168, 34, 12, 0, 0, Math.PI); g.fill();
  } else {
    const eyeR = expr === "shock" ? 17 : 13;
    g.beginPath(); g.arc(82, 112, eyeR, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.arc(174, 112, eyeR, 0, Math.PI * 2); g.fill();
    if (expr === "shock") {
      g.beginPath(); g.ellipse(128, 182, 16, 20, 0, 0, Math.PI * 2); g.fill();
    } else if (expr === "smile") {
      g.beginPath(); g.arc(128, 168, 26, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke();
    } else if (expr === "sad" || expr === "worried") {
      g.beginPath(); g.arc(128, 196, 24, 1.15 * Math.PI, 1.85 * Math.PI); g.stroke();
      // alis miring (khawatir)
      g.beginPath(); g.moveTo(62, 78); g.lineTo(102, 88); g.stroke();
      g.beginPath(); g.moveTo(194, 78); g.lineTo(154, 88); g.stroke();
    } else {
      // calm: garis kecil
      g.beginPath(); g.moveTo(112, 180); g.lineTo(144, 180); g.stroke();
    }
  }
}

// RONDE SUDUT (16:15 WIB, penilaian pengguna "sudutnya masih terlalu tajam"):
// SEMUA sudut 90° dibulatkan. RoundedBoxGeometry dengan radius dijepit ke
// < setengah dimensi terkecil supaya geometri valid (bagian tipis otomatis
// dapat radius kecil). Outline hitam mengikuti sudut bulat via hull BackSide
// sedikit lebih besar — EdgesGeometry pada geometri bulat akan menggambar
// garis faset di tiap segmen lengkung, jadi tidak dipakai lagi. Radius
// seragam per jenis: karakter 0,06–0,10; bangunan 0,08–0,12; props kecil
// 0,05–0,08 (dijepit otomatis untuk bagian tipis).
const OUTLINE_MAT = new THREE.MeshBasicMaterial({ color: 0x111111, side: THREE.BackSide });

function rboxGeo(w: number, h: number, d: number, r: number): RoundedBoxGeometry {
  const rr = Math.max(0.004, Math.min(r, Math.min(w, h, d) * 0.45));
  return new RoundedBoxGeometry(w, h, d, 3, rr);
}

function boxWithEdges(w: number, h: number, d: number, mat: THREE.Material, r = 0.08): THREE.Group {
  const g = new THREE.Group();
  const o = Math.min(0.03, Math.min(w, h, d) * 0.22);
  const hull = new THREE.Mesh(rboxGeo(w + o * 2, h + o * 2, d + o * 2, r + o), OUTLINE_MAT);
  const m = new THREE.Mesh(rboxGeo(w, h, d, r), mat);
  g.add(hull); g.add(m);
  return g;
}

// Kotak bulat TANPA outline (untuk bagian yang tadinya tanpa outline:
// atap, kusen tipis, pagar, kaki meja/bangku).
function rboxMesh(w: number, h: number, d: number, mat: THREE.Material, r = 0.05): THREE.Mesh {
  return new THREE.Mesh(rboxGeo(w, h, d, r), mat);
}

export class BlockyChar {
  readonly group = new THREE.Group();
  private faceCanvas: HTMLCanvasElement;
  private faceTex: THREE.CanvasTexture;
  private head: THREE.Group;
  private torso: THREE.Group;
  private armL: THREE.Group;
  private armR: THREE.Group;
  private legL: THREE.Group;
  private legR: THREE.Group;
  private skin: string;
  private lastExpr = "";

  constructor(o: BlockyOpts) {
    const s = o.scale ?? 1;
    const skin = o.skin ?? 0xf2c79a;
    this.skin = "#" + skin.toString(16).padStart(6, "0");
    // kaki (pivot di pinggul y=0,42)
    const legMat = std(o.pants, 0.9);
    this.legL = new THREE.Group(); this.legL.position.set(-0.14, 0.42, 0);
    const ll = boxWithEdges(0.2, 0.42, 0.22, legMat); ll.position.y = -0.21; this.legL.add(ll);
    this.legR = new THREE.Group(); this.legR.position.set(0.14, 0.42, 0);
    const lr = boxWithEdges(0.2, 0.42, 0.22, legMat); lr.position.y = -0.21; this.legR.add(lr);
    // badan (0,42..0,97) — rok bila skirt
    const torsoH = o.skirt ? 0.62 : 0.55;
    const torsoGeo = o.skirt
      ? new THREE.CylinderGeometry(0.26, 0.36, torsoH, 4)
      : rboxGeo(0.66, torsoH, 0.36, 0.09);
    const torsoMesh = new THREE.Mesh(torsoGeo, std(o.shirt, 0.9));
    this.torso = new THREE.Group();
    this.torso.add(torsoMesh);
    if (o.skirt) {
      // rok kerucut 4 sisi (bentuk tirus, bukan kotak) — outline garis tetap
      this.torso.add(new THREE.LineSegments(new THREE.EdgesGeometry(torsoGeo), new THREE.LineBasicMaterial({ color: 0x111111 })));
    } else {
      // outline hitam mengikuti sudut bulat (hull BackSide)
      this.torso.add(new THREE.Mesh(rboxGeo(0.66 + 0.05, torsoH + 0.05, 0.36 + 0.05, 0.09 + 0.025), OUTLINE_MAT));
    }
    this.torso.position.y = 0.42 + torsoH / 2;
    if (o.skirt) this.torso.rotation.y = Math.PI / 4;
    // lengan (pivot di bahu y=0,92)
    const armMat = std(o.shirt, 0.9);
    this.armL = new THREE.Group(); this.armL.position.set(-0.42, 0.92, 0);
    const al = boxWithEdges(0.18, 0.5, 0.2, armMat); al.position.y = -0.25; this.armL.add(al);
    // tangan kulit di ujung lengan
    const handL = boxWithEdges(0.18, 0.12, 0.2, std(skin, 0.9)); handL.position.y = -0.52; this.armL.add(handL);
    this.armR = new THREE.Group(); this.armR.position.set(0.42, 0.92, 0);
    const ar = boxWithEdges(0.18, 0.5, 0.2, armMat); ar.position.y = -0.25; this.armR.add(ar);
    const handR = boxWithEdges(0.18, 0.12, 0.2, std(skin, 0.9)); handR.position.y = -0.52; this.armR.add(handR);
    // kepala kotak besar 0,62 (pusat y=1,28)
    this.faceCanvas = document.createElement("canvas");
    this.faceCanvas.width = FACE_W; this.faceCanvas.height = FACE_W;
    this.faceTex = new THREE.CanvasTexture(this.faceCanvas);
    this.faceTex.colorSpace = THREE.SRGBColorSpace;
    const skinMat = std(skin, 0.85);
    const faceMat = new THREE.MeshStandardMaterial({ map: this.faceTex, roughness: 0.85 });
    // kepala kotak BULAT (r 0,09): RoundedBoxGeometry tidak punya grup
    // material, jadi wajah dipindah ke bidang datar di depan muka (muka
    // depan kotak bulat tetap datar di tengah, bidang 0,54 muat di area
    // datar 0,44 + sedikit menempel di lengkung — celah < 0,02, tak terlihat)
    const headMesh = new THREE.Mesh(rboxGeo(0.62, 0.62, 0.62, 0.09), skinMat);
    const headHull = new THREE.Mesh(rboxGeo(0.67, 0.67, 0.67, 0.115), OUTLINE_MAT);
    const facePlane = new THREE.Mesh(new THREE.PlaneGeometry(0.54, 0.54), faceMat);
    facePlane.position.z = 0.315;
    this.head = new THREE.Group();
    this.head.add(headHull); this.head.add(headMesh); this.head.add(facePlane);
    this.head.position.y = 1.28;
    // rambut / topi
    const hairMat = std(o.hair ?? 0x1a1512, 0.95);
    if (o.hairStyle === "cap") {
      const cap = boxWithEdges(0.64, 0.1, 0.64, std(0xd83a2a, 0.9)); cap.position.y = 0.34; this.head.add(cap);
      const brim = boxWithEdges(0.64, 0.05, 0.2, std(0xd83a2a, 0.9)); brim.position.set(0, 0.3, 0.38); this.head.add(brim);
    } else if (o.hairStyle === "bun") {
      const top = boxWithEdges(0.64, 0.12, 0.64, hairMat); top.position.y = 0.33; this.head.add(top);
      const bun = new THREE.Mesh(new THREE.SphereGeometry(0.14, 12, 10), hairMat);
      bun.position.set(0, 0.44, -0.18); this.head.add(bun);
    } else if (o.hairStyle === "spiky") {
      const top = boxWithEdges(0.64, 0.14, 0.64, hairMat); top.position.y = 0.33; this.head.add(top);
      for (const [x, z] of [[-0.18, 0], [0, 0], [0.18, 0]] as const) {
        const spike = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.22, 4), hairMat);
        spike.position.set(x, 0.48, z); this.head.add(spike);
      }
    } else {
      const top = boxWithEdges(0.64, 0.12, 0.64, hairMat); top.position.y = 0.33; this.head.add(top);
      const back = boxWithEdges(0.64, 0.3, 0.1, hairMat); back.position.set(0, 0.15, -0.28); this.head.add(back);
    }
    this.group.add(this.legL, this.legR, this.torso, this.armL, this.armR, this.head);
    // bayangan kontak LEMBUT (POLES-2): bidang gradien radial, bukan
    // lingkaran tepi keras (f2700: elips hitam keras di bawah karakter)
    const shadow = new THREE.Mesh(
      new THREE.PlaneGeometry(1.3, 1.3),
      new THREE.MeshBasicMaterial({ map: softShadowTexture(), transparent: true, opacity: 0.32, depthWrite: false })
    );
    shadow.rotation.x = -Math.PI / 2; shadow.position.y = 0.015;
    this.group.add(shadow);
    this.group.scale.setScalar(s);
    this.setExpr("calm");
  }

  setExpr(expr: string) {
    if (expr === this.lastExpr) return;
    this.lastExpr = expr;
    const g = this.faceCanvas.getContext("2d")!;
    drawFace(g, this.skin, expr);
    this.faceTex.needsUpdate = true;
  }

  setPose(p: BlockyPose) {
    const [alx, alz] = p.armL ?? [0, 0];
    const [arx, arz] = p.armR ?? [0, 0];
    this.armL.rotation.set(alx, 0, alz);
    this.armR.rotation.set(arx, 0, arz);
    this.legL.rotation.x = p.legL ?? 0;
    this.legR.rotation.x = p.legR ?? 0;
    this.head.rotation.x = p.headTiltX ?? 0;
    this.head.rotation.z = p.headTiltZ ?? 0;
    this.group.rotation.x = p.tiltX ?? 0;
    this.group.rotation.z = p.tiltZ ?? 0;
    if (p.ry !== undefined) this.group.rotation.y = p.ry;
  }
}

// ---------------------------------------------------------------- props
function buildHouse(roofMat: THREE.Material, wallMat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const walls = boxWithEdges(3.4, 2.4, 2.8, wallMat, 0.1);
  walls.position.y = 1.2; g.add(walls);
  // atap miring genteng merah (dua bidang)
  for (const s of [-1, 1]) {
    const slab = rboxMesh(3.9, 0.12, 1.9, roofMat, 0.05);
    slab.position.set(0, 3.0, s * 0.75);
    slab.rotation.x = s * 0.5;
    g.add(slab);
  }
  const ridge = rboxMesh(3.9, 0.14, 0.22, std(0x8a3420), 0.06);
  ridge.position.set(0, 3.5, 0); g.add(ridge);
  // pintu kecil + gagang + jendela persegi berbingkai silang
  const door = boxWithEdges(0.9, 1.6, 0.08, std(0x6b4a2f, 0.9));
  door.position.set(-0.7, 0.8, 1.42); g.add(door);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0xd8b25a, 0.4));
  knob.position.set(-0.38, 0.85, 1.48); g.add(knob);
  for (const wx of [0.7, 1.35]) {
    const frame = boxWithEdges(0.8, 0.8, 0.06, std(0xffffff, 0.9));
    frame.position.set(wx, 1.6, 1.41); g.add(frame);
    const win = new THREE.Mesh(new THREE.PlaneGeometry(0.64, 0.64), std(0x3a6a9a, 0.4));
    win.position.set(wx, 1.6, 1.45); g.add(win);
    // palang silang jendela (detail)
    const barV = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.64, 0.02), std(0xffffff, 0.9));
    barV.position.set(wx, 1.6, 1.47); g.add(barV);
    const barH = new THREE.Mesh(new THREE.BoxGeometry(0.64, 0.05, 0.02), std(0xffffff, 0.9));
    barH.position.set(wx, 1.6, 1.47); g.add(barH);
  }
  return g;
}

// Atap piramida (menara jam + koperasi) — cone 4 sisi, diputar 45°.
function pyramidRoofGeo(w: number, h: number, d: number): THREE.ConeGeometry {
  const geo = new THREE.ConeGeometry(Math.max(w, d) * 0.72, h, 4);
  geo.rotateY(Math.PI / 4);
  geo.scale(w / (Math.max(w, d) * 0.72) / Math.SQRT2, 1, d / (Math.max(w, d) * 0.72) / Math.SQRT2);
  return geo;
}

// Gedung koperasi "DESA MERAH PUTIH / DESA SUKAMAJU" (tes-dunia): kotak
// 10x4,4 m, atap piramida genteng, papan nama 6,4x1,6 m.
function buildKoperasi(roofMat: THREE.Material, wallMat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const walls = boxWithEdges(10, 4.4, 5.5, wallMat, 0.12);
  walls.position.y = 2.2; g.add(walls);
  const roof = new THREE.Mesh(pyramidRoofGeo(10.7, 1.9, 6.2), roofMat);
  roof.position.y = 5.35; g.add(roof);
  const door = boxWithEdges(1.2, 2.2, 0.1, std(0x6b4a2f, 0.9));
  door.position.set(0, 1.1, 2.8); g.add(door);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0xd8b25a, 0.4));
  knob.position.set(0.4, 1.1, 2.88); g.add(knob);
  for (const wx of [-3.2, 3.2]) {
    const frame = boxWithEdges(1.1, 1.2, 0.08, std(0xffffff, 0.9));
    frame.position.set(wx, 2.6, 2.78); g.add(frame);
    const win = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.0), std(0x3a6a9a, 0.4));
    win.position.set(wx, 2.6, 2.83); g.add(win);
    const barV = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1.0, 0.02), std(0xffffff, 0.9));
    barV.position.set(wx, 2.6, 2.85); g.add(barV);
    const barH = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.06, 0.02), std(0xffffff, 0.9));
    barH.position.set(wx, 2.6, 2.85); g.add(barH);
  }
  // papan nama: papan belakang kotak bulat (bukan bidang datar saja)
  const signBack = boxWithEdges(6.5, 1.7, 0.06, std(0xd21f26, 0.9), 0.05);
  signBack.position.set(0, 3.8, 2.81); g.add(signBack);
  const sign = new THREE.Mesh(
    new THREE.PlaneGeometry(6.4, 1.6),
    new THREE.MeshStandardMaterial({ map: signTexture("DESA MERAH PUTIH", "DESA SUKAMAJU", PALETTE.signRed, "#ffffff"), roughness: 0.85 })
  );
  sign.position.set(0, 3.8, 2.86); g.add(sign);
  return g;
}

// Menara jam 8 m (tes-dunia): badan 2,6x8 m, atap piramida merah, jam 10:10.
function buildClockTower(roofMat: THREE.Material, wallMat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const body = boxWithEdges(2.6, 8, 2.6, wallMat, 0.1);
  body.position.y = 4; g.add(body);
  const roof = new THREE.Mesh(pyramidRoofGeo(3.4, 1.8, 3.4), roofMat);
  roof.position.y = 8.9; g.add(roof);
  const face = new THREE.Mesh(
    new THREE.CircleGeometry(0.95, 32),
    new THREE.MeshStandardMaterial({ map: clockTexture(), roughness: 0.7 })
  );
  face.position.set(0, 7.2, 1.36); g.add(face);
  const door = boxWithEdges(1.0, 1.9, 0.1, std(0x6b4a2f, 0.9));
  door.position.set(0, 0.95, 1.36); g.add(door);
  return g;
}

function clockTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#ffffff";
    g.beginPath(); g.arc(w / 2, h / 2, 246, 0, Math.PI * 2); g.fill();
    g.strokeStyle = "#1a1a1a"; g.lineWidth = 16;
    g.beginPath(); g.arc(w / 2, h / 2, 238, 0, Math.PI * 2); g.stroke();
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      const x1 = w / 2 + Math.sin(a) * 200, y1 = h / 2 - Math.cos(a) * 200;
      const x2 = w / 2 + Math.sin(a) * 222, y2 = h / 2 - Math.cos(a) * 222;
      g.lineWidth = i % 3 === 0 ? 18 : 9;
      g.beginPath(); g.moveTo(x1, y1); g.lineTo(x2, y2); g.stroke();
    }
    // jarum 10:10
    g.lineWidth = 22;
    g.beginPath(); g.moveTo(w / 2, h / 2); g.lineTo(w / 2 - 110, h / 2 - 80); g.stroke();
    g.lineWidth = 16;
    g.beginPath(); g.moveTo(w / 2, h / 2); g.lineTo(w / 2 + 140, h / 2 - 100); g.stroke();
    g.fillStyle = "#1a1a1a";
    g.beginPath(); g.arc(w / 2, h / 2, 22, 0, Math.PI * 2); g.fill();
  });
}

function buildTree(h: number, r: number): { group: THREE.Group; canopies: THREE.Mesh[] } {
  const g = new THREE.Group();
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.2, h, 12), std(0x7a5230, 1));
  trunk.position.y = h / 2; g.add(trunk);
  const greens = [0x5e8c23, 0x6a9a2a, 0x54801e, 0x79b83a];
  // kanopi BULAT halus: 5 bola variatif, segmen banyak (halus, bukan low-poly)
  const blobs: [number, number, number, number][] = [
    [0, h + 0.7, 0, r], [-r * 0.55, h + 0.25, 0.1, r * 0.68], [r * 0.55, h + 0.3, -0.1, r * 0.7],
    [0, h + 1.3, 0, r * 0.62], [-r * 0.3, h + 0.9, r * 0.35, r * 0.5], [r * 0.35, h + 1.0, -r * 0.3, r * 0.48],
  ];
  const canopies: THREE.Mesh[] = [];
  blobs.forEach(([x, y, z, br], i) => {
    const b = new THREE.Mesh(new THREE.SphereGeometry(br, 24, 18), std(greens[i % 4], 1));
    b.position.set(x, y, z); b.scale.y = 0.85; g.add(b);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(b.geometry, 24), new THREE.LineBasicMaterial({ color: 0x2a4a10, transparent: true, opacity: 0.3 }));
    e.position.copy(b.position); e.scale.copy(b.scale); g.add(e);
    canopies.push(b);
  });
  return { group: g, canopies };
}

function buildWarung(plankMat: THREE.Material, roofMat: THREE.Material, wallMat: THREE.Material): { group: THREE.Group; roof: THREE.Group; counter: THREE.Group } {
  const g = new THREE.Group();
  // tiang + meja konter kayu
  for (const [x, z] of [[-1.4, -0.9], [1.4, -0.9], [-1.4, 0.9], [1.4, 0.9]] as const) {
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.6, 8), std(0x5d4128));
    post.position.set(x, 1.3, z); g.add(post);
  }
  const counter = new THREE.Group();
  const top = boxWithEdges(3.2, 0.12, 1.6, plankMat); top.position.y = 1.0; counter.add(top);
  const front = boxWithEdges(3.2, 0.9, 0.1, plankMat); front.position.set(0, 0.5, 0.78); counter.add(front);
  g.add(counter);
  // dinding belakang krem (plester) + atap genteng
  const back = boxWithEdges(3.2, 2.2, 0.12, wallMat);
  back.position.set(0, 1.1, -0.95); g.add(back);
  const roof = new THREE.Group();
  for (const s of [-1, 1]) {
    const slab = rboxMesh(3.8, 0.1, 1.9, roofMat, 0.045);
    slab.position.set(0, 3.0, s * 0.8);
    slab.rotation.x = s * 0.45;
    roof.add(slab);
  }
  roof.position.y = 0;
  g.add(roof);
  // papan nama merah teks putih (menghadap +z, ke arah kamera) — 2,2 m
  // supaya muat utuh di shot medium (r4: papan 2,6 m terpotong di frame)
  // papan belakang kotak bulat di belakang bidang teks
  const signBack = boxWithEdges(2.3, 0.65, 0.06, std(0xd21f26, 0.9), 0.05);
  signBack.position.set(0, 2.2, 0.99); g.add(signBack);
  const sign = new THREE.Mesh(
    new THREE.PlaneGeometry(2.2, 0.55),
    new THREE.MeshStandardMaterial({ map: signTexture("WARUNG TANTE MIRA", "", PALETTE.signRed, "#ffffff"), roughness: 0.85 })
  );
  sign.position.set(0, 2.2, 1.03); g.add(sign);
  return { group: g, roof, counter };
}

// Gerobak seblak (tes-dunia + frame referensi 5): badan ORANYE, atap kuning
// datar miring (bukan payung kerucut — kerucut masuk frame di f1350 r4),
// papan nama kuning teks hitam dua baris, 4 roda.
function buildGerobak(): THREE.Group {
  const g = new THREE.Group();
  const body = boxWithEdges(1.5, 0.7, 0.9, std(0xe67e22, 0.9));
  body.position.y = 0.75; g.add(body);
  const top = boxWithEdges(1.6, 0.08, 1.0, std(0x8a6a42, 0.9));
  top.position.y = 1.14; g.add(top);
  // roda (4) + gagang
  for (const s of [-1, 1]) {
    for (const sz of [-0.42, 0.42]) {
      const wheel = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.1, 18), std(0x222222, 0.9));
      wheel.rotation.x = Math.PI / 2; wheel.position.set(s * 0.55, 0.28, sz); g.add(wheel);
    }
  }
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.0, 8), std(0x5d4128));
  handle.rotation.z = 1.1; handle.position.set(0.9, 0.6, 0); g.add(handle);
  // atap kuning datar miring + 4 tiang — atap di y 2,6 (r6: atap y 2,3
  // menutupi papan nama warung di wide api beat 6; papan nama warung
  // puncaknya y 2,475, jadi atap gerobak harus di atasnya)
  const roof = rboxMesh(1.9, 0.08, 1.3, std(0xffd21f, 0.9), 0.035);
  roof.position.set(0, 2.6, 0); roof.rotation.z = 0.08; g.add(roof);
  for (const sx of [-1, 1]) {
    for (const sz of [-0.55, 0.55]) {
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.45, 8), std(0x8b5a2b));
      post.position.set(sx * 0.8, 1.9, sz); g.add(post);
    }
  }
  // papan nama gerobak (kuning, dua baris — sama seperti referensi)
  // papan belakang kotak bulat di belakang bidang teks
  const signBack = boxWithEdges(1.5, 0.45, 0.06, std(0xffd21f, 0.9), 0.05);
  signBack.position.set(0, 1.85, 0.65); g.add(signBack);
  const sign = new THREE.Mesh(
    new THREE.PlaneGeometry(1.4, 0.35),
    new THREE.MeshStandardMaterial({ map: signTexture("SEBLAK TANTE MIRA", "LEVEL 1 - 30", PALETTE.signYellow, "#222222"), roughness: 0.85 })
  );
  sign.position.set(0, 1.85, 0.69); g.add(sign);
  return g;
}

function buildBike(): THREE.Group {
  const g = new THREE.Group();
  const tireMat = std(0x222222, 0.9);
  const frameMat = std(0x2a7a4a, 0.7);
  for (const x of [-0.55, 0.55]) {
    const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.045, 10, 24), tireMat);
    wheel.position.set(x, 0.32, 0); g.add(wheel);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.06, 10), std(0x888888, 0.5));
    hub.rotation.x = Math.PI / 2; hub.position.set(x, 0.32, 0); g.add(hub);
  }
  const bar = (x1: number, y1: number, x2: number, y2: number) => {
    const len = Math.hypot(x2 - x1, y2 - y1);
    const m = rboxMesh(len, 0.05, 0.05, frameMat, 0.02);
    m.position.set((x1 + x2) / 2, (y1 + y2) / 2, 0);
    m.rotation.z = Math.atan2(y2 - y1, x2 - x1);
    g.add(m);
  };
  bar(-0.55, 0.32, 0.1, 0.75); bar(0.55, 0.32, 0.1, 0.75); bar(-0.55, 0.32, 0.55, 0.32);
  bar(0.1, 0.75, 0.35, 0.95); bar(0.1, 0.75, -0.15, 0.95);
  const seat = boxWithEdges(0.34, 0.07, 0.16, std(0x3a2a1a, 0.9)); seat.position.set(-0.15, 0.98, 0); g.add(seat);
  const grip = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 8), std(0x222222));
  grip.rotation.x = Math.PI / 2; grip.position.set(0.38, 0.97, 0); g.add(grip);
  return g;
}

function buildMotor(): THREE.Group {
  const g = new THREE.Group();
  const body = boxWithEdges(1.15, 0.42, 0.42, std(0xd83a2a, 0.8));
  body.position.y = 0.55; g.add(body);
  const seat = boxWithEdges(0.55, 0.1, 0.34, std(0x222222, 0.9));
  seat.position.set(-0.15, 0.8, 0); g.add(seat);
  // roda: cakram menghadap +-Z (profil samping terbaca dari kamera selatan;
  // POLES-2: sebelumnya rotation.z membuat cakram menghadap +-X sehingga
  // dari depan motor hanya terbaca sebagai balok merah kecil)
  for (const x of [-0.45, 0.45]) {
    const wheel = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.12, 18), std(0x222222, 0.9));
    wheel.rotation.x = Math.PI / 2; wheel.position.set(x, 0.26, 0); g.add(wheel);
  }
  const light = boxWithEdges(0.08, 0.14, 0.2, std(0xffe9b0, 0.4));
  light.position.set(0.6, 0.6, 0); g.add(light);
  // setang melintang (sumbu Z) — sejajar arah pandang profil
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 8), std(0x333333));
  handle.rotation.x = Math.PI / 2; handle.position.set(0.5, 0.85, 0); g.add(handle);
  return g;
}

function buildGoose(): THREE.Group {
  const g = new THREE.Group();
  const white = std(0xf4f1ea, 0.95);
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.42, 18, 14), white);
  body.scale.set(0.85, 0.75, 1.25); body.position.y = 0.55; g.add(body);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.13, 0.62, 10), white);
  neck.position.set(0, 1.05, 0.42); neck.rotation.x = 0.35; g.add(neck);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.16, 14, 12), white);
  head.position.set(0, 1.38, 0.55); g.add(head);
  const beak = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.24, 10), std(0xf28c1a, 0.8));
  beak.rotation.x = Math.PI / 2; beak.position.set(0, 1.36, 0.75); g.add(beak);
  for (const s of [-1, 1]) {
    const eye = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 8), basic(0x111111));
    eye.position.set(s * 0.1, 1.44, 0.66); g.add(eye);
    const wing = rboxMesh(0.08, 0.3, 0.55, white, 0.035);
    wing.position.set(s * 0.36, 0.62, -0.05); wing.rotation.z = s * 0.5; g.add(wing);
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.3, 6), std(0xf28c1a, 0.8));
    leg.position.set(s * 0.14, 0.15, 0); g.add(leg);
  }
  return g;
}

function buildBowl(): THREE.Group {
  const g = new THREE.Group();
  const bowl = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.16, 0.18, 18), std(0xd83a2a, 0.8));
  bowl.position.y = 0.09; g.add(bowl);
  const food = new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.23, 0.04, 18), std(0xf28c1a, 0.9));
  food.position.y = 0.19; g.add(food);
  return g;
}

function buildFire(): { group: THREE.Group; light: THREE.PointLight; smoke: THREE.Mesh[] } {
  const g = new THREE.Group();
  const light = new THREE.PointLight(0xff7a1a, 60, 16, 1.6);
  light.position.set(0, 1.6, 0); g.add(light);
  const flameCols = [0xffd21f, 0xff7a1a, 0xe83a10];
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2;
    const r = 0.5 + rnd() * 0.7;
    const cone = new THREE.Mesh(
      new THREE.ConeGeometry(0.32 + rnd() * 0.2, 1.1 + rnd() * 0.9, 8),
      new THREE.MeshBasicMaterial({ color: flameCols[i % 3], transparent: true, opacity: 0.9 })
    );
    cone.position.set(Math.sin(a) * r, 0.8 + rnd() * 0.5, Math.cos(a) * r);
    g.add(cone);
  }
  // bara di bawah
  const embers = new THREE.Mesh(new THREE.CircleGeometry(1.3, 20), new THREE.MeshBasicMaterial({ color: 0xff5a10 }));
  embers.rotation.x = -Math.PI / 2; embers.position.y = 0.06; g.add(embers);
  // asap: 5 gumpalan ABU-ABU GELAP (MeshBasicMaterial — tidak kena cahaya
  // oranye api, jadi tetap abu-abu, bukan oranye), bentuk nyaris bulat
  // (icosahedron, bukan bola pipih), rapat di atas atap warung saja.
  // r4: 8 bola pipih tersebar horizontal terbaca sebagai "balon".
  const smoke: THREE.Mesh[] = [];
  for (let i = 0; i < 5; i++) {
    const s = new THREE.Mesh(
      new THREE.IcosahedronGeometry(0.5 + rnd() * 0.35, 1),
      new THREE.MeshBasicMaterial({ color: 0x4a4a4a, transparent: true, opacity: 0.32 })
    );
    s.position.set(-0.9 + rnd() * 1.8, 3.4 + i * 0.55, -0.7 + rnd() * 1.4);
    s.scale.set(1.1, 0.9, 1);
    s.rotation.set(rnd() * 3, rnd() * 3, 0);
    g.add(s); smoke.push(s);
  }
  return { group: g, light, smoke };
}

// Gunung berlekuk HALUS (POLES-2): kubah LatheGeometry (profil seperempat
// elips, 48 segmen, normal halus — TIDAK ada titik kutub di puncak seperti
// bola sehingga TIDAK ada garis radial/faset yang terlihat (f2280: gunung
// bola pipih menampilkan alur radial + pola segitiga). Didorong lebih jauh
// (z -44..-52) + kabut lebih tebal supaya tepi pegunungan larut lembut.
// Setiap gunung = 2 kubah tumpang tindih (punggung berlapis).
function buildMountainRange(): THREE.Group {
  const g = new THREE.Group();
  const domeGeo = (r: number, h: number): THREE.LatheGeometry => {
    const pts: THREE.Vector2[] = [];
    const N = 24;
    for (let i = 0; i <= N; i++) {
      const a = (i / N) * (Math.PI / 2);
      pts.push(new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * h));
    }
    return new THREE.LatheGeometry(pts, 48);
  };
  const defs: [number, number, number, number, number][] = [
    // x, z, r, tinggi, warna
    [-30, -48, 14, 11, 0xa3c4d4], [-10, -52, 17, 13, 0x93b8a8],
    [12, -50, 15, 12, 0xa3c4d4], [32, -46, 12, 10, 0x93b8a8],
    [-42, -44, 11, 9, 0x8fb8c9],
  ];
  for (const [x, z, r, h, c] of defs) {
    const mat = new THREE.MeshStandardMaterial({ color: c, roughness: 1, flatShading: false });
    const m1 = new THREE.Mesh(domeGeo(r, h), mat);
    m1.scale.z = 0.8;
    m1.position.set(x, -0.4, z);
    g.add(m1);
    const m2 = new THREE.Mesh(domeGeo(r * 0.62, h * 0.85), mat);
    m2.scale.z = 0.8;
    m2.position.set(x + r * 0.62, -0.4, z - 1.5);
    g.add(m2);
  }
  return g;
}

// Awan halus (POLES): gugusan 4 bola putih (MeshBasicMaterial — tidak
// memantulkan hijau rumput dari hemisphere, perbaikan tes-dunia).
function buildCloud(s: number): THREE.Group {
  const cl = new THREE.Group();
  for (const [ox, oy, oz, r] of [[0, 0, 0, 1], [-1.1, -0.15, 0.2, 0.7], [1.1, -0.1, -0.1, 0.75], [0.3, 0.35, 0, 0.65]] as const) {
    const b = new THREE.Mesh(new THREE.SphereGeometry(r * s, 16, 12), basic(PALETTE.cloud));
    b.position.set(ox * s, oy * s, oz * s);
    b.scale.y = 0.45;
    cl.add(b);
  }
  return cl;
}

// Tiang bendera merah-putih (tes-dunia) — bendera berkibar (wave di update).
function buildFlag(): { group: THREE.Group; red: THREE.Mesh; white: THREE.Mesh } {
  const g = new THREE.Group();
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.11, 6.5, 12), std(0xe8e8e8, 0.5));
  pole.position.set(0, 3.25, 0); g.add(pole);
  const redGeo = new THREE.PlaneGeometry(1.7, 0.55, 8, 2);
  const red = new THREE.Mesh(redGeo, new THREE.MeshStandardMaterial({ color: 0xd21f26, side: THREE.DoubleSide, roughness: 0.9 }));
  red.position.set(0.9, 6.0, 0); g.add(red);
  const whiteGeo = new THREE.PlaneGeometry(1.7, 0.55, 8, 2);
  const white = new THREE.Mesh(whiteGeo, new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: 0.9 }));
  white.position.set(0.9, 5.45, 0); g.add(white);
  return { group: g, red, white };
}

// Detail kecil pengisi ruang kosong (POLES): pot terakota + tanaman,
// batu, bunga, pagar piket — di tepi, JANGAN di jalur kamera/karakter
// (jalan z 1,5, jalur lari z 4, depan warung).
function buildSmallProps(): THREE.Group {
  const g = new THREE.Group();
  // pot terakota + tanaman hijau
  for (const [x, z] of [[-6.9, -4.4], [-3.1, -4.5], [-9.6, -5.6], [-4.6, -9.2], [4.6, -9.2]] as const) {
    const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.18, 0.32, 12), std(0xb4552a, 0.95));
    pot.position.set(x, 0.16, z); g.add(pot);
    const plant = new THREE.Mesh(new THREE.SphereGeometry(0.26, 12, 10), std(0x5e8c23, 1));
    plant.scale.y = 0.8; plant.position.set(x, 0.48, z); g.add(plant);
    const plant2 = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), std(0x79b83a, 1));
    plant2.position.set(x + 0.12, 0.58, z + 0.05); g.add(plant2);
  }
  // batu abu-abu
  for (const [x, z, r] of [[6, 7, 0.28], [-7, 5.5, 0.22], [10.5, 2, 0.3], [-11, -1, 0.24], [3, -6, 0.2], [-2, 8.5, 0.26]] as const) {
    const stone = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), std(0x9a9a92, 1));
    stone.position.set(x, r * 0.55, z);
    stone.rotation.set(rnd() * 3, rnd() * 3, 0);
    g.add(stone);
  }
  // batu + bunga di tepi selatan alun-alun (POLES-2: foreground shot
  // wide beat 6 (f2280) terlalu kosong — batu kecil + bunga di rim plaza,
  // jauh dari jalur jalan/lari karakter)
  for (const [x, z, r] of [[2.5, 7.5, 0.22], [4, 8.0, 0.26], [0.5, 8.2, 0.2]] as const) {
    const stone = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), std(0x9a9a92, 1));
    stone.position.set(x, 0.03 + r * 0.45, z);
    stone.rotation.set(rnd() * 3, rnd() * 3, 0);
    g.add(stone);
  }
  for (const [x, z] of [[1.5, 7.8], [3.5, 7.3]] as const) {
    for (let i = 0; i < 3; i++) {
      const fx = x + (rnd() - 0.5) * 0.7, fz = z + (rnd() - 0.5) * 0.5;
      const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.3, 6), std(0x4a7a1e, 1));
      stem.position.set(fx, 0.18, fz); g.add(stem);
      const bloom = new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), std([0xe84a7a, 0xffd21f, 0xffffff][i % 3], 0.9));
      bloom.position.set(fx, 0.37, fz); g.add(bloom);
    }
  }
  // rumpun bunga kecil (tepi jalan)
  for (const [x, z] of [[-2, 3.4], [4, 3.4], [7.5, 0.6], [-6, 2.9], [-9, 7.5], [10, 6.5], [-1.5, 8.5], [6.5, -5.5], [-11, -3], [3, -8]] as const) {
    for (let i = 0; i < 3; i++) {
      const fx = x + (rnd() - 0.5) * 0.7, fz = z + (rnd() - 0.5) * 0.5;
      const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.3, 6), std(0x4a7a1e, 1));
      stem.position.set(fx, 0.15, fz); g.add(stem);
      const bloom = new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), std([0xe84a7a, 0xffd21f, 0xffffff][i % 3], 0.9));
      bloom.position.set(fx, 0.34, fz); g.add(bloom);
    }
  }
  // pagar piket putih (sisi barat, tepi kiri frame — bukan di depan subjek)
  const fenceLen = 5;
  const n = Math.floor(fenceLen / 0.55);
  for (let i = 0; i < n; i++) {
    const p = rboxMesh(0.12, 0.9, 0.05, std(0xffffff, 0.9), 0.022);
    p.position.set(-8.6, 0.45, -1 + i * 0.55); g.add(p);
  }
  for (const y of [0.3, 0.7]) {
    const rail = rboxMesh(0.04, 0.08, fenceLen, std(0xffffff, 0.9), 0.018);
    rail.position.set(-8.6, y, 1.25); g.add(rail);
  }
  // 2 bangku kecil (stool) merah + biru di dekat gerobak (referensi frame 5)
  for (const [x, z, c] of [[-5.1, 0.5, 0xd83a2a], [-7.3, 0.4, 0x2a6ad8]] as const) {
    const stool = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.22, 0.45, 12), std(c, 0.9));
    stool.position.set(x, 0.225, z); g.add(stool);
  }
  return g;
}

// Rumpun rumput 3D + bercak warna lembut (POLES-2): lapangan tidak lagi
// bidang datar (f2700) — 110 rumpun rumput (InstancedMesh, 1 draw call,
// tanpa bayangan) + 12 bercak hijau tua/muda transparan. Penolakan: jalan,
// alun-alun, setapak, jalur lari, area warung — supaya tidak menutupi
// subjek atau jalur kamera/karakter.
function buildGrassTufts(): THREE.Group {
  const g = new THREE.Group();
  const ok = (x: number, z: number): boolean => {
    if (z > 0.2 && z < 2.8 && Math.abs(x) < 12) return false; // jalan bata
    if (Math.hypot(x, z - 1) < 7.8) return false; // alun-alun
    if (z > 3 && z < 5 && x > 2 && x < 9) return false; // jalur lari
    if (x > -7.5 && x < -2 && z > -5.5 && z < 0.5) return false; // warung
    if (Math.hypot(x + 3.5, z + 0.6) < 2.5) return false; // setapak
    return true;
  };
  const spots: [number, number][] = [];
  for (let i = 0; i < 400 && spots.length < 110; i++) {
    const x = (rnd() - 0.5) * 44;
    const z = (rnd() - 0.5) * 44;
    if (Math.hypot(x, z) > 21) continue;
    if (!ok(x, z)) continue;
    spots.push([x, z]);
  }
  const geo = new THREE.ConeGeometry(0.07, 0.34, 5);
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1 });
  const inst = new THREE.InstancedMesh(geo, mat, spots.length * 3);
  const m = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const e = new THREE.Euler();
  const sc = new THREE.Vector3();
  const pos = new THREE.Vector3();
  const col = new THREE.Color();
  const greens = [0x5e8c23, 0x6a9a2a, 0x54801e, 0x79b83a, 0x4a7a1e];
  let idx = 0;
  for (const [x, z] of spots) {
    for (let b = 0; b < 3; b++) {
      const h = 0.8 + rnd() * 0.5;
      e.set((rnd() - 0.5) * 0.5, rnd() * Math.PI, (rnd() - 0.5) * 0.5);
      q.setFromEuler(e);
      sc.set(0.8 + rnd() * 0.6, h, 0.8 + rnd() * 0.6);
      pos.set(x + (rnd() - 0.5) * 0.16, 0.17 * h, z + (rnd() - 0.5) * 0.16);
      m.compose(pos, q, sc);
      inst.setMatrixAt(idx, m);
      col.setHex(greens[Math.floor(rnd() * greens.length)]);
      inst.setColorAt(idx, col);
      idx++;
    }
  }
  inst.count = idx;
  inst.castShadow = false;
  inst.receiveShadow = false;
  inst.instanceMatrix.needsUpdate = true;
  if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
  g.add(inst);
  // bercak warna lembut (lingkaran datar transparan di atas rumput)
  for (let i = 0; i < 12; i++) {
    const x = (rnd() - 0.5) * 36;
    const z = (rnd() - 0.5) * 36;
    if (Math.hypot(x, z) > 19) continue;
    if (!ok(x, z)) continue;
    const patch = new THREE.Mesh(
      new THREE.CircleGeometry(1.5 + rnd() * 2.5, 20),
      new THREE.MeshBasicMaterial({ color: rnd() > 0.5 ? 0x4a7a1e : 0x8cc24a, transparent: true, opacity: 0.16, depthWrite: false })
    );
    patch.rotation.x = -Math.PI / 2;
    patch.position.set(x, 0.012, z);
    g.add(patch);
  }
  return g;
}

// ---------------------------------------------------------------- dunia
export class RibutWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x7cc4f2);
  private aldi: BlockyChar;
  private dito: BlockyChar;
  private sari: BlockyChar;
  private mira: BlockyChar;
  private warga1: BlockyChar;
  private warga2: BlockyChar;
  private pakrt: BlockyChar;
  private hemi: THREE.HemisphereLight;
  private sun: THREE.DirectionalLight;
  private amb: THREE.AmbientLight;
  private skyDome: THREE.Mesh;
  private skyDay: THREE.CanvasTexture;
  private skyFire: THREE.CanvasTexture;
  private warungRoof: THREE.Group;
  private fire: ReturnType<typeof buildFire>;
  private blueGlow: THREE.Mesh;
  private blueLight: THREE.PointLight;
  private motor: THREE.Group;
  private bike: THREE.Group;
  private goose: THREE.Group;
  private bowl: THREE.Group;
  private splash: THREE.Group;
  private kneeBlood: THREE.Mesh;
  private shadowLag: THREE.Mesh;
  private tableProc: THREE.Group;
  private benchProc: THREE.Group;
  private grassMat: THREE.MeshStandardMaterial;
  private roadMat: THREE.MeshStandardMaterial;
  private roofMat: THREE.MeshStandardMaterial;
  private plankMat: THREE.MeshStandardMaterial;
  private wallMat: THREE.MeshStandardMaterial;
  private wallMatWhite: THREE.MeshStandardMaterial;
  private plazaMat: THREE.MeshStandardMaterial;
  private envDayRT: THREE.WebGLRenderTarget | null = null;
  private envFireRT: THREE.WebGLRenderTarget | null = null;
  private envLoaded = false;
  private scene: THREE.Scene | null = null;
  private clouds: THREE.Group[] = [];
  private leafSway: { mesh: THREE.Mesh; bx: number; by: number; bz: number; phase: number; amp: number }[] = [];
  private flagRed: THREE.Mesh | null = null;
  private flagWhite: THREE.Mesh | null = null;
  private flagRedBase: Float32Array | null = null;
  private flagWhiteBase: Float32Array | null = null;

  constructor() {
    const root = this.root;
    // pencahayaan LEMBUT (poles): matahari 2,0 + hemisphere ground netral
    // #a8a080 (perbaikan tes-dunia — awan/dinding tidak kehijauan) +
    // ambient lembut 0,55 + environment PMREM 0,3 (di loadEnv).
    this.hemi = new THREE.HemisphereLight(0xf2f8ff, 0xa8a080, 1.1);
    this.sun = new THREE.DirectionalLight(0xfff2d0, 2.0);
    this.sun.position.set(6, 8, 6);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    this.sun.shadow.camera.left = -16;
    this.sun.shadow.camera.right = 16;
    this.sun.shadow.camera.top = 16;
    this.sun.shadow.camera.bottom = -16;
    this.sun.shadow.camera.near = 0.5;
    this.sun.shadow.camera.far = 30;
    this.sun.shadow.bias = -0.0004;
    this.sun.shadow.normalBias = 0.02;
    this.amb = new THREE.AmbientLight(0x9ab0c0, 0.55);
    root.add(this.hemi, this.sun, this.amb);

    // langit: kubah gradien (langit selalu kubah — HDRI dipakai sebagai
    // environment PMREM, bukan background)
    this.skyDay = skyCanvas(false);
    this.skyFire = skyCanvas(true);
    this.skyDome = new THREE.Mesh(
      new THREE.SphereGeometry(46, 24, 16),
      new THREE.MeshBasicMaterial({ map: this.skyDay, side: THREE.BackSide, fog: false })
    );
    root.add(this.skyDome);

    // tanah rumput + jalan bata + alun-alun bata + setapak
    // (uv2 disalin dari uv supaya aoMap PBR bekerja)
    // POLES-2: lapangan diperbesar (r 22 -> 34) + repeat tekstur rumput
    // 8 -> 20 (ubin 3,4 m, bukan 5,5 m) + normalScale 0,6 -> 0,9 supaya
    // tekstur leafy_grass TERBACA, bukan bidang hijau datar (f2700).
    this.grassMat = new THREE.MeshStandardMaterial({ map: grassCanvas(), roughness: 1 });
    const grassTex = this.grassMat.map!;
    grassTex.wrapS = grassTex.wrapT = THREE.RepeatWrapping; grassTex.repeat.set(20, 20);
    const groundGeo = new THREE.CircleGeometry(34, 64);
    groundGeo.setAttribute("uv2", groundGeo.attributes.uv);
    const ground = new THREE.Mesh(groundGeo, this.grassMat);
    ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; root.add(ground);
    this.roadMat = new THREE.MeshStandardMaterial({ map: brickCanvas(), roughness: 1 });
    const roadTex = this.roadMat.map!;
    roadTex.wrapS = roadTex.wrapT = THREE.RepeatWrapping; roadTex.repeat.set(12, 2);
    const roadGeo = new THREE.PlaneGeometry(24, 2.6);
    roadGeo.setAttribute("uv2", roadGeo.attributes.uv);
    const road = new THREE.Mesh(roadGeo, this.roadMat);
    road.rotation.x = -Math.PI / 2; road.position.set(0, 0.03, 1.5); road.receiveShadow = true; root.add(road);
    // alun-alun bata (tes-dunia, r 7,5) — di bawah jalan (y 0,015 < 0,03)
    this.plazaMat = new THREE.MeshStandardMaterial({ map: brickCanvas(), roughness: 1 });
    const plazaTex = this.plazaMat.map!;
    plazaTex.wrapS = plazaTex.wrapT = THREE.RepeatWrapping; plazaTex.repeat.set(10, 10);
    const plazaGeo = new THREE.CircleGeometry(7.5, 48);
    plazaGeo.setAttribute("uv2", plazaGeo.attributes.uv);
    const plaza = new THREE.Mesh(plazaGeo, this.plazaMat);
    plaza.rotation.x = -Math.PI / 2; plaza.position.set(0, 0.015, 1); plaza.receiveShadow = true; root.add(plaza);
    const pathGeo = new THREE.PlaneGeometry(2.2, 4.5);
    pathGeo.setAttribute("uv2", pathGeo.attributes.uv);
    const path = new THREE.Mesh(pathGeo, this.roadMat);
    path.rotation.x = -Math.PI / 2; path.position.set(-3.5, 0.032, -0.6); path.rotation.z = 0.35; path.receiveShadow = true; root.add(path);

    // dinding plester halus (PBR clay_plaster di loadAssets; fallback
    // prosedural di bawah) — krem + putih
    this.wallMat = new THREE.MeshStandardMaterial({ map: plasterCanvas(), color: 0xf5d6aa, roughness: 1 });
    const wallTex = this.wallMat.map!;
    wallTex.wrapS = wallTex.wrapT = THREE.RepeatWrapping; wallTex.repeat.set(2, 1);
    this.wallMatWhite = new THREE.MeshStandardMaterial({ map: plasterCanvas(), color: 0xfff6e0, roughness: 1 });
    const wallTexW = this.wallMatWhite.map!;
    wallTexW.wrapS = wallTexW.wrapT = THREE.RepeatWrapping; wallTexW.repeat.set(2, 1);

    // rumah-rumah (dinding plester krem/putih, atap genteng merah)
    this.roofMat = new THREE.MeshStandardMaterial({ map: roofCanvas(), roughness: 0.95 });
    const houseSpecs: [number, number, number, THREE.MeshStandardMaterial][] = [
      [-8, -7, 0.3, this.wallMat], [7, -7.5, -0.2, this.wallMat],
      [9, 0.5, -1.2, this.wallMatWhite], [-9, 3.5, 1.0, this.wallMatWhite],
    ];
    for (const [x, z, ry, wm] of houseSpecs) {
      const h = buildHouse(this.roofMat, wm);
      h.position.set(x, 0, z); h.rotation.y = ry; root.add(h);
    }
    // gedung koperasi + menara jam (tes-dunia) di latar utara — papan nama
    // koperasi terlihat lewat celah antar rumah (rumah 2 digeser ke x 7)
    const koperasi = buildKoperasi(this.roofMat, this.wallMat);
    koperasi.position.set(0, 0, -12.5);
    root.add(koperasi);
    const tower = buildClockTower(this.roofMat, this.wallMatWhite);
    tower.position.set(8.2, 0, -10.5);
    tower.rotation.y = -0.35;
    root.add(tower);
    // gunung jauh berlekuk + berkabut (POLES — bola pipih halus, bukan cone)
    root.add(buildMountainRange());
    // awan gugusan bola halus (POLES) — hanyut pelan di update
    for (const [x, y, z, s] of [[-8, 13, -18, 1.2], [5, 14, -19, 1.5], [11, 12, -17, 1.0], [-16, 12.5, -22, 1.3], [18, 13.5, -24, 1.6], [0, 15, -26, 1.1]] as const) {
      const cloud = buildCloud(s);
      cloud.position.set(x, y, z);
      this.clouds.push(cloud);
      root.add(cloud);
    }

    // pohon kanopi bulat + semak bulat (jangan di antara kamera wide
    // (z 12-15) dan subjek — pohon foreground menutupi frame, r1/r4;
    // pohon kebun (8,6,5) digeser ke (11,5,7,5) supaya tidak menutupi
    // shot lari beat 5; pohon (-4,5,7,5) digeser ke (-7,8,8,2) — r5:
    // batangnya menutupi shot Mira + kanopinya menutupi wide api beat 6)
    const treeSpecs: [number, number, number, number][] = [
      [-9, -3, 2.6, 1.5], [7, -4, 3.0, 1.7], [11.5, 7.5, 2.4, 1.4],
      [-7.8, 8.2, 2.8, 1.6], [12.5, -4, 2.2, 1.3], [-10, 6, 2.5, 1.4],
    ];
    for (const [x, z, h, r] of treeSpecs) {
      const t = buildTree(h, r);
      t.group.position.set(x, 0, z);
      root.add(t.group);
      for (const c of t.canopies) {
        this.leafSway.push({ mesh: c, bx: c.position.x, by: c.position.y, bz: c.position.z, phase: rnd() * Math.PI * 2, amp: 0.04 + rnd() * 0.03 });
      }
    }
    for (const [x, z, r] of [[-5.3, 4.5, 0.55], [9, 0.5, 0.8], [1.5, 10.8, 0.55], [-8, 1.5, 0.75], [-11, 8, 0.6], [12, 9, 0.65]] as const) {
      const b = new THREE.Mesh(new THREE.SphereGeometry(r, 18, 14), std(0x5e8c23, 1));
      b.scale.y = 0.75; b.position.set(x, r * 0.6, z); root.add(b);
    }

    // ---- warung Tante Mira (-5, 0, -3.5) ----
    this.plankMat = new THREE.MeshStandardMaterial({ map: planksCanvas(), roughness: 1 });
    const warung = buildWarung(this.plankMat, this.roofMat, this.wallMat);
    warung.group.position.set(-5, 0, -3.5);
    root.add(warung.group);
    this.warungRoof = warung.roof;
    // meja + bangku prosedural (diganti GLTF bila termuat)
    this.tableProc = new THREE.Group();
    const tt = boxWithEdges(1.1, 0.08, 0.7, this.plankMat); tt.position.y = 0.72; this.tableProc.add(tt);
    for (const [x, z] of [[-0.45, -0.28], [0.45, -0.28], [-0.45, 0.28], [0.45, 0.28]] as const) {
      const leg = rboxMesh(0.08, 0.72, 0.08, std(0x5d4128), 0.035);
      leg.position.set(x, 0.36, z); this.tableProc.add(leg);
    }
    this.tableProc.position.set(-3.6, 0, -2.6);
    root.add(this.tableProc);
    this.benchProc = new THREE.Group();
    const bb = boxWithEdges(1.0, 0.08, 0.35, this.plankMat); bb.position.y = 0.42; this.benchProc.add(bb);
    for (const x of [-0.4, 0.4]) {
      const leg = rboxMesh(0.08, 0.42, 0.3, std(0x5d4128), 0.035);
      leg.position.set(x, 0.21, 0); this.benchProc.add(leg);
    }
    this.benchProc.position.set(-3.6, 0, -1.7);
    root.add(this.benchProc);

    // gerobak seblak — di sisi BARAT warung (POLES-2: posisi lama (-6,2,
    // -0,5) menaruh tiang/atap gerobak tepat di garis pandang kamera
    // selatan ke papan "WARUNG TANTE MIRA" — atap menutupi W (f1350 lama),
    // tiang menutupi N (f1350 ronde 1). Di (-7,0, -2,0) gerobak tidak lagi
    // di antara kamera dan papan, tetap terlihat di close-up api beat 6.
    const gerobak = buildGerobak();
    gerobak.position.set(-7.0, 0, -2.0);
    gerobak.rotation.y = 0.6;
    root.add(gerobak);

    // api (beat 6) — di atas warung
    this.fire = buildFire();
    this.fire.group.position.set(-5, 0, -3.5);
    this.fire.group.visible = false;
    root.add(this.fire.group);

    // kilau biru pengulangan
    this.blueGlow = new THREE.Mesh(
      new THREE.PlaneGeometry(4.5, 4.5),
      new THREE.MeshBasicMaterial({ map: glowTexture(), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })
    );
    root.add(this.blueGlow);
    this.blueLight = new THREE.PointLight(0x55aaff, 0, 10, 1.5);
    root.add(this.blueLight);

    // props adegan
    this.motor = buildMotor(); this.motor.visible = false; root.add(this.motor);
    this.bike = buildBike(); this.bike.visible = false; root.add(this.bike);
    this.goose = buildGoose(); this.goose.visible = false; root.add(this.goose);
    this.bowl = buildBowl(); this.bowl.visible = false; root.add(this.bowl);
    // tumpahan seblak (oranye)
    this.splash = new THREE.Group();
    const splat = new THREE.Mesh(new THREE.CircleGeometry(0.42, 18), std(0xf28c1a, 0.9));
    splat.rotation.x = -Math.PI / 2; this.splash.add(splat);
    for (let i = 0; i < 5; i++) {
      const drop = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 8), std(0xf28c1a, 0.9));
      drop.position.set((rnd() - 0.5) * 0.9, 0.02, (rnd() - 0.5) * 0.9);
      this.splash.add(drop);
    }
    this.splash.visible = false; root.add(this.splash);
    // noda merah di lutut (beat 3, fase duduk)
    this.kneeBlood = new THREE.Mesh(
      new THREE.SphereGeometry(0.09, 10, 8),
      new THREE.MeshStandardMaterial({ color: 0xc81a1a, roughness: 0.6 })
    );
    this.kneeBlood.scale.set(1, 0.6, 0.5);
    this.kneeBlood.visible = false;
    root.add(this.kneeBlood);
    // bayangan tertinggal (beat 7) — gradien lembut, bukan lingkaran keras
    this.shadowLag = new THREE.Mesh(
      new THREE.PlaneGeometry(1.3, 1.3),
      new THREE.MeshBasicMaterial({ map: softShadowTexture(), transparent: true, opacity: 0.45, depthWrite: false })
    );
    this.shadowLag.rotation.x = -Math.PI / 2;
    this.shadowLag.scale.set(0.7, 1.1, 1);
    this.shadowLag.visible = false;
    root.add(this.shadowLag);

    // ---- karakter ----
    this.aldi = new BlockyChar({ shirt: 0x2a9a4a, pants: 0x2f4a7a, scale: 0.85, hairStyle: "spiky" });
    this.dito = new BlockyChar({ shirt: 0xd83a2a, pants: 0x2e2a24, scale: 0.85, hairStyle: "flat" });
    this.sari = new BlockyChar({ shirt: 0xe87aa0, pants: 0x3b5b9a, scale: 0.85, hairStyle: "bun", skirt: true });
    this.mira = new BlockyChar({ shirt: 0xe87aa0, pants: 0x3b3f52, hairStyle: "bun", skirt: true });
    this.warga1 = new BlockyChar({ shirt: 0x8a5a3a, pants: 0x2e2a24, hairStyle: "cap" });
    this.warga2 = new BlockyChar({ shirt: 0x3f7a4a, pants: 0x2e2a24, hairStyle: "flat" });
    this.pakrt = new BlockyChar({ shirt: 0xf2e8c8, pants: 0x2e2a24, hairStyle: "cap" });
    root.add(this.aldi.group, this.dito.group, this.sari.group, this.mira.group,
      this.warga1.group, this.warga2.group, this.pakrt.group);

    // tiang bendera merah-putih (tes-dunia) + props kecil pengisi
    // (x 4,5 — r5: tiang di x 2,5 tepat segaris Dito terbang + kepala Aldi
    // berjalan, tampak seperti menusuk mereka)
    const flag = buildFlag();
    flag.group.position.set(4.5, 0, -2.5);
    root.add(flag.group);
    this.flagRed = flag.red;
    this.flagWhite = flag.white;
    this.flagRedBase = (flag.red.geometry.attributes.position as THREE.BufferAttribute).array.slice() as Float32Array;
    this.flagWhiteBase = (flag.white.geometry.attributes.position as THREE.BufferAttribute).array.slice() as Float32Array;
    root.add(buildSmallProps());

    // bayangan lembut PCFSoft: semua mesh Standard melempar + menerima
    // bayangan, KECUALI material Basic (langit/awan/api/kilau/asap/disc
    // bayangan kontak) dan bidang tanah (menerima saja).
    root.traverse((o) => {
      if (!(o instanceof THREE.Mesh)) return;
      const mat = o.material as THREE.Material;
      if (mat instanceof THREE.MeshBasicMaterial) {
        o.castShadow = false;
        o.receiveShadow = false;
        return;
      }
      o.castShadow = true;
      o.receiveShadow = true;
    });
    ground.castShadow = false;
    road.castShadow = false;
    plaza.castShadow = false;
    path.castShadow = false;
    // karakter: bayangan kontak disc tetap (sudah Basic -> dikecualikan)
    // POLES-2: rumpun rumput + bercak warna (di bawah traverse supaya
    // tidak ikut dilempar bayangan — InstancedMesh tanpa bayangan)
    root.add(buildGrassTufts());
  }

  private charByKey(key: string): BlockyChar | null {
    switch (key) {
      case "aldi": return this.aldi;
      case "dito": return this.dito;
      case "sari": return this.sari;
      case "mira": return this.mira;
      case "warga1": return this.warga1;
      case "warga2": return this.warga2;
      case "pakrt": return this.pakrt;
      default: return null;
    }
  }

  setScene(scene: THREE.Scene) { this.scene = scene; }

  // Muat tekstur PBR Poly Haven (diffuse + normal + roughness + AO).
  // Semua opsional: gagal = fallback prosedural tetap dipakai. Timeout 15 dtk.
  // normalScale dilembutkan (0,6-0,9) supaya relief tidak kasar/berbintik.
  // AO hanya untuk tanah/jalan (geometri sudah punya uv2).
  async loadAssets(): Promise<void> {
    const texLoader = new THREE.TextureLoader();
    const loadTex = (url: string): Promise<THREE.Texture> =>
      new Promise((res, rej) => texLoader.load(url, res, undefined, rej));
    const withTimeout = <T,>(p: Promise<T>, ms = 15000): Promise<T | null> =>
      Promise.race([p.then((v) => v as T | null), new Promise<null>((r) => setTimeout(() => r(null), ms))]).catch(() => null);
    const applyPBR = (
      mat: THREE.MeshStandardMaterial,
      maps: { diff?: THREE.Texture | null; nor?: THREE.Texture | null; rough?: THREE.Texture | null; ao?: THREE.Texture | null },
      rx = 1, ry = 1, normalScale = 0.7,
    ) => {
      if (maps.diff) {
        maps.diff.wrapS = maps.diff.wrapT = THREE.RepeatWrapping;
        maps.diff.repeat.set(rx, ry);
        maps.diff.colorSpace = THREE.SRGBColorSpace;
        mat.map = maps.diff;
      }
      if (maps.nor) {
        maps.nor.wrapS = maps.nor.wrapT = THREE.RepeatWrapping;
        maps.nor.repeat.set(rx, ry);
        mat.normalMap = maps.nor;
        mat.normalScale.set(normalScale, normalScale);
      }
      if (maps.rough) {
        maps.rough.wrapS = maps.rough.wrapT = THREE.RepeatWrapping;
        maps.rough.repeat.set(rx, ry);
        mat.roughnessMap = maps.rough;
        mat.roughness = 1;
      }
      if (maps.ao) {
        maps.ao.wrapS = maps.ao.wrapT = THREE.RepeatWrapping;
        maps.ao.repeat.set(rx, ry);
        mat.aoMap = maps.ao;
        mat.aoMapIntensity = 0.7;
      }
      mat.needsUpdate = true;
    };
    const [grassD, grassN, grassR, grassA] = await Promise.all([
      withTimeout(loadTex(staticFile("assets/leafy_grass_diff_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/leafy_grass_nor_gl_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/leafy_grass_rough_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/leafy_grass_ao_1k.jpg"))),
    ]);
    const [brickD, brickN, brickR, brickA] = await Promise.all([
      withTimeout(loadTex(staticFile("assets/brick_pavement_02_diff_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/brick_pavement_02_nor_gl_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/brick_pavement_02_rough_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/brick_pavement_02_ao_1k.jpg"))),
    ]);
    const [roofD, roofN, roofR, roofA] = await Promise.all([
      // POLES-2: clay_roof_tiles ASLI (terakota) — bukan grey yang di-tint
      // (f1350/f2280: genteng grey terbaca seperti polkadot merah)
      withTimeout(loadTex(staticFile("assets/clay_roof_tiles_diff_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/grey_roof_tiles_nor_gl_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/grey_roof_tiles_rough_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/grey_roof_tiles_ao_1k.jpg"))),
    ]);
    const [plankD, plankN, plankR] = await Promise.all([
      withTimeout(loadTex(staticFile("assets/brown_planks_05_diff_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/brown_planks_05_nor_gl_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/brown_planks_05_rough_1k.jpg"))),
    ]);
    const [plasterD, plasterN, plasterR] = await Promise.all([
      withTimeout(loadTex(staticFile("assets/clay_plaster_diff_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/clay_plaster_nor_gl_1k.jpg"))),
      withTimeout(loadTex(staticFile("assets/clay_plaster_rough_1k.jpg"))),
    ]);
    applyPBR(this.grassMat, { diff: grassD, nor: grassN, rough: grassR, ao: grassA }, 20, 20, 0.9);
    applyPBR(this.roadMat, { diff: brickD, nor: brickN, rough: brickR, ao: brickA }, 12, 2, 0.8);
    applyPBR(this.plazaMat, { diff: brickD, nor: brickN, rough: brickR, ao: brickA }, 10, 10, 0.8);
    // genteng: clay_roof_tiles ASLI (terakota) — TANPA tint (warna putih
    // supaya diffuse asli terlihat); normal/rough/AO pinjam grey (bentuk
    // genteng sama). Bila clay gagal dimuat, fallback kanvas tetap dipakai.
    this.roofMat.color.set(0xffffff);
    applyPBR(this.roofMat, { diff: roofD, nor: roofN, rough: roofR, ao: roofA }, 2, 2, 0.7);
    applyPBR(this.plankMat, { diff: plankD, nor: plankN, rough: plankR }, 1, 1, 0.6);
    applyPBR(this.wallMat, { diff: plasterD, nor: plasterN, rough: plasterR }, 2, 1, 0.5);
    applyPBR(this.wallMatWhite, { diff: plasterD, nor: plasterN, rough: plasterR }, 2, 1, 0.5);
    // GLTF meja + bangku warung (paket .gltf + .bin + tekstur)
    const gltf = new GLTFLoader();
    const loadGltf = (url: string): Promise<unknown> =>
      new Promise((res, rej) => gltf.load(url, res, undefined, rej));
    const table = await withTimeout(loadGltf(staticFile("models/painted_wooden_table/painted_wooden_table_1k.gltf"))) as { scene: THREE.Group } | null;
    const bench = await withTimeout(loadGltf(staticFile("models/painted_wooden_bench/painted_wooden_bench_1k.gltf"))) as { scene: THREE.Group } | null;
    if (table) {
      this.tableProc.visible = false;
      table.scene.position.set(-3.6, 0, -2.6);
      table.scene.traverse((o) => { if (o instanceof THREE.Mesh) { o.castShadow = true; o.receiveShadow = true; } });
      this.root.add(table.scene);
    }
    if (bench) {
      this.benchProc.visible = false;
      bench.scene.position.set(-3.6, 0, -1.7);
      bench.scene.traverse((o) => { if (o instanceof THREE.Mesh) { o.castShadow = true; o.receiveShadow = true; } });
      this.root.add(bench.scene);
    }
  }

  // HDRI sebagai scene.environment via PMREM (pola tes-dunia): 1k siang +
  // 1k api. Dipanggil sekali dari Inner (butuh WebGLRenderer).
  async loadEnv(gl: THREE.WebGLRenderer): Promise<void> {
    if (this.envLoaded) return;
    this.envLoaded = true;
    try {
      const rgbe = new RGBELoader();
      const loadHdr = (url: string): Promise<THREE.Texture | null> =>
        new Promise((res) => rgbe.load(url, res, undefined, () => res(null)));
      const [day, fire] = await Promise.all([
        loadHdr(staticFile("assets/kloppenheim_06_puresky_1k.hdr")),
        loadHdr(staticFile("assets/the_sky_is_on_fire_1k.hdr")),
      ]);
      const pmrem = new THREE.PMREMGenerator(gl);
      if (day) {
        day.mapping = THREE.EquirectangularReflectionMapping;
        this.envDayRT = pmrem.fromEquirectangular(day);
      }
      if (fire) {
        fire.mapping = THREE.EquirectangularReflectionMapping;
        this.envFireRT = pmrem.fromEquirectangular(fire);
      }
      pmrem.dispose();
    } catch (e) {
      console.warn("PMREM env gagal, lanjut tanpa environment:", e);
    }
  }

  private setLight(api: boolean) {
    if (api) {
      this.background.set(0x1a0a04);
      this.hemi.color.set(0xffb060); this.hemi.groundColor.set(0x3a2418); this.hemi.intensity = 0.9;
      this.sun.color.set(0xff8c2a); this.sun.intensity = 0.7;
      this.amb.color.set(0x604030); this.amb.intensity = 0.7;
      this.skyDome.visible = true;
      (this.skyDome.material as THREE.MeshBasicMaterial).map = this.skyFire;
      if (this.scene) {
        this.scene.background = null;
        this.scene.environment = this.envFireRT ? this.envFireRT.texture : null;
        const s = this.scene as THREE.Scene & { environmentIntensity?: number };
        if ("environmentIntensity" in s) s.environmentIntensity = 0.3;
        this.scene.fog = new THREE.Fog(0x3a1408, 20, 70);
      }
    } else {
      this.background.set(0x7ec8f0);
      this.hemi.color.set(0xf2f8ff); this.hemi.groundColor.set(0xa8a080); this.hemi.intensity = 1.1;
      this.sun.color.set(0xfff2d0); this.sun.intensity = 2.0;
      this.amb.color.set(0x9ab0c0); this.amb.intensity = 0.55;
      this.skyDome.visible = true;
      (this.skyDome.material as THREE.MeshBasicMaterial).map = this.skyDay;
      if (this.scene) {
        this.scene.background = null;
        this.scene.environment = this.envDayRT ? this.envDayRT.texture : null;
        const s = this.scene as THREE.Scene & { environmentIntensity?: number };
        if ("environmentIntensity" in s) s.environmentIntensity = 0.3;
        // POLES-2: kabut lebih tebal (18-62) — tepi lapangan + gunung jauh
        // larut lembut, garis horizon keras hilang
        this.scene.fog = new THREE.Fog(0xcfe4f2, 18, 62);
      }
    }
  }

  update(f: number, cam: THREE.PerspectiveCamera) {
    const t = f / FPS;
    const beat = beatAt(t);
    const B = BEATS[beat - 1];
    const u = clamp01((t - B.start) / (B.end - B.start));
    // gerak idle POSE-TO-POSE (perbaikan 1 Des — karakter diam): langkah
    // diskret per N frame, dua pose tegas bergantian, TANPA sinus/drift.
    const stp = (n: number) => Math.floor(f / n) % 2;
    this.setLight(B.light === "api");
    this.fire.group.visible = beat === 6;
    if (beat === 6) {
      // api berkedip diskret (langkah 5 frame, bukan sinus halus)
      const step = Math.floor(f / 5) % 4;
      this.fire.light.intensity = 55 + step * 8;
    }

    // ---- kamera per kata: hard cut antar shot + push-in kecil ----
    const shot = shotAt(t);
    const sp = clamp01((t - shot.start) / Math.max(0.01, shot.end - shot.start));
    const k = 1 - 0.06 * sp;
    const pos: [number, number, number] = [
      shot.target[0] + (shot.pos[0] - shot.target[0]) * k,
      shot.target[1] + (shot.pos[1] - shot.target[1]) * k,
      shot.target[2] + (shot.pos[2] - shot.target[2]) * k,
    ];
    cam.position.set(pos[0], pos[1], pos[2]);
    cam.lookAt(shot.target[0], shot.target[1], shot.target[2]);

    // ---- gerak HALUS dunia (POLES — hanya dunia; gerak karakter
    // pose-to-pose ada di blok animasi per beat di bawah) ----
    // awan hanyut pelan (bungkus di x ±26), dedaunan bergoyang lembut,
    // bendera berkibar. Awan siang saja (beat 6 api: asap menggantikannya).
    const showClouds = beat !== 6;
    for (const cl of this.clouds) {
      cl.visible = showClouds;
      cl.position.x += 0.002;
      if (cl.position.x > 26) cl.position.x = -26;
    }
    for (const leaf of this.leafSway) {
      leaf.mesh.position.x = leaf.bx + Math.sin(t * 0.7 + leaf.phase) * leaf.amp;
      leaf.mesh.position.y = leaf.by + Math.cos(t * 0.55 + leaf.phase) * leaf.amp * 0.6;
    }
    const waveFlag = (mesh: THREE.Mesh | null, base: Float32Array | null) => {
      if (!mesh || !base) return;
      const pos = mesh.geometry.attributes.position as THREE.BufferAttribute;
      for (let i = 0; i < pos.count; i++) {
        const bx = base[i * 3], by = base[i * 3 + 1];
        const k = (bx + 0.85) / 1.7; // 0 di tiang, 1 di ujung bebas
        pos.setZ(i, Math.sin(bx * 3 + t * 2.5) * 0.07 * k);
        pos.setY(i, by + Math.sin(bx * 2 + t * 2) * 0.02 * k);
      }
      pos.needsUpdate = true;
      mesh.geometry.computeVertexNormals();
    };
    waveFlag(this.flagRed, this.flagRedBase);
    waveFlag(this.flagWhite, this.flagWhiteBase);

    // ---- karakter: posisi dasar per beat + animasi sub-fase ----
    const all = [this.aldi, this.dito, this.sari, this.mira, this.warga1, this.warga2, this.pakrt];
    for (const c of all) c.group.visible = false;
    for (const [key, spec] of Object.entries(B.chars)) {
      const c = this.charByKey(key);
      if (!c) continue;
      c.group.visible = true;
      c.setExpr(spec.expr ?? "calm");
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? 0);
      c.group.rotation.y = spec.ry ?? 0;
      c.setPose({});
    }

    // kilau biru
    const rw = inRewind(t);
    this.blueLight.intensity = rw * 40;
    (this.blueGlow.material as THREE.MeshBasicMaterial).opacity = rw * 0.55;
    this.blueGlow.visible = rw > 0;
    this.blueLight.visible = rw > 0;

    // ---- animasi per beat ----
    if (beat === 1) {
      // Dito melayang — naik-turun BERTAHAP (langkah 8 frame) + lengan pompa
      const dBob = stp(8) === 0 ? 0 : -0.25;
      const dArm = stp(8) === 0 ? 1.5 : 1.15;
      this.dito.group.position.y = 2.3 + dBob;
      this.dito.setPose({ armL: [0, dArm], armR: [0, -dArm] });
      // Sari mengangkat motor — motor geser kiri-kanan bertahap + kepala menoleh
      const mShift = stp(10) === 0 ? 0 : 0.35;
      this.sari.setPose({ armL: [0, 2.7], armR: [0, -2.7], headTiltZ: stp(10) === 0 ? 0.08 : -0.08 });
      this.motor.visible = true;
      this.motor.scale.setScalar(0.8);
      // POLES-2: profil samping (rotation.y 0) supaya motor TERBACA sebagai
      // motor dari kamera selatan; sebelumnya rotation.y 90° membuat motor
      // tampak ujung saja = balok merah/hitam di atas kepala Sari (f45-full).
      // Diangkat lebih tinggi (y 1,85) supaya ada celah jelas dengan kepala.
      this.motor.rotation.y = 0;
      this.motor.position.set(-2.5 + mShift, 1.85, 0.7);
      this.motor.rotation.z = 0;
      // Aldi menoleh + menunjuk per kata (langkah 12 frame ≈ tiap kata)
      const aTurn = stp(12) === 0 ? 0 : 0.35;
      this.aldi.setPose({ armL: [0, 0.15], armR: stp(12) === 0 ? [0, 0.15] : [-1.2, -0.2], ry: aTurn });
    } else if (beat === 2) {
      this.dito.setExpr("laugh");
      this.sari.setExpr("laugh");
      // pompa lengan tawa (langkah 6 frame): lengan menunjuk naik-turun tegas
      const pump = stp(6) === 0 ? -1.4 : -1.0;
      const laughTilt = stp(6) === 0 ? 0.15 : 0.05;
      this.dito.setPose({ armR: [pump, -0.2], armL: [0, 0.3], headTiltZ: laughTilt });
      this.sari.setPose({ armR: [pump, 0.2], armL: [0, -0.3], headTiltZ: -laughTilt });
      // Aldi menunduk-angkat tegas (angguk dua langkah), tersenyum di akhir
      const bow = u > 0.8 ? 0.05 : (stp(10) === 0 ? 0.35 : 0.2);
      this.aldi.setPose({ headTiltX: bow });
      if (u > 0.8) this.aldi.setExpr("smile");
    } else if (beat === 3) {
      this.bike.visible = true;
      const pedal = Math.floor(f / 5) % 2 === 0 ? 0.5 : -0.5;
      if (u < 0.3) {
        // naik sepeda di jalan batu
        const x = lerp(-3, 0.5, u / 0.3);
        this.aldi.group.position.set(x, 0.68, 1.5);
        this.aldi.setPose({ armR: [-1.2, -0.2], armL: [-1.2, 0.2], legL: pedal * 0.8, legR: -pedal * 0.8 });
        this.bike.position.set(x, 0, 1.5);
        this.bike.rotation.z = 0;
      } else if (u < 0.45) {
        // JATUH (transisi cepat)
        const s = seg(u, 0.3, 0.4);
        this.aldi.group.position.set(lerp(0.5, -1, s), lerp(0.68, 0.3, s), 1.5);
        this.aldi.setPose({ tiltZ: 1.45 * s, armL: [-1.5 * s, 0.6 * s], armR: [-1.5 * s, -0.6 * s] });
        this.bike.position.set(-1.2, 0, 1.5);
        this.bike.rotation.z = 1.2 * s;
      } else if (u < 0.62) {
        // duduk di jalan, lutut berdarah — menghadap 3/4 supaya kaki
        // tertekuk + badan membungkuk TERBACA (dari depan foreshortening)
        this.aldi.group.position.set(-1, 0.12, 1.5);
        this.aldi.group.rotation.y = 0.9;
        this.aldi.setPose({ tiltX: 0.35, headTiltX: 0.4, armR: [-1.1, -0.2], armL: [-0.5, 0.2], legL: -1.5, legR: -1.3 });
        this.aldi.setExpr("worried");
        this.kneeBlood.visible = true;
        this.kneeBlood.position.set(-0.8, 0.3, 1.7);
        this.bike.position.set(-1.7, 0, 1.8);
        this.bike.rotation.z = 1.35;
      } else if (u < 0.75) {
        // kilau biru: bangkit kembali (transisi cepat)
        const s = seg(u, 0.62, 0.72);
        this.aldi.group.position.set(lerp(-1, 0, s), lerp(0.12, 0.68, s), 1.5);
        this.aldi.setPose({ tiltX: 0.5 * (1 - s), tiltZ: 0, armR: [-1.2, -0.2], armL: [-1.2, 0.2] });
        this.bike.position.set(0, 0, 1.5);
        this.bike.rotation.z = 1.35 * (1 - s);
        this.blueGlow.position.set(0, 1.2, 1.5);
        this.blueLight.position.set(0, 1.5, 1.5);
      } else {
        // tegak di atas sepeda — BRUK!
        this.aldi.group.position.set(0, 0.68, 1.5);
        this.aldi.setPose({ armR: [-1.2, -0.2], armL: [-1.2, 0.2], legL: pedal * 0.8, legR: -pedal * 0.8 });
        this.aldi.setExpr("smile");
        this.bike.position.set(0, 0, 1.5);
        this.bike.rotation.z = 0;
      }
      if (u < 0.45 || u >= 0.62) this.kneeBlood.visible = false;
    } else if (beat === 4) {
      this.bowl.visible = true;
      this.splash.visible = u >= 0.35 && u < 0.5;
      // jendela shot mangkuk (38,5-41,0 dtk): Aldi menggeser ke samping
      // supaya mangkuk di meja terlihat jelas (r4: Aldi menutupi mangkuk;
      // r5: geser ke -2,4 justru TEPAT di garis pandang kamera — kepala
      // memenuhi frame. -1,9 = di tepi kanan, tangan masuk frame).
      // Pergeseran bersamaan dengan hard cut kamera — tidak terlihat.
      if (t >= 38.5 && t < 41.0) this.aldi.group.position.set(-1.9, 0, -1.8);
      // gerak idle: tangan Aldi + gestur Mira (langkah 8 frame)
      const g4 = stp(8) === 0 ? 0 : 1;
      if (u < 0.35) {
        this.bowl.position.set(-3.6, 0.85, -2.6); // di atas meja warung
        this.bowl.rotation.z = 0;
        this.aldi.setPose({ armR: [-0.3, -0.2], armL: g4 ? [-0.7, 0.15] : [0, 0.15] });
        this.mira.setPose({ armR: g4 ? [-0.9, -0.2] : [-0.3, -0.2] });
      } else if (u < 0.5) {
        // mangkuk tumpah ke tangan Aldi — BYUR!
        const s = seg(u, 0.35, 0.42);
        this.bowl.position.set(lerp(-3.6, -3.3, s), lerp(0.85, 0.7, s), lerp(-2.6, -2.0, s));
        this.bowl.rotation.z = 1.3 * s;
        this.splash.position.set(-3.4, 0.03, -2.1);
        this.aldi.setPose({ armR: [-1.3, -0.3], armL: g4 ? [-0.9, 0.15] : [0, 0.15], headTiltX: 0.2 });
        this.aldi.setExpr("shock");
        this.mira.setExpr("worried");
        this.mira.setPose({ headTiltZ: g4 ? 0.12 : -0.12 });
      } else if (u < 0.65) {
        // kilau biru: mangkuk kembali ke tangan Aldi
        const s = seg(u, 0.5, 0.6);
        this.bowl.position.set(lerp(-3.3, -2.9, s), lerp(0.7, 1.05, s), lerp(-2.0, -1.6, s));
        this.bowl.rotation.z = 1.3 * (1 - s);
        this.aldi.setPose({ armR: [-1.1, -0.3], armL: g4 ? [-0.7, 0.15] : [0, 0.15] });
        this.aldi.setExpr("smile");
        this.mira.setPose({ headTiltZ: g4 ? 0.1 : -0.1 });
        this.blueGlow.position.set(-3.2, 1.2, -1.8);
        this.blueLight.position.set(-3.2, 1.5, -1.8);
      } else {
        this.bowl.position.set(-2.9, 1.05, -1.6);
        this.bowl.rotation.z = 0;
        const mArm = g4 ? 0.8 : 0.4;
        this.aldi.setPose({ armR: g4 ? [-0.7, -0.3] : [-1.1, -0.3] });
        this.mira.setExpr("shock");
        this.mira.setPose({ armL: [0, mArm], armR: [0, -mArm] });
      }
    } else if (beat === 5) {
      this.goose.visible = true;
      const run = Math.floor(f / 4) % 2 === 0 ? 0.7 : -0.7;
      if (u < 0.55) {
        // soang mengejar Aldi ke kebun
        const x = lerp(3.5, 6.5, u / 0.55);
        this.aldi.group.position.set(x, 0, 4);
        this.aldi.group.rotation.y = -1.2;
        this.aldi.setPose({ legL: run, legR: -run, armL: [-0.9, 0.4], armR: [-0.9, -0.4], tiltX: 0.18 });
        this.goose.position.set(x - 1.3, 0, 4);
        this.goose.rotation.y = -Math.PI / 2 + 0.3;
      } else if (u < 0.7) {
        // kilau biru: Aldi sudah lari duluan, soang tertinggal 2 m
        const s = seg(u, 0.55, 0.65);
        this.aldi.group.position.set(lerp(6.5, 7.6, s), 0, 4);
        this.aldi.setPose({ legL: run, legR: -run, armL: [-0.9, 0.4], armR: [-0.9, -0.4], tiltX: 0.18 });
        this.aldi.setExpr("smile");
        this.goose.position.set(lerp(5.2, 5.5, s), 0, 4);
        this.blueGlow.position.set(6.5, 1.2, 4);
        this.blueLight.position.set(6.5, 1.5, 4);
      } else {
        this.aldi.group.position.set(7.6, 0, 4);
        this.aldi.setPose({ armR: [0, -2.6], legL: 0.2, legR: -0.2 });
        this.aldi.setExpr("smile");
        this.goose.position.set(5.5, 0, 4);
        this.goose.rotation.y = -Math.PI / 2;
      }
    } else if (beat === 6) {
      // warga menunjuk warung terbakar — pompa lengan menunjuk (langkah 6 frame)
      const pt = stp(6) === 0 ? -1.4 : -1.0;
      this.warga1.setPose({ armR: [pt, -0.2] });
      this.pakrt.setPose({ armR: [pt, 0.2] });
      this.warga2.setPose({ armR: stp(8) === 0 ? [0, -0.2] : [-1.0, -0.2] });
      // fase penyelamatan (u >= 0,75): warga menyingkir ke sisi supaya
      // tidak menutupi Aldi + Mira dari kamera (r4: warga1 menutupi Aldi).
      // Glide cepat u 0,70-0,78 (bersamaan dengan cut kamera, tidak kentara).
      const wg = seg(u, 0.7, 0.78);
      if (wg > 0) {
        this.warga1.group.position.set(lerp(1.5, 3.5, wg), 0, lerp(0.5, 2.5, wg));
        this.warga2.group.position.set(lerp(3, 4.5, wg), 0, lerp(1.5, 0.5, wg));
        this.pakrt.group.position.set(lerp(-1.5, -2.0, wg), 0, lerp(0.5, 4.5, wg));
      }
      if (u < 0.4) {
        // Aldi siaga: bergeser kiri-kanan + menoleh (langkah 10 frame)
        const sh = stp(10) === 0 ? 0 : 0.3;
        this.aldi.group.position.set(sh, 0, 2);
        this.aldi.setPose({
          headTiltX: stp(10) === 0 ? 0.15 : 0.0,
          headTiltZ: stp(10) === 0 ? 0.1 : -0.1,
          armL: stp(10) === 0 ? [0, 0.15] : [-0.6, 0.15],
        });
      } else if (u < 0.55) {
        // Aldi berlari masuk
        const s = seg(u, 0.4, 0.5);
        this.aldi.group.position.set(lerp(0, -4.2, s), 0, lerp(2, -2.6, s));
        this.aldi.setPose({ legL: 0.7, legR: -0.7, armL: [-0.9, 0.3], armR: [-0.9, -0.3], tiltX: 0.2 });
      } else if (u < 0.75) {
        // di dalam warung bersama Tante Mira
        this.aldi.group.position.set(-4.2, 0, -3.0);
        this.aldi.setPose({ armR: stp(8) === 0 ? [-1.2, -0.3] : [-0.8, -0.3] });
        this.mira.group.position.set(-5, 0, -3.6);
        this.mira.setExpr("shock");
        this.mira.setPose({ headTiltZ: stp(8) === 0 ? 0.1 : -0.1 });
      } else if (u < 0.9) {
        // keluar menarik tangan Tante Mira (ke tanah lapang depan warung)
        const s = seg(u, 0.75, 0.85);
        this.aldi.group.position.set(lerp(-4.2, -2.0, s), 0, lerp(-3.0, -0.5, s));
        this.aldi.setPose({ armR: [-1.2, -0.5], armL: [-0.5, 0.3] });
        this.mira.group.position.set(lerp(-5, -3.0, s), 0, lerp(-3.6, -0.3, s));
        this.mira.setExpr("worried");
        this.blueGlow.position.set(-3, 1.4, -2);
        this.blueLight.position.set(-3, 1.8, -2);
      } else {
        // atap runtuh di belakang mereka (miring ke belakang, menjauhi kamera)
        const s = seg(u, 0.9, 0.95);
        this.aldi.group.position.set(-2.0, 0, -0.5);
        this.mira.group.position.set(-3.0, 0, -0.3);
        this.mira.setExpr("smile");
        this.aldi.setExpr("smile");
        // lega: Aldi + Mira melambai (langkah 8 frame)
        this.aldi.setPose({ armR: stp(8) === 0 ? [-1.2, -0.2] : [0, -0.2] });
        const relief = stp(8) === 0 ? 0.9 : 0.4;
        this.mira.setPose({ armL: [0, relief], armR: [0, -relief] });
        this.warungRoof.rotation.x = 0.3 * s;
        this.warungRoof.position.y = -0.4 * s;
      }
      // asap naik (langkah diskret per 6 frame, amplitudo kecil)
      this.fire.smoke.forEach((sm, i) => {
        sm.position.y = 3.4 + i * 0.55 + ((Math.floor(f / 6) + i * 3) % 12) * 0.06;
      });
    } else if (beat === 7) {
      this.shadowLag.visible = true;
      // bayangan tertinggal dipertegas (r4: elips terlalu samar)
      (this.shadowLag.material as THREE.MeshBasicMaterial).opacity = 0.5;
      this.shadowLag.scale.set(0.9, 1.4, 1);
      // warga menyingkir perlahan (u 0,55-0,70) supaya Aldi yang berjalan
      // tidak bertabrakan dengan mereka (r4: jarak kepala 0,2 m di f2850)
      const s2 = seg(u, 0.55, 0.7);
      const w1x = lerp(-1.9, -2.5, s2), w1z = lerp(1, 2.5, s2);
      const w2x = lerp(1.9, 3.2, s2), w2z = lerp(1, 2.5, s2);
      const dx = lerp(2.5, 3.8, s2), dz = lerp(0.5, 0.5, s2);
      const sx = lerp(-3, -3.5, s2), sz = lerp(1.5, 2, s2);
      this.warga1.group.position.set(w1x, 0, w1z);
      this.warga2.group.position.set(w2x, 0, w2z);
      this.dito.group.position.set(dx, 0, dz);
      this.sari.group.position.set(sx, 0, sz);
      // pompa lengan (langkah 8 frame) — semua karakter tetap bergerak
      const wv = stp(8) === 0 ? 0 : 1;
      if (u < 0.65) {
        // warga mengangkat Aldi — pahlawan! Aldi melambai dua tangan
        this.aldi.group.position.set(0, 1.3, 1);
        this.aldi.setPose({ armL: [0, wv ? 2.0 : 2.6], armR: [0, wv ? -2.0 : -2.6] });
        const lift = wv ? 2.2 : 2.7;
        this.warga1.setPose({ armL: [0, lift], armR: [0, -lift] });
        this.warga2.setPose({ armL: [0, lift], armR: [0, -lift] });
        this.dito.setPose({ armR: [wv ? -0.9 : -0.4, -0.4] }); // jempol ke atas
        this.sari.setPose({ armR: [0, wv ? -1.8 : -2.4] }); // melambai
        this.shadowLag.position.set(0, 0.03, 1);
      } else {
        // Aldi berjalan pergi, bayangan tertinggal di belakang
        const s = (u - 0.65) / 0.35;
        const ax = lerp(0, 2.0, s);
        this.aldi.group.position.set(ax, 0, 1);
        this.aldi.group.rotation.y = -1.2;
        // POLES-2: ayunan lengan KONTRALATERAL (lengan berlawanan dengan
        // kaki yang melangkah) — sebelumnya kedua lengan maju bersamaan
        // sehingga lengan kiri terangkat aneh menyamping (f2700).
        const step = Math.floor(f / 6) % 2 === 0 ? 0.5 : -0.5;
        this.aldi.setPose({ legL: step, legR: -step, armL: [-0.35 * Math.sign(step), 0.1], armR: [0.35 * Math.sign(step), -0.1] });
        // warga + Dito + Sari tetap melambai (langkah 8 frame)
        const wave = wv ? -1.8 : -2.4;
        this.warga1.setPose({ armR: [0, wave] });
        this.warga2.setPose({ armR: [0, wave] });
        this.dito.setPose({ armR: [wv ? -0.9 : -0.4, -0.4] });
        this.sari.setPose({ armR: [0, wave] });
        // bayangan mengikuti posisi Aldi 10 detik lalu = tertinggal 1,2 m
        this.shadowLag.position.set(Math.max(0, ax - 1.2), 0.03, 1);
      }
    }

    // props yang tidak dipakai beat ini disembunyikan
    if (beat !== 1) this.motor.visible = false;
    if (beat !== 3) this.bike.visible = false;
    if (beat !== 5) this.goose.visible = false;
    if (beat !== 4) { this.bowl.visible = false; this.splash.visible = false; }
    if (beat !== 6) {
      this.warungRoof.rotation.x = 0;
      this.warungRoof.position.y = 0;
    }
  }
}
