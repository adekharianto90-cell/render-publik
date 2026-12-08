// Seruling Kebun Pisang — mango-style world, built from three.js primitives.
// STYLE (locked, from the user's uploaded mango video + detik35.jpg):
//   - Characters: BIG round head (sphere) + dome body (half-sphere), flat colours,
//     soft shading only — NO bean-head cards, NO realistic detail, NO wrinkles.
//   - Face: white round eyes + tiny black dot pupils, tiny nose, small LINE mouth
//     (closed, never opens — no lip-sync), thin BLACK outline (inverted hull).
//   - Night: dark-blue sky gradient + crescent moon + stars, banana grove with
//     softly shaded big green leaves, background softened by fog (blur feel).
//   - Movement is REAL and in-code (walk, head turn, nod, peek, flute fingers),
//     posed deterministically from the frame number — never a still image + zoom.
// This deliberately does NOT reuse the bridge post chain (ink/lens/bloom/grade):
// that chain is tuned for the bridge look; the mango look is flat + thin outline,
// which the inverted-hull outlines + fog + hemisphere/moon light already give,
// at a fraction of the render cost.
import * as THREE from "three";

export const FPS = 30;
export const SCENE_FRAMES = 300; // 10 s per scene

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const smooth = (x: number) => { const t = clamp01(x); return t * t * (3 - 2 * t); };

const std = (color: number, rough = 0.95) =>
  new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0 });
const basic = (color: number) => new THREE.MeshBasicMaterial({ color });

// Inverted-hull outline: a slightly larger black back-sided copy of the mesh.
function outlined(geo: THREE.BufferGeometry, mat: THREE.Material, s = 1.045): THREE.Group {
  const g = new THREE.Group();
  const m = new THREE.Mesh(geo, mat);
  const h = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0x0d0d0d, side: THREE.BackSide }));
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

// ---------------------------------------------------------------- characters
export type CharKind = "pemuda" | "kakek" | "warga";
export type MangoChar = {
  group: THREE.Group;
  head: THREE.Group;
  armL: THREE.Group;
  armR: THREE.Group;
  legL: THREE.Group;
  legR: THREE.Group;
  mouthLine: THREE.Object3D;
  mouthSmile: THREE.Object3D;
  fingers: THREE.Mesh[];
  flute: THREE.Group | null;
  flash: THREE.Group | null; // flashlight + beam (pemuda only)
  shadow: THREE.Mesh;
};

const SKIN = 0xc68f5e;
const HAIR_BLACK = 0x1a1512;
const PANTS = 0x2e2620;

