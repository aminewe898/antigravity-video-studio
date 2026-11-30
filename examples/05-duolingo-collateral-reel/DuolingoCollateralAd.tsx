import React from 'react';
import {
  AbsoluteFill,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

// Official Duolingo Brand Design System Tokens (design.duolingo.com)
const FEATHER_GREEN = '#58CC02';
const DEEP_GREEN = '#46A302';
const SUPER_NAVY = '#100F3E';
const SNOW = '#FFFFFF';
const POLAR = '#F7F7F7';
const SWAN = '#E5E5E5';
const EEL = '#4B4B4B';
const WOLF = '#777777';
const MACAW = '#1CB0F6';
const BEE = '#FFC800';
const FOX = '#FF9600';
const CARDINAL = '#FF4B4B';
const CARDINAL_DARK = '#EA2B2B';

const FONT_DISPLAY = '"Arial Rounded MT Bold", "Segoe UI", "Trebuchet MS", Inter, sans-serif';
const FONT_UI = '"Segoe UI", Inter, Helvetica, Arial, sans-serif';
const FONT_MONO = '"Cascadia Mono", Consolas, monospace';

const SNAPPY = { damping: 14, stiffness: 220, mass: 0.72 };
const BOUNCY = { damping: 11, stiffness: 195, mass: 0.68 };

// ==================== BEAT 1 (0..78): SINCERE CORPORATE KEYNOTE ====================
const Beat1CorporateHook: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const logoIn = spring({ frame, fps, config: BOUNCY });
  const h1In = spring({ frame: Math.max(0, frame - 10), fps, config: SNAPPY });
  const subIn = spring({ frame: Math.max(0, frame - 26), fps, config: SNAPPY });
  const floatY = Math.sin(frame * 0.14) * 7;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: SNOW,
        alignItems: 'center',
        justifyContent: 'center',
        padding: '215px 100px 335px 80px',
      }}
    >
      {/* Real Official Duolingo Wordmark + Mascot Lockup */}
      <Img
        src={staticFile('duolingo_official/duolingo_wordmark_green.svg')}
        style={{
          width: 470,
          marginBottom: 64,
          opacity: logoIn,
          transform: `scale(${logoIn}) translateY(${floatY}px)`,
        }}
      />

      <div
        style={{
          fontFamily: FONT_DISPLAY,
          fontSize: 74,
          fontWeight: 900,
          color: EEL,
          textAlign: 'center',
          lineHeight: 1.06,
          letterSpacing: '-0.02em',
          transform: `translateY(${interpolate(h1In, [0, 1], [36, 0])}px)`,
          opacity: h1In,
        }}
      >
        notifications aren’t working.
      </div>

      <div
        style={{
          marginTop: 28,
          fontFamily: FONT_UI,
          fontSize: 34,
          fontWeight: 700,
          color: WOLF,
          textAlign: 'center',
          opacity: subIn,
          transform: `translateY(${interpolate(subIn, [0, 1], [20, 0])}px)`,
        }}
      >
        so we upgraded our motivation engine.
      </div>
    </AbsoluteFill>
  );
};

