// Dec04_0700 — Kebun talas di tepi sawah, pagi setelah hujan: bedengan
// talas + DAUN TALAS HERO (pusat cerita) di (0.3, 1.0, -1.8), daun lain
// basah menempel di tanah, saung, papan nama "KEBUN TALAS PAK JONO",
// sawah + pohon kelapa + pisang, kolam teratai + mobil + dinding
// (adegan 7-8, cat anti air), hujan (adegan 5), tonjolan mikro +
// kasur udara (adegan 6, zoom daun), ~120 bola air menggelinding
// serempak (adegan 9, spektakuler).
// Gaya hibrida 2 Des: karakter flat RianChar; lingkungan bertekstur
// (tanah basah, jerami, bambu) + depth fg/mg/bg; cahaya pagi terang
// hangat berubah per babak: embun dingin (1-2) -> cerah (3-5) ->
// emas (6-8) -> terik berkilau (9) -> hangat (10).
// Seeded PRNG mulberry32 (seed 20261204) — JANGAN pakai Math.random()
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
const rnd = mulberry32(20261204);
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

function soilTexture(): THREE.CanvasTexture {
  // tanah kebun basah setelah hujan: cokelat gelap + bercak rumput + genangan
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#4a3826";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 50; i++) {
      const x = rnd() * w, y = rnd() * h, r = 14 + rnd() * 46;
      g.fillStyle = `rgba(${40 + rnd() * 30},${60 + rnd() * 30},${25 + rnd() * 15},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 10; i++) {
      const x = rnd() * w, y = rnd() * h, r = 16 + rnd() * 28;
      g.fillStyle = "rgba(140,170,190,0.4)";
      g.beginPath();
      g.ellipse(x, y, r, r * 0.45, (rnd() - 0.5) * 0.6, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 700; i++) {
      g.fillStyle = `rgba(${90 + rnd() * 60},${70 + rnd() * 40},${45 + rnd() * 25},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 4);
    }
  });
}

function grassTexture(base = "#3d5a28"): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = base;
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 46; i++) {
      const x = rnd() * w, y = rnd() * h, r = 12 + rnd() * 42;
      g.fillStyle = `rgba(${50 + rnd() * 30},${80 + rnd() * 30},${30 + rnd() * 15},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.6, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 900; i++) {
      g.fillStyle = `rgba(${40 + rnd() * 40},${90 + rnd() * 50},${30 + rnd() * 25},${0.25 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 4);
    }
  });
}

function strawTexture(): THREE.CanvasTexture {
  // atap jerami saung: kuning keemasan + garis-garis serat
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#c8a452";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 120; i++) {
      g.fillStyle = `rgba(${120 + rnd() * 60},${90 + rnd() * 40},${30 + rnd() * 20},${0.3 + rnd() * 0.4})`;
      const x = rnd() * w;
      g.fillRect(x, 0, 2 + rnd() * 2, h);
    }
    for (let y = 0; y < h; y += 42) {
      g.fillStyle = "rgba(90,65,25,0.5)";
      g.fillRect(0, y, w, 4);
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

// Papan nama kebun (aturan TEKS JELAS): teks putih tebal, harus TERBACA
// di shot wide adegan 1 dan 7.
function signTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 384, (g, w, h) => {
    g.fillStyle = "#3d5a2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 8;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#ffffff";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.font = "900 96px 'DejaVu Sans', sans-serif";
    g.fillText("KEBUN TALAS", w / 2, 118);
    g.font = "700 54px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffd21f";
    g.fillText("PAK JONO", w / 2, 248);
    g.font = "700 40px 'DejaVu Sans', sans-serif";
    g.fillStyle = "#ffffff";
    g.fillText("DESA SUKAMAJU", w / 2, 328);
  });
}

// ---------------------------------------------------------------- karakter
// RAKA: anak 10 thn, kaos merah + topi kuning, skala 0,75.
// PAK JONO: petani 55 thn, kemeja cokelat, kumis + rambut abu-abu, stout,
// caping kerucut 3D (bukan hat toon.ts — pola Dec02_1230 Pak Darma).
const RAKA_OUTFIT: Outfit = { jacket: "#d8402f", pants: "#3b5b9a", boots: "#4a3426", hat: "cap", cap: "#f2c230", hair: "#1a1512", build: "kid" };
const JONO_OUTFIT: Outfit = { jacket: "#7a6a4a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#cfc8c0", moustache: "#cfc8c0", build: "stout" };
const SEED: Record<string, number> = { raka: 7, jono: 11 };
// Kick 7 frame di awal adegan 6 (twist, 48,84 dtk) dan adegan 9
// (spektakuler, 89,72 dtk) — FINAL dari timings VO asli.
const KICKS: Kick[] = [[48.84, 0.5], [89.72, 0.6]];

// Daun talas hero (pusat cerita).
const HERO_LEAF: [number, number, number] = [0.3, 1.0, -1.8];

