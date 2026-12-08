// Dec02_2200Short — Wijaya Kusuma, ratu malam. Slot 22:00 Rabu 2 Des 2026.
// Gaya 2 Des (hibrida RianShort + @RibutApaSih): karakter flat RianShort,
// lingkungan bertekstur, pencahayaan ikut waktu, kamera ganti tiap beat,
// caption DUA LAPIS (narasi bawah + kata kunci kinetik BESAR di tengah).
// VO Bodi 111,67 dtk (vo_2des_2200_bodi.wav) — di repo hanya placeholder
// bisu public/vo-dec02-2200.mp3; VO asli di-mux belakangan.
// Rian grammar: flash putih 4 frame di akhir adegan 1 (frame 359-362),
// dip 8 frame di batas beat 2 (frame 363, malam->siang) dan di pergantian
// siang->malam dalam beat 2 (frame 453, "Pukul sepuluh malam"),
// kick 7 frame di awal beat 7 (twist "ratu malam", 60,98 dtk).
// Mulut tetap tertutup — tanpa lip-sync.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt } from "./story";
import { CAPTIONS, keywordAt } from "./captions";

export const DEC02_2200_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const Dec02_2200Short: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  // Rian grammar: flash putih 4 frame di akhir adegan 1 (S1 berakhir
  // frame 363, jadi flash 359-362); dip 8 frame di batas beat 2 (363,
  // malam->siang) dan di pergantian siang->malam dalam beat 2 (453,
  // saat "Pukul sepuluh malam" — kelopak mulai membuka).
  const FLASH = [1, 0.75, 0.45, 0.2];
  const flashOp = f >= 359 && f < 363 ? FLASH[f - 359] : 0;
  const DIPS = [363, 453];
  let dipOp = 0;
  for (const b of DIPS) {
    const k = f - (b - 4);
    if (k >= 0 && k < 4) dipOp = Math.max(dipOp, (k + 1) / 4);
    else if (k >= 4 && k < 8) dipOp = Math.max(dipOp, 1 - (k - 3) / 4);
  }
  // Lapis 2: kata kunci kinetik — SATU kata BESAR di tengah layar, pop
  // scale-in ~6 frame. Ukuran huruf disesuaikan panjang teks supaya
  // tidak terpotong di tepi frame (lebar aman ~1000 px). Faktor 0,78:
  // lebar rata-rata huruf kapital DejaVu Sans 900 ≈ 0,68-0,72 em, jadi
  // font = 980/(len*0,78) memberi lebar render ≈ 850-900 px. Faktor
  // lama 0,58 TERLALU BESAR — r1: TIDAK MEKAR / PUKUL 22.00 /
  // HANYA SEMALAM / MENUNGGU MALAM / RATU MALAM / PALING DITUNGGU
  // semuanya terpotong di tepi kanan.
  let kwFont = 160;
  let kwScale = 1;
  if (kw) {
    kwFont = Math.min(160, Math.floor(980 / (kw.text.length * 0.78)));
    const k = (t - kw.start) * FPS;
    if (k < 6) {
      const e = 1 - (1 - k / 6) * (1 - k / 6);
      kwScale = 1.28 - 0.28 * e;
    }
  }
  void CAPTIONS;
  return (
    <AbsoluteFill style={{ background: "#16233d" }}>
      <ThreeCanvas
        width={1080}
        height={1920}
        dpr={1}
        gl={{ antialias: true, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
        camera={{ fov: 46, near: 0.2, far: 120 }}
      >
        <Inner />
      </ThreeCanvas>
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
      {kw && (
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
          <div
            style={{
              fontFamily: "'DejaVu Sans', Arial, sans-serif",
              fontWeight: 900,
              fontSize: kwFont,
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
      {flashOp > 0 && (
        <AbsoluteFill style={{ background: "#ffffff", opacity: flashOp }} />
      )}
      {dipOp > 0 && (
        <AbsoluteFill style={{ background: "#16233d", opacity: dipOp }} />
      )}
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
