import React from 'react';
import {
  AbsoluteFill,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { KineticWords, LightSweep, SpatialStage, WhipPanCurtain } from '../studio';

const VOID = '#06080D';
const CHROME = '#EEF2F7';
const ACID = '#C8FF2E';
const CYAN = '#00E5FF';
const VIOLET = '#A855F7';
const GLASS = 'rgba(16, 21, 32, 0.78)';
const GLASS_BORDER = 'rgba(226, 232, 240, 0.30)';
const FONT_DISPLAY = '"Segoe UI", Inter, Helvetica, Arial, sans-serif';
const FONT_MONO = '"Cascadia Mono", Consolas, "Courier New", monospace';
const SNAPPY = { damping: 14, stiffness: 220, mass: 0.72 };

// ---------- Y2K Abstract Liquid-Chrome & Wireframe Orbit Background ----------
const Y2KAbstractField: React.FC = () => {
  const frame = useCurrentFrame();
  const rot1 = frame * 0.55;
  const rot2 = -frame * 0.38;
  const orbX = Math.sin(frame * 0.03) * 110;
  const orbY = Math.cos(frame * 0.025) * 65;
  const gridShift = frame * 0.8;

  return (
    <AbsoluteFill style={{ backgroundColor: VOID, overflow: 'hidden' }}>
      <div
        style={{
          position: 'absolute',
          left: 180 + orbX,
          top: -140 + orbY,
          width: 820,
          height: 820,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(0, 229, 255, 0.22) 0%, rgba(168, 85, 247, 0.09) 45%, transparent 72%)',
          filter: 'blur(38px)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          right: 100 - orbX,
          bottom: -180 - orbY,
          width: 860,
          height: 860,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(200, 255, 46, 0.16) 0%, rgba(0, 229, 255, 0.06) 45%, transparent 72%)',
          filter: 'blur(42px)',
        }}
      />

      <svg width="1920" height="1080" style={{ position: 'absolute', inset: 0, opacity: 0.17 }}>
        <defs>
          <pattern id="y2kGrid2" width="80" height="80" patternUnits="userSpaceOnUse" patternTransform={`translate(${gridShift}, ${gridShift * 0.3})`}>
            <path d="M 80 0 L 0 0 0 80" fill="none" stroke={CYAN} strokeWidth="0.9" />
          </pattern>
        </defs>
        <rect width="1920" height="1080" fill="url(#y2kGrid2)" />
      </svg>

      <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0, opacity: 0.32 }}>
        <g transform={`translate(960, 540) rotate(${rot1})`}>
          <ellipse cx="0" cy="0" rx="700" ry="235" fill="none" stroke={CHROME} strokeWidth="1.6" strokeDasharray="16 10" />
          <circle cx="700" cy="0" r="9" fill={ACID} />
        </g>
        <g transform={`translate(960, 540) rotate(${rot2})`}>
          <ellipse cx="0" cy="0" rx="550" ry="390" fill="none" stroke={CYAN} strokeWidth="1.3" />
          <circle cx="-550" cy="0" r="8" fill={VIOLET} />
        </g>
      </svg>

      <div style={{ position: 'absolute', top: 36, left: 48, fontFamily: FONT_MONO, fontSize: 14, color: CHROME, opacity: 0.55, letterSpacing: '0.2em' }}>
        + AGY // VS.3.0
      </div>
      <div style={{ position: 'absolute', top: 36, right: 48, fontFamily: FONT_MONO, fontSize: 14, color: ACID, opacity: 0.78, letterSpacing: '0.2em' }}>
        [LOCAL_GPU // $0_API]
      </div>
    </AbsoluteFill>
  );
};

