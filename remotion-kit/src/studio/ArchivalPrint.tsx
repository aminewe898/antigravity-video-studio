import React from 'react';
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { HUMAN_PALETTES, ORGANIC_SPRING } from './palette';

interface ArchivalPrintProps {
  src: string;
  label?: string;
  year?: string;
  sublabel?: string;
  startFrame?: number;
  durationFrames?: number;
  tiltDeg?: number;
  zoomFrom?: number;
  zoomTo?: number;
  darkBackdrop?: boolean;
  highlightCircle?: { cx: number; cy: number; r: number; triggerOffset?: number };
  vertical?: boolean;
}

/**
 * Stages a real historical/editorial photograph as a physical matte darkroom print
 * with 3 depth planes: warm textured backdrop, soft multi-layer contact shadow,
 * subtle handheld drift + Ken Burns zoom, and optional hand-drawn SVG callout.
 */
export const ArchivalPrint: React.FC<ArchivalPrintProps> = ({
  src,
  label,
  year,
  sublabel,
  startFrame = 0,
  durationFrames = 120,
  tiltDeg = -1.2,
  zoomFrom = 1.0,
  zoomTo = 1.07,
  darkBackdrop = true,
  highlightCircle,
  vertical = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = Math.max(0, frame - startFrame);
  const p = HUMAN_PALETTES.kodak_archive;

  const enter = spring({ frame: local, fps, config: ORGANIC_SPRING });
  const scale = interpolate(local, [0, Math.max(1, durationFrames)], [zoomFrom, zoomTo], {
    extrapolateRight: 'clamp',
  });
  // Organic subtle handheld micro-drift (never robotic linear)
  const driftX = Math.sin(local * 0.032) * 5.5;
  const driftY = Math.cos(local * 0.025) * 4.0;
  const rot = tiltDeg + Math.sin(local * 0.02) * 0.35;

  const imgUrl = src.startsWith('http') || src.startsWith('/') ? src : staticFile(src);

  const circleLen = highlightCircle ? 2 * Math.PI * highlightCircle.r : 0;
  const circleProgress = highlightCircle
    ? spring({
        frame: Math.max(0, local - (highlightCircle.triggerOffset ?? 18)),
        fps,
        config: { damping: 20, stiffness: 80 },
      })
    : 0;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: darkBackdrop ? p.charcoal : p.paper,
        alignItems: 'center',
        justifyContent: 'center',
        overflow: 'hidden',
      }}
    >
      {/* Depth Plane 1: Softly blurred warm atmospheric echo of the same photo */}
      <AbsoluteFill style={{ opacity: darkBackdrop ? 0.24 : 0.14, transform: 'scale(1.18)' }}>
        <Img
          src={imgUrl}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            filter: 'blur(34px) sepia(0.28) saturate(0.85)',
          }}
        />
      </AbsoluteFill>

      {/* Depth Plane 2: Physical darkroom print card with warm paper border & real contact shadows */}
      <div
        style={{
          position: 'relative',
          width: vertical ? '84%' : '62%',
          maxHeight: vertical ? '56%' : '76%',
          padding: vertical ? '20px 20px 56px 20px' : '22px 22px 62px 22px',
          backgroundColor: p.paper,
          borderRadius: 4,
          boxShadow:
            '0 35px 85px rgba(8, 6, 4, 0.62), 0 10px 24px rgba(8, 6, 4, 0.38), inset 0 0 0 1px rgba(110, 100, 89, 0.25)',
          transform: `translate(${driftX}px, ${interpolate(enter, [0, 1], [34, 0]) + driftY}px) rotate(${rot}deg) scale(${interpolate(enter, [0, 1], [0.94, 1])})`,
          opacity: enter,
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        <div
          style={{
            position: 'relative',
            width: '100%',
            height: vertical ? 640 : 580,
            overflow: 'hidden',
            backgroundColor: p.espresso,
          }}
        >
          <Img
            src={imgUrl}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              transform: `scale(${scale})`,
              filter: 'contrast(1.04) sepia(0.14) saturate(0.92)',
            }}
          />

          {/* Optional Hand-Drawn Editorial Highlighter Circle */}
          {highlightCircle && (
            <svg
              viewBox="0 0 100 100"
              preserveAspectRatio="none"
              style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', pointerEvents: 'none' }}
            >
              <circle
                cx={highlightCircle.cx}
                cy={highlightCircle.cy}
                r={highlightCircle.r}
                fill="none"
                stroke={p.tungsten}
                strokeWidth="1.4"
                strokeLinecap="round"
                strokeDasharray={circleLen}
                strokeDashoffset={circleLen * (1 - circleProgress)}
              />
            </svg>
          )}
        </div>

        {/* Physical Archival Stamp Footer on the Matte Paper Border */}
        {(label || year) && (
          <div
            style={{
              position: 'absolute',
              bottom: 16,
              left: 24,
              right: 24,
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'baseline',
              color: p.charcoal,
            }}
          >
            <div style={{ fontSize: vertical ? 22 : 20, fontWeight: 700, letterSpacing: '0.06em' }}>
              {label}
              {sublabel && (
                <span style={{ fontWeight: 400, color: p.mutedInk, marginLeft: 12, fontSize: vertical ? 18 : 16 }}>
                  {sublabel}
                </span>
              )}
            </div>
            {year && (
              <div style={{ fontSize: vertical ? 20 : 18, fontWeight: 700, color: p.tungsten, letterSpacing: '0.16em' }}>
                {year}
              </div>
            )}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