// ==================== BEAT 2 (78..156): SUPER-STYLE PRODUCT LAUNCH (DUOLINGO COLLATERAL™) ====================
const Beat2ProductReveal: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: BOUNCY });
  const pillIn = spring({ frame: Math.max(0, frame - 14), fps, config: SNAPPY });
  const subIn = spring({ frame: Math.max(0, frame - 24), fps, config: SNAPPY });
  const glow = 0.75 + 0.25 * Math.sin(frame * 0.2);

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at 50% 34%, #232075 0%, ${SUPER_NAVY} 62%, #080724 100%)`,
        alignItems: 'center',
        justifyContent: 'center',
        padding: '215px 100px 335px 80px',
      }}
    >
      {/* Official White Duolingo Wordmark */}
      <Img
        src={staticFile('duolingo_official/duolingo_wordmark_white.svg')}
        style={{
          width: 280,
          marginBottom: 34,
          opacity: enter,
        }}
      />

      {/* Super-style iridescent badge */}
      <div
        style={{
          background: `linear-gradient(90deg, ${FEATHER_GREEN}, ${MACAW})`,
          color: SUPER_NAVY,
          fontFamily: FONT_MONO,
          fontSize: 22,
          fontWeight: 900,
          letterSpacing: '0.18em',
          padding: '12px 28px',
          borderRadius: 99,
          marginBottom: 34,
          transform: `scale(${pillIn})`,
          boxShadow: `0 0 36px rgba(88, 204, 2, ${glow * 0.45})`,
        }}
      >
        NEW TIER · $0.00/MO (MANDATORY)
      </div>

      <div
        style={{
          fontFamily: FONT_DISPLAY,
          fontSize: 92,
          fontWeight: 900,
          color: SNOW,
          textAlign: 'center',
          lineHeight: 1.0,
          letterSpacing: '-0.02em',
          transform: `scale(${enter})`,
        }}
      >
        duolingo
        <br />
        <span style={{ color: FEATHER_GREEN }}>collateral™</span>
      </div>

      <div
        style={{
          marginTop: 38,
          fontFamily: FONT_UI,
          fontSize: 36,
          fontWeight: 700,
          color: '#D7DAFF',
          textAlign: 'center',
          opacity: subIn,
          transform: `translateY(${interpolate(subIn, [0, 1], [24, 0])}px)`,
        }}
      >
        Link your life. Protect your streak.
      </div>
    </AbsoluteFill>
  );
};

