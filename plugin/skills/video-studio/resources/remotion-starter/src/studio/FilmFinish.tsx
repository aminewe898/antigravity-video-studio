import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';

interface FilmFinishProps {
  grainOpacity?: number;
  vignetteStrength?: number;
  warmth?: number;
}

/**
 * Unifies 3D plates, archival video, photographs, and typography under one
 * warm, tactile 35mm optical finish (subtle animated grain, warm tungsten
 * halation, soft lens vignette).
 */
export const FilmFinish: React.FC<FilmFinishProps> = ({
  grainOpacity = 0.055,
  vignetteStrength = 0.48,
  warmth = 0.07,
}) => {
  const frame = useCurrentFrame();
  // Change SVG turbulence seed every 2 frames for organic 15fps film grain feel
  const seed = Math.floor(frame / 2) % 97;

  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {/* Warm tungsten film tint / soft halation lift */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at 30% 25%, rgba(255, 196, 130, ${warmth}) 0%, rgba(22, 18, 15, 0) 68%)`,
          mixBlendMode: 'screen',
        }}
      />

      {/* Organic lens vignette */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at 50% 50%, rgba(20, 16, 13, 0) 52%, rgba(16, 12, 9, ${vignetteStrength}) 100%)`,
        }}
      />

      {/* Animated 35mm film grain */}
      <svg
        width="100%"
        height="100%"
        style={{
          position: 'absolute',
          inset: 0,
          opacity: grainOpacity,
          mixBlendMode: 'overlay',
        }}
      >
        <filter id={`filmGrain_${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.78" numOctaves="2" seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#filmGrain_${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};
