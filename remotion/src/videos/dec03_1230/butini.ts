// Dec03_1230 — halaman + atap rumah desa Ayu, SIANG TERIK -> SORE HANGAT.
// Satu zona (x=0): rumah di belakang (dinding depan z -2,2; atap genteng
// bubung y 3,7 z -3,7, lis y 2,55 z -1,4); halaman tanah z -1..4,6;
// pagar bambu z 4,6; jalan tanah z 5,2..7; kursi (1,0, 1,6), meja
// (-3,4, 1,2), pohon mangga (5,0, -1,0), pohon pisang (-6,5, 0,5).
// MILO — kucing oranye 3D primitif (BUKAN kartu RianChar): badan dua segmen
// (depan + belakang) yang bisa berpuntir BERLAWANAN ARAH saat jatuh
// (righting reflex), ekor terangkat, kaki merentang di udara. Kepala bulat,
// mata titik hitam, garis oranye gelap — konsisten di semua adegan.
// Anak kucing = Milo yang sama skala 0,55.
// Karakter: AYU (8 tahun, RianChar build kid, dress pink). Gerakan
// pose-to-pose tegas dan cepat (poseOpts: transisi 30% awal shot, tahan
// 70%) — TANPA sway/drift sinus lambat. JANGAN pakai Math.random() di
// tekstur — seeded PRNG mulberry32.
// Kamera: planShots lokal (butini.ts) — 2 shot per adegan, hard cut di 50%,
// shot ke-2 dipilih yang aman via shotRisky; kalau semua berisiko, tetap
// di shot 1. driveCam DULU, baru karakter faceCamera.
import * as THREE from "three";
import { STORY, FPS, SCENE_STARTS, SCENE_FRAMES, TOTAL, type SceneDef } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { driveCam, shotRisky, type Kick, type ShotPlan } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };

const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const basic = (color: number) => new THREE.MeshBasicMaterial({ color });

function outlined(geo: THREE.BufferGeometry, mat: THREE.Material, s = 1.06): THREE.Group {
  const g = new THREE.Group();
  const m = new THREE.Mesh(geo, mat);
  const h = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0x111111, side: THREE.BackSide }));
  h.scale.setScalar(s);
  g.add(h);
  g.add(m);
  return g;
}
const mesh = (geo: THREE.BufferGeometry, mat: THREE.Material) => new THREE.Mesh(geo, mat);

// ---------------------------------------------------------------- seeded random
function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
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

function groundTexture(): THREE.CanvasTexture {
  // halaman tanah desa siang: cokelat-tanah + bercak rumput hijau di tepi
  const rnd = mulberry32(20261203);
  return canvasTex(1024, 768, (g, w, h) => {
    g.fillStyle = "#b99a68";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 90; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 46;
      g.fillStyle = `rgba(${140 + rnd() * 40},${105 + rnd() * 30},${62 + rnd() * 22},${0.25 + rnd() * 0.3})`;
      g.beginPath(); g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
    for (let i = 0; i < 700; i++) {
      g.fillStyle = `rgba(${90 + rnd() * 60},${70 + rnd() * 40},${40 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 3);
    }
    // rumput di tepi atas + bawah kanvas (tepi halaman)
    for (let i = 0; i < 160; i++) {
      const y = rnd() < 0.5 ? rnd() * 60 : h - rnd() * 60;
      g.fillStyle = `rgba(${70 + rnd() * 40},${120 + rnd() * 40},${50 + rnd() * 25},${0.5 + rnd() * 0.4})`;
      g.beginPath(); g.ellipse(rnd() * w, y, 6 + rnd() * 16, 4 + rnd() * 8, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
  });
}

function pathTexture(): THREE.CanvasTexture {
  // jalan tanah: lebih terang + jejak roda / batu kecil
  const rnd = mulberry32(304);
  return canvasTex(1024, 128, (g, w, h) => {
    g.fillStyle = "#c8ab7c";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(${120 + rnd() * 40},${95 + rnd() * 30},${60 + rnd() * 20},${0.3 + rnd() * 0.3})`;
      g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 8 + rnd() * 26, 4 + rnd() * 8, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
    for (const y of [h * 0.28, h * 0.72]) { // dua jejak roda
      g.fillStyle = "rgba(120,90,55,0.35)";
      g.fillRect(0, y - 5, w, 10);
    }
    for (let i = 0; i < 26; i++) {
      g.fillStyle = `rgba(${100 + rnd() * 50},${100 + rnd() * 40},${95 + rnd() * 30},0.7)`;
      g.beginPath(); g.arc(rnd() * w, rnd() * h, 2 + rnd() * 4, 0, Math.PI * 2); g.fill();
    }
  });
}

function roofTexture(): THREE.CanvasTexture {
  // genteng terakota: baris-baris lengkung
  const rnd = mulberry32(405);
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#b5502e";
    g.fillRect(0, 0, w, h);
    const rowH = 42, colW = 42;
    for (let y = 0; y < h + rowH; y += rowH) {
      for (let x = -colW; x < w + colW; x += colW) {
        const off = (Math.floor(y / rowH) % 2) * colW * 0.5;
        const shade = 150 + rnd() * 60;
        g.fillStyle = `rgb(${shade},${Math.round(shade * 0.42)},${Math.round(shade * 0.22)})`;
        g.beginPath(); g.arc(x + off, y, colW * 0.52, 0, Math.PI); g.fill();
        g.fillStyle = "rgba(60,20,8,0.55)";
        g.beginPath(); g.arc(x + off, y, colW * 0.52, 0, Math.PI); g.stroke();
      }
    }
    for (let y = 0; y < h; y += rowH) {
      g.fillStyle = "rgba(40,14,6,0.5)";
      g.fillRect(0, y, w, 3);
    }
  });
}

function wallTexture(): THREE.CanvasTexture {
  // dinding plester krem + noda + bata bawah
  const rnd = mulberry32(506);
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#f0e2c0";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) {
      g.fillStyle = `rgba(${180 + rnd() * 40},${150 + rnd() * 30},${100 + rnd() * 25},${0.15 + rnd() * 0.2})`;
      g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 20 + rnd() * 60, 12 + rnd() * 30, rnd() * 3, 0, Math.PI * 2); g.fill();
    }
    // bata bawah
    g.fillStyle = "#a86a4a";
    g.fillRect(0, h - 90, w, 90);
    g.fillStyle = "rgba(60,30,15,0.5)";
    for (let y = h - 90; y < h; y += 22) g.fillRect(0, y, w, 3);
    for (let x = 0; x < w; x += 54) g.fillRect(x, h - 90, 3, 90);
  });
}

