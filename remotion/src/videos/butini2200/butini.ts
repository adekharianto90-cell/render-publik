// BuTiniShort — warung Bu Tini rendered with code (Remotion + three.js).
// STYLE (locked, from the user's uploaded Bu Tini reference video + the
// bu-tini-style-storytelling skill; reference frames in /tmp/butini-ref/):
//   - Characters: flat 2D cutout look, VERY large round head (~half the total
//     height), small body, big black dot eyes with a white highlight, THICK
//     black outline (inverted hull, thicker than the mango style), flat warm
//     colours, faces read through eyebrows + mouth only, mouths CLOSED.
//   - Warung: dark-brown wooden counter across the lower third, peeling
//     mint-green wall, wooden shelves with blue/orange boxes + jars, corrugated
//     rusty roof with beams, hanging bulb, grey stone floor + red-grey brick
//     paving, woven baskets, plates of produce, hanging balance scale.
//   - Central mystery prop on the counter + readable clock times (digital
//     seven-segment for the orange-clock placeholder; analog wall clock for
//     the 29 Nov stories).
// MODULAR (required by the 29 Nov research): the mystery prop and the clock
// are NOT hard-coded — story.ts picks PropKind + PropState + clock time per
// scene, so one composition serves many stories. To make a new video, swap
// story.ts + captions.ts + the VO file (see out/butini/NOTES.md).
// This deliberately does NOT reuse the mango world: different proportions
// (huge heads), thick outlines, warm daylight, detailed 3D warung.
import * as THREE from "three";
import { STORY, FPS, SCENE_FRAMES, CAPTIONS, type PropKind, type PropState, type Expr } from "./story";

export const BUTINI_FPS = FPS;
export const BUTINI_SCENE_FRAMES = SCENE_FRAMES;

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };

const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const basic = (color: number) => new THREE.MeshBasicMaterial({ color });

// Inverted-hull outline. Bu Tini outlines are THICK (see reference frames),
// so character parts use s = 1.07-1.09, props 1.03-1.05.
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
// Deterministic PRNG (mulberry32). NEVER use rnd() for world building:
// Remotion renders frames in parallel across several browser pages
// (--concurrency 2), and each page would roll DIFFERENT random textures —
// consecutive frames then alternate between two texture sets and the video
// visibly FLICKERS (measured 28 Nov 2026 on BuTini1900: frame luminance
// alternating 36.52 / 37.46 / 36.52 / 37.48 ...). A single module-level
// seeded generator makes every page build byte-identical textures.
function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(20261128);

// ---------------------------------------------------------------- canvas textures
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
    g.fillStyle = "#5a3a22";
    g.fillRect(0, 0, w, h);
    // plank seams (horizontal) + grain
    for (let p = 0; p < 4; p++) {
      const y = p * (h / 4);
      g.fillStyle = "#4a2e1a";
      g.fillRect(0, y, w, 3);
      g.fillStyle = "#6b4a2e";
      g.fillRect(0, y + 3, w, 5);
    }
    for (let i = 0; i < 90; i++) {
      g.strokeStyle = `rgba(40,22,10,${0.12 + rnd() * 0.2})`;
      g.lineWidth = 1 + rnd() * 2;
      const y = rnd() * h;
      g.beginPath();
      g.moveTo(0, y);
      g.bezierCurveTo(w * 0.3, y + (rnd() - 0.5) * 8, w * 0.7, y + (rnd() - 0.5) * 8, w, y);
      g.stroke();
    }
  });
}

function mintWallTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#a9c4a4";
    g.fillRect(0, 0, w, h);
    // peeling / stained patches (brown-grey blotches, as in the reference)
    // BIG irregular patches with clear contrast — this is what makes the
    // wall detail "kerasa" (Pasar Tiang Petir reference, 28 Nov 2026).
    for (let i = 0; i < 30; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 18 + rnd() * 60;
      g.fillStyle = `rgba(${120 + rnd() * 40},${100 + rnd() * 30},${80 + rnd() * 20},${0.18 + rnd() * 0.25})`;
      g.beginPath();
      g.ellipse(x, y, r, r * (0.5 + rnd() * 0.7), rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 12; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 6 + rnd() * 18;
      g.fillStyle = `rgba(140,160,130,${0.2 + rnd() * 0.2})`;
      g.beginPath();
      g.arc(x, y, r, 0, Math.PI * 2);
      g.fill();
    }
  });
}

function brickTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#8a7a72";
    g.fillRect(0, 0, w, h);
    const bw = 64;
    const bh = 32;
    for (let row = 0; row < h / bh; row++) {
      for (let col = -1; col < w / bw + 1; col++) {
        const x = col * bw + (row % 2 ? bw / 2 : 0);
        const y = row * bh;
        const tones = ["#a85f4e", "#9a6a58", "#b0705a", "#8f5a4a", "#a06a5a"];
        g.fillStyle = tones[(row * 7 + col + 20) % tones.length];
        g.fillRect(x + 2, y + 2, bw - 4, bh - 4);
      }
    }
  });
}

function tileTexture(): THREE.CanvasTexture {
  return canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#9aa0a0";
    g.fillRect(0, 0, w, h);
    const s = 128;
    for (let y = 0; y < h / s; y++) {
      for (let x = 0; x < w / s; x++) {
        g.fillStyle = ["#a8adae", "#969b9c", "#a2a7a8"][(x + y) % 3];
        g.fillRect(x * s + 3, y * s + 3, s - 6, s - 6);
      }
    }
  });
}

function roofTexture(): THREE.CanvasTexture {
  return canvasTex(512, 256, (g, w, h) => {
    g.fillStyle = "#b8a894";
    g.fillRect(0, 0, w, h);
    // corrugation stripes
    for (let x = 0; x < w; x += 32) {
      g.fillStyle = "rgba(90,70,55,0.35)";
      g.fillRect(x, 0, 8, h);
      g.fillStyle = "rgba(230,220,200,0.25)";
      g.fillRect(x + 16, 0, 8, h);
    }
    // rust blotches — more and bigger, like the Pasar Tiang Petir roofs
    for (let i = 0; i < 40; i++) {
      const x = rnd() * w;
      const y = rnd() * h;
      const r = 10 + rnd() * 40;
      g.fillStyle = `rgba(${140 + rnd() * 40},${60 + rnd() * 20},${30 + rnd() * 15},${0.25 + rnd() * 0.3})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.5, 0, 0, Math.PI * 2);
      g.fill();
    }
  });
}

function weaveTexture(): THREE.CanvasTexture {
  return canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = "#c8a468";
    g.fillRect(0, 0, w, h);
    const s = 16;
    for (let y = 0; y < h / s; y++) {
      for (let x = 0; x < w / s; x++) {
        g.fillStyle = (x + y) % 2 ? "#b8945a" : "#d8b878";
        g.fillRect(x * s + 1, y * s + 1, s - 2, s - 2);
      }
    }
  });
}

function limeTexture(): THREE.CanvasTexture {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = "#8fbf4a";
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 260; i++) {
      g.fillStyle = `rgba(60,110,30,${0.25 + rnd() * 0.35})`;
      g.beginPath();
      g.arc(rnd() * w, rnd() * h, 1.5 + rnd() * 3.5, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(190,230,120,${0.2 + rnd() * 0.25})`;
      g.beginPath();
      g.arc(rnd() * w, rnd() * h, 2 + rnd() * 5, 0, Math.PI * 2);
      g.fill();
    }
  });
}

