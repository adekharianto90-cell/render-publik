// The whole place as one three.js scene: sky, clouds, stars + moon at night, the village yard
// (house, bale, bamboo fences, palms, round trees, dirt path, seedling beds, hero bucket),
// the flat 2D diagram board (shot 5) and the cast. update(id, f, camera) poses everything
// for shot `id` at frame f (pure function of id + f).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";
import { V, lam, buildSawah, SawahParts, Kit, Ray, kitClone, RIPPLE } from "./build";
import { ctex, grassHD, cloudHD } from "./paint";
import { Pen } from "./toon";
import { LIGHTS, LOOK, LightPreset } from "./lights";
import { TONE, CHAR, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stage } from "./cast";
import { FPS, SHOTS, DIAGRAM_AT, HERO_DUCK, COOP_AT, camAt, V3, FOREGROUND, ShotDef, B, clamp01, smooth, lightAt, BUND_Y } from "./story";

// ---------------- assets ----------------
const KENNEY = ["tree_oak", "tree_default", "tree_detailed", "tree_fat", "tree-high-round", "tree", "plant_bushLarge", "plant_bushDetailed",
  "plant_bush", "hedge", "flower_redA", "flower_yellowA", "flower_purpleA", "grass_large", "grass", "lantern", "cart", "stall-red",
  "stall-green", "stall-bench", "banner-red", "banner-green", "windmill", "canoe"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const loader = new GLTFLoader();
    kitP = Promise.all(KENNEY.map((n) => loader.loadAsync(staticFile(`bridge/kenney/${n}.glb`)).then((g) => [n, g.scene] as const).catch(() => [n, null] as const)))
      .then((list) => Object.fromEntries(list.filter((e) => e[1]).map(([n, s]) => [n, s!])) as Kit);
  }
  return kitP;
};

/** sun disc (solid, soft rim) and the flat golden halo (lighting.md 6 / depth.md 6.4: r50 13-26 % of the frame width) */
const discTex = () => ctex("sunDisc", 128, 128, (g) => {
  const gr = g.createRadialGradient(64, 64, 58, 64, 64, 64); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
});
const haloTex = () => ctex("sunHalo", 256, 256, (g) => {
  const im = g.createImageData(256, 256);
  for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) {
    const u = Math.hypot(x - 127.5, y - 127.5) / 128;
    const a = (0.55 * Math.exp(-((u / 0.25) ** 2)) + 0.35 * Math.exp(-((u / 0.6) ** 2))) * (1 - Math.min(1, Math.max(0, (u - 0.8) / 0.2)));
    const i = (y * 256 + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = Math.round(255 * Math.min(1, a));
  }
  g.putImageData(im, 0, 0);
});

