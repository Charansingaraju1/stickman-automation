import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Ground } from "./components/Ground";
import { Stickman, StickmanExpression, StickmanPose } from "./components/Stickman";
import { PhysicsModuleKind, StickmanPhysicsStage } from "./components/StickmanPhysicsStage";

export interface VectorSceneBeat {
  startSec: number;
  endSec: number;
  label: string;
  pose: StickmanPose;
  expression: StickmanExpression;
  module: PhysicsModuleKind;
  callout?: string;
  accentHex?: string;
  cameraZoom?: number;
  cameraPanY?: number;
}

export interface VectorWordTiming {
  word: string;
  start: number;
  end: number;
}

export type ZackStickmanShortProps = {
  title: string;
  durationSec: number;
  scenes: VectorSceneBeat[];
  words: VectorWordTiming[];
};

export const ZackStickmanShort: React.FC<ZackStickmanShortProps> = ({
  scenes,
  words,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;

  // Seamless return to Frame-0 state in last 0.45s so final frame converges cleanly on t=0
  const totalSec = durationInFrames / fps;
  const loopCut = Math.max(0, totalSec - 0.45);
  let activeIdx = scenes.findIndex((s) => t >= s.startSec && t < s.endSec);
  if (activeIdx < 0) activeIdx = Math.max(0, scenes.length - 1);
  const inLoopTail = t >= loopCut && scenes.length > 0;
  if (inLoopTail) activeIdx = 0;

  const scene = scenes[activeIdx];
  const localFrame = Math.max(0, Math.round((t - scene.startSec) * fps));
  const loopProgress = inLoopTail
    ? interpolate(t, [loopCut, totalSec], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : 0;
  const pop = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 220 } });
  const targetZoom = activeIdx === 0 ? Math.max(1.15, scene.cameraZoom ?? 1.08) : (scene.cameraZoom ?? 1.08);
  const zoom = inLoopTail ? interpolate(loopProgress, [0, 1], [targetZoom, 1.0]) : interpolate(pop, [0, 1], [1.0, targetZoom]);
  const panY = scene.cameraPanY ?? 0;
  const charX = inLoopTail
    ? interpolate(loopProgress, [0, 1], [380, 190])
    : activeIdx === 0
      ? interpolate(localFrame, [0, 16], [190, 380], { extrapolateRight: "clamp" })
      : 380;
  const shockBurst = inLoopTail ? loopProgress > 0.72 : activeIdx === 0 && localFrame < 16;
  const isSpeaking = words.some((w) => t >= w.start && t <= w.end);
  const isBlinking = frame % 95 >= 91;
  const activePose =
    activeIdx === 0 && localFrame >= 14 && (scene.pose === "walk" || scene.pose === "pull_door")
      ? "reach"
      : scene.pose;

  const activeWords = React.useMemo(() => {
    const out: VectorWordTiming[][] = [];
    let cur: VectorWordTiming[] = [];
    for (const w of words) {
      cur.push(w);
      if (cur.length >= 2) {
        out.push(cur);
        cur = [];
      }
    }
    if (cur.length) out.push(cur);
    return out.find((c) => t >= c[0].start && t <= c[c.length - 1].end + 0.25) || [];
  }, [words, t]);

  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #FAFAFA 0%, #EFEFEF 100%)", overflow: "hidden" }}>
      <svg
        width={1080}
        height={1920}
        viewBox="0 0 1080 1920"
        style={{
          transform: `translateY(${panY}px) scale(${zoom})`,
          transformOrigin: "540px 1080px",
        }}
      >
        <Ground groundY={1370} />
        <Stickman
          x={charX}
          y={1370}
          pose={activePose}
          expression={scene.expression}
          walkCycle={localFrame * 0.38}
          scale={1.35}
          sweat={scene.expression === "panic" || scene.expression === "shock"}
          speaking={isSpeaking}
          blink={isBlinking}
          whiteHead
        />
        <StickmanPhysicsStage
          kind={scene.module}
          frame={localFrame}
          accentHex={scene.accentHex || "#FF3B30"}
          callout={scene.callout}
        />
        {shockBurst && (
          <g stroke={scene.accentHex || "#FF3B30"} strokeWidth={6} strokeLinecap="round" opacity={Math.max(0.25, 1 - localFrame / 16)}>
            <line x1={charX - 135} y1={960} x2={charX - 85} y2={985} />
            <line x1={charX - 150} y1={1035} x2={charX - 95} y2={1035} />
            <line x1={charX + 95} y1={965} x2={charX + 145} y2={935} />
            <line x1={charX + 115} y1={1035} x2={charX + 168} y2={1035} />
            <line x1={charX - 10} y1={850} x2={charX - 20} y2={900} />
            <line x1={charX + 55} y1={865} x2={charX + 35} y2={910} />
          </g>
        )}
      </svg>

      <div
        style={{
          position: "absolute",
          top: 64,
          left: 48,
          color: "#6B7280",
          fontFamily: "Arial Black, Impact, sans-serif",
          fontSize: 22,
          fontWeight: 800,
          letterSpacing: 2,
          opacity: 0.72,
        }}
      >
        STICK NATION
      </div>

      {scene.label && (
        <div
          style={{
            position: "absolute",
            top: 135,
            left: "50%",
            transform: "translateX(-50%)",
            backgroundColor: "#000000",
            color: scene.accentHex || "#FFFFFF",
            padding: "10px 24px",
            borderRadius: 6,
            fontFamily: "Arial Black, Impact, sans-serif",
            fontSize: 34,
            fontWeight: 900,
            letterSpacing: 1.5,
          }}
        >
          {scene.label}
        </div>
      )}

      {activeWords.length > 0 && (
        <div
          style={{
            position: "absolute",
            bottom: 270,
            left: 56,
            right: 110,
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "center",
            gap: 14,
          }}
        >
          {activeWords.map((w, idx) => {
            const isNow = t >= w.start && t <= w.end + 0.1;
            return (
              <span
                key={`${w.start}-${idx}`}
                style={{
                  fontFamily: "Impact, Arial Black, sans-serif",
                  fontSize: isNow ? 92 : 82,
                  color: isNow ? (scene.accentHex || "#FF3B30") : "#000000",
                  WebkitTextStroke: "3px #FAFAFA",
                  lineHeight: 1.05,
                }}
              >
                {w.word.toUpperCase()}
              </span>
            );
          })}
        </div>
      )}
    </AbsoluteFill>
  );
};
