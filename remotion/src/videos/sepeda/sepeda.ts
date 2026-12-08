// Sepeda Pak Somad — mango-style world, built from three.js primitives.
// STYLE (locked, from the user's uploaded mango video + Seruling s03/s06):
//   - Characters: BIG round head (sphere) + dome body (half-sphere), flat colours,
//     soft shading only — NO realistic detail, NO wrinkles.
//   - Face: white round eyes + tiny black dot pupils, tiny nose, small LINE mouth
//     (closed, never opens — no lip-sync; a smile variant only where the script
//     says the character smiles), thin BLACK outline (inverted hull).
//   - THE BIKE (hero prop): two round wheels (torus + spokes) + tube frame +
//     handlebar + saddle, built from primitives. Clean + sparkles in s1/s9,
//     dusty brown-grey in s2, BROKEN in s7 (front wheel bent, chain guard off,
//     saddle tilted).
//   - Props: small bucket + wet rag (s3, s6), wooden house + teras + bench
//     (s1, s3, s7, s8), picket fence (s5), simple mechanic tools (s7, s8, s9).
//   - Modes: day (s1, s2, s8, s9, dusty morning road), night (s3, s4, s5,
//     crescent moon + stars + fireflies), dawn (s6, pink-orange horizon),
//     warm flashback (s7, golden daylight).
// Movement is REAL and in-code (walk, head turn, nod, peek, scrub, point,
// teach, wave), posed deterministically from the frame number.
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

// ---------------------------------------------------------------- textures
function skyTexture(stops: [number, string][]): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 16;
  c.height = 512;
  const g = c.getContext("2d")!;
  const grad = g.createLinearGradient(0, 0, 0, 512);
  for (const [o, col] of stops) grad.addColorStop(o, col);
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

// ---------------------------------------------------------------- characters
export type CharOpts = {
  scale?: number;
  hair?: "black" | "bowl" | "greyBuns" | "greyCap";
  moustache?: boolean;
  hijab?: number;
};
export type SepedaChar = {
  group: THREE.Group;
  head: THREE.Group;
  armL: THREE.Group;
  armR: THREE.Group;
  legL: THREE.Group;
  legR: THREE.Group;
  mouthLine: THREE.Object3D;
  mouthSmile: THREE.Object3D;
};

const SKIN = 0xc68f5e;
const HAIR_BLACK = 0x1a1512;
const PANTS = 0x2e2620;

function buildChar(shirt: number, opts: CharOpts = {}): SepedaChar {
  const group = new THREE.Group();
  if (opts.scale) group.scale.setScalar(opts.scale);
  const HEAD_R = 0.5;
  const NECK_Y = 0.8;
  const HEAD_CY = 0.22;

  const shadow = mesh(
    new THREE.CircleGeometry(0.55, 24),
    new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false })
  );
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.012;
  group.add(shadow);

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

  const body = outlined(new THREE.SphereGeometry(0.52, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2), std(shirt), 1.04);
  body.position.y = 0.28;
  group.add(body);

  const head = new THREE.Group();
  head.position.y = NECK_Y;
  group.add(head);
  const skull = outlined(new THREE.SphereGeometry(HEAD_R, 28, 20), std(SKIN), 1.035);
  skull.position.y = HEAD_CY;
  head.add(skull);

  const eyeY = HEAD_CY + 0.06;
  const mkEye = (x: number) => {
    const e = new THREE.Group();
    e.position.set(x, eyeY, 0.4);
    const white = mesh(new THREE.SphereGeometry(0.085, 16, 12), std(0xffffff, 0.6));
    const pupil = mesh(new THREE.SphereGeometry(0.038, 12, 8), basic(0x111111));
    pupil.position.z = 0.075;
    e.add(white, pupil);
    head.add(e);
  };
  mkEye(-0.19);
  mkEye(0.19);
  const nose = mesh(new THREE.SphereGeometry(0.035, 10, 8), std(0xa06a42));
  nose.position.set(0, HEAD_CY - 0.08, 0.48);
  head.add(nose);
  const mouthLine = mesh(new THREE.BoxGeometry(0.13, 0.02, 0.03), basic(0x1a1210));
  mouthLine.position.set(0, HEAD_CY - 0.22, 0.44);
  head.add(mouthLine);
  const mouthSmile = mesh(new THREE.TorusGeometry(0.07, 0.014, 8, 16, Math.PI), basic(0x1a1210));
  mouthSmile.position.set(0, HEAD_CY - 0.2, 0.45);
  mouthSmile.rotation.z = Math.PI;
  mouthSmile.visible = false;
  head.add(mouthSmile);

  if (opts.hijab !== undefined) {
    const gap = 1.6;
    const hj = outlined(
      new THREE.SphereGeometry(0.55, 28, 18, Math.PI / 2 + gap / 2, Math.PI * 2 - gap, 0, 2.1),
      std(opts.hijab, 0.9),
      1.04
    );
    hj.position.set(0, HEAD_CY + 0.02, -0.02);
    head.add(hj);
  } else if (opts.hair === "bowl") {
    // child bowl cut: black cap covering the top of the head, forehead open
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.35), std(HAIR_BLACK, 0.85));
    hair.position.set(0, HEAD_CY + 0.05, -0.02);
    hair.scale.set(1, 0.95, 1);
    head.add(hair);
  } else if (opts.hair === "greyBuns") {
    // Pak Somad: grey hair cap + two side buns
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.0), std(0x9a9a9a, 0.9));
    hair.position.set(0, HEAD_CY + 0.04, -0.03);
    head.add(hair);
    for (const sx of [-1, 1]) {
      const bun = mesh(new THREE.SphereGeometry(0.13, 12, 10), std(0x9a9a9a, 0.9));
      bun.position.set(sx * 0.48, HEAD_CY + 0.28, -0.05);
      head.add(bun);
    }
  } else if (opts.hair === "greyCap") {
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.0), std(0x8a8a8a, 0.9));
    hair.position.set(0, HEAD_CY + 0.04, -0.03);
    head.add(hair);
  } else if (opts.hair === "black") {
    const hair = mesh(new THREE.SphereGeometry(0.52, 24, 14, 0, Math.PI * 2, 0, 1.25), std(HAIR_BLACK, 0.85));
    hair.position.set(0, HEAD_CY + 0.03, -0.04);
    hair.rotation.x = -0.12;
    head.add(hair);
  }
  if (opts.moustache) {
    for (const sx of [-1, 1]) {
      const mo = mesh(new THREE.SphereGeometry(0.06, 10, 8), std(0xf2f0ea, 0.9));
      mo.scale.set(1.7, 0.55, 0.7);
      mo.position.set(sx * 0.075, HEAD_CY - 0.15, 0.46);
      head.add(mo);
    }
  }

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

  return { group, head, armL, armR, legL, legR, mouthLine, mouthSmile };
}

// ---------------------------------------------------------------- props
// Tube between two points (bike frame tubes).
function tube(p1: THREE.Vector3, p2: THREE.Vector3, r: number, mat: THREE.Material): THREE.Mesh {
  const dir = new THREE.Vector3().subVectors(p2, p1);
  const len = dir.length();
  const m = mesh(new THREE.CylinderGeometry(r, r, len, 10), mat);
  m.position.copy(p1).addScaledVector(dir, 0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize());
  return m;
}