function stripeTexture(c1: string, c2: string): THREE.CanvasTexture {
  return canvasTex(128, 128, (g, w, h) => {
    for (let i = 0; i < 8; i++) {
      g.fillStyle = i % 2 ? c1 : c2;
      g.fillRect(0, i * (h / 8), w, h / 8);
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

// Warung signboard (user, 28 Nov 2026): green board, bold white text —
// readable in wide shots, like the "KANTOR PASAR" sign in the Pasar Tiang
// Petir reference. Text is drawn with a canvas texture (deterministic,
// no random), so it stays sharp and identical on every render page.
function signTexture(): THREE.CanvasTexture {
  return canvasTex(1024, 192, (g, w, h) => {
    g.fillStyle = "#1d5c2e";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f2e8c8";
    g.lineWidth = 10;
    g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = "#ffffff";
    g.font = "900 104px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("WARUNG BU TINI", w / 2, h / 2 + 4);
  });
}

// Ledger book cover (user, 28 Nov 2026): "DAFTAR NAMA" + readable names.
function ledgerTexture(): THREE.CanvasTexture {
  return canvasTex(512, 384, (g, w, h) => {
    g.fillStyle = "#f2e8c8";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#1d5c2e";
    g.lineWidth = 8;
    g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = "#1d5c2e";
    g.font = "900 62px 'DejaVu Sans', sans-serif";
    g.textAlign = "center";
    g.fillText("DAFTAR", w / 2, 88);
    g.fillText("NAMA", w / 2, 162);
    g.fillStyle = "#333333";
    g.font = "700 38px 'DejaVu Sans', sans-serif";
    g.textAlign = "left";
    const names = ["1. Wati", "2. Fajar", "3. Slamet", "4. Sari"];
    names.forEach((n, i) => g.fillText(n, 64, 248 + i * 46));
  });
}

// Digital clock face: dark screen + green digits. Blank = clock stopped.
function digitsTexture(time: string | null): THREE.CanvasTexture {
  return canvasTex(512, 192, (g, w, h) => {
    g.fillStyle = "#16241a";
    g.fillRect(0, 0, w, h);
    g.fillStyle = "rgba(255,255,255,0.04)";
    g.fillRect(0, 0, w, h / 2);
    if (time) {
      g.fillStyle = "#7dff5e";
      g.font = "900 120px 'DejaVu Sans Mono', monospace";
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillText(time, w / 2, h / 2 + 6);
    }
  });
}

// ---------------------------------------------------------------- characters
export type CharKind = "tini" | "fajar" | "ibu" | "slamet";
export type { Expr };
export type BuTiniChar = {
  group: THREE.Group;
  head: THREE.Group;
  browL: THREE.Mesh;
  browR: THREE.Mesh;
  eyeL: THREE.Group;
  eyeR: THREE.Group;
  mouthLine: THREE.Mesh;
  mouthSmile: THREE.Mesh;
  mouthFrown: THREE.Mesh;
  armL: THREE.Group;
  armR: THREE.Group;
  handL: THREE.Mesh;
  handR: THREE.Mesh;
  sweat: THREE.Mesh;
  shadow: THREE.Mesh;
};

const SKIN = 0xe8a06a;
const SKIN_DARK = 0xd88f56;
const HAIR_BLACK = 0x191512;
const TINI_HIJAB = 0x8a5a3c;
const TINI_TOP = 0x7fc4d8;
const TINI_APRON = 0x7fb03a;

// The lock: head radius 0.55 on a ~2.0 tall body — the head is about half
// the character's total height. Never shrink this.
const HEAD_R = 0.55;
const NECK_Y = 1.02;
const HEAD_CY = 0.38; // head sphere centre above the neck pivot

function buildChar(kind: CharKind, hijabColor?: number, topColor?: number, sarong?: [string, string]): BuTiniChar {
  const group = new THREE.Group();
  const shirt = topColor ?? (kind === "fajar" ? 0x6fb3d8 : kind === "slamet" ? 0x3a5a3a : 0x7fc4d8);

  const shadow = mesh(
    new THREE.CircleGeometry(0.55, 24),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.25, depthWrite: false })
  );
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.012;
  group.add(shadow);

  // legs — short, mostly hidden behind the counter in medium shots
  const mkLeg = (x: number) => {
    const leg = new THREE.Group();
    leg.position.set(x, 0.32, 0);
    const cyl = mesh(new THREE.CylinderGeometry(0.075, 0.085, 0.36, 10), std(0x2e2620));
    cyl.position.y = -0.16;
    const foot = mesh(new THREE.SphereGeometry(0.095, 12, 8), std(0x241c15));
    foot.scale.set(1, 0.55, 1.35);
    foot.position.set(0, -0.33, 0.04);
    leg.add(cyl, foot);
    group.add(leg);
    return leg;
  };
  mkLeg(-0.19);
  mkLeg(0.19);

  // body: short torso (dome-ish), shirt colour; ibu-ibu wear a striped sarong skirt
  if (sarong) {
    const skirt = mesh(
      new THREE.CylinderGeometry(0.42, 0.5, 0.62, 20),
      new THREE.MeshStandardMaterial({ map: stripeTexture(sarong[0], sarong[1]), roughness: 0.95 })
    );
    skirt.position.y = 0.33;
    group.add(skirt);
  }
  const body = outlined(new THREE.SphereGeometry(0.46, 24, 14, 0, Math.PI * 2, 0, Math.PI / 2), std(shirt), 1.05);
  body.position.y = 0.58;
  group.add(body);
  if (kind === "tini") {
    // green apron panel over the light-blue top
    const apron = mesh(new THREE.BoxGeometry(0.5, 0.42, 0.08), std(TINI_APRON));
    apron.position.set(0, 0.72, 0.42);
    group.add(apron);
    const strapL = mesh(new THREE.BoxGeometry(0.07, 0.2, 0.05), std(TINI_APRON));
    strapL.position.set(-0.2, 0.98, 0.4);
    const strapR = strapL.clone();
    strapR.position.x = 0.2;
    group.add(strapL, strapR);
  }

  // head group (pivot at the neck so nod/turn rotate around the neck)
  const head = new THREE.Group();
  head.position.y = NECK_Y;
  group.add(head);

  if (kind === "tini" || kind === "ibu") {
    // hijab: big rounded hood framing the face. Sphere shell with a front
    // wedge left open (face direction +z is phi = PI/2), plus a shoulder drape.
    // The hood is clearly WIDER than the face (reference: the brown frame is
    // a big part of the silhouette), so the hood radius is much larger than
    // the face radius.
    const hj = hijabColor ?? TINI_HIJAB;
    const gap = 1.9; // wide opening so the big round face shows
    const hood = outlined(
      new THREE.SphereGeometry(0.72, 28, 18, Math.PI / 2 + gap / 2, Math.PI * 2 - gap, 0, 2.25),
      std(hj, 0.92),
      1.05
    );
    hood.position.set(0, HEAD_CY + 0.05, -0.08);
    hood.scale.z = 0.85;
    head.add(hood);
    const drape = outlined(new THREE.SphereGeometry(0.62, 24, 14), std(hj, 0.92), 1.05);
    drape.scale.set(1.2, 0.72, 0.85);
    drape.position.set(0, -0.12, -0.06);
    head.add(drape);
    // small gold pin at the chin
    const pin = mesh(new THREE.SphereGeometry(0.035, 10, 8), std(0xf2c230, 0.5));
    pin.position.set(0, HEAD_CY - 0.48, 0.32);
    head.add(pin);
  }

  // face: big round skin sphere, slightly forward so it reads as a flat
  // 2D-cutout face framed by the hijab / hair. Flattened in z so it reads
  // flat, not like a 3D ball.
  const face = outlined(new THREE.SphereGeometry(0.5, 28, 20), std(SKIN), 1.07);
  face.scale.z = 0.62;
  face.position.set(0, HEAD_CY, kind === "tini" || kind === "ibu" ? 0.12 : 0);
  head.add(face);

  // eyes: big black dot ovals with a white highlight (never detailed irises)
  const eyeY = HEAD_CY + 0.06;
  const eyeZ = (kind === "tini" || kind === "ibu" ? 0.12 : 0) + 0.36;
  const mkEye = (x: number) => {
    const e = new THREE.Group();
    e.position.set(x, eyeY, eyeZ);
    const dot = mesh(new THREE.SphereGeometry(0.11, 16, 12), basic(0x14100e));
    dot.scale.set(1, 1.3, 0.45);
    const hl = mesh(new THREE.SphereGeometry(0.032, 10, 8), basic(0xffffff));
    hl.position.set(-0.035, 0.05, 0.04);
    e.add(dot, hl);
    head.add(e);
    return e;
  };
  const eyeL = mkEye(-0.19);
  const eyeR = mkEye(0.19);
  // nose: tiny bump, sitting on the (flattened) face surface
  const faceZ0 = kind === "tini" || kind === "ibu" ? 0.12 : 0;
  const faceZ = (dy: number) => faceZ0 + 0.31 * Math.sqrt(Math.max(0, 1 - (dy / 0.5) ** 2));
  const nose = mesh(new THREE.SphereGeometry(0.035, 10, 8), std(SKIN_DARK));
  nose.position.set(0, HEAD_CY - 0.06, faceZ(-0.06) + 0.01);
  head.add(nose);
  // mouth: closed line (default) / smile / frown — only one visible at a time
  const mouthLine = mesh(new THREE.BoxGeometry(0.14, 0.022, 0.03), basic(0x1a1210));
  mouthLine.position.set(0, HEAD_CY - 0.24, faceZ(-0.24) + 0.005);
  head.add(mouthLine);
  const mouthSmile = mesh(new THREE.TorusGeometry(0.075, 0.015, 8, 16, Math.PI), basic(0x1a1210));
  mouthSmile.position.set(0, HEAD_CY - 0.22, faceZ(-0.22) + 0.01);
  mouthSmile.rotation.z = Math.PI;
  mouthSmile.visible = false;
  head.add(mouthSmile);
  const mouthFrown = mesh(new THREE.TorusGeometry(0.075, 0.015, 8, 16, Math.PI), basic(0x1a1210));
  mouthFrown.position.set(0, HEAD_CY - 0.27, faceZ(-0.27) + 0.01);
  mouthFrown.visible = false;
  head.add(mouthFrown);
  // eyebrows: thick short bars — the acting lives here (rotation = expression)
  const mkBrow = (x: number) => {
    const b = mesh(new THREE.BoxGeometry(0.16, 0.05, 0.03), basic(0x1a1210));
    b.position.set(x, HEAD_CY + 0.24, faceZ(0.24) + 0.005);
    head.add(b);
    return b;
  };
  const browL = mkBrow(-0.19);
  const browR = mkBrow(0.19);
  // sweat drop (panic/shock only)
  const sweat = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0x9fd8ef, 0.4));
  sweat.scale.set(1, 1.6, 0.5);
  sweat.position.set(0.46, HEAD_CY + 0.28, 0.28);
  sweat.visible = false;
  head.add(sweat);

  if (kind === "fajar") {
    // short black hair cap + fringe across the forehead
    const hair = mesh(new THREE.SphereGeometry(0.57, 24, 14, 0, Math.PI * 2, 0, 1.05), std(HAIR_BLACK, 0.85));
    hair.position.set(0, HEAD_CY + 0.03, -0.04);
    hair.rotation.x = -0.1;
    head.add(hair);
    const fringe = mesh(new THREE.BoxGeometry(0.52, 0.13, 0.12), std(HAIR_BLACK, 0.85));
    fringe.position.set(0, HEAD_CY + 0.3, 0.44);
    fringe.rotation.x = 0.15;
    head.add(fringe);
    const earL = mesh(new THREE.SphereGeometry(0.07, 10, 8), std(SKIN));
    earL.position.set(-0.53, HEAD_CY, 0);
    const earR = earL.clone();
    earR.position.x = 0.53;
    head.add(earL, earR);
  }
  if (kind === "slamet") {
    // white hair cap + thin white moustache + white eyebrows
    const hair = mesh(new THREE.SphereGeometry(0.57, 24, 14, 0, Math.PI * 2, 0, 0.95), std(0xe8e4da, 0.9));
    hair.position.set(0, HEAD_CY + 0.04, -0.05);
    hair.rotation.x = -0.1;
    head.add(hair);
    const moL = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0xf2f0ea, 0.9));
    moL.scale.set(1.8, 0.5, 0.7);
    moL.position.set(-0.08, HEAD_CY - 0.16, 0.48);
    const moR = moL.clone();
    moR.position.x = 0.08;
    head.add(moL, moR);
  }

  // arms — pivot at the shoulder. Slightly longer than the reference's
  // stubby arms so a raised hand can reach head height (holdLimes pose).
  const mkArm = (x: number) => {
    const arm = new THREE.Group();
    arm.position.set(x, 0.98, 0);
    const cyl = mesh(new THREE.CylinderGeometry(0.062, 0.058, 0.62, 10), std(shirt));
    cyl.position.y = -0.31;
    arm.add(cyl);
    const hand = mesh(new THREE.SphereGeometry(0.08, 12, 8), std(SKIN));
    hand.position.y = -0.64;
    arm.add(hand);
    group.add(arm);
    return { arm, hand };
  };
  const aL = mkArm(-0.46);
  const aR = mkArm(0.46);

  return {
    group, head, browL, browR, eyeL, eyeR, mouthLine, mouthSmile, mouthFrown,
    armL: aL.arm, armR: aR.arm, handL: aL.hand, handR: aR.hand, sweat, shadow,
  };
}

