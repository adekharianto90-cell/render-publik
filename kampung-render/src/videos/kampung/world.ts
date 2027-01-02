// Dunia Kampung scene: sky, sun, clouds, river with flowing shader water,
// the village (kampung.ts), cast cards, and the living dynamics — palm crowns
// swaying, rice swaying, channel flowing, fish swimming head-first with
// ripples, a motorbike crossing the arched bridge (wheels on their axles,
// planted on the deck, no centre stand), lamps glowing at golden hour.
// update(id, f, camera, scene) poses everything for shot `id` at frame f
// (pure function of id + f).
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { staticFile } from "remotion";
import { Kit, lam } from "./build";
import { buildKampung, KampungDyn } from "./kampung";
import { ctex, waterNear, waterFar, cloudHD } from "./paint";
import { Pen } from "./toon";
import { LIGHTS, LOOK, LightPreset } from "./lights";
import { TONE, CHAR, LFB, twoTone, untone } from "./shade";
import { NOINK } from "./ink";
import { Pool, Actor, Fx, stage } from "./cast";
import { FPS, D0, SHOTS, RIVER, deckYAt, camAt, ShotDef, V3, motorAt, velozAt } from "./story";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { glowTex } from "./kampung";

// Ronde 2: tumbuhan TreeGen + Sei Rotan dan kendaraan kita sendiri (NMAX
// QENNAN + Veloz) dari public/kampung/ — bukan lagi kit Kenney prosedural.
const KAMPUNG_GLB = ["kelapa", "kelapa-lod", "mangga-lod", "mangga2-lod", "mangga-hero", "sukun-lod",
  "pisang-seirotan", "pisang-treegen-lod", "nmax", "veloz"];
let kitP: Promise<Kit> | null = null;
export const loadKit = () => {
  if (!kitP) {
    const loader = new GLTFLoader();
    kitP = Promise.all(KAMPUNG_GLB.map((n) => loader.loadAsync(staticFile(`kampung/${n}.glb`))
      .then((g) => [(n === "nmax" || n === "veloz" ? n : "veg:" + n), g.scene] as const)
      .catch(() => [n, null] as const)))
      .then((list) => Object.fromEntries(list.filter((e) => e[1]).map(([n, s]) => [n, s!])) as Kit);
  }
  return kitP;
};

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
void Pen;

export class World {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private hemi: THREE.HemisphereLight; private sun: THREE.DirectionalLight;
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private fog = new THREE.Fog("#bccbec", 25, 420);
  private WU: Record<string, THREE.IUniform>;
  private sunDisc: THREE.Sprite; private sunHalo: THREE.Sprite;
  private sunCache = new Map<number, THREE.Vector3>();
  private cloudMaps: Record<"day" | "golden" | "night", THREE.Texture[]>;
  private clouds: THREE.Mesh[] = [];
  private dyn: KampungDyn;
  private motor: THREE.Group; private motorWheels: THREE.Object3D[] = [];
  private veloz: THREE.Group; private velozWheels: THREE.Object3D[] = [];
  private rimDiscs: { m: THREE.Mesh; kind: "front" | "rear" | "veloz" }[] = [];
  private rimTex: THREE.Texture | null = null;
  private headPool: THREE.Mesh; private headSpot: THREE.SpotLight; private velozPool: THREE.Mesh;
  private rim: THREE.DirectionalLight; private envDone = false;
  private fish: { g: THREE.Group; tail: THREE.Mesh; rings: THREE.Mesh[]; lane: number; speed: number; off: number; ph: number }[] = [];
  private frustum = new THREE.Frustum();
  private m4 = new THREE.Matrix4(); private v = new THREE.Vector3(); private sph = new THREE.Sphere();

