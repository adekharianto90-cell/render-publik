// Dec02_1900Short — Batu Apung di Kali Jernih.
// Gaya 2 Des (panduan-gaya-ributapasih.md): karakter RianShort, lingkungan
// bertekstur, kamera ganti tiap beat, hard cut, pencahayaan ikut waktu
// (siang terik sungai -> sore hangat halaman), caption dua lapis.
// VO Bodi 111,33 dtk (file VO asli di-mux lokal saat assembly; di repo
// hanya placeholder bisu public/vo-dec02-1900.mp3). Mulut tetap tertutup
// — tanpa lip-sync.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt, keywordAt } from "./story";

export const DEC02_1900_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const Dec02_1900Short: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  // Rian grammar: flash putih 4 frame di akhir adegan 1 (frame 282-285),
  // dip 8 frame di batas beat 6 (sungai -> halaman, frame 1513) dengan
  // warna sore hangat halaman.
  const FLASH = [1, 0.75, 0.45, 0.2];
  const flashOp = f >= 282 && f < 286 ? FLASH[f - 282] : 0;
  let dipOp = 0;
  const DIP_AT = 1513;
  const DIP_COLOR = "#ffd9a0";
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
    // f60 ronde 1: "MENGAPUNG" 160px terpotong di tepi). Lebar aman 980 px.
    kwFont = Math.min(140, Math.floor(980 / (longest * 0.8)));
    const elapsed = (t - kw.start) * FPS;
    kwScale = elapsed < 6 ? 1.28 - 0.28 * (elapsed / 6) : 1;
  }
  return (
    <AbsoluteFill style={{ background: "#9fd4e8" }}>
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