// Expression is eyebrows + mouth + eyes only (mouths stay closed — no lip-sync).
function setExpr(c: BuTiniChar, expr: Expr) {
  c.browL.rotation.z = 0;
  c.browR.rotation.z = 0;
  c.browL.position.y = HEAD_CY + 0.24;
  c.browR.position.y = HEAD_CY + 0.24;
  c.eyeL.scale.set(1, 1, 1);
  c.eyeR.scale.set(1, 1, 1);
  c.mouthLine.visible = true;
  c.mouthSmile.visible = false;
  c.mouthFrown.visible = false;
  c.sweat.visible = false;
  if (expr === "worried") {
    c.browL.rotation.z = 0.35;
    c.browR.rotation.z = -0.35;
    c.browL.position.y = HEAD_CY + 0.3;
    c.browR.position.y = HEAD_CY + 0.3;
    c.mouthLine.visible = false;
    c.mouthFrown.visible = true;
  } else if (expr === "suspicious") {
    c.browL.rotation.z = -0.3;
    c.browR.rotation.z = 0.3;
    c.eyeL.scale.set(1, 0.75, 1);
    c.eyeR.scale.set(1, 0.75, 1);
  } else if (expr === "angry") {
    c.browL.rotation.z = -0.45;
    c.browR.rotation.z = 0.45;
    c.mouthFrown.visible = true;
    c.mouthLine.visible = false;
  } else if (expr === "smile") {
    c.mouthLine.visible = false;
    c.mouthSmile.visible = true;
  } else if (expr === "sad") {
    c.browL.rotation.z = 0.25;
    c.browR.rotation.z = -0.25;
    c.mouthFrown.visible = true;
    c.mouthLine.visible = false;
  } else if (expr === "shock") {
    c.eyeL.scale.set(1.25, 1.25, 1);
    c.eyeR.scale.set(1.25, 1.25, 1);
    c.browL.position.y = HEAD_CY + 0.33;
    c.browR.position.y = HEAD_CY + 0.33;
    c.sweat.visible = true;
    c.mouthLine.visible = false;
    c.mouthFrown.visible = true;
  }
}

// ---------------------------------------------------------------- warung
// Layout (units): counter top y=1.06, counter front z=1.35, back wall z=-2.6,
// characters stand behind the counter at z ~ -0.3, buyers in front at z ~ 2.2.
const COUNTER_TOP = 1.06;