// ---------------------------------------------------------------- props
function buildTalasLeaf(scale = 1, color = 0x3f7a34, stemLen = 1.07): THREE.Group {
  // daun talas: elipsoid pipih (telinga gajah) + urat tengah + tangkai
  const g = new THREE.Group();
  const leaf = outlined(new THREE.SphereGeometry(1, 20, 14), std(color, 0.85), 1.03);
  leaf.scale.set(1.15, 0.07, 1.0);
  g.add(leaf);
  const vein = mesh(new THREE.BoxGeometry(0.05, 0.02, 1.8), std(0x2a5a26, 0.9));
  vein.position.y = 0.06;
  g.add(vein);
  const vein2 = mesh(new THREE.BoxGeometry(0.04, 0.02, 1.2), std(0x2a5a26, 0.9));
  vein2.position.set(0.45, 0.06, -0.2);
  vein2.rotation.y = 0.5;
  g.add(vein2);
  const vein3 = mesh(new THREE.BoxGeometry(0.04, 0.02, 1.2), std(0x2a5a26, 0.9));
  vein3.position.set(-0.45, 0.06, -0.2);
  vein3.rotation.y = -0.5;
  g.add(vein3);
  // TANGKAI (petiole): ujung atas HARUS menembus masuk ke dalam bilah
  // daun, bukan berhenti di bawah tepinya. Kode lama (panjang 1,1, pos
  // y -0,55 z 0,85, rotasi.x 0,5) menempatkan ujung atas di (0, -0,067,
  // 1,11) — DI LUAR tepi depan bilah (z > 1,0) dan di bawah permukaan
  // bawahnya, sehingga tutup datar segi-enamnya terlihat melayang dan
  // terbaca sebagai batang PATAH (bukti: still f900). Sekarang: tangkai
  // hampir tegak (rotasi.x 0,013), panjang 1,07, ujung atas di
  // (0, +0,035, 0,60) — di DALAM bilah (bilah di z 0,60 setebal ±0,056;
  // tutup atas 0,02 di bawah permukaan atas, urat di y 0,06 tidak
  // tersentuh). Tangkai keluar dari sisi bawah bilah di z ~0,60 dan
  // turun ke tanah — tersambung dari semua sudut kamera.
  // stemLen <= 0: tanpa tangkai (dipakai rumpun talas — daunnya
  // disangga tangkai rumpun sendiri; tangkai daun yang dibiarkan akan
  // menggantung dengan ujung bawah melayang ~0,33 di atas tanah).
  if (stemLen > 0) {
    const stem = mesh(new THREE.CylinderGeometry(0.05, 0.07, stemLen, 8), std(0x4a7a3a, 0.9));
    stem.position.set(0, -0.5, 0.593);
    stem.rotation.x = 0.013;
    g.add(stem);
  }
  g.scale.setScalar(scale);
  return g;
}

function buildTalasPlant(seed: number): THREE.Group {
  // satu rumpun talas: 3 tangkai + 3 daun menghadap arah berbeda
  const g = new THREE.Group();
  const greens = [0x3f7a34, 0x4a8a3c, 0x35702e];
  // Panjang tangkai dihitung dari bilah (bukan 0,9 + i*0,12 lama):
  // i=1 celah 0,029 antara puncak tangkai dan sisi bawah bilah
  // (terukur dari geometri), i=0 hanya menembus 0,007 — keduanya
  // dipanjangkan supaya puncak MENEMBUS ke dalam bilah; i=2 sudah
  // menembus 0,053, tidak diubah. Ujung bawah ikut turun sedikit ke
  // dalam tanah (tertanam — terbaca wajar). Daun dibuat TANPA tangkai
  // sendiri (stemLen 0): tangkai daun lama menggantung dengan ujung
  // bawah melayang ~0,33 di atas tanah, 0,31-0,57 menyamping dari
  // tangkai rumpun — dua tongkat sejajar yang tidak bertemu.
  const stalkLens = [0.96, 1.14, 1.14];
  for (let i = 0; i < 3; i++) {
    const stalk = mesh(new THREE.CylinderGeometry(0.05, 0.07, stalkLens[i], 8), std(0x4a7a3a, 0.9));
    stalk.position.set(0, 0.45 + i * 0.06, 0);
    stalk.rotation.z = (i - 1) * 0.25;
    g.add(stalk);
    const leaf = buildTalasLeaf(0.55 + i * 0.08, greens[(i + seed) % greens.length], 0);
    leaf.position.set((i - 1) * 0.35, 0.95 + i * 0.1, (i % 2 ? 0.15 : -0.15));
    leaf.rotation.x = 0.3;
    leaf.rotation.y = (i - 1) * 0.7;
    g.add(leaf);
  }
  return g;
}

function buildWetLeaf(x: number, z: number, rotY: number, scale = 1): THREE.Group {
  // daun lain yang basah kuyup, menempel di tanah (kontras: gelap + licin)
  const g = new THREE.Group();
  const leaf = outlined(new THREE.SphereGeometry(1, 18, 12), new THREE.MeshStandardMaterial({ color: 0x2a4a22, roughness: 0.25 }), 1.03);
  leaf.scale.set(1.1, 0.05, 0.85);
  g.add(leaf);
  // tetesan kecil yang menempel (bukan menggumpal — air menyebar basah)
  for (let i = 0; i < 5; i++) {
    const d = mesh(new THREE.SphereGeometry(0.05, 8, 6), new THREE.MeshStandardMaterial({ color: 0x9ab8c8, roughness: 0.1 }));
    d.scale.set(1.8, 0.35, 1.4);
    d.position.set(-0.6 + rnd() * 1.2, 0.07, -0.45 + rnd() * 0.9);
    g.add(d);
  }
  g.position.set(x, 0.05, z);
  g.rotation.y = rotY;
  g.scale.setScalar(scale);
  return g;
}

function buildSaung(): THREE.Group {
  // gubuk petani: tiang kayu + lantai + atap jerami
  const g = new THREE.Group();
  const floor = mesh(new THREE.BoxGeometry(2.4, 0.12, 2.0), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  floor.position.y = 0.35;
  g.add(floor);
  for (const [x, z] of [[-1.1, -0.9], [1.1, -0.9], [-1.1, 0.9], [1.1, 0.9]] as const) {
    // Tiang HARUS menembus sisi bawah atap: atap di atas tiang (z ±0,9)
    // sisi bawahnya di y ~2,34, sedangkan tiang lama (panjang 2,2,
    // puncak 2,2) berhenti 0,14 di bawahnya — mengambang. Sekarang
    // panjang 2,4, puncak 2,4 menembus ke dalam pelat atap (permukaan
    // atas ~2,43) tanpa menembusnya.
    const post = mesh(new THREE.CylinderGeometry(0.07, 0.08, 2.4, 8), std(0x5d4128));
    post.position.set(x, 1.2, z);
    g.add(post);
  }
  const roofMat = new THREE.MeshStandardMaterial({ map: strawTexture(), roughness: 1 });
  for (const s of [-1, 1]) {
    const slab = mesh(new THREE.BoxGeometry(3.0, 0.08, 1.5), roofMat);
    slab.position.set(0, 2.55, s * 0.6);
    slab.rotation.x = s * 0.5;
    g.add(slab);
  }
  const ridge = mesh(new THREE.BoxGeometry(3.0, 0.1, 0.18), std(0x8a6a2a));
  ridge.position.set(0, 2.85, 0);
  g.add(ridge);
  // bangku bambu di saung (dulu y 0,55 — melayang 0,10 di atas lantai;
  // sekarang alasnya menempel lantai, y atas 0,41)
  const bench = mesh(new THREE.BoxGeometry(1.2, 0.08, 0.4), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 1 }));
  bench.position.set(0, 0.45, 0.4);
  g.add(bench);
  return g;
}

