// MataAirShort — dunia desa kering + lereng bambu + kolam mata air,
// karakter FLAT 2D (kartu canvas, selalu menghadap kamera) di dunia 3D.
// DASAR: pola world.ts AngkotRoblox terverifikasi (palet hex RibutApaSih,
// tekstur fallback prosedural + PBR Poly Haven NAMA FILE SAMA, HDRI
// kloppenheim siang + the_sky_is_on_fire golden via PMREM, bayangan
// PCFSoft, seeded PRNG mulberry32 — JANGAN Math.random()).
// Palet RibutApaSih: langit #7ec8f0, rumput #69a32f, atap terakota
// #c0392b, dinding krem #f5d6aa, jalan bata cokelat muda, papan merah
// #d21f26 teks putih, aksen kuning #ffd21f / oranye #e67e22, kayu #8b5a2b.
// MINA PADI (struktural): one-take spline kamera (ONE_TAKE_KEYS),
// caption satu kata (captions.ts), air BERISI (ikan + riak + daun
// mengambang + gelembung + cahaya). Sepertiga bawah frame SELALU terisi:
// rumput helai individu + semak + air/tanah di foreground setiap shot.
// Rumput = helai individu MERUNCING + berumpun (InstancedMesh), BUKAN
// kerucut/balok. Bambu = batang meruncing SATU potong + cincin buku +
// daun dari pucuk; rumpun 3-5 batang bergerombol.
// Gerakan pose-to-pose CEPAT dan tegas (transisi selesai di 30% pertama
// jendela), TANPA sway/drift sinus lambat (karakter). faceCamera SETELAH
// kamera di-set (pelajaran faceCamera ordering bug).
import * as THREE from "three";
import { RGBELoader } from "three/addons/loaders/RGBELoader.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { staticFile } from "remotion";
import { BEATS, FPS, shotAt, beatAt, isOneTake, ONE_TAKE_KEYS, groundY, POOL, SLOPE } from "./story";

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };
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
const rnd = mulberry32(20261209);

function canvasTex(w: number, h: number, draw: (g: CanvasRenderingContext2D, w: number, h: number) => void): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const g = c.getContext("2d")!;
  draw(g, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// ---- tekstur fallback prosedural (nama file Poly Haven SAMA seperti Angkot) ----
function grassCanvas(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#5e8c23"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1600; i++) {
      g.fillStyle = `rgba(${70 + rnd() * 60},${140 + rnd() * 60},${30 + rnd() * 30},${0.3 + rnd() * 0.4})`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 3 + rnd() * 5);
    }
  });
}
function brickCanvas(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#b98d5f"; g.fillRect(0, 0, w, h);
    for (let row = 0; row < 8; row++) {
      for (let col = 0; col < 4; col++) {
        const x = col * 128 + (row % 2 ? 64 : 0);
        const y = row * 64;
        const v = 180 + rnd() * 50;
        g.fillStyle = `rgb(${v | 0},${(v * 0.72) | 0},${(v * 0.5) | 0})`;
        g.fillRect(x + 3, y + 3, 122, 58);
      }
    }
  });
}
function roofCanvas(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#b8442a"; g.fillRect(0, 0, w, h);
    for (let row = 0; row < 8; row++) {
      for (let col = 0; col < 8; col++) {
        const x = col * 64, y = row * 64;
        const v = 150 + rnd() * 60;
        g.fillStyle = `rgb(${v | 0},${(v * 0.42) | 0},${(v * 0.25) | 0})`;
        g.beginPath(); g.arc(x + 32, y + 32, 30, 0, Math.PI); g.fill();
      }
    }
  });
}
function planksCanvas(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#8a6a42"; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 42) {
      g.fillStyle = "rgba(60,40,20,0.5)"; g.fillRect(0, y, w, 4);
      g.fillStyle = "rgba(190,150,100,0.35)"; g.fillRect(0, y + 4, w, 3);
    }
  });
}
function plasterCanvas(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#efe6d2"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 5200; i++) {
      const v = 210 + rnd() * 45;
      g.fillStyle = `rgba(${v | 0},${(v * 0.96) | 0},${(v * 0.85) | 0},${0.25 + rnd() * 0.35})`;
      g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2, 1 + rnd() * 2);
    }
  });
}
// Tanah retak kering (desa): dasar cokelat pucat + retakan gelap acak.
function crackedCanvas(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#c9a06a"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) {
      const v = 150 + rnd() * 70;
      g.fillStyle = `rgba(${v | 0},${(v * 0.75) | 0},${(v * 0.5) | 0},0.4)`;
      g.fillRect(rnd() * w, rnd() * h, 3 + rnd() * 8, 2 + rnd() * 4);
    }
    g.strokeStyle = "rgba(90,60,30,0.85)"; g.lineWidth = 3; g.lineCap = "round";
    for (let i = 0; i < 26; i++) {
      let x = rnd() * w, y = rnd() * h;
      g.beginPath(); g.moveTo(x, y);
      for (let k = 0; k < 5; k++) {
        x += (rnd() - 0.5) * 90; y += (rnd() - 0.5) * 90;
        g.lineTo(x, y);
      }
      g.stroke();
    }
  });
}
// Lereng: hijau-kecokelatan belang (rumput kering + tanah).
function slopeCanvas(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#7a8c3a"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2200; i++) {
      const pick = rnd();
      g.fillStyle = pick > 0.6
        ? `rgba(${120 + rnd() * 50},${110 + rnd() * 40},${50 + rnd() * 30},0.5)`
        : `rgba(${80 + rnd() * 50},${130 + rnd() * 50},${40 + rnd() * 30},0.5)`;
      g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 5);
    }
  });
}

// Jejak tanah setapak: pita bergelombang (BUKAN persegi panjang), warna
// keluarga tanah kering yang sama, tepi lunak + ujung memudar via alpha.
function dirtPathCanvas(): THREE.CanvasTexture {
  return canvasTex(128, 1024, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    g.fillStyle = "#b9905e";
    g.beginPath();
    const edge = (y: number, side: number) =>
      w / 2 + side * (30 + Math.sin(y * 0.02) * 8 + Math.sin(y * 0.055 + 1.7) * 6);
    g.moveTo(edge(0, -1), 0);
    for (let y = 0; y <= h; y += 16) g.lineTo(edge(y, -1), y);
    for (let y = h; y >= 0; y -= 16) g.lineTo(edge(y, 1), y);
    g.closePath();
    g.fill();
    for (let i = 0; i < 700; i++) {
      const y = rnd() * h;
      const x = w / 2 + (rnd() - 0.5) * 56;
      const v = 140 + rnd() * 70;
      g.fillStyle = `rgba(${v | 0},${(v * 0.72) | 0},${(v * 0.45) | 0},0.5)`;
      g.fillRect(x, y, 2 + rnd() * 4, 2 + rnd() * 3);
    }
    // ujung memudar (setapak menyatu dengan tanah di kedua ujung)
    const fade = g.createLinearGradient(0, 0, 0, h);
    fade.addColorStop(0, "rgba(0,0,0,0)");
    fade.addColorStop(0.08, "rgba(0,0,0,1)");
    fade.addColorStop(0.92, "rgba(0,0,0,1)");
    fade.addColorStop(1, "rgba(0,0,0,0)");
    g.globalCompositeOperation = "destination-in";
    g.fillStyle = fade; g.fillRect(0, 0, w, h);
    g.globalCompositeOperation = "source-over";
  });
}

function skyCanvasFire(): THREE.CanvasTexture {
  return canvasTex(64, 512, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "#3d9be8"); grad.addColorStop(0.6, "#7ec8f0"); grad.addColorStop(1, "#d8f0ff");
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
function skyCanvasFlashback(): THREE.CanvasTexture {
  return canvasTex(64, 512, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "#e8c890"); grad.addColorStop(0.6, "#f2d8a8"); grad.addColorStop(1, "#f8e8c8");
    g.fillStyle = grad; g.fillRect(0, 0, w, h);
  });
}
function softShadowTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    const grad = g.createRadialGradient(w / 2, h / 2, 4, w / 2, h / 2, w / 2);
    grad.addColorStop(0, "rgba(0,0,0,0.85)");
    grad.addColorStop(0.55, "rgba(0,0,0,0.35)");
    grad.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = grad; g.fillRect(0, 0, w, h);
  });
}
function signTexture(line1: string, line2: string, bg: string, fg: string): THREE.CanvasTexture {
  return canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.strokeStyle = fg; g.lineWidth = 10;
    g.strokeRect(14, 14, w - 28, h - 28);
    g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle";
    const fit = (text: string, start: number, maxW: number) => {
      let size = start;
      g.font = `900 ${size}px 'DejaVu Sans', Arial, sans-serif`;
      const tw = g.measureText(text).width;
      if (tw > maxW) size = Math.floor((size * maxW) / tw);
      g.font = `900 ${size}px 'DejaVu Sans', Arial, sans-serif`;
    };
    fit(line1, 108, 950);
    g.fillText(line1, w / 2, line2 ? h / 2 - 46 : h / 2);
    if (line2) { fit(line2, 62, 900); g.fillText(line2, w / 2, h / 2 + 62); }
  });
}