function buildChar(kind: CharKind, shirt: number, hijab?: number): MangoChar {
  const group = new THREE.Group();
  const HEAD_R = 0.5;
  const NECK_Y = 0.8; // head-group pivot (neck)
  const HEAD_CY = 0.22; // head sphere centre above the pivot

  // fake soft contact shadow (no shadow maps in software rendering)
  const shadow = mesh(
    new THREE.CircleGeometry(0.55, 24),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false })
  );
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.012;
  group.add(shadow);

  // legs (short, dark) — pivot at hip y=0.30
  const mkLeg = (x: number) => {
    const leg = new THREE.Group();
    leg.position.set(x, 0.3, 0);
    const cyl = mesh(new THREE.CylinderGeometry(0.07, 0.08, 0.34, 10), std(PANTS));
    cyl.position.y = -0.15;
    const foot = mesh(new THREE.SphereGeometry(0.09, 12, 8), std(0x241c15));
    foot.scale.set(1, 0.55, 1.35);
    foot.position.set(0, -0.31, 0.04);
    leg.add(cyl, foot);
    group.add(leg);
    return leg;
  };
  const legL = mkLeg(-0.18);
  const legR = mkLeg(0.18);

  // body: dome (half sphere), shirt colour
  const body = outlined(new THREE.SphereGeometry(0.52, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2), std(shirt), 1.04);
  body.position.y = 0.28;
  group.add(body);

  // head group (pivot at neck so nod/turn rotate around the neck)
  const head = new THREE.Group();
  head.position.y = NECK_Y;
  group.add(head);
  const skull = outlined(new THREE.SphereGeometry(HEAD_R, 28, 20), std(SKIN), 1.035);
  skull.position.y = HEAD_CY;
  head.add(skull);

  // eyes
  const eyeY = HEAD_CY + 0.06;
  const eyeZ = 0.4;
  const mkEye = (x: number) => {
    const e = new THREE.Group();
    e.position.set(x, eyeY, eyeZ);
    const white = mesh(new THREE.SphereGeometry(0.085, 16, 12), std(0xffffff, 0.6));
    const pupil = mesh(new THREE.SphereGeometry(0.038, 12, 8), basic(0x111111));
    pupil.position.z = 0.075;
    e.add(white, pupil);
    head.add(e);
    return e;
  };
  // nose
  const nose = mesh(new THREE.SphereGeometry(0.035, 10, 8), std(0xa06a42));
  nose.position.set(0, HEAD_CY - 0.08, 0.48);
  head.add(nose);
  // mouth: closed line (default) + smile variant (hidden unless a scene asks)
  const mouthLine = mesh(new THREE.BoxGeometry(0.13, 0.02, 0.03), basic(0x1a1210));
  mouthLine.position.set(0, HEAD_CY - 0.22, 0.44);
  head.add(mouthLine);
  const mouthSmile = mesh(new THREE.TorusGeometry(0.07, 0.014, 8, 16, Math.PI), basic(0x1a1210));
  mouthSmile.position.set(0, HEAD_CY - 0.2, 0.45);
  mouthSmile.rotation.z = Math.PI; // lower half = smile curve
  mouthSmile.visible = false;
  head.add(mouthSmile);

  if (kind === "kakek") {
    // closed eyes: small downward curves instead of open eyes
    const mkClosed = (x: number) => {
      const c = mesh(new THREE.TorusGeometry(0.08, 0.018, 8, 16, Math.PI), basic(0x1a1210));
      c.position.set(x, eyeY + 0.06, 0.45);
      c.rotation.z = Math.PI;
      head.add(c);
    };
    mkClosed(-0.19);
    mkClosed(0.19);
    // white hair cap + white moustache
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 0.8), std(0xd8d2c4, 0.9));
    hair.position.set(0, HEAD_CY + 0.04, -0.03);
    head.add(hair);
    const moL = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0xf2f0ea, 0.9));
    moL.scale.set(1.7, 0.55, 0.7);
    moL.position.set(-0.075, HEAD_CY - 0.15, 0.46);
    const moR = moL.clone();
    moR.position.x = 0.075;
    head.add(moL, moR);
  } else {
    mkEye(-0.19);
    mkEye(0.19);
    if (kind === "pemuda") {
      // short black hair cap (top + back, forehead left open)
      const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.25), std(HAIR_BLACK, 0.85));
      hair.position.set(0, HEAD_CY + 0.03, -0.04);
      hair.rotation.x = -0.12;
      head.add(hair);
    } else if (hijab !== undefined) {
      // hijab: sphere shell covering top/back/sides, front wedge left open for the face.
      // In three.js sphere params, +z (the face direction) is phi = PI/2.
      const gap = 1.6;
      const hj = outlined(
        new THREE.SphereGeometry(0.55, 28, 18, Math.PI / 2 + gap / 2, Math.PI * 2 - gap, 0, 2.1),
        std(hijab, 0.9),
        1.04
      );
      hj.position.set(0, HEAD_CY + 0.02, -0.02);
      head.add(hj);
    }
  }

  // arms — pivot at shoulder
  const mkArm = (x: number) => {
    const arm = new THREE.Group();
    arm.position.set(x, 0.68, 0);
    const cyl = mesh(new THREE.CylinderGeometry(0.06, 0.055, 0.5, 10), std(shirt));
    cyl.position.y = -0.25;
    const hand = mesh(new THREE.SphereGeometry(0.075, 12, 8), std(SKIN));
    hand.position.y = -0.52;
    arm.add(cyl, hand);
    group.add(arm);
    return arm;
  };
  const armL = mkArm(-0.44);
  const armR = mkArm(0.44);

  let flute: THREE.Group | null = null;
  let fingers: THREE.Mesh[] = [];
  if (kind === "kakek") {
    // bamboo flute held horizontally at the mouth, both hands on it
    flute = new THREE.Group();
    flute.position.set(0.08, 1.02, 0.52);
    const tube = mesh(new THREE.CylinderGeometry(0.04, 0.04, 0.62, 12), std(0xc9a86a, 0.8));
    tube.rotation.z = Math.PI / 2;
    flute.add(tube);
    for (let i = 0; i < 3; i++) {
      const fg = mesh(new THREE.BoxGeometry(0.04, 0.025, 0.04), std(SKIN));
      fg.position.set(-0.1 + i * 0.09, 0.05, 0.03);
      flute.add(fg);
      fingers.push(fg);
    }
    group.add(flute);
  }

  let flash: THREE.Group | null = null;
  if (kind === "pemuda") {
    // flashlight in the right hand + visible light cone
    flash = new THREE.Group();
    flash.position.set(0, -0.55, 0.06);
    const bodyF = mesh(new THREE.CylinderGeometry(0.085, 0.095, 0.3, 14), std(0xd7d9dc, 0.5));
    bodyF.rotation.x = Math.PI / 2;
    const lens = mesh(new THREE.CircleGeometry(0.072, 16), new THREE.MeshBasicMaterial({ color: 0xfff6cf, fog: false }));
    lens.position.z = 0.16;
    const beam = mesh(
      new THREE.ConeGeometry(0.6, 4.2, 20, 1, true),
      new THREE.MeshBasicMaterial({ color: 0xffe9a8, transparent: true, opacity: 0.3, alphaMap: beamTexture(), blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false, fog: false })
    );
    beam.rotation.x = -Math.PI / 2; // apex at the lens, base forward
    beam.position.z = 2.1 + 0.16;
    const glow = new THREE.PointLight(0xffdf8a, 6, 7, 2);
    glow.position.z = 0.3;
    flash.add(bodyF, lens, beam, glow);
    armR.add(flash);
  }

  return { group, head, armL, armR, legL, legR, mouthLine, mouthSmile, fingers, flute, flash, shadow };
}

