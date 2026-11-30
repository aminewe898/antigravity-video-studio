import React from 'react';
import { AbsoluteFill, OffthreadVideo, Sequence, staticFile } from 'remotion';
import { loadFont as loadSpaceGrotesk } from '@remotion/google-fonts/SpaceGrotesk';
import { ArchivalPrint, DopamineCaption, FilmFinish, HUMAN_PALETTES, HumanFootage, SplitCompare, WordToken } from '../studio';

const { fontFamily: DISPLAY } = loadSpaceGrotesk();

// Exact Whisper word timestamps (0..16s) cleaned for 9:16 Dopamine Captioning
const REEL_WORDS: WordToken[] = [
  { start_ms: 150, end_ms: 280, text: 'Look' },
  { start_ms: 280, end_ms: 480, text: 'at' },
  { start_ms: 480, end_ms: 700, text: 'the' },
  { start_ms: 700, end_ms: 990, text: 'phone' },
  { start_ms: 990, end_ms: 1570, text: 'sitting' },
  { start_ms: 1570, end_ms: 1620, text: 'in' },
  { start_ms: 1620, end_ms: 1910, text: 'your' },
  { start_ms: 1910, end_ms: 2340, text: 'pocket' },
  { start_ms: 2340, end_ms: 2690, text: 'right' },
  { start_ms: 2690, end_ms: 3040, text: 'now.' },
  { start_ms: 3040, end_ms: 3560, text: 'Clean' },
  { start_ms: 3560, end_ms: 4400, text: 'glass.' },
  { start_ms: 4400, end_ms: 5040, text: 'Chamfered' },
  { start_ms: 5040, end_ms: 5760, text: 'aluminum.' },
  { start_ms: 5760, end_ms: 6368, text: 'Almost' },
  { start_ms: 6368, end_ms: 6488, text: 'no' },
  { start_ms: 6488, end_ms: 6938, text: 'buttons' },
  { start_ms: 6938, end_ms: 7058, text: 'at' },
  { start_ms: 7058, end_ms: 7598, text: 'all.' },
  { start_ms: 8002, end_ms: 8200, text: 'It' },
  { start_ms: 8200, end_ms: 8400, text: 'feels' },
  { start_ms: 8400, end_ms: 8600, text: 'like' },
  { start_ms: 8600, end_ms: 8938, text: 'the' },
  { start_ms: 8938, end_ms: 9548, text: 'pinnacle' },
  { start_ms: 9548, end_ms: 9968, text: 'of' },
  { start_ms: 9968, end_ms: 10488, text: 'Silicon' },
  { start_ms: 10488, end_ms: 11232, text: 'Valley.' },
  { start_ms: 11232, end_ms: 11800, text: 'Except' },
  { start_ms: 11800, end_ms: 12200, text: 'it' },
  { start_ms: 12200, end_ms: 12650, text: 'was' },
  { start_ms: 12650, end_ms: 13200, text: 'designed' },
  { start_ms: 13200, end_ms: 13500, text: 'in' },
  { start_ms: 13500, end_ms: 14350, text: 'Germany' },
  { start_ms: 14350, end_ms: 14650, text: 'in' },
  { start_ms: 14650, end_ms: 15950, text: '1958.' },
];

/**
 * Video Studio v2 — Independent 9:16 Dopamine Instagram Reel (16s @ 30fps = 480f)
 * - Fast 1.0–1.8s pattern-interrupt cuts
 * - Independently composed vertical layouts (strict Instagram UI safe zones)
 * - Active-word <DopamineCaption> in warm Kodak/Tungsten palette
 * - Real archival photos + real Steve Jobs footage + warm 3D diorama
 */
export const BraunV2Reel: React.FC = () => {
  const p = HUMAN_PALETTES.kodak_archive;

  return (
    <AbsoluteFill style={{ backgroundColor: p.charcoal, fontFamily: DISPLAY, overflow: 'hidden' }}>
      {/* 0.0–1.7s (0..51f): Instant tactile hook */}
      <Sequence from={0} durationInFrames={51}>
        <ArchivalPrint
          src="braun_v2/iphone_minimal_photo.jpg"
          label="YOUR PHONE"
          year="TODAY"
          durationFrames={51}
          tiltDeg={-2.0}
          zoomFrom={1.04}
          zoomTo={1.16}
          vertical
        />
      </Sequence>

      {/* 1.7–3.1s (51..93f): Pattern interrupt — Dieter Rams portrait flash */}
      <Sequence from={51} durationInFrames={42}>
        <ArchivalPrint
          src="braun_v2/dieter_rams_portrait.jpg"
          label="THE SECRET ARCHITECT"
          year="1958"
          durationFrames={42}
          tiltDeg={1.6}
          zoomFrom={1.0}
          zoomTo={1.14}
          vertical
        />
      </Sequence>

      {/* 3.1–5.7s (93..171f): Vertical stacked SplitCompare */}
      <Sequence from={93} durationInFrames={78}>
        <SplitCompare
          header="CLEAN GLASS · ZERO CLUTTER"
          left={{ src: 'braun_v2/iphone_minimal_photo.jpg', title: 'iPHONE', year: '2007' }}
          right={{ src: 'braun_v2/ipod_classic_photo.png', title: 'iPOD', year: '2001' }}
          vertical
        />
      </Sequence>

      {/* 5.7–7.6s (171..228f): Contrast flash — 1950s cluttered wood radio */}
      <Sequence from={171} durationInFrames={57}>
        <ArchivalPrint
          src="braun_v2/radio_1950s_wood.jpg"
          label="BEFORE 1958"
          year="CHAOS"
          durationFrames={57}
          tiltDeg={-1.8}
          zoomFrom={1.02}
          zoomTo={1.15}
          vertical
        />
      </Sequence>

      {/* 7.6–11.3s (228..339f): Real Steve Jobs Archival Footage (vertical fill) */}
      <Sequence from={228} durationInFrames={111}>
        <HumanFootage
          src="braun_v2/steve_jobs_clip_120s_7s.mp4"
          durationFrames={111}
          captionStamp="SILICON VALLEY · ARCHIVE"
          warmGrade
          vertical
        />
      </Sequence>

      {/* 11.3–13.8s (339..414f): SCORE DROP -> Real 1958 Braun T3 Darkroom Print */}
      <Sequence from={339} durationInFrames={75}>
        <ArchivalPrint
          src="braun_v2/braun_t3_photo.jpg"
          label="BRAUN T3 RADIO"
          year="1958"
          durationFrames={75}
          tiltDeg={1.2}
          zoomFrom={1.0}
          zoomTo={1.14}
          highlightCircle={{ cx: 50, cy: 52, r: 26, triggerOffset: 10 }}
          vertical
        />
      </Sequence>

      {/* 13.8–16.0s (414..480f): Blender 5 Warm Tungsten 3D Diorama Reveal */}
      <Sequence from={414} durationInFrames={66}>
        <AbsoluteFill style={{ backgroundColor: p.charcoal }}>
          <OffthreadVideo
            src={staticFile('braun_v2/ACT_01_BEAT_004.mp4')}
            muted
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        </AbsoluteFill>
      </Sequence>

      {/* Instagram-Safe Active-Word Dopamine Captions */}
      <DopamineCaption words={REEL_WORDS} wordsPerGroup={3} fontFamily={DISPLAY} />

      {/* Unified Warm 35mm Film Finish */}
      <FilmFinish grainOpacity={0.05} vignetteStrength={0.44} warmth={0.07} />
    </AbsoluteFill>
  );
};