export type BikeParts = {
  group: THREE.Group;
  frontWheel: THREE.Group;
  saddle: THREE.Group;
  chainGuard: THREE.Object3D;
  sparkles: THREE.Group[];
  basket: THREE.Group;
};
function buildBike(frameColor: number, dusty: boolean): BikeParts {
  // Side-profile bicycle in the local XY plane (front wheel +x), origin at
  // ground midpoint between the wheels. Two round wheels + tube frame +
  // handlebar + saddle, all primitives — must read as a bicycle at a glance.
  const group = new THREE.Group();
  group.scale.setScalar(0.9); // the full-size bike (2.6 units wide) never fits
  // the 9:16 frame next to a character; 0.9 keeps both wheels in frame
  const frameMat = std(frameColor, 0.55);
  const tireMat = std(dusty ? 0x5a4a3a : 0x222222, 0.9);
  const metalMat = std(dusty ? 0x8a7a62 : 0xb8bcc0, 0.4);
  const WHEEL_R = 0.5;
  const rearC = new THREE.Vector3(-0.65, WHEEL_R, 0);
  const frontC = new THREE.Vector3(0.65, WHEEL_R, 0);

  const mkWheel = (c: THREE.Vector3): THREE.Group => {
    const w = new THREE.Group();
    w.position.copy(c);
    const tire = mesh(new THREE.TorusGeometry(WHEEL_R, 0.05, 10, 28), tireMat);
    w.add(tire);
    const rim = mesh(new THREE.TorusGeometry(0.43, 0.018, 8, 28), metalMat);
    w.add(rim);
    for (let i = 0; i < 6; i++) {
      const sp = mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.86, 6), metalMat);
      sp.rotation.z = (i / 6) * Math.PI;
      w.add(sp);
    }
    const hub = mesh(new THREE.SphereGeometry(0.06, 10, 8), metalMat);
    w.add(hub);
    group.add(w);
    return w;
  };
  mkWheel(rearC);
  const frontWheel = mkWheel(frontC);

  const BB = new THREE.Vector3(0, 0.38, 0);
  const seatTop = new THREE.Vector3(-0.48, 0.92, 0);
  const headTop = new THREE.Vector3(0.55, 0.94, 0);
  const headBot = new THREE.Vector3(0.64, 0.76, 0);
  group.add(tube(BB, seatTop, 0.035, frameMat)); // seat tube
  group.add(tube(BB, headBot, 0.035, frameMat)); // down tube
  group.add(tube(seatTop, headTop, 0.035, frameMat)); // top tube
  group.add(tube(BB, rearC, 0.028, frameMat)); // chain stay
  group.add(tube(seatTop, rearC, 0.028, frameMat)); // seat stay
  group.add(tube(headBot, frontC, 0.03, frameMat)); // fork
  group.add(tube(headTop, headBot, 0.04, frameMat)); // head tube
  // fenders: arcs over both wheels
  for (const c of [rearC, frontC]) {
    const fender = mesh(new THREE.TorusGeometry(0.55, 0.025, 8, 16, Math.PI * 0.75), frameMat);
    fender.position.copy(c);
    fender.rotation.z = Math.PI * 0.12;
    group.add(fender);
  }
  // handlebar: stem + crossbar + grips
  group.add(tube(headTop, new THREE.Vector3(0.48, 1.04, 0), 0.03, metalMat));
  const bar = mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.5, 8), metalMat);
  bar.rotation.x = Math.PI / 2;
  bar.position.set(0.48, 1.04, 0);
  group.add(bar);
  for (const sz of [-1, 1]) {
    const grip = mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.12, 8), std(0x4a3220));
    grip.rotation.x = Math.PI / 2;
    grip.position.set(0.48, 1.04, sz * 0.22);
    group.add(grip);
  }
  // saddle
  const saddle = new THREE.Group();
  saddle.position.set(-0.48, 0.98, 0);
  const sad = mesh(new THREE.SphereGeometry(0.14, 14, 10), std(0x5a3a22, 0.7));
  sad.scale.set(1.6, 0.45, 0.9);
  saddle.add(sad);
  group.add(saddle);
  // chain guard disc over the bottom bracket
  const chainGuard = mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.04, 20), frameMat);
  chainGuard.rotation.x = Math.PI / 2;
  chainGuard.position.copy(BB);
  group.add(chainGuard);
  // pedals: crank arms + small pedal boxes
  for (const s of [1, -1]) {
    const crank = mesh(new THREE.BoxGeometry(0.04, 0.22, 0.03), metalMat);
    crank.position.set(BB.x + s * 0.05, BB.y - s * 0.08, s * 0.05);
    crank.rotation.z = s * 0.5;
    group.add(crank);
    const pedal = mesh(new THREE.BoxGeometry(0.12, 0.03, 0.06), std(0x222222));
    pedal.position.set(BB.x + s * 0.12, BB.y - s * 0.18, s * 0.06);
    group.add(pedal);
  }
  // sparkles (clean bike only): small white/yellow octahedrons near the frame
  const sparkles: THREE.Group[] = [];
  for (const [x, y] of [[-0.65, 1.12], [0.1, 0.68], [0.75, 1.22], [-0.2, 1.22]] as const) {
    const sp = new THREE.Group();
    sp.position.set(x, y, 0.12);
    const star = mesh(new THREE.OctahedronGeometry(0.07), new THREE.MeshBasicMaterial({ color: 0xfff6c0, fog: false }));
    sp.add(star);
    sp.visible = false;
    group.add(sp);
    sparkles.push(sp);
  }
  // front basket (scene 9 only): wicker box + tools sticking out
  const basket = new THREE.Group();
  basket.position.set(0.68, 0.72, 0);
  const box = outlined(new THREE.BoxGeometry(0.3, 0.24, 0.34), std(0x9a7a4a, 0.9), 1.03);
  basket.add(box);
  for (const [dx, dz, col] of [[-0.06, -0.08, 0xd8b25a], [0.05, 0.06, 0x7a8a9a], [0.0, -0.02, 0xc05a3a]] as const) {
    const tl = mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.3, 8), std(col, 0.6));
    tl.position.set(dx, 0.22, dz);
    tl.rotation.z = 0.15;
    basket.add(tl);
  }
  basket.visible = false;
  group.add(basket);
  return { group, frontWheel, saddle, chainGuard, sparkles, basket };
}

function buildBucket(): THREE.Group {
  const g = new THREE.Group();
  const body = outlined(new THREE.CylinderGeometry(0.22, 0.17, 0.32, 16), std(0x5a7a9a, 0.7), 1.03);
  body.position.y = 0.16;
  g.add(body);
  const water = mesh(new THREE.CircleGeometry(0.19, 16), new THREE.MeshBasicMaterial({ color: 0x9ac8e8 }));
  water.rotation.x = -Math.PI / 2;
  water.position.y = 0.3;
  g.add(water);
  const handle = mesh(new THREE.TorusGeometry(0.2, 0.02, 8, 16, Math.PI), std(0x3a3a3a, 0.6));
  handle.position.y = 0.32;
  g.add(handle);
  return g;
}