// ---------------------------------------------------------------- environment
const LEAF_GREENS = [0x5a9a52, 0x63995a, 0x4a8a44, 0x68a45e];

function skyTexture(): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 16;
  c.height = 512;
  const g = c.getContext("2d")!;
  const grad = g.createLinearGradient(0, 0, 0, 512);
  grad.addColorStop(0, "#050b20");
  grad.addColorStop(0.45, "#0a1734");
  grad.addColorStop(0.8, "#12294f");
  grad.addColorStop(1, "#16305e");
  g.fillStyle = grad;
  g.fillRect(0, 0, 16, 512);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function crescentTexture(): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 256;
  const g = c.getContext("2d")!;
  g.clearRect(0, 0, 256, 256);
  // glowing pale crescent: full disc, then bite out with destination-out
  const glow = g.createRadialGradient(128, 128, 20, 128, 128, 120);
  glow.addColorStop(0, "rgba(245,240,220,0.55)");
  glow.addColorStop(1, "rgba(245,240,220,0)");
  g.fillStyle = glow;
  g.fillRect(0, 0, 256, 256);
  g.globalCompositeOperation = "source-over";
  g.beginPath();
  g.arc(118, 128, 62, 0, Math.PI * 2);
  g.fillStyle = "#f2ecd8";
  g.fill();
  g.globalCompositeOperation = "destination-out";
  g.beginPath();
  g.arc(150, 112, 56, 0, Math.PI * 2);
  g.fill();
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// flashlight beam fades with distance: bright at the lens (v=1, canvas top), gone at the far end
function beamTexture(): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 4;
  c.height = 256;
  const g = c.getContext("2d")!;
  const grad = g.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0, "rgba(255,255,255,0)");
  grad.addColorStop(0.65, "rgba(255,255,255,0.45)");
  grad.addColorStop(1, "rgba(255,255,255,1)");
  g.fillStyle = grad;
  g.fillRect(0, 0, 4, 256);
  return new THREE.CanvasTexture(c);
}