// ---------- Y2K 3D Angled Translucent Frosted-Chrome Window ----------
const ChromeWindow: React.FC<{
  title: string;
  tag: string;
  accent?: string;
  src: string;
  tiltY?: number;
  tiltX?: number;
  style?: React.CSSProperties;
}> = ({ title, tag, accent = CYAN, src, tiltY = 0, tiltX = 0, style }) => {
  return (
    <div
      style={{
        perspective: 1400,
        display: 'flex',
        ...style,
      }}
    >
      <div
        style={{
          width: '100%',
          height: '100%',
          backgroundColor: GLASS,
          border: `1.5px solid ${GLASS_BORDER}`,
          borderRadius: 22,
          overflow: 'hidden',
          boxShadow: '0 36px 90px rgba(0, 0, 0, 0.78), inset 0 1px 0 rgba(255,255,255,0.30)',
          display: 'flex',
          flexDirection: 'column',
          transform: `rotateY(${tiltY}deg) rotateX(${tiltX}deg)`,
          transformStyle: 'preserve-3d',
        }}
      >
        <div
          style={{
            height: 42,
            padding: '0 18px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderBottom: `1px solid ${GLASS_BORDER}`,
            background: 'linear-gradient(90deg, rgba(255,255,255,0.14) 0%, rgba(255,255,255,0.03) 100%)',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 10, height: 10, borderRadius: '50%', backgroundColor: accent }} />
            <span style={{ fontFamily: FONT_MONO, fontSize: 14, fontWeight: 700, color: CHROME, letterSpacing: '0.14em' }}>
              {title}
            </span>
          </div>
          <span style={{ fontFamily: FONT_MONO, fontSize: 13, fontWeight: 700, color: accent, letterSpacing: '0.12em' }}>
            {tag}
          </span>
        </div>
        <div style={{ flex: 1, position: 'relative', overflow: 'hidden', backgroundColor: '#000' }}>
          <OffthreadVideo src={staticFile(src)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          <LightSweep periodFrames={72} opacity={0.14} />
        </div>
      </div>
    </div>
  );
};

// ==================== BEAT 1 (0..168 / 0.0-5.6s): LIVE 4K CGI IMMEDIATELY IN FRAME 1! ====================
const Beat1HookLive: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const zoomBg = interpolate(frame, [0, 168], [1.04, 1.14]);
  const badgeIn = spring({ frame: Math.max(0, frame - 68), fps, config: SNAPPY });

  return (
    <SpatialStage durationFrames={168} tiltYFrom={-2.6} tiltYTo={2.2}>
      {/* Live 4K Procedural Hardware CGI playing behind kinetic headline from frame 0! */}
      <AbsoluteFill style={{ opacity: 0.42, transform: `scale(${zoomBg})` }}>
        <OffthreadVideo src={staticFile('linkedin_y2k/clip_iphone.mp4')} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse at 50% 50%, rgba(6,8,13,0.35) 0%, rgba(6,8,13,0.90) 100%)',
        }}
      />

      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', padding: '0 120px' }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 18, letterSpacing: '0.32em', color: CYAN, marginBottom: 20 }}>
            LOCAL-FIRST CINEMA ENGINE
          </div>
          <KineticWords
            text="End AI Video Slop."
            startFrame={2}
            staggerFrames={6}
            accentWord="Slop."
            accentColor={ACID}
            style={{ fontFamily: FONT_DISPLAY, fontSize: 108, fontWeight: 900, color: CHROME, letterSpacing: '-0.03em' }}
          />
          <div
            style={{
              display: 'inline-block',
              marginTop: 34,
              padding: '16px 34px',
              borderRadius: 99,
              backgroundColor: GLASS,
              border: `1.5px solid ${ACID}`,
              fontFamily: FONT_MONO,
              fontSize: 22,
              fontWeight: 800,
              color: ACID,
              letterSpacing: '0.14em',
              opacity: badgeIn,
              transform: `scale(${interpolate(badgeIn, [0, 1], [0.88, 1])})`,
            }}
          >
            DETERMINISTIC GEOMETRY · ZERO DRIFT
          </div>
        </div>
      </AbsoluteFill>
    </SpatialStage>
  );
};

