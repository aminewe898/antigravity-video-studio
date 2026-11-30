import React from 'react';
import { AbsoluteFill, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { loadFont as loadSpaceGrotesk } from '@remotion/google-fonts/SpaceGrotesk';
import { loadFont as loadJetBrainsMono } from '@remotion/google-fonts/JetBrainsMono';
import { ArchivalPrint, FilmFinish, HUMAN_PALETTES, HumanFootage, SplitCompare } from '../studio';

const { fontFamily: DISPLAY } = loadSpaceGrotesk();
const { fontFamily: MONO } = loadJetBrainsMono();

/**
 * Video Studio v2 — 16:9 Fern-Style "Human Cinema" Documentary Proof (26s @ 30fps = 780f)
 * Driven by director_blueprint_doc.json:
 *  - Warm Kodak Archive palette (zero cold sterile hex, zero CSS fake products)
 *  - Real Wikimedia photos (iPhone, iPod, Braun T3, Dieter Rams, 1950s wooden radio)
 *  - Real Internet Archive video footage of Steve Jobs
 *  - Real Blender 5 warm tungsten 3D walnut desk diorama (native 30fps, zero stutter)
 *  - Clean documentary framing (no burned-in subtitle stickers)
 */
export const BraunV2Doc: React.FC = () => {
  const frame = useCurrentFrame();
  const p = HUMAN_PALETTES.kodak_archive;

  // Subtle warm dip-to-charcoal at emotional chapter turn (11.3s = f339, 16.0s = f480)
  const dipAt = (center: number) =>
    interpolate(frame, [center - 6, center, center + 6], [0, 0.85, 0], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
  const dipOpacity = Math.max(dipAt(339), dipAt(480));

  return (
    <AbsoluteFill style={{ backgroundColor: p.charcoal, fontFamily: DISPLAY, overflow: 'hidden' }}>
      {/* ACT_01_BEAT_001 (0..93f | 0:00..0:03.1): Warm darkroom print of modern phone */}
      <Sequence from={0} durationInFrames={93}>
        <ArchivalPrint
          src="braun_v2/iphone_minimal_photo.jpg"
          label="THE HIDDEN BLUEPRINT"
          sublabel="DESIGN ARCHAEOLOGY"
          year="TODAY"
          durationFrames={93}
          tiltDeg={-1.4}
          zoomFrom={1.0}
          zoomTo={1.08}
        />
      </Sequence>

      {/* ACT_01_BEAT_002 (93..228f | 0:03.1..0:07.6): Tactile Split Compare */}
      <Sequence from={93} durationInFrames={135}>
        <SplitCompare
          header="CLEAN GLASS · CHAMFERED ALUMINUM · ALMOST NO BUTTONS"
          left={{ src: 'braun_v2/iphone_minimal_photo.jpg', title: 'MODERN SMARTPHONE', year: '2007—' }}
          right={{ src: 'braun_v2/ipod_classic_photo.png', title: 'APPLE iPOD', year: '2001' }}
        />
      </Sequence>

      {/* ACT_01_BEAT_003 (228..339f | 0:07.6..0:11.3): Anticipation hold on iPod print */}
      <Sequence from={228} durationInFrames={111}>
        <ArchivalPrint
          src="braun_v2/ipod_classic_photo.png"
          label="SILICON VALLEY?"
          sublabel="MODERN MINIMALISM"
          year="2001"
          durationFrames={111}
          tiltDeg={1.2}
          zoomFrom={1.02}
          zoomTo={1.1}
          highlightCircle={{ cx: 50, cy: 66, r: 22, triggerOffset: 16 }}
        />
      </Sequence>

      {/* ACT_01_BEAT_004 (339..480f | 0:11.3..0:16.0): SCORE DROP -> Blender 5 Warm Tungsten 3D Diorama */}
      <Sequence from={339} durationInFrames={141}>
        <AbsoluteFill style={{ backgroundColor: p.charcoal }}>
          <OffthreadVideo
            src={staticFile('braun_v2/ACT_01_BEAT_004.mp4')}
            muted
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
          <div
            style={{
              position: 'absolute',
              left: 96,
              bottom: 78,
              fontFamily: MONO,
              fontSize: 18,
              letterSpacing: '0.32em',
              color: p.paper,
              backgroundColor: 'rgba(22, 19, 17, 0.65)',
              padding: '10px 18px',
              borderLeft: `3px solid ${p.tungsten}`,
            }}
          >
            FRANKFURT, GERMANY · 1958
          </div>
        </AbsoluteFill>
      </Sequence>

      {/* ACT_02_BEAT_001 (480..573f | 0:16.0..0:19.1): REAL Steve Jobs Internet Archive Footage */}
      <Sequence from={480} durationInFrames={93}>
        <HumanFootage
          src="braun_v2/steve_jobs_clip_120s_7s.mp4"
          durationFrames={93}
          captionStamp="STEVE JOBS · SIGGRAPH ARCHIVE"
          warmGrade
        />
      </Sequence>

      {/* ACT_02_BEAT_002 (573..678f | 0:19.1..0:22.6): SCORE DROP -> Real Dieter Rams Portrait */}
      <Sequence from={573} durationInFrames={105}>
        <ArchivalPrint
          src="braun_v2/dieter_rams_portrait.jpg"
          label="DIETER RAMS"
          sublabel="CHIEF DESIGNER · BRAUN"
          year="1955–95"
          durationFrames={105}
          tiltDeg={-0.9}
          zoomFrom={1.0}
          zoomTo={1.07}
        />
      </Sequence>

      {/* ACT_02_BEAT_003 (678..780f | 0:22.6..0:26.0): Real 1950s Wooden Cabinet Radio */}
      <Sequence from={678} durationInFrames={102}>
        <ArchivalPrint
          src="braun_v2/radio_1950s_wood.jpg"
          label="1950s LIVING ROOMS"
          sublabel="WOODGRAIN · CHROME · VISUAL NOISE"
          year="1954"
          durationFrames={102}
          tiltDeg={1.5}
          zoomFrom={1.02}
          zoomTo={1.1}
        />
      </Sequence>

      {/* Warm dip-to-charcoal transition layer */}
      {dipOpacity > 0.01 && (
        <AbsoluteFill style={{ backgroundColor: p.charcoal, opacity: dipOpacity, pointerEvents: 'none' }} />
      )}

      {/* Unified 35mm Warm Filmic Finish */}
      <FilmFinish grainOpacity={0.055} vignetteStrength={0.46} warmth={0.075} />
    </AbsoluteFill>
  );
};
