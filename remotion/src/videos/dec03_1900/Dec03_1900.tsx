// Dec03_1900Short — Kelapa Miring ke Laut.
// Gaya 2 Des (panduan-gaya-ributapasih.md): karakter RianShort, lingkungan
// pantai bertekstur, kamera ganti tiap beat, hard cut, pencahayaan ikut
// waktu (sore keemasan -> senja jingga -> malam awal), caption dua lapis.
// FINAL (29 Nov 2026, ~09:15 WIB): VO Bodi asli 89,54 dtk, 216/216 kata,
// TOTAL 2760 frame = 92 dtk dari word timings ASLI; VO placeholder bisu di
// repo (public/vo-dec03-1900.mp3), VO asli di-mux lokal saat assembly.
// Mulut tetap tertutup — tanpa lip-sync.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt, keywordAt } from "./story";

export const DEC03_1900_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const Dec03_1900Short: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  // Rian grammar: flash putih 4 frame di akhir adegan 1 (frame 407-410),
  // dip 8 frame di batas adegan 9 (pantai desa -> pantai lain, frame 2335)
  // dengan warna senja jingga.
  const FLASH = [1, 0.75, 0.45, 0.2];
  const flashOp = f >= 407 && f < 411 ? FLASH[f - 407] : 0;
  let dipOp = 0;
  const DIP_AT = 2335;
  const DIP_COLOR = "#ff9a5a";
  const k = f - (DIP_AT - 4);
  if (k >= 0 && k < 4) dipOp = Math.max(dipOp, (k + 1) / 4);
  else if (k >= 4 && k < 8) dipOp = Math.max(dipOp, 1 - (k - 3) / 4);
  // Lapis 2: kata kunci kinetik — SATU kata BESAR di tengah layar, pop
  // scale-in ~6 frame di awal jendela. Font menyesuaikan panjang kata
  // supaya tidak terpotong di tepi (lebar aman ~1000 px). Kata dengan
  // " / " dipecah jadi dua baris.
  let kwFont = 160;
  let kwLines: string[] = [];
  let kwScale = 1;
  if (kw) {
    kwLines = kw.text.split(" / ");
    const longest = Math.max(...kwLines.map((s) => s.length));
    // DejaVu Sans 900: advance huruf kapital ~0,80 em (diukur dari still
    // f60 ronde 1 dec02: "MENGAPUNG" 160px terpotong di tepi). Lebar aman 980 px.
    kwFont = Math.min(140, Math.floor(980 / (longest * 0.8)));
    const elapsed = (t - kw.start) * FPS;
    kwScale = elapsed < 6 ? 1.28 - 0.28 * (elapsed / 6) : 1;
  }
  return (
    <AbsoluteFill style={{ background: "#ffd9a0" }}>
      <ThreeCanvas
        width={1080}
        height={1920}
        dpr={1}
        gl={{ antialias: true, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
        camera={{ fov: 46, near: 0.2, far: 120 }}
      >
        <Inner />
      </ThreeCanvas>
      {kw && (
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 260 }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              fontSize: kwFont,
              lineHeight: 1.05,
              color: "#ffffff",
              textAlign: "center",
              maxWidth: 1020,
              whiteSpace: "nowrap",
              transform: `scale(${kwScale})`,
              WebkitTextStroke: "3px #000000",
              textShadow:
                "0 5px 0 #000, 5px 0 0 #000, -5px 0 0 #000, 0 -5px 0 #000, 5px 5px 0 #000, -5px -5px 0 #000, 5px -5px 0 #000, -5px 5px 0 #000",
            }}
          >
            {kwLines.map((line, i) => (
              <div key={i}>{line}</div>
            ))}
          </div>
        </AbsoluteFill>
      )}
      {cap && (
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 120 }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              fontSize: 52,
              lineHeight: 1.18,
              color: "#ffffff",
              textAlign: "center",
              maxWidth: 1020,
              whiteSpace: "nowrap",
              WebkitTextStroke: "2px #000000",
              textShadow:
                "0 3px 0 #000, 3px 0 0 #000, -3px 0 0 #000, 0 -3px 0 #000, 3px 3px 0 #000, -3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000",
            }}
          >
            {cap.segs.map((s, i) => (
              <span key={i} style={s.yellow ? { color: "#FFD21F" } : undefined}>
                {s.text}
              </span>
            ))}
          </div>
        </AbsoluteFill>
      )}
      {flashOp > 0 && (
        <AbsoluteFill style={{ background: "#ffffff", opacity: flashOp }} />
      )}
      {dipOp > 0 && (
        <AbsoluteFill style={{ background: DIP_COLOR, opacity: dipOp }} />
      )}
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