// ==================== BEAT 2 (168..354 / 5.6-11.8s): ANTIGRAVITY STUDIO + LIVE AETHER CGI ====================
const Beat2Identity: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const winIn = spring({ frame: Math.max(0, frame - 12), fps, config: SNAPPY });
  const statIn = spring({ frame: Math.max(0, frame - 76), fps, config: SNAPPY });
  const tilt = interpolate(frame, [0, 186], [7, -4]);

  return (
    <SpatialStage durationFrames={186} tiltYFrom={2.4} tiltYTo={-2.0}>
      <AbsoluteFill style={{ padding: '82px 90px', flexDirection: 'row', alignItems: 'center', gap: 48 }}>
        {/* Left: Crisp Non-Verbatim Spec Callout */}
        <div style={{ flex: 0.92 }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 17, letterSpacing: '0.28em', color: ACID, marginBottom: 16 }}>
            ANTIGRAVITY VIDEO STUDIO v3.0
          </div>
          <div style={{ fontFamily: FONT_DISPLAY, fontSize: 74, fontWeight: 900, color: CHROME, lineHeight: 1.04, letterSpacing: '-0.03em' }}>
            1 Laptop GPU.
            <br />
            <span style={{ color: CYAN }}>$0 Cloud APIs.</span>
          </div>
          <div
            style={{
              marginTop: 34,
              padding: '24px 28px',
              borderRadius: 18,
              backgroundColor: GLASS,
              border: `1.5px solid ${GLASS_BORDER}`,
              fontFamily: FONT_MONO,
              fontSize: 21,
              color: CHROME,
              opacity: statIn,
              transform: `translateY(${interpolate(statIn, [0, 1], [24, 0])}px)`,
              display: 'flex',
              flexDirection: 'column',
              gap: 10,
            }}
          >
            <div>▸ RTX 5060 · 48 SPP OPTIX</div>
            <div style={{ color: ACID }}>▸ FOSS BLENDER + REMOTION + VULKAN</div>
          </div>
        </div>

        {/* Right: 3D Angled Live Aether-01 4K Commercial Clip */}
        <ChromeWindow
          title="AETHER_01_PROCEDURAL.MP4"
          tag="LIVE 4K OPTIX"
          accent={ACID}
          src="linkedin_y2k/clip_aether.mp4"
          tiltY={tilt}
          tiltX={2}
          style={{
            flex: 1.15,
            height: 670,
            opacity: winIn,
            transform: `translateX(${interpolate(winIn, [0, 1], [60, 0])}px)`,
          }}
        />
      </AbsoluteFill>
    </SpatialStage>
  );
};

// ==================== BEAT 3 (354..540 / 11.8-18.0s): DUAL 3D LIVE 4K ENGINE WINDOWS ====================
const Beat3EngineLive: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const w1 = spring({ frame: Math.max(0, frame - 8), fps, config: SNAPPY });
  const w2 = spring({ frame: Math.max(0, frame - 42), fps, config: SNAPPY });
  const tiltL = interpolate(frame, [0, 186], [8, 2]);
  const tiltR = interpolate(frame, [0, 186], [-8, -2]);

  return (
    <SpatialStage durationFrames={186} tiltYFrom={-2.2} tiltYTo={2.2}>
      <AbsoluteFill style={{ padding: '74px 90px', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
          <div>
            <div style={{ fontFamily: FONT_MONO, fontSize: 16, letterSpacing: '0.26em', color: CYAN }}>
              STAGE 02 // DETERMINISTIC RENDERING
            </div>
            <div style={{ fontFamily: FONT_DISPLAY, fontSize: 52, fontWeight: 900, color: CHROME, marginTop: 6 }}>
              Raytraced 3D + <span style={{ color: ACID }}>Vulkan 4K Upscale</span>
            </div>
          </div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 20, color: ACID, fontWeight: 800 }}>
            15–25s FSRCNNX + CAS
          </div>
        </div>

        <div style={{ display: 'flex', gap: 38, height: 680, alignItems: 'center' }}>
          <ChromeWindow
            title="IPHONE_15_PRO_TITANIUM.MP4"
            tag="CYCLES OPTIX"
            accent={CYAN}
            src="linkedin_y2k/clip_iphone.mp4"
            tiltY={tiltL}
            tiltX={2}
            style={{
              flex: 1,
              height: 620,
              opacity: w1,
              transform: `translateY(${interpolate(w1, [0, 1], [44, 0])}px)`,
            }}
          />
          <ChromeWindow
            title="AETHER_01_4K_FINAL.MP4"
            tag="10-SHADER PBR"
            accent={ACID}
            src="linkedin_y2k/clip_aether.mp4"
            tiltY={tiltR}
            tiltX={2}
            style={{
              flex: 1,
              height: 620,
              opacity: w2,
              transform: `translateY(${interpolate(w2, [0, 1], [44, 0])}px)`,
            }}
          />
        </div>
      </AbsoluteFill>
    </SpatialStage>
  );
};