  constructor(kit: Kit) {
    const R = this.root;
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
    this.hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 1.1);
    this.sun = new THREE.DirectionalLight("#fff0d6", 2.6);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(4096, 4096);
    // lighting 3 titik paten (adaptasi): sun = key, hemisphere = fill, rim dari belakang
    this.rim = new THREE.DirectionalLight("#bcd8ff", 0.55);
    R.add(this.hemi, this.sun, this.sun.target, this.rim, this.rim.target);
    this.cloudMaps = { day: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud)), golden: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.golden.cloud)), night: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.night.cloud)) };
    for (let i = 0; i < 9; i++) {
      const a = (i / 9) * Math.PI * 2 + 0.3, d = 620 + (i % 3) * 60;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps.day[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const w = 130 + (i % 4) * 30;
      m.position.set(Math.cos(a) * d, 120 + (i % 4) * 38, Math.sin(a) * d); m.scale.set(w, w / 2, 1);
      m.layers.set(NOINK);
      this.clouds.push(m); R.add(m);
    }

    // ---- the village ----
    this.dyn = buildKampung(R, kit);

    // ---- river water (flowing shader, clear blue) ----
    const wNear = waterNear(), wFar = waterFar();
    for (const t of [wNear, wFar]) { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 16; t.needsUpdate = true; }
    this.WU = {
      wNearC: { value: new THREE.Color() }, wMidC: { value: new THREE.Color() }, wFarC: { value: new THREE.Color() },
      wCrest: { value: new THREE.Color() }, wTrough: { value: new THREE.Color() }, wGlint: { value: new THREE.Color() },
      wShade: { value: new THREE.Vector3(0.5, 0.56, 0.72) }, wNearTex: { value: wNear }, wFarTex: { value: wFar }, wTime: { value: 0 },
    };
    const waterM = new THREE.MeshLambertMaterial({ color: 0xffffff });
    waterM.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, this.WU);
      sh.vertexShader = sh.vertexShader
        .replace("#include <common>", "#include <common>\nvarying vec3 vWP;")
        .replace("#include <project_vertex>", "#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;");
      sh.fragmentShader = sh.fragmentShader
        .replace("#include <common>", WATER_DECL)
        .replace("#include <map_fragment>", WATER_COL)
        .replace("#include <lights_fragment_begin>", "float sunVis = 1.0;\n" + LFB)
        .replace("#include <lights_fragment_end>", "#include <lights_fragment_end>\n  reflectedLight.directDiffuse = diffuseColor.rgb * mix(wShade, vec3(1.0), sunVis);\n  reflectedLight.indirectDiffuse = vec3(0.0);");
    };
    waterM.customProgramCacheKey = () => "river1";
    const wg = new THREE.BufferGeometry();
    const wy = RIVER.waterY;
    wg.setAttribute("position", new THREE.Float32BufferAttribute([-320, wy, RIVER.z1 + 2, 320, wy, RIVER.z1 + 2, 320, wy, RIVER.z0 - 2, -320, wy, RIVER.z1 + 2, 320, wy, RIVER.z0 - 2, -320, wy, RIVER.z0 - 2], 3));
    wg.setAttribute("normal", new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3));
    wg.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1], 2));
    const wm = new THREE.Mesh(wg, waterM);
    wm.receiveShadow = true;
    R.add(wm);

    // ---- kendaraan kita sendiri: NMAX QENNAN + Veloz (GLB asli, bentuk tidak diubah) ----
    this.motor = new THREE.Group();
    this.veloz = new THREE.Group();
    const built = this.buildVehicles(kit);
    this.headPool = built.headPool; this.headSpot = built.headSpot; this.velozPool = built.velozPool;
    R.add(this.motor, this.veloz);

    // ---- fish: head-first swimmers with ripple rings ----
    const fishCols = ["#e8823a", "#c9d4d8", "#3a9e8a", "#e8b13a", "#d86a7a"];
    for (let i = 0; i < 5; i++) {
      const g = new THREE.Group();
      const bodyM = lam("fishK" + i, () => ({ color: fishCols[i] }));
      const body = new THREE.Mesh(new THREE.SphereGeometry(0.3, 14, 10), bodyM);
      body.scale.set(1.5, 0.62, 0.5);
      body.castShadow = false;
      const tail = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.42, 4), bodyM);
      tail.scale.set(1, 1, 0.28);
      tail.position.x = -0.58;
      tail.rotation.z = Math.PI / 2;
      const fin = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.3, 4), bodyM);
      fin.scale.set(1, 1, 0.3);
      fin.position.set(-0.05, 0.22, 0);
      const eyeM = lam("fishEyeK", () => ({ color: "#1d1b22" }));
      for (const s of [-1, 1]) {
        const eye = new THREE.Mesh(new THREE.SphereGeometry(0.045, 8, 6), eyeM);
        eye.position.set(0.34, 0.05, s * 0.13);
        g.add(eye);
      }
      g.add(body, tail, fin);
      const rings: THREE.Mesh[] = [];
      for (let k = 0; k < 2; k++) {
        const ring = new THREE.Mesh(new THREE.RingGeometry(0.42, 0.5, 28),
          new THREE.MeshBasicMaterial({ color: "#dff6fc", transparent: true, opacity: 0.5, depthWrite: false, side: THREE.DoubleSide }));
        ring.rotation.x = -Math.PI / 2;
        ring.renderOrder = 0.4;
        rings.push(ring);
        R.add(ring);
      }
      R.add(g);
      this.fish.push({ g, tail, rings, lane: -44 - i * 2.3, speed: 1.15 + i * 0.22, off: i * 27, ph: i * 1.7 });
    }
  }

  /** NMAX QENNAN (paten kendaraan GLB, satuan cm, depan = -Z) + Veloz MPV
   *  chibi paten (mobil_mpv_chibi diekspor GLB, depan = +X). Roda tepat di as
   *  GLB asli (pivot PATEN_Roda*_Pivot / MPV_Roda_*), menapak tanah (bbox
   *  min.y diangkat ke 0), standar tengah tidak turun saat bergerak, lampu
   *  hidup menerangi jalan + pantulan kolong menyebar lembut. */
  private buildVehicles(kit: Kit) {
    const contactDisc = (w: number, l: number) => {
      const d = new THREE.Mesh(new THREE.PlaneGeometry(w, l),
        new THREE.MeshBasicMaterial({ map: glowTex(), color: "#14161a", transparent: true, opacity: 0.4, depthWrite: false }));
      d.rotation.x = -Math.PI / 2; d.position.y = 0.02; d.renderOrder = 0.5; d.layers.set(NOINK);
      return d;
    };
    const lightPool = (w: number, l: number) => {
      const p = new THREE.Mesh(new THREE.PlaneGeometry(w, l),
        new THREE.MeshBasicMaterial({ map: glowTex(), color: "#ffd9a0", transparent: true, opacity: 0.22,
          depthWrite: false, blending: THREE.AdditiveBlending }));
      p.rotation.x = -Math.PI / 2; p.position.y = 0.035; p.renderOrder = 0.6; p.layers.set(NOINK);
      return p;
    };
    // radial blur pelek paten (adaptasi kesan ngebut): cakram jari-jari tersapu
    // di bidang roda, opacity mengikuti kecepatan; roda terkunci saat skid = hilang
    if (!this.rimTex) {
      this.rimTex = ctex("rimBlurK", 256, 256, (g) => {
        g.clearRect(0, 0, 256, 256);
        for (let i = 0; i < 90; i++) {
          const a0 = (i / 90) * Math.PI * 2, sweep = 0.5 + (i % 5) * 0.14;
          const rad = 34 + (i % 7) * 12;
          g.strokeStyle = `rgba(205,212,220,${0.1 + (i % 4) * 0.07})`;
          g.lineWidth = 5 + (i % 3) * 3; g.lineCap = "round";
          g.beginPath(); g.arc(128, 128, rad, a0, a0 + sweep); g.stroke();
        }
        g.strokeStyle = "rgba(160,168,178,0.55)"; g.lineWidth = 7;
        g.beginPath(); g.arc(128, 128, 116, 0, Math.PI * 2); g.stroke();
        g.fillStyle = "rgba(70,76,86,0.8)";
        g.beginPath(); g.arc(128, 128, 24, 0, Math.PI * 2); g.fill();
      });
      this.rimTex.center.set(0.5, 0.5);
    }
    const rimDisc = (parent: THREE.Group, x: number, y: number, z: number, rad: number, kind: "front" | "rear" | "veloz") => {
      const d = new THREE.Mesh(new THREE.CircleGeometry(rad, 28),
        new THREE.MeshBasicMaterial({ map: this.rimTex!, transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide }));
      d.rotation.y = Math.PI / 2; d.position.set(x, y, z);
      d.renderOrder = 2; d.layers.set(NOINK);
      parent.add(d);
      this.rimDiscs.push({ m: d, kind });
    };
    // ---- NMAX QENNAN ----
    let headPool = lightPool(2.6, 5.2), headSpot = new THREE.SpotLight("#ffe6bb", 0, 16, 0.62, 0.85, 1.2);
    if (kit.nmax) {
      const nmax = kit.nmax;
      nmax.traverse((o) => {
        if (o.name === "PATEN_Lantai") o.visible = false; // lantai studio paten, bukan bagian motor
        const mesh = o as THREE.Mesh;
        // ronde 4 paten pengguna: "Khusus kendaraan jangan pakai outline" ->
        // semua mesh kendaraan ke layer NOINK (keluar dari ink pass); karakter,
        // tumbuhan, benda dan dunia tetap ink. Bayangan/cahaya tidak berubah:
        // kamera utama melihat layer NOINK dan shadow pass mengikuti kamera.
        if (mesh.isMesh) { mesh.castShadow = true; mesh.receiveShadow = true; mesh.layers.set(NOINK); }
        if (o.name === "PATEN_RodaDepan_Pivot" || o.name === "PATEN_RodaBelakang_Pivot") this.motorWheels.push(o);
      });
      const inner = new THREE.Group();
      inner.scale.setScalar(0.01); // GLB satuan cm
      inner.add(nmax);
      const bb = new THREE.Box3().setFromObject(inner);
      inner.position.y = -bb.min.y; // roda menapak tepat di y=0
      inner.position.z = -(bb.min.z + bb.max.z) / 2 + 0.04;
      this.motor.add(inner);
      this.motor.add(contactDisc(1.15, 2.5));
      for (const s of [-1, 1]) { // cakram radial blur di kedua sisi roda depan/belakang
        rimDisc(this.motor, s * 0.062, 0.30, 0.67, 0.285, "front");
        rimDisc(this.motor, s * 0.062, 0.30, -0.68, 0.285, "rear");
      }
      headPool.position.set(0, 0.035, 2.9); // di depan motor (arah hadap +Z lokal grup)
      this.motor.add(headPool);
      headSpot.position.set(0, 0.85, 0.75);
      headSpot.target.position.set(0, 0, 7);
      this.motor.add(headSpot, headSpot.target);
    }
    // ---- Veloz ----
    const velozPool = lightPool(3.4, 5.6);
    if (kit.veloz) {
      const veloz = kit.veloz;
      veloz.traverse((o) => {
        const mesh = o as THREE.Mesh;
        if (mesh.isMesh) {
          mesh.castShadow = true; mesh.receiveShadow = true;
          mesh.layers.set(NOINK); // ronde 4 paten: kendaraan tanpa outline (lihat NMAX di atas)
          const mm = mesh.material as THREE.MeshStandardMaterial;
          if (mm && "envMapIntensity" in mm) mm.envMapIntensity = 1.6; // clear coat Veloz terbaca
          // ronde 3: cat merah diterangkan di sisi bayangan (tetap merah paten, tidak gelap)
          if (mm && mm.color && mm.color.r > 0.22 && mm.color.r > mm.color.g * 1.7) {
            mm.color.multiplyScalar(1.38);
            if (mm.emissive) mm.emissive.set("#380d07");
          }
        }
        if (/^MPV_Roda_(Depan|Belakang)(Kiri|Kanan)$/.test(o.name)) this.velozWheels.push(o);
      });
      const inner = new THREE.Group();
      inner.scale.setScalar(1.15);
      inner.rotation.y = -Math.PI / 2; // depan +X -> +Z lokal grup
      inner.add(veloz);
      const bb = new THREE.Box3().setFromObject(inner);
      inner.position.y = -bb.min.y;
      this.veloz.add(inner);
      this.veloz.add(contactDisc(2.2, 3.7));
      for (const sx of [-1, 1]) for (const sz of [-1, 1])
        rimDisc(this.veloz, sx * 0.8, 0.31, sz * 1.02, 0.3, "veloz");
      velozPool.position.set(0, 0.035, 3.4);
      this.veloz.add(velozPool);
    }
    return { headPool, headSpot, velozPool };
  }

  private shotSun(id: number, s: ShotDef, L: LightPreset) {
    let v = this.sunCache.get(id);
    if (v) return v;
    let fx = 0, fz = 0;
    for (let f = s.a; f < s.b; f += 3) {
      const c = camAt(id, f), x = c.look[0] - c.pos[0], z = c.look[2] - c.pos[2], n = Math.hypot(x, z) || 1;
      fx += x / n; fz += z / n;
    }
    const n = Math.hypot(fx, fz) || 1; fx /= n; fz /= n;
    const az = THREE.MathUtils.degToRad(L.az), el = THREE.MathUtils.degToRad(L.el);
    const hx = fx * Math.cos(az) - fz * Math.sin(az), hz = fz * Math.cos(az) + fx * Math.sin(az);
    v = new THREE.Vector3(hx * Math.cos(el), Math.sin(el), hz * Math.cos(el)).normalize();
    this.sunCache.set(id, v);
    return v;
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(id: number, f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const t = f / FPS, s = SHOTS[id - 1], L = LIGHTS[s.light];
    const c = camAt(id, f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.2; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const focus = new THREE.Vector3(...c.look), dist = cam.position.distanceTo(focus);
    cam.layers.enable(NOINK);
    // ---- light rig ----
    const K = LOOK[s.light], sunDir = this.shotSun(id, s, L);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    let Rr = THREE.MathUtils.clamp(dist * 1.15 + 7, 12, 95);
    if (s.light === "golden") Rr = Math.max(Rr, 30);
    this.sun.position.copy(focus).addScaledVector(sunDir, 220); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera;
    sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 480; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    // ---- sky, fog, sun disc, clouds ----
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg));
    su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = Math.max(L.fogNear, 95); this.fog.far = Math.max(L.fogFar, 540);
    scene.fog = this.fog; scene.background = null;
    const showSun = s.light === "golden";
    this.sunDisc.visible = this.sunHalo.visible = showSun;
    if (showSun) {
      this.sunDisc.position.copy(cam.position).addScaledVector(sunDir, 900);
      this.sunDisc.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(1.7)));
      this.sunHalo.position.copy(this.sunDisc.position); this.sunHalo.scale.setScalar(2 * 900 * Math.tan(THREE.MathUtils.degToRad(24)));
      (this.sunHalo.material as THREE.SpriteMaterial).color.set(L.sunDisc).multiplyScalar(1.3);
    }
    for (let i = 0; i < this.clouds.length; i++) {
      const m = this.clouds[i], mat = m.material as THREE.MeshBasicMaterial;
      m.lookAt(cam.position.x, m.position.y, cam.position.z);
      mat.map = this.cloudMaps[s.light][i % 4];
    }
    // ---- water colours + living time uniforms ----
    const W = this.WU, wc = K.water;
    untone(wc.near, W.wNearC.value); untone(wc.mid, W.wMidC.value); untone(wc.far, W.wFarC.value);
    untone(wc.crest, W.wCrest.value); untone(wc.trough, W.wTrough.value); untone(wc.glint, W.wGlint.value);
    W.wShade.value.set(...wc.shade); W.wTime.value = t;
    this.dyn.swayU.value = t;
    this.dyn.flowU.value = t;
    this.dyn.genanganTex.offset.set((t * 0.004) % 1, (t * 0.011) % 1);
    // ---- pohon bergoyang: sway shader vegetasi TreeGen/Sei Rotan ----
    this.dyn.swayU.value = t;
    this.dyn.setLight(s.light);
    // rim light dari belakang-atas (3 titik), warna mengikuti preset
    this.rim.position.copy(focus).addScaledVector(sunDir, -160).add(new THREE.Vector3(0, 70, 0));
    this.rim.target.position.copy(focus);
    this.rim.color.set(s.light === "golden" ? "#ffb37a" : "#bcd8ff");
    this.rim.intensity = s.light === "golden" ? 0.9 : 0.55;
    // environment untuk clear coat / chrome / kaca kendaraan paten (PBR adaptation)
    if (!this.envDone) {
      this.envDone = true;
      const pmrem = new THREE.PMREMGenerator((window as unknown as { __gl?: THREE.WebGLRenderer }).__gl
        ?? new THREE.WebGLRenderer());
      scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
      scene.environmentIntensity = 0.5;
    }
    // ---- lamps: emissive bloom at golden hour ----
    const bulbCol = s.light === "golden" ? new THREE.Color(3.4, 2.4, 1.25) : new THREE.Color(0.85, 0.82, 0.72);
    for (const bulb of this.dyn.bulbs) (bulb.material as THREE.MeshBasicMaterial).color.copy(bulbCol);
    // ---- NMAX QENNAN: roda di as asli, skid stop, suspensi, lampu hidup ----
    const mo = motorAt(t);
    this.motor.visible = mo.visible;
    if (mo.visible) {
      const speedK = mo.stopped ? 0 : 1;
      const susp = Math.sin(t * 15.5) * 0.009 * speedK; // suspension travel paten
      this.motor.position.set(mo.x, mo.y + susp, mo.z);
      // model depan = -Z: dir +1 (ke utara +Z) -> putar PI; pitch/roll skid dipertahankan
      this.motor.rotation.set(mo.pitch * mo.dir, mo.dir > 0 ? Math.PI : 0, mo.roll);
      for (const w of this.motorWheels) w.rotation.x = -mo.wheel;
      const golden = s.light === "golden";
      (this.headPool.material as THREE.MeshBasicMaterial).opacity = golden ? 0.5 : 0.3;
      this.headSpot.intensity = golden ? 60 : 26; // lampu hidup menerangi jalan
    }
    // ---- Veloz: melintas pelan / parkir, roda di poros menapak ----
    const vz = velozAt(t);
    this.veloz.position.set(vz.x, vz.y + (vz.moving ? Math.sin(t * 13) * 0.006 : 0), vz.z);
    this.veloz.rotation.set(vz.pitch * vz.dir, vz.dir > 0 ? 0 : Math.PI, 0);
    for (const w of this.velozWheels) w.rotation.z = -vz.wheel; // as roda Veloz = sumbu Z model
    (this.velozPool.material as THREE.MeshBasicMaterial).opacity =
      s.light === "golden" && vz.moving ? 0.42 : 0.08;
    // radial blur pelek: opacity mengikuti kecepatan roda; belakang hilang saat
    // terkunci skid, depan tetap berputar; tekstur berputar pelan (sapu jari-jari)
    if (this.rimTex) this.rimTex.rotation = (mo.visible ? mo.wheel : vz.wheel) * 0.22;
    for (const rd of this.rimDiscs) {
      const mat = rd.m.material as THREE.MeshBasicMaterial;
      if (rd.kind === "veloz") mat.opacity = Math.min(1, vz.speed / 13) * 0.55;
      else if (!mo.visible) mat.opacity = 0;
      else if (rd.kind === "rear" && mo.skid > 0.05) mat.opacity = 0; // roda belakang terkunci
      else mat.opacity = Math.min(1, mo.speed / 15) * 0.62;
      rd.m.visible = mat.opacity > 0.02;
    }
    // camera shake paten: hanya saat skid (hook shot 1 tetap stabil)
    if (mo.visible && mo.skid > 0.05) {
      cam.position.x += Math.sin(t * 61) * 0.02 * mo.skid;
      cam.position.y += Math.cos(t * 53) * 0.016 * mo.skid;
      cam.rotateZ(Math.sin(t * 47) * 0.004 * mo.skid);
    }
    // ---- fish: head-first, tail wag, ripple rings ----
    for (const fs of this.fish) {
      const span = 150;
      const x = -75 + ((t * fs.speed + fs.off) % span);
      const bob = Math.sin(t * 2.1 + fs.ph) * 0.05;
      fs.g.position.set(x, RIVER.waterY + 0.04 + bob, fs.lane + Math.sin(t * 0.5 + fs.ph) * 0.7);
      fs.g.rotation.y = Math.sin(t * 3.2 + fs.ph) * 0.16;
      fs.tail.rotation.y = Math.sin(t * 7 + fs.ph) * 0.55;
      fs.rings.forEach((ring, k) => {
        const u = ((t * 0.55 + fs.ph + k * 0.5) % 1);
        ring.position.set(x - 0.2, RIVER.waterY + 0.03, fs.g.position.z);
        ring.scale.setScalar(0.7 + u * 2.2);
        (ring.material as THREE.MeshBasicMaterial).opacity = 0.5 * (1 - u);
      });
    }
    // ---- cast + effects ----
    const right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0);
    const st = stage(id, t, { pos: cam.position, right });
    this.frustum.setFromProjectionMatrix(this.m4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    let ai = 0;
    const used: Actor[] = [];
    for (const p of st.places) {
      const sc2 = p.scale ?? 1;
      if (!this.frustum.intersectsSphere(this.sph.set(this.v.set(p.x, p.y + 1.1 * sc2, p.z), 3.5))) continue;
      const a = this.actor(ai++);
      const [w, h, k] = p.size ?? [300, 500, 0.5];
      a.r = this.pool.req(p.key, w, h, k, p.draw);
      a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      a.mesh.rotation.set(0, p.yaw ?? Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.roll ?? 0);
      a.mesh.scale.set(p.mirror ? -sc2 : sc2, sc2, sc2);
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

const WATER_DECL = `#include <common>
varying vec3 vWP;
uniform vec3 wNearC, wMidC, wFarC, wCrest, wTrough, wGlint, wShade;
uniform sampler2D wNearTex, wFarTex;
uniform float wTime;`;
const WATER_COL = `
  vec3 wV = vWP - cameraPosition;
  float wd = length(wV);
  float wDep = asin(clamp(-wV.y / wd, 0.0, 1.0));
  float wf = 1.0 - smoothstep(0.0, 0.42, wDep);
  vec3 wc = mix(mix(wNearC, wMidC, smoothstep(0.0, 0.55, wf)), wFarC, smoothstep(0.55, 1.0, wf));
  vec2 wp = vWP.xz + vec2(0.35 * wTime, 0.0);
  vec4 mk = mix(texture2D(wNearTex, wp / 8.0), texture2D(wFarTex, wp / 40.0 + 0.37), smoothstep(25.0, 90.0, wd));
  wc = mix(wc, wTrough, mk.g * 0.6);
  wc = mix(wc, wCrest, mk.r * 0.7);
  wc = mix(wc, wGlint, mk.b * (0.3 + 0.5 * wf));
  diffuseColor.rgb = wc;`;