// ==================== BEAT 3 (156..282): ESCALATING ABSURD SETTINGS TOGGLES ====================
const Beat3Settings: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Toggles flick ON at local frames 18, 40, 62, 85 (= global 174, 196, 218, 241)
  const items = [
    { icon: '📶', label: 'Cancel home Wi-Fi', desc: 'Router disabled at 11:59 PM', at: 18, color: FEATHER_GREEN },
    { icon: '🏦', label: 'Freeze checking account', desc: 'No coffee until you conjugate', at: 40, color: FEATHER_GREEN },
    { icon: '💬', label: 'Text your ex “I miss u”', desc: 'Sent in your target language', at: 62, color: FOX },
    { icon: '✈️', label: 'Reroute Uber to Madrid', desc: 'Immediate cultural immersion', at: 85, color: CARDINAL },
  ];

  const dangerHit = frame >= 85;
  const shake = dangerHit && frame < 99 ? Math.sin(frame * 2.5) * (99 - frame) * 1.15 : 0;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: POLAR,
        alignItems: 'center',
        justifyContent: 'center',
        padding: '210px 96px 330px 76px',
        transform: `translateX(${shake}px)`,
      }}
    >
      {/* Top Duolingo Settings Header */}
      <div style={{ width: '100%', display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 28 }}>
        <div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 20, fontWeight: 800, color: WOLF, letterSpacing: '0.16em' }}>
            STREAK PROTECTION
          </div>
          <div style={{ fontFamily: FONT_DISPLAY, fontSize: 50, fontWeight: 900, color: EEL, lineHeight: 1.08 }}>
            choose your stakes
          </div>
        </div>
        <Img
          src={staticFile('duolingo_official/duo_official_icon.png')}
          style={{
            width: 108,
            height: 108,
            borderRadius: 26,
            objectFit: 'cover',
            border: dangerHit ? `4px solid ${CARDINAL}` : `3px solid ${SWAN}`,
            boxShadow: dangerHit ? `0 0 28px ${CARDINAL}` : '0 6px 16px rgba(0,0,0,0.12)',
          }}
        />
      </div>

      {/* Tactile Duolingo Toggle Cards */}
      <div style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: 20 }}>
        {items.map((item) => {
          const on = frame >= item.at;
          const p = on ? spring({ frame: frame - item.at, fps, config: BOUNCY }) : 0;
          const knobX = interpolate(p, [0, 1], [6, 48]);
          return (
            <div
              key={item.label}
              style={{
                backgroundColor: SNOW,
                border: `3px solid ${on ? item.color : SWAN}`,
                borderBottom: `8px solid ${on ? item.color : '#D5D5D5'}`,
                borderRadius: 26,
                padding: '24px 28px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: 20,
                transform: `scale(${on ? interpolate(p, [0, 0.5, 1], [1, 1.03, 1]) : 1})`,
              }}
            >
              <div style={{ flex: 1 }}>
                <div style={{ fontFamily: FONT_DISPLAY, fontSize: 32, fontWeight: 900, color: EEL }}>
                  {item.icon} {item.label}
                </div>
                <div style={{ fontFamily: FONT_UI, fontSize: 23, fontWeight: 600, color: WOLF, marginTop: 4 }}>
                  {item.desc}
                </div>
              </div>
              {/* iOS / Duolingo Toggle Switch */}
              <div
                style={{
                  width: 96,
                  height: 52,
                  borderRadius: 99,
                  backgroundColor: on ? item.color : SWAN,
                  position: 'relative',
                  flexShrink: 0,
                }}
              >
                <div
                  style={{
                    position: 'absolute',
                    top: 6,
                    left: knobX,
                    width: 40,
                    height: 40,
                    borderRadius: '50%',
                    backgroundColor: SNOW,
                    boxShadow: '0 3px 8px rgba(0,0,0,0.2)',
                  }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ==================== BEAT 4 (282..402): 11:59 PM DEPLOYING COLLATERAL (CAMERA PUSH-IN + IMPACT ARRIVALS!) ====================
const Beat4Chaos: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Continuous subtle dramatic camera push-in across Beat 4
  const pushScale = interpolate(frame, [0, 120], [1.0, 1.075], { extrapolateRight: 'clamp' });

  // Impact micro-shakes at beat entry (0) and each notification arrival (20, 45, 70)
  let shakeX = 0;
  let shakeY = 0;
  for (const hit of [0, 20, 45, 70]) {
    const dt = frame - hit;
    if (dt >= 0 && dt < 10) {
      const mag = (10 - dt) * (hit === 0 ? 1.15 : 0.75);
      shakeX += Math.sin(dt * 2.8) * mag;
      shakeY += Math.cos(dt * 3.1) * mag * 0.45;
    }
  }

  // Notifications slam in at local frames 20, 45, 70 (= global 302, 327, 352)
  const notifs = [
    {
      app: 'MESSAGES · EX (NOW)',
      msg: '“wait why did you text me ‘mi amor’??”',
      accent: FOX,
      at: 20,
    },
    {
      app: 'UBER · DRIVER ARRIVED',
      msg: 'Destination updated: Madrid Airport (4,120 mi)',
      accent: MACAW,
      at: 45,
    },
    {
      app: 'CHASE BANK · WIRE ALERT',
      msg: '$400.00 transferred to “Duo’s Owl Sanctuary”',
      accent: CARDINAL,
      at: 70,
    },
  ];

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0E0B1A',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '205px 96px 325px 76px',
        transform: `scale(${pushScale}) translate(${shakeX}px, ${shakeY}px)`,
      }}
    >
      <div
        style={{
          width: '100%',
          backgroundColor: '#19152B',
          borderRadius: 48,
          border: `5px solid ${CARDINAL}`,
          padding: '38px 34px 44px 34px',
          boxShadow: '0 30px 90px rgba(255, 75, 75, 0.28)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 24 }}>
          <div>
            <div
              style={{
                display: 'inline-block',
                backgroundColor: CARDINAL,
                color: SNOW,
                fontFamily: FONT_MONO,
                fontSize: 19,
                fontWeight: 900,
                letterSpacing: '0.16em',
                padding: '7px 16px',
                borderRadius: 99,
                marginBottom: 10,
              }}
            >
              STREAK LOST · DEPLOYING COLLATERAL
            </div>
            <div style={{ fontFamily: FONT_DISPLAY, fontSize: 96, fontWeight: 900, color: SNOW, lineHeight: 0.95 }}>
              11:59
            </div>
          </div>
          {/* Official Unhinged Lightning-Eyes Duo App Icon! */}
          <Img
            src={staticFile('duolingo_official/duo_official_icon.png')}
            style={{
              width: 140,
              height: 140,
              borderRadius: 32,
              border: `4px solid ${BEE}`,
              boxShadow: `0 0 36px rgba(255, 200, 0, 0.55)`,
            }}
          />
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          {notifs.map((n) => {
            const local = frame - n.at;
            const p = local >= 0 ? spring({ frame: local, fps, config: BOUNCY }) : 0;
            const flash = local >= 0 && local < 12 ? interpolate(local, [0, 12], [0.42, 0.08]) : 0.08;
            return (
              <div
                key={n.app}
                style={{
                  backgroundColor: `rgba(255, 255, 255, ${flash})`,
                  borderLeft: `10px solid ${n.accent}`,
                  borderRadius: 22,
                  padding: '22px 24px',
                  transform: `translateY(${interpolate(p, [0, 1], [-46, 0])}px) scale(${interpolate(p, [0, 1], [0.88, 1])})`,
                  opacity: p,
                  boxShadow: local >= 0 && local < 14 ? `0 0 28px ${n.accent}` : 'none',
                }}
              >
                <div style={{ fontFamily: FONT_MONO, fontSize: 19, fontWeight: 800, color: n.accent, letterSpacing: '0.12em' }}>
                  {n.app}
                </div>
                <div style={{ fontFamily: FONT_UI, fontSize: 28, fontWeight: 800, color: SNOW, marginTop: 6, lineHeight: 1.2 }}>
                  {n.msg}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ==================== BEAT 5 (402..522): 3 RAPID-FIRE SATIRICAL REVIEWS (40f EACH!) ====================
const Beat5Reviews: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const reviews = [
    {
      quote: '“I haven’t seen my family in 6 days, but my French pronunciation is immaculate.”',
      author: '— Marcus, 28 · 412-day streak',
      tag: '📍 CURRENTLY IN MADRID',
      color: CARDINAL,
    },
    {
      quote: '“Duo texted my ex ‘te extraño’ and now we’re engaged. Great for my subjunctive.”',
      author: '— Chloe, 24 · 612-day streak',
      tag: '💍 ENGAGED VIA AUTO-COLLATERAL',
      color: FOX,
    },
    {
      quote: '“My checking account is at $0.04, but I can order croissants with zero hesitation.”',
      author: '— Devon, 31 · 290-day streak',
      tag: '🥐 OWL SANCTUARY DONOR',
      color: MACAW,
    },
  ];

  const idx = Math.min(2, Math.floor(frame / 40));
  const local = frame - idx * 40;
  const r = reviews[idx];
  const cardIn = spring({ frame: local, fps, config: BOUNCY });
  const slideX = interpolate(cardIn, [0, 1], [idx % 2 === 0 ? 70 : -70, 0]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: SNOW,
        alignItems: 'center',
        justifyContent: 'center',
        padding: '215px 96px 335px 76px',
      }}
    >
      <div
        style={{
          fontFamily: FONT_MONO,
          fontSize: 21,
          fontWeight: 900,
          letterSpacing: '0.18em',
          color: FEATHER_GREEN,
          marginBottom: 14,
          textAlign: 'center',
        }}
      >
        100% VOLUNTARY REVIEWS · SATIRE
      </div>

      {/* Progress dots (1 / 2 / 3) */}
      <div style={{ display: 'flex', gap: 12, marginBottom: 26 }}>
        {[0, 1, 2].map((d) => (
          <div
            key={d}
            style={{
              width: d === idx ? 36 : 12,
              height: 12,
              borderRadius: 99,
              backgroundColor: d === idx ? FEATHER_GREEN : SWAN,
            }}
          />
        ))}
      </div>

      <div
        style={{
          width: '100%',
          backgroundColor: POLAR,
          border: `3px solid ${SWAN}`,
          borderBottom: `10px solid #D4D4D4`,
          borderRadius: 34,
          padding: '46px 42px',
          transform: `translateX(${slideX}px) scale(${interpolate(cardIn, [0, 1], [0.92, 1])})`,
          opacity: cardIn,
          textAlign: 'center',
        }}
      >
        <div style={{ fontSize: 52, color: BEE, letterSpacing: '0.12em', marginBottom: 22 }}>★★★★★</div>
        <div
          style={{
            fontFamily: FONT_DISPLAY,
            fontSize: 44,
            fontWeight: 900,
            color: EEL,
            lineHeight: 1.18,
          }}
        >
          {r.quote}
        </div>
        <div
          style={{
            marginTop: 32,
            fontFamily: FONT_UI,
            fontSize: 26,
            fontWeight: 800,
            color: WOLF,
          }}
        >
          {r.author}
        </div>
        <div
          style={{
            marginTop: 10,
            fontFamily: FONT_MONO,
            fontSize: 21,
            fontWeight: 800,
            color: r.color,
          }}
        >
          {r.tag}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ==================== BEAT 6 (522..624): OFFICIAL FEATHER GREEN END CARD + PARODY DISCLOSURE ====================
const Beat6Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: BOUNCY });
  const btn = spring({ frame: Math.max(0, frame - 14), fps, config: SNAPPY });
  const floatY = Math.sin(frame * 0.14) * 6;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: FEATHER_GREEN,
        alignItems: 'center',
        justifyContent: 'center',
        padding: '215px 96px 335px 76px',
      }}
    >
      {/* Real Official White Duolingo Owl + Wordmark Lockup */}
      <Img
        src={staticFile('duolingo_official/duolingo_wordmark_white.svg')}
        style={{
          width: 490,
          marginBottom: 52,
          opacity: pop,
          transform: `scale(${pop}) translateY(${floatY}px)`,
        }}
      />

      <div
        style={{
          fontFamily: FONT_DISPLAY,
          fontSize: 92,
          fontWeight: 900,
          color: SNOW,
          textAlign: 'center',
          lineHeight: 0.98,
          textShadow: `0 8px 0 ${DEEP_GREEN}`,
          transform: `scale(${pop})`,
        }}
      >
        spanish
        <br />
        or vanish.
      </div>

      {/* Official Duolingo 3D Tactile CTA Button */}
      <div
        style={{
          marginTop: 42,
          backgroundColor: SNOW,
          borderBottom: `9px solid ${DEEP_GREEN}`,
          borderRadius: 24,
          padding: '22px 44px',
          fontFamily: FONT_DISPLAY,
          fontSize: 30,
          fontWeight: 900,
          color: DEEP_GREEN,
          letterSpacing: '0.04em',
          transform: `translateY(${interpolate(btn, [0, 1], [24, 0])}px)`,
          opacity: btn,
        }}
      >
        ACCEPT TERMS (NO OPT-OUT)
      </div>

      <div
        style={{
          marginTop: 28,
          fontFamily: FONT_UI,
          fontSize: 20,
          fontWeight: 700,
          color: '#E9FFD8',
          textAlign: 'center',
          lineHeight: 1.38,
          maxWidth: 800,
          opacity: btn,
        }}
      >
        UNOFFICIAL PARODY · NOT AFFILIATED WITH DUOLINGO.
        <br />
        No Ubers were rerouted to Madrid and no exes were texted.
      </div>
    </AbsoluteFill>
  );
};

// ==================== MASTER 9:16 REEL (1080x1920, 30fps, 624 frames = 20.8s) ====================
export const DuolingoCollateralAd: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: SNOW }}>
      <Sequence from={0} durationInFrames={78}>
        <Beat1CorporateHook />
      </Sequence>
      <Sequence from={78} durationInFrames={78}>
        <Beat2ProductReveal />
      </Sequence>
      <Sequence from={156} durationInFrames={126}>
        <Beat3Settings />
      </Sequence>
      <Sequence from={282} durationInFrames={120}>
        <Beat4Chaos />
      </Sequence>
      <Sequence from={402} durationInFrames={120}>
        <Beat5Reviews />
      </Sequence>
      <Sequence from={522} durationInFrames={102}>
        <Beat6Outro />
      </Sequence>
    </AbsoluteFill>
  );
};
