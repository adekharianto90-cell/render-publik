// Dec02_1230Short — Kunang-Kunang Serempak di Sungai Bakau, 12:30 2 Des 2026.
// Gaya 2 Des: karakter RianShort flat; lingkungan malam bertekstur; kamera
// RianShort (shot panjang, reframe 55%); flash putih 4 frame di akhir
// adegan 1 (frame 235-238); kick 7 frame di kata PTEROPTYX (70,38 dtk,
// KICKS di butini.ts). Mulut tetap tertutup — tanpa lip-sync.
// Caption LAPIS 1 (narasi bawah, captions.ts) + LAPIS 2 kata kunci kinetik
// BESAR di tengah layar selama jendela keyword (fontSize menyesuaikan
// panjang kata supaya tidak terpotong di tepi, pop scale-in ~6 frame).
// VO asli di-mux belakangan; di repo hanya placeholder bisu
// public/vo-dec02-1230.mp3 (115 dtk).
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt, keywordAt } from "./story";

export const DEC02_1230_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const Dec02_1230Short: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  // Rian grammar: flash putih 4 frame di akhir adegan 1 (frame 235-238,
  // adegan 1 berakhir di frame 239). Semua adegan malam — tidak ada dip.
  const FLASH = [1, 0.75, 0.45, 0.2];
  const flashOp = f >= 235 && f < 239 ? FLASH[f - 235] : 0;
  // Lapis 2: kata kunci BESAR di tengah; fontSize menyesuaikan panjang
  // kata (lebar huruf tebal ~0,72 x fontSize — faktor 0,6 lama memotong
  // "LAGU SENDIRI"/"TIDAK ADA LAMPU"/"PTEROPTYX"/"SINYAL KAWIN"/
  // "JATUH CINTA" di tepi kanan, r1) supaya muat dalam 1000 px.
  // r4: pop scale-in 1,3x JUGA memotong kata di 6 frame pertama jendela
  // (f2113: "PTEROPTYX" terpotong kiri-kanan saat pop 1,2x) — pop
  // diturunkan ke 1,15x dan fontSize dihitung dengan faktor 0,86
  // (= 0,75 x 1,15) supaya kata muat bahkan di puncak pop.
  // Pop scale-in selama 6 frame pertama jendela (1,15 -> 1,00).
  let kwFontSize = 165;
  let kwScale = 1;
  if (kw) {
    kwFontSize = Math.min(165, Math.floor(1000 / (kw.text.length * 0.86)));
    const k = Math.round((t - kw.start) * FPS);
    kwScale = k < 6 ? 1.15 - 0.15 * (k / 6) : 1;
  }
  return (
    <AbsoluteFill style={{ background: "#0a1424" }}>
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
              fontSize: kwFontSize,
              lineHeight: 1.05,
              color: "#ffffff",
              textAlign: "center",
              maxWidth: 1040,
              whiteSpace: "nowrap",
              transform: `scale(${kwScale})`,
              WebkitTextStroke: "4px #000000",
              textShadow:
                "0 6px 0 #000, 6px 0 0 #000, -6px 0 0 #000, 0 -6px 0 #000, 6px 6px 0 #000, -6px -6px 0 #000, 6px -6px 0 #000, -6px 6px 0 #000",
            }}
          >
            {kw.text}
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
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
