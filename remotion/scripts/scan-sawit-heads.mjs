// Geometry scan untuk sawit_badak/story.ts — head-overlap check (anti-tembus).
// Diadaptasi dari scan-nov30-heads.mjs. Perbedaan: karakter BADAK adalah
// 3D custom (bukan RianChar) — pusat kepala = posisi grup + offset kepala
// lokal (0.92, 1.02, 0) diputar arah hadap ry dan dikali skala:
//   head = (x + 0.92*cos(ry)*scale, 1.02*scale, z - 0.92*sin(ry)*scale)
// Manusia (RianChar): pusat kepala = (x, 1.44, z) seperti biasa.
// Radius siluet: badak 0.30, manusia 0.26.
// Flag KRITIS jika jarak pusat kepala 3D < 1.40.
// Usage: node scan-sawit-heads.mjs <path/to/story.ts>
import fs from "node:fs";

const storyPath = process.argv[2];
if (!storyPath) {
  console.error("Pakai: node scan-sawit-heads.mjs <path/to/story.ts>");
  process.exit(2);
}
const src = fs.readFileSync(storyPath, "utf8");

const HEAD_Y = 1.44; // RIAN_HEAD_Y (rianChar.ts)
const RHINO_HEAD = { dx: 0.92, y: 1.02, r: 0.3 }; // offset kepala lokal badak
const RADIUS = { petani: 0.26, ranger: 0.26, badak: 0.3, badak2: 0.3 };
const SCENE_FRAMES = 300, FPS = 30;

const evalRy = (s) => {
  if (s === undefined) return 0;
  const t = s.trim();
  if (/^-?[\d.]+$/.test(t)) return Number(t);
  // ekspresi sederhana berisi Math.PI, angka, *, /, +, -, dan tanda kurung
  if (!/^[\d.\s*+\-/()MathPI]+$/.test(t.replace(/Math\.PI/g, "MathPI"))) {
    throw new Error(`ry tidak bisa dievaluasi: ${t}`);
  }
  return Function(`"use strict"; const MathPI = Math.PI; return (${t.replace(/Math\.PI/g, "MathPI")});`)();
};

const sceneBlocks = [...src.matchAll(/id:\s*(\d+),\s*name:\s*"([^"]+)"([\s\S]*?)(?=\n    \{\n      id:|\n  \],\n\};)/g)];
const scenes = [];
for (const m of sceneBlocks) {
  const id = Number(m[1]), name = m[2], body = m[3];
  const chars = [...body.matchAll(/\{ key: "(\w+)"([^}]*)\}/g)].map((c) => {
    const attrs = c[2];
    const num = (k) => { const mm = attrs.match(new RegExp(`(?:[\\s{,])${k}:\\s*(-?[\\d.]+)`)); return mm ? Number(mm[1]) : undefined; };
    const ryM = attrs.match(/ry:\s*([^,}]+)/);
    return {
      key: c[1], x: num("x") ?? 0, y: num("y") ?? 0, z: num("z") ?? -0.15,
      ry: evalRy(ryM ? ryM[1] : undefined), scale: num("scale") ?? 1,
    };
  });
  const camM = body.match(/cam:\s*\{\s*pos:\s*\[([^\]]+)\],\s*target:\s*\[([^\]]+)\]/);
  const cam = camM ? { pos: camM[1].split(",").map(Number), target: camM[2].split(",").map(Number) } : null;
  scenes.push({ id, name, chars, cam });
}

const headPos = (c) => {
  if (c.key === "badak" || c.key === "badak2") {
    return [
      c.x + RHINO_HEAD.dx * Math.cos(c.ry) * c.scale,
      RHINO_HEAD.y * c.scale,
      c.z - RHINO_HEAD.dx * Math.sin(c.ry) * c.scale,
    ];
  }
  return [c.x, c.y + HEAD_Y, c.z];
};

const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a) => { const l = Math.hypot(...a); return a.map((v) => v / l); };
const tanV = Math.tan((46 / 2) * Math.PI / 180);
const tanH = tanV * (1080 / 1920);