// ---------------------------------------------------------------- karakter FLAT 2D — GAYA RADIO
// (Opuscar "Sci-Fi Sitcom Toon", dipetakan dari styles/2.5d_cartoon/src/toon.ts
// bodyFront + FACE: stickman TINGGI KURUS, kepala oval SEDANG, badan kapsul
// vertikal + kancing, lengan/kaki garis tipis, bertelanjang kaki (kulit),
// outline gelap tebal, warna flat, TANPA blush. Kartu canvas 512x896,
// kaki di dasar kartu (y≈880), kepala pusat (256,277). Ekspresi dasar =
// deadpan (mata "lid" setengah tertutup + mulut garis datar). Kartu selalu
// menghadap kamera (billboard) — pola cartoon-3d-short (toon.ts/cast.ts).
export type FlatOpts = {
  shirt: string; pants: string; skin?: string;
  hat?: "caping" | "peci" | "none";
  hair?: "white" | "dark" | "none";
  kerudung?: string; // warna kerudung (Bu Warti)
  moustache?: boolean;
};
const INK_R = "#241726"; // outline Radio (toon.ts INK)
const SKIN_R = "#ffe2c2"; // kulit flat Radio (toon.ts SKIN)
const MOUTH_R = "#5a1e28"; // mulut terbuka (toon.ts MOUTH)
// Geometri wajah Radio (dipakai drawFlatChar + overlay setExpr).
const CX = 256, EYE_Y = 277, EYE_DX = 26, MOUTH_Y = 317;

/** campur dua warna hex (t=0 -> a, t=1 -> b) — kaki/lengan digelapkan tinta */
const mixHex = (a: string, b: string, t: number): string => {
  const rgb = (hex: string): [number, number, number] => {
    const h = hex.replace("#", "");
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  };
  const [r1, g1, b1] = rgb(a); const [r2, g2, b2] = rgb(b);
  const m = (x: number, y: number) => Math.round(x + (y - x) * t);
  return `rgb(${m(r1, r2)},${m(g1, g2)},${m(b1, b2)})`;
};
/** gelapkan warna hex dengan faktor f */
const shadeHex = (hex: string, f: number): string => {
  const h = hex.replace("#", "");
  const c = (i: number) => Math.round(parseInt(h.slice(i, i + 2), 16) * f);
  return `rgb(${c(0)},${c(2)},${c(4)})`;
};
/** garis meruncing (alis, kumis — toon.ts taper): segi empat + ujung bundar */
const taperLine = (g: CanvasRenderingContext2D, x1: number, y1: number, x2: number, y2: number, w1: number, w2: number, col: string) => {
  const dx = x2 - x1, dy = y2 - y1, l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l;
  g.fillStyle = col;
  g.beginPath();
  g.moveTo(x1 + (nx * w1) / 2, y1 + (ny * w1) / 2);
  g.lineTo(x2 + (nx * w2) / 2, y2 + (ny * w2) / 2);
  g.lineTo(x2 - (nx * w2) / 2, y2 - (ny * w2) / 2);
  g.lineTo(x1 - (nx * w1) / 2, y1 - (ny * w1) / 2);
  g.closePath(); g.fill();
  g.beginPath(); g.arc(x1, y1, w1 / 2, 0, Math.PI * 2); g.fill();
  g.beginPath(); g.arc(x2, y2, w2 / 2, 0, Math.PI * 2); g.fill();
};
/** kumis (Wiryo + Darso, putih seperti sebelumnya) — dipakai dasar + overlay */
const drawMoustache = (g: CanvasRenderingContext2D) => {
  taperLine(g, 252, 300, 222, 308, 7, 2, "#f5f5f0");
  taperLine(g, 260, 300, 290, 308, 7, 2, "#f5f5f0");
};
function drawFlatChar(g: CanvasRenderingContext2D, o: FlatOpts) {
  const skin = o.skin ?? SKIN_R;
  g.clearRect(0, 0, 512, 896);
  g.lineJoin = "round"; g.lineCap = "round";
  const outline = (lw: number) => { g.strokeStyle = INK_R; g.lineWidth = lw; };
  const legCol = mixHex(o.pants, INK_R, 0.55); // toon.ts: mix(pants, INK, 0.55)
  const armCol = mixHex(o.shirt, INK_R, 0.5); // toon.ts: mix(jacket, INK, 0.5)
  // ---- kaki: garis tipis, warna celana digelapkan; telapak kulit (bertelanjang kaki) ----
  for (const s of [-1, 1]) {
    const hx = CX + s * 13, hy = 571, fx = CX + s * 19, fy = 870;
    g.strokeStyle = legCol; g.lineWidth = 12;
    g.beginPath(); g.moveTo(hx, hy);
    g.quadraticCurveTo(CX + s * 17, 720, fx, fy); g.stroke();
    const tx0 = fx + s * 6, tx1 = fx + s * 30;
    g.strokeStyle = INK_R; g.lineWidth = 18;
    g.beginPath(); g.moveTo(tx0, fy); g.lineTo(tx1, fy); g.stroke();
    g.strokeStyle = skin; g.lineWidth = 14;
    g.beginPath(); g.moveTo(tx0, fy); g.lineTo(tx1, fy); g.stroke();
  }
  // ---- lengan: garis tipis dari bahu ke tangan bundar kecil ----
  for (const s of [-1, 1]) {
    const sx = CX + s * 65, sy = 401, ex = CX + s * 93, ey = 496, hx = CX + s * 99, hy = 584;
    g.strokeStyle = armCol; g.lineWidth = 11;
    g.beginPath(); g.moveTo(sx, sy);
    g.quadraticCurveTo(ex, ey, hx, hy); g.stroke();
    g.fillStyle = INK_R;
    g.beginPath(); g.arc(hx, hy, 11, 0, Math.PI * 2); g.fill();
  }
  // ---- badan: kapsul vertikal panjang + 4 kancing di tengah ----
  g.fillStyle = o.shirt;
  g.beginPath(); g.ellipse(CX, 461, 76, 134, 0, 0, Math.PI * 2); g.fill();
  outline(10); g.stroke();
  for (let i = 0; i < 4; i++) {
    const y = 401 + i * 40;
    g.fillStyle = INK_R; g.beginPath(); g.arc(CX, y, 6, 0, Math.PI * 2); g.fill();
    g.fillStyle = shadeHex(o.shirt, 0.7); g.beginPath(); g.arc(CX, y, 4.5, 0, Math.PI * 2); g.fill();
  }
  // ---- kerudung (belakang kepala) — sebelum kepala ----
  if (o.kerudung) {
    g.fillStyle = o.kerudung;
    g.beginPath(); g.ellipse(CX, 295, 118, 140, 0, Math.PI, 0); g.fill();
    outline(10); g.stroke();
    g.beginPath(); g.roundRect(170, 300, 172, 120, 40); g.fill();
  }
  // ---- kepala: oval agak telur (mahkota runcing, rahang penuh — toon.ts headBlob) ----
  g.fillStyle = skin;
  g.beginPath();
  g.moveTo(158, 277);
  g.bezierCurveTo(160, 195, 200, 178, 256, 178);
  g.bezierCurveTo(312, 178, 352, 195, 354, 277);
  g.bezierCurveTo(352, 330, 320, 372, 256, 376);
  g.bezierCurveTo(192, 372, 160, 330, 158, 277);
  g.closePath(); g.fill();
  outline(11); g.stroke();
  // ---- rambut: topi rambut menutupi mahkota sampai di atas mata ----
  const hairCap = () => {
    g.beginPath();
    g.moveTo(158, 277);
    g.bezierCurveTo(160, 195, 200, 178, 256, 178);
    g.bezierCurveTo(312, 178, 352, 195, 354, 277);
    g.lineTo(330, 268); g.quadraticCurveTo(256, 252, 182, 268);
    g.closePath(); g.fill();
    g.strokeStyle = INK_R; g.lineWidth = 4;
    g.beginPath(); g.moveTo(182, 268); g.quadraticCurveTo(256, 252, 330, 268); g.stroke();
  };
  if (o.hair === "white") {
    g.fillStyle = "#f5f5f0";
    for (const s of [-1, 1]) {
      g.beginPath(); g.arc(CX + s * 88, 250, 22, 0, Math.PI * 2); g.fill();
      outline(5); g.stroke();
    }
    hairCap();
  } else if (o.hair === "dark") {
    g.fillStyle = "#1a1512";
    hairCap();
  }
  // ---- kumis tipis ----
  if (o.moustache) drawMoustache(g);
  // ---- wajah dasar DEADPAN (toon.ts FACE.neutral): alis datar, mata "lid"
  // setengah tertutup, mulut garis datar. TANPA blush (Radio: no blush). ----
  for (const s of [-1, 1]) {
    const x = CX + s * EYE_DX;
    taperLine(g, x - 16, 235, x + 16, 234, 5, 3.5, INK_R);
    g.fillStyle = INK_R;
    g.beginPath(); g.ellipse(x, 274, 12, 6, 0, 0, Math.PI); g.fill();
    g.strokeStyle = INK_R; g.lineWidth = 3;
    g.beginPath(); g.moveTo(x - 12, 279); g.lineTo(x + 12, 279); g.stroke();
  }
  g.strokeStyle = INK_R; g.lineWidth = 6;
  g.beginPath(); g.moveTo(228, MOUTH_Y); g.lineTo(284, MOUTH_Y - 1); g.stroke();
  // ---- topi (di atas kepala, seperti sebelumnya) ----
  if (o.hat === "caping") {
    // caping: kerucut lebar + pinggir melengkung, warna jerami
    g.fillStyle = "#e8c85a";
    g.beginPath();
    g.moveTo(256, 92);
    g.quadraticCurveTo(360, 150, 384, 196);
    g.quadraticCurveTo(256, 220, 128, 196);
    g.quadraticCurveTo(152, 150, 256, 92);
    g.closePath(); g.fill(); outline(10); g.stroke();
    g.strokeStyle = "rgba(120,90,30,0.7)"; g.lineWidth = 5;
    g.beginPath(); g.moveTo(160, 148); g.quadraticCurveTo(256, 168, 352, 148); g.stroke();
    g.beginPath(); g.moveTo(168, 170); g.quadraticCurveTo(256, 188, 344, 170); g.stroke();
  } else if (o.hat === "peci") {
    g.fillStyle = "#141414";
    g.beginPath(); g.roundRect(176, 146, 160, 58, 16); g.fill();
    outline(9); g.stroke();
  }
}

