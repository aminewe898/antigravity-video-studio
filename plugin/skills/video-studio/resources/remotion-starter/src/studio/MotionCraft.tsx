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

/**
 * ControlledEase (v3.1): Pack-driven reveal using smooth deceleration (no forced overshoot),
 * holding final typography stationary for crisp reading.
 */
export const ControlledEase: React.FC<{
  children: React.ReactNode;
  startFrame?: number;
  revealFrames?: number;
  travelPx?: number;
  style?: React.CSSProperties;
}> = ({ children, startFrame = 0, revealFrames = 10, travelPx = 12, style }) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [startFrame, startFrame + Math.max(1, revealFrames)], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  // Approximate cubic-bezier(0.22, 1, 0.36, 1) ease-out quint/quart
  const eased = 1 - Math.pow(1 - t, 3.6);
  return (
    <div
      style={{
        opacity: eased,
        transform: `translateY(${(1 - eased) * travelPx}px)`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/**
 * SplitWipeCompare (v3.1): Scientifically fair registered A/B wipe of the exact same frame/crop
 * with a clean linear wipe, quiet inspection hold, and single-purpose registration marker.
 */
export const SplitWipeCompare: React.FC<{
  before: React.ReactNode;
  after: React.ReactNode;
  beforeLabel: string;
  afterLabel: string;
  wipeStartFrame?: number;
  wipeFrames?: number;
  markerColor: string;
  labelBg: string;
  labelColor: string;
  fontMono: string;
}> = ({
  before,
  after,
  beforeLabel,
  afterLabel,
  wipeStartFrame = 36,
  wipeFrames = 18,
  markerColor,
  labelBg,
  labelColor,
  fontMono,
}) => {
  const frame = useCurrentFrame();
  const splitPct = interpolate(
    frame,
    [wipeStartFrame, wipeStartFrame + Math.max(1, wipeFrames)],
    [18, 68],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <AbsoluteFill>{before}</AbsoluteFill>
      <AbsoluteFill style={{ clipPath: `inset(0 ${100 - splitPct}% 0 0)` }}>{after}</AbsoluteFill>
      {/* Crisp vertical registration divider */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          bottom: 0,
          left: `${splitPct}%`,
          width: 3,
          backgroundColor: markerColor,
          transform: 'translateX(-1.5px)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: 28,
          left: 28,
          padding: '8px 16px',
          backgroundColor: labelBg,
          color: labelColor,
          fontFamily: fontMono,
          fontSize: 18,
          fontWeight: 700,
          letterSpacing: '0.08em',
        }}
      >
        {afterLabel}
      </div>
      <div
        style={{
          position: 'absolute',
          top: 28,
          right: 28,
          padding: '8px 16px',
          backgroundColor: labelBg,
          color: labelColor,
          fontFamily: fontMono,
          fontSize: 18,
          fontWeight: 700,
          letterSpacing: '0.08em',
        }}
      >
        {beforeLabel}
      </div>
    </AbsoluteFill>
  );
};

/**
 * EndSlate (v3.1): Stationary, high-contrast destination card (zero zoom, zero shimmer).
 */
export const EndSlate: React.FC<{
  title: string;
  subtitle: string;
  actionLine: string;
  bgColor: string;
  fgColor: string;
  ruleColor: string;
  fontDisplay: string;
  fontMono: string;
}> = ({ title, subtitle, actionLine, bgColor, fgColor, ruleColor, fontDisplay, fontMono }) => {
  return (
    <AbsoluteFill
      style={{
        backgroundColor: bgColor,
        alignItems: 'center',
        justifyContent: 'center',
        padding: '0 120px',
      }}
    >
      <div style={{ textAlign: 'center', maxWidth: 1360 }}>
        <div style={{ fontFamily: fontDisplay, fontSize: 92, fontWeight: 700, color: fgColor, lineHeight: 1.06 }}>
          {title}
        </div>
        <div style={{ width: 120, height: 2, backgroundColor: ruleColor, margin: '34px auto' }} />
        <div style={{ fontFamily: fontMono, fontSize: 32, color: fgColor, letterSpacing: '0.12em' }}>
          {subtitle}
        </div>
        <div style={{ fontFamily: fontMono, fontSize: 46, fontWeight: 700, color: fgColor, marginTop: 28 }}>
          {actionLine}
        </div>
      </div>
    </AbsoluteFill>
  );
};