// ==================== BEAT 4 (540..666 / 18.0-22.2s): CRITIC + EARSHOT (MOBILE-READABLE!) ====================
const Beat4Critic: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: SNAPPY });
  const tilt = interpolate(frame, [0, 126], [6, -2]);

  return (
    <SpatialStage durationFrames={126} tiltYFrom={2.0} tiltYTo={-1.8}>
      <AbsoluteFill style={{ padding: '74px 90px', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
          <div>
            <div style={{ fontFamily: FONT_MONO, fontSize: 16, letterSpacing: '0.26em', color: VIOLET }}>
              STAGE 03 // CLOSED-LOOP QUALITY GATE
            </div>
            <div style={{ fontFamily: FONT_DISPLAY, fontSize: 52, fontWeight: 900, color: CHROME, marginTop: 6 }}>
              Independent Critic + <span style={{ color: ACID }}>Earshot</span>
            </div>
          </div>
          <div
            style={{
              padding: '10px 26px',
              borderRadius: 99,
              border: `2px solid ${ACID}`,
              backgroundColor: 'rgba(200, 255, 46, 0.16)',
              fontFamily: FONT_MONO,
              fontSize: 20,
              fontWeight: 800,
              color: ACID,
            }}
          >
            8.4 / 10 PASS ✓
          </div>
        </div>

        <div style={{ display: 'flex', gap: 36, height: 670, opacity: enter, alignItems: 'center' }}>
          <ChromeWindow
            title="APOLLO_13_DOC_1080P.MP4"
            tag="6M 28S · YOUTUBE"
            accent={ACID}
            src="linkedin_y2k/clip_apollo.mp4"
            tiltY={tilt}
            style={{ flex: 1.35, height: 640 }}
          />
          <div
            style={{
              flex: 0.85,
              height: 640,
              backgroundColor: GLASS,
              border: `1.5px solid ${GLASS_BORDER}`,
              borderRadius: 22,
              padding: '44px 36px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}
          >
            <div style={{ fontFamily: FONT_MONO, fontSize: 18, color: CYAN, letterSpacing: '0.2em', fontWeight: 700 }}>
              AUTOMATED AUDIT
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 28 }}>
              <div>
                <div style={{ fontFamily: FONT_DISPLAY, fontSize: 34, fontWeight: 900, color: CHROME }}>✓ Full MP4 Review</div>
                <div style={{ fontFamily: FONT_MONO, fontSize: 18, color: ACID, marginTop: 4 }}>Cuts + Transitions Verified</div>
              </div>
              <div>
                <div style={{ fontFamily: FONT_DISPLAY, fontSize: 34, fontWeight: 900, color: CHROME }}>✓ -14.1 LUFS</div>
                <div style={{ fontFamily: FONT_MONO, fontSize: 18, color: CYAN, marginTop: 4 }}>0 Clips · -1.1 dBTP</div>
              </div>
              <div>
                <div style={{ fontFamily: FONT_DISPLAY, fontSize: 34, fontWeight: 900, color: ACID }}>✓ 6.7 → 8.4 Auto-Fix</div>
                <div style={{ fontFamily: FONT_MONO, fontSize: 18, color: CHROME, marginTop: 4 }}>Zero Slop Shipped</div>
              </div>
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </SpatialStage>
  );
};

// ==================== BEAT 5 (666..774 / 22.2-25.8s): 3.6s DUAL-FORMAT PRODUCTIONS ====================
const Beat5Productions: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: SNAPPY });
  const tiltL = interpolate(frame, [0, 108], [6, -2]);
  const tiltR = interpolate(frame, [0, 108], [-8, 2]);

  return (
    <SpatialStage durationFrames={108} tiltYFrom={-1.8} tiltYTo={2.0}>
      <AbsoluteFill style={{ padding: '74px 90px', justifyContent: 'space-between' }}>
        <div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 16, letterSpacing: '0.26em', color: ACID }}>
            5 REAL PRODUCTIONS // MIT OPEN SOURCE
          </div>
          <div style={{ fontFamily: FONT_DISPLAY, fontSize: 52, fontWeight: 900, color: CHROME, marginTop: 6 }}>
            16:9 Documentaries. 9:16 Viral Reels.
          </div>
        </div>

        <div style={{ display: 'flex', gap: 40, height: 670, alignItems: 'center', opacity: enter }}>
          <ChromeWindow
            title="BRAUN_DIETER_RAMS_DOC.MP4"
            tag="16:9 EDITORIAL"
            accent={CYAN}
            src="linkedin_y2k/clip_braun.mp4"
            tiltY={tiltL}
            style={{ flex: 1, height: 630 }}
          />
          <ChromeWindow
            title="DUOLINGO_COLLATERAL_REEL.MP4"
            tag="9:16 IG PARODY"
            accent={ACID}
            src="linkedin_y2k/clip_duolingo.mp4"
            tiltY={tiltR}
            style={{ width: 380, height: 650 }}
          />
        </div>
      </AbsoluteFill>
    </SpatialStage>
  );
};

