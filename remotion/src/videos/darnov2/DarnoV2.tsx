// DarnoShortV2 — "Pak Darno dan Ember Hijau", kampung-story-short.
// v2: karakter BERGERAK. Latar = clean plates (darno-bg1/2/3.jpg —
// orang dihapus dari still yang disetujui, halaman/pohon/pagar/ember/
// papan payoff tetap), karakter stikman digambar di kode (Stickman.tsx)
// dan dianimasikan pose-to-pose per beat: gerakan tegas dan cepat,
// tahan di pose akhir, tanpa sway sinus lambat, mulut tertutup tanpa
// lip-sync. Kamera: Ken Burns push-in per shot ~3 dtk (sama seperti v1),
// diterapkan ke seluruh frame (latar + karakter) sekaligus.
// TOTAL 104.33 dtk = 3130 frame, 1080x1920, 30 fps. VO di repo hanya
// placeholder bisu public/vo-darno.mp3; VO Bodi asli di-mux lokal.
import React from "react";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { FPS, TOTAL, STORY, shotAt, beatAt, captionAt, poseAt, walkLegs, Keyframe } from "./story";
import { Stickman, Pose, IDLE_POSE, CharLook } from "./Stickman";

export const DARNO_V2_FRAMES = TOTAL;

const DARNO_LOOK: CharLook = { shirt: "#8B5A2B", sarong: "#2B2B3A" };
const LASTRI_LOOK: CharLook = { shirt: "#7B4BA8", sarong: "#5A3A7A", hijab: "#7B4BA8", angry: true };
const RT_LOOK: CharLook = { shirt: "#F5F5F0", sarong: "#2B2B3A", peci: true };
const SELLER_LOOK: CharLook = { shirt: "#E8C84A", sarong: "#3A7A3A", scarf: "#3A6AB0", laugh: true, basket: true };
const DARNO_MONEY: CharLook = { ...DARNO_LOOK, money: true };

const mergeWalk = (pose: Pose, bt: number, walkStart: number, walkEnd: number): Pose => {
  if (bt < walkStart || bt >= walkEnd) return pose;
  const w = walkLegs(bt, walkStart);
  return { ...pose, legL: w.legL, legR: w.legR, armL: w.armL, armR: w.armR, headDy: pose.headDy + w.bob };
};

