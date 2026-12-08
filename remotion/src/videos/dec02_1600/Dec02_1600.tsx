// Dec02_1600Short — "Kenapa Pohon Pisang Menangis Setiap Pagi, Padahal
// Tidak Ada yang Melukainya? #viral" — Rabu 2 Desember 2026, 16:00 WIB.
// Gaya hibrida 2 Des: karakter flat RianShort + lingkungan bertekstur.
// VO Bodi 119,19 dtk (file VO asli di-mux lokal saat assembly; di repo
// hanya placeholder bisu public/vo-dec02-1600.mp3, 120 dtk). Mulut tetap
// tertutup — tanpa lip-sync.
// Grammar Rian: flash putih 4 frame di akhir adegan 1 (frame 360-363);
// dip 8 frame di batas beat 6 (frame 1997, pagi->malam) dan batas beat 7
// (frame 2354, malam->pagi); kick 7 frame di awal beat 7 (kata HIDATODA,
// 78.48 dtk — di butini.ts).
// Caption DUA LAPIS (panduan-gaya-ributapasih.md): lapis 1 narasi bawah
// (captions.ts), lapis 2 kata kunci kinetik BESAR di tengah layar selama
// jendela keyword (pop scale-in ~6 frame). Kata kunci diletakkan di
// sepertiga ATAS layar (bukan tengah persis) — r2 f660: "MUNCUL LAGI" di
// tengah menutupi wajah Sinta.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt, keywordAt } from "./story";

export const DEC02_1600_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const Dec02_1600Short: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  // flash putih 4 frame di akhir adegan 1 (adegan 1 berakhir frame 364)
  const FLASH = [1, 0.75, 0.45, 0.2];
  const flashOp = f >= 360 && f < 364 ? FLASH[f - 360] : 0;
  // dip 8 frame di batas beat 6 (1997: pagi -> malam, gelap) dan beat 7
  // (2354: malam -> pagi, terang)
  const DIPS: { at: number; color: string }[] = [
    { at: 1997, color: "#0e1a2e" },
    { at: 2354, color: "#e8f2d8" },
  ];
  let dipOp = 0;
  let dipColor = "#e8f2d8";
  for (const d of DIPS) {
    const k = f - (d.at - 4);
    if (k >= 0 && k < 4) { dipOp = Math.max(dipOp, (k + 1) / 4); dipColor = d.color; }
    else if (k >= 4 && k < 8) { dipOp = Math.max(dipOp, 1 - (k - 3) / 4); dipColor = d.color; }
  }
  // kata kunci kinetik: pop scale-in ~6 frame, lalu tahan. Ukuran huruf
  // disesuaikan panjang kata supaya tidak terpotong di tepi frame
  // (lebar frame 1080, maxWidth 1000).
  let kwScale = 1;
  let kwSize = 160;
  if (kw) {
    const p = Math.min(1, (t - kw.start) * FPS / 6);
    const s = p * p * (3 - 2 * p);
    kwScale = 0.7 + 0.3 * s;
    const len = kw.text.length;
    kwSize = len <= 5 ? 170 : len <= 8 ? 160 : len <= 10 ? 140 : 120;
  }
  return (
    <AbsoluteFill style={{ background: "#e8f2d8" }}>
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
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 900 }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              fontSize: kwSize,
              lineHeight: 1.05,
              color: "#ffffff",
              textAlign: "center",
              maxWidth: 1000,
              whiteSpace: "nowrap",
              transform: `scale(${kwScale})`,
              WebkitTextStroke: "3px #000000",
              textShadow:
                "0 5px 0 #000, 5px 0 0 #000, -5px 0 0 #000, 0 -5px 0 #000, 5px 5px 0 #000, -5px -5px 0 #000, 5px -5px 0 #000, -5px 5px 0 #000",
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
      {dipOp > 0 && (
        <AbsoluteFill style={{ background: dipColor, opacity: dipOp }} />
      )}
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
