// AngkotRobloxShort — dunia terminal + jalan + gerbang PABRIK, karakter
// BLOCKY ala Roblox. DASAR: pola ribut_roblox terverifikasi (palet hex
// eksak RibutApaSih, papan nama auto-fit, awan MeshBasicMaterial,
// hemisphere ground netral #a8a080, HDRI kloppenheim_06_puresky_1k via
// PMREM sebagai scene.environment, gunung jauh berkabut, bayangan lembut
// PCFSoft, rumpun rumput InstancedMesh). Layout mengikuti 6 stills
// Blender terverifikasi (~/workspace/angkot-dunia-3d/out/) + plan.md +
// world-cartoon.ts; dunia .rbxmx BELUM ADA saat file ini ditulis.
// Palet RibutApaSih: langit #7ec8f0, rumput #69a32f, atap genteng merah
// terakota #c0392b, dinding krem/putih #f5d6aa, jalan bata cokelat muda,
// papan nama merah #d21f26 teks putih, aksen kuning #ffd21f / oranye
// #e67e22, kayu #8b5a2b. Angkot hijau #2fae5f nomor 3, angkot kuning #7.
// Tekstur Poly Haven (CC0): leafy_grass, brick_pavement_02,
// clay_roof_tiles ASLI, brown_planks_05, clay_plaster. HDRI
// kloppenheim_06_puresky_1k (siang, PMREM env) + the_sky_is_on_fire_1k
// (golden/fajar, PMREM env). Malam = mode "malam" navy (langit gradien
// navy + lampu jalan + jendela menyala) — BUKAN api.
// Gerakan pose-to-pose CEPAT dan tegas (transisi selesai di 30% pertama
// jendela, tahan 70% sisanya), TANPA sway/drift sinus lambat (karakter).
// Seeded PRNG mulberry32 — JANGAN pakai Math.random() (anti-kedip).
import * as THREE from "three";
import { RGBELoader } from "three/addons/loaders/RGBELoader.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { staticFile } from "remotion";
import { BEATS, FPS, shotAt, beatAt } from "./story";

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
  scale?: number; hairStyle?: "flat" | "spiky" | "bun" | "cap" | "hijab";
  skirt?: boolean; moustache?: boolean;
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
    // rambut / topi / hijab
    const hairMat = std(o.hair ?? 0x1a1512, 0.95);
    if (o.hairStyle === "hijab") {
      // hijab krem: menutup atas + belakang + samping, wajah tetap terbuka.
      // KEPALA HARUS MENEMPEL DI BADAN — hijab menempel di grup kepala,
      // bukan melayang (cacat Blender: kepala melayang di atas badan).
      const hijabMat = std(0xe8dcc0, 0.95);
      const top = boxWithEdges(0.66, 0.14, 0.66, hijabMat); top.position.y = 0.33; this.head.add(top);
      const back = boxWithEdges(0.66, 0.55, 0.1, hijabMat); back.position.set(0, 0.08, -0.28); this.head.add(back);
      for (const s of [-1, 1]) {
        const side = boxWithEdges(0.1, 0.5, 0.6, hijabMat); side.position.set(s * 0.28, 0.08, 0); this.head.add(side);
      }
    } else if (o.hairStyle === "cap") {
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
    // kumis tipis (Pak Udin, pemilik): menempel di bidang wajah, di bawah
    // hidung — bukan melayang.
    if (o.moustache) {
      const mo = boxWithEdges(0.26, 0.05, 0.03, std(0x4a3020, 0.9)); mo.position.set(0, -0.06, 0.325); this.head.add(mo);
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

// Teks papan/rambu memakai emissiveMap (tekstur yang sama) supaya tetap
// terbaca di malam hari (skill: rambu yang diterangi matahari samping
// jadi abu-abu-biru dan tak terbaca — di sini malam yang menggelapkan).
function signMat(tex: THREE.CanvasTexture, intensity = 0.35): THREE.MeshStandardMaterial {
  return new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: intensity, roughness: 0.85 });
}

// ---------------------------------------------------------------- tekstur kanvas Angkot
// Papan JUMLAH JALAN HARI INI — 3 kolom TERPISAH JELAS (no | nama |
// jumlah) supaya tidak terulang cacat Blender "Pak 3Udin" (teks menumpuk).
// Kanvas 600x760, papan 2,8 x 3,55 m. Baris 3 (Pak Udin, 8) MERAH.
function boardTexture(): THREE.CanvasTexture {
  return canvasTex(600, 760, (g, w, h) => {
    g.fillStyle = "#f5eedd"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#6b4a2f"; g.lineWidth = 16; g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#1f3a6e"; g.fillRect(16, 16, w - 32, 120);
    g.fillStyle = "#ffffff"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = "900 52px 'DejaVu Sans', Arial, sans-serif"; g.fillText("JUMLAH JALAN", w / 2, 62);
    g.font = "900 40px 'DejaVu Sans', Arial, sans-serif"; g.fillText("HARI INI", w / 2, 108);
    const rows: [string, string, string][] = [
      ["1", "Pak Jono", "9"],
      ["2", "Pak Rudi", "9"],
      ["3", "Pak Udin", "8"],
      ["5", "Pak Slamet", "9"],
      ["7", "Pak Asep", "10"],
    ];
    rows.forEach(([no, nama, jml], i) => {
      const y = 136 + i * 120, hh = 120;
      const merah = i === 2;
      g.fillStyle = merah ? "#f5c8c0" : (i % 2 ? "#f0e8d8" : "#fff8ec");
      g.fillRect(16, y, w - 32, hh);
      g.strokeStyle = "#c8b898"; g.lineWidth = 3; g.strokeRect(16, y, w - 32, hh);
      g.fillStyle = merah ? "#c0353a" : "#2a2a2a";
      g.font = "900 64px 'DejaVu Sans', Arial, sans-serif"; g.textAlign = "left"; g.fillText(no, 46, y + hh / 2 + 2);
      g.font = "900 44px 'DejaVu Sans', Arial, sans-serif"; g.fillText(nama, 118, y + hh / 2 + 2);
      g.font = "900 72px 'DejaVu Sans', Arial, sans-serif"; g.textAlign = "right"; g.fillText(jml, w - 46, y + hh / 2 + 2);
    });
  });
}

// Papan marker JAM 10 — daftar 4 karyawan yang ditunggu (kanvas 400x600).
function jam10Texture(): THREE.CanvasTexture {
  return canvasTex(400, 600, (g, w, h) => {
    g.fillStyle = "#3a2a1a"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#e8c45a"; g.lineWidth = 8; g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffd21f"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = "900 64px 'DejaVu Sans', Arial, sans-serif"; g.fillText("JAM 10", w / 2, 66);
    g.fillStyle = "#f5ead0"; g.font = "900 52px 'DejaVu Sans', Arial, sans-serif";
    ["Rini", "Sari", "Dewi", "Yuni"].forEach((n, i) => g.fillText(n, w / 2, 170 + i * 100));
  });
}

