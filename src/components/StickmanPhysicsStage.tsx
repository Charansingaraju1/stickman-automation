import React from "react";

export type PhysicsModuleKind =
  | "neutral"
  | "gravity"
  | "explosion_safe"
  | "space"
  | "anatomy"
  | "illusion"
  | "sleep"
  | "microwave"
  | "elevator"
  | "kettle"
  | "diagram";

interface StageProps {
  kind: PhysicsModuleKind;
  frame: number;
  accentHex?: string;
  callout?: string;
}

/** Deterministic B&W + selective-color scientific props & diagrams for Stickman explainers ($0). */
export const StickmanPhysicsStage: React.FC<StageProps> = ({
  kind,
  frame,
  accentHex = "#FF3B30",
  callout = "",
}) => {
  if (kind === "gravity") {
    const dropY = 760 + Math.min(640, (frame * frame * 0.42) % 660);
    return (
      <g>
        <path
          d="M 730 760 Q 790 980 790 1420"
          fill="none"
          stroke="#000000"
          strokeWidth={5}
          strokeDasharray="16 14"
        />
        <line x1={825} y1={820} x2={825} y2={1320} stroke={accentHex} strokeWidth={8} strokeLinecap="round" />
        <polygon points="825,1360 806,1310 844,1310" fill={accentHex} />
        <circle cx={730} cy={dropY} r={34} fill={accentHex} stroke="#000000" strokeWidth={7} />
        {callout && (
          <text x={790} y={715} textAnchor="middle" fill="#000000" fontFamily="Arial Black, sans-serif" fontSize={32} fontWeight={900}>
            {callout}
          </text>
        )}
      </g>
    );
  }

  if (kind === "explosion_safe") {
    const t = frame % 36;
    return (
      <g transform="translate(755, 1140)">
        {[0, 1, 2].map((i) => {
          const r = 35 + ((t * 9 + i * 55) % 210);
          return (
            <circle
              key={i}
              cx={0}
              cy={0}
              r={r}
              fill="none"
              stroke={i === 0 ? accentHex : "#000000"}
              strokeWidth={7}
              strokeDasharray={i === 2 ? "18 14" : undefined}
              opacity={Math.max(0.08, 1 - r / 230)}
            />
          );
        })}
        <circle cx={0} cy={0} r={26} fill={accentHex} stroke="#000000" strokeWidth={6} />
        {callout && (
          <text x={0} y={-240} textAnchor="middle" fill={accentHex} fontFamily="Arial Black, sans-serif" fontSize={32} fontWeight={900}>
            {callout}
          </text>
        )}
      </g>
    );
  }

  if (kind === "space") {
    const angle = (frame * 0.09) % (Math.PI * 2);
    const ox = Math.cos(angle) * 165;
    const oy = Math.sin(angle) * 95;
    return (
      <g transform="translate(740, 880)">
        <ellipse cx={0} cy={0} rx={165} ry={95} fill="none" stroke="#000000" strokeWidth={4} strokeDasharray="10 10" />
        <circle cx={0} cy={0} r={54} fill="#000000" />
        <circle cx={-16} cy={-16} r={14} fill="#FFFFFF" opacity={0.25} />
        <circle cx={ox} cy={oy} r={18} fill={accentHex} stroke="#000000" strokeWidth={5} />
        {callout && (
          <text x={0} y={-135} textAnchor="middle" fill="#000000" fontFamily="Arial Black, sans-serif" fontSize={30} fontWeight={900}>
            {callout}
          </text>
        )}
      </g>
    );
  }

  if (kind === "anatomy") {
    const pulse = 1 + Math.sin(frame * 0.32) * 0.08;
    return (
      <g transform="translate(765, 960)">
        <rect x={-145} y={-190} width={290} height={380} rx={36} fill="#FFFFFF" stroke="#000000" strokeWidth={8} />
        <path d="M 0 -150 L 0 40" fill="none" stroke="#000000" strokeWidth={18} strokeLinecap="round" />
        <ellipse cx={-55} cy={35} rx={44 * pulse} ry={85 * pulse} fill="none" stroke="#000000" strokeWidth={8} />
        <ellipse cx={55} cy={35} rx={44 * pulse} ry={85 * pulse} fill={accentHex} fillOpacity={0.28} stroke={accentHex} strokeWidth={8} />
        {callout && (
          <text x={0} y={160} textAnchor="middle" fill={accentHex} fontFamily="Arial Black, sans-serif" fontSize={28} fontWeight={900}>
            {callout}
          </text>
        )}
      </g>
    );
  }

  if (kind === "illusion") {
    const ringR = 140 - ((frame * 2.5) % 95);
    return (
      <g transform="translate(755, 920)">
        <rect x={-165} y={-165} width={330} height={330} rx={28} fill="#FFFFFF" stroke="#000000" strokeWidth={8} />
        <circle cx={0} cy={0} r={ringR} fill="none" stroke="#000000" strokeWidth={5} strokeDasharray="12 10" opacity={0.55} />
        <circle cx={0} cy={0} r={44} fill={accentHex} stroke="#000000" strokeWidth={6} />
        <circle cx={0} cy={0} r={8} fill="#FFFFFF" />
        {callout && (
          <text x={0} y={-205} textAnchor="middle" fill={accentHex} fontFamily="Arial Black, sans-serif" fontSize={30} fontWeight={900}>
            {callout}
          </text>
        )}
      </g>
    );
  }

  if (kind === "sleep") {
    const jitter = Math.sin(frame * 0.9) * 6;
    const rise = (frame * 3) % 70;
    return (
      <g transform={`translate(${755 + jitter}, 950)`}>
        <rect x={-75} y={-55} width={150} height={155} rx={18} fill="#FFFFFF" stroke="#000000" strokeWidth={8} />
        <path d="M 75 -20 C 125 -20 125 65 75 65" fill="none" stroke="#000000" strokeWidth={10} />
        <rect x={-62} y={-15} width={124} height={95} rx={8} fill="#000000" />
        <path d="M -30 -75 Q -15 -105 -30 -135" fill="none" stroke={accentHex} strokeWidth={7} strokeLinecap="round" transform={`translate(0, ${-rise * 0.25})`} />
        <path d="M 20 -75 Q 35 -105 20 -135" fill="none" stroke="#000000" strokeWidth={7} strokeLinecap="round" transform={`translate(0, ${-rise * 0.35})`} />
        <polygon points="0,-165 -26,-115 2,-115 -14,-70 32,-125 4,-125" fill={accentHex} />
        {callout && (
          <text x={0} y={-195} textAnchor="middle" fill={accentHex} fontFamily="Arial Black, sans-serif" fontSize={30} fontWeight={900}>
            {callout}
          </text>
        )}
      </g>
    );
  }

  if (kind === "microwave") {
    const arc = frame % 10 < 5;
    return (
      <g transform="translate(755, 940)">
        <rect x={-160} y={-105} width={320} height={210} rx={22} fill="#FFFFFF" stroke="#000000" strokeWidth={8} />
        <rect x={-135} y={-75} width={205} height={150} rx={10} fill="#111111" stroke="#000000" strokeWidth={5} />
        <rect x={85} y={-65} width={52} height={130} rx={8} fill="#E5E7EB" stroke="#000000" strokeWidth={4} />
        <polygon points="-75,20 -45,-15 -20,10 10,-25 35,25 -15,35" fill="#9CA3AF" stroke="#FFFFFF" strokeWidth={4} />
        <polyline
          points={arc ? "-45,-10 -5,-55 25,-15 55,-50" : "-55,-45 -10,-15 15,-55 45,-5"}
          fill="none"
          stroke={accentHex}
          strokeWidth={7}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        {callout && (
          <text x={0} y={-140} textAnchor="middle" fill={accentHex} fontFamily="Arial Black, sans-serif" fontSize={30} fontWeight={900}>
            {callout}
          </text>
        )}
      </g>
    );
  }

  if (kind === "elevator") {
    const dropOffset = (frame * 5) % 90;
    const shakeX = Math.sin(frame * 1.4) * 5;
    return (
      <g transform="translate(755, 920)">
        <line x1={-125} y1={-220} x2={-125} y2={230} stroke="#000000" strokeWidth={6} strokeDasharray="14 10" />
        <line x1={125} y1={-220} x2={125} y2={230} stroke="#000000" strokeWidth={6} strokeDasharray="14 10" />
        <path d="M 0 -220 Q -25 -180 18 -145" fill="none" stroke={accentHex} strokeWidth={7} strokeLinecap="round" />
        <g transform={`translate(${shakeX}, ${-60 + dropOffset})`}>
          <rect x={-95} y={-110} width={190} height={220} rx={14} fill="#FFFFFF" stroke="#000000" strokeWidth={8} />
          <line x1={0} y1={-110} x2={0} y2={110} stroke="#000000" strokeWidth={5} />
          <polygon points="-135,-30 -135,55 -155,55 -125,95 -95,55 -115,55 -115,-30" fill={accentHex} />
        </g>
        {callout && (
          <text x={0} y={-245} textAnchor="middle" fill={accentHex} fontFamily="Arial Black, sans-serif" fontSize={30} fontWeight={900}>
            {callout}
          </text>
        )}
      </g>
    );
  }

  if (kind === "kettle") {
    const bubbleY = (frame * 3) % 48;
    return (
      <g transform="translate(755, 945)">
        <path d="M -90 -90 L 75 -90 L 95 100 L -105 100 Z" fill="#FFFFFF" stroke="#000000" strokeWidth={8} strokeLinejoin="round" />
        <path d="M 80 -45 C 135 -45 135 55 88 65" fill="none" stroke="#000000" strokeWidth={10} />
        <path d="M -92 -40 L -145 -65 L -120 0 Z" fill="#000000" />
        <rect x={-70} y={55} width={135} height={22} rx={8} fill={accentHex} />
        <circle cx={-20} cy={35 - bubbleY} r={12} fill="none" stroke={accentHex} strokeWidth={5} />
        <circle cx={25} cy={45 - ((bubbleY + 22) % 48)} r={10} fill="none" stroke="#000000" strokeWidth={5} />
        {callout && (
          <text x={0} y={-130} textAnchor="middle" fill={accentHex} fontFamily="Arial Black, sans-serif" fontSize={30} fontWeight={900}>
            {callout}
          </text>
        )}
      </g>
    );
  }

  if (kind === "diagram" && callout) {
    return (
      <g transform="translate(755, 860)">
        <rect x={-165} y={-65} width={330} height={130} rx={16} fill="#FFFFFF" stroke="#000000" strokeWidth={7} />
        <line x1={-165} y1={0} x2={-235} y2={60} stroke={accentHex} strokeWidth={8} strokeLinecap="round" />
        <text x={0} y={12} textAnchor="middle" fill={accentHex} fontFamily="Arial Black, sans-serif" fontSize={32} fontWeight={900}>
          {callout}
        </text>
      </g>
    );
  }

  return null;
};