function project(p, cam) {
  const f = norm(sub(cam.target, cam.pos));
  const r = norm(cross(f, [0, 1, 0]));
  const u = cross(r, f);
  const v = sub(p, cam.pos);
  const zc = dot(v, f), xc = dot(v, r), yc = dot(v, u);
  return { ndcX: xc / (zc * tanH), ndcY: yc / (zc * tanV), zc };
}

console.log(`=== PEMINDAIAN GEOMETRI KEPALA — ${storyPath} ===`);
console.log("Patokan: jarak pusat kepala < 1,40 = KRITIS (kepala bersentuhan/menyatu).");
console.log("Radius siluet: manusia 0,26 (pusat kepala y=1,44); badak 0,30 (pusat kepala y=1,02, offset 0,92 x arah hadap).\n");
let worst = Infinity;
for (const s of scenes) {
  if (s.chars.length < 2) { console.log(`Adegan ${s.id} "${s.name}" — ${s.chars.length} karakter, lewati.`); continue; }
  const t0 = (s.id - 1) * SCENE_FRAMES / FPS, t1 = t0 + SCENE_FRAMES / FPS;
  console.log(`Adegan ${s.id} "${s.name}" — detik ${t0}-${t1}:`);
  for (const c of s.chars) {
    const hp = headPos(c);
    console.log(`   ${c.key}: x=${c.x} y=${c.y} z=${c.z} ry=${c.ry.toFixed(2)} scale=${c.scale} -> pusat kepala (${hp[0].toFixed(2)}, ${hp[1].toFixed(2)}, ${hp[2].toFixed(2)}) r=${RADIUS[c.key]}`);
  }
  for (let i = 0; i < s.chars.length; i++) {
    for (let j = i + 1; j < s.chars.length; j++) {
      const a = s.chars[i], b = s.chars[j];
      const pa = headPos(a), pb = headPos(b);
      const d = sub(pa, pb);
      const dist3 = Math.hypot(...d);
      worst = Math.min(worst, dist3);
      const touch = RADIUS[a.key] + RADIUS[b.key];
      let screen = "";
      if (s.cam) {
        const A = project(pa, s.cam), B = project(pb, s.cam);
        const rx = RADIUS[a.key] / (A.zc * tanH) + RADIUS[b.key] / (B.zc * tanH);
        const ry = RADIUS[a.key] / (A.zc * tanV) + RADIUS[b.key] / (B.zc * tanV);
        const overlapX = Math.abs(A.ndcX - B.ndcX) < rx;
        const overlapY = Math.abs(A.ndcY - B.ndcY) < ry;
        screen = ` | layar shot-0: dNDC=(${Math.abs(A.ndcX - B.ndcX).toFixed(2)}, ${Math.abs(A.ndcY - B.ndcY).toFixed(2)}) vs jumlah jari-jari NDC=(${rx.toFixed(2)}, ${ry.toFixed(2)}) -> lingkaran ${overlapX && overlapY ? "BERSENTUHAN DI LAYAR" : "terpisah di layar"}`;
      }
      const verdict = dist3 < 1.4 ? ">>> KRITIS: di bawah 1,40 — kepala bersentuhan/menyatu <<<"
        : dist3 < touch + 0.15 ? ">> PERHATIKAN: dekat batas sentuh siluet"
        : "OK";
      console.log(`   ${a.key} <-> ${b.key}: dx=${Math.abs(d[0]).toFixed(2)} dy=${Math.abs(d[1]).toFixed(2)} dz=${Math.abs(d[2]).toFixed(2)} | jarak 3D=${dist3.toFixed(2)} (sentuh siluet pada ${touch.toFixed(2)})${screen} => ${verdict}`);
    }
  }
  console.log("");
}
console.log(`Jarak kepala terdekat keseluruhan: ${worst === Infinity ? "-" : worst.toFixed(2)} m`);
