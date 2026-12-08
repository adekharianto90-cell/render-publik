// Stickman.tsx — code-drawn stickman characters for DarnoShortV2.
// Large round white head, dot eyes, thick black stick limbs, flat-colour
// shirt / sarong / hijab / peci identifiers — the same look as the approved
// stickman stills, but drawn in code so the limbs can move.
// Anchor: head centre (hx, hy) in 1080x1920 space, scale s.
// Angles are degrees from "arm/leg hanging straight down": 0 = down,
// 90 = forward horizontal, 180 = straight up. Positive = toward +x
// (viewer's right). Pose-to-pose: the caller interpolates these values
// with an ease-out over ~0.7 s and HOLDS the final pose — no slow
// sinusoidal sway/drift. Mouths stay closed (or a flat line) — no lip-sync.
import React from "react";

export type Pose = {
  x: number; // head-centre x
  y: number; // head-centre y
  armL: number;
  armR: number;
  legL: number;
  legR: number;
  headRot: number; // degrees, + = tilt to viewer's right
  headDy: number; // px, + = head/bust lower (nod / look down)
  crouch: number; // px the whole upper body lowers (legs bend)
  sit: boolean;
};

export const IDLE_POSE: Pose = {
  x: 0, y: 0, armL: 0, armR: 0, legL: 0, legR: 0, headRot: 0, headDy: 0, crouch: 0, sit: false,
};

export type CharLook = {
  shirt: string;
  sarong: string;
  hijab?: string; // purple for Bu Lastri
  peci?: boolean; // black cap for Pak RT
  scarf?: string; // blue headscarf for the vegetable seller
  angry?: boolean;
  laugh?: boolean;
  money?: boolean; // bills in the right hand
  basket?: boolean; // basket in the left hand
};

const rad = (deg: number) => (deg * Math.PI) / 180;