function buildRag(color: number): THREE.Group {
  // a folded wet rag: flat wavy box
  const g = new THREE.Group();
  const cloth = outlined(new THREE.BoxGeometry(0.3, 0.05, 0.22), std(color, 0.9), 1.04);
  g.add(cloth);
  const fold = mesh(new THREE.BoxGeometry(0.2, 0.06, 0.16), std(color, 0.9));
  fold.position.set(0.03, 0.04, 0);
  fold.rotation.y = 0.2;
  g.add(fold);
  return g;
}

function buildWrench(): THREE.Group {
  const g = new THREE.Group();
  const handle = mesh(new THREE.BoxGeometry(0.05, 0.34, 0.03), std(0x9aa0a8, 0.4));
  g.add(handle);
  const jaw = mesh(new THREE.TorusGeometry(0.07, 0.028, 8, 12, Math.PI * 1.4), std(0x9aa0a8, 0.4));
  jaw.position.y = 0.2;
  jaw.rotation.z = Math.PI * 0.3;
  g.add(jaw);
  return g;
}

function buildHammer(): THREE.Group {
  const g = new THREE.Group();
  const handle = mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.34, 8), std(0x8a6a42));
  g.add(handle);
  const head = mesh(new THREE.BoxGeometry(0.16, 0.06, 0.06), std(0x5a5a5a, 0.5));
  head.position.y = 0.18;
  g.add(head);
  return g;
}

function buildTree(seed: number): THREE.Group {
  // mango-style ball-cluster tree: trunk + green spheres, flat colours
  const g = new THREE.Group();
  const trunk = outlined(new THREE.CylinderGeometry(0.16, 0.22, 1.6, 10), std(0x5d4128), 1.08);
  trunk.position.y = 0.8;
  g.add(trunk);
  const greens = [0x5a9a52, 0x63995a, 0x4a8a44];
  const blobs: [number, number, number, number][] = [
    [0, 2.1, 0, 0.95], [-0.7, 1.7, 0.1, 0.65], [0.7, 1.75, -0.1, 0.68],
    [0.1, 2.6, 0, 0.6], [-0.3, 2.3, 0.4, 0.55],
  ];
  blobs.forEach(([x, y, z, r], i) => {
    const b = outlined(new THREE.SphereGeometry(r, 18, 14), std(greens[(i + seed) % greens.length], 0.9), 1.04);
    b.position.set(x, y, z);
    g.add(b);
  });
  return g;
}

function buildFence(): THREE.Group {
  const g = new THREE.Group();
  for (let i = 0; i < 11; i++) {
    const x = -2.5 + i * 0.5;
    const slat = outlined(new THREE.BoxGeometry(0.18, 1.05, 0.06), std(0x8a6a42), 1.05);
    slat.position.set(x, 0.55, 0);
    const tip = mesh(new THREE.ConeGeometry(0.13, 0.22, 4), std(0x8a6a42));
    tip.position.set(x, 1.18, 0);
    tip.rotation.y = Math.PI / 4;
    g.add(slat, tip);
  }
  for (const y of [0.35, 0.85]) {
    const rail = mesh(new THREE.BoxGeometry(5.2, 0.1, 0.05), std(0x6b4a2f));
    rail.position.set(0, y, -0.05);
    g.add(rail);
  }
  return g;
}

function buildBench(): THREE.Group {
  const g = new THREE.Group();
  const top = outlined(new THREE.BoxGeometry(1.8, 0.12, 0.5), std(0x8a6a42), 1.03);
  top.position.y = 0.45;
  g.add(top);
  for (const sx of [-0.75, 0.75]) {
    const leg = mesh(new THREE.BoxGeometry(0.14, 0.45, 0.4), std(0x6b4a2f));
    leg.position.set(sx, 0.22, 0);
    g.add(leg);
  }
  return g;
}

function buildLantern(): THREE.Group {
  const g = new THREE.Group();
  const bodyL = mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.26, 12), std(0x3a3a3a, 0.6));
  bodyL.position.y = 0.13;
  const glow = mesh(
    new THREE.SphereGeometry(0.13, 12, 10),
    new THREE.MeshBasicMaterial({ color: 0xffd98a, fog: false })
  );
  glow.position.y = 0.13;
  const cap = mesh(new THREE.ConeGeometry(0.13, 0.1, 12), std(0x2a2a2a, 0.6));
  cap.position.y = 0.31;
  const light = new THREE.PointLight(0xffc86a, 3, 4, 2);
  light.position.y = 0.2;
  g.add(bodyL, glow, cap, light);
  return g;
}

// The house. Origin = centre of the front wall at ground level; front face
// is the z=0 plane, door at local (-1.1, 0.75, 0), teras platform in front.
function buildHouse(): THREE.Group {
  const group = new THREE.Group();
  const walls = outlined(new THREE.BoxGeometry(3.4, 2.6, 2.2), std(0x8a6a42), 1.015);
  walls.position.set(0, 1.3, -1.1);
  group.add(walls);
  // gable roof: triangular prism, ridge along x
  const tri = new THREE.Shape();
  tri.moveTo(-2.0, 0);
  tri.lineTo(2.0, 0);
  tri.lineTo(0, 1.2);
  tri.closePath();
  const roofGeo = new THREE.ExtrudeGeometry(tri, { depth: 2.7, bevelEnabled: false });
  const roof = outlined(roofGeo, std(0x7a4a30), 1.02);
  roof.position.set(0, 2.6, -2.45);
  group.add(roof);
  // door (front-left) + knob
  const door = mesh(new THREE.BoxGeometry(0.7, 1.5, 0.08), std(0x4a3220));
  door.position.set(-1.1, 0.75, 0.02);
  const knob = mesh(new THREE.SphereGeometry(0.05, 10, 8), std(0xd8b25a, 0.6));
  knob.position.set(-0.85, 0.75, 0.08);
  group.add(door, knob);
  // small window (front-right, warm glass)
  const win = mesh(new THREE.BoxGeometry(0.7, 0.7, 0.06), std(0x3a5a7a, 0.6));
  win.position.set(0.9, 1.6, 0.02);
  group.add(win);
  const winBarV = mesh(new THREE.BoxGeometry(0.06, 0.7, 0.08), std(0x5d4128));
  winBarV.position.set(0.9, 1.6, 0.04);
  const winBarH = mesh(new THREE.BoxGeometry(0.7, 0.06, 0.08), std(0x5d4128));
  winBarH.position.set(0.9, 1.6, 0.04);
  group.add(winBarV, winBarH);
  // teras (porch) platform + two posts + porch roof strip
  const teras = outlined(new THREE.BoxGeometry(3.6, 0.18, 1.4), std(0x6b4a2f), 1.02);
  teras.position.set(0, 0.09, 0.7);
  group.add(teras);
  for (const sx of [-1.6, 1.6]) {
    const post = mesh(new THREE.CylinderGeometry(0.09, 0.09, 2.2, 10), std(0x6b4a2f));
    post.position.set(sx, 1.28, 1.25);
    group.add(post);
  }
  const porchRoof = outlined(new THREE.BoxGeometry(3.8, 0.12, 1.6), std(0x7a4a30), 1.02);
  porchRoof.position.set(0, 2.42, 0.7);
  group.add(porchRoof);
  return group;
}

