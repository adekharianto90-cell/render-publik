// Dec05_1230Short — Kenapa Semut Berbaris Rapi Tanpa Bertabrakan, Padahal Tidak Ada yang Mengatur? #viral
// 12:30 5 Des 2026. Gaya 2 Des: karakter RianShort flat; halaman rumah
// Mbah Sari siang terik bertekstur; kamera ganti tiap 2-4 detik
// (2 shot/adegan, hard cut); kick 7 frame di kata FEROMON (57,32 dtk,
// KICKS di butini.ts) + di puncak peta bercahaya (88,94 dtk).
// Mulut tetap tertutup — tanpa lip-sync.
// Caption LAPIS 1 (narasi bawah di kotak hitam semi-transparan, captions.ts,
// maks 28 karakter) + LAPIS 2 kata kunci kinetik BESAR di ATAS layar
// selama jendela keyword (fontSize menyesuaikan panjang kata supaya tidak
// terpotong di tepi, pop scale-in ~6 frame).
// VO asli di-mux belakangan; di repo hanya placeholder bisu
// public/vo-dec05-1230.mp3 (97 dtk).
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt, keywordAt } from "./story";

export const DEC05_1230_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const Dec05_1230Short: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  // Lapis 2: kata kunci BESAR di ATAS layar (pelajaran dec04 r1: di tengah
  // layar ia menutupi wajah — di atas, daerahnya langit/atap di shot lebar
  // dan dinding atas di close-up, jauh dari kepala karakter yang puncaknya
  // ~28% tinggi layar). Pop scale-in selama 6 frame pertama jendela
  // (1,15 -> 1,00).
  let kwFontSize = 165;
  let kwScale = 1;
  if (kw) {
    kwFontSize = Math.min(165, Math.floor(1000 / (kw.text.length * 0.86)));
    const k = Math.round((t - kw.start) * FPS);
    kwScale = k < 6 ? 1.15 - 0.15 * (k / 6) : 1;
  }
  return (
    <AbsoluteFill style={{ background: "#a8dcf8" }}>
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
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 130 }}>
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
              background: "rgba(0,0,0,0.55)",
              padding: "10px 22px",
              borderRadius: 10,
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
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