// ==================== BEAT 6 (774..870 / 25.8-29.0s): BUILD SOMETHING HUMAN + CONTINUOUS PUSH ====================
const Beat6CTA: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const boxIn = spring({ frame: Math.max(0, frame - 12), fps, config: SNAPPY });
  const push = interpolate(frame, [0, 96], [1.0, 1.07]);

  return (
    <SpatialStage durationFrames={96} tiltYFrom={1.8} tiltYTo={-1.2} zoomFrom={1.0} zoomTo={1.06}>
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', padding: '0 100px', transform: `scale(${push})` }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 19, letterSpacing: '0.30em', color: ACID, marginBottom: 20 }}>
            MIT LICENSE · PLUGIN · CRAFT BIBLE · 5 EXAMPLES
          </div>
          <KineticWords
            text="Build something human."
            startFrame={2}
            staggerFrames={6}
            accentWord="human."
            accentColor={CYAN}
            style={{ fontFamily: FONT_DISPLAY, fontSize: 106, fontWeight: 900, color: CHROME, letterSpacing: '-0.03em' }}
          />
          <div
            style={{
              display: 'inline-block',
              marginTop: 44,
              padding: '22px 46px',
              borderRadius: 99,
              backgroundColor: GLASS,
              border: `2px solid ${ACID}`,
              fontFamily: FONT_MONO,
              fontSize: 30,
              fontWeight: 800,
              color: CHROME,
              opacity: boxIn,
              transform: `scale(${interpolate(boxIn, [0, 1], [0.9, 1])})`,
              boxShadow: '0 0 55px rgba(200, 255, 46, 0.25)',
              position: 'relative',
              overflow: 'hidden',
            }}
          >
            <LightSweep periodFrames={48} opacity={0.22} />
            github.com/aminewe898/antigravity-video-studio
          </div>
        </div>
      </AbsoluteFill>
    </SpatialStage>
  );
};

// ==================== MASTER 16:9 Y2K LINKEDIN LAUNCH v2 (870 FRAMES / 29.0s @ 30fps) ====================
export const LinkedInY2KLaunch: React.FC = () => {
  const cuts = [168, 354, 540, 666, 774];
  return (
    <AbsoluteFill style={{ backgroundColor: VOID }}>
      <Y2KAbstractField />
      <Sequence from={0} durationInFrames={168}>
        <Beat1HookLive />
      </Sequence>
      <Sequence from={168} durationInFrames={186}>
        <Beat2Identity />
      </Sequence>
      <Sequence from={354} durationInFrames={186}>
        <Beat3EngineLive />
      </Sequence>
      <Sequence from={540} durationInFrames={126}>
        <Beat4Critic />
      </Sequence>
      <Sequence from={666} durationInFrames={108}>
        <Beat5Productions />
      </Sequence>
      <Sequence from={774} durationInFrames={96}>
        <Beat6CTA />
      </Sequence>
      <WhipPanCurtain cuts={cuts} halfWidth={5} color="#06080D" />
    </AbsoluteFill>
  );
};