export const DarnoShortV2: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const shot = shotAt(t);
  const beat = beatAt(t);
  const bt = t - beat.start; // seconds inside the beat
  const cap = captionAt(t);

  let characters: React.ReactNode = null;
  let extra: React.ReactNode = null;

  if (beat.id === 1) {
    const base: Pose = { ...IDLE_POSE, x: 180, y: 1050 };
    const kfs: Keyframe[] = [
      { at: 0, dur: 2.5, pose: { x: 560 } }, // walk in from the left
      { at: 3.0, dur: 0.6, pose: { armR: 160, headRot: -8 } }, // point up at the branch
      { at: 5.0, dur: 0.7, pose: { crouch: 90, headDy: 70, armR: 35, armL: 20, headRot: 0 } }, // bend to the bucket
      { at: 7.5, dur: 0.5, pose: { armR: 55 } }, // tap the bucket
      { at: 9.0, dur: 0.8, pose: { crouch: 0, headDy: 0, armR: 0, armL: 0 } }, // stand up
      { at: 11.0, dur: 0.4, pose: { headRot: 12 } },
      { at: 11.8, dur: 0.4, pose: { headRot: -6 } },
      { at: 12.6, dur: 0.4, pose: { headRot: 0 } },
      { at: 13.5, dur: 0.6, pose: { headRot: -10, headDy: -20 } }, // look up at the branch, hold
    ];
    let pose = poseAt(kfs, base, bt);
    pose = mergeWalk(pose, bt, 0, 2.5);
    characters = <Stickman pose={pose} s={1.0} look={DARNO_LOOK} />;
  } else if (beat.id === 2) {
    // Pak Darno — point at the bucket, then deadpan, nods.
    const darnoBase: Pose = { ...IDLE_POSE, x: 540, y: 1000 };
    const darnoKfs: Keyframe[] = [
      { at: 2.0, dur: 0.6, pose: { armR: 80 } },
      { at: 4.5, dur: 0.6, pose: { armR: 0 } },
      { at: 8.0, dur: 0.4, pose: { headRot: 10 } },
      { at: 8.8, dur: 0.4, pose: { headRot: -8 } },
      { at: 9.6, dur: 0.4, pose: { headRot: 0 } },
      { at: 14.0, dur: 0.5, pose: { headRot: -8 } },
      { at: 15.0, dur: 0.5, pose: { headRot: 0 } },
      { at: 20.0, dur: 0.5, pose: { headRot: 8 } },
      { at: 21.0, dur: 0.5, pose: { headRot: 0 } },
    ];
    const darno = poseAt(darnoKfs, darnoBase, bt);
    // Bu Lastri — arms cross angrily, shake head, hold.
    const lastriBase: Pose = { ...IDLE_POSE, x: 170, y: 800 };
    const lastriKfs: Keyframe[] = [
      { at: 0.5, dur: 0.7, pose: { armL: 50, armR: -50 } },
      { at: 2.0, dur: 0.4, pose: { headRot: -12 } },
      { at: 2.8, dur: 0.4, pose: { headRot: 12 } },
      { at: 3.6, dur: 0.4, pose: { headRot: -12 } },
      { at: 4.4, dur: 0.4, pose: { headRot: 0 } },
    ];
    const lastri = poseAt(lastriKfs, lastriBase, bt);
    // Pak RT — nods three times, then holds.
    const rtBase: Pose = { ...IDLE_POSE, x: 555, y: 520 };
    const rtKfs: Keyframe[] = [
      { at: 2.0, dur: 0.35, pose: { headDy: 12 } },
      { at: 2.7, dur: 0.35, pose: { headDy: 0 } },
      { at: 3.4, dur: 0.35, pose: { headDy: 12 } },
      { at: 4.1, dur: 0.35, pose: { headDy: 0 } },
      { at: 4.8, dur: 0.35, pose: { headDy: 12 } },
      { at: 5.5, dur: 0.35, pose: { headDy: 0 } },
    ];
    const rt = poseAt(rtKfs, rtBase, bt);
    // Vegetable seller — walks in laughing, waves, walks out.
    const sellerBase: Pose = { ...IDLE_POSE, x: 1080, y: 760 };
    const sellerKfs: Keyframe[] = [
      { at: 0, dur: 3.0, pose: { x: 920 } },
      { at: 3.5, dur: 0.6, pose: { armR: 150, headRot: -15 } },
      { at: 5.0, dur: 0.6, pose: { armR: 0, headRot: 0 } },
      { at: 6.0, dur: 3.5, pose: { x: 1350 } },
    ];
    let seller = poseAt(sellerKfs, sellerBase, bt);
    seller = mergeWalk(seller, bt, 0, 3.0);
    seller = mergeWalk(seller, bt, 6.0, 9.5);
    characters = (
      <>
        <Stickman pose={lastri} s={0.85} look={LASTRI_LOOK} />
        <Stickman pose={rt} s={0.7} look={RT_LOOK} />
        <Stickman pose={seller} s={0.95} look={SELLER_LOOK} />
        <Stickman pose={darno} s={1.05} look={DARNO_LOOK} />
      </>
    );
  } else if (beat.id === 3) {
    // Night: Bu Lastri installs the net, peeks, gives up and walks off;
    // Pak Darno refuses with a head shake, then stands deadpan.
    const darnoBase: Pose = { ...IDLE_POSE, x: 540, y: 1000 };
    const darnoKfs: Keyframe[] = [
      { at: 7.0, dur: 0.6, pose: { armL: -70, armR: 70 } },
      { at: 7.0, dur: 0.4, pose: { headRot: -15 } },
      { at: 7.8, dur: 0.4, pose: { headRot: 15 } },
      { at: 8.6, dur: 0.4, pose: { headRot: 0 } },
      { at: 10.0, dur: 0.6, pose: { armL: 0, armR: 0 } },
      { at: 15.0, dur: 0.5, pose: { headRot: 10 } },
      { at: 15.8, dur: 0.5, pose: { headRot: 0 } },
    ];
    const darno = poseAt(darnoKfs, darnoBase, bt);
    const lastriBase: Pose = { ...IDLE_POSE, x: 170, y: 800 };
    const lastriKfs: Keyframe[] = [
      { at: 0.5, dur: 0.7, pose: { armL: 160, armR: 160 } }, // arms up, install the net
      { at: 3.5, dur: 0.7, pose: { crouch: 70, headDy: 50, armL: 0, armR: 0 } }, // peek
      { at: 10.5, dur: 0.7, pose: { crouch: 0, headDy: 0, armL: 50, armR: -50 } }, // fold the net
      { at: 14.0, dur: 0.7, pose: { headDy: 25, headRot: 15, armL: 0, armR: 0 } }, // give up, head down
      { at: 16.0, dur: 3.5, pose: { x: -140 } }, // walk off to the left
    ];
    let lastri = poseAt(lastriKfs, lastriBase, bt);
    lastri = mergeWalk(lastri, bt, 16.0, 19.5);
    // Net: fades in while she installs it, fades out when she folds it.
    const netOpacity = bt < 1 ? 0 : bt < 10.5 ? 0.85 : bt < 12 ? 0.85 * (1 - (bt - 10.5) / 1.5) : 0;
    const netLines: React.ReactNode[] = [];
    for (let i = 0; i <= 10; i++) {
      netLines.push(<line key={`v${i}`} x1={300 + i * 45} y1={620} x2={300 + i * 45} y2={920} stroke="#dddddd" strokeWidth={4} />);
      netLines.push(<line key={`h${i}`} x1={300} y1={620 + i * 30} x2={750} y2={620 + i * 30} stroke="#dddddd" strokeWidth={4} />);
    }
    extra = (
      <svg style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920 }} viewBox="0 0 1080 1920">
        <g opacity={netOpacity}>
          <rect x={300} y={620} width={450} height={300} fill="rgba(255,255,255,0.12)" stroke="#dddddd" strokeWidth={6} />
          {netLines}
        </g>
      </svg>
    );
    characters = (
      <>
        <Stickman pose={lastri} s={0.85} look={LASTRI_LOOK} />
        <Stickman pose={darno} s={1.05} look={DARNO_LOOK} />
      </>
    );
  } else if (beat.id === 4) {
    // Payoff: Pak Darno sits at the stall counting money — right arm
    // lifts and drops the bills in a steady ~1.2 s counting cycle,
    // head down at the money, then up, then stacks the money.
    const base: Pose = { ...IDLE_POSE, x: 380, y: 950, sit: true, headDy: 25, armL: 30 };
    let armR = 20;
    if (bt < 20) {
      const cyc = (bt % 1.2) / 1.2;
      armR = cyc < 0.5 ? 15 + 80 * cyc : 55 - 80 * (cyc - 0.5);
    }
    const kfs: Keyframe[] = [
      { at: 20.0, dur: 0.6, pose: { headDy: 0, armL: 0 } },
      { at: 22.0, dur: 0.4, pose: { headRot: 8 } },
      { at: 22.8, dur: 0.4, pose: { headRot: 0 } },
      { at: 24.0, dur: 0.6, pose: { armL: 60, armR: 60 } },
      { at: 27.0, dur: 0.6, pose: { armL: 0, armR: 0 } },
    ];
    const pose = poseAt(kfs, base, bt);
    pose.armR = bt < 20 ? armR : pose.armR;
    characters = <Stickman pose={pose} s={1.0} look={DARNO_MONEY} />;
  } else if (beat.id === 5) {
    // Closing: no people. One mango drops from the branch into the
    // empty green bucket — gravity ease-in, small bounce, hold.
    const fallStart = 1.0;
    const fallDur = 1.2;
    let mangoY = 700;
    if (bt >= fallStart) {
      const p = Math.min(1, (bt - fallStart) / fallDur);
      mangoY = 700 + 800 * p * p;
      if (p >= 1) {
        const b = bt - fallStart - fallDur;
        mangoY = b < 0.4 ? 1500 - 26 * Math.sin((b / 0.4) * Math.PI) : 1500;
      }
    }
    extra = (
      <svg style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920 }} viewBox="0 0 1080 1920">
        <line x1={400} y1={mangoY - 78} x2={400} y2={mangoY - 58} stroke="#3a5a1a" strokeWidth={7} strokeLinecap="round" />
        <ellipse cx={400} cy={mangoY} rx={56} ry={72} fill="#C9B83A" stroke="#111111" strokeWidth={7} />
        <ellipse cx={378} cy={mangoY - 22} rx={18} ry={30} fill="#E8D84A" />
      </svg>
    );
  }

  return (
    <AbsoluteFill style={{ background: "#8a9a5b" }}>
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <div
          style={{
            width: 1080,
            height: 1920,
            transform: `translate(${shot.tx}px, ${shot.ty}px) scale(${shot.scale})`,
            transformOrigin: "center",
            position: "relative",
          }}
        >
          <Img src={staticFile(shot.still)} style={{ width: 1080, height: 1920, position: "absolute", left: 0, top: 0 }} />
          {characters}
          {extra}
        </div>
      </AbsoluteFill>
      {shot.night && <AbsoluteFill style={{ background: "rgba(15, 25, 70, 0.5)" }} />}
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