/** the flat 2D explanation diagram (shot 4): big duck + snail, boxed label, rule lines. */
const diagramTex = () => ctex("diagramBoard", 1080, 1500, (g) => {
  const W = 1080, H = 1500;
  g.fillStyle = "#f7f1e1"; g.fillRect(0, 0, W, H);
  g.fillStyle = "#fdfdf6"; g.strokeStyle = "#241726"; g.lineWidth = 10;
  g.beginPath(); g.roundRect(60, 44, W - 120, 230, 20); g.fill(); g.stroke();
  g.fillStyle = "#241726"; g.font = "bold 92px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("BEBEK =", W / 2, 118);
  g.fillText("PENJAGA SAWAH", W / 2, 216);
  // water band
  g.fillStyle = "#7fc2d8"; g.fillRect(60, 700, W - 120, 180);
  g.strokeStyle = "#241726"; g.lineWidth = 7; g.strokeRect(60, 700, W - 120, 180);
  // rice tufts
  g.strokeStyle = "#357c2c"; g.lineCap = "round";
  for (const rx of [150, 300, 780, 920]) for (let k = -2; k <= 2; k++) {
    g.lineWidth = 13; g.beginPath();
    g.moveTo(rx, 760); g.quadraticCurveTo(rx + k * 26, 600, rx + k * 48, 470 + Math.abs(k) * 26); g.stroke();
  }
  // pink snail eggs on a stem
  g.fillStyle = "#f26d9d";
  for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(918 + (i % 3) * 22 - 22, 600 + Math.floor(i / 3) * 24, 13, 0, Math.PI * 2); g.fill(); }
  // big duck centre, side view facing right, beak down toward the snail
  g.save(); g.translate(500, 620);
  g.fillStyle = "#f4efe2"; g.strokeStyle = "#241726"; g.lineWidth = 9;
  g.beginPath(); g.ellipse(0, 0, 215, 135, -0.08, 0, Math.PI * 2); g.fill(); g.stroke(); // body
  g.fillStyle = "#ddd2ba";
  g.beginPath(); g.ellipse(-30, -18, 140, 78, -0.25, 0, Math.PI * 2); g.fill(); g.stroke(); // wing
  g.fillStyle = "#f4efe2";
  g.beginPath(); g.moveTo(-195, -55); g.lineTo(-300, -150); g.lineTo(-255, -15); g.closePath(); g.fill(); g.stroke(); // tail up
  g.beginPath(); g.ellipse(185, -120, 62, 105, 0.5, 0, Math.PI * 2); g.fill(); g.stroke(); // neck
  g.beginPath(); g.arc(262, -205, 82, 0, Math.PI * 2); g.fill(); g.stroke(); // head
  g.fillStyle = "#f08a1e";
  g.beginPath(); g.ellipse(368, -182, 78, 30, 0.15, 0, Math.PI * 2); g.fill(); g.stroke(); // flat orange beak
  g.fillStyle = "#241726";
  g.beginPath(); g.arc(282, -232, 13, 0, Math.PI * 2); g.fill(); // eye
  g.restore();
  // snail bottom-right of the duck
  g.save(); g.translate(845, 800);
  g.fillStyle = "#8a7a5c"; g.strokeStyle = "#241726"; g.lineWidth = 7;
  g.beginPath(); g.ellipse(10, 26, 78, 30, 0, 0, Math.PI * 2); g.fill(); g.stroke();
  g.fillStyle = "#b07a35";
  g.beginPath(); g.arc(-18, -18, 62, 0, Math.PI * 2); g.fill(); g.stroke();
  g.strokeStyle = "#7d5322"; g.lineWidth = 8;
  for (const rr of [44, 29, 15]) { g.beginPath(); g.arc(-18, -18, rr, 0.4, Math.PI * 1.75); g.stroke(); }
  g.restore();
  // rule lines
  g.textAlign = "left"; g.textBaseline = "middle";
  const line = (y: number, col: string, bold: string, rest: string) => {
    g.fillStyle = col; g.font = "bold 58px sans-serif"; g.fillText(bold, 90, y);
    const w = g.measureText(bold).width;
    g.fillStyle = "#241726"; g.font = "58px sans-serif"; g.fillText(rest, 90 + w + 18, y);
  };
  line(985, "#2f7a4a", "MAKAN", "KEONG MAS + GULMA");
  line(1085, "#2f5f9e", "KOTORAN", "= PUPUK");
  line(1185, "#c96f2a", "15-30 EKOR", "/ 1.000 m2");
  g.textAlign = "center";
  g.fillStyle = "#c0353a"; g.font = "bold 54px sans-serif";
  g.fillText("TARIK SAAT PADI BERBUNGA", W / 2, 1345);
  g.fillStyle = "#241726"; g.font = "46px sans-serif";
  g.fillText("LEPAS 1-2 MINGGU SETELAH TANAM", W / 2, 1435);
});

/** every lens position of the film looking at its subject: centre, sides and top of frame (houses there are left out) */
const sightLines = (): Ray[] => {
  const out: Ray[] = [];
  for (const s of SHOTS) for (let f = s.a - 8; f < s.b + 8; f += 2) {
    const c = camAt(s.id, Math.max(0, f)), o = V(...c.pos), look = V(...c.look);
    const fw = look.clone().sub(o), len = fw.length();
    fw.normalize();
    const rt = fw.clone().cross(V(0, 1, 0)).normalize(), up = rt.clone().cross(fw);
    const ty = Math.tan((c.fov * Math.PI) / 360), tx = ty * (9 / 16);
    for (const [sx, sy] of [[0, 0], [-0.6, 0], [0.6, 0], [0, 0.6], [0, -0.4]])
      out.push({ o, d: fw.clone().addScaledVector(rt, sx * tx).addScaledVector(up, sy * ty), len, core: sx === 0 && sy === 0 });
  }
  return out;
};

