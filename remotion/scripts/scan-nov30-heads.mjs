// Geometry scan for nov30XXXX/story.ts — head-overlap check (anti-tembus).
// RIANSHORT geometry (restyle 28 Nov 2026): head centre = (x, (y ?? 0) +
// RIAN_HEAD_Y (1.44), z ?? -0.15); head radius 0.26 for ALL characters
// (bean heads: head path W = 236 units x SU 0.00216 = 0.51 diameter).
// Flag KRITIS if 3D head-centre distance < 1.4 (parent threshold; kept
// conservative — Rian heads only touch at 0.52). Also project head centres
// to screen (shot-0 camera, fov 46, aspect 1080/1920) and report NDC overlap.
import fs from "node:fs";

// Usage: node scan-nov30-heads.mjs <path/to/story.ts> (path WAJIB).
// Prints a head-overlap geometry report.
const storyPath = process.argv[2];
if (!storyPath) {
  console.error("Pakai: node scan-nov30-heads.mjs <path/to/story.ts>");
  process.exit(2);
}
const src = fs.readFileSync(storyPath, "utf8");

const HEAD_Y = 1.44; // RIAN_HEAD_Y (rianChar.ts)
// Rian bean heads: radius 0.26 for every character (old Bu Tini values
// 0.72 hood / 0.57 hair no longer apply).
const RADIUS = {
  tini: 0.26, fajar: 0.26, wati: 0.26, sari: 0.26, ninik: 0.26, slamet: 0.26,
  dedi: 0.26, rian: 0.26, darmi: 0.26, sinta: 0.26, yuni: 0.26,
  wiryo: 0.26, doni: 0.26, agus: 0.26, kromo: 0.26, darno: 0.26, joko: 0.26,
};
const SCENE_FRAMES = 300, FPS = 30;

// Split into scene blocks by "id: N,"
const sceneBlocks = [...src.matchAll(/id:\s*(\d+),\s*name:\s*"([^"]+)"([\s\S]*?)(?=\n    \{\n      id:|\n  \],\n\};)/g)];
const scenes = [];
for (const m of sceneBlocks) {
  const id = Number(m[1]), name = m[2], body = m[3];
  const chars = [...body.matchAll(/\{ key: "(\w+)"([^}]*)\}/g)].map((c) => {
    const attrs = c[2];
    const num = (k) => { const mm = attrs.match(new RegExp(`(?:[\\s{,])${k}:\\s*(-?[\\d.]+)`)); return mm ? Number(mm[1]) : undefined; };
    return { key: c[1], x: num("x") ?? 0, y: num("y") ?? 0, z: num("z") ?? -0.15 };
  });
  // shot-0 camera
  const camM = body.match(/cam:\s*\{\s*pos:\s*\[([^\]]+)\],\s*target:\s*\[([^\]]+)\]/);
  const cam = camM ? { pos: camM[1].split(",").map(Number), target: camM[2].split(",").map(Number) } : null;
  scenes.push({ id, name, chars, cam });
}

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
console.log("Radius siluet Rian: 0,26 untuk semua karakter (pusat kepala y=1,44).\n");
for (const s of scenes) {
  if (s.chars.length < 2) { console.log(`Adegan ${s.id} "${s.name}" — ${s.chars.length} karakter, lewati.`); continue; }
  const t0 = (s.id - 1) * SCENE_FRAMES / FPS, t1 = t0 + SCENE_FRAMES / FPS;
  console.log(`Adegan ${s.id} "${s.name}" — detik ${t0}-${t1}:`);
  for (const c of s.chars) {
    console.log(`   ${c.key}: x=${c.x} y=${c.y} z=${c.z} -> pusat kepala (${c.x}, ${(c.y + HEAD_Y).toFixed(2)}, ${c.z}) r=${RADIUS[c.key]}`);
  }
  for (let i = 0; i < s.chars.length; i++) {
    for (let j = i + 1; j < s.chars.length; j++) {
      const a = s.chars[i], b = s.chars[j];
      const pa = [a.x, a.y + HEAD_Y, a.z], pb = [b.x, b.y + HEAD_Y, b.z];
      const d = sub(pa, pb);
      const dist3 = Math.hypot(...d);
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
