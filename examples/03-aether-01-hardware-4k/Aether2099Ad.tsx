import React from 'react';
import { AbsoluteFill, interpolate, OffthreadVideo, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { loadFont as loadSpaceGrotesk } from '@remotion/google-fonts/SpaceGrotesk';
import { loadFont as loadJetBrainsMono } from '@remotion/google-fonts/JetBrainsMono';
import { FilmFinish, HUMAN_PALETTES, ORGANIC_SPRING } from '../studio';

const { fontFamily: DISPLAY } = loadSpaceGrotesk();
const { fontFamily: MONO } = loadJetBrainsMono();

/**
 * AETHER 01 (2099) — High-End Dark Minimalist Apple-Style Launch Commercial
 * 1920x1080 @ 30fps, 360 frames (12.0s)
 *  - Native 30fps Cycles OptiX 3D hardware plate (zero 0.5x stutter)
 *  - Ultra-restrained Apple typography timed to exact camera cuts & Score Drop
 *  - Unified warm 35mm FilmFinish (subtle grain + tungsten halation + optical vignette)
 */
export const Aether2099Ad: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = HUMAN_PALETTES.darkroom_warm;

  // Shot 1 whisper-spec micro-label (f22..84)
  const s1Op =
    interpolate(frame, [18, 36], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) *
    interpolate(frame, [74, 88], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Shot 2 optical precision whisper (f104..172)
  const s2Op =
    interpolate(frame, [102, 120], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) *
    interpolate(frame, [164, 178], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Shot 3 SCORE DROP minimal weightless whisper (f188..222)
  const s3Op =
    interpolate(frame, [186, 200], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) *
    interpolate(frame, [215, 225], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Shot 4 Hero Apple Reveal (f234..352) cleanly framed in left dark obsidian negative space
  const heroEnter = spring({ frame: Math.max(0, frame - 234), fps, config: ORGANIC_SPRING });
  const subEnter = spring({ frame: Math.max(0, frame - 252), fps, config: ORGANIC_SPRING });
  const yearEnter = spring({ frame: Math.max(0, frame - 270), fps, config: ORGANIC_SPRING });
  const fadeOut = interpolate(frame, [340, 359], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ backgroundColor: p.charcoal, fontFamily: DISPLAY, overflow: 'hidden' }}>
      {/* Native 30fps Cycles Crisp (48spp) + RTX Vulkan FSRCNNX GPU Upscaled Plate */}
      <OffthreadVideo
        src={staticFile('aether_2099/aether01_v2_1080p_fsrcnnx.mp4')}
        muted
        style={{ width: '100%', height: '100%', objectFit: 'cover' }}
      />

      {/* Subtle left dark editorial vignette during Hero Reveal so typography breathes effortlessly */}
      {frame >= 225 && (
        <AbsoluteFill
          style={{
            background:
              'linear-gradient(90deg, rgba(16,13,11,0.78) 0%, rgba(16,13,11,0.22) 44%, rgba(16,13,11,0) 72%)',
            opacity: interpolate(frame, [225, 248], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
            pointerEvents: 'none',
          }}
        />
      )}

      {/* Shot 1: Subtle tactile hardware spec whisper */}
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
          <div style={{ fontFamily: MONO, fontSize: 15, letterSpacing: '0.34em', color: p.tungsten, marginBottom: 8 }}>
            OBSIDIAN TITANIUM · GRADE 9
          </div>
          <div style={{ fontSize: 38, fontWeight: 500, color: p.paper, letterSpacing: '-0.02em' }}>
            Sculpted from silence.
          </div>
        </div>
      )}

      {/* Shot 2: Optical Core whisper */}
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
          <div style={{ fontFamily: MONO, fontSize: 15, letterSpacing: '0.34em', color: p.tungsten, marginBottom: 8 }}>
            PHOTONIC SAPPHIRE APERTURE
          </div>
          <div style={{ fontSize: 36, fontWeight: 500, color: p.paper, letterSpacing: '-0.02em' }}>
            Zero screens. Pure light.
          </div>
        </div>
      )}

      {/* Shot 3: SCORE DROP — Weightless Levitation */}
      {s3Op > 0.01 && (
        <div
          style={{
            position: 'absolute',
            top: 84,
            left: 0,
            right: 0,
            textAlign: 'center',
            opacity: s3Op,
          }}
        >
          <div style={{ fontFamily: MONO, fontSize: 16, letterSpacing: '0.44em', color: p.paper }}>
            WEIGHTLESS BY DESIGN
          </div>
        </div>
      )}

      {/* Shot 4: Iconic Apple-Style Hero End Card (left negative space) */}
      {frame >= 232 && (
        <div
          style={{
            position: 'absolute',
            left: 108,
            top: 290,
            width: 680,
            opacity: fadeOut,
          }}
        >
          <div
            style={{
              fontFamily: MONO,
              fontSize: 16,
              letterSpacing: '0.38em',
              color: p.tungsten,
              marginBottom: 18,
              opacity: heroEnter,
              transform: `translateY(${interpolate(heroEnter, [0, 1], [16, 0])}px)`,
            }}
          >
            NEURAL OPTICAL MONOLITH
          </div>
          <div
            style={{
              fontSize: 96,
              fontWeight: 600,
              color: p.paper,
              lineHeight: 0.96,
              letterSpacing: '-0.035em',
              opacity: heroEnter,
              transform: `translateY(${interpolate(heroEnter, [0, 1], [28, 0])}px)`,
            }}
          >
            AETHER 01
          </div>
          <div
            style={{
              marginTop: 26,
              fontSize: 28,
              fontWeight: 400,
              color: '#C7BDB0',
              letterSpacing: '0.01em',
              opacity: subEnter,
              transform: `translateY(${interpolate(subEnter, [0, 1], [18, 0])}px)`,
            }}
          >
            Intelligence you don’t look at.
            <br />
            You feel it.
          </div>
          <div
            style={{
              marginTop: 42,
              display: 'flex',
              alignItems: 'center',
              gap: 18,
              opacity: yearEnter,
            }}
          >
            <div style={{ width: 42, height: 2, backgroundColor: p.tungsten }} />
            <div style={{ fontFamily: MONO, fontSize: 16, letterSpacing: '0.34em', color: p.paper }}>
              AUTUMN 2099
            </div>
          </div>
        </div>
      )}

      {/* Subtle warm fade-out to obsidian at end */}
      <AbsoluteFill
        style={{
          backgroundColor: p.charcoal,
          opacity: interpolate(frame, [346, 359], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
          pointerEvents: 'none',
        }}
      />

      {/* Unified Warm 35mm Film Finish */}
      <FilmFinish grainOpacity={0.042} vignetteStrength={0.42} warmth={0.06} />
    </AbsoluteFill>
  );
};