// ---------------------------------------------------------------- world
type Mode = "day" | "night" | "dawn" | "warm";

export class SepedaWorld {
  root = new THREE.Group();
  background: THREE.Texture;
  fog: THREE.Fog;
  somad: SepedaChar;
  anak: SepedaChar;
  warga: SepedaChar[];
  bikeClean: BikeParts;
  bikeDusty: BikeParts;
  bikeBroken: BikeParts;
  house: THREE.Group;
  fence: THREE.Group;
  bench: THREE.Group;
  lantern: THREE.Group;
  bucket: THREE.Group;
  rag: THREE.Group;
  ragHand: THREE.Group;
  wrench: THREE.Group;
  wrenchChild: THREE.Group;
  hammer: THREE.Group;
  apron: THREE.Group;
  splash: THREE.Group;
  dust: THREE.Group;
  ground: THREE.Mesh;
  fireflies: THREE.Points;
  fireflyBase: Float32Array;
  private moon: THREE.Mesh;
  private stars: THREE.Points;
  private sun: THREE.Mesh;
  private hemi: THREE.HemisphereLight;
  private moonLight: THREE.DirectionalLight;
  private sunLight: THREE.DirectionalLight;
  private fill: THREE.DirectionalLight;
  private amb: THREE.AmbientLight;
  private camTarget = new THREE.Vector3();
  private mode: Mode = "day";
  private nightSky: THREE.Texture;
  private dawnSky: THREE.Texture;
  private warmSky: THREE.Texture;
  private daySky: THREE.Texture;
  private nightFog = new THREE.Fog(0x16305e, 9, 30);
  private dawnFog = new THREE.Fog(0xe8b48a, 9, 30);
  private warmFog = new THREE.Fog(0xf0d8b0, 10, 32);
  private dayFog = new THREE.Fog(0xc8d8e8, 10, 34);