export const Stickman: React.FC<{ pose: Pose; s: number; look: CharLook }> = ({ pose, s, look }) => {
  const R = 115 * s; // head radius
  const shoulderY = 150 * s;
  const hipY = 360 * s;
  const legLen = 250 * s;
  const armLen = 200 * s;
  // Upper body origin: head centre + headDy + crouch.
  const ox = pose.x;
  const oy = pose.y + pose.headDy + pose.crouch;
  const hipX = ox;
  const hipYabs = oy + hipY - pose.crouch * 0.4; // hips drop less than the head when crouching
  const shoulderLX = ox - 88 * s;
  const shoulderRX = ox + 88 * s;
  const shoulderYabs = oy + shoulderY;

  const limb = (x0: number, y0: number, angleDeg: number, len: number) => {
    const a = rad(angleDeg);
    return { x1: x0 + Math.sin(a) * len, y1: y0 + Math.cos(a) * len };
  };
  const armLEnd = limb(shoulderLX, shoulderYabs, pose.armL, armLen);
  const armREnd = limb(shoulderRX, shoulderYabs, pose.armR, armLen);
  // Legs: two-segment (thigh + shin) so crouch/sit bend the knee.
  const leg = (angleDeg: number, kneeBend: number) => {
    const a = rad(angleDeg);
    const knee = { x: hipX + Math.sin(a) * legLen * 0.55, y: hipYabs + Math.cos(a) * legLen * 0.55 };
    const a2 = rad(angleDeg + kneeBend);
    const foot = { x: knee.x + Math.sin(a2) * legLen * 0.45, y: knee.y + Math.cos(a2) * legLen * 0.45 };
    return { knee, foot };
  };
  const kneeBend = pose.sit ? 85 : pose.crouch > 10 ? 70 : 8;
  const legL = leg(pose.legL, kneeBend);
  const legR = leg(pose.legR, kneeBend);
  // Sitting: thighs go forward, shins down.
  const sitLeg = (side: number) => {
    const knee = { x: hipX + side * 120 * s, y: hipYabs + 30 * s };
    const foot = { x: knee.x + side * 20 * s, y: knee.y + 150 * s };
    return { knee, foot };
  };

  const stroke = "#111111";
  const lw = 15 * s;
  return (
    <svg
      style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, overflow: "visible" }}
      viewBox="0 0 1080 1920"
    >
      {/* legs */}
      {pose.sit ? (
        <>
          <polyline points={`${hipX},${hipYabs} ${sitLeg(-1).knee.x},${sitLeg(-1).knee.y} ${sitLeg(-1).foot.x},${sitLeg(-1).foot.y}`} fill="none" stroke={stroke} strokeWidth={lw} strokeLinecap="round" strokeLinejoin="round" />
          <polyline points={`${hipX},${hipYabs} ${sitLeg(1).knee.x},${sitLeg(1).knee.y} ${sitLeg(1).foot.x},${sitLeg(1).foot.y}`} fill="none" stroke={stroke} strokeWidth={lw} strokeLinecap="round" strokeLinejoin="round" />
        </>
      ) : (
        <>
          <polyline points={`${hipX},${hipYabs} ${legL.knee.x},${legL.knee.y} ${legL.foot.x},${legL.foot.y}`} fill="none" stroke={stroke} strokeWidth={lw} strokeLinecap="round" strokeLinejoin="round" />
          <polyline points={`${hipX},${hipYabs} ${legR.knee.x},${legR.knee.y} ${legR.foot.x},${legR.foot.y}`} fill="none" stroke={stroke} strokeWidth={lw} strokeLinecap="round" strokeLinejoin="round" />
        </>
      )}
      {/* sarong */}
      <polygon
        points={`${hipX - 82 * s},${hipYabs - 10 * s} ${hipX + 82 * s},${hipYabs - 10 * s} ${hipX + 62 * s},${hipYabs + (pose.sit ? 60 * s : 120 * s)} ${hipX - 62 * s},${hipYabs + (pose.sit ? 60 * s : 120 * s)}`}
        fill={look.sarong}
        stroke={stroke}
        strokeWidth={6 * s}
        strokeLinejoin="round"
      />
      {/* shirt (torso) */}
      <polygon
        points={`${ox - 95 * s},${shoulderYabs} ${ox + 95 * s},${shoulderYabs} ${ox + 82 * s},${hipYabs} ${ox - 82 * s},${hipYabs}`}
        fill={look.shirt}
        stroke={stroke}
        strokeWidth={6 * s}
        strokeLinejoin="round"
      />
      {/* batik diamonds on the shirt */}
      <polygon points={`${ox},${shoulderYabs + 55 * s} ${ox + 16 * s},${shoulderYabs + 80 * s} ${ox},${shoulderYabs + 105 * s} ${ox - 16 * s},${shoulderYabs + 80 * s}`} fill="#5a3a1a" opacity={0.55} />
      <polygon points={`${ox - 45 * s},${shoulderYabs + 120 * s} ${ox - 29 * s},${shoulderYabs + 140 * s} ${ox - 45 * s},${shoulderYabs + 160 * s} ${ox - 61 * s},${shoulderYabs + 140 * s}`} fill="#5a3a1a" opacity={0.55} />
      <polygon points={`${ox + 45 * s},${shoulderYabs + 120 * s} ${ox + 61 * s},${shoulderYabs + 140 * s} ${ox + 45 * s},${shoulderYabs + 160 * s} ${ox + 29 * s},${shoulderYabs + 140 * s}`} fill="#5a3a1a" opacity={0.55} />
      {/* arms */}
      <line x1={shoulderLX} y1={shoulderYabs} x2={armLEnd.x1} y2={armLEnd.y1} stroke={stroke} strokeWidth={lw} strokeLinecap="round" />
      <line x1={shoulderRX} y1={shoulderYabs} x2={armREnd.x1} y2={armREnd.y1} stroke={stroke} strokeWidth={lw} strokeLinecap="round" />
      {/* hands */}
      <circle cx={armLEnd.x1} cy={armLEnd.y1} r={19 * s} fill="#ffffff" stroke={stroke} strokeWidth={5 * s} />
      <circle cx={armREnd.x1} cy={armREnd.y1} r={19 * s} fill="#ffffff" stroke={stroke} strokeWidth={5 * s} />
      {/* bills in the right hand */}
      {look.money && (
        <g transform={`translate(${armREnd.x1} ${armREnd.y1}) rotate(-20)`}>
          <rect x={-8 * s} y={-52 * s} width={64 * s} height={34 * s} rx={4 * s} fill="#cfe8b8" stroke="#2f5d23" strokeWidth={3 * s} />
          <rect x={-2 * s} y={-46 * s} width={64 * s} height={34 * s} rx={4 * s} fill="#dcefc9" stroke="#2f5d23" strokeWidth={3 * s} />
          <rect x={4 * s} y={-40 * s} width={64 * s} height={34 * s} rx={4 * s} fill="#eaf7dc" stroke="#2f5d23" strokeWidth={3 * s} />
        </g>
      )}
      {/* basket in the left hand */}
      {look.basket && (
        <g transform={`translate(${armLEnd.x1} ${armLEnd.y1})`}>
          <ellipse cx={30 * s} cy={30 * s} rx={62 * s} ry={42 * s} fill="#c89b5a" stroke="#6b4a1f" strokeWidth={5 * s} />
          <ellipse cx={6 * s} cy={-2 * s} rx={16 * s} ry={26 * s} fill="#6a3fa0" stroke="#3a2060" strokeWidth={3 * s} />
          <ellipse cx={38 * s} cy={-10 * s} rx={14 * s} ry={24 * s} fill="#e07840" stroke="#8a3a10" strokeWidth={3 * s} />
          <ellipse cx={62 * s} cy={-2 * s} rx={16 * s} ry={24 * s} fill="#5da24a" stroke="#2f5d23" strokeWidth={3 * s} />
        </g>
      )}
      {/* hijab (behind the head) */}
      {look.hijab && (
        <circle cx={ox} cy={oy + 18 * s} r={R + 26 * s} fill={look.hijab} stroke={stroke} strokeWidth={6 * s} />
      )}
      {/* head */}
      <g transform={`rotate(${pose.headRot} ${ox} ${oy})`}>
        <circle cx={ox} cy={oy} r={R} fill="#ffffff" stroke={stroke} strokeWidth={8 * s} />
        {look.scarf && (
          <path d={`M ${ox - R} ${oy - 20 * s} Q ${ox} ${oy - R - 30 * s} ${ox + R} ${oy - 20 * s} L ${ox + R} ${oy - 55 * s} Q ${ox} ${oy - R - 45 * s} ${ox - R} ${oy - 55 * s} Z`} fill={look.scarf} stroke={stroke} strokeWidth={5 * s} />
        )}
        {look.peci && (
          <path d={`M ${ox - R * 0.82} ${oy - R * 0.42} A ${R * 0.82} ${R * 0.82} 0 0 1 ${ox + R * 0.82} ${oy - R * 0.42} L ${ox + R * 0.82} ${oy - R * 0.28} L ${ox - R * 0.82} ${oy - R * 0.28} Z`} fill="#111111" />
        )}
        {/* dot eyes */}
        <circle cx={ox - 42 * s} cy={oy - 8 * s} r={11 * s} fill="#111111" />
        <circle cx={ox + 42 * s} cy={oy - 8 * s} r={11 * s} fill="#111111" />
        {look.angry && (
          <>
            <line x1={ox - 62 * s} y1={oy - 52 * s} x2={ox - 22 * s} y2={oy - 34 * s} stroke="#111111" strokeWidth={7 * s} strokeLinecap="round" />
            <line x1={ox + 62 * s} y1={oy - 52 * s} x2={ox + 22 * s} y2={oy - 34 * s} stroke="#111111" strokeWidth={7 * s} strokeLinecap="round" />
          </>
        )}
        {/* mouth: flat deadpan line, or open laugh */}
        {look.laugh ? (
          <path d={`M ${ox - 34 * s} ${oy + 42 * s} Q ${ox} ${oy + 92 * s} ${ox + 34 * s} ${oy + 42 * s} Z`} fill="#7a2e2e" stroke="#111111" strokeWidth={5 * s} />
        ) : (
          <line x1={ox - 30 * s} y1={oy + 48 * s} x2={ox + 30 * s} y2={oy + 48 * s} stroke="#111111" strokeWidth={7 * s} strokeLinecap="round" />
        )}
      </g>
    </svg>
  );
};