function buildSign(): THREE.Group {
  const g = new THREE.Group();
  for (const x of [-1.35, 1.35]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.11, 2.0, 10), std(0x5d4128));
    post.position.set(x, 1.0, -0.1);
    g.add(post);
  }
  // Bingkai + papan di z -0,1/-0,05 (bukan 0/0,05): tiang papan di
  // z -0,1 dulu 0,06 di BELAKANG bingkai tanpa menembusnya — dari
  // samping terbaca lepas. Sekarang tiang menembus bingkai.
  const frame = mesh(new THREE.BoxGeometry(3.0, 1.1, 0.08), std(0x4a2e18));
  frame.position.set(0, 1.75, -0.1);
  g.add(frame);
  const board = mesh(
    new THREE.PlaneGeometry(2.9, 1.0),
    new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 })
  );
  board.position.set(0, 1.75, -0.05);
  g.add(board);
  return g;
}

function buildCoconutTree(seed: number): THREE.Group {
  const g = new THREE.Group();
  const trunk = mesh(new THREE.CylinderGeometry(0.14, 0.22, 4.2, 10), std(0x6a4a2e, 1));
  trunk.position.y = 2.1;
  trunk.rotation.z = 0.06;
  g.add(trunk);
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2 + seed;
    const frond = outlined(new THREE.SphereGeometry(1, 12, 8), std(i % 2 ? 0x3a7a35 : 0x2f6b2f, 0.9), 1.03);
    frond.scale.set(0.28, 0.06, 1.15);
    frond.position.set(Math.cos(a) * 0.85, 4.25 - (i % 2) * 0.12, Math.sin(a) * 0.85);
    frond.rotation.y = -a;
    frond.rotation.x = 0.35;
    g.add(frond);
  }
  for (let i = 0; i < 3; i++) {
    const nut = mesh(new THREE.SphereGeometry(0.14, 10, 8), std(0x7a5a30, 0.9));
    nut.position.set(0.2 - i * 0.2, 4.0, 0.15);
    g.add(nut);
  }
  return g;
}

function buildBanana(): THREE.Group {
  const g = new THREE.Group();
  const trunk = mesh(new THREE.CylinderGeometry(0.16, 0.2, 2.2, 10), std(0x7a9a4a, 0.9));
  trunk.position.y = 1.1;
  g.add(trunk);
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * Math.PI * 2;
    const leaf = outlined(new THREE.SphereGeometry(1, 14, 10), std(0x4a8a3c, 0.85), 1.03);
    leaf.scale.set(0.35, 0.05, 1.3);
    leaf.position.set(Math.cos(a) * 0.9, 2.4, Math.sin(a) * 0.9);
    leaf.rotation.y = -a;
    leaf.rotation.x = 0.45;
    g.add(leaf);
  }
  return g;
}

function buildEmber(): THREE.Group {
  const g = new THREE.Group();
  const bucket = outlined(new THREE.CylinderGeometry(0.3, 0.24, 0.42, 18), std(0x3f7a9a, 0.7), 1.04);
  bucket.position.y = 0.21;
  g.add(bucket);
  const water = mesh(new THREE.CircleGeometry(0.27, 18), new THREE.MeshStandardMaterial({ color: 0x6fb7d8, roughness: 0.2 }));
  water.rotation.x = -Math.PI / 2;
  water.position.y = 0.38;
  g.add(water);
  return g;
}

function buildCangkul(): THREE.Group {
  // Cangkul TERBARING di tanah. Dulu bersandar miring (rotasi.z 0,28)
  // TANPA sandaran: mata besi di tanah, ujung gagang melayang di udara
  // di belakang daun hero (puncak di ~(0,39, 1,44, -2,4)) — dari
  // close-up daun hero hanya ujung gagang itu yang terlihat: silinder
  // cokelat miring bertutup datar, bagian bawah tersembunyi di balik
  // daun, terbaca seperti tongkat PATAH yang mengambang (bukti:
  // still f900/f400/f1200/f1750/f2400/f2760 — silinder cokelat yang
  // sama muncul di semuanya, dan mata besinya terlihat di f2400).
  // Sekarang gagang rebah di tanah (ujung jauh ditutup kenop bulat,
  // bukan tutup datar), mata besi menempel tanah — tidak ada ujung
  // yang melayang.
  const g = new THREE.Group();
  const handle = mesh(new THREE.CylinderGeometry(0.035, 0.04, 1.5, 8), std(0x8a6a42, 0.9));
  handle.rotation.x = Math.PI / 2;
  handle.position.set(0, 0.045, 0.75);
  g.add(handle);
  const knob = mesh(new THREE.SphereGeometry(0.04, 8, 6), std(0x8a6a42, 0.9));
  knob.position.set(0, 0.045, 1.5);
  g.add(knob);
  const blade = outlined(new THREE.BoxGeometry(0.3, 0.05, 0.35), std(0x3a3a3a, 0.6), 1.05);
  blade.position.set(0, 0.04, -0.12);
  blade.rotation.x = 0.08;
  g.add(blade);
  g.rotation.y = 0.5;
  return g;
}

