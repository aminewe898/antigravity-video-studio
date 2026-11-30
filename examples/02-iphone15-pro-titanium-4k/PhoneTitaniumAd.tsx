import React from 'react';
import { AbsoluteFill, interpolate, OffthreadVideo, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { loadFont as loadSpaceGrotesk } from '@remotion/google-fonts/SpaceGrotesk';
import { loadFont as loadJetBrainsMono } from '@remotion/google-fonts/JetBrainsMono';
import { FilmFinish, HUMAN_PALETTES, ORGANIC_SPRING } from '../studio';

const { fontFamily: DISPLAY } = loadSpaceGrotesk();
const { fontFamily: MONO } = loadJetBrainsMono();

/**
 * Natural Titanium Flagship Phone Commercial (1920x1080 @ 30fps, 360f = 12.0s)
 *  - Real 128K-face Natural Titanium iPhone 15 Pro Max rendered at cycles_crisp (48spp)
 *    + RTX Vulkan FSRCNNX GPU upscaled
 *  - Smooth 8-frame warm dip transitions at f115 & f235 (zero abrupt cuts)
 *  - Restrained Apple flagship typography + unified warm 35mm FilmFinish
 */
export const PhoneTitaniumAd: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = HUMAN_PALETTES.kodak_archive;

  // Smooth warm charcoal dip across the 2 cut boundaries (f115 & f235)
  const dipAt = (center: number) =>
    interpolate(frame, [center - 7, center, center + 7], [0, 0.92, 0], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
  const dipOpacity = Math.max(dipAt(115), dipAt(235));

  // Shot 1 whisper (f18..104)
  const s1Op =
    interpolate(frame, [18, 36], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) *
    interpolate(frame, [92, 108], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Shot 2 whisper (f130..222)
  const s2Op =
    interpolate(frame, [130, 148], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) *
    interpolate(frame, [210, 226], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Shot 3 Hero Reveal (f246..352) cleanly framed in left dark travertine negative space
  const heroEnter = spring({ frame: Math.max(0, frame - 246), fps, config: ORGANIC_SPRING });
  const subEnter = spring({ frame: Math.max(0, frame - 264), fps, config: ORGANIC_SPRING });
  const tagEnter = spring({ frame: Math.max(0, frame - 282), fps, config: ORGANIC_SPRING });
  const fadeOut = interpolate(frame, [342, 359], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ backgroundColor: p.charcoal, fontFamily: DISPLAY, overflow: 'hidden' }}>
      <OffthreadVideo
        src={staticFile('phone_ad/phone_1080p_fsrcnnx.mp4')}
        muted
        style={{ width: '100%', height: '100%', objectFit: 'cover' }}
      />

      {/* Subtle left vignette during Hero Reveal so typography breathes cleanly */}
      {frame >= 235 && (
        <AbsoluteFill
          style={{
            background:
              'linear-gradient(90deg, rgba(22,19,17,0.72) 0%, rgba(22,19,17,0.18) 46%, rgba(22,19,17,0) 72%)',
            opacity: interpolate(frame, [235, 256], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
            pointerEvents: 'none',
          }}
        />
      )}

      {/* Shot 1: Sculptural Titanium Light Sweep */}
      {s1Op > 0.01 && (
        <div
          style={{
            position: 'absolute',
            left: 96,
            bottom: 84,
            opacity: s1Op,
            transform: `translateY(${interpolate(s1Op, [0, 1], [14, 0])}px)`,
          }}
        >
          <div style={{ fontFamily: MONO, fontSize: 15, letterSpacing: '0.34em', color: p.ochre, marginBottom: 8 }}>
            GRADE 5 AEROSPACE TITANIUM
          </div>
          <div style={{ fontSize: 38, fontWeight: 500, color: p.paper, letterSpacing: '-0.02em' }}>
            Forged in light.
          </div>
        </div>
      )}

      {/* Shot 2: Pendulum Parallax across OLED + Triple Lenses */}
      {s2Op > 0.01 && (
        <div
          style={{
            position: 'absolute',
            right: 96,
            top: 84,
            textAlign: 'right',
            opacity: s2Op,
            transform: `translateY(${interpolate(s2Op, [0, 1], [-12, 0])}px)`,
          }}
        >
          <div style={{ fontFamily: MONO, fontSize: 15, letterSpacing: '0.34em', color: p.ochre, marginBottom: 8 }}>
            PRO CAMERA SYSTEM
          </div>
          <div style={{ fontSize: 36, fontWeight: 500, color: p.paper, letterSpacing: '-0.02em' }}>
            Three lenses. Pure optics.
          </div>
        </div>
      )}

      {/* Shot 3: Flagship Hero End Card (left negative space) */}
      {frame >= 242 && (
        <div
          style={{
            position: 'absolute',
            left: 108,
            top: 300,
            width: 680,
            opacity: fadeOut,
          }}
        >
          <div
            style={{
              fontFamily: MONO,
              fontSize: 16,
              letterSpacing: '0.38em',
              color: p.ochre,
              marginBottom: 18,
              opacity: heroEnter,
              transform: `translateY(${interpolate(heroEnter, [0, 1], [16, 0])}px)`,
            }}
          >
            NATURAL TITANIUM
          </div>
          <div
            style={{
              fontSize: 88,
              fontWeight: 600,
              color: p.paper,
              lineHeight: 0.98,
              letterSpacing: '-0.035em',
              opacity: heroEnter,
              transform: `translateY(${interpolate(heroEnter, [0, 1], [26, 0])}px)`,
            }}
          >
            iPhone 15 Pro
          </div>
          <div
            style={{
              marginTop: 26,
              fontSize: 28,
              fontWeight: 400,
              color: '#CFC6B8',
              letterSpacing: '0.01em',
              opacity: subEnter,
              transform: `translateY(${interpolate(subEnter, [0, 1], [18, 0])}px)`,
            }}
          >
            So strong. So light. So Pro.
          </div>
          <div
            style={{
              marginTop: 40,
              display: 'flex',
              alignItems: 'center',
              gap: 18,
              opacity: tagEnter,
            }}
          >
            <div style={{ width: 42, height: 2, backgroundColor: p.ochre }} />
            <div style={{ fontFamily: MONO, fontSize: 16, letterSpacing: '0.32em', color: p.paper }}>
              TITANIUM EDITION
            </div>
          </div>
        </div>
      )}

      {/* Smooth warm dip transition overlay */}
      {dipOpacity > 0.01 && (
        <AbsoluteFill style={{ backgroundColor: p.charcoal, opacity: dipOpacity, pointerEvents: 'none' }} />
      )}

      {/* End fade-out */}
      <AbsoluteFill
        style={{
          backgroundColor: p.charcoal,
          opacity: interpolate(frame, [346, 359], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
          pointerEvents: 'none',
        }}
      />

      {/* Unified 35mm Warm Film Finish */}
      <FilmFinish grainOpacity={0.038} vignetteStrength={0.38} warmth={0.055} />
    </AbsoluteFill>
  );
};