function buildWarung(): {
  root: THREE.Group;
  bulb: THREE.Mesh;
  bulbLight: THREE.PointLight;
  hemi: THREE.HemisphereLight;
  sun: THREE.DirectionalLight;
} {
  const root = new THREE.Group();
  const wood = woodTexture();
  const mint = mintWallTexture();

  // back wall (peeling mint plaster) + side return
  const wall = mesh(new THREE.BoxGeometry(11, 5, 0.25), new THREE.MeshStandardMaterial({ map: mint, roughness: 1 }));
  wall.position.set(0, 2.5, -2.7);
  root.add(wall);

  // floor: grey stone tiles inside, red-grey brick paving in front of the stall
  const floor = mesh(new THREE.PlaneGeometry(11, 5), new THREE.MeshStandardMaterial({ map: tileTexture(), roughness: 1 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.set(0, 0, -0.1);
  root.add(floor);
  const paving = mesh(new THREE.PlaneGeometry(11, 3.4), new THREE.MeshStandardMaterial({ map: brickTexture(), roughness: 1 }));
  paving.rotation.x = -Math.PI / 2;
  paving.position.set(0, 0.01, 4.1);
  root.add(paving);

  // counter: dark-brown wood with plank seams, across the lower third
  const counter = mesh(new THREE.BoxGeometry(4.8, 1.06, 1.0), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  counter.position.set(0, 0.53, 0.85);
  root.add(counter);
  const counterTop = mesh(new THREE.BoxGeometry(4.95, 0.07, 1.12), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.85 }));
  counterTop.position.set(0, COUNTER_TOP, 0.85);
  root.add(counterTop);
  // side counter (right, seen in the reference wide shots)
  const side = mesh(new THREE.BoxGeometry(1.6, 1.06, 1.0), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 }));
  side.position.set(3.4, 0.53, 0.85);
  root.add(side);
  const sideTop = mesh(new THREE.BoxGeometry(1.7, 0.07, 1.12), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.85 }));
  sideTop.position.set(3.4, COUNTER_TOP, 0.85);
  root.add(sideTop);

  // shelves on the back wall with blue/orange boxes, baskets, jars
  const shelfMat = new THREE.MeshStandardMaterial({ map: wood, roughness: 0.9 });
  for (const y of [2.35, 3.05]) {
    const shelf = mesh(new THREE.BoxGeometry(4.4, 0.09, 0.55), shelfMat);
    shelf.position.set(0, y, -2.45);
    root.add(shelf);
  }
  const boxBlue = mesh(new THREE.BoxGeometry(0.95, 0.5, 0.45), std(0x2a6ac8));
  boxBlue.position.set(-1.5, 2.65, -2.45);
  const boxOrange = mesh(new THREE.BoxGeometry(0.8, 0.45, 0.45), std(0xd8762a));
  boxOrange.position.set(0.1, 2.62, -2.45);
  const boxBlue2 = mesh(new THREE.BoxGeometry(0.9, 0.5, 0.45), std(0x2a6ac8));
  boxBlue2.position.set(1.5, 3.35, -2.45);
  root.add(boxBlue, boxOrange, boxBlue2);
  const weave = weaveTexture();
  const basketMat = new THREE.MeshStandardMaterial({ map: weave, roughness: 1 });
  for (const [x, y, r] of [[-2.2, 2.55, 0.3], [1.9, 2.55, 0.32], [-0.9, 3.25, 0.3]] as const) {
    const b = mesh(new THREE.CylinderGeometry(r, r * 0.85, 0.4, 14), basketMat);
    b.position.set(x, y, -2.45);
    root.add(b);
  }
  const jarCols = [0xd8d8d8, 0x3a7ac8, 0xe88aa0, 0xf2d230];
  jarCols.forEach((c, i) => {
    const jar = mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.34, 12), std(0xe8e0cc, 0.6));
    jar.position.set(-2.0 + i * 0.65, 3.26, -2.45);
    const lid = mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.06, 12), std(c, 0.7));
    lid.position.set(-2.0 + i * 0.65, 3.46, -2.45);
    root.add(jar, lid);
  });

  // corrugated rusty roof + wooden beams (top of frame)
  const roof = mesh(new THREE.PlaneGeometry(11, 3.2), new THREE.MeshStandardMaterial({ map: roofTexture(), roughness: 0.9, side: THREE.DoubleSide }));
  roof.rotation.x = Math.PI / 2 - 0.38;
  roof.position.set(0, 4.35, -1.2);
  root.add(roof);
  for (const x of [-3.6, -1.2, 1.2, 3.6]) {
    const beam = mesh(new THREE.BoxGeometry(0.2, 0.2, 3.4), std(0x4a2e18));
    beam.position.set(x, 4.05, -1.1);
    beam.rotation.x = 0.38;
    root.add(beam);
  }

  // Warung signboard (user, 28 Nov 2026): "WARUNG BU TINI" hanging under
  // the roof, centred above the characters — visible in wide/medium shots.
  const signFrame = mesh(new THREE.BoxGeometry(3.0, 0.62, 0.06), std(0x4a2e18));
  signFrame.position.set(0, 3.6, -0.6);
  root.add(signFrame);
  const sign = mesh(new THREE.PlaneGeometry(2.9, 0.54), new THREE.MeshStandardMaterial({ map: signTexture(), roughness: 0.85 }));
  sign.position.set(0, 3.6, -0.56);
  root.add(sign);
  for (const x of [-1.2, 1.2]) {
    const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.68, 6), basic(0x222222));
    cord.position.set(x, 4.25, -0.6);
    root.add(cord);
  }

  // Clothesline with checkered cloths on the back wall (right section) —
  // recurring motif from the Pasar Tiang Petir reference; adds lived-in detail.
  // Starts at x=3.3 so it stays clear of the wall clock (ends x≈3.0).
  const line = mesh(new THREE.CylinderGeometry(0.015, 0.015, 2.0, 6), basic(0x2a6a3a));
  line.rotation.z = Math.PI / 2;
  line.position.set(4.3, 3.6, -2.5);
  root.add(line);
  const clothCols: [string, string][] = [["#3a9a4a", "#f2f2e8"], ["#3a7ac8", "#f2f2e8"], ["#d8762a", "#f2f2e8"]];
  clothCols.forEach(([c1, c2], i) => {
    const cloth = mesh(new THREE.PlaneGeometry(0.45, 0.5), new THREE.MeshStandardMaterial({ map: checkerTexture(c1, c2), roughness: 1, side: THREE.DoubleSide }));
    cloth.position.set(3.6 + i * 0.7, 3.35, -2.5);
    root.add(cloth);
  });

  // hanging bulb (left) + its point light
  const cord = mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.7, 6), basic(0x222222));
  cord.position.set(-2.3, 3.85, -1.4);
  root.add(cord);
  const bulb = mesh(new THREE.SphereGeometry(0.1, 14, 10), new THREE.MeshBasicMaterial({ color: 0xffe9b0 }));
  bulb.position.set(-2.3, 3.45, -1.4);
  root.add(bulb);
  const bulbLight = new THREE.PointLight(0xffdf9a, 2.2, 7, 1.6);
  bulbLight.position.set(-2.3, 3.3, -1.2);
  root.add(bulbLight);

  // hanging balance scale (left, as in the reference) with red chillies
  const rod = mesh(new THREE.CylinderGeometry(0.015, 0.015, 1.6, 6), std(0x8a8a8a, 0.5));
  rod.position.set(-2.9, 3.2, -0.9);
  root.add(rod);
  const dial = mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.05, 24), std(0xf2f0ea, 0.6));
  dial.rotation.x = Math.PI / 2;
  dial.position.set(-2.9, 2.6, -0.9);
  const dialFace = mesh(new THREE.CircleGeometry(0.26, 24), basic(0xffffff));
  dialFace.position.set(-2.9, 2.6, -0.87);
  root.add(dial, dialFace);
  const tray = mesh(new THREE.CylinderGeometry(0.32, 0.2, 0.06, 20), std(0xd8d8d8, 0.5));
  tray.position.set(-2.9, 1.85, -0.9);
  root.add(tray);
  for (let i = 0; i < 7; i++) {
    const ch = mesh(new THREE.SphereGeometry(0.05, 8, 6), std(0xd83020, 0.7));
    ch.scale.set(1, 1, 2.2);
    ch.position.set(-3.05 + (i % 4) * 0.1, 1.9, -0.95 + Math.floor(i / 4) * 0.12);
    root.add(ch);
  }

  // produce dressing on the counter: plates of cabbage, basket of limes, blue cup
  const plate = (x: number, color: number, r = 0.42) => {
    const p = mesh(new THREE.CylinderGeometry(r, r * 0.8, 0.05, 20), std(0xe8e0cc, 0.6));
    p.position.set(x, COUNTER_TOP + 0.03, 0.9);
    const dome = mesh(new THREE.SphereGeometry(r * 0.85, 18, 12, 0, Math.PI * 2, 0, Math.PI / 2), std(color, 0.9));
    dome.position.set(x, COUNTER_TOP + 0.05, 0.9);
    root.add(p, dome);
  };
  plate(-1.7, 0x5a9a3a);
  plate(1.75, 0x7a4a9a);
  const basket = mesh(new THREE.CylinderGeometry(0.34, 0.28, 0.3, 14), basketMat);
  basket.position.set(1.35, COUNTER_TOP + 0.15, 1.05);
  root.add(basket);
  for (let i = 0; i < 5; i++) {
    const lime = mesh(new THREE.SphereGeometry(0.11, 12, 8), new THREE.MeshStandardMaterial({ map: limeTexture(), roughness: 0.8 }));
    lime.position.set(1.22 + (i % 3) * 0.13, COUNTER_TOP + 0.32, 1.0 + Math.floor(i / 3) * 0.12);
    root.add(lime);
  }
  const cup = mesh(new THREE.CylinderGeometry(0.14, 0.12, 0.3, 14), std(0x1a6a7a, 0.6));
  cup.position.set(-2.0, COUNTER_TOP + 0.15, 0.95);
  root.add(cup);

  // Ledger book "DAFTAR NAMA" (user, 28 Nov 2026): flat on the counter,
  // left end, cover facing up with a readable title + names.
  const ledgerSide = std(0x1d5c2e);
  const ledgerTop = new THREE.MeshStandardMaterial({ map: ledgerTexture(), roughness: 0.9 });
  const ledger = new THREE.Mesh(
    new THREE.BoxGeometry(0.62, 0.05, 0.45),
    [ledgerSide, ledgerSide, ledgerTop, ledgerSide, ledgerSide, ledgerSide],
  );
  ledger.position.set(-2.15, COUNTER_TOP + 0.06, 0.55);
  root.add(ledger);

  // lights: warm daylight (adjusted per scene by setLight)
  const hemi = new THREE.HemisphereLight(0xfff2d8, 0x6a5a48, 1.15);
  root.add(hemi);
  const sun = new THREE.DirectionalLight(0xffe8c0, 1.25);
  sun.position.set(4, 6, 6);
  root.add(sun);
  root.add(new THREE.AmbientLight(0x8a7a68, 0.45));

  return { root, bulb, bulbLight, hemi, sun };
}

// Analog wall clock (for the 29 Nov stories). Hands rotate to the story time.
function buildWallClock(): { group: THREE.Group; setTime: (time: string | null) => void } {
  const group = new THREE.Group();
  const rim = mesh(new THREE.TorusGeometry(0.33, 0.035, 10, 32), std(0x222222, 0.6));
  group.add(rim);
  const face = mesh(new THREE.CircleGeometry(0.32, 32), basic(0xf8f6ee));
  face.position.z = 0.01;
  group.add(face);
  for (let i = 0; i < 12; i++) {
    const tick = mesh(new THREE.BoxGeometry(0.025, i % 3 === 0 ? 0.07 : 0.045, 0.01), basic(0x222222));
    const a = (i / 12) * Math.PI * 2;
    tick.position.set(Math.sin(a) * 0.27, Math.cos(a) * 0.27, 0.02);
    tick.rotation.z = -a;
    group.add(tick);
  }
  const hourHand = new THREE.Group();
  const hh = mesh(new THREE.BoxGeometry(0.035, 0.17, 0.01), basic(0x222222));
  hh.position.y = 0.075;
  hourHand.add(hh);
  // FIX 28 Nov 2026: hands must sit IN FRONT of the clock face (face z=0.01).
  // Previously at z=0 they were hidden behind the face disc, so the clock
  // showed no readable time in the render. 0.022 puts them ahead of the
  // face and the ticks (z=0.02), behind the centre pin (z=0.03).
  hourHand.position.z = 0.022;
  const minHand = new THREE.Group();
  const mh = mesh(new THREE.BoxGeometry(0.025, 0.26, 0.01), basic(0x222222));
  mh.position.y = 0.12;
  minHand.add(mh);
  minHand.position.z = 0.022;
  const pin = mesh(new THREE.CircleGeometry(0.025, 12), basic(0x222222));
  pin.position.z = 0.03;
  group.add(hourHand, minHand, pin);
  const setTime = (time: string | null) => {
    if (!time) { group.visible = false; return; }
    group.visible = true;
    const [h, m] = time.split(":").map(Number);
    hourHand.rotation.z = -(((h % 12) + m / 60) * Math.PI) / 6;
    minHand.rotation.z = -((m * Math.PI) / 30);
  };
  return { group, setTime };
}