function bananaPlant(seed: number, big = false): { group: THREE.Group; leaves: THREE.Group[] } {
  const rnd = (n: number) => {
    const x = Math.sin(seed * 127.1 + n * 311.7) * 43758.5453;
    return x - Math.floor(x);
  };
  const group = new THREE.Group();
  const leaves: THREE.Group[] = [];
  const trunk = outlined(new THREE.CylinderGeometry(0.13, 0.17, 2.3, 10), std(0x5d4128), 1.08);
  trunk.position.y = 1.15;
  group.add(trunk);
  const nLeaves = 7;
  for (let i = 0; i < nLeaves; i++) {
    const leafG = new THREE.Group();
    const a = (i / nLeaves) * Math.PI * 2 + rnd(i) * 0.5;
    leafG.position.y = 2.3;
    leafG.rotation.y = a;
    const tilt = 0.55 + rnd(i + 20) * 0.35; // arc outward
    const leaf = outlined(
      new THREE.SphereGeometry(1, 20, 12),
      std(LEAF_GREENS[i % LEAF_GREENS.length], 0.9),
      1.05
    );
    leaf.scale.set(0.5, 1.35, 0.07);
    leaf.position.y = 1.05;
    const vein = mesh(new THREE.BoxGeometry(0.035, 2.6, 0.03), std(0x2f5d2c, 0.9));
    vein.position.y = 1.05;
    const inner = new THREE.Group();
    inner.rotation.x = tilt;
    inner.add(leaf, vein);
    leafG.add(inner);
    // store the tilt group for the sway animation
    (leafG as unknown as { sway: THREE.Group }).sway = inner;
    (leafG as unknown as { swayBase: number }).swayBase = tilt;
    (leafG as unknown as { phase: number }).phase = rnd(i + 40) * Math.PI * 2;
    group.add(leafG);
    leaves.push(leafG);
  }
  // small banana bunch under the crown
  for (let i = 0; i < 5; i++) {
    const b = mesh(new THREE.SphereGeometry(0.09, 10, 8), std(0xa8b84a, 0.85));
    b.scale.set(1, 1.5, 1);
    b.position.set(-0.16 + (i % 3) * 0.16, 1.95 - Math.floor(i / 3) * 0.2, 0.1);
    group.add(b);
  }
  if (big) group.scale.setScalar(1.5);
  return { group, leaves };
}

function smallHouse(): THREE.Group {
  const g = new THREE.Group();
  const walls = outlined(new THREE.BoxGeometry(1.9, 1.5, 1.6), std(0x6b4a2f), 1.03);
  walls.position.y = 0.75;
  const roof = outlined(new THREE.ConeGeometry(1.7, 0.9, 4), std(0x4a3230), 1.03);
  roof.position.y = 1.95;
  roof.rotation.y = Math.PI / 4;
  const door = mesh(new THREE.BoxGeometry(0.5, 0.9, 0.06), std(0x241a12));
  door.position.set(-0.3, 0.45, 0.82);
  const win = mesh(new THREE.BoxGeometry(0.45, 0.45, 0.06), basic(0x0d1b3d));
  win.position.set(0.45, 0.95, 0.82);
  g.add(walls, roof, door, win);
  return g;
}

// ---------------------------------------------------------------- world
export class MangoWorld {
  root = new THREE.Group();
  background: THREE.Texture;
  fog: THREE.Fog;
  pemuda: MangoChar;
  warga: MangoChar[];
  kakek: MangoChar;
  swayLeaves: { g: THREE.Group; base: number; phase: number }[] = [];
  fgLeaves: { g: THREE.Group; base: number; phase: number }[] = [];
  fireflies: THREE.Points;
  fireflyBase: Float32Array;
  private camTarget = new THREE.Vector3();

