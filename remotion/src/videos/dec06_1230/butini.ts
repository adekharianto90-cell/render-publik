// Dec06_1230 — Beranda rumah desa saat hujan deras siang hari: lantai
// kayu + tiang + atap beranda, dinding + JENDELA KACA (bergetar saat
// guntur, kaca tetap di kusennya), papan nama "RUMAH ARKA", halaman
// basah + genangan + bedeng bunga (ATURAN 1 Des id 16), langit mendung
// kelabu + awan gelap, KILAT (garis petir zigzag + kilatan putih), hujan
// garis jatuh, diagram cahaya-vs-suara (adegan 6), papan hitung
// detik-bagi-tiga (adegan 7-8), pohon pisang + kelapa, pagar bambu.
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (tanah basah, kayu, plester) + depth fg/mg/bg; cahaya siang mendung
// kelabu redup, kilatan putih terang sesaat saat kilat (f168-186 adegan 1,
// f2430-2458 + kedip f2472-2486 adegan 10 spektakuler), lalu kembali redup.
// Seeded PRNG mulberry32 (seed 20261206) — JANGAN pakai Math.random()
// (anti-kedip). Gerakan karakter pose-to-pose tegas dan cepat
// (poseOpts: transisi selesai di 30% pertama shot, tahan 70% sisanya),
// TANPA sway/drift sinus lambat. Mulut tertutup, tanpa lip-sync.
// update() memanggil driveCam DULU baru loop karakter faceCamera
// (perbaikan bug faceCamera — jangan dibalik).
import * as THREE from "three";
import { STORY, FPS, TOTAL, SCENE_STARTS, SCENE_FRAMES, type PropKind } from "./story";
import { RianChar, mapExpr, poseOpts } from "../nov30_rian/rianChar";
import { planShots, driveCam, type Kick } from "../nov30_rian/rianCam";
import { type Outfit } from "../rian/toon";

export const BUTINI_FPS = FPS;
export const BUTINI_TOTAL = TOTAL;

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
const rnd = mulberry32(20261206);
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

function wetGroundTexture(): THREE.CanvasTexture {
  // halaman basah: tanah cokelat gelap + rumput basah + bercak genangan
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#4a3d28";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 90; i++) {
      const x = rnd() * w, y = rnd() * h, r = 14 + rnd() * 46;
      // RUMPUT + DAUN (1 Des): rumput basah dihijaukan ke hijau terang
      // jenuh palet RibutApaSih (dulu hijau gelap kusam 40-70,70-100,25-40).
      g.fillStyle = `rgba(${50 + rnd() * 30},${130 + rnd() * 50},${35 + rnd() * 20},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 30; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 36;
      g.fillStyle = `rgba(${90 + rnd() * 30},${100 + rnd() * 30},${110 + rnd() * 30},${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.5, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 800; i++) {
      g.fillStyle = `rgba(${60 + rnd() * 40},${55 + rnd() * 35},${35 + rnd() * 20},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 4);
    }
  });
}

function woodTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#8a6a42";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 42) {
      g.fillStyle = "rgba(60,40,20,0.5)";
      g.fillRect(0, y, w, 4);
      g.fillStyle = "rgba(190,150,100,0.35)";
      g.fillRect(0, y + 4, w, 3);
    }
    for (let i = 0; i < 80; i++) {
      g.fillStyle = `rgba(50,32,16,${0.12 + rnd() * 0.2})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 8 + rnd() * 20);
    }
  });
}