// Surat pabrik di kaca angkot Asep (kanvas 300x210).
function letterTexture(): THREE.CanvasTexture {
  return canvasTex(300, 210, (g, w, h) => {
    g.fillStyle = "#fff8ec"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#8a8a8a"; g.lineWidth = 4; g.strokeRect(4, 4, w - 8, h - 8);
    g.fillStyle = "#1f3a6e"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = "900 34px 'DejaVu Sans', Arial, sans-serif"; g.fillText("PABRIK", w / 2, 34);
    g.fillStyle = "#2a2a2a"; g.font = "900 26px 'DejaVu Sans', Arial, sans-serif"; g.fillText("TERIMA KASIH", w / 2, 74);
    g.font = "20px 'DejaVu Sans', Arial, sans-serif";
    g.fillText("Karyawan kami yang", w / 2, 116);
    g.fillText("pulang malam selalu", w / 2, 144);
    g.fillText("dapat angkot.", w / 2, 172);
  });
}

// "SIPUT" + doodle siput di kaca belakang angkot 3 (kanvas 300x200).
function siputTexture(): THREE.CanvasTexture {
  return canvasTex(300, 200, (g, w, h) => {
    g.fillStyle = "#e8e8e8"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#2a2a2a"; g.lineWidth = 5; g.strokeRect(4, 4, w - 8, h - 8);
    g.fillStyle = "#2a2a2a"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = "900 64px 'DejaVu Sans', Arial, sans-serif"; g.fillText("SIPUT", w / 2, 62);
    g.strokeStyle = "#2a2a2a"; g.lineWidth = 6;
    g.beginPath(); g.arc(150, 148, 26, 0, Math.PI * 2); g.stroke();
    g.beginPath(); g.arc(150, 148, 13, 0, Math.PI * 2); g.stroke();
    g.beginPath(); g.moveTo(120, 172); g.lineTo(180, 172); g.stroke();
  });
}

// Foto anak Pak Udin berseragam biru (kanvas 200x260).
function photoTexture(): THREE.CanvasTexture {
  return canvasTex(200, 260, (g, w, h) => {
    g.fillStyle = "#6b4a2f"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#cfe8ff"; g.fillRect(14, 14, w - 28, h - 28);
    g.fillStyle = "#3a6ab0";
    g.beginPath(); g.arc(100, 92, 30, 0, Math.PI * 2); g.fill();
    g.fillRect(64, 128, 72, 96);
    g.fillStyle = "#2a2a2a";
    g.beginPath(); g.arc(90, 88, 4, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.arc(110, 88, 4, 0, Math.PI * 2); g.fill();
  });
}

// Tulisan spidol + 400 garis tally di sandaran bangku belakang
// (kanvas 600x500: 8 baris x 10 kelompok x 5 garis = 400 garis).
function markerTexture(): THREE.CanvasTexture {
  return canvasTex(600, 500, (g, w, h) => {
    g.fillStyle = "#5a3b2a"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#3a2418"; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);
    g.strokeStyle = "#f5ead0"; g.fillStyle = "#f5ead0"; g.textAlign = "left"; g.textBaseline = "middle";
    g.lineCap = "round";
    g.font = "900 56px 'DejaVu Sans', Arial, sans-serif"; g.fillText("JAM 10", 40, 48);
    g.font = "900 40px 'DejaVu Sans', Arial, sans-serif";
    g.fillText("Rini", 40, 108); g.fillText("Sari", 190, 108);
    g.fillText("Dewi", 330, 108); g.fillText("Yuni", 470, 108);
    const top = 160, rowH = 40, left = 40, gw = 52;
    g.lineWidth = 4;
    for (let r = 0; r < 8; r++) {
      for (let c = 0; c < 10; c++) {
        const x0 = left + c * gw, y0 = top + r * rowH;
        for (let k = 0; k < 4; k++) {
          const x = x0 + 4 + k * 9;
          g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y0 + 26); g.stroke();
        }
        g.beginPath(); g.moveTo(x0 + 2, y0 + 26); g.lineTo(x0 + 40, y0); g.stroke();
      }
    }
  });
}

// Lingkaran putih angka angkot (kanvas 200x200).
function numberTexture(digit: string): THREE.CanvasTexture {
  return canvasTex(200, 200, (g, w, h) => {
    g.fillStyle = "#ffffff"; g.beginPath(); g.arc(100, 100, 88, 0, Math.PI * 2); g.fill();
    g.strokeStyle = "#1f3a6e"; g.lineWidth = 8; g.beginPath(); g.arc(100, 100, 88, 0, Math.PI * 2); g.stroke();
    g.fillStyle = "#1f3a6e"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = "900 130px 'DejaVu Sans', Arial, sans-serif"; g.fillText(digit, 100, 106);
  });
}

// Glow lampu jalan (radial gradient kuning).
function lampGlowTexture(): THREE.CanvasTexture {
  return canvasTex(200, 200, (g, w, h) => {
    const grad = g.createRadialGradient(100, 100, 8, 100, 100, 100);
    grad.addColorStop(0, "rgba(255,233,160,0.95)");
    grad.addColorStop(0.5, "rgba(255,210,90,0.45)");
    grad.addColorStop(1, "rgba(255,210,90,0)");
    g.fillStyle = grad; g.fillRect(0, 0, w, h);
    g.fillStyle = "#fff3c0"; g.beginPath(); g.arc(100, 100, 22, 0, Math.PI * 2); g.fill();
  });
}

function skyCanvasNight(): THREE.CanvasTexture {
  return canvasTex(64, 512, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "#060a1e"); grad.addColorStop(0.55, "#101a3e"); grad.addColorStop(1, "#2a3a6a");
    g.fillStyle = grad; g.fillRect(0, 0, w, h);
  });
}
function skyCanvasGolden(): THREE.CanvasTexture {
  return canvasTex(64, 512, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "#7a4a8a"); grad.addColorStop(0.5, "#ff9a5a"); grad.addColorStop(1, "#ffe9b0");
    g.fillStyle = grad; g.fillRect(0, 0, w, h);
  });
}

// ---------------------------------------------------------------- builders
function buildTree(h: number, r: number): { group: THREE.Group; canopies: THREE.Mesh[] } {
  const g = new THREE.Group();
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.2, h, 12), std(0x7a5230, 1));
  trunk.position.y = h / 2; g.add(trunk);
  const greens = [0x5e8c23, 0x6a9a2a, 0x54801e, 0x79b83a];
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

// Atap piramida (gedung terminal) — cone 4 sisi, diputar 45°.
function pyramidRoofGeo(w: number, h: number, d: number): THREE.ConeGeometry {
  const geo = new THREE.ConeGeometry(Math.max(w, d) * 0.72, h, 4);
  geo.rotateY(Math.PI / 4);
  geo.scale(w / (Math.max(w, d) * 0.72) / Math.SQRT2, 1, d / (Math.max(w, d) * 0.72) / Math.SQRT2);
  return geo;
}