// A hand entering the frame from the top (plug a wire / take the fruit).
function buildHand(): THREE.Group {
  const g = new THREE.Group();
  const arm = outlined(new THREE.CylinderGeometry(0.09, 0.1, 0.9, 12), std(SKIN), 1.06);
  arm.position.y = 0.45;
  const hand = mesh(new THREE.SphereGeometry(0.14, 14, 10), std(SKIN));
  hand.scale.set(1, 1.25, 0.7);
  hand.position.y = -0.05;
  g.add(arm, hand);
  return g;
}

// ---------------------------------------------------------------- mystery props
// Every prop is swappable per story (story.ts picks PropKind + PropState).
// apply(state) toggles fresh / wrinkled / failed visuals. The jamJeruk prop
// additionally takes the digital time to display (null = clock stopped).
export type PropHandle = {
  group: THREE.Group;
  apply: (state: PropState, digitalTime?: string | null) => void;
};

function wire(points: [number, number, number][], color: number): THREE.Mesh {
  const curve = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p)));
  return mesh(new THREE.TubeGeometry(curve, 20, 0.012, 6), std(color, 0.6));
}

function buildJamJeruk(): PropHandle {
  const group = new THREE.Group();
  // white plate with a thin blue rim (slightly left of the prop centre)
  const plate = mesh(new THREE.CylinderGeometry(0.38, 0.31, 0.05, 24), std(0xf4f2ea, 0.5));
  plate.position.set(-0.15, 0.025, 0.05);
  const rim = mesh(new THREE.TorusGeometry(0.35, 0.012, 8, 32), std(0x6fb3d8, 0.6));
  rim.rotation.x = Math.PI / 2;
  rim.position.set(-0.15, 0.05, 0.05);
  group.add(plate, rim);
  // two green limes, fresh + wrinkled/pale variants
  const limeMat = new THREE.MeshStandardMaterial({ map: limeTexture(), roughness: 0.8 });
  const freshLimes = new THREE.Group();
  const paleMat = std(0xb8c48a, 0.95);
  const paleLimes = new THREE.Group();
  for (const x of [-0.31, 0.01]) {
    const l = mesh(new THREE.SphereGeometry(0.18, 18, 14), limeMat);
    l.position.set(x, 0.21, 0.05);
    freshLimes.add(l);
    const p = mesh(new THREE.SphereGeometry(0.165, 18, 14), paleMat);
    p.scale.y = 0.88;
    p.position.set(x, 0.19, 0.05);
    paleLimes.add(p);
  }
  paleLimes.visible = false;
  group.add(freshLimes, paleLimes);
  // copper nail in one lime, zinc (grey) nail in the other + wires to the clock.
  // Wires hug the counter (low, thin) so they never cross the character's face.
  const nailCu = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.2, 8), std(0xb87333, 0.45));
  nailCu.position.set(-0.31, 0.36, 0.05);
  const nailZn = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.2, 8), std(0x9aa0a0, 0.45));
  nailZn.position.set(0.01, 0.36, 0.05);
  const wires = new THREE.Group();
  wires.add(
    wire([[-0.31, 0.44, 0.05], [-0.45, 0.2, 0.1], [-0.6, 0.08, 0.1], [-0.78, 0.03, -0.05]], 0xe07b39),
    wire([[0.01, 0.44, 0.05], [-0.15, 0.2, 0.12], [-0.45, 0.06, 0.15], [-0.72, 0.03, -0.05]], 0xf2d230),
    wire([[-0.31, 0.42, 0.1], [-0.4, 0.08, 0.25], [-0.55, 0.06, 0.28]], 0x222222)
  );
  group.add(nailCu, nailZn, wires);
  // loose wires lying on the counter (failed state: the circuit is broken)
  const loose = new THREE.Group();
  loose.add(
    wire([[-0.2, 0.06, 0.25], [0.0, 0.06, 0.32], [0.25, 0.06, 0.28]], 0xe07b39),
    wire([[0.1, 0.06, 0.3], [0.35, 0.06, 0.35]], 0x222222)
  );
  loose.visible = false;
  group.add(loose);
  // small white digital clock LEFT of the plate (reference layout: the clock
  // sits left, the plate centre-right, Bu Tini's raised hand far right).
  // ROUND 2 (21:04 WIB): shifted +0.06 in x — in the v5 proof (detik 5
  // close-up) the clock touched the left frame edge with zero margin;
  // the wires still end inside the clock body, so the circuit still reads.
  const clockG = new THREE.Group();
  clockG.position.set(-0.72, 0.14, -0.12);
  clockG.rotation.y = 0.25;
  clockG.rotation.x = -0.12;
  const clockBody = mesh(new THREE.BoxGeometry(0.42, 0.24, 0.12), std(0xf4f2ea, 0.5));
  clockG.add(clockBody);
  const screenMat = new THREE.MeshBasicMaterial({ map: digitsTexture("07:00") });
  const screen = mesh(new THREE.PlaneGeometry(0.4, 0.18), screenMat);
  screen.position.z = 0.065;
  clockG.add(screen);
  group.add(clockG);

  let lastKey = "";
  const apply = (state: PropState, digitalTime?: string | null) => {
    const dim = state === "layu";
    const key = `${state}|${digitalTime ?? ""}`;
    freshLimes.visible = state === "segar";
    paleLimes.visible = state === "layu";
    nailCu.visible = state !== "gagal";
    nailZn.visible = state !== "gagal";
    wires.visible = state !== "gagal";
    loose.visible = state === "gagal";
    if (key !== lastKey) {
      lastKey = key;
      const t = state === "gagal" ? null : digitalTime ?? null;
      screenMat.map = digitsTexture(t);
      if (dim && screenMat.map) {
        // dim digits: redraw with a duller green
        screenMat.map = digitsTextureDim(t);
      }
      screenMat.needsUpdate = true;
    }
  };
  return { group, apply };
}

// Dim green digits (oranges wrinkling — the clock fades).
function digitsTextureDim(time: string | null): THREE.CanvasTexture {
  return canvasTex(512, 192, (g, w, h) => {
    g.fillStyle = "#16241a";
    g.fillRect(0, 0, w, h);
    if (time) {
      g.fillStyle = "#4a7a3e";
      g.font = "900 120px 'DejaVu Sans Mono', monospace";
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillText(time, w / 2, h / 2 + 6);
    }
  });
}

function buildGelas(): PropHandle {
  const group = new THREE.Group();
  const plate = mesh(new THREE.CylinderGeometry(0.3, 0.24, 0.04, 20), std(0xf4f2ea, 0.5));
  plate.position.y = 0.02;
  group.add(plate);
  const glass = mesh(
    new THREE.CylinderGeometry(0.16, 0.14, 0.36, 18),
    new THREE.MeshStandardMaterial({ color: 0xdff0f0, transparent: true, opacity: 0.4, roughness: 0.15 })
  );
  glass.position.y = 0.22;
  group.add(glass);
  // condensation droplets (fresh state only)
  const drops = new THREE.Group();
  for (let i = 0; i < 22; i++) {
    const a = rnd() * Math.PI * 2;
    const y = 0.08 + rnd() * 0.26;
    const d = mesh(new THREE.SphereGeometry(0.012 + rnd() * 0.01, 8, 6), basic(0xffffff));
    d.position.set(Math.cos(a) * 0.165, y, Math.sin(a) * 0.165);
    drops.add(d);
  }
  group.add(drops);
  // cold-water jar (gentong) next to the glass
  const jar = mesh(new THREE.CylinderGeometry(0.3, 0.26, 0.5, 16), std(0x6a4a2e, 0.9));
  jar.position.set(-0.62, 0.25, -0.05);
  const water = mesh(new THREE.CircleGeometry(0.26, 16), basic(0x3a7aa8));
  water.rotation.x = -Math.PI / 2;
  water.position.set(-0.62, 0.5, -0.05);
  group.add(jar, water);
  const apply = (state: PropState) => {
    drops.visible = state === "segar";
  };
  return { group, apply };
}

