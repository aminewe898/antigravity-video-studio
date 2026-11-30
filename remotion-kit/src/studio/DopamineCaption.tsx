import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { DOPAMINE_SPRING, HUMAN_PALETTES, IG_REEL_SAFE } from './palette';

export interface WordToken {
  start_ms: number;
  end_ms: number;
  text: string;
}

interface DopamineCaptionProps {
  words: WordToken[];
  wordsPerGroup?: number;
  fontFamily?: string;
}

/**
 * 9:16 Instagram Reels / Shorts active-word kinetic captions.
 * Respects Instagram UI safe zones (above bottom 310px, clear of right icons).
 * Warm human styling (no neon green/cyan slop).
 */
export const DopamineCaption: React.FC<DopamineCaptionProps> = ({
  words,
  wordsPerGroup = 3,
  fontFamily = 'sans-serif',
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowMs = (frame / fps) * 1000;
  const p = HUMAN_PALETTES.kodak_archive;

  const activeIdx = words.findIndex((w) => nowMs >= w.start_ms && nowMs <= w.end_ms + 120);
  if (activeIdx === -1) return null;

  const groupStart = Math.floor(activeIdx / wordsPerGroup) * wordsPerGroup;
  const group = words.slice(groupStart, groupStart + wordsPerGroup);

  return (
    <div
      style={{
        position: 'absolute',
        bottom: IG_REEL_SAFE.bottom + 24,
        left: IG_REEL_SAFE.left,
        right: IG_REEL_SAFE.right,
        display: 'flex',
        justifyContent: 'center',
        flexWrap: 'wrap',
        gap: '10px 14px',
        pointerEvents: 'none',
      }}
    >
      {group.map((w, idx) => {
        const isCurrent = groupStart + idx === activeIdx;
        const wordStartFrame = Math.round((w.start_ms / 1000) * fps);
        const pop = isCurrent
          ? spring({ frame: Math.max(0, frame - wordStartFrame), fps, config: DOPAMINE_SPRING })
          : 0;
        const scale = isCurrent ? 1 + pop * 0.12 : 0.96;

        return (
          <span
            key={`${groupStart}_${idx}`}
            style={{
              fontFamily,
              fontSize: 58,
              fontWeight: 800,
              lineHeight: 1.08,
              letterSpacing: '-0.02em',
              color: isCurrent ? p.paper : 'rgba(241, 233, 220, 0.72)',
              backgroundColor: isCurrent ? p.tungsten : 'rgba(22, 19, 17, 0.68)',
              padding: '6px 16px',
              borderRadius: 10,
              transform: `scale(${scale})`,
              boxShadow: '0 10px 26px rgba(10, 8, 6, 0.45)',
              textTransform: 'uppercase',
            }}
          >
            {w.text}
          </span>
        );
      })}
    </div>
  );
};