// Gedung TERMINAL (x -11..-1, z -15..-12): dinding krem, atap genteng
// merah piramida, papan biru "TERMINAL" UTUH di muka selatan.
function buildTerminal(roofMat: THREE.Material, wallMat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const walls = boxWithEdges(10, 4.4, 3, wallMat, 0.12);
  walls.position.y = 2.2; g.add(walls);
  const roof = new THREE.Mesh(pyramidRoofGeo(10.7, 1.9, 3.7), roofMat);
  roof.position.y = 5.35; g.add(roof);
  const door = boxWithEdges(1.2, 2.2, 0.1, std(0x6b4a2f, 0.9));
  door.position.set(-2.5, 1.1, 1.55); g.add(door);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0xd8b25a, 0.4));
  knob.position.set(-2.1, 1.1, 1.63); g.add(knob);
  for (const wx of [1.5, 3.5]) {
    const frame = boxWithEdges(1.1, 1.2, 0.08, std(0xffffff, 0.9));
    frame.position.set(wx, 2.6, 1.53); g.add(frame);
    const win = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.0), std(0x3a6a9a, 0.4));
    win.position.set(wx, 2.6, 1.58); g.add(win);
    const barV = new THREE.Mesh(new THREE.BoxGeometry(0.06, 1.0, 0.02), std(0xffffff, 0.9));
    barV.position.set(wx, 2.6, 1.6); g.add(barV);
    const barH = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.06, 0.02), std(0xffffff, 0.9));
    barH.position.set(wx, 2.6, 1.6); g.add(barH);
  }
  // papan TERMINAL: biru gelap teks putih, 6,4 x 1,6 — muat utuh di muka
  // gedung 10 m (sisi kiri-kanan tersisa 1,8 m).
  const signBack = boxWithEdges(6.5, 1.7, 0.06, std(0x1f3a6e, 0.9), 0.05);
  signBack.position.set(0, 3.8, 1.53); g.add(signBack);
  const sign = new THREE.Mesh(
    new THREE.PlaneGeometry(6.4, 1.6),
    signMat(signTexture("TERMINAL", "", "#1f3a6e", "#ffffff"))
  );
  sign.position.set(0, 3.8, 1.58); g.add(sign);
  return g;
}

// Rumah kampung kecil (latar) — kotak krem + atap genteng miring.
function buildHouse(roofMat: THREE.Material, wallMat: THREE.Material): THREE.Group {
  const g = new THREE.Group();
  const walls = boxWithEdges(3.4, 2.4, 2.8, wallMat, 0.1);
  walls.position.y = 1.2; g.add(walls);
  for (const s of [-1, 1]) {
    const slab = rboxMesh(3.9, 0.12, 1.9, roofMat, 0.05);
    slab.position.set(0, 3.0, s * 0.75);
    slab.rotation.x = s * 0.5;
    g.add(slab);
  }
  const ridge = rboxMesh(3.9, 0.14, 0.22, std(0x8a3420), 0.06);
  ridge.position.set(0, 3.5, 0); g.add(ridge);
  const door = boxWithEdges(0.9, 1.6, 0.08, std(0x6b4a2f, 0.9));
  door.position.set(-0.7, 0.8, 1.42); g.add(door);
  for (const wx of [0.7, 1.35]) {
    const frame = boxWithEdges(0.8, 0.8, 0.06, std(0xffffff, 0.9));
    frame.position.set(wx, 1.6, 1.41); g.add(frame);
    const win = new THREE.Mesh(new THREE.PlaneGeometry(0.64, 0.64), std(0x3a6a9a, 0.4));
    win.position.set(wx, 1.6, 1.45); g.add(win);
  }
  return g;
}

// Angkot blocky: badan 3,4 x 1,5, panjang sumbu X, depan +X.
// ROK BAWAH BODI (kotak gelap y 0,15..0,45) menutup kolong antar roda
// supaya tidak ada "roda ketiga mengintip" (cacat Blender sudut 3).
// Roda r 0,28 + hubcap terang (bukan cakram polos raksasa).
export type AngkotParts = {
  group: THREE.Group;
  windowGlows: THREE.Mesh[];
  headlightGlows: THREE.Mesh[];
  letter: THREE.Mesh;
  photo: THREE.Mesh;
  siput: THREE.Mesh;
};
function buildAngkot(bodyColor: number, digit: string, withLetter: boolean): AngkotParts {
  const g = new THREE.Group();
  const bodyMat = std(bodyColor, 0.9);
  const body = boxWithEdges(3.4, 1.5, 1.5, bodyMat, 0.08);
  body.position.y = 1.05; g.add(body);
  const roof = boxWithEdges(3.5, 0.14, 1.6, std(bodyColor === 0x2fae5f ? 0x3cb96e : 0xe8b73a, 0.9), 0.06);
  roof.position.y = 1.88; g.add(roof);
  // rok bawah bodi (gelap) — menutup kolong
  const skirt = rboxMesh(3.0, 0.3, 1.42, std(0x2a2a2a, 0.95), 0.05);
  skirt.position.y = 0.3; g.add(skirt);
  // garis putih sisi selatan + lingkaran angka
  const stripe = rboxMesh(3.42, 0.14, 0.02, std(0xffffff, 0.9), 0.02);
  stripe.position.set(0, 0.5, 0.76); g.add(stripe);
  const num = new THREE.Mesh(
    new THREE.PlaneGeometry(0.55, 0.55),
    signMat(numberTexture(digit))
  );
  num.position.set(0.05, 0.85, 0.78); g.add(num);
  // jendela selatan (3) + kaca depan/belakang
  const glassMat = std(0x2a3542, 0.3);
  const windowGlows: THREE.Mesh[] = [];
  for (const wx of [-1.05, 0.05, 1.15]) {
    const win = boxWithEdges(0.85, 0.7, 0.05, glassMat, 0.03);
    win.position.set(wx, 1.45, 0.76); g.add(win);
    const glow = new THREE.Mesh(
      new THREE.PlaneGeometry(0.8, 0.65),
      new THREE.MeshBasicMaterial({ color: 0xffe9a0, transparent: true, opacity: 0.95 })
    );
    glow.position.set(wx, 1.45, 0.787);
    glow.visible = false;
    g.add(glow);
    windowGlows.push(glow);
  }
  const shieldF = boxWithEdges(0.05, 0.8, 1.1, glassMat, 0.03);
  shieldF.position.set(1.71, 1.25, 0); g.add(shieldF);
  const shieldB = boxWithEdges(0.05, 0.8, 1.1, glassMat, 0.03);
  shieldB.position.set(-1.71, 1.25, 0); g.add(shieldB);
  // lampu depan + bemper
  const headlightGlows: THREE.Mesh[] = [];
  for (const sz of [-0.45, 0.45]) {
    const lamp = boxWithEdges(0.06, 0.18, 0.25, std(0xffe9a0, 0.4), 0.02);
    lamp.position.set(1.72, 0.55, sz); g.add(lamp);
    const glow = new THREE.Mesh(
      new THREE.PlaneGeometry(0.5, 0.5),
      new THREE.MeshBasicMaterial({ map: lampGlowTexture(), transparent: true, opacity: 0.85, depthWrite: false })
    );
    glow.position.set(1.76, 0.55, sz);
    glow.rotation.y = Math.PI / 2;
    glow.visible = false;
    g.add(glow);
    headlightGlows.push(glow);
  }
  const bumpF = boxWithEdges(0.15, 0.2, 1.55, std(0x3a3a3a, 0.9), 0.03);
  bumpF.position.set(1.75, 0.35, 0); g.add(bumpF);
  const bumpB = boxWithEdges(0.15, 0.2, 1.55, std(0x3a3a3a, 0.9), 0.03);
  bumpB.position.set(-1.75, 0.35, 0); g.add(bumpB);
  // roda (4) + hubcap terang
  for (const wx of [-1.15, 1.15]) {
    for (const wz of [-0.78, 0.78]) {
      const wheel = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.2, 18), std(0x1a1a1a, 0.9));
      wheel.rotation.x = Math.PI / 2; wheel.position.set(wx, 0.28, wz); g.add(wheel);
      const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.24, 12), std(0xb8bcc0, 0.5));
      hub.rotation.x = Math.PI / 2; hub.position.set(wx, 0.28, wz); g.add(hub);
    }
  }
  // papan nomor atap (kotak putih + angka di muka selatan)
  const roofSign = boxWithEdges(0.7, 0.35, 0.5, std(0xffffff, 0.9), 0.04);
  roofSign.position.set(0.3, 2.12, 0); g.add(roofSign);
  const roofNum = new THREE.Mesh(
    new THREE.PlaneGeometry(0.3, 0.3),
    signMat(numberTexture(digit))
  );
  roofNum.position.set(0.3, 2.12, 0.26); g.add(roofNum);
  // surat pabrik (hanya Asep) — di jendela tengah selatan
  const letter = new THREE.Mesh(
    new THREE.PlaneGeometry(0.7, 0.49),
    signMat(letterTexture())
  );
  letter.position.set(0.05, 1.45, 0.795);
  letter.visible = withLetter;
  g.add(letter);
  // foto anak (hanya angkot 3) — di jendela sopir (depan, selatan)
  const photo = new THREE.Mesh(
    new THREE.PlaneGeometry(0.32, 0.42),
    signMat(photoTexture())
  );
  photo.position.set(1.15, 1.45, 0.795);
  photo.visible = !withLetter;
  g.add(photo);
  // "SIPUT" (hanya angkot 3) — di jendela belakang selatan, muncul scene 4+
  const siput = new THREE.Mesh(
    new THREE.PlaneGeometry(0.75, 0.5),
    signMat(siputTexture())
  );
  siput.position.set(-1.05, 1.45, 0.795);
  siput.visible = false;
  g.add(siput);
  return { group: g, windowGlows, headlightGlows, letter, photo, siput };
}