function buildSendok(): PropHandle {
  const group = new THREE.Group();
  // old iron spoon
  const bowl = mesh(new THREE.SphereGeometry(0.15, 16, 10), std(0x8a8d90, 0.45));
  bowl.scale.set(1, 0.4, 1.5);
  bowl.position.set(0, 0.07, 0.1);
  const handle = mesh(new THREE.BoxGeometry(0.05, 0.02, 0.4), std(0x8a8d90, 0.45));
  handle.position.set(0, 0.07, -0.22);
  group.add(bowl, handle);
  // horseshoe magnet standing next to the spoon
  const magnet = mesh(new THREE.TorusGeometry(0.13, 0.035, 10, 20, Math.PI), std(0xc03028, 0.5));
  magnet.position.set(0.42, 0.13, -0.05);
  magnet.rotation.z = 0;
  group.add(magnet);
  // small nails: stuck on the spoon (fresh) vs lying on the counter (failed)
  const nailsOn = new THREE.Group();
  const nailsOff = new THREE.Group();
  for (let i = 0; i < 3; i++) {
    const n = mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.13, 6), std(0x6a6d70, 0.4));
    n.position.set(-0.08 + i * 0.08, 0.13, 0.08 + (i % 2) * 0.06);
    n.rotation.z = (i - 1) * 0.35;
    nailsOn.add(n);
    const m = mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.13, 6), std(0x6a6d70, 0.4));
    m.rotation.x = Math.PI / 2;
    m.rotation.z = 0.4 + i * 0.5;
    m.position.set(0.15 + i * 0.12, 0.03, 0.32);
    nailsOff.add(m);
  }
  nailsOff.visible = false;
  group.add(nailsOn, nailsOff);
  const apply = (state: PropState) => {
    nailsOn.visible = state === "segar";
    nailsOff.visible = state === "gagal";
  };
  return { group, apply };
}

function buildTape(): PropHandle {
  const group = new THREE.Group();
  const basket = mesh(new THREE.CylinderGeometry(0.42, 0.34, 0.26, 16), new THREE.MeshStandardMaterial({ map: weaveTexture(), roughness: 1 }));
  basket.position.y = 0.13;
  group.add(basket);
  // banana-leaf bundle, slightly open when fresh
  const leaf = mesh(new THREE.SphereGeometry(0.34, 16, 10), std(0x3a6a2a, 0.9));
  leaf.scale.set(1, 0.5, 0.8);
  leaf.position.y = 0.34;
  group.add(leaf);
  // soft moist tape (fresh) vs hard dry tape (failed)
  const fresh = new THREE.Group();
  const failed = new THREE.Group();
  for (let i = 0; i < 4; i++) {
    const t = mesh(new THREE.BoxGeometry(0.15, 0.07, 0.12), std(0xf2e6b8, 0.7));
    t.position.set(-0.15 + (i % 2) * 0.3, 0.42, -0.08 + Math.floor(i / 2) * 0.16);
    t.rotation.y = (i - 1.5) * 0.3;
    fresh.add(t);
    const d = mesh(new THREE.BoxGeometry(0.12, 0.05, 0.1), std(0xb89a6a, 0.95));
    d.position.set(-0.12 + (i % 2) * 0.24, 0.4, -0.06 + Math.floor(i / 2) * 0.14);
    d.rotation.y = (i - 1.5) * 0.4;
    failed.add(d);
  }
  failed.visible = false;
  group.add(fresh, failed);
  const apply = (state: PropState) => {
    fresh.visible = state === "segar";
    failed.visible = state === "gagal";
    leaf.rotation.z = state === "segar" ? 0.25 : 0;
    leaf.position.x = state === "segar" ? -0.08 : 0;
  };
  return { group, apply };
}

function buildTanaman(): PropHandle {
  const group = new THREE.Group();
  const pot = mesh(new THREE.CylinderGeometry(0.24, 0.18, 0.3, 16), std(0xb06030, 0.85));
  pot.position.y = 0.15;
  const soil = mesh(new THREE.CircleGeometry(0.21, 16), std(0x3a2618, 1));
  soil.rotation.x = -Math.PI / 2;
  soil.position.y = 0.3;
  group.add(pot, soil);
  const sprout = new THREE.Group();
  sprout.position.y = 0.3;
  const stem = mesh(new THREE.CylinderGeometry(0.028, 0.035, 0.5, 8), std(0x4a8a3a, 0.9));
  stem.position.y = 0.25;
  sprout.add(stem);
  const leafMat = std(0x4a9a3a, 0.9);
  const leafMatPale = std(0xa8b88a, 0.95);
  const leaves: THREE.Mesh[] = [];
  for (let i = 0; i < 3; i++) {
    const leaf = mesh(new THREE.SphereGeometry(0.11, 12, 8), leafMat);
    leaf.scale.set(1, 0.35, 1.8);
    const a = (i / 3) * Math.PI * 2;
    leaf.position.set(Math.cos(a) * 0.12, 0.52, Math.sin(a) * 0.12);
    leaf.rotation.y = -a;
    leaf.rotation.x = -0.5; // angled up toward the lamp
    sprout.add(leaf);
    leaves.push(leaf);
  }
  group.add(sprout);
  const apply = (state: PropState) => {
    const failed = state === "gagal";
    sprout.rotation.z = failed ? 0.75 : 0;
    sprout.rotation.x = failed ? 0.2 : 0;
    for (const l of leaves) (l.material as THREE.MeshStandardMaterial) = failed ? leafMatPale : leafMat;
  };
  return { group, apply };
}

function buildKain(): PropHandle {
  const group = new THREE.Group();
  // bowl of water
  const bowl = mesh(new THREE.CylinderGeometry(0.3, 0.22, 0.18, 18), std(0x2a5a8a, 0.6));
  bowl.position.set(0.1, 0.09, 0.1);
  const water = mesh(new THREE.CircleGeometry(0.26, 18), basic(0x4a8ab0));
  water.rotation.x = -Math.PI / 2;
  water.position.set(0.1, 0.17, 0.1);
  group.add(bowl, water);
  // cloth on a small stand: two posts + a stick, cloth draped over it
  const postMat = std(0x6a4a2e, 0.9);
  for (const x of [-0.35, 0.35]) {
    const post = mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.75, 8), postMat);
    post.position.set(x, 0.38, -0.15);
    group.add(post);
  }
  const stick = mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.8, 8), postMat);
  stick.rotation.z = Math.PI / 2;
  stick.position.set(0, 0.75, -0.15);
  group.add(stick);
  // wet cloth: dark at the bottom (in the water) fading to dry light at top
  const wetTex = canvasTex(128, 256, (g, w, h) => {
    const grad = g.createLinearGradient(0, 0, 0, h);
    grad.addColorStop(0, "#e8e0cc");
    grad.addColorStop(0.55, "#b8c0b8");
    grad.addColorStop(1, "#5a7a8a");
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
  });
  const dryTex = canvasTex(128, 256, (g, w, h) => {
    g.fillStyle = "#e8e0cc";
    g.fillRect(0, 0, w, h);
  });
  const clothMat = new THREE.MeshStandardMaterial({ map: wetTex, roughness: 0.95, side: THREE.DoubleSide });
  const cloth = mesh(new THREE.PlaneGeometry(0.5, 0.72), clothMat);
  cloth.position.set(0, 0.42, -0.15);
  group.add(cloth);
  const apply = (state: PropState) => {
    if (state === "segar") {
      clothMat.map = wetTex;
      cloth.position.y = 0.42; // bottom end dips into the bowl
    } else {
      clothMat.map = dryTex;
      cloth.position.y = 0.52; // raised: the end no longer touches the water
    }
    clothMat.needsUpdate = true;
  };
  return { group, apply };
}

