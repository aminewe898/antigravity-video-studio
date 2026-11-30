import React from 'react';
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { HUMAN_PALETTES, ORGANIC_SPRING } from './palette';

interface CompareItem {
  src: string;
  year: string;
  title: string;
}

interface SplitCompareProps {
  left: CompareItem;
  right: CompareItem;
  header?: string;
  startFrame?: number;
  vertical?: boolean;
}

/**
 * Tactile darkroom comparison table: side-by-side prints in 16:9,
 * independently composed vertical stack in 9:16 (never dumb center-crop).
 */
export const SplitCompare: React.FC<SplitCompareProps> = ({
  left,
  right,
  header,
  startFrame = 0,
  vertical = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const local = Math.max(0, frame - startFrame);
  const p = HUMAN_PALETTES.kodak_archive;

  const pLeft = spring({ frame: local, fps, config: ORGANIC_SPRING });
  const pRight = spring({ frame: Math.max(0, local - 12), fps, config: ORGANIC_SPRING });

  const resolve = (s: string) => (s.startsWith('http') || s.startsWith('/') ? s : staticFile(s));

  const renderCard = (item: CompareItem, prog: number, rot: number) => (
    <div
      style={{
        width: vertical ? '82%' : 620,
        height: vertical ? 540 : 620,
        backgroundColor: p.paper,
        padding: '18px 18px 58px 18px',
        borderRadius: 4,
        boxShadow: '0 28px 70px rgba(8, 6, 4, 0.55)',
        transform: `translateY(${interpolate(prog, [0, 1], [40, 0])}px) rotate(${rot}deg)`,
        opacity: prog,
        position: 'relative',
      }}
    >
      <div style={{ width: '100%', height: '100%', overflow: 'hidden', backgroundColor: p.espresso }}>
        <Img
          src={resolve(item.src)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            filter: 'contrast(1.04) sepia(0.12)',
          }}
        />
      </div>
      <div
        style={{
          position: 'absolute',
          bottom: 14,
          left: 20,
          right: 20,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'baseline',
          color: p.charcoal,
        }}
      >
        <div style={{ fontSize: vertical ? 24 : 22, fontWeight: 700, letterSpacing: '0.04em' }}>{item.title}</div>
        <div style={{ fontSize: vertical ? 22 : 20, fontWeight: 700, color: p.tungsten, letterSpacing: '0.14em' }}>
          {item.year}
        </div>
      </div>
    </div>
  );

  return (
    <AbsoluteFill
      style={{
        backgroundColor: p.charcoal,
        alignItems: 'center',
        justifyContent: 'center',
        padding: vertical ? '210px 40px 300px 40px' : '80px 90px',
      }}
    >
      {header && (
        <div
          style={{
            position: 'absolute',
            top: vertical ? 150 : 54,
            fontSize: vertical ? 22 : 18,
            letterSpacing: '0.28em',
            color: p.tungsten,
            fontWeight: 700,
          }}
        >
          {header}
        </div>
      )}
      <div
        style={{
          display: 'flex',
          flexDirection: vertical ? 'column' : 'row',
          alignItems: 'center',
          justifyContent: 'center',
          gap: vertical ? 34 : 76,
          width: '100%',
        }}
      >
        {renderCard(left, pLeft, -1.3)}
        {renderCard(right, pRight, 1.2)}
      </div>
    </AbsoluteFill>
  );
};
