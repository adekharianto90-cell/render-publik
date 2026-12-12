// The whole place as one three.js scene: sky, clouds, stars + moon at night, the village yard
// (house, bale, bamboo fences, palms, round trees, dirt path, seedling beds, hero bucket),
// the flat 2D diagram board (shot 5) and the cast. update(id, f, camera) poses everything
// for shot `id` at frame f (pure function of id + f).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";
import { V, lam, buildVillage, Kit, Ray, kitClone } from "./build";
import { ctex, grassHD, cloudHD } from "./paint";
import { Pen } from "./toon";
import { LIGHTS, LOOK, LightPreset } from "./lights";
import { TONE, CHAR, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stage } from "./cast";
import { FPS, SHOTS, DIAGRAM_AT, camAt, V3, FOREGROUND, ShotDef, B, clamp01, smooth } from "./story";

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

/** the flat 2D explanation diagram (shot 5): bucket + floating egg + sunk/floating seeds, boxed label.
 *  Drawn like the reference's "TUNAS BANGUN" frame: plain light background, bold label, clear arrows. */
const diagramTex = () => ctex("diagramBoard", 1080, 1500, (g) => {
  const W = 1080, H = 1500;
  g.fillStyle = "#f7f1e1"; g.fillRect(0, 0, W, H);
  // title label box (two lines, portrait board)
  g.fillStyle = "#fdfdf6"; g.strokeStyle = "#241726"; g.lineWidth = 10;
  g.beginPath(); g.roundRect(60, 44, W - 120, 230, 20); g.fill(); g.stroke();
  g.fillStyle = "#241726"; g.font = "bold 92px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("YANG TENGGELAM", W / 2, 118);
  g.fillText("YANG BERNAS", W / 2, 216);
  // bucket (big, centre)
  const bx = 190, by = 360, bw = 700, bh = 700;
  g.fillStyle = "#3f6fb5"; g.strokeStyle = "#241726"; g.lineWidth = 9;
  g.beginPath(); g.roundRect(bx, by, bw, bh, 16); g.fill(); g.stroke();
  g.fillStyle = "#7fb8c9"; g.fillRect(bx + 10, by + 120, bw - 20, bh - 130); // water
  g.strokeStyle = "#241726"; g.lineWidth = 6;
  g.beginPath(); g.moveTo(bx + 10, by + 120); g.lineTo(bx + bw - 10, by + 120); g.stroke(); // water line
  // egg floating at the surface (white, tilted, tip above water)
  g.save(); g.translate(bx + bw / 2 - 60, by + 104); g.rotate(-0.35);
  g.fillStyle = "#f7f2e6"; g.strokeStyle = "#241726"; g.lineWidth = 7;
  g.beginPath(); g.ellipse(0, 0, 74, 96, 0, 0, Math.PI * 2); g.fill(); g.stroke();
  g.restore();
  // sunk seeds at the bottom (golden, oblong)
  g.fillStyle = "#d9a441"; g.strokeStyle = "#241726"; g.lineWidth = 6;
  for (const [sx, sy, rot] of [[bx + 120, by + bh - 90, 0.3], [bx + 260, by + bh - 70, -0.4], [bx + 400, by + bh - 95, 0.2], [bx + 540, by + bh - 75, -0.2]] as const) {
    g.save(); g.translate(sx, sy); g.rotate(rot);
    g.beginPath(); g.ellipse(0, 0, 38, 58, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    g.restore();
  }
  // floating seeds on the surface
  for (const [sx, sy, rot] of [[bx + 150, by + 150, 0.5], [bx + 540, by + 145, -0.3]] as const) {
    g.save(); g.translate(sx, sy); g.rotate(rot);
    g.beginPath(); g.ellipse(0, 0, 34, 52, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    g.restore();
  }
  // bottom labels: down = sinks = full, up = floats = hollow
  const arrow = (x: number, y: number, down: boolean, col: string) => {
    g.strokeStyle = col; g.fillStyle = col; g.lineWidth = 14; g.lineCap = "round";
    g.beginPath(); g.moveTo(x, down ? y : y + 110); g.lineTo(x, down ? y + 110 : y); g.stroke();
    g.beginPath();
    if (down) { g.moveTo(x - 30, y + 82); g.lineTo(x + 30, y + 82); g.lineTo(x, y + 138); }
    else { g.moveTo(x - 30, y + 28); g.lineTo(x + 30, y + 28); g.lineTo(x, y - 28); }
    g.closePath(); g.fill();
  };
  g.textAlign = "left";
  arrow(120, 1130, true, "#2f7a4a");
  g.fillStyle = "#2f7a4a"; g.font = "bold 64px sans-serif";
  g.fillText("TENGGELAM", 190, 1172);
  g.fillStyle = "#241726"; g.font = "64px sans-serif";
  g.fillText("= BERNAS", 640, 1172);
  arrow(120, 1280, false, "#c0353a");
  g.fillStyle = "#c0353a"; g.font = "bold 64px sans-serif";
  g.fillText("MENGAPUNG", 190, 1332);
  g.fillStyle = "#241726"; g.font = "64px sans-serif";
  g.fillText("= HAMPA", 640, 1332);
  // salt note at the very bottom
  g.fillStyle = "#241726"; g.font = "bold 46px sans-serif"; g.textAlign = "center";
  g.fillText("TELUR MENGAPUNG = GARAM CUKUP", W / 2, 1420);
  g.fillText("5-6 SENDOK / LITER", W / 2, 1472);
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
  private bucket: THREE.Group;
  private egg: THREE.Object3D | null = null;
  private floatSeeds: THREE.Object3D | null = null;
  private sunkSeeds: THREE.Object3D | null = null;
  private saltCrust: THREE.Mesh | null = null;
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();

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
    const parts = buildVillage(R, kit, sightLines());
    this.bucket = parts.bucket;
    this.saltCrust = parts.saltCrust;
    this.egg = this.bucket.getObjectByName("egg") ?? null;
    this.floatSeeds = this.bucket.getObjectByName("floatSeeds") ?? null;
    this.sunkSeeds = this.bucket.getObjectByName("sunkSeeds") ?? null;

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
    const t = f / FPS, s = SHOTS[id - 1], L = LIGHTS[s.light];
    // ---- camera ----
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.2; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = V(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK); // sky, clouds, stars and sun sprites live on the no-ink layer but are still rendered
    // ---- light rig: camera-relative sun frozen per shot, two-tone uniforms, shadow fit ----
    const K = LOOK[s.light], sunDir = this.shotSun(id, s, L);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = THREE.MathUtils.clamp(dist * 1.15 + 7, 12, 95);
    this.sun.position.copy(focus).addScaledVector(sunDir, 220); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera;
    sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 480; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    this.fill.intensity = 0; // not used by the two-tone shading
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...LOOK[s.light].bounce); TONE.uSat.value = LOOK[s.light].sat;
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
    const showSun = s.light === "golden";
    this.sunDisc.visible = this.sunHalo.visible = showSun;
    if (showSun) {
      this.sunDisc.position.copy(cam.position).addScaledVector(sunDir, 900);
      this.sunDisc.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(1.7)));
      this.sunHalo.position.copy(this.sunDisc.position); this.sunHalo.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(24)));
      (this.sunHalo.material as THREE.SpriteMaterial).color.set(L.sunDisc).multiplyScalar(1.3);
    }
    const isNight = s.light === "night";
    this.stars.visible = isNight;
    this.moon.visible = isNight;
    if (isNight) {
      this.moon.position.set(cam.position.x - 260, cam.position.y + 320, cam.position.z - 620);
      this.moon.scale.setScalar(70);
    }
    for (let i = 0; i < this.clouds.length; i++) {
      const m = this.clouds[i], mat = m.material as THREE.MeshBasicMaterial;
      m.lookAt(cam.position.x, m.position.y, cam.position.z);
      mat.map = this.cloudMaps[s.light][i % 4];
      m.visible = !isNight; // night sky stays clean + starry
    }
    // ---- per-shot props: the bucket hides for the diagram shot, the board shows only there ----
    this.bucket.visible = id !== 6;
    this.diagram.visible = id === 6;
    // ---- bucket story animation (pure function of t, beat times from story.ts B) ----
    // egg: absent -> dropped in (sinks) -> rises as salt is added -> floats with a gentle bob.
    // seeds: absent -> poured in, split floating/sunk -> floaters scooped away (shrink out).
    if (this.egg) {
      const e = this.egg;
      e.visible = t >= B.eggIn;
      if (e.visible) {
        const drop = clamp01((t - B.eggIn) / 0.55);
        const rise = smooth((t - B.eggRise[0]) / (B.eggRise[1] - B.eggRise[0]));
        const sunkY = 0.14, floatY = 0.44;
        let y = drop < 1 ? 0.95 + (sunkY - 0.95) * drop * drop : sunkY + (floatY - sunkY) * rise;
        if (rise >= 1) y += Math.sin(t * 2.2) * 0.008; // bobbing on the surface
        e.position.y = y;
        e.rotation.z = 0.25 * rise + (rise >= 1 ? Math.sin(t * 1.7) * 0.05 : 0); // tips as it floats
      }
    }
    const seedIn = smooth((t - B.seedPour[0]) / (B.seedPour[1] - B.seedPour[0]));
    if (this.sunkSeeds) {
      this.sunkSeeds.visible = t >= B.seedPour[0];
      this.sunkSeeds.position.y = (1 - seedIn) * 0.85; // falls in with the pour
    }
    if (this.floatSeeds) {
      const gone = smooth((t - B.discard[0]) / (B.discard[1] - B.discard[0]));
      this.floatSeeds.visible = t >= B.seedPour[0] && gone < 1;
      this.floatSeeds.position.y = (1 - seedIn) * 0.85 + gone * 0.35; // scooped up and away
      const sc = Math.max(0.001, 1 - gone);
      this.floatSeeds.scale.set(sc, sc, sc);
    }
    // ---- salt crust grows over Jono's bed during the twist pour, then stays ----
    if (this.saltCrust) {
      const k = smooth((t - B.twistPour[0]) / (B.twistPour[1] - B.twistPour[0]));
      this.saltCrust.visible = k > 0;
      this.saltCrust.scale.set(Math.max(0.001, k), 1, Math.max(0.001, k));
    }
    // ---- foreground framing objects: inside their frames AND their own shot (so a crossfade layer never shows them) ----
    for (const g of this.fgs) g.o.visible = f >= g.a && f < g.b && g.a < s.b && g.b > s.a;
    // ---- cast + effects ----
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const st = stage(id, t, { pos: cam.position, right });
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    const tint = s.light === "golden" ? "#ffcf9e" : "#ffffff";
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