// ROUND 3 keyframe poses — see poseChar. Each action cycles through 4
// extreme poses; shot k travels extreme[k] -> extreme[k+1]. Arm convention:
// armRX 0 = hanging down, -1.5 = horizontal forward, -2.65 = straight up;
// armRZ + = swung out to the side. headY + / - = turned opposite ways.
type Pose = {
  headY?: number; headX?: number;
  armRX?: number; armRZ?: number; armLX?: number; armLZ?: number;
  bodyY?: number; bodyX?: number; posX?: number; posY?: number;
};
const POSE_KEYS: Record<string, Pose[]> = {
  holdLimes: [
    // E0: arm down at the counter, head far LEFT, shifted left along counter
    { armRX: -0.5, armRZ: 0.2, headY: 0.7, headX: 0.05, bodyY: 0.1, bodyX: 0.02, posX: -0.12 },
    // E1: arm STRAIGHT UP with the limes, head FRONT, leaning forward
    { armRX: -2.65, armRZ: 0.75, headY: 0, headX: 0, bodyY: 0, bodyX: 0.12, posX: 0 },
    // E2: arm UP BESIDE THE HEAD (ref195 fork pose), head far RIGHT
    { armRX: -2.2, armRZ: 1.15, headY: -0.65, headX: 0.05, bodyY: -0.15, bodyX: 0.05, posX: 0.12 },
    // E3: arm sweeping down mid-way, head FRONT
    { armRX: -1.4, armRZ: -0.1, headY: 0, headX: 0.1, bodyY: 0.05, bodyX: 0.08, posX: 0 },
  ],
  point: [
    { armRX: -0.4, armRZ: 0, headY: 0.6, bodyY: 0.1 },
    // fully extended point, head turned to the point
    { armRX: -1.6, armRZ: -0.1, headY: -0.5, bodyY: -0.2 },
    { armRX: -1.6, armRZ: 0.5, headY: -0.2, headX: -0.1, bodyY: -0.1 },
    { armRX: -0.8, armRZ: 0.1, headY: 0.4, bodyY: 0.15 },
  ],
  nod: [
    { headX: 0.35, headY: 0.4, bodyX: 0.05 },
    { headX: -0.15, headY: -0.4, bodyX: 0 },
    { headX: 0.3, headY: -0.1, bodyX: 0.08 },
    { headX: 0, headY: 0.5, bodyX: 0.02 },
  ],
  shakeHead: [
    { headY: 0.7, headX: 0.05 },
    { headY: -0.7, headX: 0.05 },
    { headY: 0.7, headX: 0.18 },
    { headY: -0.7, headX: -0.05 },
  ],
  armsCrossed: [
    // arms stay crossed; the head + torso do the travelling
    { armLX: -0.9, armLZ: 0.7, armRX: -0.9, armRZ: -0.7, headY: 0.65, bodyY: 0.1 },
    { armLX: -0.9, armLZ: 0.7, armRX: -0.9, armRZ: -0.7, headY: -0.65, bodyY: -0.1 },
    { armLX: -0.9, armLZ: 0.7, armRX: -0.9, armRZ: -0.7, headY: 0.3, headX: 0.12, bodyX: 0.08 },
    { armLX: -0.9, armLZ: 0.7, armRX: -0.9, armRZ: -0.7, headY: -0.3, headX: -0.05, bodyX: 0 },
  ],
  lookClock: [
    { headY: -0.5, headX: -0.2, bodyY: -0.1 },
    { headY: 0.5, headX: 0.15, bodyY: 0.1 },
    { headY: -0.2, headX: -0.28, bodyY: -0.05 },
    { headY: 0.2, headX: 0.08, bodyY: 0 },
  ],
  wave: [
    { armRX: -2.0, armRZ: -0.6, headY: 0.4, bodyY: 0.08 },
    { armRX: -2.0, armRZ: 0.6, headY: -0.4, bodyY: -0.08 },
    { armRX: -2.4, armRZ: 0, headY: 0, headX: -0.08 },
    { armRX: -1.6, armRZ: 0.5, headY: -0.2, bodyY: -0.05 },
  ],
  leanIn: [
    { bodyX: 0.22, headX: 0.25, armLX: -0.9, armRX: -0.9, headY: 0.3 },
    { bodyX: 0, headX: -0.05, armLX: -0.2, armRX: -0.2, headY: -0.3 },
    { bodyX: 0.18, headX: 0.15, armLX: -0.7, armRX: -0.7, headY: 0.5 },
    { bodyX: 0.05, headX: 0, armLX: -0.4, armRX: -0.4, headY: -0.5 },
  ],
  idle: [
    { headY: 0.6, headX: 0.05, armRX: -0.2, armLX: -0.2, bodyY: 0.05 },
    { headY: -0.6, headX: 0, armRX: -0.9, armLX: -0.5, bodyY: -0.1 },
    { headY: 0.2, headX: 0.2, armRX: -0.5, armLX: -0.3, bodyY: 0 },
    { headY: -0.2, headX: -0.1, armRX: -0.1, armLX: -0.6, bodyY: 0.12, posX: 0.1 },
  ],
};

// ---------------------------------------------------------------- world
export class BuTiniWorld {
  root = new THREE.Group();
  background = new THREE.Color(0xf2e8d0);
  private tini: BuTiniChar;
  private fajar: BuTiniChar;
  private ibuWati: BuTiniChar;
  private ibuSari: BuTiniChar;
  private ibuNinik: BuTiniChar;
  private slamet: BuTiniChar;
  private props: Record<PropKind, PropHandle>;
  private wallClock: { group: THREE.Group; setTime: (t: string | null) => void };
  private hand: THREE.Group;
  private limesInHand: THREE.Group;
  private warung: ReturnType<typeof buildWarung>;
  private camTarget = new THREE.Vector3();
  private lastScene = -1;

  constructor() {
    const root = this.root;
    this.warung = buildWarung();
    root.add(this.warung.root);

    // wall clock (analog, for the 29 Nov stories; hidden when the story
    // uses the digital orange clock instead)
    // Position (28 Nov 2026): x=2.65, y=3.15 — clear of the shelf (ends x=2.2)
    // and of the clothesline (starts x=3.3). Previously at (2.35, 2.95) the
    // shelf board crossed the clock's left edge (seen in the frame-450 still).
    this.wallClock = buildWallClock();
    this.wallClock.group.position.set(2.65, 3.15, -2.55);
    root.add(this.wallClock.group);

    // characters (built once, posed per scene)
    this.tini = buildChar("tini");
    this.fajar = buildChar("fajar");
    this.ibuWati = buildChar("ibu", 0xe8a87c, 0xe8b48a, ["#7fb03a", "#f2d230"]);
    this.ibuSari = buildChar("ibu", 0x3a9e9e, 0xe8a87c, ["#e07b39", "#f2d230"]);
    this.ibuNinik = buildChar("ibu", 0xe8d27a, 0x9a7ac8, ["#3a7ac8", "#f2d230"]);
    this.slamet = buildChar("slamet");
    for (const c of [this.tini, this.fajar, this.ibuWati, this.ibuSari, this.ibuNinik, this.slamet]) {
      root.add(c.group);
    }
    // two limes Bu Tini holds in her raised hand (scene 2)
    this.limesInHand = new THREE.Group();
    for (const [x, y] of [[-0.07, -0.11], [0.08, -0.07]] as const) {
      const l = mesh(new THREE.SphereGeometry(0.11, 12, 8), new THREE.MeshStandardMaterial({ map: limeTexture(), roughness: 0.8 }));
      l.position.set(x, y, 0.03);
      this.limesInHand.add(l);
    }
    this.limesInHand.visible = false;
    this.tini.handR.add(this.limesInHand);

    // all six mystery props (only the story's active one is visible)
    this.props = {
      jamJeruk: buildJamJeruk(),
      gelas: buildGelas(),
      sendok: buildSendok(),
      tape: buildTape(),
      tanaman: buildTanaman(),
      kain: buildKain(),
    };
    for (const p of Object.values(this.props)) {
      p.group.position.set(0.3, COUNTER_TOP, 0.95);
      p.group.visible = false;
      root.add(p.group);
    }

    // hand entering from the top of frame
    this.hand = buildHand();
    this.hand.visible = false;
    root.add(this.hand);
  }

  private charByKey(key: string): BuTiniChar {
    switch (key) {
      case "tini": return this.tini;
      case "fajar": return this.fajar;
      case "wati": return this.ibuWati;
      case "sari": return this.ibuSari;
      case "ninik": return this.ibuNinik;
      case "slamet": return this.slamet;
      default: return this.tini;
    }
  }

  private setLight(kind: string) {
    const W = this.warung;
    if (kind === "siang") {
      W.hemi.intensity = 1.35; W.hemi.color.set(0xffffff);
      W.sun.intensity = 1.5; W.sun.color.set(0xfff8e8);
      W.bulbLight.intensity = 0.6;
    } else if (kind === "sore") {
      W.hemi.intensity = 1.05; W.hemi.color.set(0xffd9a0);
      W.sun.intensity = 1.3; W.sun.color.set(0xffc878);
      W.bulbLight.intensity = 1.8;
    } else if (kind === "malam") {
      W.hemi.intensity = 0.55; W.hemi.color.set(0x5a6a8a);
      W.sun.intensity = 0.45; W.sun.color.set(0x8a9ac0);
      W.bulbLight.intensity = 3.2;
    } else {
      // pagi (default)
      W.hemi.intensity = 1.15; W.hemi.color.set(0xfff2d8);
      W.sun.intensity = 1.25; W.sun.color.set(0xffe8c0);
      W.bulbLight.intensity = 1.2;
    }
  }