function buildPond(): THREE.Group {
  // kolam kecil + daun teratai + bunga teratai merah muda
  const g = new THREE.Group();
  const water = mesh(new THREE.CircleGeometry(1.25, 28), new THREE.MeshStandardMaterial({ color: 0x5a9ab5, roughness: 0.15 }));
  water.rotation.x = -Math.PI / 2;
  water.position.y = 0.02;
  g.add(water);
  const rim = mesh(new THREE.TorusGeometry(1.25, 0.06, 8, 28), std(0x4a3826, 1));
  rim.rotation.x = -Math.PI / 2;
  rim.position.y = 0.03;
  g.add(rim);
  for (const [x, z, s] of [[-0.5, 0.3, 0.5], [0.45, -0.35, 0.42], [0.1, 0.55, 0.36]] as const) {
    const leaf = mesh(new THREE.CircleGeometry(s, 20), new THREE.MeshStandardMaterial({ color: 0x2f6b2f, roughness: 0.7, side: THREE.DoubleSide }));
    leaf.rotation.x = -Math.PI / 2;
    leaf.position.set(x, 0.04, z);
    g.add(leaf);
  }
  // bunga teratai: kelopak merah muda mengelilingi putik kuning
  const flower = new THREE.Group();
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const petal = mesh(new THREE.SphereGeometry(0.11, 8, 6), std(0xe89ab0, 0.7));
    petal.scale.set(1, 0.4, 1.6);
    petal.position.set(Math.cos(a) * 0.14, 0.1, Math.sin(a) * 0.14);
    petal.rotation.y = -a;
    flower.add(petal);
  }
  const heart = mesh(new THREE.SphereGeometry(0.09, 10, 8), std(0xffd21f, 0.7));
  heart.position.y = 0.12;
  flower.add(heart);
  flower.position.set(-0.5, 0, 0.3);
  g.add(flower);
  return g;
}

function buildCar(): THREE.Group {
  // mobil mini sederhana: bodi + kabin + 4 roda (untuk "cat anti air")
  const g = new THREE.Group();
  const body = outlined(new THREE.BoxGeometry(1.7, 0.45, 0.85), std(0xc0353a, 0.6), 1.03);
  body.position.y = 0.42;
  g.add(body);
  const cabin = outlined(new THREE.BoxGeometry(0.95, 0.4, 0.75), std(0xd8504a, 0.6), 1.03);
  cabin.position.set(-0.1, 0.82, 0);
  g.add(cabin);
  const glass = mesh(new THREE.BoxGeometry(0.9, 0.3, 0.78), new THREE.MeshStandardMaterial({ color: 0xbfd8e8, roughness: 0.15 }));
  glass.position.set(-0.1, 0.82, 0);
  g.add(glass);
  for (const [x, z] of [[-0.6, -0.42], [0.6, -0.42], [-0.6, 0.42], [0.6, 0.42]] as const) {
    const wheel = mesh(new THREE.CylinderGeometry(0.19, 0.19, 0.1, 14), std(0x1a1a1a, 0.7));
    wheel.rotation.x = Math.PI / 2;
    wheel.position.set(x, 0.19, z);
    g.add(wheel);
  }
  // tetesan air menggumpal di bodi mobil (cat anti air meniru daun talas)
  for (let i = 0; i < 8; i++) {
    const d = mesh(new THREE.SphereGeometry(0.045, 8, 6), new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08 }));
    d.position.set(-0.7 + rnd() * 1.4, 0.66, 0.44);
    g.add(d);
  }
  return g;
}

function buildWall(): THREE.Group {
  // segmen dinding rumah: tetesan menggumpal, tidak meresap
  const g = new THREE.Group();
  const wall = mesh(new THREE.BoxGeometry(1.9, 1.7, 0.14), std(0xf2e8c8, 0.95));
  wall.position.y = 0.85;
  g.add(wall);
  const trim = mesh(new THREE.BoxGeometry(1.95, 0.08, 0.16), std(0x8a6a42, 0.9));
  trim.position.y = 1.72;
  g.add(trim);
  for (let i = 0; i < 10; i++) {
    const d = mesh(new THREE.SphereGeometry(0.05, 8, 6), new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08 }));
    d.position.set(-0.8 + rnd() * 1.6, 0.3 + rnd() * 1.2, 0.09);
    g.add(d);
  }
  return g;
}

// ---------------------------------------------------------------- tetesan air
// Bola air berkilau di atas daun: InstancedMesh bola mengkilap
// (roughness 0,08). Posisi lokal daun: (x, y-permukaan, z); menggelinding
// ke arah +z lokal (sisi miring daun) dengan kecepatan per adegan:
// adegan 3: pelan (Raka memiringkan daun), 4: sedang (membawa lumpur),
// 9: cepat serempak (spektakuler). Adegan lain: menempel diam.
type DropParam = { x: number; z: number; r: number; speed: number; phase: number };
type DropSystem = { mesh: THREE.InstancedMesh; params: DropParam[]; leaf: THREE.Group };

function leafSurfaceY(x: number, z: number): number {
  const q = 1 - (x / 1.15) ** 2 - (z / 1.0) ** 2;
  return 0.07 * Math.sqrt(Math.max(0, q)) + 0.02;
}

function buildDrops(n: number, leaf: THREE.Group, seed: number): DropSystem {
  const geo = new THREE.SphereGeometry(1, 12, 10);
  const mat = new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.08, metalness: 0.1 });
  const m = new THREE.InstancedMesh(geo, mat, n);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const r = mulberry32(seed);
  const params: DropParam[] = [];
  for (let i = 0; i < n; i++) {
    // sebar merata di permukaan daun (tolak pusat agar tidak menumpuk)
    const a = r() * Math.PI * 2;
    const rad = 0.25 + r() * 0.6;
    params.push({
      x: Math.cos(a) * rad * 1.05,
      z: Math.sin(a) * rad * 0.9 - 0.15,
      r: 0.045 + r() * 0.05,
      speed: 0.0035 + r() * 0.0025,
      phase: r() * 0.3,
    });
  }
  leaf.add(m);
  return { mesh: m, params, leaf };
}

