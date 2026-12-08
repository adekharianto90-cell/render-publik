// DarnoShort — "Pak Darno dan Ember Hijau", kampung-story-short.
// Stills-based motion graphic: 4 approved stickman stills full-screen,
// Ken Burns push-in per shot, hard cut per VO beat, caption narasi
// bawah maks 28 karakter, kata kunci kuning (tanpa kata kunci kinetik
// besar — lihat catatan di bawah). 1080x1920, 30 fps, TOTAL 3130 frame.
// VO di repo hanya placeholder bisu public/vo-darno.mp3; VO Bodi asli
// di-mux lokal setelah unduh render.
import React from "react";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FPS, TOTAL, STORY, shotAt, captionAt } from "./story";

export const DARNO_FRAMES = TOTAL;

export const DarnoShort: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const shot = shotAt(t);
  const cap = captionAt(t);
  // NOTE: tidak ada lapis kata kunci kinetik BESAR di tengah layar.
  // Frame-check 3 Des: kata kunci tengah menutupi kepala stikman
  // (f1300 "ITU PANEN", f2500 "Rp3 JT" menutupi wajah Pak Darno),
  // karena still full-screen menaruh kepala di tengah frame.
  // Kata kunci tetap ada di caption lapis 1 (kuning), dan papan
  // payoff besar sudah ada di dalam still 3.
  return (
    <AbsoluteFill style={{ background: "#8a9a5b" }}>
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <Img
          src={staticFile(shot.still)}
          style={{
            width: 1080,
            height: 1920,
            transform: `translate(${shot.tx}px, ${shot.ty}px) scale(${shot.scale})`,
            transformOrigin: "center",
          }}
        />
      </AbsoluteFill>
      {shot.night && (
        <AbsoluteFill style={{ background: "rgba(15, 25, 70, 0.5)" }} />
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