export class FlatChar {
  readonly group = new THREE.Group();
  private card: THREE.Group;
  private exprCanvas: HTMLCanvasElement;
  private exprTex: THREE.CanvasTexture;
  private exprPlane: THREE.Mesh;
  private baseTex: THREE.CanvasTexture;
  private lastExpr = "";
  private opts: FlatOpts;

  constructor(o: FlatOpts) {
    this.opts = o;
    this.baseTex = canvasTex(512, 896, (g) => drawFlatChar(g, o));
    const mat = new THREE.MeshBasicMaterial({
      map: this.baseTex, transparent: true, alphaTest: 0.08, side: THREE.DoubleSide,
    });
    const plane = new THREE.Mesh(new THREE.PlaneGeometry(1.05, 1.84), mat);
    this.card = new THREE.Group();
    this.card.add(plane);
    // ekspresi: overlay kecil di area wajah (mata/mulut) — digambar ulang
    // per ekspresi; calm = transparan (wajah dasar sudah calm).
    this.exprCanvas = document.createElement("canvas");
    this.exprCanvas.width = 512; this.exprCanvas.height = 896;
    this.exprTex = new THREE.CanvasTexture(this.exprCanvas);
    this.exprTex.colorSpace = THREE.SRGBColorSpace;
    this.exprPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(1.05, 1.84),
      new THREE.MeshBasicMaterial({ map: this.exprTex, transparent: true, alphaTest: 0.08, depthWrite: false })
    );
    this.exprPlane.position.z = 0.01;
    this.card.add(this.exprPlane);
    const shadow = new THREE.Mesh(
      new THREE.PlaneGeometry(1.1, 1.1),
      new THREE.MeshBasicMaterial({ map: softShadowTexture(), transparent: true, opacity: 0.32, depthWrite: false })
    );
    shadow.rotation.x = -Math.PI / 2;
    shadow.position.y = -0.9;
    this.group.add(this.card, shadow);
    this.setExpr("calm");
  }

  faceCamera(cam: THREE.PerspectiveCamera) {
    this.card.quaternion.copy(cam.quaternion);
  }

  setExpr(expr: string) {
    if (expr === this.lastExpr) return;
    this.lastExpr = expr;
    const g = this.exprCanvas.getContext("2d")!;
    g.clearRect(0, 0, 512, 896);
    // Overlay menutupi area mata/mulut wajah dasar dengan ekspresi baru.
    // Geometri wajah Radio: mata (256±26, 277), mulut (256, 317).
    // Patch kulit #ffe2c2 menyatu dengan wajah (flat, tanpa outline).
    const patch = (x: number, y: number, w: number, h: number) => {
      g.fillStyle = SKIN_R;
      g.beginPath(); g.roundRect(x, y, w, h, 12); g.fill();
    };
    if (expr === "smile") {
      // grin Radio (toon.ts FACE.grin): mata tertutup melengkung + senyum
      // terbuka (mulut "D" merah + pita gigi putih di atas).
      // Patch mata y=267 (bukan 264): puncak garis bawah rambut y≈260-263,
      // patch yang naik ke sana mengecat kulit di atas rambut hitam.
      patch(214, 267, 60, 40); patch(278, 267, 60, 40); patch(212, 298, 88, 40);
      g.strokeStyle = INK_R; g.lineWidth = 5; g.lineCap = "round";
      for (const s of [-1, 1]) {
        const x = CX + s * EYE_DX;
        g.beginPath(); g.ellipse(x, 283, 16, 12, 0, (200 * Math.PI) / 180, (340 * Math.PI) / 180); g.stroke();
      }
      g.fillStyle = MOUTH_R;
      g.beginPath(); g.ellipse(CX, MOUTH_Y, 24, 16, 0, 0, Math.PI); g.fill();
      g.save();
      g.beginPath(); g.rect(232, MOUTH_Y, 48, 7); g.clip();
      g.fillStyle = "#ffffff";
      g.beginPath(); g.ellipse(CX, MOUTH_Y, 24, 16, 0, 0, Math.PI); g.fill();
      g.restore();
      g.strokeStyle = INK_R; g.lineWidth = 3.5;
      g.beginPath(); g.ellipse(CX, MOUTH_Y, 24, 16, 0, 0, Math.PI); g.stroke();
      if (this.opts.moustache) drawMoustache(g);
    } else if (expr === "sad") {
      // mata setengah tertutup + alis merosot ke dalam + mulut cemberut.
      // JANGAN patch alis dengan warna kulit (r7): alis dasar (y≈234)
      // duduk DI ATAS topi rambut (garis bawah rambut y≈260-268), jadi
      // patch kulit di sana mengecat pita terang di atas rambut hitam —
      // garis putih di dahi Warga1 (f30 r6). Alis baru digambar langsung
      // dengan tinta gelap; alis dasar yang tertutup rambut memang tidak
      // terlihat (sama seperti Radio: alis tertutup topi/caping).
      patch(214, 267, 60, 40); patch(278, 267, 60, 40); patch(212, 298, 88, 40);
      for (const s of [-1, 1]) {
        const x = CX + s * EYE_DX;
        g.fillStyle = INK_R;
        g.beginPath(); g.ellipse(x, 274, 12, 6, 0, 0, Math.PI); g.fill();
        g.strokeStyle = INK_R; g.lineWidth = 3;
        g.beginPath(); g.moveTo(x - 12, 279); g.lineTo(x + 12, 279); g.stroke();
        taperLine(g, x + s * 16, 232, x - s * 16, 242, 5, 3.5, INK_R); // alis sedih
      }
      g.strokeStyle = INK_R; g.lineWidth = 5; g.lineCap = "round";
      g.beginPath(); g.ellipse(CX, 322, 13, 7, 0, (200 * Math.PI) / 180, (340 * Math.PI) / 180); g.stroke();
      if (this.opts.moustache) drawMoustache(g);
    } else if (expr === "shock") {
      // shock Radio (toon.ts FACE.shock): mata melotot (putih + pupil) +
      // alis terangkat + mulut "O" merah.
      // JANGAN patch alis dengan warna kulit (r7, sama seperti "sad"):
      // patch kulit di atas topi rambut = garis putih di dahi.
      patch(214, 267, 60, 40); patch(278, 267, 60, 40); patch(212, 298, 88, 40);
      for (const s of [-1, 1]) {
        const x = CX + s * EYE_DX;
        g.fillStyle = "#ffffff";
        g.beginPath(); g.ellipse(x, EYE_Y, 22, 22, 0, 0, Math.PI * 2); g.fill();
        g.strokeStyle = INK_R; g.lineWidth = 5;
        g.beginPath(); g.ellipse(x, EYE_Y, 22, 22, 0, 0, Math.PI * 2); g.stroke();
        g.fillStyle = INK_R;
        g.beginPath(); g.arc(x - 3, 279, 6, 0, Math.PI * 2); g.fill();
        g.strokeStyle = INK_R; g.lineWidth = 4; g.lineCap = "round";
        g.beginPath(); g.ellipse(x, 225, 18, 6, 0, (200 * Math.PI) / 180, (340 * Math.PI) / 180); g.stroke();
      }
      g.fillStyle = MOUTH_R;
      g.beginPath(); g.ellipse(CX, 320, 18, 22, 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = INK_R; g.lineWidth = 5;
      g.beginPath(); g.ellipse(CX, 320, 18, 22, 0, 0, Math.PI * 2); g.stroke();
      if (this.opts.moustache) drawMoustache(g);
    }
    // "calm" = overlay kosong (wajah deadpan dasar tampak).
    this.exprTex.needsUpdate = true;
  }
}

// ---------------------------------------------------------------- builders
function rboxMesh(w: number, h: number, d: number, mat: THREE.Material, r = 0.05): THREE.Mesh {
  const rr = Math.max(0.004, Math.min(r, Math.min(w, h, d) * 0.45));
  return new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, rr), mat);
}
function boxWithEdges(w: number, h: number, d: number, mat: THREE.Material, r = 0.08): THREE.Group {
  const g = new THREE.Group();
  const o = Math.min(0.03, Math.min(w, h, d) * 0.22);
  const hull = new THREE.Mesh(
    new RoundedBoxGeometry(w + o * 2, h + o * 2, d + o * 2, 3, Math.max(0.004, Math.min(r + o, Math.min(w, h, d) * 0.45))),
    new THREE.MeshBasicMaterial({ color: 0x111111, side: THREE.BackSide })
  );
  const m = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.max(0.004, Math.min(r, Math.min(w, h, d) * 0.45))), mat);
  g.add(hull); g.add(m);
  return g;
}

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