type Mats = Record<string, THREE.Material>;

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight; private fill: THREE.DirectionalLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private sunDisc: THREE.Sprite; private sunHalo: THREE.Sprite;
  private moon: THREE.Sprite;
  private stars: THREE.Points;
  private sunCache = new Map<number, THREE.Vector3>();
  private cloudMaps: Record<"day" | "golden" | "night", THREE.Texture[]>;
  private fgs: { o: THREE.Object3D; a: number; b: number }[] = [];
  private clouds: THREE.Mesh[] = [];
  private diagram: THREE.Mesh;
  private sawah: SawahParts;
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();


  // ---- bumbu-bumbu kehidupan (user 12 Des 17:17): falling spinning leaves, birds crossing,
  // butterflies, kitchen smoke, water sparkle, dragonflies, hen + chicks on the bund,
  // wind-swayed grass tufts, fireflies at night. Kept at edges/background so word-triggered
  // close-ups stay clean. Pure function of t.
  private bumbu = new THREE.Group();
  private bLeaves: THREE.Mesh[] = [];
  private bBirds: THREE.Group[] = [];
  private bFlies: THREE.Group[] = [];   // butterflies
  private bSmoke: THREE.Sprite[] = [];
  private bSpark: THREE.Points[] = [];
  private bDragon: THREE.Group[] = [];
  private bHen!: THREE.Group; private bChicks: THREE.Group[] = [];
  private bTufts: THREE.Mesh[] = [];
  private bFireflies!: THREE.Points;
  private buildBumbu() {
    const G = this.bumbu;
    const mat = (c: string, extra: object = {}) => new THREE.MeshLambertMaterial({ color: c, ...extra });
    let seed = 31; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    // falling spinning leaves near palms / bund edges
    const leafGeo = new THREE.PlaneGeometry(0.16, 0.22);
    for (let i = 0; i < 16; i++) {
      const m = new THREE.Mesh(leafGeo, mat(i % 3 ? "#7fae3f" : "#c9a13b", { side: THREE.DoubleSide }));
      m.userData = { x: (i % 2 ? 1 : -1) * (5.5 + rnd() * 3.5), z: -6 + rnd() * 11, ph: rnd(), sp: 0.5 + rnd() * 0.5 };
      this.bLeaves.push(m); G.add(m);
    }
    // birds crossing the sky (flapping V wings)
    for (let i = 0; i < 5; i++) {
      const b = new THREE.Group();
      const wm = mat("#33415e", { side: THREE.DoubleSide });
      for (const sd of [-1, 1]) {
        const w = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 0.26), wm);
        w.position.x = sd * 0.42; w.name = sd < 0 ? "wl" : "wr"; b.add(w);
      }
      const body = new THREE.Mesh(new THREE.SphereGeometry(0.13, 8, 6), wm);
      body.scale.set(1, 0.8, 2.2); b.add(body);
      b.userData = { y: 11 + i * 1.6, z: -24 - i * 3, sp: 2.6 + i * 0.35, ph: i * 13 };
      this.bBirds.push(b); G.add(b);
    }
    // butterflies over the flower patches
    for (let i = 0; i < 4; i++) {
      const b = new THREE.Group();
      const wm = mat(["#f2a03d", "#e86aa8", "#7fb2e8", "#f6d34a"][i], { side: THREE.DoubleSide });
      for (const sd of [-1, 1]) {
        const w = new THREE.Mesh(new THREE.CircleGeometry(0.11, 8), wm);
        w.position.x = sd * 0.1; w.name = sd < 0 ? "wl" : "wr"; b.add(w);
      }
      b.userData = { cx: (i % 2 ? 5.4 : -5.2) + (rnd() - 0.5), cz: 5.6 + rnd() * 0.8, ph: rnd() * 9 };
      this.bFlies.push(b); G.add(b);
    }
    // kitchen smoke puffs from the backdrop house
    for (let i = 0; i < 10; i++) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: 0xe8e4da, transparent: true, opacity: 0.3, depthWrite: false }));
      sp.userData = { ph: i / 10 };
      this.bSmoke.push(sp); G.add(sp);
    }
    // water sparkle: two point clouds twinkling out of phase on both plots
    for (let k = 0; k < 2; k++) {
      const N = 70, pos = new Float32Array(N * 3);
      for (let i = 0; i < N; i++) {
        const left = rnd() < 0.5;
        pos[i * 3] = (left ? -7.4 : 0.7) + rnd() * 6.7;
        pos[i * 3 + 1] = 0.1;
        pos[i * 3 + 2] = -8 + rnd() * 13;
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      const pts = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 0.09, transparent: true, opacity: 0.7, depthWrite: false }));
      this.bSpark.push(pts); G.add(pts);
    }
    // dragonflies darting over the water
    for (let i = 0; i < 5; i++) {
      const d = new THREE.Group();
      const body = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.012, 0.42, 6), mat(i % 2 ? "#2e7fb8" : "#c94f4f"));
      body.rotation.x = Math.PI / 2; d.add(body);
      const wm = new THREE.MeshBasicMaterial({ color: 0xdff2ff, transparent: true, opacity: 0.55, side: THREE.DoubleSide });
      for (const sd of [-1, 1]) {
        const w = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.09), wm);
        w.rotation.x = -Math.PI / 2; w.position.set(sd * 0.17, 0.03, 0.08); d.add(w);
      }
      d.userData = { cx: (i % 2 ? 3.6 : -3.8) + (rnd() - 0.5) * 2, cz: -1 + rnd() * 4, ph: rnd() * 9 };
      this.bDragon.push(d); G.add(d);
    }
    // hen + chicks pecking on the front bund (right side, clear of the coop close-ups)
    const mkBird = (bodyC: string, s: number, comb: boolean) => {
      const g = new THREE.Group();
      const body = new THREE.Mesh(new THREE.SphereGeometry(0.17 * s, 10, 8), mat(bodyC));
      body.scale.set(1, 0.9, 1.25); body.position.y = 0.2 * s; g.add(body);
      const head = new THREE.Group(); head.name = "head"; head.position.set(0, 0.34 * s, 0.16 * s);
      const hm = new THREE.Mesh(new THREE.SphereGeometry(0.1 * s, 10, 8), mat(bodyC)); head.add(hm);
      const beak = new THREE.Mesh(new THREE.ConeGeometry(0.035 * s, 0.1 * s, 6), mat("#f08a1e"));
      beak.rotation.x = Math.PI / 2; beak.position.set(0, -0.01 * s, 0.13 * s); head.add(beak);
      if (comb) {
        const cb = new THREE.Mesh(new THREE.SphereGeometry(0.055 * s, 8, 6), mat("#d23b3b"));
        cb.scale.set(0.45, 1, 1.2); cb.position.y = 0.1 * s; head.add(cb);
      }
      g.add(head);
      const tail = new THREE.Mesh(new THREE.ConeGeometry(0.11 * s, 0.3 * s, 7), mat(bodyC));
      tail.position.set(0, 0.34 * s, -0.2 * s); tail.rotation.x = -0.8; g.add(tail);
      return g;
    };
    this.bHen = mkBird("#e8e2d4", 1.15, true); G.add(this.bHen);
    for (let i = 0; i < 3; i++) { const c = mkBird("#f6d34a", 0.55, false); this.bChicks.push(c); G.add(c); }
    // wind-swayed grass tufts along bund edges
    const tuftGeo = new THREE.ConeGeometry(0.055, 0.55, 5); tuftGeo.translate(0, 0.27, 0); // thin blades, not cones
    for (let i = 0; i < 26; i++) {
      const m = new THREE.Mesh(tuftGeo, mat(i % 3 ? "#5da244" : "#74b855"));
      const side = i % 3;
      m.position.set(side === 0 ? -8 + rnd() * 16 : side === 1 ? -0.35 + rnd() * 0.7 : (rnd() < 0.5 ? -8.05 : 8.05),
        BUND_Y, side === 0 ? 6.05 : -8 + rnd() * 13.5);
      m.userData = { ph: rnd() * 9 };
      this.bTufts.push(m); G.add(m);
    }
    // fireflies for the night segment
    {
      const N = 26, pos = new Float32Array(N * 3);
      for (let i = 0; i < N; i++) {
        pos[i * 3] = -7 + rnd() * 14; pos[i * 3 + 1] = 0.5 + rnd() * 1.3; pos[i * 3 + 2] = -6 + rnd() * 11;
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      this.bFireflies = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffe98a, size: 0.11, transparent: true, opacity: 0.9, depthWrite: false }));
      G.add(this.bFireflies);
    }
    this.root.add(G);
  }
  private updateBumbu(t: number, isNight: boolean) {
    for (const m of this.bLeaves) {
      const u = m.userData, cyc = (t * 0.09 * u.sp + u.ph) % 1;
      m.position.set(u.x + Math.sin(t * 1.7 + u.ph * 9) * 0.7, 4.6 - cyc * 4.4, u.z + Math.cos(t * 1.3 + u.ph * 7) * 0.5);
      m.rotation.set(t * 2.4 * u.sp + u.ph * 9, t * 3.1 * u.sp, t * 1.9);
      m.visible = cyc < 0.97;
    }
    for (const b of this.bBirds) {
      const u = b.userData, x = ((t * u.sp + u.ph) % 64) - 32;
      b.position.set(x, u.y + Math.sin(t * 1.4 + u.ph) * 0.5, u.z);
      b.rotation.y = Math.PI / 2;
      const flap = Math.sin(t * 9 + u.ph) * 0.75;
      const wl = b.getObjectByName("wl"), wr = b.getObjectByName("wr");
      if (wl) wl.rotation.z = flap; if (wr) wr.rotation.z = -flap;
      b.visible = !isNight;
    }
    for (const b of this.bFlies) {
      const u = b.userData;
      b.position.set(u.cx + Math.sin(t * 0.9 + u.ph) * 0.9, 0.85 + Math.sin(t * 2.3 + u.ph) * 0.28, u.cz + Math.cos(t * 0.7 + u.ph) * 0.55);
      b.rotation.y = Math.cos(t * 0.9 + u.ph) * 0.9;
      const flap = Math.sin(t * 16 + u.ph) * 0.95;
      const wl = b.getObjectByName("wl"), wr = b.getObjectByName("wr");
      if (wl) wl.rotation.y = flap; if (wr) wr.rotation.y = -flap;
      b.visible = !isNight;
    }
    for (const sp of this.bSmoke) {
      const cyc = (t * 0.07 + sp.userData.ph) % 1;
      sp.position.set(5.6 + cyc * 2.6 + Math.sin(t * 0.8 + sp.userData.ph * 9) * 0.3, 4.6 + cyc * 4.2, -15.5);
      const sc = 0.9 + cyc * 2.6; sp.scale.set(sc, sc, 1);
      (sp.material as THREE.SpriteMaterial).opacity = 0.34 * (1 - cyc) * Math.min(1, cyc * 6);
    }
    this.bSpark.forEach((pts, k) => {
      (pts.material as THREE.PointsMaterial).opacity = isNight ? 0.25 : 0.35 + 0.45 * Math.max(0, Math.sin(t * 3.2 + k * Math.PI));
    });
    for (const d of this.bDragon) {
      const u = d.userData;
      const x = u.cx + Math.sin(t * 1.15 + u.ph) * 1.5, z = u.cz + Math.sin(t * 1.7 + u.ph * 2) * 1.1;
      d.position.set(x, 0.55 + Math.sin(t * 3.1 + u.ph) * 0.16, z);
      d.rotation.y = Math.atan2(Math.cos(t * 1.15 + u.ph), Math.cos(t * 1.7 + u.ph * 2) * 1.4);
      d.visible = !isNight;
    }
    // hen walks a short patrol pecking; chicks trail and peck faster
    const henX = 6.1 + Math.sin(t * 0.32) * 1.15;
    this.bHen.position.set(henX, BUND_Y + Math.abs(Math.sin(t * 6)) * 0.02, 5.95);
    this.bHen.rotation.y = Math.cos(t * 0.32) >= 0 ? Math.PI / 2 : -Math.PI / 2;
    const hh2 = this.bHen.getObjectByName("head");
    if (hh2) hh2.rotation.x = Math.max(0, Math.sin(t * 2.2)) ** 4 * 0.95;
    this.bHen.visible = !isNight;
    this.bChicks.forEach((c, i) => {
      c.position.set(henX - 0.45 - i * 0.34 + Math.sin(t * 3 + i * 2) * 0.08, BUND_Y + Math.abs(Math.sin(t * 9 + i * 2.2)) * 0.025, 5.9 + (i % 2) * 0.22);
      c.rotation.y = this.bHen.rotation.y + Math.sin(t * 2 + i) * 0.4;
      const hd = c.getObjectByName("head");
      if (hd) hd.rotation.x = Math.max(0, Math.sin(t * 3.4 + i * 1.8)) ** 4 * 1.0;
      c.visible = !isNight;
    });
    for (const m of this.bTufts) {
      m.rotation.z = Math.sin(t * 2.1 + m.userData.ph + m.position.x * 0.35) * 0.16;
      m.rotation.x = Math.cos(t * 1.7 + m.userData.ph) * 0.08;
    }
    this.bFireflies.visible = isNight;
    if (isNight) (this.bFireflies.material as THREE.PointsMaterial).opacity = 0.45 + 0.5 * Math.abs(Math.sin(t * 1.8));
  }

  constructor(kit: Kit) {
    const R = this.root, M: Mats = {};
    // ---- sky + light ----
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() },
        c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el));
          c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el));
          c = mix(c, c4, smoothstep(e.z, e.w, el));
          gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK);
    R.add(this.sky);
    this.sunDisc = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: new THREE.Color(6.0, 4.4, 2.4), fog: false, depthWrite: false }));
    this.sunHalo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex(), color: new THREE.Color(1, 1, 1), fog: false, depthWrite: false, depthTest: true,
      transparent: true, blending: THREE.AdditiveBlending }));
    this.sunDisc.renderOrder = -0.5; this.sunHalo.renderOrder = 5;
    for (const m of [this.sunDisc, this.sunHalo]) { m.frustumCulled = false; m.layers.set(NOINK); R.add(m); }
    // moon for the night shot (pale disc, high up-left)
    this.moon = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(), color: new THREE.Color(1.6, 1.7, 2.0), fog: false, depthWrite: false }));
    this.moon.renderOrder = -0.5; this.moon.frustumCulled = false; this.moon.layers.set(NOINK); R.add(this.moon);
    // stars for the night shot (fixed dome of points, re-centred on the camera each frame)
    {
      const N = 160, pos = new Float32Array(N * 3);
      let seed = 7;
      const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
      for (let i = 0; i < N; i++) {
        const a = rnd() * Math.PI * 2, e = 0.12 + rnd() * 1.25, r = 900;
        pos[i * 3] = Math.cos(a) * Math.cos(e) * r;
        pos[i * 3 + 1] = Math.sin(e) * r;
        pos[i * 3 + 2] = Math.sin(a) * Math.cos(e) * r;
      }
      const sg = new THREE.BufferGeometry();
      sg.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      this.stars = new THREE.Points(sg, new THREE.PointsMaterial({ color: 0xffffff, size: 3, sizeAttenuation: false, transparent: true, opacity: 0.95, fog: false }));
      this.stars.layers.set(NOINK); this.stars.frustumCulled = false;
      R.add(this.stars);
    }
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(4096, 4096);
    this.fill = new THREE.DirectionalLight("#9fb8ff", 0.35);
    R.add(this.hemi, this.sun, this.sun.target, this.fill, this.fill.target);
    this.cloudMaps = {
      day: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud)),
      golden: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.golden.cloud)),
      night: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.night.cloud)),
    };
    for (let i = 0; i < 14; i++) {
      const a = (i / 14) * Math.PI * 2 + 0.3, d = 560 + (i % 3) * 70;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps.day[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const w = 130 + (i % 4) * 30;
      m.position.set(Math.cos(a) * d, 85 + (i % 4) * 42, Math.sin(a) * d); m.scale.set(w, w / 2, 1);
      m.layers.set(NOINK);
      this.clouds.push(m); R.add(m);
    }

    // ---- ground: bright textured grass, 400 x 400 m ----
    M.grass = lam("grassHD", () => ({ map: grassHD() }));
    const ground = new THREE.BufferGeometry();
    const G = 200;
    ground.setAttribute("position", new THREE.Float32BufferAttribute([-G, 0, G, G, 0, G, G, 0, -G, -G, 0, G, G, 0, -G, -G, 0, -G], 3));
    ground.setAttribute("normal", new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3));
    ground.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 140, 0, 140, 140, 0, 0, 140, 140, 0, 140], 2));
    const gm = new THREE.Mesh(ground, M.grass);
    gm.receiveShadow = true;
    R.add(gm);

    // ---- village yard (static batch) + hero bucket ----
    this.sawah = buildSawah(R, kit, sightLines());
    this.buildBumbu();

    // ---- diagram board (shot 6): flat 2D canvas on a board facing the yard ----
    const dmat = new THREE.MeshBasicMaterial({ map: diagramTex() });
    this.diagram = new THREE.Mesh(new THREE.PlaneGeometry(3.9, 5.4), dmat);
    this.diagram.position.set(DIAGRAM_AT[0], DIAGRAM_AT[1], DIAGRAM_AT[2]);
    this.diagram.layers.set(NOINK);
    this.diagram.visible = false;
    R.add(this.diagram);

    // the CAM agent's near framing objects: built once, never passed through the sight-line filter, toggled per frame
    for (const fg of FOREGROUND) {
      const o = kitClone(kit, fg.kit, fg.s ?? 1);
      if (!o) continue;
      o.position.set(...fg.pos); o.rotation.y = fg.yaw ?? 0; o.visible = false;
      this.fgs.push({ o, a: fg.a, b: fg.b }); R.add(o);
    }
  }

  /** camera-relative sun, frozen per shot: the shot's mean view direction turned by az toward screen right, lifted by el */
  private shotSun(id: number, s: ShotDef, L: LightPreset) {
    let v = this.sunCache.get(id);
    if (v) return v;
    let fx = 0, fz = 0;
    for (let f = s.a; f < s.b; f += 3) {
      const c = camAt(id, f), x = c.look[0] - c.pos[0], z = c.look[2] - c.pos[2], n = Math.hypot(x, z) || 1;
      fx += x / n; fz += z / n;
    }
    const n = Math.hypot(fx, fz) || 1; fx /= n; fz /= n;
    const ss = s as ShotDef & { sunAz?: number; sunEl?: number };
    const az = THREE.MathUtils.degToRad(ss.sunAz ?? L.az), el = THREE.MathUtils.degToRad(ss.sunEl ?? L.el);
    const hx = fx * Math.cos(az) - fz * Math.sin(az), hz = fz * Math.cos(az) + fx * Math.sin(az); // screen right = (-fz, fx)
    v = new THREE.Vector3(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize();
    this.sunCache.set(id, v);
    return v;
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = SHOTS[id - 1], light = lightAt(id, f), L = LIGHTS[light];
    // ---- camera ----
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.2; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK); // sky, clouds, stars and sun sprites live on the no-ink layer but are still rendered
    // ---- light rig: camera-relative sun frozen per shot, two-tone uniforms, shadow fit ----
    const K = LOOK[light], sunDir = this.shotSun(id, s, L);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.15 + 7, 12, 95);
    this.sun.position.copy(focus).addScaledVector(sunDir, 220); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera;
    sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 480; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    this.fill.intensity = 0; // not used by the two-tone shading
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...LOOK[light].bounce); TONE.uSat.value = LOOK[light].sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    // ---- sky, fog (colour = horizon colour, linear fogNear -> fogFar), sun disc + halo, clouds, stars, moon ----
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg));
    su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    this.stars.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar;
    scene.fog = this.fog; scene.background = null;
    const showSun = light === "golden";
    this.sunDisc.visible = this.sunHalo.visible = showSun;
    if (showSun) {
      this.sunDisc.position.copy(cam.position).addScaledVector(sunDir, 900);
      this.sunDisc.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(1.7)));
      this.sunHalo.position.copy(this.sunDisc.position); this.sunHalo.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(24)));
      (this.sunHalo.material as THREE.SpriteMaterial).color.set(L.sunDisc).multiplyScalar(1.3);
    }
    const isNight = light === "night";
    this.stars.visible = isNight;
    this.moon.visible = isNight;
    if (isNight) {
      this.moon.position.set(cam.position.x - 260, cam.position.y + 320, cam.position.z - 620);
      this.moon.scale.setScalar(70);
    }
    for (let i = 0; i < this.clouds.length; i++) {
      const m = this.clouds[i], mat = m.material as THREE.MeshBasicMaterial;
      m.lookAt(cam.position.x, m.position.y, cam.position.z);
      mat.map = this.cloudMaps[light][i % 4];
      m.visible = !isNight; // night sky stays clean + starry
    }
    this.updateBumbu(t, isNight);
    // ---- per-shot props: diagram board only in shot 4; rice stage + snails by shot ----
    this.diagram.visible = id === 4;
    const sw = this.sawah;
    sw.riceYoung.visible = id <= 2;
    sw.riceMature.visible = id === 3;
    sw.riceFlower.visible = id >= 5;
    sw.snailsNear.visible = id <= 3;
    sw.snailsRight.visible = id === 1 || id === 3;
    sw.eggs.visible = id <= 3;
    // ---- duck animation (pure function of shot + t; pose-to-pose pecks, fast decisive moves) ----
    // home anchors spread over Slamet's plot; in the twist shot the flock works Karso's plot
    const home = (i: number): [number, number] => {
      const col = i % 4, row = Math.floor(i / 4);
      return [-6.6 + col * 1.35 + (row % 2) * 0.5, 1.3 - row * 2.2];
    };
    sw.ducks.forEach((duck, i) => {
      const head = duck.getObjectByName("head");
      const peck = Math.max(0, Math.sin(t * 3.1 + i * 1.7)) ** 6; // sharp dip, held, snap back
      duck.visible = id !== 4;
      if (!duck.visible) return;
      if (id === 2 && i === 0) {
        // hero close-up: planted by the snail, pecking at it
        duck.position.set(HERO_DUCK[0], 0.1 + Math.sin(t * 2.4) * 0.015, HERO_DUCK[2]);
        duck.rotation.y = 0.95; // beak toward the snail at (-1.72, 2.62)
        if (head) head.rotation.x = 0.15 + peck * 0.85;
        return;
      }
      const twist = id === 5 && t < B.close;
      const [hx, hz] = home(i);
      const tx = twist ? -hx : hx; // mirror into Karso's plot for the twist
      // wander around the anchor (decisive little swims, not slow drift)
      const wx = tx + Math.sin(t * 0.55 + i * 2.3) * 0.34;
      const wz = hz + Math.cos(t * 0.43 + i * 1.9) * 0.32;
      if (id === 1) {
        // exit the coop, staggered wide, then swim out to the anchor.
        // Before exit (and at night, ducks roost in the coop): only 4 ducks in a neat gate row
        // with clear spacing, the rest hidden inside - 16 ducks in one spot interpenetrated.
        const night = t >= 33.2 && t < 40.16;
        const t0 = B.release - 6 + i * 0.34;
        if (night || t < t0) {
          if (i >= 4) { duck.visible = false; return; }
          duck.position.set(COOP_AT[0] + (i - 1.5) * 0.68, COOP_AT[1] + 0.16 + Math.abs(Math.sin(t * 3 + i * 1.7)) * 0.015, COOP_AT[2] - 0.3);
          duck.rotation.y = Math.PI + Math.sin(t * 1.3 + i * 2.1) * 0.18;
          if (head) head.rotation.x = -0.05 + Math.max(0, Math.sin(t * 2.1 + i * 1.9)) ** 4 * 0.5;
          return;
        }
        const u = clamp01((t - t0) / 5.5);
        const gate: [number, number, number] = [COOP_AT[0] + (i % 3 - 1) * 0.52, COOP_AT[1] + 0.16, COOP_AT[2] - 0.35];
        const water: [number, number, number] = [COOP_AT[0] + (i % 3 - 1) * 0.62, 0.1, 4.35];
        let x: number, y: number, z: number;
        if (u < 0.35) { const k = smooth(u / 0.35); x = gate[0] + (water[0] - gate[0]) * k; y = gate[1] + (water[1] - gate[1]) * k; z = gate[2] + (water[2] - gate[2]) * k; }
        else { const k = smooth((u - 0.35) / 0.65); x = water[0] + (wx - water[0]) * k; y = 0.1; z = water[2] + (wz - water[2]) * k; }
        duck.position.set(x, y + (u >= 0.35 ? Math.sin(t * 2.6 + i) * 0.015 : Math.abs(Math.sin(t * 9 + i)) * 0.03), z);
        duck.rotation.y = Math.atan2((u < 0.35 ? water[0] : wx) - x, (u < 0.35 ? water[2] : wz) - z);
        if (head) head.rotation.x = u < 0.35 ? -0.1 : peck * 0.7;
      } else {
        duck.position.set(wx, 0.1 + Math.sin(t * 2.6 + i * 1.3) * 0.015, wz);
        duck.rotation.y = Math.atan2(Math.cos(t * 0.55 + i * 2.3), -Math.sin(t * 0.43 + i * 1.9)) + Math.PI / 2;
        // twist: heads UP pecking grain heads; otherwise heads down pecking snails/weeds
        if (head) head.rotation.x = twist ? -0.55 + peck * 0.5 : 0.1 + peck * 0.8;
      }
    });
    // ---- ripple field: ducks (+ hero snail) stir the water; rice sway reads the same field ----
    RIPPLE.uTime.value = t;
    let ri = 0;
    sw.ducks.forEach((duck, i) => {
      const v = RIPPLE.uSrc.value[ri++];
      if (!duck.visible || duck.position.y > 0.22) { v.set(0, 0, 0, 0); return; } // still on the bund/ramp
      const peck = Math.max(0, Math.sin(t * 3.1 + i * 1.7)) ** 6;
      const hero = id === 2 && i === 0;
      v.set(duck.position.x, duck.position.z, hero ? 0.55 + peck * 0.75 : 0.8, i * 1.7);
    });
    const snailV = RIPPLE.uSrc.value[ri++];
    if (id === 2) snailV.set(-1.72, 2.62, 0.3, 2.1); else snailV.set(0, 0, 0, 0);
    for (; ri < RIPPLE.uSrc.value.length; ri++) RIPPLE.uSrc.value[ri].set(0, 0, 0, 0);
    // ---- foreground framing objects: inside their frames AND their own shot (so a crossfade layer never shows them) ----
    for (const g of this.fgs) g.o.visible = f >= g.a && f < g.b && g.a < s.b && g.b > s.a;
    // ---- cast + effects ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const st = stage(id, t, { pos: cam.position, right });
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const tint = light === "golden" ? "#ffcf9e" : "#ffffff";
    let ai = 0;
    const used: Actor[] = [];
    for (const p of st.places) {
      const sc2 = p.scale ?? 1;
      if (p.geo !== "swing" && !this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.1 * sc2, p.z), 3.5))) continue;
      const a = this.actor(ai++);
      const [w, h, k] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, w, h, k, p.draw);
      a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
      a.mesh.scale.set(p.mirror ? -sc2 : sc2, sc2, sc2);
      if (a.mat.emissiveMap) a.mat.emissive.set(tint); // legacy emissive card until the CHAR agent's cardShade lands
      a.mesh.castShadow = L.actorShadow;
      used.push(a);
    }
    for (let i = ai; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    let fi = 0;
    const fused: Fx[] = [];
    for (const p of st.fx) {
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y, p.z), Math.max(p.w, p.h)))) continue;
      const e = this.fx(fi++);
      e.r = this.pool.req(p.key, p.cw, p.ch, 1, p.draw);
      e.use(!!p.soft);
      e.mesh.visible = true;
      e.mesh.position.set(p.x, p.y, p.z);
      if (p.flat) e.mesh.rotation.set(-Math.PI / 2, 0, p.rot ?? 0);
      else { e.mesh.quaternion.copy(cam.quaternion); e.mesh.rotateZ(p.rot ?? 0); }
      e.mesh.scale.set(p.w, p.h, 1);
      fused.push(e);
    }
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (const a of used) a.bind();
    for (const e of fused) e.bind();
    return focus;
  }
}