// Lampu jalan: tiang + lengan + kepala + glow + genangan cahaya.
// Kepala + glow HARUS masuk frame di shot malam (cacat Blender: lampu
// tidak masuk frame) — posisi tiang dipilih dekat jalur kamera scene 5.
export type LampParts = { group: THREE.Group; glow: THREE.Mesh; light: THREE.PointLight };
function buildLamp(): LampParts {
  const g = new THREE.Group();
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 3.2, 8), std(0x3a3a3a));
  pole.position.set(0, 1.6, 0); pole.castShadow = true; g.add(pole);
  const arm = rboxMesh(0.7, 0.08, 0.08, std(0x3a3a3a), 0.03);
  arm.position.set(0.3, 3.15, 0); g.add(arm);
  const head = boxWithEdges(0.3, 0.12, 0.2, std(0xffe9a0, 0.4), 0.03);
  head.position.set(0.6, 3.08, 0); g.add(head);
  const glow = new THREE.Mesh(
    new THREE.PlaneGeometry(1.6, 1.6),
    new THREE.MeshBasicMaterial({ map: lampGlowTexture(), transparent: true, opacity: 0.9, depthWrite: false })
  );
  glow.position.set(0.6, 3.0, 0);
  g.add(glow);
  const pool = new THREE.Mesh(new THREE.CircleGeometry(0.7, 24), new THREE.MeshBasicMaterial({ color: 0xffe9a0, transparent: true, opacity: 0.35, depthWrite: false }));
  pool.rotation.x = -Math.PI / 2; pool.position.set(0.6, 0.03, 0.2); g.add(pool);
  const light = new THREE.PointLight(0xffd27a, 0, 12, 1.5);
  light.position.set(0.6, 3.0, 0);
  g.add(light);
  return { group: g, glow, light };
}

// Gerbang PABRIK (z -13): tembok barat x 4..9 + timur x 15..20, pintu
// x 9..15, papan "PABRIK" 6,0 x 1,5 UTUH di atas pintu (lebar pintu 6 m,
// papan sama lebar — kamera scene 6 ditarik mundur supaya muat utuh).
function buildFactory(): { group: THREE.Group; windowGlows: THREE.Mesh[] } {
  const g = new THREE.Group();
  const z = -13;
  const wallMat = std(0x8a8a8a, 0.95);
  const wallW = boxWithEdges(5, 3.2, 0.4, wallMat, 0.08);
  wallW.position.set(6.5, 1.6, z); g.add(wallW);
  const wallE = boxWithEdges(5, 3.2, 0.4, wallMat, 0.08);
  wallE.position.set(17.5, 1.6, z); g.add(wallE);
  for (const px of [9, 15]) {
    const post = boxWithEdges(0.5, 3.6, 0.5, std(0x6a6a6a, 0.9), 0.06);
    post.position.set(px, 1.8, z); g.add(post);
  }
  const gateDark = new THREE.Mesh(new THREE.PlaneGeometry(5.5, 3.0), std(0x1a1a22, 1));
  gateDark.position.set(12, 1.5, z - 0.15); g.add(gateDark);
  // papan PABRIK — biru gelap teks putih (signTexture 1024x256, auto-fit)
  const signBack = boxWithEdges(6.1, 1.6, 0.06, std(0x1f3a6e, 0.9), 0.05);
  signBack.position.set(12, 4.3, z + 0.22); g.add(signBack);
  const sign = new THREE.Mesh(
    new THREE.PlaneGeometry(6.0, 1.5),
    signMat(signTexture("PABRIK", "", "#1f3a6e", "#ffffff"), 0.5)
  );
  sign.position.set(12, 4.3, z + 0.26); g.add(sign);
  // jendela pabrik menyala kuning (malam)
  const windowGlows: THREE.Mesh[] = [];
  for (const wx of [4.8, 6.4, 8.0, 16.2, 17.8, 19.4]) {
    const frame = boxWithEdges(0.9, 0.9, 0.06, std(0xffffff, 0.9), 0.03);
    frame.position.set(wx, 1.9, z + 0.22); g.add(frame);
    const glow = new THREE.Mesh(
      new THREE.PlaneGeometry(0.75, 0.75),
      new THREE.MeshBasicMaterial({ color: 0xffe9a0 })
    );
    glow.position.set(wx, 1.9, z + 0.26);
    glow.visible = false;
    g.add(glow);
    windowGlows.push(glow);
  }
  return { group: g, windowGlows };
}

// Rumpun rumput 3D (InstancedMesh) — zona tolak: plaza, jalan, trotoar.
function buildGrassTufts(): THREE.Group {
  const g = new THREE.Group();
  const ok = (x: number, z: number): boolean => {
    if (x > -12 && x < 18 && z > -12 && z < -1) return false; // plaza
    if (z >= -1 && z <= 3.5 && Math.abs(x) < 17) return false; // jalan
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
function asphaltCanvas(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#3a3f4a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) {
      const v = 40 + rnd() * 50;
      g.fillStyle = `rgba(${v | 0},${(v * 1.05) | 0},${(v * 1.2) | 0},${0.25 + rnd() * 0.35})`;
      g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2, 1 + rnd() * 2);
    }
  });
}