  constructor() {
    const root = this.root;
    this.background = skyTexture();
    this.fog = new THREE.Fog(0x16305e, 9, 30);
    root.add(new THREE.HemisphereLight(0x4a6aa8, 0x141a14, 1.5));
    const moonLight = new THREE.DirectionalLight(0xcfd8ff, 1.3);
    moonLight.position.set(-6, 10, 4);
    root.add(moonLight);
    // warm camera-side fill so faces read clearly (the mango reference is brightly lit)
    const fill = new THREE.DirectionalLight(0xfff0d8, 0.9);
    fill.position.set(4, 3, 9);
    root.add(fill);
    root.add(new THREE.AmbientLight(0x2a3648, 0.5));

    // ground
    const ground = mesh(new THREE.CircleGeometry(40, 32), std(0x0c1a14, 1));
    ground.rotation.x = -Math.PI / 2;
    root.add(ground);

    // crescent moon (upper-left) + stars
    const moon = mesh(
      new THREE.PlaneGeometry(2.6, 2.6),
      new THREE.MeshBasicMaterial({ map: crescentTexture(), transparent: true, fog: false, depthWrite: false })
    );
    moon.position.set(-3.4, 7.0, -13.5);
    root.add(moon);
    const starGeo = new THREE.BufferGeometry();
    const starPos = new Float32Array(120 * 3);
    for (let i = 0; i < 120; i++) {
      starPos[i * 3] = -16 + rnd() * 32;
      starPos[i * 3 + 1] = 2.5 + rnd() * 10;
      starPos[i * 3 + 2] = -12 - rnd() * 3;
    }
    starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
    root.add(new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0xffffff, size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0.85, fog: false })));

    // fireflies
    const nF = 24;
    this.fireflyBase = new Float32Array(nF * 3);
    const fp = new Float32Array(nF * 3);
    for (let i = 0; i < nF; i++) {
      this.fireflyBase[i * 3] = -6 + rnd() * 12;
      this.fireflyBase[i * 3 + 1] = 0.6 + rnd() * 2.4;
      this.fireflyBase[i * 3 + 2] = -4 + rnd() * 7;
      fp.set(this.fireflyBase.subarray(i * 3, i * 3 + 3), i * 3);
    }
    const fGeo = new THREE.BufferGeometry();
    fGeo.setAttribute("position", new THREE.BufferAttribute(fp, 3));
    this.fireflies = new THREE.Points(
      fGeo,
      new THREE.PointsMaterial({ color: 0xd8f26a, size: 5, sizeAttenuation: false, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })
    );
    root.add(this.fireflies);

    // banana grove
    const spots: [number, number, number][] = [
      [-6, -4, 1], [-3.5, -6, 2], [-1, -5, 3], [2, -6.5, 4], [4.5, -4.5, 5],
      [6.5, -6, 6], [-7.5, -2, 7], [7.5, -2, 8], [0, -8.5, 9], [-2.6, 1.6, 10], [3.1, 1.2, 11],
    ];
    for (const [x, z, seed] of spots) {
      const p = bananaPlant(seed);
      p.group.position.set(x, 0, z);
      p.group.rotation.y = seed;
      root.add(p.group);
      for (const l of p.leaves) {
        const sway = (l as unknown as { sway: THREE.Group }).sway;
        const base = (l as unknown as { swayBase: number }).swayBase;
        const phase = (l as unknown as { phase: number }).phase;
        this.swayLeaves.push({ g: sway, base, phase });
      }
    }
    // big foreground framing leaves (the detik 30-40 look)
    for (const [x, y, z, ry] of [
      [-3.8, 0.4, 3.9, 0.5],
      [3.9, 0.3, 3.8, -0.6],
    ] as const) {
      const fg = new THREE.Group();
      fg.position.set(x, y, z);
      fg.rotation.y = ry;
      const leaf = outlined(new THREE.SphereGeometry(1, 20, 12), std(0x2c5a2e, 0.9), 1.05);
      leaf.scale.set(0.45, 1.9, 0.09);
      leaf.position.y = 1.2;
      const inner = new THREE.Group();
      inner.rotation.x = 0.5;
      inner.add(leaf);
      fg.add(inner);
      root.add(fg);
      this.fgLeaves.push({ g: inner, base: 0.5, phase: x });
    }

    // small wooden house (scenes 1 & 10, far back)
    const house = smallHouse();
    house.position.set(-5.5, 0, -7.5);
    house.scale.setScalar(1.4);
    root.add(house);
    this.house = house;

    // characters
    this.pemuda = buildChar("pemuda", 0xf2f2f0);
    this.warga = [
      buildChar("warga", 0x4a7a5c, 0x2e8b8b),
      buildChar("warga", 0x7a5a3a, 0xe07b39),
      buildChar("warga", 0x3f5a7a, 0x2c4a7c),
      buildChar("warga", 0x6a6a4a, 0x7a3a5a),
      buildChar("warga", 0x5a4a6a, 0x3a6a4a),
    ];
    this.kakek = buildChar("kakek", 0x7d5a38);
    for (const c of [this.pemuda, ...this.warga, this.kakek]) root.add(c.group);

  }

  private house: THREE.Group;

  private setCam(cam: THREE.PerspectiveCamera, px: number, py: number, pz: number, tx: number, ty: number, tz: number) {
    cam.position.set(px, py, pz);
    this.camTarget.set(tx, ty, tz);
    cam.lookAt(this.camTarget);
  }

  private hideAll() {
    this.pemuda.group.visible = false;
    this.kakek.group.visible = false;
    for (const w of this.warga) w.group.visible = false;
    this.house.visible = false;
  }

  private swayAll(t: number) {
    for (const l of this.swayLeaves) l.g.rotation.x = l.base + Math.sin(t * 0.03 + l.phase) * 0.025;
    for (const l of this.fgLeaves) l.g.rotation.x = l.base + Math.sin(t * 0.02 + l.phase) * 0.02;
    const pos = (this.fireflies.geometry.getAttribute("position") as THREE.BufferAttribute).array as Float32Array;
    for (let i = 0; i < pos.length / 3; i++) {
      pos[i * 3] = this.fireflyBase[i * 3] + Math.sin(t * 0.02 + i * 1.7) * 0.5;
      pos[i * 3 + 1] = this.fireflyBase[i * 3 + 1] + Math.sin(t * 0.013 + i * 2.3) * 0.3;
      pos[i * 3 + 2] = this.fireflyBase[i * 3 + 2] + Math.cos(t * 0.017 + i) * 0.4;
    }
    (this.fireflies.geometry.getAttribute("position") as THREE.BufferAttribute).needsUpdate = true;
  }

  private walkPose(c: MangoChar, t: number, speed = 0.35) {
    const ph = t * speed;
    c.legL.rotation.x = Math.sin(ph) * 0.5;
    c.legR.rotation.x = -Math.sin(ph) * 0.5;
    c.group.position.y = Math.abs(Math.sin(ph)) * 0.05;
    c.armL.rotation.x = -Math.sin(ph) * 0.3;
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES; // local frame 0..299
    const u = t / SCENE_FRAMES;
    this.hideAll();
    this.swayAll(f);
    const P = this.pemuda;
    const K = this.kakek;

    if (sceneId === 1) {
      // s01: banana grove at night, wide, no characters
      this.house.visible = true;
      this.setCam(cam, lerp(-0.4, 0.4, smooth(u)), 2.6, 12, 0, 2.2, -2);
    } else if (sceneId === 2) {
      // s02: three villagers whispering — lean in, one nods
      const xs = [-0.95, 0, 0.95];
      this.warga.slice(0, 3).forEach((w, i) => {
        w.group.visible = true;
        w.group.position.set(lerp(xs[i], xs[i] * 0.55, smooth(u)), 0, 0.2);
        w.group.rotation.y = i === 0 ? 0.35 : i === 2 ? -0.35 : 0;
        w.head.rotation.x = 0.1 + (i === 1 ? Math.sin(t * 0.12) * 0.07 : 0);
        w.head.rotation.y = i === 0 ? 0.3 : i === 2 ? -0.3 : 0;
        w.armL.rotation.x = -0.5;
        w.armR.rotation.x = -0.5;
      });
      this.setCam(cam, 0, 1.45, lerp(6.2, 5.6, smooth(u)), 0, 1.2, 0);
    } else if (sceneId === 3) {
      // s03: young man with flashlight — turns head, raises the light
      P.group.visible = true;
      P.group.position.set(0, 0, 0.4);
      P.group.rotation.y = 0.55;
      P.head.rotation.y = lerp(-0.35, 0.3, smooth(u));
      P.armR.rotation.x = lerp(-0.3, -1.25, smooth(u));
      if (P.flash) P.flash.rotation.y = lerp(-0.3, 0.15, smooth(u));
      this.setCam(cam, 0.4, 1.6, lerp(6.4, 5.8, smooth(u)), 0, 1.3, 0);
    } else if (sceneId === 4) {
      // s04: young man walks into the grove, flashlight beam sweeps (the liked look)
      P.group.visible = true;
      P.group.position.set(lerp(-0.9, 0.3, smooth(u)), 0, lerp(0.9, 0.1, smooth(u)));
      P.group.rotation.y = 0.55; // 3/4 facing right, face visible like detik35 (was 1.0 = back of head)
      this.walkPose(P, t);
      P.head.rotation.y = lerp(-0.25, 0.15, smooth(u)) + Math.sin(t * 0.05) * 0.05;
      P.armR.rotation.x = lerp(-1.2, -1.5, smooth(u));
      if (P.flash) P.flash.rotation.y = lerp(-0.15, 0.3, smooth(u)); // beam sweeps, stays in frame
      this.setCam(cam, lerp(-0.3, 0.1, smooth(u)), 1.7, lerp(6.4, 5.9, smooth(u)), lerp(-0.7, 0.1, smooth(u)), 1.3, 0);
    } else if (sceneId === 5) {
      // s05: young man peeks from behind a big leaf
      P.group.visible = true;
      P.group.position.set(lerp(-2.7, -1.6, smooth(u)), 0, 1.0);
      P.group.rotation.y = 0.35;
      P.head.rotation.y = lerp(0.7, 0.1, smooth(u));
      P.armL.rotation.x = -0.9;
      P.armR.rotation.x = -0.9;
      this.setCam(cam, -0.6, 1.5, 4.6, -1.4, 1.3, 0.5);
    } else if (sceneId === 6 || sceneId === 7) {
      // s06/s07: blind old man playing the flute — fingers move, head sways
      K.group.visible = true;
      K.group.position.set(0, 0, 0);
      K.group.rotation.y = 0.15;
      K.head.rotation.z = Math.sin(t * 0.08) * 0.06;
      K.head.rotation.x = 0.05;
      K.armL.rotation.x = -2.05;
      K.armR.rotation.x = -2.05;
      K.armL.rotation.z = 0.3;
      K.armR.rotation.z = -0.3;
      K.fingers.forEach((fg, i) => { fg.position.y = 0.05 + Math.sin(t * 0.5 + i * 1.3) * 0.015; });
      if (sceneId === 6) this.setCam(cam, 0, 1.5, lerp(5.6, 5.1, smooth(u)), 0, 1.15, 0);
      else this.setCam(cam, 0, 1.35, lerp(3.4, 3.0, smooth(u)), 0, 1.2, 0);
    } else if (sceneId === 8) {
      // s08: villagers sitting in a circle listening to the old man
      K.group.visible = true;
      K.group.position.set(0, 0, -0.4);
      K.group.rotation.y = 0;
      K.head.rotation.z = Math.sin(t * 0.08) * 0.05;
      K.armL.rotation.x = -2.05;
      K.armR.rotation.x = -2.05;
      K.fingers.forEach((fg, i) => { fg.position.y = 0.05 + Math.sin(t * 0.5 + i * 1.3) * 0.015; });
      this.warga.forEach((w, i) => {
        const a = (i / 5) * Math.PI * 2 + 0.4;
        w.group.visible = true;
        w.group.position.set(Math.sin(a) * 1.9, 0, -0.4 + Math.cos(a) * 1.9);
        w.group.rotation.y = Math.atan2(-Math.sin(a), -Math.cos(a));
        w.head.rotation.x = 0.08 + Math.sin(t * 0.09 + i) * 0.04; // listening nods
      });
      this.setCam(cam, 0, 2.4, lerp(7.8, 7.2, smooth(u)), 0, 1.0, -0.2);
    } else if (sceneId === 9) {
      // s09: old man smiles, flute lowered a little
      K.group.visible = true;
      K.group.position.set(0, 0, 0);
      K.group.rotation.y = -0.1;
      K.head.rotation.z = 0.08;
      K.mouthLine.visible = false;
      K.mouthSmile.visible = true;
      if (K.flute) K.flute.rotation.x = lerp(0, 0.45, smooth(u));
      K.armL.rotation.x = lerp(-2.05, -1.2, smooth(u));
      K.armR.rotation.x = lerp(-2.05, -1.2, smooth(u));
      this.setCam(cam, 0.3, 1.4, lerp(4.4, 4.0, smooth(u)), 0, 1.2, 0);
    } else {
      // s10: peaceful banana grove at night, wide, slow drift
      this.house.visible = true;
      this.setCam(cam, lerp(-0.6, 0.6, smooth(u)), 2.4, 11.5, 0, 2.4, -2);
    }
  }
}