  // ROUND 3 (user, 27 Nov 22:04 WIB — "Gerakannya masih kurang", penolakan
  // KETIGA): amplifying the sinusoid twice did NOT work. Study of the
  // reference video (/tmp/studi-referensi/): the reference is NOT a
  // character swaying continuously — it is a chain of SHOTS changing every
  // ~2 s, each with a CLEARLY DIFFERENT pose, and the readable motion is
  // DISCRETE BIG ACTIONS (giant hand entering from the top of frame and
  // descending to touch the lime, ref15.jpg; Bu Tini lifting a fork HIGH
  // beside her head, ref195.jpg; a fully extended pointing arm), each HELD
  // at an extreme readable pose — never an oscillation around one middle
  // pose. A sinusoid of ANY amplitude reads as "still" to the eye.
  // NEW MODEL: KEYFRAME POSES per shot. Every action defines a cycle of 4
  // extreme poses (POSE_KEYS). Inside shot k the character travels from
  // extreme[k] to extreme[k+1] with an ease in-out, finishing the travel
  // at ~85% of the shot and HOLDING the end pose for the last ~15% — like
  // the reference holding its poses. The end of shot k IS the start of
  // shot k+1, so there is no pop at the camera cut, but every shot still
  // has a clearly different start and end pose. Only a tiny breathing
  // wobble (±0.03 rad) remains as a complement — never the main driver.
  // Mouths stay closed.
  private poseChar(c: BuTiniChar, action: string | undefined, t: number, phase: number, shotIdx: number, lu: number) {
    // reset pose every frame (update() mutates rotations each frame)
    c.head.rotation.set(0, 0, 0);
    c.armL.rotation.set(0, 0, 0);
    c.armR.rotation.set(0, 0, 0);
    c.group.rotation.x = 0;
    this.limesInHand.visible = false;

    const keys = POSE_KEYS[action ?? "idle"] ?? POSE_KEYS.idle;
    const a = keys[shotIdx % keys.length];
    const b = keys[(shotIdx + 1) % keys.length];
    // ease in-out inside the shot; travel done at 85%, end pose held after
    const e = smooth(clamp01(lu / 0.85));
    const g = (x: number | undefined, y: number | undefined) => lerp(x ?? 0, y ?? 0, e);
    c.head.rotation.y = g(a.headY, b.headY);
    c.head.rotation.x = g(a.headX, b.headX);
    c.armR.rotation.x = g(a.armRX, b.armRX);
    c.armR.rotation.z = g(a.armRZ, b.armRZ);
    c.armL.rotation.x = g(a.armLX, b.armLX);
    c.armL.rotation.z = g(a.armLZ, b.armLZ);
    c.group.rotation.y += g(a.bodyY, b.bodyY);
    c.group.rotation.x = g(a.bodyX, b.bodyX);
    c.group.position.x += g(a.posX, b.posX);
    c.group.position.y += g(a.posY, b.posY);
    if (action === "holdLimes") this.limesInHand.visible = true;

    // tiny breathing wobble ONLY — a complement, never the main driver
    c.head.rotation.y += Math.sin(t * 0.03 + phase) * 0.03;
    c.head.rotation.x += Math.sin(t * 0.037 + phase + 0.8) * 0.02;
    c.group.rotation.z = Math.sin(t * 0.03 + phase) * 0.02;
    c.group.position.y += Math.sin(t * 0.03 + phase + 1.0) * 0.02;
  }

  // Camera cuts at VO pauses: every gap >= 0.2 s between two captions
  // inside a scene becomes a hard cut to the next shot (story.ts `shots`).
  // Shots shorter than 1.2 s are merged away (a flash cut reads as a
  // glitch), and a scene with no VO at all (silent tail) still gets one
  // mid-scene cut. Max 3 cuts (4 shots) per scene.
  private cutFrames: Record<number, number[]> = {};
  private cutFramesFor(sceneId: number): number[] {
    const cached = this.cutFrames[sceneId];
    if (cached) return cached;
    const startS = ((sceneId - 1) * SCENE_FRAMES) / FPS;
    const endS = startS + SCENE_FRAMES / FPS;
    const MIN_SHOT = 1.2;
    const cuts: number[] = [];
    let shotStart = startS;
    for (let i = 0; i < CAPTIONS.length - 1; i++) {
      const g0 = CAPTIONS[i].end;
      const g1 = CAPTIONS[i + 1].start;
      if (g1 - g0 < 0.2) continue;
      const mid = (g0 + g1) / 2;
      if (mid <= startS || mid >= endS) continue;
      if (mid - shotStart < MIN_SHOT) continue;
      cuts.push(mid);
      shotStart = mid;
    }
    while (cuts.length > 0 && endS - cuts[cuts.length - 1] < MIN_SHOT) cuts.pop();
    if (cuts.length === 0) cuts.push(startS + SCENE_FRAMES / FPS / 2);
    const rel = cuts.slice(0, 3).map((s) => Math.round((s - startS) * FPS));
    this.cutFrames[sceneId] = rel;
    return rel;
  }

  private setCam(cam: THREE.PerspectiveCamera, pos: [number, number, number], target: [number, number, number], push: number, u: number) {
    // ROUND 2 (user, 27 Nov 21:04 WIB): close-up shots (camera < 4.6 units
    // from target) are pulled back 12% — in the v5 proof the digital clock
    // touched the left frame edge in the scene-2 close-up with zero margin.
    // Pulling back widens every close-up slightly, so the clock (and any
    // edge prop) keeps a margin; medium/wide shots are untouched.
    let px0 = pos[0], py0 = pos[1], pz0 = pos[2];
    const dx = pos[0] - target[0], dy = pos[1] - target[1], dz = pos[2] - target[2];
    const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
    if (dist < 4.6) {
      px0 = target[0] + dx * 1.12;
      py0 = target[1] + dy * 1.12;
      pz0 = target[2] + dz * 1.12;
    }
    const k = smooth(u) * push;
    const px = lerp(px0, target[0], k * 0.35);
    const py = lerp(py0, target[1], k * 0.35);
    const pz = lerp(pz0, target[2], k);
    cam.position.set(px, py, pz);
    this.camTarget.set(target[0], target[1], target[2]);
    cam.lookAt(this.camTarget);
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES;
    const u = t / SCENE_FRAMES;
    const scene = STORY.scenes[sceneId - 1];
    if (!scene) return;
    this.setLight(scene.light);

    // camera shots first: the pose model is keyframed PER SHOT, so the
    // character loop below needs shotIdx + shot progress (lu) up front.
    // Hard cuts between shots at VO pauses (caption gaps) — the
    // framing/angle changes at every beat, never one static frame for a
    // whole scene. Each shot keeps its own slow push-in (see cutFramesFor).
    const cuts = this.cutFramesFor(sceneId);
    let shotIdx = 0;
    let shotStart = 0;
    for (const cf of cuts) {
      if (t >= cf) { shotIdx++; shotStart = cf; }
    }
    const shots = scene.shots ?? [scene.cam];
    const shot = shots[Math.min(shotIdx, shots.length - 1)];
    const shotEnd = shotIdx < cuts.length ? cuts[shotIdx] : SCENE_FRAMES;
    const shotLen = Math.max(1, shotEnd - shotStart);
    const lu = clamp01((t - shotStart) / shotLen);

    // characters
    for (const c of [this.tini, this.fajar, this.ibuWati, this.ibuSari, this.ibuNinik, this.slamet]) {
      c.group.visible = false;
    }
    for (const spec of scene.chars) {
      const c = this.charByKey(spec.key);
      c.group.visible = true;
      c.group.position.set(spec.x, spec.y ?? 0, spec.z ?? -0.15);
      c.group.rotation.y = spec.ry ?? 0;
      setExpr(c, spec.expr ?? "calm");
      // per-character phase so characters in the same scene never move in
      // lockstep (gossip scene: Wati/Sari/Ninik each sway on their own beat)
      const PHASE: Record<string, number> = { tini: 0, fajar: 1.7, wati: 3.1, sari: 0.9, ninik: 2.4, slamet: 4.2 };
      this.poseChar(c, spec.action, t, PHASE[spec.key] ?? 0, shotIdx, lu);
    }

    // mystery prop (only the active one visible; state per scene)
    for (const [kind, p] of Object.entries(this.props)) {
      const active = kind === scene.prop;
      p.group.visible = active;
      if (active) p.apply(scene.propState, scene.digitalTime ?? null);
    }
    // "take" hand: the oranges are taken near the end of the scene
    if (scene.hand === "take" && scene.prop === "jamJeruk" && u > 0.65) {
      this.props.jamJeruk.apply("gagal", null);
    }

    // wall clock (analog) — hidden when the story uses the digital clock
    this.wallClock.setTime(scene.clockTime ?? null);

    // hand entering from the top (reference: the giant hand, ref15.jpg).
    // handShot (scene 2 only): the hand is present during ONE shot and
    // descends from above the frame to the prop WITHIN that shot; without
    // handShot the hand descends over the whole scene (scenes 6/8).
    if (scene.hand) {
      const hx = scene.handX ?? 0.35;
      if (scene.handShot !== undefined) {
        if (shotIdx === scene.handShot) {
          this.hand.visible = true;
          const hy = lerp(3.4, 1.75, smooth(clamp01(lu / 0.85)));
          this.hand.position.set(hx, hy, 1.35);
          this.hand.rotation.z = 0.15;
        } else {
          this.hand.visible = false;
        }
      } else {
        this.hand.visible = true;
        const hy = lerp(3.4, 1.75, smooth(u * 1.4));
        this.hand.position.set(hx, hy, 1.35);
        this.hand.rotation.z = 0.15;
      }
    } else {
      this.hand.visible = false;
    }

    this.setCam(cam, shot.pos, shot.target, shot.push ?? 0.06, lu);
    void this.lastScene;
    this.lastScene = sceneId;
  }
}
