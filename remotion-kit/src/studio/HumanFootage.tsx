import React from 'react';
import { AbsoluteFill, interpolate, OffthreadVideo, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { HUMAN_PALETTES, ORGANIC_SPRING } from './palette';

interface HumanFootageProps {
  src: string;
  startFrame?: number;
  durationFrames?: number;
  framed?: boolean;
  captionStamp?: string;
  warmGrade?: boolean;
  muted?: boolean;
  vertical?: boolean;
}

/**
 * Plays real historical/human video footage (Internet Archive, Wikimedia, B-roll)
 * with warm 16mm/35mm film color grade and native playbackRate=1 (never 0.5x stutter).
 */
export const HumanFootage: React.FC<HumanFootageProps> = ({
  src,
  startFrame = 0,
  durationFrames = 150,
  framed = false,
  captionStamp,
  warmGrade = true,
  muted = true,
  vertical = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = Math.max(0, frame - startFrame);
  const p = HUMAN_PALETTES.kodak_archive;

  const enter = spring({ frame: local, fps, config: ORGANIC_SPRING });
  const slowZoom = interpolate(local, [0, Math.max(1, durationFrames)], [1.02, 1.08], {
    extrapolateRight: 'clamp',
  });
  const videoUrl = src.startsWith('http') || src.startsWith('/') ? src : staticFile(src);
  const filter = warmGrade ? 'contrast(1.06) sepia(0.18) saturate(0.88) brightness(0.96)' : 'none';

  if (!framed) {
    return (
      <AbsoluteFill style={{ backgroundColor: p.charcoal, overflow: 'hidden' }}>
        <OffthreadVideo
          src={videoUrl}
          muted={muted}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${slowZoom})`,
            filter,
          }}
        />
        {captionStamp && (
          <div
            style={{
              position: 'absolute',
              top: vertical ? 210 : 54,
              left: vertical ? 56 : 86,
              padding: '8px 16px',
              backgroundColor: 'rgba(22, 19, 17, 0.72)',
              borderLeft: `3px solid ${p.tungsten}`,
              color: p.paper,
              fontSize: vertical ? 20 : 16,
              letterSpacing: '0.2em',
              fontWeight: 600,
              opacity: enter,
            }}
          >
            {captionStamp}
          </div>
        )}
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill
      style={{
        backgroundColor: p.charcoal,
        alignItems: 'center',
        justifyContent: 'center',
        overflow: 'hidden',
      }}
    >
      <div
        style={{
          width: vertical ? '88%' : '76%',
          height: vertical ? '46%' : '72%',
          padding: 16,
          backgroundColor: p.espresso,
          border: `1px solid rgba(241, 233, 220, 0.16)`,
          boxShadow: '0 32px 90px rgba(6, 4, 3, 0.72)',
          transform: `scale(${interpolate(enter, [0, 1], [0.95, 1])})`,
          opacity: enter,
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        <OffthreadVideo
          src={videoUrl}
          muted={muted}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${slowZoom})`,
            filter,
          }}
        />
        {captionStamp && (
          <div
            style={{
              position: 'absolute',
              bottom: 26,
              left: 26,
              padding: '6px 14px',
              backgroundColor: 'rgba(22, 19, 17, 0.78)',
              color: p.paper,
              fontSize: 15,
              letterSpacing: '0.18em',
            }}
          >
            {captionStamp}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