function buildCloud(s: number): THREE.Group {
  const cl = new THREE.Group();
  for (const [ox, oy, oz, r] of [[0, 0, 0, 1], [-1.1, -0.15, 0.2, 0.7], [1.1, -0.1, -0.1, 0.75], [0.3, 0.35, 0, 0.65]] as const) {
    const b = new THREE.Mesh(new THREE.SphereGeometry(r * s, 16, 12), basic("#ffffff"));
    b.position.set(ox * s, oy * s, oz * s);
    b.scale.y = 0.45;
    cl.add(b);
  }
  return cl;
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
  ];
  for (const [x, z, r, h, c] of defs) {
    const m1 = new THREE.Mesh(domeGeo(r, h), std(c, 1));
    m1.scale.z = 0.8; m1.position.set(x, -0.4, z); g.add(m1);
  }
  return g;
}

// Bambu beruas: SATU batang meruncing kontinu (bukan segmen bertumpuk —
// DIAGNOSIS r5: segmen lama 1,7 m disusun ujung-ke-ujung TANPA tumpang
// tindih, tiap segmen miring sendiri (rotation.z acak ±0,03) — sambungan
// menekuk + membuka celah, batang tampak PATAH di tiap buku. Daun lama
// di topY-0,3 pada radius 0,35, miring menyamping — pucuk tampak melayang
// lepas dari batang. Perbaikan: satu silinder meruncing, cincin buku
// diskalakan ke radius batang di ketinggiannya (menempel rapat), daun
// berpangkal DI pucuk (leafTipGeo, pangkal y=0).
// Gradasi batang bambu (r7 — "tidak bergradasi"): warna vertex pada
// geometri batang BERSAMA (tetap 1 draw call via InstancedMesh).
// - Horizontal: sisi kena matahari (azimut matahari scene (6,8,6) -> 45°)
//   lebih terang, sisi berlawanan lebih gelap — stripe highlight halus.
// - Vertikal: pucuk lebih terang (cahaya menembus tajuk).
// Gradien dicat di ruang LOKAL geometri, jadi harus searah matahari dunia:
// yaw instance TIDAK dipakai (arah miring acak lewat leanX/leanZ saja);
// kalau tidak, highlight tiap batang menunjuk arah acak.
const SUN_AZ = Math.PI / 4;
function paintCulmGradient(geo: THREE.BufferGeometry): void {
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const th = Math.atan2(z, x);
    const sun = Math.pow(Math.max(0, Math.cos(th - SUN_AZ)), 1.3);
    const v = Math.min(1, Math.max(0, y)); // geometri ditranslasi: y 0..1
    const b = (0.68 + 0.32 * sun) * (0.9 + 0.1 * v);
    colors[i * 3] = b; colors[i * 3 + 1] = b; colors[i * 3 + 2] = b;
  }
  geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
}
const culmGeoShared = new THREE.CylinderGeometry(0.055, 0.105, 1, 16).translate(0, 0.5, 0);
paintCulmGradient(culmGeoShared);
// Geometri/material dibagi (shared) supaya rumpun tetap ringan.
const BAMBOO = {
  // silinder meruncing SATU potong, pangkal di y=0 (skala Y = tinggi total)
  culmGeo: culmGeoShared,
  ringGeo: new THREE.TorusGeometry(0.1, 0.022, 8, 14),
  leafGeo: new THREE.PlaneGeometry(0.14, 1.3),
  // daun pucuk: pangkal di y=0 supaya tumbuh DARI ujung batang
  leafTipGeo: new THREE.PlaneGeometry(0.16, 1.25).translate(0, 0.6, 0),
  culmMat: new THREE.MeshStandardMaterial({ color: 0x7fb03a, roughness: 0.9, vertexColors: true }),
  culmMat2: new THREE.MeshStandardMaterial({ color: 0x6a9a2a, roughness: 0.9, vertexColors: true }),
  ringMat: new THREE.MeshStandardMaterial({ color: 0x4a7a1e, roughness: 0.9 }),
  leafMat: new THREE.MeshStandardMaterial({ color: 0x4e8c23, roughness: 1, side: THREE.DoubleSide }),
  leafMat2: new THREE.MeshStandardMaterial({ color: 0x69a32f, roughness: 1, side: THREE.DoubleSide }),
};
function buildBambooCulm(heightSegs: number): THREE.Group {
  const g = new THREE.Group();
  const totalH = heightSegs * 1.7;
  // SATU batang meruncing kontinu — tanpa sambungan, tanpa celah
  const culm = new THREE.Mesh(BAMBOO.culmGeo, rnd() > 0.5 ? BAMBOO.culmMat : BAMBOO.culmMat2);
  culm.scale.y = totalH;
  g.add(culm);
  // cincin buku di tiap bekas sambungan, menempel rapat (batang meruncing
  // 0,105 -> 0,055 dari pangkal ke pucuk)
  for (let i = 1; i < heightSegs; i++) {
    const y = i * 1.7;
    const ring = new THREE.Mesh(BAMBOO.ringGeo, BAMBOO.ringMat);
    ring.rotation.x = Math.PI / 2;
    ring.scale.setScalar((0.105 - 0.05 * (y / totalH)) / 0.1);
    ring.position.y = y;
    g.add(ring);
  }
  // daun tumbuh DARI pucuk: pangkal daun di ujung batang, miring keluar.
  // Tunas muda (1 ruas): daun diperkecil + lebih mendatar supaya tidak
  // menjulang menutupi wajah karakter (regresi r5 f1950: daun pucuk besar
  // menyilang wajah Warti/Wiryo).
  const leafScale = heightSegs === 1 ? 0.5 : 1;
  const tilt0 = heightSegs === 1 ? 0.95 : 0.55;
  for (let i = 0; i < 4; i++) {
    const leaf = new THREE.Mesh(BAMBOO.leafTipGeo, i % 2 ? BAMBOO.leafMat : BAMBOO.leafMat2);
    const a = (i / 4) * Math.PI * 2 + rnd() * 0.6;
    leaf.position.y = totalH - 0.05;
    leaf.rotation.order = "YXZ";
    leaf.rotation.y = a;
    leaf.rotation.x = tilt0 + rnd() * 0.45;
    leaf.scale.setScalar(leafScale);
    g.add(leaf);
  }
  return g;
}

// ---------------------------------------------------------------- dunia
export class MataAirWorld {
  root = new THREE.Group();
  background = new THREE.Color(0x7cc4f2);
  private aku: FlatChar;
  private wiryo: FlatChar;
  private darso: FlatChar;
  private warti: FlatChar;
  private warga1: FlatChar;
  private warga2: FlatChar;
  private hemi: THREE.HemisphereLight;
  private sun: THREE.DirectionalLight;
  private amb: THREE.AmbientLight;
  private skyDome: THREE.Mesh;
  private skyDay: THREE.CanvasTexture;
  private skyGolden: THREE.CanvasTexture;
  private skyFlash: THREE.CanvasTexture;
  private water: THREE.Mesh;
  private waterMat: THREE.MeshStandardMaterial;
  private ripples: THREE.Mesh[] = [];
  private fishes: THREE.Group[] = [];
  private fishPhase: number[] = [];
  private bubbles: THREE.Mesh[] = [];
  private leaves: THREE.Mesh[] = [];
  private shafts: THREE.Mesh[] = [];
  private buckets: THREE.Group;
  private pumpRig: THREE.Group;
  private seedling: THREE.Group;
  private watering: THREE.Group;
  private youngShoots: THREE.Group;
  private grassMat: THREE.MeshStandardMaterial;
  private roofMat: THREE.MeshStandardMaterial;
  private plankMat: THREE.MeshStandardMaterial;
  private wallMat: THREE.MeshStandardMaterial;
  private wallMatWhite: THREE.MeshStandardMaterial;
  private envDayRT: THREE.WebGLRenderTarget | null = null;
  private envFireRT: THREE.WebGLRenderTarget | null = null;
  private envLoaded = false;
  private scene: THREE.Scene | null = null;
  private clouds: THREE.Group[] = [];