function buildGlints(n: number, leaf: THREE.Group, seed: number): { mesh: THREE.InstancedMesh; params: DropParam[] } {
  // kilau bintang kecil di atas tetesan (spektakuler): lingkaran putih
  // yang berdenyut deterministik dari frame.
  const geo = new THREE.CircleGeometry(0.09, 12);
  const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.9, side: THREE.DoubleSide, depthWrite: false });
  const m = new THREE.InstancedMesh(geo, mat, n);
  m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const r = mulberry32(seed);
  const params: DropParam[] = [];
  for (let i = 0; i < n; i++) {
    const a = r() * Math.PI * 2;
    const rad = 0.2 + r() * 0.65;
    params.push({ x: Math.cos(a) * rad * 1.05, z: Math.sin(a) * rad * 0.9 - 0.15, r: 0.5 + r() * 0.5, speed: 0, phase: r() * Math.PI * 2 });
  }
  leaf.add(m);
  return { mesh: m, params };
}

// ---------------------------------------------------------------- dunia
type LightParams = {
  bg: number; hemi: number; hemiGround: number; hemiInt: number;
  sun: number; sunInt: number; amb: number; ambInt: number;
  sunDisc: number; sunDiscOp: number;
};
const LIGHTS: Record<string, LightParams> = {
  embun: { bg: 0xbfd8d8, hemi: 0xdfeaf0, hemiGround: 0x5a6a4a, hemiInt: 1.15, sun: 0xfff0d0, sunInt: 0.9, amb: 0x9ab0b0, ambInt: 0.6, sunDisc: 0xfff4d0, sunDiscOp: 0.55 },
  cerah: { bg: 0x9fd4e8, hemi: 0xf2f8ff, hemiGround: 0x4a5a3a, hemiInt: 1.25, sun: 0xfff2d0, sunInt: 1.4, amb: 0x9ab0c0, ambInt: 0.5, sunDisc: 0xffe9b0, sunDiscOp: 0.9 },
  emas: { bg: 0xe8c890, hemi: 0xfff0d0, hemiGround: 0x5a4a30, hemiInt: 1.3, sun: 0xffdf90, sunInt: 1.7, amb: 0xc0a880, ambInt: 0.55, sunDisc: 0xffd970, sunDiscOp: 0.95 },
  terik: { bg: 0x9fd8f0, hemi: 0xffffff, hemiGround: 0x4a5a3a, hemiInt: 1.4, sun: 0xffffff, sunInt: 1.9, amb: 0xaac0d0, ambInt: 0.5, sunDisc: 0xfff8d0, sunDiscOp: 1.0 },
  hangat: { bg: 0xc8e0d8, hemi: 0xfff4e0, hemiGround: 0x5a5a3a, hemiInt: 1.25, sun: 0xffe8b0, sunInt: 1.5, amb: 0xa8b0a0, ambInt: 0.5, sunDisc: 0xffe9b0, sunDiscOp: 0.9 },
};