function plasterTexture(): THREE.CanvasTexture {
  // dinding rumah desa: plester krem + corak BATU BATA (ATURAN 1 Des id 4)
  // — susunan bata tampak di balik plester + gradasi terang atas ke
  // gelap bawah — + noda hujan.
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#d8cbb0";
    g.fillRect(0, 0, w, h);
    // susunan bata: baris 32 px, sambungan vertikal berselang-seling
    // (PRNG terpisah supaya urutan rnd() elemen lain tidak bergeser)
    const rb = mulberry32(20261209);
    for (let y = 0; y < h; y += 32) {
      const off = (y / 32) % 2 ? 32 : 0;
      for (let x = -64; x < w; x += 64) {
        g.fillStyle = `rgba(${170 + rb() * 30},${115 + rb() * 25},${75 + rb() * 20},${0.10 + rb() * 0.08})`;
        g.fillRect(x + off + 2, y + 2, 60, 28);
      }
      g.fillStyle = "rgba(120,80,50,0.4)";
      g.fillRect(0, y, w, 3);
      for (let x = -64; x < w; x += 64) {
        g.fillRect(x + off, y, 3, 32);
      }
    }
    for (let i = 0; i < 40; i++) {
      const x = rnd() * w, y = rnd() * h, r = 16 + rnd() * 50;
      g.fillStyle = `rgba(${150 + rnd() * 30},${130 + rnd() * 25},${95 + rnd() * 20},${0.08 + rnd() * 0.1})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.7, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 24; i++) {
      // noda rembesan hujan dari atas
      const x = rnd() * w;
      g.fillStyle = `rgba(120,105,75,${0.12 + rnd() * 0.15})`;
      g.fillRect(x, 0, 6 + rnd() * 14, 60 + rnd() * 180);
    }
    // gradasi: terang di atas, lebih gelap di bawah (id 4)
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "rgba(255,244,220,0.10)");
    grad.addColorStop(1, "rgba(60,40,20,0.20)");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
}

function roofTexture(): THREE.CanvasTexture {
  // genteng merah terakota (palet RibutApaSih) — ATURAN 1 Des id 4 + id 8:
  // warna lebih jenuh (tidak pucat) + gradasi tiap baris genteng.
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#b84a28";
    g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 32) {
      for (let x = 0; x < w; x += 32) {
        g.fillStyle = `rgba(${205 + rnd() * 35},${95 + rnd() * 25},${45 + rnd() * 15},0.6)`;
        g.beginPath();
        g.arc(x + 16, y + 16, 14, 0, Math.PI * 2);
        g.fill();
        g.fillStyle = "rgba(255,220,170,0.35)";
        g.beginPath();
        g.arc(x + 12, y + 11, 5, 0, Math.PI * 2);
        g.fill();
      }
      g.fillStyle = "rgba(70,25,12,0.55)";
      g.fillRect(0, y + 28, w, 4);
    }
  });
}

// Papan nama rumah (aturan TEKS JELAS): teks putih tebal, harus TERBACA
// di shot wide adegan 1.
function signTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 384, (g, w, h) => {
    g.fillStyle = "#b03a2a";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 96px 'DejaVu Sans', sans-serif";
    g.fillText("RUMAH ARKA", w / 2, 118);
    g.font = "700 54px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("DESA SUKAMAJU", w / 2, 248);
    g.font = "700 40px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffffff";
    g.fillText("SELAMAT DATANG", w / 2, 328);
  });
}

// Papan diagram TWIST (adegan 6): harus TERBACA UTUH di shot lebar.
// "CAHAYA 300.000 KM/DETIK — SUARA 340 METER/DETIK".
function diagramTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#fdf6d8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#3d5a2e";
    g.lineWidth = 10;
    g.strokeRect(12, 12, w - 24, h - 24);
    g.fillStyle = "#1a5a8a";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 84px 'DejaVu Sans', sans-serif";
    g.fillText("CAHAYA", w / 2, 95);
    g.font = "900 76px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#b03a2a";
    g.fillText("300.000 KM/DETIK", w / 2, 195);
    g.font = "900 84px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#1a5a8a";
    g.fillText("SUARA", w / 2, 330);
    g.font = "900 76px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#2e5a2e";
    g.fillText("340 METER/DETIK", w / 2, 430);
    g.font = "700 44px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#5a6a4a";
    g.fillText("cahaya jauh lebih cepat daripada suara", w / 2, 545);
  });
}

// Papan hitung jarak petir (adegan 7-8): harus TERBACA UTUH di shot lebar.
// "HITUNG DETIK — BAGI TIGA = JARAK — 9 DETIK ÷ 3 = 3 KM".
function hitungTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 640, (g, w, h) => {
    g.fillStyle = "#fdf6d8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#3d5a2e";
    g.lineWidth = 10;
    g.strokeRect(12, 12, w - 24, h - 24);
    g.fillStyle = "#2e5a2e";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 88px 'DejaVu Sans', sans-serif";
    g.fillText("HITUNG DETIK", w / 2, 100);
    g.font = "900 72px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#1a5a8a";
    g.fillText("BAGI TIGA = JARAK", w / 2, 235);
    g.font = "700 46px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#5a6a4a";
    g.fillText("dari kilat sampai guntur terdengar", w / 2, 340);
    g.fillStyle = "#ffd21f";
    g.fillRect(140, 410, w - 280, 140);
    g.strokeStyle = "#2e5a2e";
    g.lineWidth = 6;
    g.strokeRect(140, 410, w - 280, 140);
    g.fillStyle = "#2e5a2e";
    g.font = "900 80px 'DejaVu Sans', sans-serif";
    g.fillText("9 DETIK ÷ 3 = 3 KM", w / 2, 482);
  });
}

// ---------------------------------------------------------------- karakter
// ARKA: anak 11 thn, kaos biru + celana pendek, skala 0,8.
// ATURAN 1 Des id 12: motif kancing putih di kaos biru.
// PAK HENDRA: ayah 42 thn, kemeja lengan panjang digulung (krem),
// celana panjang, kumis tipis.
// ATURAN 1 Des id 12: motif kancing cokelat di kemeja krem.
const ARKA_OUTFIT: Outfit = { jacket: "#3b6fd4", pants: "#33507a", boots: "#4a3426", hat: "hair", hair: "#1a1512", build: "kid", buttons: "#f2f2f2" };
const HENDRA_OUTFIT: Outfit = { jacket: "#c8b89a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#2a2018", moustache: "#2a2018", build: "stout", buttons: "#8a5a3a" };
const SEED: Record<string, number> = { arka: 5, hendra: 9 };
// Kick 7 frame di tiap kilat: f168 (5,6 dtk, adegan 1), f2430 (81,0 dtk,
// spektakuler adegan 10), f2472 (82,4 dtk, kedip kedua).
const KICKS: Kick[] = [[5.6, 0.6], [81.0, 0.8], [82.4, 0.4]];

// ---------------------------------------------------------------- kilat
// Jendela kilat (frame global): [mulai, akhir, puncak].
// F1: kilat adegan 1 ("Kilat membelah awan", 5.45-7.06 dtk).
// F2: KILAT BESAR spektakuler adegan 10 (81,0-82,0 dtk) + kedip kedua.
const FLASHES: [number, number, number][] = [[168, 186, 1], [2430, 2458, 1], [2472, 2486, 0.7]];
export function flashEnv(f: number): number {
  let e = 0;
  for (const [s, en, peak] of FLASHES) {
    if (f < s || f > en) continue;
    const rampIn = smooth((f - s) / 3);
    const rampOut = smooth((en - f) / 6);
    e = Math.max(e, peak * Math.min(rampIn, rampOut));
  }
  return e;
}
// Jendela getar jendela (frame global): guntur adegan 2 (f330-470) dan
// guntur spektakuler adegan 10 (f2460-2620). Amplitudo meluruh.
function shakeEnv(f: number): number {
  for (const [s, en] of [[330, 470], [2460, 2620]] as const) {
    if (f >= s && f <= en) return 1 - ((f - s) / (en - s)) * 0.7;
  }
  return 0;
}

// ---------------------------------------------------------------- props
function buildSign(): THREE.Group {
  // r1: papan lama 3,0 m di x -3,4 — "RUMAH ARKA" terpotong di tepi kiri
  // shot wide S1 (hanya "RKA" terbaca) -> papan diperkecil ke 2,0 m
  // (teks tetap proporsional 1024x384) + dipindah ke x -1,5, dan
  // dinaikkan (bawah papan y 1,47, di atas kepala Arka 1,36).
  const g = new THREE.Group();
  for (const x of [-0.9, 0.9]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.4, 10), std(0x5d4128));
    post.position.set(x, 1.2, -0.1);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(2.1, 0.88, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.85, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(2.0, 0.75),
    new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.85, 0.05);
  g.add(board);
  return g;
}

function buildBoard(tex: THREE.CanvasTexture): THREE.Group {
  // papan diagram/hitung (adegan 6-8): 3,4 x 2,0 m, menghadap kamera
  const g = new THREE.Group();
  for (const x of [-1.55, 1.55]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.2, 10), std(0x5d4128));
    post.position.set(x, 1.1, -0.1);
    g.add(post);
  }
  const frame = mesh(new THREE.BoxGeometry(3.6, 2.2, 0.1), std(0x4a2e18));
  frame.position.set(0, 1.6, 0);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(3.4, 2.0),
    new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 })
  );
  board.position.set(0, 1.6, 0.06);
  g.add(board);
  return g;
}

function buildWindow(): { group: THREE.Group; sash: THREE.Group } {
  // jendela kaca di dinding rumah (2.2, 1.6, -3.5): kusen LUAR statis +
  // daun jendela (sash: kaca + palang) yang bergetar di dalam kusen —
  // kaca tetap pada kusennya, tidak pernah melayang.
  const group = new THREE.Group();
  const frameOuter = mesh(new THREE.BoxGeometry(1.7, 1.7, 0.1), std(0x6a4a2a, 0.9));
  frameOuter.position.set(0, 0, 0);
  group.add(frameOuter);
  const sash = new THREE.Group();
  const glass = mesh(
    new THREE.PlaneGeometry(1.5, 1.5),
    new THREE.MeshStandardMaterial({ color: 0x9fb8c8, roughness: 0.12, metalness: 0.1 })
  );
  glass.position.set(0, 0, 0.06);
  sash.add(glass);
  // palang vertikal + horizontal (4 kaca)
  const barV = mesh(new THREE.BoxGeometry(0.08, 1.5, 0.05), std(0x8a6a42, 0.9));
  barV.position.set(0, 0, 0.09);
  sash.add(barV);
  const barH = mesh(new THREE.BoxGeometry(1.5, 0.08, 0.05), std(0x8a6a42, 0.9));
  barH.position.set(0, 0, 0.09);
  sash.add(barH);
  // kilau hujan di kaca: tetesan menempel
  const dr = mulberry32(77);
  for (let i = 0; i < 12; i++) {
    const d = mesh(new THREE.SphereGeometry(0.03 + dr() * 0.02, 8, 6), new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08 }));
    d.position.set(-0.65 + dr() * 1.3, -0.65 + dr() * 1.3, 0.1);
    sash.add(d);
  }
  group.add(sash);
  // ambang bawah jendela
  const sill = mesh(new THREE.BoxGeometry(1.9, 0.1, 0.22), std(0x8a6a42, 0.9));
  sill.position.set(0, -0.9, 0.05);
  group.add(sill);
  return { group, sash };
}

function buildBolt(): THREE.Group {
  // garis petir zigzag: 5 segmen silinder kuning terang + selubung kilau.
  // Titik-titik (x, y) di bidang z = -12.
  // r2: petir lama y 2,8-8,5 terpotong atap (ujung bawah tersembunyi di
  // balik atap dari kamera halaman) -> petir dinaikkan ke y 6,0-10,5,
  // SELURUHNYA di atas garis atap (bubungan y 4,15) sehingga garis
  // petir utuh di semua shot langit.
  const pts: [number, number][] = [[0.8, 10.5], [0.2, 9.2], [1.1, 7.8], [0.4, 6.8], [0.9, 6.0]];
  const g = new THREE.Group();
  // r1: petir putih di atas langit kilat yang putih — tidak terbaca sama
  // sekali -> inti KUNING terang + selubung putih (kontras di langit putih).
  const coreMat = new THREE.MeshBasicMaterial({ color: 0xffdf3d, fog: false });
  const glowMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5, fog: false });
  for (let i = 0; i < pts.length - 1; i++) {
    const [x1, y1] = pts[i];
    const [x2, y2] = pts[i + 1];
    const dx = x2 - x1, dy = y2 - y1;
    const len = Math.hypot(dx, dy);
    const midX = (x1 + x2) / 2, midY = (y1 + y2) / 2;
    const ang = Math.atan2(dy, dx) - Math.PI / 2;
    const core = mesh(new THREE.CylinderGeometry(0.09, 0.09, len, 8), coreMat);
    core.position.set(midX, midY, 0);
    core.rotation.z = ang;
    g.add(core);
    const glow = mesh(new THREE.CylinderGeometry(0.24, 0.24, len, 8), glowMat);
    glow.position.set(midX, midY, -0.05);
    glow.rotation.z = ang;
    g.add(glow);
  }
  g.position.set(0, 0, -12);
  return g;
}

function buildCoconutTree(seed: number): THREE.Group {
  const g = new THREE.Group();
  // ATURAN 1 Des id 5: pelepah ikut bergoyang kena angin — referensi
  // disimpan di userData supaya update() bisa menganimasikannya.
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.14, 0.22, 4.2, 10), std(0x6a4a2e, 1));
  trunk.position.y = 2.1;
  trunk.rotation.z = 0.06;
  g.add(trunk);
  // RUMPUT + DAUN (1 Des): pelepah kelapa dirimbunkan 7 -> 12 (2 lapis:
  // 8 pelepah luar menjuntai + 4 pelepah dalam tegak), dihijaukan ke
  // hijau terang jenuh palet RibutApaSih (dulu 0x3a7a35/0x2f6b2f gelap),
  // pelepah dipanjangkan (1,15 -> 1,35) supaya kanopi lebih rimbun dan
  // bentuknya lebih mirip pelepah kelapa asli (panjang menjuntai).
  const leafGreens = [0x4fae3a, 0x3f9a2e];
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + seed;
    const frond = outlined(new THREE.SphereGeometry(1, 12, 8), std(leafGreens[i % 2], 0.9), 1.03);
    frond.scale.set(0.32, 0.06, 1.35);
    frond.position.set(Math.cos(a) * 0.95, 4.25 - (i % 2) * 0.12, Math.sin(a) * 0.95);
    frond.rotation.y = -a;
    frond.rotation.x = 0.42;
    g.add(frond);
    // ATURAN 1 Des id 9: tulang tengah pelepah (bentuk daun asli).
    const rib = mesh(new THREE.BoxGeometry(0.05, 0.02, 2.5), std(0x2f5a24, 0.9));
    rib.position.set(Math.cos(a) * 0.95, 4.27 - (i % 2) * 0.12, Math.sin(a) * 0.95);
    rib.rotation.y = -a;
    rib.rotation.x = 0.42;
    g.add(rib);
    fronds.push({ mesh: frond, baseRx: 0.42, phase: seed + i * 1.7 });
    fronds.push({ mesh: rib, baseRx: 0.42, phase: seed + i * 1.7 });
  }
  for (let i = 0; i < 4; i++) {
    const a = (i / 4) * Math.PI * 2 + seed + 0.4;
    const frond = outlined(new THREE.SphereGeometry(1, 12, 8), std(leafGreens[(i + 1) % 2], 0.9), 1.03);
    frond.scale.set(0.3, 0.06, 1.2);
    frond.position.set(Math.cos(a) * 0.6, 4.55, Math.sin(a) * 0.6);
    frond.rotation.y = -a;
    frond.rotation.x = 0.15;
    g.add(frond);
    const rib = mesh(new THREE.BoxGeometry(0.05, 0.02, 2.2), std(0x2f5a24, 0.9));
    rib.position.set(Math.cos(a) * 0.6, 4.57, Math.sin(a) * 0.6);
    rib.rotation.y = -a;
    rib.rotation.x = 0.15;
    g.add(rib);
    fronds.push({ mesh: frond, baseRx: 0.15, phase: seed + i * 2.3 });
    fronds.push({ mesh: rib, baseRx: 0.15, phase: seed + i * 2.3 });
  }
  // ATURAN 1 Des id 14: kelapa LONJONG seperti buah asli (bukan bola
  // sempurna) — skala Y 1,3 + sedikit miring per butir.
  for (let i = 0; i < 3; i++) {
    const nut = mesh(new THREE.SphereGeometry(0.14, 10, 8), std(0x7a5a30, 0.9));
    nut.scale.set(1, 1.3, 1);
    nut.rotation.z = (i - 1) * 0.12;
    nut.position.set(0.2 - i * 0.2, 4.0, 0.15);
    g.add(nut);
  }
  return g;
}

function buildBanana(): THREE.Group {
  const g = new THREE.Group();
  const fronds: { mesh: THREE.Object3D; baseRx: number; phase: number }[] = [];
  g.userData.fronds = fronds;
  const trunk = mesh(new THREE.CylinderGeometry(0.16, 0.2, 2.2, 10), std(0x7a9a4a, 0.9));
  trunk.position.y = 1.1;
  g.add(trunk);
  // RUMPUT + DAUN (1 Des): daun pisang dirimbunkan 5 -> 9 (2 lapis:
  // 6 daun luar + 3 daun dalam tegak), dihijaukan ke hijau terang jenuh
  // palet RibutApaSih (dulu 0x4a8a3c), daun dipanjangkan/melebar
  // (0,35x1,3 -> 0,42x1,55) supaya bentuknya lebih mirip daun pisang
  // asli (lebar, panjang, menjuntai).
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const leaf = outlined(new THREE.SphereGeometry(1, 14, 10), std(i % 2 ? 0x4aa832 : 0x58b53e, 0.85), 1.03);
    leaf.scale.set(0.42, 0.05, 1.55);
    leaf.position.set(Math.cos(a) * 1.0, 2.4, Math.sin(a) * 1.0);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.5;
    g.add(leaf);
    // ATURAN 1 Des id 9: tulang tengah daun pisang (bentuk daun asli).
    const rib = mesh(new THREE.BoxGeometry(0.06, 0.02, 2.9), std(0x2f5a24, 0.9));
    rib.position.set(Math.cos(a) * 1.0, 2.42, Math.sin(a) * 1.0);
    rib.rotation.y = -a;
    rib.rotation.x = 0.5;
    g.add(rib);
    fronds.push({ mesh: leaf, baseRx: 0.5, phase: i * 2.1 });
    fronds.push({ mesh: rib, baseRx: 0.5, phase: i * 2.1 });
  }
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2 + 0.5;
    const leaf = outlined(new THREE.SphereGeometry(1, 14, 10), std(0x58b53e, 0.85), 1.03);
    leaf.scale.set(0.38, 0.05, 1.35);
    leaf.position.set(Math.cos(a) * 0.6, 2.75, Math.sin(a) * 0.6);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.2;
    g.add(leaf);
    const rib = mesh(new THREE.BoxGeometry(0.05, 0.02, 2.5), std(0x2f5a24, 0.9));
    rib.position.set(Math.cos(a) * 0.6, 2.77, Math.sin(a) * 0.6);
    rib.rotation.y = -a;
    rib.rotation.x = 0.2;
    g.add(rib);
    fronds.push({ mesh: leaf, baseRx: 0.2, phase: i * 2.7 });
    fronds.push({ mesh: rib, baseRx: 0.2, phase: i * 2.7 });
  }
  // ATURAN 1 Des id 14: tandan pisang — buah melengkung ke atas dari
  // tangkai, kuning kehijauan, seperti pisang asli (bukan bola/kotak).
  const stalk = mesh(new THREE.CylinderGeometry(0.03, 0.045, 0.32, 6), std(0x6a8a3a, 0.9));
  stalk.position.set(0, 2.08, 0);
  g.add(stalk);
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2 + 0.3;
    const fruit = mesh(new THREE.TorusGeometry(0.17, 0.05, 8, 12, 2.1), std(i % 2 ? 0xe8d840 : 0xd8c832, 0.9));
    fruit.position.set(Math.cos(a) * 0.2, 2.0, Math.sin(a) * 0.2);
    fruit.rotation.y = -a;
    fruit.rotation.z = -Math.PI / 2 - 0.35;
    g.add(fruit);
  }
  return g;
}

function buildFence(x: number, z0: number, z1: number, rotY: number): THREE.Group {
  // pagar bambu di sisi halaman: tiang + 2 bilah horizontal
  const g = new THREE.Group();
  const len = Math.abs(z1 - z0);
  const n = Math.max(2, Math.round(len / 1.2));
  for (let i = 0; i <= n; i++) {
    const post = mesh(new THREE.CylinderGeometry(0.05, 0.06, 1.1, 8), std(0x9a7a42, 0.95));
    post.position.set(0, 0.55, -len / 2 + (i * len) / n);
    g.add(post);
    // ATURAN 1 Des id 7: ruas bambu FISIK — cincin di tiap tiang.
    for (const ry of [0.3, 0.8]) {
      const ring = mesh(new THREE.TorusGeometry(0.058, 0.012, 6, 12), std(0x6a4a1e, 0.9));
      ring.rotation.x = Math.PI / 2;
      ring.position.set(0, ry, -len / 2 + (i * len) / n);
      g.add(ring);
    }
  }
  for (const y of [0.45, 0.9]) {
    const rail = mesh(new THREE.CylinderGeometry(0.035, 0.035, len, 8), std(0xb08a4a, 0.95));
    rail.rotation.x = Math.PI / 2;
    rail.position.set(0, y, 0);
    g.add(rail);
  }
  g.position.set(x, 0, (z0 + z1) / 2);
  g.rotation.y = rotY;
  return g;
}

// ATURAN 1 Des id 16: bedeng bunga di halaman rumah — gundukan tanah +
// bunga warna-warni palet RibutApaSih (merah muda, kuning, putih,
// oranye, merah, ungu), kelopak + pusat bunga; tiap bunga ikut
// bergoyang kena angin (id 5) lewat refs yang dikembalikan.
const FLOWER_COLS = [0xe85a7a, 0xffd21f, 0xffffff, 0xe87a3a, 0xd23a2a, 0x9a5ac8];
function buildFlowerBed(cx: number, cz: number, seed: number): { group: THREE.Group; refs: FlowerRef[] } {
  const g = new THREE.Group();
  const refs: FlowerRef[] = [];
  const r = mulberry32(seed);
  // gundukan tanah bedeng
  const soil = mesh(new THREE.BoxGeometry(1.7, 0.12, 0.8), std(0x4a3220, 1));
  soil.position.set(0, 0.06, 0);
  g.add(soil);
  for (let i = 0; i < 7; i++) {
    const fx = (r() - 0.5) * 1.4;
    const fz = (r() - 0.5) * 0.55;
    const h = 0.3 + r() * 0.14;
    const col = FLOWER_COLS[i % FLOWER_COLS.length];
    const f = new THREE.Group();
    f.position.set(fx, 0.1, fz);
    const stem = mesh(new THREE.CylinderGeometry(0.018, 0.024, h, 6), std(0x3f8a2e, 0.9));
    stem.position.y = h / 2;
    f.add(stem);
    // daun kecil di tengah tangkai
    const leaf = mesh(new THREE.SphereGeometry(0.07, 8, 6), std(0x4a9a34, 0.9));
    leaf.scale.set(1.6, 0.25, 0.8);
    leaf.position.set(0.07, h * 0.55, 0);
    leaf.rotation.z = -0.4;
    f.add(leaf);
    // mahkota: 5 kelopak + pusat kuning/oranye
    const bloom = new THREE.Group();
    bloom.position.y = h + 0.02;
    for (let k = 0; k < 5; k++) {
      const pa = (k / 5) * Math.PI * 2;
      const petal = mesh(new THREE.SphereGeometry(0.05, 8, 6), std(col, 0.8));
      petal.scale.set(1, 0.55, 1);
      petal.position.set(Math.cos(pa) * 0.06, 0, Math.sin(pa) * 0.06);
      bloom.add(petal);
    }
    const center = mesh(new THREE.SphereGeometry(0.045, 8, 6), std(col === 0xffd21f ? 0xe87a3a : 0xffd21f, 0.8));
    center.position.y = 0.015;
    bloom.add(center);
    f.add(bloom);
    g.add(f);
    refs.push({ group: f, baseRz: 0, phase: cx + cz + i * 1.3 });
  }
  g.position.set(cx, 0, cz);
  return { group: g, refs };
}

// ---------------------------------------------------------------- hujan
// Hujan DERAS: ~220 garis jatuh (silinder tipis miring), posisi seeded,
// y jatuh deterministik dari frame (bukan kabut statis — garisnya
// berpindah tiap frame).
type RainSystem = { mesh: THREE.InstancedMesh; seeds: { x: number; y0: number; z: number }[] };
function buildRain(n: number, seed: number): RainSystem {
  const geo = new THREE.CylinderGeometry(0.012, 0.012, 0.55, 5);
  const mat = new THREE.MeshBasicMaterial({ color: 0xcfdce8, transparent: true, opacity: 0.55 });
  const m = new THREE.InstancedMesh(geo, mat, n);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const r = mulberry32(seed);
  const seeds: { x: number; y0: number; z: number }[] = [];
  for (let i = 0; i < n; i++) {
    seeds.push({ x: -8 + r() * 16, y0: r() * 8, z: -6 + r() * 13 });
  }
  return { mesh: m, seeds };
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
};
const LIGHTS: Record<string, LightParams> = {
  // siang mendung kelabu redup
  mendung: { bg: 0x878e96, hemi: 0xcfd4d8, hemiGround: 0x4a4a38, hemiInt: 1.0, sun: 0xd8dee2, sunInt: 0.7, amb: 0x8a929a, ambInt: 0.55 },
  // kilatan putih terang sesaat (r1: bg terlalu putih — petir tak terbaca;
  // dibuat biru-keabu-abuan supaya petir kuning kontras)
  kilat: { bg: 0xdde6f2, hemi: 0xffffff, hemiGround: 0x6a6a58, hemiInt: 1.6, sun: 0xffffff, sunInt: 2.2, amb: 0xdfe8f0, ambInt: 0.9 },
};

// ATURAN 1 Des id 5 + id 7 + id 10: referensi elemen yang bergerak
// (rumput/daun/awan bergoyang, riak genangan).
type SwayRef = { mesh: THREE.Object3D; baseRx: number; phase: number };
type TuftRef = { mesh: THREE.Mesh; baseRz: number; phase: number };
type CloudRef = { mesh: THREE.Mesh; baseX: number; phase: number };
type RippleRef = { mesh: THREE.Mesh; phase: number; baseSx: number; baseSz: number };
type FlowerRef = { group: THREE.Group; baseRz: number; phase: number };

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sign: THREE.Group;
  diagram: THREE.Group;
  hitung: THREE.Group;
  bolt: THREE.Group;
  sash: THREE.Group;
  rain: RainSystem;
  clouds: THREE.Group;
  tufts: TuftRef[];
  fronds: SwayRef[];
  cloudRefs: CloudRef[];
  ripples: RippleRef[];
  flowers: FlowerRef[];
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xcfd4d8, 0x4a4a38, 1.0);
  const sun = new THREE.DirectionalLight(0xd8dee2, 0.7);
  sun.position.set(6, 9, 4);
  const amb = new THREE.AmbientLight(0x8a929a, 0.55);
  root.add(hemi, sun, amb);

  // ---- awan gelap mendung (bg): gumpalan abu-abu gelap pipih ----
  // ATURAN 1 Des id 5: awan ikut hanyut pelan.
  const clouds = new THREE.Group();
  const cloudRefs: CloudRef[] = [];
  for (const [x, y, z, s, c] of [
    [-6, 8.0, -12, 2.2, 0x4a5058], [-1, 9.0, -13, 2.8, 0x3d434b], [4, 7.5, -12.5, 2.0, 0x4a5058],
    [8, 8.5, -12, 2.4, 0x3d434b], [-10, 7.0, -11, 1.8, 0x565c64], [10, 7.0, -11, 1.6, 0x565c64],
  ] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: 0.95, fog: false }));
    cloud.scale.set(s, s * 0.32, s * 0.55);
    cloud.position.set(x, y, z);
    clouds.add(cloud);
    cloudRefs.push({ mesh: cloud, baseX: x, phase: x * 0.7 });
  }
  // awan kelabu lebih terang di bawahnya (lapis kedua)
  for (const [x, y, z, s] of [[-3, 6.8, -11, 1.6], [3, 6.5, -11.5, 1.8], [7, 7.2, -11, 1.4]] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: 0x6a7078, transparent: true, opacity: 0.9, fog: false }));
    cloud.scale.set(s, s * 0.3, s * 0.5);
    cloud.position.set(x, y, z);
    clouds.add(cloud);
    cloudRefs.push({ mesh: cloud, baseX: x, phase: x * 0.9 + 2 });
  }
  root.add(clouds);
  // bukit hijau gelap di kejauhan (bg, di bawah awan)
  for (const [x, z, s, c] of [[-8, -13, 4.5, 0x4a6a42], [2, -14, 5.5, 0x3d5a38], [10, -13, 4.0, 0x4a6a42]] as const) {
    const hill = mesh(new THREE.SphereGeometry(1, 20, 12), std(c, 1));
    hill.scale.set(s, s * 0.35, s * 0.5);
    hill.position.set(x, 0, z);
    root.add(hill);
  }

  // ---- halaman basah (fg) ----
  const tex = wetGroundTexture();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  // jalan setapak tanah basah di depan beranda (fg)
  const path = mesh(new THREE.PlaneGeometry(2.2, 9), new THREE.MeshStandardMaterial({ color: 0x5a4630, roughness: 0.85 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(0.5, 0.015, 4.5);
  root.add(path);
  // genangan air — ATURAN 1 Des id 10: air BENING (transparan) supaya
  // kerikil + daun di dalam genangan terlihat; id 7: riak hujan
  // berlingkar yang membesar + memudar, digerakkan tiap frame.
  // r1: genangan (0.5, 3.5) terlalu besar/dominan di foreground bawah
  // shot wide -> semua genangan diperkecil
  const ripples: RippleRef[] = [];
  const rPeb = mulberry32(20261210);
  for (const [x, z, rx, rz] of [[0.5, 3.5, 1.3, 0.85], [-2.8, 5.0, 1.0, 0.7], [3.0, 4.2, 1.0, 0.7], [-0.8, 6.5, 1.1, 0.75]] as const) {
    // kerikil + daun kering di dasar genangan (objek di dalam air)
    for (let i = 0; i < 5; i++) {
      const px = x + (rPeb() - 0.5) * rx * 1.4;
      const pz = z + (rPeb() - 0.5) * rz * 1.4;
      const peb = mesh(new THREE.SphereGeometry(0.07 + rPeb() * 0.05, 8, 6), std(i % 2 ? 0x6a6a5a : 0x8a7a5a, 1));
      peb.scale.y = 0.5;
      peb.position.set(px, 0.015, pz);
      root.add(peb);
    }
    const leafIn = mesh(new THREE.SphereGeometry(0.09, 8, 6), std(0x7a8a3a, 0.9));
    leafIn.scale.set(1.6, 0.25, 1.0);
    leafIn.position.set(x + (rPeb() - 0.5) * rx, 0.015, z + (rPeb() - 0.5) * rz);
    leafIn.rotation.y = rPeb() * 3;
    root.add(leafIn);
    const puddle = mesh(new THREE.CircleGeometry(1, 24), new THREE.MeshStandardMaterial({ color: 0x9fb8c8, transparent: true, opacity: 0.5, roughness: 0.05, metalness: 0.1, depthWrite: false }));
    puddle.rotation.x = -Math.PI / 2;
    puddle.position.set(x, 0.03, z);
    puddle.scale.set(rx, rz, 1);
    root.add(puddle);
    // 2 cincin riak per genangan
    for (let k = 0; k < 2; k++) {
      const ring = mesh(new THREE.RingGeometry(0.85, 1.0, 24), new THREE.MeshBasicMaterial({ color: 0xdff4ff, transparent: true, opacity: 0.4, depthWrite: false, side: THREE.DoubleSide }));
      ring.rotation.x = -Math.PI / 2;
      ring.position.set(x, 0.035, z);
      ring.scale.set(rx, rz, 1);
      root.add(ring);
      ripples.push({ mesh: ring, phase: k * 0.5 + x * 0.3, baseSx: rx, baseSz: rz });
    }
  }

  // ---- RUMAH + BERANDA (mg) ----
  // dinding rumah
  const wall = mesh(new THREE.BoxGeometry(8.4, 3.4, 0.3), new THREE.MeshStandardMaterial({ map: plasterTexture(), roughness: 0.95 }));
  wall.position.set(0, 1.7, -3.65);
  root.add(wall);
  // pintu kayu (kiri)
  const door = mesh(new THREE.BoxGeometry(1.1, 2.3, 0.1), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 }));
  door.position.set(-2.5, 1.15, -3.48);
  root.add(door);
  const knob = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0x3a3a3a, 0.5));
  knob.position.set(-2.05, 1.1, -3.4);
  root.add(knob);
  // lantai beranda kayu
  const floor = mesh(new THREE.BoxGeometry(8.0, 0.18, 4.2), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.9 }));
  floor.position.set(0, 0.09, -1.4);
  root.add(floor);
  // tiang beranda
  for (const [x, z] of [[-3.6, -3.2], [3.6, -3.2], [-3.6, 0.4], [3.6, 0.4]] as const) {
    const post = mesh(new THREE.CylinderGeometry(0.11, 0.13, 3.2, 10), std(0x5d4128));
    post.position.set(x, 1.6, z);
    root.add(post);
  }
  // atap beranda genteng (2 sisi miring + bubungan)
  const roofMat = new THREE.MeshStandardMaterial({ map: roofTexture(), roughness: 0.95 });
  for (const s of [-1, 1]) {
    const slab = mesh(new THREE.BoxGeometry(9.0, 0.12, 2.6), roofMat);
    slab.position.set(0, 3.75, -1.4 + s * 1.05);
    slab.rotation.x = s * 0.42;
    root.add(slab);
  }
  const ridge = mesh(new THREE.BoxGeometry(9.0, 0.14, 0.24), std(0x8a3a20));
  ridge.position.set(0, 4.15, -1.4);
  root.add(ridge);
  // jendela kaca (kanan) — kusen statis, sash bergetar
  const win = buildWindow();
  win.group.position.set(2.2, 1.6, -3.48);
  root.add(win.group);
  // kursi bambu di beranda (kiri)
  const chair = new THREE.Group();
  const seat = mesh(new THREE.BoxGeometry(0.7, 0.07, 0.6), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  seat.position.y = 0.45;
  chair.add(seat);
  const back = mesh(new THREE.BoxGeometry(0.7, 0.7, 0.06), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  back.position.set(0, 0.85, -0.28);
  chair.add(back);
  for (const [x, z] of [[-0.3, -0.25], [0.3, -0.25], [-0.3, 0.25], [0.3, 0.25]] as const) {
    const leg = mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.45, 8), std(0x5d4128));
    leg.position.set(x, 0.22, z);
    chair.add(leg);
  }
  chair.position.set(-3.0, 0.18, -2.6);
  chair.rotation.y = 0.4;
  root.add(chair);
  // ember penampung air hujan di tepi beranda — ATURAN 1 Des id 9:
  // pegangan ember (bentuk asli) + id 10: air lebih bening.
  const bucket = outlined(new THREE.CylinderGeometry(0.3, 0.24, 0.42, 18), std(0x3f7a9a, 0.7), 1.04);
  bucket.position.set(3.2, 0.39, 0.2);
  root.add(bucket);
  const handle = mesh(new THREE.TorusGeometry(0.3, 0.02, 6, 16, Math.PI), std(0x2a2a2a, 0.6));
  handle.position.set(3.2, 0.6, 0.2);
  root.add(handle);
  const water = mesh(new THREE.CircleGeometry(0.27, 18), new THREE.MeshStandardMaterial({ color: 0x8fc8e8, transparent: true, opacity: 0.75, roughness: 0.15 }));
  water.rotation.x = -Math.PI / 2;
  water.position.set(3.2, 0.57, 0.2);
  root.add(water);

  // ---- papan nama + papan diagram/hitung ----
  const sign = buildSign();
  sign.position.set(-1.5, 0, 1.2);
  sign.rotation.y = 0.15;
  root.add(sign);
  const diagram = buildBoard(diagramTexture());
  diagram.position.set(0, 0.18, -2.9);
  root.add(diagram);
  const hitung = buildBoard(hitungTexture());
  hitung.position.set(0, 0.18, -2.9);
  root.add(hitung);

  // ---- kilat (garis petir) ----
  const bolt = buildBolt();
  root.add(bolt);

  // ---- pohon kelapa + pisang (bg) — pelepah/daun ikut bergoyang (id 5)
  const fronds: SwayRef[] = [];
  const collectFronds = (t: THREE.Group) => {
    for (const r of ((t.userData.fronds ?? []) as SwayRef[])) fronds.push(r);
  };
  const coco1 = buildCoconutTree(1);
  coco1.position.set(-6.5, 0, -4.0);
  root.add(coco1);
  collectFronds(coco1);
  const coco2 = buildCoconutTree(3);
  coco2.position.set(6.8, 0, -3.0);
  root.add(coco2);
  collectFronds(coco2);
  const banana = buildBanana();
  banana.position.set(-5.6, 0, 1.0);
  root.add(banana);
  collectFronds(banana);
  const banana2 = buildBanana();
  banana2.position.set(5.8, 0, 1.5);
  banana2.scale.setScalar(0.85);
  root.add(banana2);
  collectFronds(banana2);
  // semak + rumput liar basah (fg/mg)
  // RUMPUT + DAUN (1 Des): semak dihijaukan ke hijau terang jenuh palet
  // RibutApaSih (dulu 0x2f6b2f/0x2a5a28/0x3a7a35/0x35702e gelap),
  // diperbesar x1,2 + ditambah bonggol kedua di atas tiap semak supaya
  // lebih rimbun. Posisi sama — tidak ada semak baru.
  for (const [x, z, s, c] of [[-4.8, -2.0, 0.72, 0x4fae3a], [4.9, -2.2, 0.78, 0x3f9a2e], [-5.4, 3.0, 0.6, 0x58b53e], [5.2, 3.2, 0.66, 0x4aa832]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(c, 0.9), 1.04);
    bush.position.set(x, s * 0.55, z);
    root.add(bush);
    const top = outlined(new THREE.SphereGeometry(s * 0.6, 14, 10), std(c, 0.9), 1.04);
    top.position.set(x + s * 0.25, s * 0.95, z);
    root.add(top);
  }
  // RUMPUT + DAUN (1 Des): helai rumput diperbanyak 14 -> 42 (x3),
  // dihijaukan ke hijau terang jenuh (dulu 0x3a6a2c/0x4a7a34 gelap),
  // tinggi bervariasi 0,25-0,45. Area sama (halaman depan z 2,0-5,2),
  // dihindari dari jalan setapak (x -0,6..1,6) supaya tidak tumbuh
  // menembus jalan.
  // ATURAN 1 Des id 5: helai rumput ikut bergoyang kena angin + hujan.
  const tufts: TuftRef[] = [];
  for (let i = 0; i < 42; i++) {
    let gx = -6 + rnd() * 12;
    if (gx > -0.6 && gx < 1.6) gx = gx < 0.5 ? -0.6 - rnd() * 0.5 : 1.6 + rnd() * 0.5;
    const gz = 2.0 + rnd() * 3.2;
    const hgt = 0.25 + rnd() * 0.2;
    const tuft = mesh(new THREE.ConeGeometry(0.07, hgt, 6), std(i % 2 ? 0x4fae3a : 0x58b53e, 0.9));
    tuft.position.set(gx, hgt / 2, gz);
    root.add(tuft);
    tufts.push({ mesh: tuft, baseRz: 0, phase: gx * 1.3 + gz });
  }
  // ATURAN 1 Des id 16: bedeng bunga di halaman depan (kiri + kanan
  // jalan setapak) — di luar genangan + jalan, terlihat di shot wide
  // adegan 1 dan shot halaman adegan 2.
  const flowers: FlowerRef[] = [];
  for (const [bx, bz, bs] of [[-2.6, 3.2, 20261216], [2.8, 3.0, 20261217]] as const) {
    const bed = buildFlowerBed(bx, bz, bs);
    root.add(bed.group);
    for (const r of bed.refs) flowers.push(r);
  }
  // pagar bambu di kedua sisi halaman
  root.add(buildFence(-7.0, -4, 6, 0));
  root.add(buildFence(7.0, -4, 6, 0));

  // ---- hujan ----
  const rain = buildRain(220, 20261206);
  root.add(rain.mesh);

  return { root, hemi, sun, amb, sign, diagram, hitung, bolt, sash: win.sash, rain, clouds, tufts, fronds, cloudRefs, ripples, flowers };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x878e96);
  private arka: RianChar;
  private hendra: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private dummy = new THREE.Object3D();
  private cA = new THREE.Color();
  private cB = new THREE.Color();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.arka = new RianChar(ARKA_OUTFIT, 5);
    this.hendra = new RianChar(HENDRA_OUTFIT, 9);
    root.add(this.arka.group, this.hendra.group);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "arka": return this.arka;
      case "hendra": return this.hendra;
      default: return null;
    }
  }

  private setLight(kind: string, flash: number) {
    // kilat = lerp mendung -> kilat sebesar flash (0..1)
    const W = this.dunia;
    const A = LIGHTS.mendung;
    const B = LIGHTS.kilat;
    const e = clamp01(flash);
    this.background.set(A.bg).lerp(this.cA.set(B.bg), e);
    W.hemi.color.set(A.hemi).lerp(this.cA.set(B.hemi), e);
    W.hemi.groundColor.set(A.hemiGround).lerp(this.cA.set(B.hemiGround), e);
    W.hemi.intensity = lerp(A.hemiInt, B.hemiInt, e);
    W.sun.color.set(A.sun).lerp(this.cA.set(B.sun), e);
    W.sun.intensity = lerp(A.sunInt, B.sunInt, e);
    W.amb.color.set(A.amb).lerp(this.cA.set(B.amb), e);
    W.amb.intensity = lerp(A.ambInt, B.ambInt, e);
    void kind;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    // Kilat: kilatan putih terang sesaat (f168-186, f2430-2458, f2472-2486),
    // lalu kembali mendung redup.
    const flash = flashEnv(f);
    this.setLight(scene.light, flash);
    const W = this.dunia;
    // garis petir: hanya menyala saat kilat (opacity ikut envelope)
    W.bolt.visible = flash > 0.02;
    if (W.bolt.visible) {
      W.bolt.traverse((o) => {
        const m = o as THREE.Mesh;
        if (m.isMesh) {
          const mat = m.material as THREE.MeshBasicMaterial;
          if (mat.transparent) mat.opacity = 0.5 * flash;
        }
      });
    }

    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter: faceCamera memakai cam.position.
    driveCam(cam, plan, t, f, KICKS);

    for (const c of [this.arka, this.hendra]) c.group.visible = false;
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      if (!c) continue;
      c.group.visible = true;
      c.group.scale.setScalar(spec.scale ?? 1);
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      const pose = poseOpts(spec.action, shotIdx, lu, u, f, SEED[spec.key] ?? 1, mapExpr(spec.expr ?? "calm"));
      c.draw(pose.opts);
      c.group.position.x += pose.shiftX;
      c.group.position.y += pose.bobY;
      c.faceCamera(cam.position);
    }

    // ---- HUJAN: garis jatuh, y deterministik dari frame ----
    // ATURAN 1 Des id 7: efek angin — kemiringan hujan ikut hembusan.
    const rain = W.rain;
    const rainSlant = 0.12 + 0.06 * Math.sin(f * 0.01);
    for (let i = 0; i < rain.seeds.length; i++) {
      const s = rain.seeds[i];
      const y = ((s.y0 - f * 0.22) % 8 + 8) % 8;
      this.dummy.position.set(s.x, y, s.z);
      this.dummy.rotation.set(0, 0, rainSlant);
      this.dummy.scale.setScalar(1);
      this.dummy.updateMatrix();
      rain.mesh.setMatrixAt(i, this.dummy.matrix);
    }
    rain.mesh.instanceMatrix.needsUpdate = true;

    // ---- ANGIN (ATURAN 1 Des id 5 + id 7): rumput, daun dan awan
    // bergerak — hembusan beramplop, goyang kecil dan tegas.
    // Riak genangan membesar + memudar berulang (id 7 + id 10).
    const gust = 0.6 + 0.4 * Math.sin(f * 0.006);
    for (const t of W.tufts) t.mesh.rotation.z = t.baseRz + 0.09 * gust * Math.sin(f * 0.11 + t.phase);
    for (const fl of W.flowers) fl.group.rotation.z = fl.baseRz + 0.05 * gust * Math.sin(f * 0.11 + fl.phase);
    for (const fr of W.fronds) fr.mesh.rotation.x = fr.baseRx + 0.05 * gust * Math.sin(f * 0.09 + fr.phase);
    for (const c of W.cloudRefs) c.mesh.position.x = c.baseX + 0.9 * Math.sin(f * 0.002 + c.phase);
    for (const r of W.ripples) {
      const k = (((f * 0.02 + r.phase) % 1) + 1) % 1;
      const s = 0.3 + 0.7 * k;
      r.mesh.scale.set(r.baseSx * s, r.baseSz * s, 1);
      (r.mesh.material as THREE.MeshBasicMaterial).opacity = 0.45 * (1 - k);
    }

    // ---- JENDELA BERGETAR: hanya sash (kaca + palang) yang bergerak,
    // kusen luar statis — kaca tetap pada kusennya, tidak melayang.
    const sh = shakeEnv(f);
    if (sh > 0) {
      W.sash.rotation.z = Math.sin(f * 1.5) * 0.012 * sh;
      W.sash.position.x = Math.sin(f * 2.3) * 0.02 * sh;
      W.sash.position.y = Math.cos(f * 1.9) * 0.01 * sh;
    } else {
      W.sash.rotation.z = 0;
      W.sash.position.set(0, 0, 0);
    }

    // ---- props per adegan ----
    this.dunia.sign.visible = scene.prop === "papan";
    this.dunia.diagram.visible = scene.prop === "diagram";
    this.dunia.hitung.visible = scene.prop === "hitung";

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
    void this.cB;
  }
}
