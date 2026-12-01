import React from 'react';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

/**
 * SpatialStage: Gives any 2D/UI/video scene real 3D camera presence
 * (perspective + subtle continuous drift + slow tilt) to eliminate flat-card syndrome.
 */
export const SpatialStage: React.FC<{
  children: React.ReactNode;
  durationFrames: number;
  tiltX?: number;
  tiltYFrom?: number;
  tiltYTo?: number;
  zoomFrom?: number;
  zoomTo?: number;
}> = ({
  children,
  durationFrames,
  tiltX = 1.8,
  tiltYFrom = -2.4,
  tiltYTo = 2.0,
  zoomFrom = 0.99,
  zoomTo = 1.045,
}) => {
  const frame = useCurrentFrame();
  const prog = interpolate(frame, [0, Math.max(1, durationFrames)], [0, 1], {
    extrapolateRight: 'clamp',
  });
  const ry = interpolate(prog, [0, 1], [tiltYFrom, tiltYTo]);
  const rx = tiltX + Math.sin(frame * 0.04) * 0.6;
  const sc = interpolate(prog, [0, 1], [zoomFrom, zoomTo]);

  return (
    <AbsoluteFill style={{ perspective: 1600, transformStyle: 'preserve-3d' }}>
      <AbsoluteFill
        style={{
          transform: `scale(${sc}) rotateX(${rx}deg) rotateY(${ry}deg)`,
          transformStyle: 'preserve-3d',
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * KineticWords: Staggered word-by-word spring reveal with subtle upward momentum.
 */
export const KineticWords: React.FC<{
  text: string;
  startFrame?: number;
  staggerFrames?: number;
  style?: React.CSSProperties;
  accentWord?: string;
  accentColor?: string;
}> = ({
  text,
  startFrame = 0,
  staggerFrames = 3,
  style,
  accentWord,
  accentColor = '#F59E0B',
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.split(' ');

  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '0.28em', ...style }}>
      {words.map((w, i) => {
        const local = Math.max(0, frame - startFrame - i * staggerFrames);
        const p = spring({ frame: local, fps, config: { damping: 14, stiffness: 210, mass: 0.72 } });
        const isAccent = accentWord && w.toLowerCase().includes(accentWord.toLowerCase());
        return (
          <span
            key={`${w}_${i}`}
            style={{
              display: 'inline-block',
              opacity: p,
              transform: `translateY(${interpolate(p, [0, 1], [34, 0])}px) scale(${interpolate(p, [0, 1], [0.92, 1])})`,
              color: isAccent ? accentColor : undefined,
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

/**
 * LightSweep: Subtle specular glass/titanium sheen sweeping across a surface.
 */
export const LightSweep: React.FC<{ periodFrames?: number; opacity?: number }> = ({
  periodFrames = 90,
  opacity = 0.14,
}) => {
  const frame = useCurrentFrame();
  const prog = (frame % periodFrames) / periodFrames;
  const x = interpolate(prog, [0, 1], [-45, 145]);

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        pointerEvents: 'none',
        background: `linear-gradient(112deg, rgba(255,255,255,0) ${x - 14}%, rgba(255,255,255,${opacity}) ${x}%, rgba(255,255,255,0) ${x + 14}%)`,
      }}
    />
  );
};

/**
 * WhipPanCurtain: Smooth directional motion-blurred transition bridge across cut frames.
 */
export const WhipPanCurtain: React.FC<{ cuts: number[]; halfWidth?: number; color?: string }> = ({
  cuts,
  halfWidth = 6,
  color = '#090B10',
}) => {
  const frame = useCurrentFrame();
  for (const c of cuts) {
    const dt = frame - c;
    if (Math.abs(dt) <= halfWidth) {
      const prog = interpolate(dt, [-halfWidth, halfWidth], [-100, 100]);
      const op = interpolate(Math.abs(dt), [0, halfWidth], [0.92, 0]);
      return (
        <AbsoluteFill
          style={{
            background: `linear-gradient(90deg, transparent 0%, ${color} 35%, ${color} 65%, transparent 100%)`,
            transform: `translateX(${prog}%) scaleX(1.35)`,
            opacity: op,
            pointerEvents: 'none',
          }}
        />
      );
    }
  }
  return null;
};