  constructor() {
    const root = this.root;
    this.nightSky = skyTexture([[0, "#050b20"], [0.45, "#0a1734"], [0.8, "#12294f"], [1, "#16305e"]]);
    this.dawnSky = skyTexture([[0, "#5a6fa8"], [0.35, "#c98a7a"], [0.7, "#f0b48a"], [1, "#f7cfa5"]]);
    this.warmSky = skyTexture([[0, "#e8c88a"], [0.45, "#f5d8a0"], [0.75, "#ffe8c0"], [1, "#ffdf9a"]]);
    this.daySky = skyTexture([[0, "#4a8ad0"], [0.5, "#8ab8e8"], [0.8, "#c8e0f5"], [1, "#dceefc"]]);
    this.background = this.daySky;
    this.fog = this.dayFog;

    this.hemi = new THREE.HemisphereLight(0xfff0d8, 0x6a5a3a, 1.7);
    this.moonLight = new THREE.DirectionalLight(0xcfd8ff, 0.25);
    this.moonLight.position.set(-6, 10, 4);
    this.sunLight = new THREE.DirectionalLight(0xfff0d0, 1.3);
    this.sunLight.position.set(6, 8, 6);
    this.fill = new THREE.DirectionalLight(0xfff0d8, 0.7);
    this.fill.position.set(4, 3, 9);
    this.amb = new THREE.AmbientLight(0x2a3648, 0.4);
    root.add(this.hemi, this.moonLight, this.sunLight, this.fill, this.amb);

    // dusty village road (not green lawn — the road is dusty by script)
    this.ground = mesh(new THREE.CircleGeometry(40, 32), std(0xa98a5e, 1));
    this.ground.rotation.x = -Math.PI / 2;
    root.add(this.ground);

    // crescent moon (upper-left) + stars + sun disc
    this.moon = mesh(
      new THREE.PlaneGeometry(2.6, 2.6),
      new THREE.MeshBasicMaterial({ map: crescentTexture(), transparent: true, fog: false, depthWrite: false })
    );
    this.moon.position.set(-3.4, 7.0, -13.5);
    root.add(this.moon);
    const starGeo = new THREE.BufferGeometry();
    const starPos = new Float32Array(120 * 3);
    for (let i = 0; i < 120; i++) {
      starPos[i * 3] = -16 + Math.random() * 32;
      starPos[i * 3 + 1] = 2.5 + Math.random() * 10;
      starPos[i * 3 + 2] = -12 - Math.random() * 3;
    }
    starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
    this.stars = new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0xffffff, size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0.85, fog: false }));
    root.add(this.stars);
    this.sun = mesh(
      new THREE.CircleGeometry(1.1, 32),
      new THREE.MeshBasicMaterial({ color: 0xfff6d0, transparent: true, opacity: 0.9, fog: false })
    );
    this.sun.position.set(6.5, 7.5, -13.5);
    root.add(this.sun);

    // fireflies (night only)
    const nF = 24;
    this.fireflyBase = new Float32Array(nF * 3);
    const fp = new Float32Array(nF * 3);
    for (let i = 0; i < nF; i++) {
      this.fireflyBase[i * 3] = -6 + Math.random() * 12;
      this.fireflyBase[i * 3 + 1] = 0.6 + Math.random() * 2.4;
      this.fireflyBase[i * 3 + 2] = -4 + Math.random() * 7;
      fp.set(this.fireflyBase.subarray(i * 3, i * 3 + 3), i * 3);
    }
    const fGeo = new THREE.BufferGeometry();
    fGeo.setAttribute("position", new THREE.BufferAttribute(fp, 3));
    this.fireflies = new THREE.Points(
      fGeo,
      new THREE.PointsMaterial({ color: 0xd8f26a, size: 5, sizeAttenuation: false, transparent: true, opacity: 0.95, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })
    );
    root.add(this.fireflies);

    // initial state = day (the constructor's default mode): moon/stars/
    // fireflies hidden, sun visible. setMode("day") early-returns on the
    // initial mode, so this must be set here, not in setMode (Perahu lesson).
    this.moon.visible = false;
    this.stars.visible = false;
    this.sun.visible = true;
    this.fireflies.visible = false;

    // trees + bushes (background in every scene)
    const treeSpots: [number, number, number][] = [
      [-4.6, -4.5, 1], [5.2, -5.5, 2], [-5.8, -1.5, 3], [6.8, -2.5, 4], [3.6, -6.5, 5],
    ];
    for (const [x, z, seed] of treeSpots) {
      const tr = buildTree(seed);
      tr.position.set(x, 0, z);
      root.add(tr);
    }
    for (const [x, z, s] of [[-2.8, -3.2, 0.55], [2.9, -3.4, 0.6], [-3.4, 1.8, 0.5]] as const) {
      const bush = outlined(new THREE.SphereGeometry(s, 16, 12), std(0x4a8a44, 0.9), 1.04);
      bush.position.set(x, s * 0.55, z);
      root.add(bush);
    }

    this.house = buildHouse();
    root.add(this.house);
    this.fence = buildFence();
    root.add(this.fence);
    this.bench = buildBench();
    root.add(this.bench);
    this.lantern = buildLantern();
    root.add(this.lantern);
    this.bucket = buildBucket();
    root.add(this.bucket);
    this.rag = buildRag(0xc05a3a);
    root.add(this.rag);
    this.ragHand = buildRag(0x4a7ac8);
    this.ragHand.position.set(0, -0.58, 0.1);
    this.ragHand.visible = false;

    // characters: Pak Somad (grey buns + white moustache, OPEN eyes, batik
    // brown), Dimas/anak kecil (child scale, bowl cut, RED shirt — as in
    // frame06), 3 warga (same build as Jendela's warga)
    this.somad = buildChar(0x8a5a30, { hair: "greyBuns", moustache: true });
    this.anak = buildChar(0xd43a2e, { scale: 0.72, hair: "bowl" });
    this.warga = [
      buildChar(0xe07b39, { hijab: 0x2e8b8b }),
      buildChar(0x4a7ac8, { hair: "greyCap" }),
      buildChar(0x4a7a5c, { hijab: 0xe07b39 }),
    ];
    for (const c of [this.somad, this.anak, ...this.warga]) root.add(c.group);
    this.anak.armR.add(this.ragHand);

    // the three bikes: clean (red frame, sparkles), dusty (brown-grey),
    // broken (bent front wheel, no chain guard, tilted saddle)
    this.bikeClean = buildBike(0xa02828, false);
    this.bikeDusty = buildBike(0x6a5a44, true);
    this.bikeBroken = buildBike(0xa02828, false);
    // bent front wheel: tilted OUT of plane (rotation.x) so it reads as a
    // wobbly/bent wheel from the side (round 2: rotation.z alone only spun
    // the spokes and did not read as bent)
    this.bikeBroken.frontWheel.rotation.z = 0.25;
    this.bikeBroken.frontWheel.rotation.x = 0.3;
    this.bikeBroken.frontWheel.position.x += 0.12;
    this.bikeBroken.chainGuard.visible = false;
    this.bikeBroken.saddle.rotation.z = 0.3;
    // loose chain lying on the ground next to the broken bike
    const chainLoose = mesh(
      new THREE.TorusGeometry(0.18, 0.02, 8, 20),
      std(0x3a3a3a, 0.5)
    );
    chainLoose.rotation.x = -Math.PI / 2;
    chainLoose.position.set(0.15, 0.03, 0.35);
    this.bikeBroken.group.add(chainLoose);
    for (const b of [this.bikeClean, this.bikeDusty, this.bikeBroken]) root.add(b.group);

    // mechanic tools: wrench in Somad's hand (s7/s8), wrench in the child's
    // hand (s8/s9), hammer on the ground (s7)
    this.wrench = buildWrench();
    this.wrench.position.set(0, -0.58, 0.1);
    this.somad.armR.add(this.wrench);
    this.wrenchChild = buildWrench();
    this.wrenchChild.position.set(0, -0.58, 0.1);
    this.anak.armR.add(this.wrenchChild);
    this.hammer = buildHammer();
    root.add(this.hammer);

    // little-mechanic apron (scene 9 only): blue apron over the red shirt.
    // Sized to the child body (round 1: 0.62 wide covered his whole torso
    // and hid his smile) — 0.45 wide, top below chin level.
    this.apron = new THREE.Group();
    const apronFront = outlined(new THREE.BoxGeometry(0.45, 0.5, 0.06), std(0x3a6a9a, 0.9), 1.03);
    apronFront.position.set(0, 0.42, 0.48);
    const pocket = mesh(new THREE.BoxGeometry(0.18, 0.15, 0.04), std(0x2a4a6a, 0.9));
    pocket.position.set(-0.09, 0.26, 0.52);
    this.apron.add(apronFront, pocket);
    this.apron.visible = false;
    this.anak.group.add(this.apron);

    // water splash drops (scene 6): small blue-white spheres near the bike
    this.splash = new THREE.Group();
    for (let i = 0; i < 7; i++) {
      const d = mesh(new THREE.SphereGeometry(0.035 + (i % 3) * 0.012, 8, 6),
        new THREE.MeshBasicMaterial({ color: 0xb8dcf5, transparent: true, opacity: 0.85 }));
      d.position.set(-0.2 + (i % 4) * 0.14, 0.5 + Math.floor(i / 4) * 0.22, 0.15);
      this.splash.add(d);
    }
    root.add(this.splash);
    // dust puffs (scene 2): tan spheres drifting near the dusty bike
    this.dust = new THREE.Group();
    for (let i = 0; i < 5; i++) {
      const d = mesh(new THREE.SphereGeometry(0.12 + (i % 2) * 0.05, 8, 6),
        new THREE.MeshBasicMaterial({ color: 0xc8b088, transparent: true, opacity: 0.65 }));
      d.position.set(-0.5 + i * 0.3, 0.25 + (i % 2) * 0.2, 0.1);
      this.dust.add(d);
    }
    root.add(this.dust);
  }

  private setMode(mode: Mode) {
    if (this.mode === mode) return;
    this.mode = mode;
    const groundMat = this.ground.material as THREE.MeshStandardMaterial;
    if (mode === "night") {
      this.background = this.nightSky;
      this.fog = this.nightFog;
      groundMat.color.setHex(0x2a2620);
      this.hemi.color.setHex(0x4a6aa8);
      this.hemi.groundColor.setHex(0x141a14);
      this.hemi.intensity = 1.5;
      this.moonLight.intensity = 1.3;
      this.sunLight.intensity = 0;
      this.fill.intensity = 0.9;
      this.amb.intensity = 0.5;
      this.moon.visible = true;
      this.stars.visible = true;
      this.sun.visible = false;
      this.fireflies.visible = true;
    } else if (mode === "dawn") {
      this.background = this.dawnSky;
      this.fog = this.dawnFog;
      groundMat.color.setHex(0x9a7a55);
      this.hemi.color.setHex(0xffd9b0);
      this.hemi.groundColor.setHex(0x3a4a2a);
      this.hemi.intensity = 1.6;
      this.moonLight.intensity = 0.25;
      this.sunLight.color.setHex(0xffd9a0);
      this.sunLight.intensity = 1.1;
      this.sunLight.position.set(6, 3, 6);
      this.fill.intensity = 0.7;
      this.amb.intensity = 0.4;
      this.moon.visible = false;
      this.stars.visible = false;
      this.sun.visible = true;
      this.sun.position.set(5.5, 2.2, -13.5); // fully out of frame (round 1:
      // the sun's edge peeked in as a white blob at the top-right corner)
      (this.sun.material as THREE.MeshBasicMaterial).color.setHex(0xffe9b0);
      this.fireflies.visible = false;
    } else if (mode === "warm") {
      // warm flashback: golden daylight
      this.background = this.warmSky;
      this.fog = this.warmFog;
      groundMat.color.setHex(0xa8905e);
      this.hemi.color.setHex(0xffe8c0);
      this.hemi.groundColor.setHex(0x4a5a3a);
      this.hemi.intensity = 1.8;
      this.moonLight.intensity = 0.2;
      this.sunLight.color.setHex(0xfff2d0);
      this.sunLight.intensity = 1.5;
      this.sunLight.position.set(5, 9, 6);
      this.fill.intensity = 0.8;
      this.amb.intensity = 0.5;
      this.moon.visible = false;
      this.stars.visible = false;
      this.sun.visible = true;
      this.sun.position.set(6.5, 7.5, -13.5);
      (this.sun.material as THREE.MeshBasicMaterial).color.setHex(0xfff6d0);
      this.fireflies.visible = false;
    } else {
      // day: bright morning, dusty road
      this.background = this.daySky;
      this.fog = this.dayFog;
      groundMat.color.setHex(0xa98a5e);
      this.hemi.color.setHex(0xfff0d8);
      this.hemi.groundColor.setHex(0x6a5a3a);
      this.hemi.intensity = 1.7;
      this.moonLight.intensity = 0.25;
      this.sunLight.color.setHex(0xfff0d0);
      this.sunLight.intensity = 1.3;
      this.sunLight.position.set(6, 8, 6);
      this.fill.intensity = 0.7;
      this.amb.intensity = 0.4;
      this.moon.visible = false;
      this.stars.visible = false;
      this.sun.visible = true;
      this.sun.position.set(6.5, 7.5, -13.5);
      (this.sun.material as THREE.MeshBasicMaterial).color.setHex(0xfff6d0);
      this.fireflies.visible = false;
    }
  }

  private setCam(cam: THREE.PerspectiveCamera, px: number, py: number, pz: number, tx: number, ty: number, tz: number) {
    cam.position.set(px, py, pz);
    this.camTarget.set(tx, ty, tz);
    cam.lookAt(this.camTarget);
  }

  private resetChar(c: SepedaChar) {
    c.head.rotation.set(0, 0, 0);
    c.armL.rotation.set(0, 0, 0);
    c.armR.rotation.set(0, 0, 0);
    c.legL.rotation.set(0, 0, 0);
    c.legR.rotation.set(0, 0, 0);
    c.group.position.y = 0;
    c.group.rotation.set(0, 0, 0);
    c.mouthLine.visible = true;
    c.mouthSmile.visible = false;
  }

  private hideAll() {
    for (const c of [this.somad, this.anak, ...this.warga]) {
      c.group.visible = false;
      this.resetChar(c);
    }
    this.house.visible = false;
    this.fence.visible = false;
    this.bench.visible = false;
    this.lantern.visible = false;
    this.bucket.visible = false;
    this.rag.visible = false;
    this.ragHand.visible = false;
    this.wrench.visible = false;
    this.wrenchChild.visible = false;
    this.hammer.visible = false;
    this.apron.visible = false;
    this.splash.visible = false;
    this.dust.visible = false;
    for (const b of [this.bikeClean, this.bikeDusty, this.bikeBroken]) {
      b.group.visible = false;
      b.group.scale.setScalar(0.9); // scenes 2/9 shrink one bike — reset here
      for (const sp of b.sparkles) sp.visible = false;
      b.basket.visible = false;
    }
  }

  private swayFireflies(t: number) {
    const pos = (this.fireflies.geometry.getAttribute("position") as THREE.BufferAttribute).array as Float32Array;
    for (let i = 0; i < pos.length / 3; i++) {
      pos[i * 3] = this.fireflyBase[i * 3] + Math.sin(t * 0.02 + i * 1.7) * 0.5;
      pos[i * 3 + 1] = this.fireflyBase[i * 3 + 1] + Math.sin(t * 0.013 + i * 2.3) * 0.3;
      pos[i * 3 + 2] = this.fireflyBase[i * 3 + 2] + Math.cos(t * 0.017 + i) * 0.4;
    }
    (this.fireflies.geometry.getAttribute("position") as THREE.BufferAttribute).needsUpdate = true;
  }

  private walkPose(c: SepedaChar, t: number, speed = 0.35) {
    const ph = t * speed;
    c.legL.rotation.x = Math.sin(ph) * 0.5;
    c.legR.rotation.x = -Math.sin(ph) * 0.5;
    c.group.position.y = Math.abs(Math.sin(ph)) * 0.05;
    c.armL.rotation.x = -Math.sin(ph) * 0.3;
  }

  private twinkleSparkles(b: BikeParts, t: number) {
    b.sparkles.forEach((sp, i) => {
      sp.visible = true;
      const s = 0.7 + 0.5 * Math.sin(t * 0.15 + i * 1.9);
      sp.scale.setScalar(Math.max(0.15, s));
    });
  }

  update(sceneId: number, f: number, cam: THREE.PerspectiveCamera) {
    const t = f % SCENE_FRAMES; // local frame 0..299
    const u = t / SCENE_FRAMES;
    this.hideAll();
    this.swayFireflies(f);

    if (sceneId === 1) {
      // s01: morning — Pak Somad beside his shiny clean bike, house + teras
      // behind, dusty road. He steps toward the bike, points at it proudly,
      // nods; the bike sparkles.
      this.setMode("day");
      this.house.visible = true;
      this.house.position.set(0, 0, -3.2);
      const B = this.bikeClean;
      B.group.visible = true;
      B.group.position.set(0.2, 0, -0.6);
      B.group.rotation.y = -0.15;
      this.twinkleSparkles(B, t);
      const S = this.somad;
      S.group.visible = true;
      S.group.position.set(lerp(-0.95, -0.7, smooth(u)), 0, 0.2);
      S.group.rotation.y = 1.0; // facing the bike
      S.mouthLine.visible = false;
      S.mouthSmile.visible = true;
      S.head.rotation.y = lerp(0.35, -0.15, smooth(u)); // turns toward camera
      S.head.rotation.x = 0.04 + Math.sin(t * 0.08) * 0.04; // proud nod
      S.armR.rotation.x = lerp(-0.5, -1.25, smooth(u)); // points at the bike
      S.armR.rotation.z = -0.15;
      S.armL.rotation.x = -0.25 + Math.sin(t * 0.07) * 0.08;
      this.setCam(cam, lerp(-0.3, 0.3, smooth(u)), 1.7, lerp(7.8, 7.4, smooth(u)), 0, 1.2, -0.4);
    } else if (sceneId === 2) {
      // s02: villagers puzzled — Somad's shiny bike next to a dusty bike,
      // dust still drifting off it. The two warga lean in, shake their heads,
      // one points at the bikes. REFRAMED (round 1: the warga stood directly
      // in front of both bikes and hid them): warga on the left half, the two
      // bikes stacked in depth on the right half.
      this.setMode("day");
      const BC = this.bikeClean;
      BC.group.visible = true;
      BC.group.position.set(0.1, 0, -0.6);
      BC.group.rotation.y = -0.1;
      this.twinkleSparkles(BC, t);
      const BD = this.bikeDusty;
      BD.group.visible = true;
      BD.group.scale.setScalar(0.7); // smaller background bike so both bikes
      // read (round 3: same-size dusty bike hid entirely behind the clean one)
      BD.group.position.set(1.15, 0, -0.9);
      BD.group.rotation.y = 0.15;
      this.dust.visible = true;
      this.dust.position.set(lerp(1.35, 1.6, smooth(u)), 0, -0.7);
      const w0 = this.warga[0];
      const w1 = this.warga[1];
      w0.group.visible = true;
      w1.group.visible = true;
      w0.group.position.set(lerp(-0.8, -0.65, smooth(u)), 0, 0.6);
      w0.group.rotation.y = 0.4;
      w1.group.position.set(lerp(-0.15, 0.0, smooth(u)), 0, 0.6);
      w1.group.rotation.y = -0.35;
      // puzzled head shakes (slow, wide — must read between stills)
      w0.head.rotation.y = lerp(-0.35, 0.3, 0.5 + 0.5 * Math.sin(t * 0.05));
      w1.head.rotation.y = lerp(0.3, -0.3, 0.5 + 0.5 * Math.sin(t * 0.05 + 1.2));
      w0.head.rotation.x = 0.06 + Math.sin(t * 0.09) * 0.04;
      w1.head.rotation.x = 0.06 + Math.sin(t * 0.1 + 2) * 0.04;
      w0.armL.rotation.x = -0.5;
      // points sideways at the bikes (round 1: a forward point was
      // foreshortened to a small hand at his chest)
      w1.armR.rotation.x = -0.2;
      w1.armR.rotation.z = lerp(0, 1.25, smooth(u));
      this.setCam(cam, 0.25, 1.6, lerp(7.6, 7.3, smooth(u)), 0.25, 1.2, -0.2);
    } else if (sceneId === 3) {
      // s03: night — Pak Somad keeps watch on the teras bench until dawn.
      // He grows sleepy: his head droops, his hand rises to his cheek.
      // Lantern glows beside him; bucket + wet rag wait on the teras floor.
      this.setMode("night");
      this.house.visible = true;
      this.house.position.set(0.6, 0, -3.2);
      this.bench.visible = true;
      this.bench.position.set(-0.3, 0, 0.4);
      this.lantern.visible = true;
      this.lantern.position.set(0.45, 0.51, 0.4);
      this.bucket.visible = true;
      this.bucket.position.set(0.55, 0, 1.15);
      this.rag.visible = true;
      this.rag.position.set(0.3, 0.03, 1.3);
      this.rag.rotation.y = 0.4;
      const B = this.bikeClean;
      B.group.visible = true;
      B.group.position.set(0.6, 0, -0.7);
      B.group.rotation.y = -0.3;
      const S = this.somad;
      S.group.visible = true;
      S.group.position.set(-0.3, 0.26, 0.4); // sitting on the bench
      S.group.rotation.y = 0.5;
      S.legL.rotation.x = -1.45;
      S.legR.rotation.x = -1.45;
      // sleepy droop: head sinks over the scene, hand rises to the cheek
      S.head.rotation.x = lerp(0.05, 0.32, smooth(u)) + Math.sin(t * 0.06) * 0.03;
      S.head.rotation.z = lerp(0.04, -0.1, smooth(u));
      S.head.rotation.y = lerp(-0.1, 0.25, 0.5 + 0.5 * Math.sin(t * 0.04));
      S.armR.rotation.x = lerp(-0.45, -0.95, smooth(u));
      S.armR.rotation.z = 0.25;
      S.armL.rotation.x = -0.3;
      this.setCam(cam, 0, 1.6, lerp(7.2, 6.9, smooth(u)), 0, 1.2, -0.3);
    } else if (sceneId === 4) {
      // s04: night — three villagers whisper about the unseen hand. They lean
      // in toward each other, nod, and the middle one points toward the house.
      this.setMode("night");
      this.house.visible = true;
      this.house.position.set(0, 0, -3.6);
      this.lantern.visible = true;
      this.lantern.position.set(1.35, 0, -2.3);
      this.warga.forEach((w, i) => {
        w.group.visible = true;
        const x0 = -1.0 + i * 1.0;
        const x1 = -0.8 + i * 0.8; // lean in toward the middle
        // the middle warga steps FORWARD as he points (round 3: his sideways
        // point hid behind the third warga's head at the same depth)
        const z = i === 1 ? lerp(0.5, 0.95, smooth(u)) : 0.5;
        w.group.position.set(lerp(x0, x1, smooth(u)), 0, z);
        w.group.rotation.y = i === 0 ? 0.35 : i === 2 ? -0.35 : 0;
        w.head.rotation.x = 0.08 + Math.sin(t * 0.1 + i * 1.7) * 0.06; // whisper nods
        w.head.rotation.y = lerp(0.15, -0.15, 0.5 + 0.5 * Math.sin(t * 0.06 + i));
        if (i === 1) {
          // points diagonally up-right toward the lantern/house (round 2: a
          // level sideways point hid behind the third warga's head)
          w.armR.rotation.x = -0.8;
          w.armR.rotation.z = lerp(0, 1.1, smooth(u));
        } else {
          w.armL.rotation.x = lerp(-0.3, -0.85, smooth(u)); // hand to chin
        }
      });
      this.setCam(cam, 0, 1.7, lerp(7.8, 7.4, smooth(u)), 0, 1.3, 0);
    } else if (sceneId === 5) {
      // s05: night, just before dawn — Dimas hides behind the end of the
      // picket fence, peeking at the bike in the yard. He slides out from
      // behind the fence and scans the yard with his head.
      this.setMode("night");
      this.house.visible = true;
      this.house.position.set(-0.8, 0, -3.6);
      this.house.scale.setScalar(0.9);
      this.fence.visible = true;
      this.fence.position.set(1.2, 0, 1.6);
      const B = this.bikeClean;
      B.group.visible = true;
      B.group.position.set(0.3, 0, -0.8);
      B.group.rotation.y = -0.2;
      const A = this.anak;
      A.group.visible = true;
      A.group.position.set(lerp(-1.15, -0.7, smooth(u)), 0, 1.0); // slides out to peek
      A.group.rotation.y = 0.5;
      A.head.rotation.y = lerp(0.45, -0.25, smooth(u)); // scans the yard
      A.head.rotation.x = 0.05 + Math.sin(t * 0.07) * 0.04;
      A.armL.rotation.x = -0.9; // hands gripping the fence end
      A.armR.rotation.x = -0.9;
      this.setCam(cam, lerp(-0.2, 0.1, smooth(u)), 1.6, lerp(7.2, 6.8, smooth(u)), -0.2, 1.2, -0.4);
    } else if (sceneId === 6) {
      // s06: dawn — the reveal. The small child washes the bike every dawn:
      // his right arm scrubs back and forth with the wet rag, water splashes,
      // he steps closer to the frame as he works.
      this.setMode("dawn");
      this.bucket.visible = true;
      this.bucket.position.set(0.0, 0, 0.95);
      this.splash.visible = true;
      this.splash.position.set(0.15, 0.55, -0.35);
      this.splash.children.forEach((d, i) => {
        d.position.y = 0.5 + Math.floor(i / 4) * 0.22 + Math.sin(t * 0.3 + i * 1.3) * 0.06;
      });
      const B = this.bikeClean;
      B.group.visible = true;
      B.group.position.set(0.25, 0, -0.5);
      B.group.rotation.y = -0.1;
      const A = this.anak;
      A.group.visible = true;
      A.group.position.set(lerp(-0.75, -0.45, smooth(u)), 0, 0.35); // steps closer
      A.group.rotation.y = 1.1; // facing the bike
      A.head.rotation.x = lerp(-0.05, -0.16, smooth(u)); // looks down at the frame
      A.head.rotation.y = 0.1 + Math.sin(t * 0.06) * 0.08;
      // scrubbing: the arm swings up the frame over the scene (round 1: a
      // pure sinusoid returned to nearly the same pose at both ends, so the
      // movement did not read between stills) plus a fast back-and-forth
      A.armR.rotation.x = lerp(-0.6, -1.4, smooth(u)) + Math.sin(t * 0.35) * 0.15;
      A.armR.rotation.z = -0.1 + Math.sin(t * 0.35 + 0.8) * 0.08;
      this.ragHand.visible = true;
      A.armL.rotation.x = -0.4 + Math.sin(t * 0.09) * 0.06;
      this.setCam(cam, 0, 1.6, lerp(6.8, 6.4, smooth(u)), 0, 1.1, -0.2);
    } else if (sceneId === 7) {
      // s07: WARM FLASHBACK — Somad repairs the child's broken bike (bent
      // front wheel, chain guard off, tilted saddle) while the child watches.
      // Somad works the wrench and nods; the child leans in closer.
      this.setMode("warm");
      this.house.visible = true;
      this.house.position.set(0, 0, -3.4);
      this.bench.visible = true;
      this.bench.position.set(-0.85, 0, 0.1);
      this.hammer.visible = true;
      this.hammer.position.set(-0.3, 0.05, 0.95);
      this.hammer.rotation.z = Math.PI / 2;
      this.hammer.rotation.y = 0.5;
      const B = this.bikeBroken;
      B.group.visible = true;
      B.group.position.set(0.5, 0, -0.6);
      B.group.rotation.y = -0.1;
      const S = this.somad;
      S.group.visible = true;
      S.group.position.set(-0.85, 0.26, 0.1); // sitting on the bench
      S.group.rotation.y = 1.2; // facing the bike
      S.legL.rotation.x = -1.45;
      S.legR.rotation.x = -1.45;
      S.mouthLine.visible = false;
      S.mouthSmile.visible = true;
      // working the wrench: arm pumps up and down
      S.armR.rotation.x = lerp(-0.85, -1.25, smooth(u)) + Math.sin(t * 0.25) * 0.22;
      S.armR.rotation.z = -0.15;
      this.wrench.visible = true;
      S.head.rotation.x = 0.08 + Math.sin(t * 0.09) * 0.05; // focused nod
      S.head.rotation.y = lerp(0.15, -0.1, smooth(u));
      const A = this.anak;
      A.group.visible = true;
      A.group.position.set(lerp(0.85, 0.7, smooth(u)), 0, 0.85); // leans in
      A.group.rotation.y = -1.2; // facing Somad and the bike
      A.head.rotation.y = lerp(0.3, -0.05, smooth(u));
      A.head.rotation.x = 0.05 + Math.sin(t * 0.08) * 0.05;
      A.armL.rotation.x = -0.3 + Math.sin(t * 0.07) * 0.06;
      this.setCam(cam, 0, 1.6, lerp(7.0, 6.6, smooth(u)), 0.1, 1.1, -0.3);
    } else if (sceneId === 8) {
      // s08: day — Somad catches the child but does not scold him; he smiles
      // and teaches him to fix the bike. The child's wrench arm turns, Somad
      // points at the part and nods.
      this.setMode("day");
      this.house.visible = true;
      this.house.position.set(0, 0, -3.4);
      const B = this.bikeClean;
      B.group.visible = true;
      B.group.position.set(0.55, 0, -0.6);
      B.group.rotation.y = -0.1;
      const S = this.somad;
      S.group.visible = true;
      S.group.position.set(-1.0, 0, 0.3);
      S.group.rotation.y = 0.85; // turned toward the camera so his pointing
      // arm reads (round 1: at 1.1 it hid behind the child)
      S.mouthLine.visible = false;
      S.mouthSmile.visible = true;
      S.armR.rotation.x = lerp(-0.4, -1.2, smooth(u)); // points at the bike part
      S.armR.rotation.z = -0.1;
      S.head.rotation.x = 0.04 + Math.sin(t * 0.08) * 0.05; // teaching nod
      S.head.rotation.y = lerp(0.2, -0.1, smooth(u));
      const A = this.anak;
      A.group.visible = true;
      A.group.position.set(-0.25, 0, 0.5);
      A.group.rotation.y = 0.9; // facing the bike
      A.mouthLine.visible = false;
      A.mouthSmile.visible = true;
      // turning the wrench: arm pumps gently
      A.armR.rotation.x = lerp(-0.9, -1.3, smooth(u)) + Math.sin(t * 0.22) * 0.2;
      this.wrenchChild.visible = true;
      A.head.rotation.y = lerp(0.3, -0.2, smooth(u)); // looks from Somad to the bike
      A.head.rotation.x = -0.05 + Math.sin(t * 0.07) * 0.04;
      this.setCam(cam, 0, 1.6, lerp(7.4, 7.0, smooth(u)), 0, 1.2, -0.2);
    } else {
      // s09: day — the child is now the village's little mechanic (blue
      // apron), standing proudly by the clean bike with its basket of tools.
      // REFRAMED (round 2: the full-size foreground bike hid both characters'
      // bodies): the bike stays in front like frame09 of the reference but
      // SHRUNK to 0.7, so heads, shoulders and raised arms read above it.
      this.setMode("day");
      const B = this.bikeClean;
      B.group.visible = true;
      B.group.scale.setScalar(0.7);
      B.group.position.set(0.1, 0, 0.15);
      B.group.rotation.y = -0.1;
      B.basket.visible = true;
      this.twinkleSparkles(B, t);
      const A = this.anak;
      A.group.visible = true;
      A.group.position.set(-0.7, 0, -0.5);
      A.group.rotation.y = 0.4;
      A.mouthLine.visible = false;
      A.mouthSmile.visible = true;
      this.apron.visible = true;
      // arm rises over the scene into a proud wave with the wrench
      A.armR.rotation.x = lerp(-0.4, -1.5, smooth(u / 0.5)) + Math.sin(t * 0.3) * 0.1 * smooth((u - 0.5) / 0.3);
      this.wrenchChild.visible = true;
      A.head.rotation.x = 0.03 + Math.sin(t * 0.09) * 0.05; // proud nod
      A.head.rotation.z = 0.04;
      const S = this.somad;
      S.group.visible = true;
      S.group.position.set(0.7, 0, -0.5);
      S.group.rotation.y = -0.4;
      S.mouthLine.visible = false;
      S.mouthSmile.visible = true;
      // raises his outer arm in a proud gesture (the shoulder pat was hidden
      // behind the foreground bike)
      S.armR.rotation.x = lerp(-0.3, -1.3, smooth(u));
      S.armR.rotation.z = 0.15;
      S.head.rotation.x = 0.04 + Math.sin(t * 0.08 + 1) * 0.05;
      S.head.rotation.y = lerp(0.25, 0.05, smooth(u));
      this.setCam(cam, 0, 1.5, lerp(7.4, 7.0, smooth(u)), 0, 1.15, -0.2);
    }
  }
}