export class AngkotWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x7cc4f2);
  private udin: BlockyChar;
  private asep: BlockyChar;
  private baru: BlockyChar;
  private karya1: BlockyChar;
  private karya2: BlockyChar;
  private karya3: BlockyChar;
  private karya4: BlockyChar;
  private pemilik: BlockyChar;
  private anak: BlockyChar;
  private aku: BlockyChar;
  private hemi: THREE.HemisphereLight;
  private sun: THREE.DirectionalLight;
  private amb: THREE.AmbientLight;
  private skyDome: THREE.Mesh;
  private skyDay: THREE.CanvasTexture;
  private skyNight: THREE.CanvasTexture;
  private skyGolden: THREE.CanvasTexture;
  private angkot3: AngkotParts;
  private angkotAsep: AngkotParts;
  private factoryGlows: THREE.Mesh[];
  private lamp1: LampParts;
  private lamp2: LampParts;
  private moon: THREE.Group;
  private seatPanel: THREE.Group;
  private grassMat: THREE.MeshStandardMaterial;
  private plazaMat: THREE.MeshStandardMaterial;
  private roofMat: THREE.MeshStandardMaterial;
  private plankMat: THREE.MeshStandardMaterial;
  private wallMat: THREE.MeshStandardMaterial;
  private wallMatWhite: THREE.MeshStandardMaterial;
  private envDayRT: THREE.WebGLRenderTarget | null = null;
  private envFireRT: THREE.WebGLRenderTarget | null = null;
  private envLoaded = false;
  private scene: THREE.Scene | null = null;
  private clouds: THREE.Group[] = [];
  private leafSway: { mesh: THREE.Mesh; bx: number; by: number; bz: number; phase: number; amp: number }[] = [];

  constructor() {
    const root = this.root;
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

    this.skyDay = skyCanvas(false);
    this.skyNight = skyCanvasNight();
    this.skyGolden = skyCanvasGolden();
    this.skyDome = new THREE.Mesh(
      new THREE.SphereGeometry(46, 24, 16),
      new THREE.MeshBasicMaterial({ map: this.skyDay, side: THREE.BackSide, fog: false })
    );
    root.add(this.skyDome);

    // tanah rumput + plaza ubin + trotoar + jalan aspal + garis putih
    this.grassMat = new THREE.MeshStandardMaterial({ map: grassCanvas(), roughness: 1 });
    const grassTex = this.grassMat.map!;
    grassTex.wrapS = grassTex.wrapT = THREE.RepeatWrapping; grassTex.repeat.set(20, 20);
    const groundGeo = new THREE.CircleGeometry(34, 64);
    groundGeo.setAttribute("uv2", groundGeo.attributes.uv);
    const ground = new THREE.Mesh(groundGeo, this.grassMat);
    ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; root.add(ground);
    this.plazaMat = new THREE.MeshStandardMaterial({ map: brickCanvas(), roughness: 1 });
    const plazaTex = this.plazaMat.map!;
    plazaTex.wrapS = plazaTex.wrapT = THREE.RepeatWrapping; plazaTex.repeat.set(12, 5);
    const plazaGeo = new THREE.PlaneGeometry(30, 11);
    plazaGeo.setAttribute("uv2", plazaGeo.attributes.uv);
    const plaza = new THREE.Mesh(plazaGeo, this.plazaMat);
    plaza.rotation.x = -Math.PI / 2; plaza.position.set(3, 0.015, -6.5); plaza.receiveShadow = true; root.add(plaza);
    const walkMat = new THREE.MeshStandardMaterial({ map: plasterCanvas(), color: 0x9a938a, roughness: 1 });
    const walk = new THREE.Mesh(new THREE.PlaneGeometry(34, 1), walkMat);
    walk.rotation.x = -Math.PI / 2; walk.position.set(0, 0.018, -0.5); walk.receiveShadow = true; root.add(walk);
    const asphaltMat = new THREE.MeshStandardMaterial({ map: asphaltCanvas(), roughness: 1 });
    const asTex = asphaltMat.map!;
    asTex.wrapS = asTex.wrapT = THREE.RepeatWrapping; asTex.repeat.set(12, 2);
    const roadGeo = new THREE.PlaneGeometry(34, 4.5);
    roadGeo.setAttribute("uv2", roadGeo.attributes.uv);
    const road = new THREE.Mesh(roadGeo, asphaltMat);
    road.rotation.x = -Math.PI / 2; road.position.set(0, 0.02, 1.25); road.receiveShadow = true; root.add(road);
    for (let i = 0; i < 11; i++) {
      const dash = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.12), new THREE.MeshBasicMaterial({ color: 0xf5f5f5 }));
      dash.rotation.x = -Math.PI / 2; dash.position.set(-15 + i * 3, 0.025, 1.25); root.add(dash);
    }
    // trotoar hitam-putih di tepi jalan (pola stills Blender)
    for (let i = 0; i < 38; i++) {
      const c = i % 2 === 0 ? 0xf5f5f5 : 0x222222;
      for (const z of [-0.85, 3.35]) {
        const block = rboxMesh(0.88, 0.25, 0.3, std(c, 0.95), 0.02);
        block.position.set(-16.7 + i * 0.9, 0.125, z);
        root.add(block);
      }
    }

    // dinding plester krem/putih + genteng
    this.wallMat = new THREE.MeshStandardMaterial({ map: plasterCanvas(), color: 0xf5d6aa, roughness: 1 });
    const wallTex = this.wallMat.map!;
    wallTex.wrapS = wallTex.wrapT = THREE.RepeatWrapping; wallTex.repeat.set(2, 1);
    this.wallMatWhite = new THREE.MeshStandardMaterial({ map: plasterCanvas(), color: 0xfff6e0, roughness: 1 });
    const wallTexW = this.wallMatWhite.map!;
    wallTexW.wrapS = wallTexW.wrapT = THREE.RepeatWrapping; wallTexW.repeat.set(2, 1);
    this.roofMat = new THREE.MeshStandardMaterial({ map: roofCanvas(), roughness: 0.95 });
    this.plankMat = new THREE.MeshStandardMaterial({ map: planksCanvas(), roughness: 1 });

    // gedung TERMINAL (-6, 0, -13,5)
    const terminal = buildTerminal(this.roofMat, this.wallMat);
    terminal.position.set(-6, 0, -13.5);
    root.add(terminal);
    // rumah kampung latar
    const house1 = buildHouse(this.roofMat, this.wallMatWhite);
    house1.position.set(-14.5, 0, -8); house1.rotation.y = 0.5; root.add(house1);
    const house2 = buildHouse(this.roofMat, this.wallMat);
    house2.position.set(18, 0, 6); house2.rotation.y = -0.8; root.add(house2);
    // gunung + awan
    root.add(buildMountainRange());
    for (const [x, y, z, s] of [[-8, 13, -18, 1.2], [5, 14, -19, 1.5], [11, 12, -17, 1.0], [-16, 12.5, -22, 1.3], [18, 13.5, -24, 1.6], [0, 15, -26, 1.1]] as const) {
      const cloud = buildCloud(s);
      cloud.position.set(x, y, z);
      this.clouds.push(cloud);
      root.add(cloud);
    }
    // pohon kanopi bulat (jangan di jalur kamera/karakter)
    const treeSpecs: [number, number, number, number][] = [
      [-13, -3, 2.6, 1.5], [16.5, -0.5, 3.0, 1.7], [-12, 6, 2.8, 1.6], [14, 6.5, 2.4, 1.4],
    ];
    for (const [x, z, h, r] of treeSpecs) {
      const t = buildTree(h, r);
      t.group.position.set(x, 0, z);
      root.add(t.group);
      for (const c of t.canopies) {
        this.leafSway.push({ mesh: c, bx: c.position.x, by: c.position.y, bz: c.position.z, phase: rnd() * Math.PI * 2, amp: 0.04 + rnd() * 0.03 });
      }
    }

    // ---- papan JUMLAH JALAN (-0,2, -11): tiang kayu + bidang 2,8 x 3,55
    for (const px of [-1.55, 1.55]) {
      const post = rboxMesh(0.14, 0.9, 0.14, this.plankMat, 0.03);
      post.position.set(-0.2 + px, 0.45, -11.06);
      root.add(post);
    }
    const boardBack = boxWithEdges(2.9, 3.65, 0.08, std(0x6b4a2f, 0.9), 0.05);
    boardBack.position.set(-0.2, 1.85, -11.02); root.add(boardBack);
    const board = new THREE.Mesh(
      new THREE.PlaneGeometry(2.8, 3.55),
      signMat(boardTexture())
    );
    board.position.set(-0.2, 1.85, -10.97); root.add(board);
    // ---- papan JAM 10 (1,7, -11): 1,3 x 1,9
    for (const px of [-0.75, 0.75]) {
      const post = rboxMesh(0.12, 0.7, 0.12, this.plankMat, 0.03);
      post.position.set(2.3 + px, 0.35, -11.06);
      root.add(post);
    }
    const jamBack = boxWithEdges(1.4, 2.0, 0.08, std(0x3a2a1a, 0.9), 0.05);
    jamBack.position.set(2.3, 1.35, -11.02); root.add(jamBack);
    const jam = new THREE.Mesh(
      new THREE.PlaneGeometry(1.3, 1.9),
      signMat(jam10Texture())
    );
    jam.position.set(2.3, 1.35, -10.97); root.add(jam);

    // ---- angkot 3 (hijau) + angkot Asep #7 (kuning)
    this.angkot3 = buildAngkot(0x2fae5f, "3", false);
    this.angkot3.group.position.set(3.0, 0, -7.5);
    root.add(this.angkot3.group);
    this.angkotAsep = buildAngkot(0xe8b73a, "7", true);
    this.angkotAsep.group.position.set(8.5, 0, -7.5);
    root.add(this.angkotAsep.group);

    // ---- gerbang PABRIK + lampu jalan + bulan
    const factory = buildFactory();
    root.add(factory.group);
    this.factoryGlows = factory.windowGlows;
    this.lamp1 = buildLamp();
    this.lamp1.group.position.set(3.5, 0, -0.4);
    root.add(this.lamp1.group);
    this.lamp2 = buildLamp();
    this.lamp2.group.position.set(-7, 0, -0.4);
    root.add(this.lamp2.group);
    this.moon = new THREE.Group();
    const moonDisc = new THREE.Mesh(new THREE.CircleGeometry(1.5, 32), new THREE.MeshBasicMaterial({ color: 0xfdf6d0, fog: false }));
    this.moon.add(moonDisc);
    const moonGlow = new THREE.Mesh(
      new THREE.PlaneGeometry(5, 5),
      new THREE.MeshBasicMaterial({ map: glowTexture(), transparent: true, opacity: 0.5, depthWrite: false, fog: false })
    );
    moonGlow.position.z = -0.1;
    this.moon.add(moonGlow);
    this.moon.position.set(-12, 16, -28);
    this.moon.visible = false;
    root.add(this.moon);

    // ---- panel sandaran bangku belakang (scene 8 saja)
    this.seatPanel = new THREE.Group();
    const panelBack = boxWithEdges(1.9, 1.5, 0.08, std(0x5a3b2a, 0.9), 0.05);
    this.seatPanel.add(panelBack);
    const panelFace = new THREE.Mesh(
      new THREE.PlaneGeometry(1.8, 1.5),
      signMat(markerTexture())
    );
    panelFace.position.z = 0.05;
    this.seatPanel.add(panelFace);
    this.seatPanel.position.set(2.5, 0.85, -6.55);
    this.seatPanel.visible = false;
    root.add(this.seatPanel);

    // ---- karakter ----
    this.udin = new BlockyChar({ shirt: 0xe07b2e, pants: 0x6b4a2f, hair: 0x8a8a8a, hairStyle: "flat", moustache: true });
    this.asep = new BlockyChar({ shirt: 0x2f6a8a, pants: 0x2a2a2e, hair: 0x1a1a1a, hairStyle: "flat" });
    this.baru = new BlockyChar({ shirt: 0x2a7a6a, pants: 0x2a2a2e, hair: 0x1a1a1a, hairStyle: "flat" });
    this.karya1 = new BlockyChar({ shirt: 0x3a6ab0, pants: 0x2a4a7a, hairStyle: "hijab", skirt: true });
    this.karya2 = new BlockyChar({ shirt: 0x3a6ab0, pants: 0x2a4a7a, hairStyle: "hijab", skirt: true });
    this.karya3 = new BlockyChar({ shirt: 0x3a6ab0, pants: 0x2a4a7a, hairStyle: "hijab", skirt: true });
    this.karya4 = new BlockyChar({ shirt: 0x3a6ab0, pants: 0x2a4a7a, hairStyle: "hijab", skirt: true });
    this.pemilik = new BlockyChar({ shirt: 0x8a6a3a, pants: 0x3a3a3a, hair: 0x8a8a8a, hairStyle: "flat", moustache: true });
    this.anak = new BlockyChar({ shirt: 0x3a6ab0, pants: 0x2a4a7a, hair: 0x1a1a1a, hairStyle: "flat", scale: 0.7 });
    this.aku = new BlockyChar({ shirt: 0x15803d, pants: 0x1e3a5f, hairStyle: "cap" });
    root.add(this.udin.group, this.asep.group, this.baru.group,
      this.karya1.group, this.karya2.group, this.karya3.group, this.karya4.group,
      this.pemilik.group, this.anak.group, this.aku.group);

    // bayangan lembut PCFSoft: semua mesh Standard melempar + menerima
    // bayangan, KECUALI material Basic (langit/awan/glow/disc bayangan).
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
    walk.castShadow = false;
    root.add(buildGrassTufts());
  }

  private charByKey(key: string): BlockyChar | null {
    switch (key) {
      case "udin": return this.udin;
      case "asep": return this.asep;
      case "baru": return this.baru;
      case "karya1": return this.karya1;
      case "karya2": return this.karya2;
      case "karya3": return this.karya3;
      case "karya4": return this.karya4;
      case "pemilik": return this.pemilik;
      case "anak": return this.anak;
      case "aku": return this.aku;
      default: return null;
    }
  }

  setScene(scene: THREE.Scene) { this.scene = scene; }

  // Muat tekstur PBR Poly Haven (diffuse + normal + roughness + AO).
  // Semua opsional: gagal = fallback prosedural tetap dipakai. Timeout 15 dtk.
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
    applyPBR(this.plazaMat, { diff: brickD, nor: brickN, rough: brickR, ao: brickA }, 12, 5, 0.8);
    this.roofMat.color.set(0xffffff);
    applyPBR(this.roofMat, { diff: roofD, nor: roofN, rough: roofR, ao: roofA }, 2, 2, 0.7);
    applyPBR(this.plankMat, { diff: plankD, nor: plankN, rough: plankR }, 1, 1, 0.6);
    applyPBR(this.wallMat, { diff: plasterD, nor: plasterN, rough: plasterR }, 2, 1, 0.5);
    applyPBR(this.wallMatWhite, { diff: plasterD, nor: plasterN, rough: plasterR }, 2, 1, 0.5);
  }

  // HDRI sebagai scene.environment via PMREM: 1k siang + 1k api (dipakai
  // sebagai environment golden/fajar).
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

  private setLight(mode: "siang" | "malam" | "golden") {
    const setEnv = (rt: THREE.WebGLRenderTarget | null, intensity: number) => {
      if (!this.scene) return;
      this.scene.environment = rt ? rt.texture : null;
      const s = this.scene as THREE.Scene & { environmentIntensity?: number };
      if ("environmentIntensity" in s) s.environmentIntensity = intensity;
    };
    const night = mode === "malam";
    const golden = mode === "golden";
    if (night) {
      this.background.set(0x0a1030);
      this.hemi.color.set(0x8aa0c8); this.hemi.groundColor.set(0x1a2030); this.hemi.intensity = 0.85;
      this.sun.color.set(0x9ab0ff); this.sun.intensity = 0.5;
      this.sun.position.set(-4, 9, 3);
      this.amb.color.set(0x2a3450); this.amb.intensity = 0.75;
      (this.skyDome.material as THREE.MeshBasicMaterial).map = this.skyNight;
      if (this.scene) this.scene.fog = new THREE.Fog(0x0e1830, 20, 70);
      setEnv(null, 0);
    } else if (golden) {
      this.background.set(0xffd9a0);
      this.hemi.color.set(0xffd9a0); this.hemi.groundColor.set(0x6a4a30); this.hemi.intensity = 0.9;
      this.sun.color.set(0xff9a3a); this.sun.intensity = 1.6;
      this.sun.position.set(10, 3, 4);
      this.amb.color.set(0x8a5a40); this.amb.intensity = 0.6;
      (this.skyDome.material as THREE.MeshBasicMaterial).map = this.skyGolden;
      if (this.scene) this.scene.fog = new THREE.Fog(0xffd9a0, 18, 62);
      setEnv(this.envFireRT, 0.3);
    } else {
      this.background.set(0x7ec8f0);
      this.hemi.color.set(0xf2f8ff); this.hemi.groundColor.set(0xa8a080); this.hemi.intensity = 1.1;
      this.sun.color.set(0xfff2d0); this.sun.intensity = 2.0;
      this.sun.position.set(6, 8, 6);
      this.amb.color.set(0x9ab0c0); this.amb.intensity = 0.55;
      (this.skyDome.material as THREE.MeshBasicMaterial).map = this.skyDay;
      if (this.scene) this.scene.fog = new THREE.Fog(0xcfe4f2, 18, 62);
      setEnv(this.envDayRT, 0.3);
    }
    this.skyDome.visible = true;
    if (this.scene) this.scene.background = null;
    // lampu + jendela menyala hanya malam; bulan hanya malam; awan siang/golden
    for (const lamp of [this.lamp1, this.lamp2]) {
      lamp.light.intensity = night ? 30 : 0;
      lamp.glow.visible = night;
    }
    for (const gl of [...this.angkot3.windowGlows, ...this.angkotAsep.windowGlows]) gl.visible = night;
    for (const gl of [...this.angkot3.headlightGlows, ...this.angkotAsep.headlightGlows]) gl.visible = night;
    for (const gl of this.factoryGlows) gl.visible = night;
    this.moon.visible = night;
    for (const cl of this.clouds) cl.visible = !night;
  }

  update(f: number, cam: THREE.PerspectiveCamera) {
    const t = f / FPS;
    const beat = beatAt(t);
    const B = BEATS[beat - 1];
    const u = clamp01((t - B.start) / (B.end - B.start));
    // gerak idle POSE-TO-POSE: langkah diskret per N frame, dua pose
    // tegas bergantian, TANPA sinus/drift (karakter).
    const stp = (n: number) => Math.floor(f / n) % 2;
    this.setLight(B.light);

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

    // ---- gerak HALUS dunia (hanya dunia) ----
    for (const cl of this.clouds) {
      cl.position.x += 0.002;
      if (cl.position.x > 26) cl.position.x = -26;
    }
    for (const leaf of this.leafSway) {
      leaf.mesh.position.x = leaf.bx + Math.sin(t * 0.7 + leaf.phase) * leaf.amp;
      leaf.mesh.position.y = leaf.by + Math.cos(t * 0.55 + leaf.phase) * leaf.amp * 0.6;
    }

    // ---- karakter: posisi dasar per scene + animasi sub-fase ----
    const all = [this.udin, this.asep, this.baru, this.karya1, this.karya2, this.karya3, this.karya4, this.pemilik, this.anak, this.aku];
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

    // ---- angkot: posisi default + pergerakan per scene ----
    this.angkot3.group.visible = true;
    this.angkotAsep.group.visible = true;
    this.angkot3.group.position.set(3.0, 0, -7.5);
    this.angkot3.group.rotation.y = 0;
    this.angkotAsep.group.position.set(8.5, 0, -7.5);
    this.angkotAsep.group.rotation.y = 0;
    // "SIPUT" di kaca belakang angkot 3 muncul sejak ditulis (t >= 30,48)
    this.angkot3.siput.visible = t >= 30.48;
    this.seatPanel.visible = beat === 8;
    if (beat === 5) {
      // malam terakhir: angkot lain sudah pulang, angkot 3 parkir di pinggir jalan
      this.angkotAsep.group.visible = false;
      this.angkot3.group.position.set(6.5, 0, 1.0);
    } else if (beat === 6) {
      // Asep pulang jam 9: angkotnya melaju ke timur lalu hilang (t >= 49,5)
      if (t >= 47.3) {
        const ax = 8.5 + (t - 47.3) * 4;
        this.angkotAsep.group.position.set(ax, 0, -7.5);
        if (t >= 49.5) this.angkotAsep.group.visible = false;
      }
    } else if (beat === 11) {
      // fajar: angkot 3 jalan ke timur di jalan aspal
      this.angkot3.group.position.set(lerp(-2, 6, u), 0, 1.25);
      // Shot penutup (95,6-98,22) membidik gerbang PABRIK saja: angkot Asep
      // disembunyikan di cut itu supaya tidak tersisa sepotong kuning di tepi
      // frame (pola template: visibilitas per-beat).
      if (t >= 95.6) this.angkotAsep.group.visible = false;
    }

    // ---- animasi per scene ----
    const march = (phase: number): [number, number] => {
      const s = Math.floor(f / 4 + phase) % 2 === 0 ? 0.6 : -0.6;
      return [s, -s];
    };
    if (beat === 1) {
      // Shot 2-4 membidik papan dari dekat: Aku menggeser ke barat sejak
      // cut 2,5 dtk supaya lengan/kepalanya tidak menutupi angka "7" baris
      // Asep (cacat f150 r2).
      if (t >= 2.5) this.aku.group.position.set(-2.8, 0, -8.8);
      // Udin + Aku menunjuk papan (pompa lengan, langkah 10 frame)
      const p = stp(10) === 0 ? 0 : 1;
      this.udin.setPose({ armR: p ? [-1.2, -0.2] : [0, 0.15], headTiltZ: p ? 0.08 : -0.08 });
      this.aku.setPose({ armR: p ? [-1.2, 0.2] : [0, -0.15], headTiltZ: p ? -0.08 : 0.08 });
    } else if (beat === 2) {
      const p = stp(10) === 0 ? 0 : 1;
      this.aku.setPose({ armR: p ? [-1.2, 0.2] : [0, -0.15] });
      this.asep.setPose({ armL: p ? [0, 0.15] : [-0.6, 0.15], headTiltZ: p ? 0.06 : -0.06 });
    } else if (beat === 3) {
      // Udin di kemudi: tangan di setir (lengan depan), menoleh ke penumpang
      const p = stp(10) === 0 ? 0 : 1;
      this.udin.setPose({ armR: [-1.1, -0.15], armL: [-1.1, 0.15], headTiltZ: p ? 0.1 : -0.05 });
      this.karya1.setPose({ armL: p ? [0, 0.3] : [-0.5, 0.3], headTiltX: p ? 0.1 : 0 });
    } else if (beat === 4) {
      // shot SIPUT (30,5-33,7): Udin menggeser ke barat supaya tidak
      // menutupi kartu SIPUT (pola template beat 4: karakter digeser saat cut)
      if (t >= 30.5 && t < 33.7) this.udin.group.position.set(-0.8, 0, -6.3);
      // penumpang berjalan ke timur menuju angkot Asep (0,5 m/dtk)
      const walk = (t - 27.73) * 0.5;
      const [l1, r1] = march(0);
      const [l2, r2] = march(0.5);
      this.karya1.group.position.set(2.5 + walk, 0, -6.5);
      this.karya1.setPose({ legL: l1, legR: r1, armL: [-0.5, 0.2], armR: [0.5, -0.2], tiltX: 0.08 });
      this.karya2.group.position.set(4.0 + walk, 0, -6.5);
      this.karya2.setPose({ legL: l2, legR: r2, armL: [-0.5, 0.2], armR: [0.5, -0.2], tiltX: 0.08 });
      // pemilik marah: pompa lengan menunjuk (langkah 6 frame)
      const pt = stp(6) === 0 ? -1.4 : -1.0;
      this.pemilik.setPose({ armR: [pt, -0.2], headTiltX: 0.1 });
      // Udin menunduk sedih
      this.udin.setPose({ headTiltX: stp(10) === 0 ? 0.25 : 0.15, armL: [0, 0.1], armR: [0, -0.1] });
      this.asep.setPose({ armL: stp(10) === 0 ? [0, 0.3] : [-0.5, 0.3] });
    } else if (beat === 5) {
      // Udin sendirian di bawah lampu: menunduk, menoleh kiri-kanan pelan
      const p = stp(12) === 0 ? 0 : 1;
      this.udin.setPose({ headTiltX: 0.22, headTiltZ: p ? 0.12 : -0.12, armL: [0, 0.1], armR: [0, -0.1] });
      this.udin.group.rotation.y = p ? 0.25 : -0.25;
    } else if (beat === 6) {
      // sopir baru pulang jam 9 (berjalan ke timur sejak 48,5)
      if (t >= 48.5) {
        const bx = 3.0 + (t - 48.5) * 0.6;
        const [l, r] = march(0);
        this.baru.group.position.set(bx, 0, -6.3);
        this.baru.setPose({ legL: l, legR: r, armL: [-0.5, 0.2], armR: [0.5, -0.2], tiltX: 0.08 });
      } else {
        this.baru.setPose({ armR: stp(10) === 0 ? [-0.6, -0.2] : [0, -0.2] });
      }
      // 4 karyawan di gerbang: kaget sejak 49,92 (kepala menoleh + lengan naik)
      const shock = t >= 49.92;
      for (const k of [this.karya1, this.karya2, this.karya3, this.karya4]) {
        if (shock) k.setExpr("shock");
        k.setPose({
          headTiltZ: stp(10) === 0 ? 0.08 : -0.08,
          armR: shock ? [stp(8) === 0 ? -0.9 : -0.5, -0.2] : [0, 0.15],
        });
      }
    } else if (beat === 7) {
      // karyawan 1 bertanya (pompa lengan), Asep menggeleng (kepala)
      const p = stp(6) === 0 ? 0 : 1;
      this.karya1.setPose({ armR: [p ? -1.3 : -0.9, -0.2], headTiltZ: 0.08 });
      for (const k of [this.karya2, this.karya3, this.karya4]) {
        k.setPose({ headTiltZ: stp(10) === 0 ? 0.1 : -0.1, armL: stp(10) === 0 ? [0, 0.3] : [-0.4, 0.3] });
      }
      this.asep.setPose({ headTiltZ: p ? 0.18 : -0.18, armL: [0, 0.15], armR: [0, -0.15] });
    } else if (beat === 8) {
      // sopir baru mengusap bangku (pompa lengan kanan, langkah 6 frame)
      const p = stp(6) === 0 ? 0 : 1;
      this.baru.setPose({ armR: [p ? -1.0 : -0.4, -0.2], headTiltX: 0.15, headTiltZ: p ? 0.06 : -0.06 });
    } else if (beat === 9) {
      // anak jalan kaki ke timur 0,8 m/dtk di jalan gelap
      const cx = -6 + (t - 71.85) * 0.8;
      const [l, r] = march(0);
      this.anak.group.position.set(cx, 0, 1.5);
      this.anak.setPose({ legL: l, legR: r, armL: [-0.5, 0.2], armR: [0.5, -0.2], tiltX: 0.08 });
      this.udin.setPose({ headTiltX: stp(10) === 0 ? 0.2 : 0.12, armL: [0, 0.1], armR: [0, -0.1] });
    } else if (beat === 10) {
      // Udin di kemudi: menunduk, tangan di setir; mengangkat kepala saat "rugi"
      const p = stp(10) === 0 ? 0 : 1;
      this.udin.setPose({
        armR: [-1.1, -0.15], armL: [-1.1, 0.15],
        headTiltX: u > 0.55 ? (p ? 0.05 : 0.12) : 0.25,
      });
    } else if (beat === 11) {
      // penutup fajar: Udin melambai pelan, Aku diam
      const wv = stp(8) === 0 ? 0 : 1;
      this.udin.setPose({ armR: [0, wv ? -2.0 : -2.6], headTiltZ: wv ? 0.06 : -0.06 });
      this.udin.setExpr("smile");
      this.aku.setPose({ armL: wv ? [0, 0.15] : [-0.4, 0.15] });
    }
  }
}