  constructor() {
    const root = this.root;
    this.hemi = new THREE.HemisphereLight(0xf2f8ff, 0xa8a080, 1.1);
    this.sun = new THREE.DirectionalLight(0xfff2d0, 2.0);
    this.sun.position.set(6, 8, 6);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    this.sun.shadow.camera.left = -20;
    this.sun.shadow.camera.right = 20;
    this.sun.shadow.camera.top = 20;
    this.sun.shadow.camera.bottom = -20;
    this.sun.shadow.camera.near = 0.5;
    this.sun.shadow.camera.far = 40;
    this.sun.shadow.bias = -0.0004;
    this.sun.shadow.normalBias = 0.02;
    this.amb = new THREE.AmbientLight(0x9ab0c0, 0.55);
    root.add(this.hemi, this.sun, this.amb);

    this.skyDay = skyCanvasFire();
    this.skyGolden = skyCanvasGolden();
    this.skyFlash = skyCanvasFlashback();
    this.skyDome = new THREE.Mesh(
      new THREE.SphereGeometry(60, 24, 16),
      new THREE.MeshBasicMaterial({ map: this.skyDay, side: THREE.BackSide, fog: false })
    );
    root.add(this.skyDome);

    // --- tanah: desa kering datar (retak) + lereng miring ---
    // SATU hamparan seragam (r5): bidang diperbesar jauh sampai tepinya
    // keluar frame — r3 bidang 44x14/44x26 berakhir di dalam frame.
    this.grassMat = new THREE.MeshStandardMaterial({ map: crackedCanvas(), roughness: 1 });
    const dryTex = this.grassMat.map!;
    dryTex.wrapS = dryTex.wrapT = THREE.RepeatWrapping; dryTex.repeat.set(16, 9);
    const dryGeo = new THREE.PlaneGeometry(90, 30);
    dryGeo.setAttribute("uv2", dryGeo.attributes.uv);
    const dry = new THREE.Mesh(dryGeo, this.grassMat);
    dry.rotation.x = -Math.PI / 2; dry.position.set(0, 0.01, 6); dry.receiveShadow = true; root.add(dry);

    const slopeMat = new THREE.MeshStandardMaterial({ map: slopeCanvas(), roughness: 1 });
    const slopeTex = slopeMat.map!;
    slopeTex.wrapS = slopeTex.wrapT = THREE.RepeatWrapping; slopeTex.repeat.set(20, 8);
    const slopeGeo = new THREE.PlaneGeometry(90, 34);
    slopeGeo.setAttribute("uv2", slopeGeo.attributes.uv);
    const slope = new THREE.Mesh(slopeGeo, slopeMat);
    // bidang miring: tepi selatan (z=1, y≈-0,96, tersembunyi DI BAWAH tanah
    // kering) — tepi utara (z=-33, y≈9,9, di balik pegunungan)
    slope.rotation.x = -Math.PI / 2 + Math.atan(SLOPE);
    slope.position.set(0, 4.48, -16);
    slope.receiveShadow = true; root.add(slope);

    // jejak tanah setapak (r5: BUKAN persegi panjang — pita bergelombang
    // bertepi lunak via alpha, warna keluarga tanah kering yang sama;
    // ujung memudar. Bayangan dimatikan setelah traverse di akhir ctor.)
    const pathMat = new THREE.MeshStandardMaterial({ map: dirtPathCanvas(), transparent: true, alphaTest: 0.4, roughness: 1 });
    const path = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 16), pathMat);
    path.rotation.x = -Math.PI / 2 + Math.atan(SLOPE);
    path.position.set(0, groundY(-10) + 0.06, -10);
    root.add(path);

    this.wallMat = new THREE.MeshStandardMaterial({ map: plasterCanvas(), color: 0xf5d6aa, roughness: 1 });
    this.wallMatWhite = new THREE.MeshStandardMaterial({ map: plasterCanvas(), color: 0xfff6e0, roughness: 1 });
    this.roofMat = new THREE.MeshStandardMaterial({ map: roofCanvas(), roughness: 0.95 });
    this.plankMat = new THREE.MeshStandardMaterial({ map: planksCanvas(), roughness: 1 });

    // rumah kampung (3): atap terakota, dinding krem
    const h1 = buildHouse(this.roofMat, this.wallMat);
    h1.position.set(-7, 0, 2); h1.rotation.y = 0.4; root.add(h1);
    const h2 = buildHouse(this.roofMat, this.wallMatWhite);
    h2.position.set(6, 0, 3); h2.rotation.y = -0.5; root.add(h2);
    const h3 = buildHouse(this.roofMat, this.wallMat);
    h3.position.set(-9, 0, 7); h3.rotation.y = 0.9; h3.scale.setScalar(0.9); root.add(h3);
    root.add(buildMountainRange());
    for (const [x, y, z, s] of [[-8, 13, -18, 1.2], [5, 14, -19, 1.5], [11, 12, -17, 1.0], [-16, 12.5, -22, 1.3]] as const) {
      const cloud = buildCloud(s);
      cloud.position.set(x, y, z);
      this.clouds.push(cloud);
      root.add(cloud);
    }

    // --- sumur kering (desa): cincin batu + atap kecil + lubang gelap ---
    const well = new THREE.Group();
    const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.0, 0.9, 16, 1, true), std(0x9a938a, 1));
    ring.position.y = 0.45; well.add(ring);
    const hole = new THREE.Mesh(new THREE.CircleGeometry(0.85, 20), basic(0x14100c));
    hole.rotation.x = -Math.PI / 2; hole.position.y = 0.88; well.add(hole);
    for (const s of [-1, 1]) {
      const post = rboxMesh(0.12, 1.6, 0.12, this.plankMat, 0.03);
      post.position.set(s * 0.8, 0.8, 0); well.add(post);
    }
    const wRoof = rboxMesh(2.2, 0.1, 1.2, this.roofMat, 0.04);
    wRoof.position.y = 1.7; wRoof.rotation.z = 0.12; well.add(wRoof);
    const bucketRope = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.7, 6), std(0x3a2a1a, 1));
    bucketRope.position.y = 1.25; well.add(bucketRope);
    well.position.set(-3, 0, 1);
    root.add(well);

    // --- rumpun bambu (r5: ~90 rumpun x 3-5 batang bergerombol — r3 hanya
    // 36 rumpun x 1 batang, tampak segelintir batang tipis berjauhan.
    // InstancedMesh: 300+ batang + cincin + daun tetap 3 draw call.)
    {
      // koridor pandang one-take (38-61 dtk): kamera menyusuri x -2..0,2
      // dari z 11 ke -15,5 — rumpun di koridor ini menabrak jalur kamera
      const camPath: [number, number][] = [[0, 11], [0, 4], [-2, -4], [0.2, -9.5], [-0.5, -11.5], [-1.5, -11], [-2, -12.5], [-2, -15.5], [-2, -14.5], [-2, -4]];
      const distToPath = (x: number, z: number): number => {
        let d = 1e9;
        for (let i = 0; i < camPath.length - 1; i++) {
          const [ax, az] = camPath[i]; const [bx, bz] = camPath[i + 1];
          const dx = bx - ax, dz = bz - az;
          const len2 = dx * dx + dz * dz;
          const t = len2 > 0 ? clamp01(((x - ax) * dx + (z - az) * dz) / len2) : 0;
          d = Math.min(d, Math.hypot(x - (ax + t * dx), z - (az + t * dz)));
        }
        return d;
      };
      const spots: [number, number][] = [];
      const trySpots = (target: number, tries: number, xLo: number, xHi: number, zLo: number, zHi: number, minD: number) => {
        for (let i = 0; i < tries && spots.length < target; i++) {
          const x = xLo + rnd() * (xHi - xLo);
          const z = zLo + rnd() * (zHi - zLo);
          // jaga jalan setapak (x -1..1) dan kolam (pusat -2,-16 r 3,8) kosong,
          // serta area Darso/pompa (1.5,-13) & (3,-14) supaya batang tidak
          // menutupi Darso dari kamera diagonal beat 3 (cacat f600 r1)
          if (Math.abs(x) < 1.4 && z > -17) continue;
          if (Math.hypot(x - POOL.x, z - POOL.z) < 4.0) continue;
          if (Math.hypot(x - 1.5, z + 13) < 1.6) continue;
          if (Math.hypot(x - 3.0, z + 14) < 1.6) continue;
          // koridor pandang ke Darso/pompa (x 0,5..4,5, z -9,5..-14,5):
          // batang di koridor ini menutupi Darso dari kamera beat 3 (cacat f600 r3)
          if (x > 0.5 && x < 4.5 && z > -14.5 && z < -9.5) continue;
          if (distToPath(x, z) < 1.6) continue; // jalur kamera one-take
          if (spots.some(([sx, sz]) => Math.hypot(x - sx, z - sz) < minD)) continue;
          spots.push([x, z]);
        }
      };
      trySpots(70, 900, -8, 8, -22, -10, 1.05); // pita utama
      trySpots(95, 1400, -10, 10, -27, -22, 0.9); // pita latar, lebih rapat
      type CulmSpec = { x: number; z: number; leanX: number; leanZ: number; h: number; r: number; mat: number };
      const culms: CulmSpec[] = [];
      for (const [cx, cz] of spots) {
        const n = 3 + Math.floor(rnd() * 3); // 3-5 batang per rumpun
        for (let k = 0; k < n; k++) {
          const a = rnd() * Math.PI * 2;
          const rr = rnd() * 0.35;
          culms.push({
            x: cx + Math.cos(a) * rr,
            z: cz + Math.sin(a) * rr,
            // arah miring acak lewat leanX/leanZ (BUKAN yaw): yaw memutar
            // gradien vertex mengelilingi batang sehingga highlight tiap
            // batang menunjuk arah acak. Jumlah panggilan rnd() sama
            // seperti sebelumnya supaya aliran PRNG tidak bergeser.
            leanX: (rnd() - 0.5) * 0.08,
            leanZ: (rnd() - 0.5) * 0.08,
            h: (3 + Math.floor(rnd() * 3)) * 1.7, // 5,1-8,5
            r: 0.9 + rnd() * 0.25,
            mat: Math.floor(rnd() * 5),
          });
        }
      }
      // variasi hue antar batang (r7): 5 hijau dari terang ke dalam
      const culmCols = [0x8ab84a, 0x7fb03a, 0x74a832, 0x6a9a2a, 0x5c8a24];
      const leafCols = [0x4e8c23, 0x69a32f];
      const culmInst = new THREE.InstancedMesh(
        BAMBOO.culmGeo,
        new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, vertexColors: true }),
        culms.length
      );
      const ringCount = culms.reduce((s, c) => s + Math.floor(c.h / 1.7) - 1, 0);
      const ringInst = new THREE.InstancedMesh(BAMBOO.ringGeo, BAMBOO.ringMat, ringCount);
      // pita terang tepat DI BAWAH tiap buku (r7): ruas lebih terang di
      // bawah buku, lebih dalam di tengah ruas — gradasi vertikal per ruas.
      // Menempel di batang (radius batang di ketinggian itu + 0,005).
      const collarGeo = new THREE.CylinderGeometry(1, 1, 1, 12, 1, true);
      const collarInst = new THREE.InstancedMesh(
        collarGeo,
        new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 }),
        ringCount
      );
      const collarCols = [0xa8cf6a, 0x9cc45c, 0xb5d97a];
      const leafInst = new THREE.InstancedMesh(
        BAMBOO.leafTipGeo,
        new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, side: THREE.DoubleSide }),
        culms.length * 3
      );
      const m4 = new THREE.Matrix4();
      const c4 = new THREE.Color();
      let ri = 0; let li = 0; let ci = 0;
      culms.forEach((c, idx) => {
        const baseY = groundY(c.z);
        const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(c.leanX, 0, c.leanZ));
        // batang: satu silinder meruncing kontinu
        m4.compose(new THREE.Vector3(c.x, baseY, c.z), q, new THREE.Vector3(c.r, c.h, c.r));
        culmInst.setMatrixAt(idx, m4);
        culmInst.setColorAt(idx, c4.setHex(culmCols[c.mat]));
        // cincin buku menempel rapat (radius batang di ketinggian itu)
        const segs = Math.floor(c.h / 1.7);
        for (let i = 1; i < segs; i++) {
          const y = i * 1.7;
          const rp = new THREE.Vector3(0, y, 0).applyQuaternion(q);
          const rq = q.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0)));
          const rs = ((0.105 - 0.05 * (y / c.h)) * c.r) / 0.1;
          m4.compose(new THREE.Vector3(c.x + rp.x, baseY + rp.y, c.z + rp.z), rq, new THREE.Vector3(rs, rs, rs));
          ringInst.setMatrixAt(ri++, m4);
          // pita terang 0,16 m tepat di bawah buku (pusat y-0,10)
          const cp = new THREE.Vector3(0, y - 0.1, 0).applyQuaternion(q);
          const cr = (0.105 - 0.05 * (y / c.h)) * c.r + 0.005;
          m4.compose(new THREE.Vector3(c.x + cp.x, baseY + cp.y, c.z + cp.z), q, new THREE.Vector3(cr, 0.16, cr));
          collarInst.setMatrixAt(ci, m4);
          collarInst.setColorAt(ci, c4.setHex(collarCols[ci % collarCols.length]));
          ci++;
        }
        // daun tumbuh DARI pucuk
        for (let k = 0; k < 3; k++) {
          const a = (k / 3) * Math.PI * 2 + idx * 0.7 + rnd() * 0.5;
          const tp = new THREE.Vector3(0, c.h - 0.05, 0).applyQuaternion(q);
          const le = new THREE.Euler(0.55 + rnd() * 0.45, a, 0, "YXZ");
          m4.compose(
            new THREE.Vector3(c.x + tp.x, baseY + tp.y, c.z + tp.z),
            new THREE.Quaternion().setFromEuler(le),
            new THREE.Vector3(1, 1, 1)
          );
          leafInst.setMatrixAt(li, m4);
          leafInst.setColorAt(li, c4.setHex(leafCols[(idx + k) % 2]));
          li++;
        }
      });
      culmInst.instanceMatrix.needsUpdate = true;
      if (culmInst.instanceColor) culmInst.instanceColor.needsUpdate = true;
      ringInst.instanceMatrix.needsUpdate = true;
      collarInst.instanceMatrix.needsUpdate = true;
      if (collarInst.instanceColor) collarInst.instanceColor.needsUpdate = true;
      leafInst.instanceMatrix.needsUpdate = true;
      if (leafInst.instanceColor) leafInst.instanceColor.needsUpdate = true;
      root.add(culmInst, ringInst, leafInst, collarInst);
    }

    // --- kolam mata air: dasar batu + air jernih + ikan + riak + daun + cahaya ---
    const poolBase = new THREE.Mesh(
      new THREE.CircleGeometry(POOL.r, 32),
      new THREE.MeshStandardMaterial({ color: 0x8a7a5a, roughness: 1 })
    );
    poolBase.rotation.x = -Math.PI / 2;
    poolBase.position.set(POOL.x, POOL.waterY - 0.35, POOL.z);
    root.add(poolBase);
    // batu tepi kolam — kecil (r1: batu raksasa menutupi karakter + ikan)
    for (let i = 0; i < 14; i++) {
      const a = (i / 14) * Math.PI * 2;
      const rock = new THREE.Mesh(
        new THREE.SphereGeometry(0.22 + rnd() * 0.15, 10, 8),
        std(rnd() > 0.5 ? 0x8a8a8a : 0x6a6a6a, 1)
      );
      rock.position.set(POOL.x + Math.cos(a) * (POOL.r + 0.1), POOL.waterY - 0.12, POOL.z + Math.sin(a) * (POOL.r + 0.1));
      rock.scale.y = 0.5;
      root.add(rock);
    }
    this.waterMat = new THREE.MeshStandardMaterial({
      color: 0x35a0d8, transparent: true, opacity: 0.45, roughness: 0.15, metalness: 0,
      side: THREE.DoubleSide, // dari bawah air, permukaan terlihat biru (r4: f1740 tanpa ini langit cokelat)
    });
    this.water = new THREE.Mesh(new THREE.CircleGeometry(POOL.r, 32), this.waterMat);
    this.water.rotation.x = -Math.PI / 2;
    this.water.position.set(POOL.x, POOL.waterY, POOL.z);
    root.add(this.water);
    // riak: 3 cincin yang mengembang
    for (let i = 0; i < 3; i++) {
      const ring = new THREE.Mesh(
        new THREE.RingGeometry(0.9, 1.0, 32),
        new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.5, side: THREE.DoubleSide, depthWrite: false })
      );
      ring.rotation.x = -Math.PI / 2;
      ring.position.set(POOL.x, POOL.waterY + 0.02, POOL.z);
      this.ripples.push(ring);
      root.add(ring);
    }
    // ikan: 5 ekor (badan oranye/putih + ekor), berenang melingkar —
    // diperbesar (r3: ikan r1/r2 terlalu kecil dari atas air)
    const fishCols = [0xe67e22, 0xf5f5f0, 0xe67e22, 0xd86a2a, 0xf5f5f0];
    for (let i = 0; i < 5; i++) {
      const fish = new THREE.Group();
      const body = new THREE.Mesh(new THREE.SphereGeometry(0.28, 12, 10), std(fishCols[i], 0.7));
      body.scale.set(1.6, 0.55, 0.55);
      fish.add(body);
      const tail = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.38, 4), std(fishCols[i], 0.7));
      tail.rotation.z = Math.PI / 2;
      tail.position.x = -0.42;
      tail.scale.set(1, 1, 0.4);
      fish.add(tail);
      const eye = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), basic(0x141414));
      eye.position.set(0.22, 0.05, 0.12);
      fish.add(eye);
      this.fishes.push(fish);
      this.fishPhase.push((i / 5) * Math.PI * 2);
      root.add(fish);
    }
    // daun mengambang di permukaan
    for (let i = 0; i < 6; i++) {
      const leaf = new THREE.Mesh(
        new THREE.CircleGeometry(0.16 + rnd() * 0.1, 10),
        new THREE.MeshStandardMaterial({ color: 0x4e8c23, roughness: 1, side: THREE.DoubleSide })
      );
      leaf.rotation.x = -Math.PI / 2;
      leaf.scale.set(1, 0.6, 1);
      const a = rnd() * Math.PI * 2, r = 0.6 + rnd() * 2.0;
      leaf.position.set(POOL.x + Math.cos(a) * r, POOL.waterY + 0.03, POOL.z + Math.sin(a) * r);
      this.leaves.push(leaf);
      root.add(leaf);
    }
    // gelembung (naik di dalam air)
    for (let i = 0; i < 8; i++) {
      const b = new THREE.Mesh(
        new THREE.SphereGeometry(0.05 + rnd() * 0.04, 8, 6),
        new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.7 })
      );
      this.bubbles.push(b);
      root.add(b);
    }
    // cahaya menembus air: 3 bidang tembus pandang miring (kecil — r1:
    // bidang besar jadi segitiga raksasa saat kamera dekat kolam)
    for (let i = 0; i < 3; i++) {
      const shaft = new THREE.Mesh(
        new THREE.PlaneGeometry(0.5, 1.6),
        new THREE.MeshBasicMaterial({ color: 0xfff3b0, transparent: true, opacity: 0.12, side: THREE.DoubleSide, depthWrite: false })
      );
      shaft.position.set(POOL.x - 0.8 + i * 0.8, POOL.waterY - 0.4, POOL.z + 0.3);
      shaft.rotation.set(0.3, 0.2 * i, 0.35);
      this.shafts.push(shaft);
      root.add(shaft);
    }

    // --- pompa + tangki Darso (di tepi kolam) ---
    this.pumpRig = new THREE.Group();
    const tank = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 1.6, 16), std(0x5a7a9a, 0.6));
    tank.rotation.z = Math.PI / 2;
    tank.position.set(0, 0.7, 0);
    this.pumpRig.add(tank);
    for (const s of [-1, 1]) {
      const leg = rboxMesh(0.1, 0.5, 0.1, std(0x3a3a3a, 0.9), 0.03);
      leg.position.set(s * 0.5, 0.25, 0);
      this.pumpRig.add(leg);
    }
    const pump = boxWithEdges(0.5, 0.45, 0.4, std(0xd83a2a, 0.8), 0.05);
    pump.position.set(-1.1, 0.35, 0.3);
    this.pumpRig.add(pump);
    const hose = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.9, 8), std(0x2a2a2a, 0.9));
    hose.rotation.z = 1.25;
    hose.position.set(-1.15, 0.12, -0.5);
    this.pumpRig.add(hose);
    this.pumpRig.position.set(3.0, groundY(-14), -14);
    root.add(this.pumpRig);

    // --- 2 ember Wiryo ---
    this.buckets = new THREE.Group();
    for (const s of [-1, 1]) {
      const b = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.12, 0.28, 12, 1, true), std(0x8a8a8a, 0.7));
      b.position.set(s * 0.45, 0.14, 0.35);
      this.buckets.add(b);
      const wtr = new THREE.Mesh(new THREE.CircleGeometry(0.14, 12), basic(0x35a0d8));
      wtr.rotation.x = -Math.PI / 2;
      wtr.position.set(s * 0.45, 0.26, 0.35);
      this.buckets.add(wtr);
    }
    root.add(this.buckets);

    // --- bibit bambu (Darso, beat 8): pot terakota + 3 batang muda
    // (r3: bibit r1/r2 batang tipis hijau-di-atas-hijau, tak terbaca —
    // pot cokelat + batang lebih tebal jadi jangkar visual)
    this.seedling = new THREE.Group();
    const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.22, 0.34, 14), std(0xc0392b, 0.9));
    pot.position.y = 0.17;
    this.seedling.add(pot);
    for (let i = 0; i < 3; i++) {
      const shoot = new THREE.Mesh(
        new THREE.CylinderGeometry(0.07, 0.09, 1.5, 8),
        i % 2 ? BAMBOO.culmMat : BAMBOO.culmMat2
      );
      shoot.position.set(-0.12 + i * 0.12, 0.95, (i - 1) * 0.08);
      shoot.rotation.z = (i - 1) * 0.12;
      this.seedling.add(shoot);
      const leaf = new THREE.Mesh(BAMBOO.leafGeo, BAMBOO.leafMat);
      leaf.position.set(-0.12 + i * 0.12, 1.65, (i - 1) * 0.08);
      leaf.rotation.set(0.8, i * 1.1, 0.4);
      this.seedling.add(leaf);
    }
    root.add(this.seedling);
    this.youngShoots = new THREE.Group();
    for (let i = 0; i < 8; i++) {
      const shoot = buildBambooCulm(1);
      shoot.scale.setScalar(0.45 + rnd() * 0.2);
      shoot.position.set(-2.5 + i * 0.7, groundY(-11.5), -11.5 + (rnd() - 0.5) * 1.2);
      this.youngShoots.add(shoot);
    }
    root.add(this.youngShoots);

    // --- siraman air Wiryo (busur partikel biru, beat 5) ---
    this.watering = new THREE.Group();
    for (let i = 0; i < 12; i++) {
      const drop = new THREE.Mesh(
        new THREE.SphereGeometry(0.05, 8, 6),
        new THREE.MeshBasicMaterial({ color: 0x6ec8f0, transparent: true, opacity: 0.9 })
      );
      this.watering.add(drop);
    }
    root.add(this.watering);

    // --- rumput helai individu (r5: helai MERUNCING + berumpun, 2250 helai —
    // r3 bidang persegi panjang tipis 420 helai, terbaca seperti batang
    // korek api / balok) + semak foreground ---
    const bladeGeo = new THREE.PlaneGeometry(0.09, 0.5, 1, 3);
    {
      // runcingkan ujung + lengkung halus, pangkal tetap di y=0
      const p = bladeGeo.attributes.position;
      for (let i = 0; i < p.count; i++) {
        const y = p.getY(i) + 0.25; // 0 pangkal .. 0,5 ujung
        const t = y / 0.5;
        p.setX(i, p.getX(i) * (1 - t * 0.95));
        p.setZ(i, t * t * 0.07);
      }
      bladeGeo.computeVertexNormals();
    }
    bladeGeo.translate(0, 0.25, 0);
    const bladeMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, side: THREE.DoubleSide });
    const bladeSpots: [number, number, number][] = []; // [x, z, skala dasar]
    // rumpun kecil 3-5 helai di sekitar satu titik
    for (let i = 0; i < 2600 && bladeSpots.length < 2100; i++) {
      const cx = (rnd() - 0.5) * 36;
      const cz = (rnd() - 0.5) * 30 - 4;
      if (Math.hypot(cx - POOL.x, cz - POOL.z) < POOL.r + 0.3) continue;
      if (Math.abs(cx) < 1.2 && cz < -2 && cz > -17) continue; // jalan setapak
      const n = 3 + Math.floor(rnd() * 3);
      for (let k = 0; k < n && bladeSpots.length < 2100; k++) {
        bladeSpots.push([cx + (rnd() - 0.5) * 0.36, cz + (rnd() - 0.5) * 0.36, 1]);
      }
    }
    // pita transisi kering->lereng (z -3,5..-0,5): rumput rapat + tinggi
    // memecah garis lurus pertemuan dua bidang tanah
    for (let i = 0; i < 600 && bladeSpots.length < 2250; i++) {
      const cx = (rnd() - 0.5) * 32;
      const cz = -3.5 + rnd() * 3;
      if (Math.abs(cx) < 1.2) continue; // jalan setapak
      bladeSpots.push([cx, cz, 1.35]);
    }
    const inst = new THREE.InstancedMesh(bladeGeo, bladeMat, bladeSpots.length);
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const e = new THREE.Euler();
    const sc = new THREE.Vector3();
    const pos = new THREE.Vector3();
    const col = new THREE.Color();
    const greens = [0x5e8c23, 0x6a9a2a, 0x54801e, 0x79b83a, 0x8cc24a, 0x8aa832, 0x9a9a3a];
    bladeSpots.forEach(([x, z, sh], idx) => {
      e.set((rnd() - 0.5) * 0.5, rnd() * Math.PI, (rnd() - 0.5) * 0.5);
      q.setFromEuler(e);
      const s = (0.7 + rnd() * 0.8) * sh;
      sc.set(s, s * (0.9 + rnd() * 0.4), s);
      pos.set(x, groundY(z), z);
      m.compose(pos, q, sc);
      inst.setMatrixAt(idx, m);
      col.setHex(greens[Math.floor(rnd() * greens.length)]);
      inst.setColorAt(idx, col);
    });
    inst.instanceMatrix.needsUpdate = true;
    if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
    root.add(inst);
    // semak bulat foreground (sepertiga bawah selalu terisi) + 3 semak di
    // garis pertemuan tanah kering/lereng (memecah garis lurusnya)
    for (const [x, z, r] of [[-6, 6.5, 0.9], [5, 7, 1.0], [8, 2, 0.8], [-10, 4, 0.9], [2, 8.5, 1.0], [-12, -3, 0.9], [7, -3.5, 0.9], [-4, -3, 0.8]] as const) {
      const bush = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 10), std(0x4e8c23, 1));
      bush.position.set(x, groundY(z) + r * 0.55, z);
      bush.scale.y = 0.75;
      root.add(bush);
    }
    // pohon kanopi bulat (latar, jauh dari jalur kamera)
    for (const [x, z, h, r] of [[-13, -3, 2.6, 1.5], [14, 5, 2.8, 1.6], [-14, 8, 2.4, 1.3]] as const) {
      const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.2, h, 10), std(0x7a5230, 1));
      trunk.position.set(x, groundY(z) + h / 2, z);
      root.add(trunk);
      const can = new THREE.Mesh(new THREE.SphereGeometry(r, 18, 12), std(0x5e8c23, 1));
      can.position.set(x, groundY(z) + h + 0.7, z);
      can.scale.y = 0.85;
      root.add(can);
    }

    // --- karakter FLAT ---
    this.aku = new FlatChar({ shirt: "#15803d", pants: "#1e3a5f", hat: "caping", hair: "dark" });
    this.wiryo = new FlatChar({ shirt: "#8a6a42", pants: "#5d4126", hat: "caping", hair: "white", moustache: true });
    this.darso = new FlatChar({ shirt: "#a08050", pants: "#3a3a3a", hat: "peci", hair: "none", moustache: true });
    this.warti = new FlatChar({ shirt: "#7a4a9a", pants: "#5a3a6a", kerudung: "#7a4a9a", hair: "none" });
    this.warga1 = new FlatChar({ shirt: "#c0392b", pants: "#3a3a3a", hair: "dark" });
    this.warga2 = new FlatChar({ shirt: "#2f6a8a", pants: "#2a2a2e", hat: "caping", hair: "dark" });
    root.add(this.aku.group, this.wiryo.group, this.darso.group,
      this.warti.group, this.warga1.group, this.warga2.group);

    root.traverse((o) => {
      if (!(o instanceof THREE.Mesh)) return;
      const mat = o.material as THREE.Material;
      if (mat instanceof THREE.MeshBasicMaterial) {
        o.castShadow = false; o.receiveShadow = false; return;
      }
      o.castShadow = true; o.receiveShadow = true;
    });
    // jejak setapak ber-alpha: jangan melempar bayangan persegi panjang
    path.castShadow = false;
  }

  private charByKey(key: string): FlatChar | null {
    switch (key) {
      case "aku": return this.aku;
      case "wiryo": return this.wiryo;
      case "darso": return this.darso;
      case "warti": return this.warti;
      case "warga1": return this.warga1;
      case "warga2": return this.warga2;
      default: return null;
    }
  }

  setScene(scene: THREE.Scene) { this.scene = scene; }

  // Muat tekstur PBR Poly Haven — NAMA FILE SAMA seperti world.ts
  // AngkotRoblox (leafy_grass, brick_pavement_02, clay/grey roof,
  // brown_planks_05, clay_plaster). Semua opsional: gagal = fallback.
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
    applyPBR(this.grassMat, { diff: grassD, nor: grassN, rough: grassR, ao: grassA }, 8, 4, 0.9);
    this.roofMat.color.set(0xffffff);
    applyPBR(this.roofMat, { diff: roofD, nor: roofN, rough: roofR, ao: roofA }, 2, 2, 0.7);
    applyPBR(this.plankMat, { diff: plankD, nor: plankN, rough: plankR }, 1, 1, 0.6);
    applyPBR(this.wallMat, { diff: plasterD, nor: plasterN, rough: plasterR }, 2, 1, 0.5);
    applyPBR(this.wallMatWhite, { diff: plasterD, nor: plasterN, rough: plasterR }, 2, 1, 0.5);
  }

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

  private setLight(mode: "siang" | "golden" | "flashback") {
    const setEnv = (rt: THREE.WebGLRenderTarget | null, intensity: number) => {
      if (!this.scene) return;
      this.scene.environment = rt ? rt.texture : null;
      const s = this.scene as THREE.Scene & { environmentIntensity?: number };
      if ("environmentIntensity" in s) s.environmentIntensity = intensity;
    };
    if (mode === "golden") {
      this.background.set(0xffd9a0);
      this.hemi.color.set(0xffd9a0); this.hemi.groundColor.set(0x6a4a30); this.hemi.intensity = 0.9;
      this.sun.color.set(0xff9a3a); this.sun.intensity = 1.6;
      this.sun.position.set(10, 3, 4);
      this.amb.color.set(0x8a5a40); this.amb.intensity = 0.6;
      (this.skyDome.material as THREE.MeshBasicMaterial).map = this.skyGolden;
      if (this.scene) this.scene.fog = new THREE.Fog(0xffd9a0, 18, 62);
      setEnv(this.envFireRT, 0.3);
    } else if (mode === "flashback") {
      // kilas balik 1998: hangat sepia, matahari rendah
      this.background.set(0xf2d8a8);
      this.hemi.color.set(0xf2d8a8); this.hemi.groundColor.set(0x8a6a40); this.hemi.intensity = 1.0;
      this.sun.color.set(0xffc070); this.sun.intensity = 1.4;
      this.sun.position.set(8, 4, 6);
      this.amb.color.set(0xa08050); this.amb.intensity = 0.65;
      (this.skyDome.material as THREE.MeshBasicMaterial).map = this.skyFlash;
      if (this.scene) this.scene.fog = new THREE.Fog(0xe8c890, 16, 55);
      setEnv(this.envFireRT, 0.25);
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
  }

  update(f: number, cam: THREE.PerspectiveCamera) {
    const t = f / FPS;
    const beat = beatAt(t);
    const B = BEATS[beat - 1];
    const u = clamp01((t - B.start) / (B.end - B.start));
    const stp = (n: number) => Math.floor(f / n) % 2;
    this.setLight(B.light);

    // ---- KAMERA ----
    if (isOneTake(t)) {
      // ONE-TAKE: spline antar kunci, TANPA hard cut di dalamnya.
      const keys = ONE_TAKE_KEYS;
      let i = 0;
      while (i < keys.length - 2 && t >= keys[i + 1].t) i++;
      const a = keys[i], b = keys[i + 1];
      const k = smooth((t - a.t) / (b.t - a.t));
      cam.position.set(
        lerp(a.pos[0], b.pos[0], k),
        lerp(a.pos[1], b.pos[1], k),
        lerp(a.pos[2], b.pos[2], k)
      );
      cam.lookAt(
        lerp(a.target[0], b.target[0], k),
        lerp(a.target[1], b.target[1], k),
        lerp(a.target[2], b.target[2], k)
      );
    } else {
      const shot = shotAt(t);
      const sp = clamp01((t - shot.start) / Math.max(0.01, shot.end - shot.start));
      const k = 1 - 0.06 * sp; // push-in 1,00→~1,06
      cam.position.set(
        shot.target[0] + (shot.pos[0] - shot.target[0]) * k,
        shot.target[1] + (shot.pos[1] - shot.target[1]) * k,
        shot.target[2] + (shot.pos[2] - shot.target[2]) * k
      );
      cam.lookAt(shot.target[0], shot.target[1], shot.target[2]);
    }

    // ---- gerak halus dunia (hanya dunia) ----
    for (const cl of this.clouds) {
      cl.position.x += 0.002;
      if (cl.position.x > 26) cl.position.x = -26;
    }
    // riak mengembang (kecuali saat aliran melambat 26,56–31,84)
    const slowFlow = t >= 26.56 && t < 31.84;
    this.waterMat.opacity = slowFlow ? 0.3 : 0.45;
    this.ripples.forEach((ring, i) => {
      ring.visible = !slowFlow;
      const ph = ((t * 0.5 + i / 3) % 1);
      const s = 0.4 + ph * 2.6;
      ring.scale.setScalar(s);
      (ring.material as THREE.MeshBasicMaterial).opacity = 0.55 * (1 - ph);
    });
    // ikan berenang melingkar di kolam (pelan saat aliran melambat)
    const fishSpeed = slowFlow ? 0.15 : 0.5;
    this.fishes.forEach((fish, i) => {
      const a = this.fishPhase[i] + t * fishSpeed;
      const r = 0.8 + (i % 3) * 0.6;
      const fx = POOL.x + Math.cos(a) * r;
      const fz = POOL.z + Math.sin(a) * r * 0.8;
      fish.position.set(fx, POOL.waterY - 0.18, fz);
      fish.rotation.y = -a - Math.PI / 2;
      fish.rotation.z = Math.sin(t * 2 + i) * 0.08;
    });
    // daun mengambang: hanyut pelan
    this.leaves.forEach((leaf, i) => {
      leaf.rotation.z = Math.sin(t * 0.4 + i) * 0.3;
    });
    // gelembung naik (terlihat jelas saat kamera di dalam air)
    this.bubbles.forEach((b, i) => {
      const ph = ((t * 0.35 + i / 8) % 1);
      b.position.set(
        POOL.x - 1 + (i % 4) * 0.7,
        POOL.waterY - 0.3 + ph * 0.45,
        POOL.z - 0.5 + Math.floor(i / 4) * 0.9
      );
      const s = 0.6 + ph;
      b.scale.setScalar(s);
    });
    // cahaya menembus air: denyut halus
    this.shafts.forEach((s, i) => {
      (s.material as THREE.MeshBasicMaterial).opacity = 0.12 + 0.06 * Math.sin(t * 0.8 + i * 2);
    });

    // ---- karakter: posisi per beat + bob pose-to-pose ----
    const all = [this.aku, this.wiryo, this.darso, this.warti, this.warga1, this.warga2];
    for (const c of all) c.group.visible = false;
    for (const [key, spec] of Object.entries(B.chars)) {
      const c = this.charByKey(key);
      if (!c) continue;
      c.group.visible = true;
      c.setExpr(spec.expr ?? "calm");
      // jalan: bob diskret 2 pose; diam: bob kecil sesekali
      const bob = spec.action === "walk" ? (stp(8) === 0 ? 0.03 : -0.03) : (stp(20) === 0 ? 0.015 : -0.015);
      c.group.position.set(spec.x, groundY(spec.z) + 0.92 + bob, spec.z);
    }
    // faceCamera SETELAH kamera di-set (anti lag 1 frame)
    for (const c of all) if (c.group.visible) c.faceCamera(cam);

    // ---- props per beat ----
    // ember Wiryo: di sampingnya saat beat 2/4/5
    const showBuckets = beat === 2 || beat === 4 || beat === 5;
    this.buckets.visible = showBuckets;
    if (showBuckets) {
      const w = B.chars.wiryo;
      this.buckets.position.set(w.x, groundY(w.z), w.z);
    }
    // pompa + tangki: beat 3 saja (beat 8: pompa dikembalikan = disembunyikan)
    this.pumpRig.visible = beat === 3;
    // bibit bambu di tangan Darso: beat 8 (r4: digeser lebih ke depan
    // supaya tidak tersembunyi di balik batang bambu latar — r3 tak terbaca)
    this.seedling.visible = beat === 8;
    if (beat === 8) {
      const d = B.chars.darso;
      this.seedling.position.set(d.x - 1.3, groundY(d.z), d.z + 1.0);
    }
    // tunas muda: hanya kilas balik beat 6
    this.youngShoots.visible = beat === 6;
    // siraman air: Wiryo menyiram bambu 40,8–49,84 dtk
    const watering = t >= 40.8 && t < 49.84;
    this.watering.visible = watering;
    if (watering) {
      const wx = 1.5, wy = groundY(-13), wz = -13;
      this.watering.children.forEach((drop, i) => {
        const ph = ((t * 1.2 + i / 12) % 1);
        // parabola dari ember ke rumpun bambu di utara
        drop.position.set(
          wx + 0.3 - ph * 0.4,
          wy + 1.0 + ph * 0.9 - ph * ph * 1.6,
          wz + 0.4 - ph * 2.2
        );
      });
    }
    void u;
  }
}
