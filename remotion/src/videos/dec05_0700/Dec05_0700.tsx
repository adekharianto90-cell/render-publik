// Dec05_0700Short — Embun Pagi, Sabtu 5 Desember 2026, 07:00 WIB.
// FINAL — TOTAL 103 dtk = 3090 frame (lihat story.ts), VO Bodi asli
// (vo_0700.wav 100,79 dtk, span kata 0,00-100,44 dtk). 1080x1920, 30 fps.
// VO di repo hanya placeholder bisu public/vo-dec05-0700.mp3; VO asli
// di-mux belakangan. Caption + keyword timing di captions.ts FINAL
// dari word timings asli.
// Caption LAPIS 1 (narasi bawah, kotak hitam semi-transparan, putih
// tebal outline hitam, kata kunci kuning, maks 28 karakter) + LAPIS 2
// kata kunci kinetik BESAR di tengah layar (fontSize menyesuaikan
// panjang kata supaya tidak terpotong di tepi: min(160, 980 / (0,95 *
// panjang)), pop scale-in ~6 frame), hanya selama jendela keyword.
// Grammar Rian: dip 8 frame di tiap batas pergantian cahaya (333:
// embun -> cerah, 1003: cerah -> malam, 1422: malam -> cerah, 1845:
// cerah -> emas, 2514: emas -> terik, 2910: terik -> hangat); kick
// 7 frame di awal adegan 7 dan 9 (di butini.ts KICKS).
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { BuTiniWorld } from "./butini";
import { FPS, TOTAL, STORY, sceneAt, captionAt, keywordAt } from "./story";

export const DEC05_0700_FRAMES = TOTAL;

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const world = useMemo(() => new BuTiniWorld(), []);
  if (scene.background !== world.background) scene.background = world.background;
  world.update(sceneAt(f), f, camera as THREE.PerspectiveCamera);
  return <primitive object={world.root} dispose={null} />;
};

export const Dec05_0700Short: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cap = captionAt(t);
  const kw = keywordAt(t);
  // dip 8 frame di batas pergantian cahaya: 337 (embun->cerah),
  // 1007 (cerah->malam), 1426 (malam->cerah), 1849 (cerah->emas),
  // 2518 (emas->terik), 2914 (terik->hangat)
  const dipAt = (start: number, color: string) => {
    const k = f - start;
    if (k < 0 || k >= 8) return null;
    const op = k < 4 ? (k + 1) / 4 : 1 - (k - 3) / 4;
    return { color, op };
  };
  const dip1 = dipAt(333, "#ffd9a0");
  const dip2 = dipAt(1003, "#1a2440");
  const dip3 = dipAt(1422, "#ffd9a0");
  const dip4 = dipAt(1845, "#ffd9a0");
  const dip5 = dipAt(2514, "#fff2c0");
  const dip6 = dipAt(2910, "#ffd9a0");
  const dip = dip1 ?? dip2 ?? dip3 ?? dip4 ?? dip5 ?? dip6;
  // kata kunci kinetik: pop scale-in 6 frame pertama jendela.
  // Kata kunci dua kata dipecah jadi DUA BARIS (font tetap besar) —
  // satu baris pada 105px terbukti terpotong di kedua tepi (lebar huruf
  // DejaVu 900 ~0,86 em/karakter, bukan 0,62).
  let kwScale = 1;
  let kwFont = 160;
  let kwLines: string[] = [];
  if (kw) {
    const into = (t - kw.start) * FPS;
    kwScale = into < 6 ? 1.22 - (0.22 * into) / 6 : 1;
    const words = kw.text.split(" ");
    if (words.length > 1) {
      const half = Math.ceil(words.length / 2);
      kwLines = [words.slice(0, half).join(" "), words.slice(half).join(" ")];
    } else {
      kwLines = [kw.text];
    }
    const longest = Math.max(...kwLines.map((l) => l.length));
    kwFont = Math.min(160, Math.floor(980 / (0.95 * longest)));
  }
  return (
    <AbsoluteFill style={{ background: "#bfd8d8" }}>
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
                "0 5px 0 #000, 5px 0 0 #000, -5px 0 0 #000, 0 -5px 0 #000, 5px 5px 0 #000, -5px -5px 0 #000, 5px -5px 0 #000, -5px 5px 0 #000, 0 10px 24px rgba(0,0,0,0.45)",
            }}
          >
            {kwLines.map((line, i) => (
              <div key={i}>{line}</div>
            ))}
          </div>
        </AbsoluteFill>
      )}
      {dip && (
        <AbsoluteFill style={{ background: dip.color, opacity: dip.op }} />
      )}
      <Audio src={staticFile(STORY.voFile)} />
    </AbsoluteFill>
  );
};