function buildDunia(): {
  root: THREE.Group;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
  amb: THREE.AmbientLight;
  sunDisc: THREE.Mesh;
  sign: THREE.Group;
  heroLeaf: THREE.Group;
  leaf2: THREE.Group;
  leaf3: THREE.Group;
  dirtHero: THREE.Mesh;
  dirtLeaf2: THREE.Mesh;
  micro: THREE.Group;
  drops: DropSystem[];
  glints: ReturnType<typeof buildGlints>;
  pond: THREE.Group;
  car: THREE.Group;
  wall: THREE.Group;
  rain: THREE.Mesh[];
} {
  const root = new THREE.Group();
  const hemi = new THREE.HemisphereLight(0xdfeaf0, 0x5a6a4a, 0.9);
  const sun = new THREE.DirectionalLight(0xfff0d0, 0.9);
  sun.position.set(6, 9, 4);
  const amb = new THREE.AmbientLight(0x9ab0b0, 0.6);
  root.add(hemi, sun, amb);
  // matahari pagi di langit timur
  const sunDisc = mesh(
    new THREE.CircleGeometry(1.1, 32),
    new THREE.MeshBasicMaterial({ color: 0xfff4d0, transparent: true, opacity: 0.55, fog: false })
  );
  sunDisc.position.set(5.5, 5.5, -13.5);
  root.add(sunDisc);
  // awan pagi (4 gumpalan putih pipih)
  for (const [x, y, z, s] of [[-6, 7.5, -12, 1.6], [-1, 8.5, -13, 2.0], [4, 7.0, -12.5, 1.4], [8, 8.0, -12, 1.8]] as const) {
    const cloud = mesh(new THREE.SphereGeometry(1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, fog: false }));
    cloud.scale.set(s, s * 0.35, s * 0.6);
    cloud.position.set(x, y, z);
    root.add(cloud);
  }
  // bukit hijau di kejauhan (bg)
  for (const [x, z, s, c] of [[-8, -13, 4.5, 0x6a8a5a], [2, -14, 5.5, 0x5a7a4e], [10, -13, 4.0, 0x6a8a5a]] as const) {
    const hill = mesh(new THREE.SphereGeometry(1, 20, 12), std(c, 1));
    hill.scale.set(s, s * 0.35, s * 0.5);
    hill.position.set(x, 0, z);
    root.add(hill);
  }

  // tanah kebun basah (fg) + sawah berair di belakang (bg)
  const tex = soilTexture();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(2, 2);
  const ground = mesh(new THREE.CircleGeometry(17, 32), new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  ground.rotation.x = -Math.PI / 2;
  root.add(ground);
  const sawah = mesh(new THREE.PlaneGeometry(26, 5), new THREE.MeshStandardMaterial({ color: 0x7ab5a0, roughness: 0.15 }));
  sawah.rotation.x = -Math.PI / 2;
  sawah.position.set(0, 0.02, -9.5);
  root.add(sawah);
  // bibit padi di sawah: barisan rumpun hijau kecil
  for (let i = 0; i < 36; i++) {
    const tuft = mesh(new THREE.ConeGeometry(0.09, 0.35, 6), std(i % 2 ? 0x4a8a3c : 0x5a9a44, 0.9));
    tuft.position.set(-8 + (i % 12) * 1.5, 0.18, -8.2 - Math.floor(i / 12) * 1.4);
    root.add(tuft);
  }
  // jalan setapak tanah kering di depan (fg)
  const path = mesh(new THREE.PlaneGeometry(2.2, 9), new THREE.MeshStandardMaterial({ color: 0x8a6a42, roughness: 1 }));
  path.rotation.x = -Math.PI / 2;
  path.position.set(-3.4, 0.015, 2.5);
  root.add(path);
  // genangan air pagi (puddle) di tanah
  for (const [x, z, r] of [[-2.0, 2.8, 0.9], [3.4, 2.2, 0.7], [-4.6, -1.0, 0.8]] as const) {
    const puddle = mesh(new THREE.CircleGeometry(r, 24), new THREE.MeshStandardMaterial({ color: 0x7a9ab5, roughness: 0.2, transparent: true, opacity: 0.5 }));
    puddle.rotation.x = -Math.PI / 2;
    puddle.position.set(x, 0.02, z);
    root.add(puddle);
  }

  // ---- bedengan talas (mg): 3 baris rumpun talas ----
  for (let row = 0; row < 3; row++) {
    for (let i = 0; i < 5; i++) {
      const plant = buildTalasPlant(row * 5 + i);
      plant.position.set(-4.5 + i * 1.9 + (row % 2 ? 0.8 : 0), 0, -4.6 + row * 1.1);
      root.add(plant);
    }
  }
  // ---- DAUN TALAS HERO + 2 daun tetangga (spektakuler) ----
  const heroLeaf = buildTalasLeaf(1.0, 0x3f7a34);
  heroLeaf.position.set(...HERO_LEAF);
  heroLeaf.rotation.x = 0.32;
  heroLeaf.rotation.z = 0.1;
  root.add(heroLeaf);
  const leaf2 = buildTalasLeaf(0.9, 0x4a8a3c);
  leaf2.position.set(-1.7, 0.85, -2.6);
  leaf2.rotation.x = 0.3;
  leaf2.rotation.z = -0.12;
  leaf2.rotation.y = 0.5;
  root.add(leaf2);
  const leaf3 = buildTalasLeaf(0.9, 0x35702e);
  leaf3.position.set(2.1, 0.9, -2.8);
  leaf3.rotation.x = 0.28;
  leaf3.rotation.z = 0.08;
  leaf3.rotation.y = -0.4;
  root.add(leaf3);

  // ---- noda lumpur di daun hero (dibersihkan adegan 4) + daun 2 (adegan 9) ----
  const dirtHero = mesh(new THREE.CircleGeometry(0.45, 20), new THREE.MeshStandardMaterial({ color: 0x4a3826, roughness: 1 }));
  dirtHero.rotation.x = -Math.PI / 2;
  dirtHero.position.set(0.15, 0.1, 0.1);
  dirtHero.scale.set(1, 0.7, 1);
  heroLeaf.add(dirtHero);
  const dirtLeaf2 = mesh(new THREE.CircleGeometry(0.4, 20), new THREE.MeshStandardMaterial({ color: 0x4a3826, roughness: 1 }));
  dirtLeaf2.rotation.x = -Math.PI / 2;
  dirtLeaf2.position.set(-0.1, 0.1, 0.05);
  dirtLeaf2.scale.set(1, 0.7, 1);
  leaf2.add(dirtLeaf2);

  // ---- tonjolan mikro + kasur udara (adegan 6, zoom daun) ----
  const micro = new THREE.Group();
  for (let i = 0; i < 48; i++) {
    const a = (i / 48) * Math.PI * 2 + (i % 5) * 0.35;
    const rad = 0.2 + (i % 6) * 0.13;
    const bump = mesh(new THREE.SphereGeometry(0.035, 8, 6), std(0x2a5a26, 0.85));
    const bx = Math.cos(a) * rad * 1.05;
    const bz = Math.sin(a) * rad * 0.9;
    bump.position.set(bx, leafSurfaceY(bx, bz) + 0.02, bz);
    micro.add(bump);
  }
  // lapisan udara (kasur udara): bidang biru transparan di atas tonjolan
  const cushion = mesh(new THREE.PlaneGeometry(1.7, 1.5), new THREE.MeshBasicMaterial({ color: 0x9fd4e8, transparent: true, opacity: 0.35, side: THREE.DoubleSide, depthWrite: false }));
  cushion.rotation.x = -Math.PI / 2;
  cushion.position.set(0, 0.2, 0);
  micro.add(cushion);
  // satu bola air besar yang melayang di atas kasur udara
  const bigDrop = mesh(new THREE.SphereGeometry(0.3, 18, 14), new THREE.MeshStandardMaterial({ color: 0xdff4ff, roughness: 0.05, metalness: 0.1 }));
  bigDrop.position.set(0.1, 0.52, 0.1);
  micro.add(bigDrop);
  const bigGlint = mesh(new THREE.SphereGeometry(0.07, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff }));
  bigGlint.position.set(0.0, 0.68, 0.32);
  micro.add(bigGlint);
  heroLeaf.add(micro);

  // ---- tetesan di 3 daun (hero 40 + tetangga 40 + 40 = 120) ----
  const drops = [
    buildDrops(40, heroLeaf, 41),
    buildDrops(40, leaf2, 42),
    buildDrops(40, leaf3, 43),
  ];
  const glints = buildGlints(20, heroLeaf, 44);

  // ---- daun lain basah menempel di tanah (kontras adegan 1-2) ----
  root.add(buildWetLeaf(-2.2, 1.6, 0.4, 1.1));
  root.add(buildWetLeaf(-3.4, -0.5, 1.2, 0.9));
  root.add(buildWetLeaf(2.8, 2.2, -0.6, 1.0));

  // ---- saung (bg kanan) + papan nama (kiri) ----
  const saung = buildSaung();
  saung.position.set(3.0, 0, -6.0);
  saung.rotation.y = -0.25;
  root.add(saung);
  const sign = buildSign();
  sign.position.set(-0.8, 0, -3.4);
  sign.rotation.y = 0.15;
  root.add(sign);

  // ---- pohon kelapa + pisang (bg) ----
  const coco1 = buildCoconutTree(1);
  coco1.position.set(-6.5, 0, -4.0);
  root.add(coco1);
  const coco2 = buildCoconutTree(3);
  coco2.position.set(6.8, 0, -3.0);
  root.add(coco2);
  const banana = buildBanana();
  banana.position.set(-5.6, 0, 1.0);
  root.add(banana);
  const banana2 = buildBanana();
  banana2.position.set(5.8, 0, 1.5);
  banana2.scale.setScalar(0.85);
  root.add(banana2);
  // semak + rumput liar (fg/mg)
  for (const [x, z, s, c] of [[-4.8, -2.0, 0.6, 0x3a7a35], [4.9, -2.2, 0.65, 0x2f6b2f], [-5.4, 3.0, 0.5, 0x4a8a44], [5.2, 3.2, 0.55, 0x558f42]] as const) {
    const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(c, 0.9), 1.04);
    bush.position.set(x, s * 0.55, z);
    root.add(bush);
  }
  for (let i = 0; i < 14; i++) {
    const gx = -6 + rnd() * 12;
    const gz = 2.0 + rnd() * 3.2;
    const tuft = mesh(new THREE.ConeGeometry(0.07, 0.25, 6), std(i % 2 ? 0x4a7a34 : 0x5a8a3c, 0.9));
    tuft.position.set(gx, 0.12, gz);
    root.add(tuft);
  }

  // ---- ember + cangkul dekat Pak Jono ----
  const ember = buildEmber();
  ember.position.set(0.6, 0, 2.2);
  root.add(ember);
  const cangkul = buildCangkul();
  cangkul.position.set(0.8, 0, -2.4);
  root.add(cangkul);

  // ---- kolam teratai + mobil + dinding (adegan 7-8) ----
  const pond = buildPond();
  pond.position.set(2.8, 0, -0.2);
  root.add(pond);
  const car = buildCar();
  car.position.set(3.0, 0, 2.0);
  car.rotation.y = -0.5;
  root.add(car);
  const wall = buildWall();
  wall.position.set(0.6, 0, -5.8);
  wall.rotation.y = 0.1;
  root.add(wall);

  // ---- hujan gerimis (adegan 5): 30 garis tipis jatuh ----
  const rain: THREE.Mesh[] = [];
  for (let i = 0; i < 30; i++) {
    const drop = mesh(new THREE.BoxGeometry(0.03, 0.6, 0.03), new THREE.MeshBasicMaterial({ color: 0xbfd8e8, transparent: true, opacity: 0.75 }));
    drop.position.set(-4 + (i * 0.31) % 9, 2 + (i % 5), -3 + (i * 0.41) % 6);
    root.add(drop);
    rain.push(drop);
  }

  return { root, hemi, sun, amb, sunDisc, sign, heroLeaf, leaf2, leaf3, dirtHero, dirtLeaf2, micro, drops, glints, pond, car, wall, rain };
}

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xbfd8d8);
  private raka: RianChar;
  private jono: RianChar;
  private dunia: ReturnType<typeof buildDunia>;
  private lastScene = -1;
  private dummy = new THREE.Object3D();

  constructor() {
    const root = this.root;
    this.dunia = buildDunia();
    root.add(this.dunia.root);
    this.raka = new RianChar(RAKA_OUTFIT, 7);
    this.jono = new RianChar(JONO_OUTFIT, 11);
    root.add(this.raka.group, this.jono.group);
    // caping Pak Jono: kerucut jerami + tepian — anak dari grup karakter
    // (pola Dec02_1230 Pak Darma), ikut menghadap kamera (simetris).
    const caping = new THREE.Group();
    const cone = mesh(new THREE.ConeGeometry(0.37, 0.26, 20), std(0xd8b25a, 0.9));
    cone.position.y = 0.13;
    caping.add(cone);
    const rim = mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.03, 20), std(0xb8923f, 0.9));
    rim.position.y = 0.0;
    caping.add(rim);
    const knob = mesh(new THREE.SphereGeometry(0.045, 10, 8), std(0x8a6a2a, 0.9));
    knob.position.y = 0.27;
    caping.add(knob);
    caping.position.y = 1.68; // puncak kepala (RIAN_HEAD_Y 1,44 + radius ~0,26)
    this.jono.group.add(caping);
  }

  private charByKey(key: string): RianChar | null {
    switch (key) {
      case "raka": return this.raka;
      case "jono": return this.jono;
      default: return null;
    }
  }

  private setLight(kind: string) {
    const W = this.dunia;
    const A = LIGHTS[kind] ?? LIGHTS.cerah;
    this.background.set(A.bg);
    W.hemi.color.set(A.hemi);
    W.hemi.groundColor.set(A.hemiGround);
    W.hemi.intensity = A.hemiInt;
    W.sun.color.set(A.sun);
    W.sun.intensity = A.sunInt;
    W.amb.color.set(A.amb);
    W.amb.intensity = A.ambInt;
    (W.sunDisc.material as THREE.MeshBasicMaterial).color.set(A.sunDisc);
    (W.sunDisc.material as THREE.MeshBasicMaterial).opacity = A.sunDiscOp;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    const t = f - SCENE_STARTS[sceneId - 1];
    const sceneLen = SCENE_FRAMES[sceneId - 1];
    const u = t / sceneLen;
    this.setLight(scene.light);

    const plan = planShots(scene, sceneLen);
    let shotIdx = 0;
    for (let i = 0; i < plan.length; i++) if (t >= plan[i].start) shotIdx = i;
    const shotLen = plan[shotIdx].len;
    const lu = clamp01((t - plan[shotIdx].start) / Math.max(1, shotLen));

    // driveCam DULU, baru karakter: faceCamera memakai cam.position.
    driveCam(cam, plan, t, f, KICKS);

    for (const c of [this.raka, this.jono]) c.group.visible = false;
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

    // ---- TETESAN AIR di 3 daun ----
    // kecepatan menggelinding per adegan (satuan lokal/frame):
    // 3: 1x (Raka memiringkan daun), 4: 1.6x (membawa lumpur),
    // 9: 3x serempak (spektakuler). Adegan lain: diam (bola menempel).
    const rollGain: Record<number, number> = { 3: 1, 4: 1.6, 9: 3 };
    const gain = rollGain[sceneId] ?? 0;
    const showDrops: Record<number, number> = { 1: 40, 2: 40, 3: 40, 4: 40, 5: 40, 6: 0, 7: 40, 8: 40, 9: 40, 10: 40 };
    this.dunia.drops.forEach((sys, li) => {
      const n = li === 0 ? (showDrops[sceneId] ?? 0) : (sceneId === 9 ? 40 : 0);
      sys.mesh.visible = n > 0;
      sys.mesh.count = n;
      if (n <= 0) return;
      for (let i = 0; i < n; i++) {
        const p = sys.params[i];
        // menggelinding ke +z lokal (sisi miring daun), BERPUTAR: tetes
        // yang lepas dari tepi muncul lagi di pangkal daun, jadi aliran
        // serempak tidak pernah habis di tengah adegan (r2: di puncak
        // PERMATA f2790 daun sudah setengah kosong karena tetesan lepas)
        let z = p.z;
        if (gain > 0) {
          const off = (t * p.speed * gain + p.phase) % 1.9;
          z = p.z + off;
          if (z > 0.95) z -= 1.9;
        }
        const gone = 1;
        const y = leafSurfaceY(p.x, Math.min(z, 0.95)) + p.r * 0.4;
        this.dummy.position.set(p.x, y, z);
        this.dummy.rotation.set(0, 0, 0);
        // spektakuler (adegan 9): bola air membesar 1,4x supaya ratusan
        // tetesan terbaca berkilau dari jauh
        const boost = sceneId === 9 ? 1.4 : 1;
        this.dummy.scale.setScalar(Math.max(0.001, p.r * gone * boost));
        this.dummy.updateMatrix();
        sys.mesh.setMatrixAt(i, this.dummy.matrix);
      }
      sys.mesh.instanceMatrix.needsUpdate = true;
    });

    // ---- KILAU spektakuler (adegan 9): denyut deterministik dari frame ----
    const showGlints = sceneId === 9;
    const gl = this.dunia.glints;
    gl.mesh.visible = showGlints;
    if (showGlints) {
      for (let i = 0; i < gl.params.length; i++) {
        const p = gl.params[i];
        const pulse = Math.max(0, Math.sin(f * 0.18 + p.phase));
        // kilau diam di tempat (hanya berdenyut); z = posisi daun
        const z = p.z;
        this.dummy.position.set(p.x, leafSurfaceY(p.x, Math.min(z, 0.95)) + 0.12, z);
        this.dummy.rotation.set(0, 0, 0);
        this.dummy.scale.setScalar(0.4 + pulse * p.r);
        this.dummy.updateMatrix();
        gl.mesh.setMatrixAt(i, this.dummy.matrix);
      }
      gl.mesh.instanceMatrix.needsUpdate = true;
    }

    // ---- NODA LUMPUR: menyusut saat dibersihkan ----
    // daun hero: penuh di adegan 1-3, menyusut di adegan 4, hilang sesudahnya
    this.dunia.dirtHero.visible = sceneId >= 1 && sceneId <= 4;
    if (sceneId === 4) {
      const k = 1 - smooth(u);
      this.dunia.dirtHero.scale.set(Math.max(0.001, k), Math.max(0.001, k * 0.7), 1);
    } else {
      this.dunia.dirtHero.scale.set(1, 0.7, 1);
    }
    // daun 2: hanya adegan 9 (spektakuler membersihkan), menyusut
    this.dunia.dirtLeaf2.visible = sceneId === 9;
    if (sceneId === 9) {
      const k = 1 - smooth(u);
      this.dunia.dirtLeaf2.scale.set(Math.max(0.001, k), Math.max(0.001, k * 0.7), 1);
    }

    // ---- TONJOLAN MIKRO + KASUR UDARA: hanya adegan 6 ----
    this.dunia.micro.visible = sceneId === 6;

    // ---- props per adegan ----
    this.dunia.sign.visible = scene.prop === "papan";
    this.dunia.pond.visible = sceneId === 7 || sceneId === 8;
    this.dunia.car.visible = sceneId === 7 || sceneId === 8;
    this.dunia.wall.visible = sceneId === 7 || sceneId === 8;
    // hujan gerimis hanya adegan 5 (Ketiga: hujan semalaman)
    const raining = sceneId === 5;
    this.dunia.rain.forEach((drop, i) => {
      drop.visible = raining;
      if (raining) {
        const y = 4.0 - (((f * 0.28 + i * 0.77) % 4.0));
        drop.position.y = y;
        drop.rotation.z = 0.1;
      }
    });

    void this.lastScene;
    this.lastScene = sceneId;
    void TOTAL;
  }
}