function woodTexture(): THREE.CanvasTexture {
  // papan kayu cokelat + serat
  const rnd = mulberry32(607);
  return canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = "#8a5f36";
    g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 42) {
      g.fillStyle = "rgba(40,20,8,0.55)";
      g.fillRect(x, 0, 3, h);
      g.fillStyle = `rgba(${150 + rnd() * 40},${105 + rnd() * 25},${60 + rnd() * 18},0.5)`;
      g.fillRect(x + 3, 0, 36, h);
    }
    for (let i = 0; i < 60; i++) {
      g.fillStyle = `rgba(50,28,10,${0.15 + rnd() * 0.25})`;
      const x = rnd() * w;
      g.fillRect(x, rnd() * h, 1.5 + rnd() * 2, 20 + rnd() * 60);
    }
  });
}

function barkTexture(): THREE.CanvasTexture {
  const rnd = mulberry32(708);
  return canvasTex(256, 512, (g, w, h) => {
    g.fillStyle = "#5a4030";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 18) {
      g.fillStyle = "rgba(25,14,8,0.5)";
      g.fillRect(0, y, w, 4);
      g.fillStyle = "rgba(110,82,52,0.45)";
      g.fillRect(0, y + 4, w, 3);
    }
    for (let i = 0; i < 70; i++) {
      g.fillStyle = `rgba(25,15,8,${0.15 + rnd() * 0.3})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 6 + rnd() * 16);
    }
  });
}

function signTexture(): THREE.CanvasTexture {
  // papan "RUMAH AYU" — teks HARUS terbaca utuh di shot lebar
  return canvasTex(512, 128, (g, w, h) => {
    g.fillStyle = "#2e6b34";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 6;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 62px 'DejaVu Sans', sans-serif";
    g.fillText("RUMAH AYU", w / 2, h / 2 + 2);
  });
}

function stakeTexture(): THREE.CanvasTexture {
  // papan "1 METER" di patok adegan 13
  return canvasTex(256, 96, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 6;
    g.strokeRect(5, 5, w - 10, h - 10);
    g.fillStyle = "#2a2a2a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 52px 'DejaVu Sans', sans-serif";
    g.fillText("1 METER", w / 2, h / 2 + 2);
  });
}

// Papan diagram TWIST (adegan 11): teks HARUS terbaca utuh — papan 3,2 m
// difoto dari ~7 m dengan noPush.
function boardTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3a22";
    g.lineWidth = 10;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#2a2a2a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 64px 'DejaVu Sans', sans-serif";
    g.fillText("BADAN DEPAN & BELAKANG", w / 2, 66);
    // dua lingkaran + panah melengkung BERLAWANAN ARAH
    const arrow = (cx: number, cy: number, r: number, clockwise: boolean, col: string) => {
      g.strokeStyle = col;
      g.lineWidth = 20;
      g.beginPath();
      const a0 = clockwise ? -0.4 : Math.PI + 0.4;
      const a1 = clockwise ? Math.PI * 1.9 : -Math.PI * 0.9;
      g.arc(cx, cy, r, a0, a1, !clockwise);
      g.stroke();
      // kepala panah di ujung busur
      const ae = clockwise ? Math.PI * 1.9 : -Math.PI * 0.9;
      const ex = cx + r * Math.cos(ae), ey = cy + r * Math.sin(ae);
      const tx = clockwise ? -Math.sin(ae) : Math.sin(ae);
      const ty = clockwise ? Math.cos(ae) : -Math.cos(ae);
      g.fillStyle = col;
      g.beginPath();
      g.moveTo(ex + tx * 34, ey + ty * 34);
      g.lineTo(ex - ty * 20, ey + tx * 20);
      g.lineTo(ex + ty * 20, ey - tx * 20);
      g.closePath();
      g.fill();
    };
    arrow(280, 300, 105, true, "#c25a2e");
    arrow(744, 300, 105, false, "#2e6b34");
    g.fillStyle = "#2a2a2a";
    g.font = "900 56px 'DejaVu Sans', sans-serif";
    g.fillText("DEPAN", 280, 450);
    g.fillText("BELAKANG", 744, 450);
    g.fillStyle = "#c0353a";
    g.font = "900 54px 'DejaVu Sans', sans-serif";
    g.fillText("BERPUTAR BERLAWANAN ARAH", w / 2, 560);
  });
}

// ---------------------------------------------------------------- Milo
// Kucing oranye 3D primitif. Badan sepanjang sumbu x (kepala +x). Dua segmen
// (front/back) berpivot di tengah badan (0, 0,26, 0) supaya bisa berpuntir
// berlawanan arah (roll sumbu x) saat jatuh — inti righting reflex.
// Kepala pusat y ~0,42 saat berdiri (dipakai scan geometri: MILO_HEAD_Y).
export type MiloParts = {
  group: THREE.Group;
  front: THREE.Group;
  back: THREE.Group;
  tail: THREE.Group;
  legFL: THREE.Mesh; legFR: THREE.Mesh; legBL: THREE.Mesh; legBR: THREE.Mesh;
  headY: number;
};

const MILO_ORANGE = 0xe8892e;
const MILO_DARK = 0xc96a1a;
const MILO_CREAM = 0xf7e3c0;

function buildMilo(scale = 1): MiloParts {
  const group = new THREE.Group();
  group.rotation.order = "YXZ"; // yaw dulu, baru roll sumbu-x (sumbu badan)
  const front = new THREE.Group();
  const back = new THREE.Group();
  front.position.set(0, 0.26, 0);
  back.position.set(0, 0.26, 0);
  group.add(front, back);

  // --- segmen depan: dada + kepala + kaki depan ---
  const chest = outlined(new THREE.SphereGeometry(0.15, 18, 14), std(MILO_ORANGE, 0.9), 1.04);
  chest.scale.set(1.25, 1, 0.92);
  chest.position.set(0.14, 0, 0);
  front.add(chest);
  // perut krem
  const belly = mesh(new THREE.SphereGeometry(0.115, 14, 10), std(MILO_CREAM, 0.95));
  belly.scale.set(1.15, 0.82, 0.7);
  belly.position.set(0.13, -0.045, 0);
  front.add(belly);
  // kepala (pusat y dunia ~0,26 + 0,10 = 0,36; atas kepala ~0,51)
  const head = outlined(new THREE.SphereGeometry(0.15, 18, 14), std(MILO_ORANGE, 0.9), 1.04);
  head.position.set(0.34, 0.10, 0);
  front.add(head);
  // telinga: dua kerucut
  for (const s of [-1, 1]) {
    const ear = mesh(new THREE.ConeGeometry(0.05, 0.1, 8), std(MILO_ORANGE, 0.9));
    ear.position.set(0.30, 0.26, s * 0.085);
    ear.rotation.z = -0.15;
    ear.rotation.x = s * 0.18;
    front.add(ear);
    const earIn = mesh(new THREE.ConeGeometry(0.028, 0.06, 8), std(0xf2a0a0, 0.9));
    earIn.position.set(0.315, 0.245, s * 0.085);
    earIn.rotation.z = -0.15;
    earIn.rotation.x = s * 0.18;
    front.add(earIn);
  }
  // mata titik hitam (gaya RianShort) + hidung merah muda
  for (const s of [-1, 1]) {
    const eye = mesh(new THREE.SphereGeometry(0.022, 10, 8), basic(0x111111));
    eye.position.set(0.47, 0.13, s * 0.062);
    front.add(eye);
  }
  const nose = mesh(new THREE.SphereGeometry(0.018, 8, 8), basic(0xe86a7a));
  nose.position.set(0.49, 0.07, 0);
  front.add(nose);
  // garis oranye gelap di kepala + dada (3 garis)
  for (const [x, y] of [[0.30, 0.20], [0.24, 0.21], [0.18, 0.02]] as const) {
    const stripe = mesh(new THREE.BoxGeometry(0.02, 0.02, 0.16), std(MILO_DARK, 0.9));
    stripe.position.set(x, y, 0);
    front.add(stripe);
  }
  // kaki depan
  const mkLeg = (x: number, z: number) => {
    const leg = mesh(new THREE.CylinderGeometry(0.032, 0.038, 0.26, 8), std(MILO_ORANGE, 0.9));
    leg.position.set(x, -0.13, z);
    return leg;
  };
  const legFL = mkLeg(0.16, 0.075);
  const legFR = mkLeg(0.16, -0.075);
  front.add(legFL, legFR);

  // --- segmen belakang: bokong + kaki belakang + ekor ---
  const rear = outlined(new THREE.SphereGeometry(0.16, 18, 14), std(MILO_ORANGE, 0.9), 1.04);
  rear.scale.set(1.3, 1, 0.95);
  rear.position.set(-0.15, 0, 0);
  back.add(rear);
  const bellyB = mesh(new THREE.SphereGeometry(0.12, 14, 10), std(MILO_CREAM, 0.95));
  bellyB.scale.set(1.2, 0.82, 0.72);
  bellyB.position.set(-0.14, -0.045, 0);
  back.add(bellyB);
  for (const x of [-0.08, -0.20]) {
    const stripe = mesh(new THREE.BoxGeometry(0.02, 0.02, 0.17), std(MILO_DARK, 0.9));
    stripe.position.set(x, 0.10, 0);
    back.add(stripe);
  }
  const legBL = mkLeg(-0.17, 0.08);
  const legBR = mkLeg(-0.17, -0.08);
  back.add(legBL, legBR);
  // ekor terangkat: 3 ruas melengkung ke atas-belakang, pivot di pangkal
  const tail = new THREE.Group();
  tail.position.set(-0.30, 0.06, 0);
  const tailSegs: [number, number, number][] = [
    [0.02, 0.10, 0.35], [-0.06, 0.22, 0.7], [-0.16, 0.30, 0.95],
  ];
  tailSegs.forEach(([x, y, rz], i) => {
    const seg = mesh(new THREE.CylinderGeometry(0.032 - i * 0.004, 0.036 - i * 0.004, 0.16, 8), std(MILO_ORANGE, 0.9));
    seg.position.set(x, y, 0);
    seg.rotation.z = rz;
    tail.add(seg);
  });
  const tailTip = mesh(new THREE.SphereGeometry(0.032, 8, 8), std(MILO_DARK, 0.9));
  tailTip.position.set(-0.22, 0.36, 0);
  tail.add(tailTip);
  back.add(tail);

  group.scale.setScalar(scale);
  return { group, front, back, tail, legFL, legFR, legBL, legBR, headY: 0.42 * scale };
}

// ---------------------------------------------------------------- props
function buildChair(): THREE.Group {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  const seat = mesh(new THREE.BoxGeometry(0.5, 0.06, 0.5), wood);
  seat.position.y = 0.45;
  g.add(seat);
  const backrest = mesh(new THREE.BoxGeometry(0.5, 0.62, 0.05), wood);
  backrest.position.set(0, 0.78, -0.23);
  backrest.rotation.x = -0.1;
  g.add(backrest);
  for (const [x, z] of [[-0.21, -0.21], [0.21, -0.21], [-0.21, 0.21], [0.21, 0.21]] as const) {
    const leg = mesh(new THREE.BoxGeometry(0.06, 0.45, 0.06), wood);
    leg.position.set(x, 0.225, z);
    g.add(leg);
  }
  return g;
}

function buildTable(): THREE.Group {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  const top = mesh(new THREE.BoxGeometry(1.3, 0.07, 0.75), wood);
  top.position.y = 0.78;
  g.add(top);
  for (const [x, z] of [[-0.58, -0.3], [0.58, -0.3], [-0.58, 0.3], [0.58, 0.3]] as const) {
    const leg = mesh(new THREE.BoxGeometry(0.08, 0.75, 0.08), wood);
    leg.position.set(x, 0.375, z);
    g.add(leg);
  }
  return g;
}

function buildDoll(): THREE.Group {
  // boneka kecil Ayu: kepala bulat + rambut + gaun pink, tinggi ~0,38
  const g = new THREE.Group();
  const dress = outlined(new THREE.ConeGeometry(0.13, 0.24, 14), std(0xe86a8a, 0.9), 1.05);
  dress.position.y = 0.12;
  g.add(dress);
  const head = outlined(new THREE.SphereGeometry(0.095, 16, 12), std(0xf5c9a0, 0.9), 1.05);
  head.position.y = 0.30;
  g.add(head);
  const hair = mesh(new THREE.SphereGeometry(0.1, 14, 10), std(0x2a1a12, 0.95));
  hair.scale.set(1, 0.75, 1);
  hair.position.set(-0.015, 0.335, 0);
  g.add(hair);
  for (const s of [-1, 1]) {
    const eye = mesh(new THREE.SphereGeometry(0.013, 8, 8), basic(0x111111));
    eye.position.set(0.085, 0.31, s * 0.038);
    g.add(eye);
    const arm = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.14, 8), std(0xf5c9a0, 0.9));
    arm.position.set(0, 0.18, s * 0.13);
    arm.rotation.x = s * 0.5;
    g.add(arm);
  }
  return g;
}

function buildSpoon(): THREE.Group {
  // sendok perak (metalness rendah — pelajaran dec02: metalness tinggi tanpa
  // env map jadi hitam)
  const g = new THREE.Group();
  const silver = new THREE.MeshStandardMaterial({ color: 0xd8d8dc, roughness: 0.35, metalness: 0.25 });
  const handle = mesh(new THREE.BoxGeometry(0.025, 0.17, 0.008), silver);
  handle.position.y = -0.06;
  g.add(handle);
  const bowl = mesh(new THREE.SphereGeometry(0.035, 14, 10), silver);
  bowl.scale.set(1, 0.35, 1.35);
  bowl.position.y = 0.05;
  g.add(bowl);
  return g;
}

function buildBoard(): THREE.Group {
  const g = new THREE.Group();
  for (const x of [-1.75, 1.75]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.6, 10), std(0x5d4128));
    post.position.set(x, 1.3, -0.08);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(3.4, 2.15, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.55, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(3.2, 2.0),
    new THREE.MeshStandardMaterial({ map: boardTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.55, 0.05);
  g.add(board);
  return g;
}

function buildStake(): THREE.Group {
  const g = new THREE.Group();
  const post = mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.0, 8), std(0x6b4a2f));
  post.position.y = 0.5;
  g.add(post);
  const board = mesh(
    new THREE.PlaneGeometry(0.95, 0.36),
    new THREE.MeshStandardMaterial({ map: stakeTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.12, 0.03);
  g.add(board);
  // garis ukur 1 m (garis merah di tiang)
  const mark = mesh(new THREE.BoxGeometry(0.11, 0.03, 0.02), basic(0xc0353a));
  mark.position.set(0, 1.0, 0.06);
  g.add(mark);
  return g;
}

// ---------------------------------------------------------------- dunia
function buildHouse(): THREE.Group {
  const g = new THREE.Group();
  const wallMat = new THREE.MeshStandardMaterial({ map: wallTexture(), roughness: 0.95 });
  const roofMat = new THREE.MeshStandardMaterial({ map: roofTexture(), roughness: 0.9 });
  const woodMat = new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 });
  // dinding utama (x -4,75..0,75, y 0..2,6, z -5,2..-2,2)
  const walls = mesh(new THREE.BoxGeometry(5.5, 2.6, 3.0), wallMat);
  walls.position.set(-2.0, 1.3, -3.7);
  g.add(walls);
  // atap depan + belakang (kemiringan 26,6 deg = 0,4636 rad; bubung y 3,7
  // z -3,7; lis y 2,55 z -1,4 / -6,0)
  const slope = Math.atan2(1.15, 2.3);
  for (const s of [1, -1]) {
    const roof = mesh(new THREE.BoxGeometry(6.1, 0.14, 2.9), roofMat);
    roof.position.set(-2.0, 3.12, -3.7 + s * 1.15);
    roof.rotation.x = s * slope;
    g.add(roof);
  }
  // bubung atap
  const ridge = mesh(new THREE.BoxGeometry(6.1, 0.12, 0.3), std(0x8a3a20, 0.9));
  ridge.position.set(-2.0, 3.72, -3.7);
  g.add(ridge);
  // segitiga gable di kedua ujung (Shape + Extrude)
  const tri = new THREE.Shape();
  tri.moveTo(-1.5, 0);
  tri.lineTo(1.5, 0);
  tri.lineTo(0, 1.15);
  tri.closePath();
  const gableGeo = new THREE.ExtrudeGeometry(tri, { depth: 0.12, bevelEnabled: false });
  for (const x of [-5.0, 0.94]) {
    const gable = mesh(gableGeo, wallMat);
    gable.position.set(x, 2.6, -3.7);
    gable.rotation.y = Math.PI / 2;
    g.add(gable);
  }
  // pintu kayu (x -3,4) + kusen
  const door = mesh(new THREE.BoxGeometry(0.95, 1.95, 0.08), woodMat);
  door.position.set(-3.4, 0.98, -2.16);
  g.add(door);
  const knob = mesh(new THREE.SphereGeometry(0.04, 8, 8), std(0x3a2a18, 0.7));
  knob.position.set(-3.05, 0.98, -2.11);
  g.add(knob);
  // jendela (x -1,0): kusen + kaca + jeruji
  const winFrame = mesh(new THREE.BoxGeometry(1.2, 1.1, 0.08), woodMat);
  winFrame.position.set(-1.0, 1.5, -2.16);
  g.add(winFrame);
  const glass = mesh(new THREE.PlaneGeometry(1.0, 0.9), new THREE.MeshStandardMaterial({ color: 0x9fd4e8, roughness: 0.25, metalness: 0.1 }));
  glass.position.set(-1.0, 1.5, -2.11);
  g.add(glass);
  for (const [w, h, x, y] of [[0.06, 0.9, -1.0, 1.5], [1.0, 0.06, -1.0, 1.5]] as const) {
    const bar = mesh(new THREE.BoxGeometry(w, h, 0.02), woodMat);
    bar.position.set(x, y, -2.10);
    g.add(bar);
  }
  // teras kayu + 2 anak tangga di depan pintu
  const deck = mesh(new THREE.BoxGeometry(4.2, 0.12, 1.2), woodMat);
  deck.position.set(-2.0, 0.06, -1.6);
  g.add(deck);
  for (const [w, y, z] of [[1.4, 0.05, -0.85], [1.0, 0.14, -0.95]] as const) {
    const step = mesh(new THREE.BoxGeometry(w, 0.1, 0.3), std(0x7a6a58, 1));
    step.position.set(-3.4, y, z);
    g.add(step);
  }
  // papan nama "RUMAH AYU" di tengah dinding atas — terbaca utuh di wide
  const signBack = mesh(new THREE.BoxGeometry(2.0, 0.56, 0.06), std(0x2e6b34, 0.9));
  signBack.position.set(-2.0, 2.15, -2.16);
  g.add(signBack);
  const sign = mesh(
    new THREE.PlaneGeometry(1.9, 0.48),
    new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 })
  );
  sign.position.set(-2.0, 2.15, -2.12);
  g.add(sign);
  return g;
}

function buildFence(): THREE.Group {
  // pagar bambu z 4,6, x -8..8, celah gerbang x 0,3..1,7
  const g = new THREE.Group();
  const rnd = mulberry32(909);
  const bamboo = (shade: number) => std(shade, 0.9);
  for (let x = -8; x <= 8; x += 0.28) {
    if (x > 0.3 && x < 1.7) continue;
    const h = 1.05 + rnd() * 0.15;
    const slat = mesh(new THREE.CylinderGeometry(0.035, 0.035, h, 7), bamboo(rnd() < 0.5 ? 0xc8a860 : 0xb89a52));
    slat.position.set(x, h / 2, 4.6);
    g.add(slat);
  }
  for (const y of [0.35, 0.9]) {
    const rail = mesh(new THREE.CylinderGeometry(0.04, 0.04, 16.4, 8), std(0x8a6a3a, 0.9));
    rail.rotation.z = Math.PI / 2;
    rail.position.set(0, y, 4.6);
    g.add(rail);
  }
  // tiang gerbang
  for (const x of [0.3, 1.7]) {
    const post = mesh(new THREE.CylinderGeometry(0.07, 0.08, 1.35, 8), std(0x6b4a2f, 0.9));
    post.position.set(x, 0.675, 4.6);
    g.add(post);
  }
  return g;
}

function buildMangoTree(): THREE.Group {
  const g = new THREE.Group();
  const trunk = mesh(
    new THREE.CylinderGeometry(0.2, 0.32, 2.8, 10),
    new THREE.MeshStandardMaterial({ map: barkTexture(), roughness: 1 })
  );
  trunk.position.y = 1.4;
  g.add(trunk);
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2 + 0.4;
    const branch = mesh(new THREE.CylinderGeometry(0.05, 0.09, 1.6, 8), std(0x3d2c1e, 1));
    branch.position.set(Math.cos(a) * 0.6, 3.0, Math.sin(a) * 0.6);
    branch.rotation.order = "YXZ";
    branch.rotation.y = -a + Math.PI / 2;
    branch.rotation.x = 1.0;
    g.add(branch);
  }
  const greens = [0x3a6b2e, 0x447a34, 0x2f5c26, 0x4d8a3a];
  const blobs: [number, number, number, number][] = [
    [0, 3.9, 0, 1.4], [-1.2, 3.4, 0.3, 1.0], [1.2, 3.5, -0.3, 1.05],
    [0.2, 4.6, 0.1, 0.9], [-0.5, 4.1, -0.7, 0.8], [0.6, 4.0, 0.8, 0.75],
  ];
  blobs.forEach(([x, y, z, rad], i) => {
    const b = outlined(new THREE.SphereGeometry(rad, 18, 14), std(greens[i % greens.length], 1), 1.03);
    b.position.set(x, y, z);
    g.add(b);
  });
  // buah mangga oranye
  const fruitR = mulberry32(1212);
  for (let i = 0; i < 9; i++) {
    const f = outlined(new THREE.SphereGeometry(0.09, 10, 8), std(0xe8892e, 0.8), 1.1);
    const a = fruitR() * Math.PI * 2;
    f.position.set(Math.cos(a) * (0.7 + fruitR() * 0.7), 3.1 + fruitR() * 0.8, Math.sin(a) * (0.7 + fruitR() * 0.7));
    g.add(f);
  }
  return g;
}

function buildBanana(): THREE.Group {
  // pohon pisang: batang pendek + 5 daun besar melengkung
  const g = new THREE.Group();
  const stem = mesh(new THREE.CylinderGeometry(0.16, 0.22, 1.6, 10), std(0x7a9a4a, 0.9));
  stem.position.y = 0.8;
  g.add(stem);
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2 + 0.3;
    const leaf = mesh(new THREE.SphereGeometry(0.9, 12, 8), std(i % 2 ? 0x4d8a3a : 0x3f7a32, 0.95));
    leaf.scale.set(1.6, 0.12, 0.5);
    leaf.position.set(Math.cos(a) * 0.85, 1.9, Math.sin(a) * 0.85);
    leaf.rotation.y = -a;
    leaf.rotation.z = 0.35;
    g.add(leaf);
  }
  return g;
}

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  chair: THREE.Group;
  table: THREE.Group;
  doll: THREE.Group;
  spoon: THREE.Group;
  board: THREE.Group;
  stake: THREE.Group;
  sunDisc: THREE.Mesh;
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xbfd9ff, 0x8a7a5a, 1.15);
  const sun = new THREE.DirectionalLight(0xfff2d0, 1.7);
  sun.position.set(6, 10, 6);
  const amb = new THREE.AmbientLight(0x8090a0, 0.5);
  root.add(hemi, sun, amb);

  // tanah halaman 22 x 16 (pusat z 1 -> z -7..9)
  const groundTex = groundTexture();
  const ground = mesh(new THREE.PlaneGeometry(22, 16), new THREE.MeshStandardMaterial({ map: groundTex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  ground.position.set(0, 0, 1);
  root.add(ground);
  // jalan tanah (bidang terpisah — deterministik, bukan bagian tekstur tanah)
  const pathTex = pathTexture();
  pathTex.wrapS = THREE.RepeatWrapping;
  pathTex.repeat.set(3, 1);
  const path = mesh(new THREE.PlaneGeometry(22, 1.8), new THREE.MeshStandardMaterial({ map: pathTex, roughness: 1 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(0, 0.015, 6.1);
  root.add(path);

  // matahari (cakram) + awan — posisi matahari digeser per cahaya di update()
  const sunDisc = mesh(new THREE.CircleGeometry(0.9, 32), new THREE.MeshBasicMaterial({ color: 0xfff6c8, fog: false }));
  sunDisc.position.set(7, 9, -13);
  root.add(sunDisc);
  const cloudR = mulberry32(1313);
  for (let i = 0; i < 4; i++) {
    const cloud = new THREE.Group();
    const cx = -9 + i * 6 + cloudR() * 2;
    for (let j = 0; j < 3; j++) {
      const puff = mesh(new THREE.SphereGeometry(0.9 + cloudR() * 0.6, 12, 10),
        new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1 }));
      puff.scale.y = 0.55;
      puff.position.set(j * 1.1 - 1.1, cloudR() * 0.3, 0);
      cloud.add(puff);
    }
    cloud.position.set(cx, 8.5 + cloudR() * 1.5, -9 - cloudR() * 3);
    root.add(cloud);
  }

  // bukit latar + rumah tetangga siluet
  for (const [x, z, s] of [[-10, -12, 1], [9, -13, 1.2]] as const) {
    const hill = mesh(new THREE.SphereGeometry(6, 20, 14), std(0x5a8a4a, 1));
    hill.scale.set(s, 0.32, 0.5);
    hill.position.set(x, -0.4, z);
    root.add(hill);
  }
  for (const [x, z] of [[-8, -9.5], [7.5, -10]] as const) {
    const h = new THREE.Group();
    const b = mesh(new THREE.BoxGeometry(2.2, 1.4, 1.8), std(0xc8a888, 1));
    b.position.y = 0.7;
    h.add(b);
    const r = mesh(new THREE.ConeGeometry(1.7, 0.9, 4), std(0x8a4a2e, 1));
    r.position.y = 1.85;
    r.rotation.y = Math.PI / 4;
    r.scale.set(1.15, 1, 0.95);
    h.add(r);
    h.position.set(x, 0, z);
    root.add(h);
  }

  root.add(buildHouse());
  root.add(buildFence());
  const mango = buildMangoTree();
  mango.position.set(5.0, 0, -1.0);
  root.add(mango);
  const banana = buildBanana();
  banana.position.set(-6.5, 0, 0.5);
  root.add(banana);
  // semak
  for (const [x, z, s] of [[-5.5, 3.0, 1], [6.5, 3.5, 1.1], [-7.0, -2.0, 0.9], [7.8, 0.5, 1]] as const) {
    const bush = outlined(new THREE.SphereGeometry(0.7, 14, 10), std(0x3a6b2e, 1), 1.04);
    bush.scale.set(s, s * 0.7, s);
    bush.position.set(x, 0.35, z);
    root.add(bush);
  }
  // rumpun rumput + bunga + batu (seeded, dijauhi dari jalur karakter)
  const tuftR = mulberry32(1414);
  for (let i = 0; i < 16; i++) {
    const x = -9 + tuftR() * 18;
    const z = tuftR() < 0.5 ? -0.8 + tuftR() * 1.2 : 3.6 + tuftR() * 1.4;
    if (Math.abs(x) < 4 && z > 0 && z < 3.5) continue;
    if (Math.abs(x + 3.4) < 0.9 && Math.abs(z - 1.2) < 0.9) continue; // meja
    if (Math.abs(x - 1.0) < 0.7 && Math.abs(z - 1.6) < 0.7) continue; // kursi
    const tuft = mesh(new THREE.ConeGeometry(0.13, 0.5 + tuftR() * 0.35, 6), std(i % 2 ? 0x4d8a3a : 0x3f7a32, 1));
    tuft.position.set(x, 0.25, z);
    tuft.rotation.z = (tuftR() - 0.5) * 0.3;
    root.add(tuft);
  }
  for (let i = 0; i < 8; i++) {
    const x = (i % 2 ? 4.5 : -5.5) + tuftR() * 1.5;
    const z = 3.8 + tuftR() * 1.0;
    const stem = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.3, 6), std(0x3f7a32, 1));
    stem.position.set(x, 0.15, z);
    root.add(stem);
    const bloom = mesh(new THREE.SphereGeometry(0.06, 8, 8), basic([0xe86a8a, 0xffd21f, 0xffffff][i % 3]));
    bloom.position.set(x, 0.32, z);
    root.add(bloom);
  }
  for (let i = 0; i < 7; i++) {
    const stone = mesh(new THREE.SphereGeometry(0.12 + tuftR() * 0.12, 10, 8), std(0x9a9a92, 1));
    stone.scale.y = 0.55;
    stone.position.set(-8 + tuftR() * 16, 0.05, -0.5 + tuftR() * 5);
    root.add(stone);
  }

  const chair = buildChair();
  chair.position.set(1.0, 0, 1.6);
  root.add(chair);
  const table = buildTable();
  table.position.set(-3.4, 0, 1.2);
  root.add(table);
  const doll = buildDoll();
  root.add(doll);
  const spoon = buildSpoon();
  root.add(spoon);
  const board = buildBoard();
  board.position.set(-0.6, 0, 0.7);
  root.add(board);
  const stake = buildStake();
  stake.position.set(-0.2, 0, 0.8);
  root.add(stake);

  return { root, hemi, sun, amb, chair, table, doll, spoon, board, stake, sunDisc };
}

// ---------------------------------------------------------------- shot plan lokal
// 2 shot per adegan, hard cut di 50% (tanpa glide) — memenuhi "kamera
// berpindah tiap 2-4 detik". Shot ke-2 dipilih yang aman via shotRisky;
// kalau semua berisiko, tetap di shot 1 (jangan pernah potong ke framing
// yang diketahui buruk — pelajaran rianCam.ts).
function planShotsDec03(scene: SceneDef, sceneLen: number): ShotPlan[] {
  const shots = scene.shots ?? [scene.cam];
  if (shots.length < 2) return [{ shot: shots[0], start: 0, len: sceneLen }];
  const reframeAt = Math.round(sceneLen * 0.5);
  let idx = -1;
  for (let i = 1; i < shots.length; i++) {
    if (!shotRisky(shots[i], scene.chars)) { idx = i; break; }
  }
  if (idx < 0) return [{ shot: shots[0], start: 0, len: sceneLen }];
  return [
    { shot: shots[0], start: 0, len: reframeAt },
    { shot: shots[idx], start: reframeAt, len: sceneLen - reframeAt },
  ];
}

// ---------------------------------------------------------------- characters
// AYU (8 tahun): build kid (kepala y ~1,07 — dipakai scan geometri),
// dress pink, rambut hitam.
const AYU_OUTFIT: Outfit = { jacket: "#e86a8a", pants: "#3b5b9a", boots: "#7a4a2a", hat: "hair", hair: "#2a1a12", dress: "#e86a8a", skin: "#f5c9a0", build: "kid" };
const SEED: Record<string, number> = { ayu: 5 };
const KICKS: Kick[] = [
  [3.98, 0.5], // Milo mendarat dari atap (adegan 1, u=0,6 — VO asli)
  [73.58, 0.6], // kata "0,3 DETIK" — momen spektakuler (adegan 12, VO asli)
];

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x79b8e8);
  private ayu: RianChar;
  private milo: MiloParts;
  private kitten: MiloParts;
  private dunia: ReturnType<typeof buildDunia>;

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);

    this.ayu = new RianChar(AYU_OUTFIT, 5);
    root.add(this.ayu.group);
    this.milo = buildMilo(1);
    root.add(this.milo.group);
    this.kitten = buildMilo(0.55);
    root.add(this.kitten.group);
    void TOTAL;
    void SCENE_FRAMES;
  }

  private charByKey(key: string): RianChar | null {
    return key === "ayu" ? this.ayu : null;
  }

  private resetMiloPose(m: MiloParts) {
    m.group.rotation.x = 0;
    m.front.rotation.x = 0;
    m.back.rotation.x = 0;
    m.front.rotation.z = 0;
    m.back.rotation.z = 0;
    m.legFL.rotation.z = 0;
    m.legFR.rotation.z = 0;
    m.legBL.rotation.z = 0;
    m.legBR.rotation.z = 0;
    m.legFL.rotation.x = 0;
    m.legFR.rotation.x = 0;
    m.legBL.rotation.x = 0;
    m.legBR.rotation.x = 0;
  }

  private faceMiloTo(m: MiloParts, tx: number, tz: number) {
    const dx = tx - m.group.position.x;
    const dz = tz - m.group.position.z;
    if (Math.abs(dx) + Math.abs(dz) < 0.05) return;
    m.group.rotation.y = Math.atan2(-dz, dx);
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;

    // ---- cahaya per babak: siang terik (adegan 1-10) -> sore hangat (11-17) ----
    if (scene.light === "siang") {
      this.background.set(0x79b8e8);
      this.dunia.hemi.color.set(0xbfd9ff);
      this.dunia.hemi.groundColor.set(0x8a7a5a);
      this.dunia.hemi.intensity = 1.15;
      this.dunia.sun.color.set(0xfff2d0);
      this.dunia.sun.intensity = 1.7;
      this.dunia.sun.position.set(6, 10, 6);
      this.dunia.amb.intensity = 0.5;
      this.dunia.sunDisc.position.set(7, 9, -13);
      (this.dunia.sunDisc.material as THREE.MeshBasicMaterial).color.set(0xfff6c8);
    } else {
      this.background.set(0xf2b879);
      this.dunia.hemi.color.set(0xffd9a0);
      this.dunia.hemi.groundColor.set(0x6a5a48);
      this.dunia.hemi.intensity = 1.0;
      this.dunia.sun.color.set(0xffb060);
      this.dunia.sun.intensity = 1.4;
      this.dunia.sun.position.set(-7, 4, 5);
      this.dunia.amb.intensity = 0.45;
      this.dunia.sunDisc.position.set(-8, 5.5, -13);
      (this.dunia.sunDisc.material as THREE.MeshBasicMaterial).color.set(0xffcf7a);
    }

    // ---- kamera: driveCam DULU, baru karakter faceCamera ----
    const plan = planShotsDec03(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));
    driveCam(cam, plan, t, f, KICKS);

    // ---- Ayu (RianChar) ----
    for (const c of [this.ayu]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? 0);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY;
      c.faceCamera(cam.position);
    }

    // ---- Milo + anak kucing ----
    const miloSpec = scene.chars.find((c) => c.key === "milo");
    const kittenSpec = scene.chars.find((c) => c.key === "kitten");
    const ayuSpec = scene.chars.find((c) => c.key === "ayu");
    const ayuX = ayuSpec?.x ?? 0;
    const ayuZ = ayuSpec?.z ?? 0;
    // Milo menghadap Ayu di shot lebar (shotIdx 0), menghadap KAMERA di
    // shot close-up (shotIdx 1) supaya wajahnya terbaca penonton; snap yaw
    // terjadi tepat saat hard cut, jadi tidak terlihat (r1: Milo membelakangi
    // kamera di shot close-up f720/f2120).
    const faceX = shotIdx === 1 ? cam.position.x : ayuX;
    const faceZ = shotIdx === 1 ? cam.position.z : ayuZ;
    this.milo.group.visible = !!miloSpec;
    this.kitten.group.visible = !!kittenSpec;
    this.resetMiloPose(this.milo);
    this.resetMiloPose(this.kitten);
    // ekor: kibasan pose-to-pose per shot (bukan sway sinus) — ekor naik
    // di semua adegan kecuali anak kucing sedih (adegan 15: ekor turun)
    const tailFlick = (shotIdx % 2 ? 0.12 : -0.12) * smooth(clamp01(lu / 0.3));
    this.milo.tail.rotation.z = -0.25 + tailFlick;
    this.kitten.tail.rotation.z = sceneId === 15 ? 0.85 : -0.25 + tailFlick;

    if (miloSpec) {
      const m = this.milo;
      const mx = miloSpec.x, mz = miloSpec.z ?? 0;
      switch (sceneId) {
        case 1: { // jatuh dari atap: duduk di atap (u 0-0,15), tergelincir
          // + putaran penuh (u 0,15-0,6, roll = pi*sin(pi*p): terbalik di
          // tengah jatuh, tegak saat mendarat), mendarat (u > 0,6)
          if (u < 0.15) {
            m.group.position.set(-2.0, 2.8, -1.9);
          } else {
            const p = clamp01((u - 0.15) / 0.45);
            const y = lerp(2.8, 0, p * p);
            m.group.position.set(-2.0, y, lerp(-1.9, -0.6, p));
            const roll = Math.PI * Math.sin(p * Math.PI);
            const tw = 0.55 * Math.sin(p * Math.PI);
            m.group.rotation.x = roll;
            m.front.rotation.x = tw;
            m.back.rotation.x = -tw;
            const sp = Math.sin(p * Math.PI);
            m.legFL.rotation.z = 0.5 * sp;
            m.legFR.rotation.z = -0.5 * sp;
            m.legBL.rotation.z = -0.45 * sp;
            m.legBR.rotation.z = 0.45 * sp;
          }
          if (u >= 0.6) this.faceMiloTo(m, faceX, faceZ);
          break;
        }
        case 2: { // berjalan santai x -2,0 -> -1,2, z -0,6 -> 0,6
          const w = smooth(clamp01(u / 0.6));
          m.group.position.set(lerp(-2.0, -1.2, w), 0, lerp(-0.6, 0.6, w));
          this.faceMiloTo(m, faceX, faceZ);
          break;
        }
        case 3: case 4: { // duduk, ekor terangkat, menatap Ayu
          m.group.position.set(mx, 0, mz);
          this.faceMiloTo(m, faceX, faceZ);
          break;
        }
        case 5: { // jatuh dari kursi: duduk di kursi (u 0-0,2), lalu jatuh
          // ke (1,0, 0, 2,4) dengan putaran penuh (roll = pi*sin(pi*p))
          if (u < 0.2) {
            m.group.position.set(1.0, 0.48, 1.6);
          } else {
            const p = clamp01((u - 0.2) / 0.4);
            m.group.position.set(1.0, lerp(0.48, 0, p * p), lerp(1.6, 2.4, p));
            const roll = Math.PI * Math.sin(p * Math.PI);
            const tw = 0.5 * Math.sin(p * Math.PI);
            m.group.rotation.x = roll;
            m.front.rotation.x = tw;
            m.back.rotation.x = -tw;
            const sp = Math.sin(p * Math.PI);
            m.legFL.rotation.z = 0.5 * sp;
            m.legFR.rotation.z = -0.5 * sp;
            m.legBL.rotation.z = -0.45 * sp;
            m.legBR.rotation.z = 0.45 * sp;
          }
          if (u >= 0.6) this.faceMiloTo(m, faceX, faceZ);
          break;
        }
        case 6: { // melompat dari pagar (3,0, 1,1, 4,6) -> (3,0, 0, 3,4), busur
          const p = clamp01(u / 0.5);
          const y = (1 - p) * 1.1 + 0.9 * Math.sin(p * Math.PI);
          m.group.position.set(3.0, Math.max(0, y), lerp(4.6, 3.4, p));
          if (u < 0.5) {
            const tw = 0.3 * Math.sin(p * Math.PI);
            m.front.rotation.x = tw;
            m.back.rotation.x = -tw;
            m.legFL.rotation.z = 0.4 * Math.sin(p * Math.PI);
            m.legFR.rotation.z = -0.4 * Math.sin(p * Math.PI);
          } else this.faceMiloTo(m, faceX, faceZ);
          break;
        }
        case 7: case 11: case 13: case 16: case 17: { // duduk / berdiri diam
          m.group.position.set(mx, 0, mz);
          this.faceMiloTo(m, faceX, faceZ);
          break;
        }
        case 8: { // melompat anggun dari meja (-2,6, 0,82, 1,2) -> (-1,0, 0, 3,4)
          const p = clamp01(u / 0.45);
          const y = (1 - p) * 0.82 + 0.55 * Math.sin(p * Math.PI);
          m.group.position.set(lerp(-2.6, -1.0, p), Math.max(0, y), lerp(1.2, 3.4, p));
          if (u < 0.45) {
            // putaran kecil penuh gaya: roll 0,8*sin(pi*p) kembali ke 0
            m.group.rotation.x = 0.8 * Math.sin(p * Math.PI);
            const tw = 0.6 * Math.sin(p * Math.PI);
            m.front.rotation.x = tw;
            m.back.rotation.x = -tw;
          } else this.faceMiloTo(m, faceX, faceZ);
          break;
        }
        case 9: { // close-up telinga: duduk menghadap kamera
          m.group.position.set(mx, 0, mz);
          this.faceMiloTo(m, cam.position.x, cam.position.z);
          break;
        }
        case 10: { // meregang: punggung melengkung (pose-to-pose, tahan)
          const s = smooth(clamp01(u / 0.3));
          m.group.position.set(mx, 0, mz);
          m.back.rotation.z = -0.38 * s;
          m.front.rotation.z = 0.24 * s;
          // kaki depan merentang ke depan, kaki belakang ke belakang
          m.legFL.rotation.x = -0.5 * s;
          m.legFR.rotation.x = -0.5 * s;
          m.legBL.rotation.x = 0.3 * s;
          m.legBR.rotation.x = 0.3 * s;
          m.tail.rotation.z = -0.45;
          this.faceMiloTo(m, faceX, faceZ);
          break;
        }
        case 12: { // SPEKTAKULER gerak lambat — 3 fase: (A) duduk tegak di
          // atap u 0-0,1; (B) tergelincir, berputar jadi terbalik u 0,1-0,35
          // (roll 0 -> pi, y 2,8 -> 2,2); (C) righting gerak lambat u 0,35-0,9
          // (roll pi -> 0, puntiran depan/belakang +/-0,8, kaki merentang,
          // y 2,2 -> 0); mendarat u > 0,9.
          if (u < 0.1) {
            m.group.position.set(-2.0, 2.8, -1.9);
          } else if (u < 0.35) {
            const q = smooth((u - 0.1) / 0.25);
            m.group.rotation.x = Math.PI * q;
            m.group.position.set(-2.0, lerp(2.8, 2.2, q), lerp(-1.9, -1.5, q));
          } else {
            const p = clamp01((u - 0.35) / 0.55);
            const y = lerp(2.2, 0, p);
            m.group.position.set(-2.0, y, lerp(-1.5, -0.6, p));
            const roll = Math.PI * (1 - p);
            const tw = 0.8 * Math.sin(p * Math.PI);
            m.group.rotation.x = roll;
            m.front.rotation.x = tw;
            m.back.rotation.x = -tw;
            const sp = Math.sin(p * Math.PI);
            m.legFL.rotation.z = 0.7 * sp;
            m.legFR.rotation.z = -0.7 * sp;
            m.legBL.rotation.z = -0.6 * sp;
            m.legBR.rotation.z = 0.6 * sp;
          }
          if (u >= 0.9) this.faceMiloTo(m, faceX, faceZ);
          break;
        }
        case 14: case 15: { // duduk di samping anak kucing
          m.group.position.set(mx, 0, mz);
          this.faceMiloTo(m, kittenSpec?.x ?? ayuX, kittenSpec?.z ?? ayuZ);
          break;
        }
        default: {
          m.group.position.set(mx, 0, mz);
          this.faceMiloTo(m, faceX, faceZ);
        }
      }
    }
    if (kittenSpec) {
      this.kitten.group.position.set(kittenSpec.x, 0, kittenSpec.z ?? 0);
      this.faceMiloTo(this.kitten, ayuX, ayuZ);
    }

    // ---- props ----
    // boneka: di meja adegan 7 (jatuh terbalik u 0,25-0,6) -> tergeletak
    // di tanah adegan 7 akhir + adegan 8; tersembunyi di adegan lain.
    // y akhir 0,40 (r2: y 0,06 membuat kepala + ujung gaun terkubur —
    // rotasi x=pi membalik sumbu y, jadi badan terbalik butuh y 0,40
    // supaya kepala menyentuh tanah, bukan masuk ke dalamnya).
    const doll = this.dunia.doll;
    if (sceneId === 7) {
      doll.visible = true;
      const p = smooth(clamp01((u - 0.25) / 0.35));
      doll.position.set(-3.4, lerp(0.82, 0.40, p * p), lerp(1.2, 2.0, p));
      doll.rotation.x = Math.PI * p;
      doll.rotation.z = 0;
    } else if (sceneId === 8) {
      doll.visible = true;
      doll.position.set(-3.4, 0.40, 2.0);
      doll.rotation.x = Math.PI;
    } else doll.visible = false;
    // sendok: di meja adegan 8 awal -> jatuh datar ke tanah (u 0,2-0,5)
    const spoon = this.dunia.spoon;
    if (sceneId === 8) {
      spoon.visible = true;
      const p = smooth(clamp01((u - 0.2) / 0.3));
      spoon.position.set(lerp(-3.4, -3.0, p), lerp(0.84, 0.03, p * p), lerp(1.2, 2.2, p));
      spoon.rotation.x = -Math.PI / 2 * p;
      spoon.rotation.z = 0.3 * p;
    } else spoon.visible = false;
    this.dunia.board.visible = scene.prop === "board";
    this.dunia.stake.visible = scene.prop === "stake";
  }
}
