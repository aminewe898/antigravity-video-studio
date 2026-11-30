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
import {
  ArchivalPrint,
  FilmFinish,
  HUMAN_PALETTES,
  HumanFootage,
  ORGANIC_SPRING,
  SplitCompare,
} from '../studio';

const P = HUMAN_PALETTES.kodak_archive;
const FONT_DISPLAY = 'Georgia, "Times New Roman", serif';
const FONT_SANS = '"Segoe UI", Inter, Helvetica, Arial, sans-serif';
const FONT_MONO = '"Cascadia Mono", Consolas, "Courier New", monospace';

// ---------- Helper: Smooth Warm Dip-to-Dark Transition Curtain ----------
const DipCurtain: React.FC<{ cuts: number[]; halfWidth?: number }> = ({ cuts, halfWidth = 7 }) => {
  const frame = useCurrentFrame();
  let maxOp = 0;
  for (const c of cuts) {
    const dist = Math.abs(frame - c);
    if (dist < halfWidth) {
      const op = interpolate(dist, [0, halfWidth], [0.95, 0], { extrapolateRight: 'clamp' });
      if (op > maxOp) maxOp = op;
    }
  }
  if (maxOp <= 0.005) return null;
  return <AbsoluteFill style={{ backgroundColor: '#100C09', opacity: maxOp, pointerEvents: 'none' }} />;
};

// ---------- Helper: Full-Bleed 16:9 Archival Photo (Breaks Polaroid Monotony!) ----------
const FullBleedPhoto: React.FC<{
  src: string;
  label: string;
  sublabel?: string;
  year?: string;
  durationFrames: number;
  zoomFrom?: number;
  zoomTo?: number;
  panX?: number;
  panY?: number;
  highlightCircle?: { cx: number; cy: number; r: number; triggerOffset?: number };
}> = ({
  src,
  label,
  sublabel,
  year,
  durationFrames,
  zoomFrom = 1.04,
  zoomTo = 1.15,
  panX = -18,
  panY = -10,
  highlightCircle,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: ORGANIC_SPRING });
  const prog = interpolate(frame, [0, Math.max(1, durationFrames)], [0, 1], { extrapolateRight: 'clamp' });
  const scale = interpolate(prog, [0, 1], [zoomFrom, zoomTo]);
  const tx = interpolate(prog, [0, 1], [0, panX]);
  const ty = interpolate(prog, [0, 1], [0, panY]);

  const circleLen = highlightCircle ? 2 * Math.PI * highlightCircle.r : 0;
  const circleProgress = highlightCircle
    ? spring({
        frame: Math.max(0, frame - (highlightCircle.triggerOffset ?? 16)),
        fps,
        config: { damping: 20, stiffness: 80 },
      })
    : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: '#0E0B09', overflow: 'hidden' }}>
      <Img
        src={staticFile(src)}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${scale}) translate(${tx}px, ${ty}px)`,
          filter: 'contrast(1.06) sepia(0.14) saturate(0.92)',
        }}
      />
      {/* Soft bottom gradient for clean museum lower-third legibility */}
      <AbsoluteFill
        style={{
          background: 'linear-gradient(180deg, rgba(14,11,9,0.08) 0%, rgba(14,11,9,0.0) 58%, rgba(14,11,9,0.78) 100%)',
        }}
      />
      {highlightCircle && (
        <svg
          viewBox="0 0 100 100"
          preserveAspectRatio="none"
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', pointerEvents: 'none' }}
        >
          <circle
            cx={highlightCircle.cx}
            cy={highlightCircle.cy}
            r={highlightCircle.r}
            fill="none"
            stroke={P.tungsten}
            strokeWidth="0.9"
            strokeLinecap="round"
            strokeDasharray={circleLen}
            strokeDashoffset={circleLen * (1 - circleProgress)}
          />
        </svg>
      )}
      <div
        style={{
          position: 'absolute',
          bottom: 58,
          left: 82,
          right: 82,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-end',
          opacity: enter,
          transform: `translateY(${interpolate(enter, [0, 1], [16, 0])}px)`,
        }}
      >
        <div style={{ borderLeft: `3px solid ${P.tungsten}`, paddingLeft: 18 }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 18, letterSpacing: '0.18em', color: P.paper, fontWeight: 700 }}>
            {label}
          </div>
          {sublabel && (
            <div style={{ fontFamily: FONT_SANS, fontSize: 16, letterSpacing: '0.08em', color: P.paper, opacity: 0.78, marginTop: 4 }}>
              {sublabel}
            </div>
          )}
        </div>
        {year && (
          <div style={{ fontFamily: FONT_MONO, fontSize: 18, letterSpacing: '0.2em', color: P.tungsten, fontWeight: 700 }}>
            {year}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// ---------- Helper: Monumental Editorial Card (With Continuous Motion, Zero Dead Holds!) ----------
const EditorialCard: React.FC<{
  kicker?: string;
  headline: string;
  subline?: string;
  bgPhoto?: string;
  bgOpacity?: number;
  accentColor?: string;
  bgColor?: string;
  durationFrames: number;
}> = ({
  kicker,
  headline,
  subline,
  bgPhoto,
  bgOpacity = 0.42,
  accentColor = P.tungsten,
  bgColor = '#120D0A',
  durationFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: ORGANIC_SPRING });
  const prog = interpolate(frame, [0, Math.max(1, durationFrames)], [0, 1], { extrapolateRight: 'clamp' });
  const scale = interpolate(prog, [0, 1], [1.03, 1.14]);
  const panX = interpolate(prog, [0, 1], [12, -16]);
  const textScale = interpolate(prog, [0, 1], [0.99, 1.035]);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bgColor,
        alignItems: 'center',
        justifyContent: 'center',
        overflow: 'hidden',
      }}
    >
      {bgPhoto && (
        <AbsoluteFill style={{ opacity: bgOpacity }}>
          <Img
            src={staticFile(bgPhoto)}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              transform: `scale(${scale}) translateX(${panX}px)`,
              filter: 'contrast(1.08) sepia(0.18) brightness(0.76)',
            }}
          />
        </AbsoluteFill>
      )}
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse at 50% 50%, rgba(16,12,9,0.22) 0%, rgba(16,12,9,0.72) 100%)',
        }}
      />
      <div
        style={{
          position: 'relative',
          textAlign: 'center',
          maxWidth: 1320,
          padding: '0 80px',
          opacity: enter,
          transform: `translateY(${interpolate(enter, [0, 1], [24, 0])}px) scale(${textScale})`,
        }}
      >
        {kicker && (
          <div
            style={{
              fontFamily: FONT_MONO,
              fontSize: 17,
              letterSpacing: '0.32em',
              color: accentColor,
              fontWeight: 700,
              marginBottom: 22,
            }}
          >
            {kicker}
          </div>
        )}
        <div
          style={{
            fontFamily: FONT_DISPLAY,
            fontSize: 76,
            lineHeight: 1.12,
            color: P.paper,
            fontWeight: 400,
            letterSpacing: '0.02em',
            textShadow: '0 10px 40px rgba(0,0,0,0.75)',
          }}
        >
          {headline}
        </div>
        {subline && (
          <div
            style={{
              marginTop: 26,
              fontFamily: FONT_MONO,
              fontSize: 19,
              letterSpacing: '0.2em',
              color: P.paper,
              opacity: 0.84,
            }}
          >
            {subline}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// ---------- SCHEMATIC 1 (Replaces Plastic 3D Plate A): NASA Blueprint Bay 4 Rupture ----------
const Bay4RuptureSchematic: React.FC<{ durationFrames: number }> = ({ durationFrames }) => {
  // Rupture hits at local frame 68 (= global frame 885 = 29.50s EXACTLY on "ruptures violently"!)
  const frame = useCurrentFrame();
  const ruptured = frame >= 68;
  const psi = frame < 55 ? 900 : frame < 68 ? interpolate(frame, [55, 68], [900, 1008]) : interpolate(frame, [68, 95], [1008, 0], { extrapolateRight: 'clamp' });
  const panelDrift = ruptured ? interpolate(frame, [68, durationFrames], [0, 165], { extrapolateRight: 'clamp' }) : 0;
  const panelRot = ruptured ? interpolate(frame, [68, durationFrames], [0, 38], { extrapolateRight: 'clamp' }) : 0;
  const shockRadius = ruptured ? interpolate(frame, [68, 125], [12, 240], { extrapolateRight: 'clamp' }) : 0;
  const shockOp = ruptured ? interpolate(frame, [68, 125], [0.95, 0], { extrapolateRight: 'clamp' }) : 0;
  const gridShift = frame * 0.45;

  return (
    <AbsoluteFill style={{ backgroundColor: '#0E0B09', overflow: 'hidden', alignItems: 'center', justifyContent: 'center' }}>
      {/* Subtle drifting technical NASA telemetry grid */}
      <svg width="1920" height="1080" style={{ position: 'absolute', inset: 0, opacity: 0.14 }}>
        <defs>
          <pattern id="bay4Grid" width="80" height="80" patternUnits="userSpaceOnUse" patternTransform={`translate(${gridShift}, 0)`}>
            <path d="M 80 0 L 0 0 0 80" fill="none" stroke={P.paper} strokeWidth="1" />
          </pattern>
        </defs>
        <rect width="1920" height="1080" fill="url(#bay4Grid)" />
      </svg>

      {/* Top-Left Editorial Schematic Stamp */}
      <div style={{ position: 'absolute', top: 54, left: 82, borderLeft: `3px solid ${ruptured ? '#D44A2B' : P.tungsten}`, paddingLeft: 18 }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 15, letterSpacing: '0.26em', color: ruptured ? '#D44A2B' : P.tungsten, fontWeight: 700 }}>
          TECHNICAL SCHEMATIC · SERVICE MODULE SECTOR 4
        </div>
        <div style={{ fontFamily: FONT_SANS, fontSize: 15, letterSpacing: '0.12em', color: P.paper, opacity: 0.8, marginTop: 4 }}>
          {ruptured ? 'OXYGEN TANK #2 RUPTURE · PANEL BREACH' : 'CRYO O2 STIR IN PROGRESS · DAMAGED TEFLON WIRE'}
        </div>
      </div>

      {/* Live Telemetry Readout Top-Right */}
      <div style={{ position: 'absolute', top: 54, right: 82, textAlign: 'right', fontFamily: FONT_MONO }}>
        <div style={{ fontSize: 14, letterSpacing: '0.22em', color: P.paper, opacity: 0.65 }}>O₂ TANK #2 PRESSURE</div>
        <div style={{ fontSize: 54, fontWeight: 700, color: ruptured ? '#D44A2B' : P.tungsten, fontVariantNumeric: 'tabular-nums' }}>
          {Math.round(psi)} <span style={{ fontSize: 22 }}>PSI</span>
        </div>
      </div>

      {/* Apollo CSM + LM Clean Engineering Profile */}
      <svg width="1440" height="620" viewBox="0 0 1440 620">
        {/* SPS Engine Bell */}
        <polygon points="150,240 270,285 270,335 150,380" fill="rgba(241,233,220,0.06)" stroke={P.paper} strokeWidth="3" />
        {/* Service Module Cylinder */}
        <rect x="270" y="210" width="460" height="200" fill="rgba(241,233,220,0.05)" stroke={P.paper} strokeWidth="3.5" />
        {/* Internal Bay 4 Compartment */}
        <rect x="350" y="310" width="240" height="96" fill={ruptured ? 'rgba(212,74,43,0.22)' : 'rgba(217,147,59,0.14)'} stroke={ruptured ? '#D44A2B' : P.tungsten} strokeWidth="2.5" strokeDasharray="8 6" />
        {/* Oxygen Tank #2 Circle */}
        <circle cx="470" cy="358" r="34" fill={ruptured ? '#D44A2B' : 'rgba(217,147,59,0.35)'} stroke={P.paper} strokeWidth="2.5" />
        <text x="470" y="363" textAnchor="middle" fill={P.paper} fontSize="14" fontFamily={FONT_MONO} fontWeight="700">O₂ #2</text>

        {/* Command Module Cone (Odyssey) */}
        <polygon points="730,210 950,272 950,348 730,410" fill="rgba(241,233,220,0.08)" stroke={P.paper} strokeWidth="3.5" />
        <text x="820" y="315" textAnchor="middle" fill={P.paper} fontSize="16" fontFamily={FONT_MONO} letterSpacing="3">ODYSSEY</text>

        {/* Docked Lunar Module (Aquarius) */}
        <polygon points="970,260 1160,220 1240,310 1160,400 970,360" fill="rgba(217,147,59,0.10)" stroke={P.tungsten} strokeWidth="3" />
        <text x="1095" y="315" textAnchor="middle" fill={P.tungsten} fontSize="16" fontFamily={FONT_MONO} letterSpacing="3">AQUARIUS</text>

        {/* Detaching Hull Panel #4 */}
        <g transform={`translate(${panelDrift * 0.45}, ${panelDrift}) rotate(${panelRot} 470 412)`}>
          <rect x="340" y="408" width="260" height="14" fill={ruptured ? '#D44A2B' : P.tungsten} stroke={P.paper} strokeWidth="2" />
          <text x="470" y="446" textAnchor="middle" fill={ruptured ? '#D44A2B' : P.tungsten} fontSize="14" fontFamily={FONT_MONO} letterSpacing="3">
            BAY 4 HULL PANEL
          </text>
        </g>

        {/* Expanding Rupture Shockwave Rings */}
        {ruptured && (
          <>
            <circle cx="470" cy="370" r={shockRadius} fill="none" stroke="#D44A2B" strokeWidth="4" opacity={shockOp} />
            <circle cx="470" cy="370" r={shockRadius * 0.65} fill="none" stroke={P.tungsten} strokeWidth="2.5" opacity={shockOp} />
          </>
        )}
      </svg>
    </AbsoluteFill>
  );
};

// ---------- SCHEMATIC 2 (Replaces Plastic 3D Plate B): NASA Orbital Free-Return Plotboard ----------
const LunarSlingshotSchematic: React.FC<{ durationFrames: number }> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const drawProg = interpolate(frame, [8, durationFrames - 18], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const km = Math.round(interpolate(drawProg, [0, 0.55, 1], [321860, 400171, 210400]));
  const gridShift = frame * 0.35;

  // Parametric figure-8 path points
  const pathPts: string[] = [];
  const totalPts = 90;
  let shipX = 480;
  let shipY = 540;
  for (let i = 0; i <= totalPts; i++) {
    const t = (i / totalPts) * 2 * Math.PI;
    const x = 960 + 540 * Math.cos(t + Math.PI);
    const y = 540 + 235 * Math.sin(2 * (t + Math.PI));
    pathPts.push(`${i === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`);
    if (i === Math.floor(drawProg * totalPts)) {
      shipX = x;
      shipY = y;
    }
  }
  const dStr = pathPts.join(' ');
  const approxLen = 2850;

  return (
    <AbsoluteFill style={{ backgroundColor: '#0E0B09', overflow: 'hidden' }}>
      <svg width="1920" height="1080" style={{ position: 'absolute', inset: 0, opacity: 0.14 }}>
        <defs>
          <pattern id="orbitGrid" width="90" height="90" patternUnits="userSpaceOnUse" patternTransform={`translate(${-gridShift}, 0)`}>
            <path d="M 90 0 L 0 0 0 90" fill="none" stroke={P.paper} strokeWidth="1" />
          </pattern>
        </defs>
        <rect width="1920" height="1080" fill="url(#orbitGrid)" />
      </svg>

      {/* Real NASA Earth Photo Masked Circular (Left) */}
      <div
        style={{
          position: 'absolute',
          left: 340,
          top: 410,
          width: 260,
          height: 260,
          borderRadius: '50%',
          overflow: 'hidden',
          border: `2px solid rgba(241,233,220,0.45)`,
          boxShadow: '0 0 60px rgba(85, 145, 220, 0.25)',
        }}
      >
        <Img src={staticFile('apollo13/nasa_earth_from_space.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: 'scale(2.1)' }} />
      </div>

      {/* Real NASA Far-Side Moon Photo Masked Circular (Right) */}
      <div
        style={{
          position: 'absolute',
          left: 1320,
          top: 460,
          width: 160,
          height: 160,
          borderRadius: '50%',
          overflow: 'hidden',
          border: `2px solid rgba(241,233,220,0.45)`,
          boxShadow: '0 0 40px rgba(241, 233, 220, 0.14)',
        }}
      >
        <Img src={staticFile('apollo13/nasa_moon_far_side.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: 'scale(1.45)' }} />
      </div>

      {/* Animated Glowing Amber Free-Return Figure-8 Trajectory */}
      <svg width="1920" height="1080" style={{ position: 'absolute', inset: 0 }}>
        <path d={dStr} fill="none" stroke="rgba(241,233,220,0.16)" strokeWidth="2" strokeDasharray="8 8" />
        <path
          d={dStr}
          fill="none"
          stroke={P.tungsten}
          strokeWidth="5"
          strokeLinecap="round"
          strokeDasharray={approxLen}
          strokeDashoffset={approxLen * (1 - drawProg)}
        />
        <circle cx={shipX} cy={shipY} r="10" fill={P.paper} />
        <circle cx={shipX} cy={shipY} r="22" fill="none" stroke={P.tungsten} strokeWidth="2.5" opacity="0.75" />
        <text x="470" y="720" textAnchor="middle" fill={P.paper} fontSize="18" fontFamily={FONT_MONO} letterSpacing="5">EARTH</text>
        <text x="1400" y="668" textAnchor="middle" fill={P.paper} fontSize="18" fontFamily={FONT_MONO} letterSpacing="5">MOON (FAR SIDE)</text>
      </svg>

      {/* Top Editorial Telemetry */}
      <div style={{ position: 'absolute', top: 54, left: 82, borderLeft: `3px solid ${P.tungsten}`, paddingLeft: 18 }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 15, letterSpacing: '0.26em', color: P.tungsten, fontWeight: 700 }}>
          ORBITAL PLOTBOARD · FREE-RETURN TRAJECTORY
        </div>
        <div style={{ fontFamily: FONT_SANS, fontSize: 15, letterSpacing: '0.12em', color: P.paper, opacity: 0.8, marginTop: 4 }}>
          LUNAR GRAVITY SLINGSHOT · NO DIRECT ABORT POSSIBLE
        </div>
      </div>
      <div style={{ position: 'absolute', top: 54, right: 82, textAlign: 'right', fontFamily: FONT_MONO }}>
        <div style={{ fontSize: 14, letterSpacing: '0.22em', color: P.paper, opacity: 0.65 }}>DISTANCE FROM EARTH</div>
        <div style={{ fontSize: 48, fontWeight: 700, color: P.paper, fontVariantNumeric: 'tabular-nums' }}>
          {km.toLocaleString()} <span style={{ fontSize: 20, color: P.tungsten }}>KM</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- SCHEMATIC 3 (Replaces Plastic 3D Plate C): 25,000 MPH Atmospheric Entry Corridor ----------
const ReentryCorridorSchematic: React.FC<{ durationFrames: number }> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const prog = interpolate(frame, [0, Math.max(1, durationFrames)], [0, 1], { extrapolateRight: 'clamp' });
  const tempF = Math.round(interpolate(prog, [0, 0.65, 1], [620, 5000, 4850]));
  const mph = Math.round(interpolate(prog, [0, 1], [24791, 18400]));
  const capX = interpolate(prog, [0, 1], [420, 1340]);
  const capY = interpolate(prog, [0, 1], [310, 620]);
  const flicker = 0.72 + 0.28 * Math.sin(frame * 0.55);

  return (
    <AbsoluteFill style={{ backgroundColor: '#0C0908', overflow: 'hidden' }}>
      {/* Real NASA Earth Horizon photo softly layered at bottom */}
      <AbsoluteFill style={{ opacity: 0.30 }}>
        <Img
          src={staticFile('apollo13/nasa_earth_from_space.jpg')}
          style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.05 + prog * 0.1})`, filter: 'contrast(1.1) brightness(0.7)' }}
        />
      </AbsoluteFill>

      <svg width="1920" height="1080" style={{ position: 'absolute', inset: 0 }}>
        {/* Curved Atmospheric Entry Corridor Lines */}
        <path d="M 160 220 Q 960 360 1760 720" fill="none" stroke="rgba(212,74,43,0.45)" strokeWidth="2" strokeDasharray="10 8" />
        <path d="M 160 360 Q 960 500 1760 860" fill="none" stroke="rgba(212,74,43,0.45)" strokeWidth="2" strokeDasharray="10 8" />
        <path d="M 160 290 Q 960 430 1760 790" fill="none" stroke={P.tungsten} strokeWidth="3.5" />

        {/* Ionized Plasma Bow Arcs (Warm Amber/Red Vector — Zero Clipped #FFFFFF Blobs!) */}
        <g transform={`translate(${capX}, ${capY}) rotate(22)`}>
          <path d="M 38 -56 Q 92 0 38 56" fill="none" stroke="#D44A2B" strokeWidth="8" opacity={flicker * 0.85} />
          <path d="M 52 -76 Q 116 0 52 76" fill="none" stroke={P.tungsten} strokeWidth="4" opacity={flicker * 0.65} />
          {/* Command Module Technical Profile */}
          <polygon points="-42,-36 36,-14 36,14 -42,36" fill="#1C1815" stroke={P.paper} strokeWidth="3.5" />
          <line x1="36" y1="-22" x2="36" y2="22" stroke="#D44A2B" strokeWidth="6" />
        </g>

        <text x="1500" y="610" fill="#D44A2B" fontSize="15" fontFamily={FONT_MONO} letterSpacing="3">SHALLOW LIMIT · SKIP-OUT</text>
        <text x="1480" y="885" fill="#D44A2B" fontSize="15" fontFamily={FONT_MONO} letterSpacing="3">STEEP LIMIT · BURN-UP</text>
      </svg>

      {/* Top Editorial Telemetry */}
      <div style={{ position: 'absolute', top: 54, left: 82, borderLeft: `3px solid #D44A2B`, paddingLeft: 18 }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 15, letterSpacing: '0.26em', color: '#D44A2B', fontWeight: 700 }}>
          ENTRY CORRIDOR TELEMETRY · -6.49° ANGLE
        </div>
        <div style={{ fontFamily: FONT_SANS, fontSize: 15, letterSpacing: '0.12em', color: P.paper, opacity: 0.85, marginTop: 4 }}>
          IONIZED PLASMA SHEATH · ALL RADIO CONTACT SEVERED
        </div>
      </div>

      <div style={{ position: 'absolute', top: 54, right: 82, display: 'flex', gap: 52, fontFamily: FONT_MONO, textAlign: 'right' }}>
        <div>
          <div style={{ fontSize: 13, letterSpacing: '0.22em', color: P.paper, opacity: 0.65 }}>ENTRY VELOCITY</div>
          <div style={{ fontSize: 42, fontWeight: 700, color: P.paper, fontVariantNumeric: 'tabular-nums' }}>{mph.toLocaleString()} <span style={{ fontSize: 18, color: P.tungsten }}>MPH</span></div>
        </div>
        <div>
          <div style={{ fontSize: 13, letterSpacing: '0.22em', color: P.paper, opacity: 0.65 }}>HEAT SHIELD</div>
          <div style={{ fontSize: 42, fontWeight: 700, color: '#D44A2B', fontVariantNumeric: 'tabular-nums' }}>{tempF.toLocaleString()}°F</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Custom Sequence: 12 AMPS Power-Down Meter (Act 3) ----------
const PowerDownMeter: React.FC<{ durationFrames: number }> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: ORGANIC_SPRING });
  const amps = interpolate(frame, [10, durationFrames - 18], [55.0, 12.0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const pct = interpolate(amps, [12, 55], [0.22, 1.0]);

  return (
    <AbsoluteFill style={{ backgroundColor: '#0E1216', alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
      <div
        style={{
          width: 1120,
          padding: '64px 72px',
          border: '1px solid rgba(149, 165, 184, 0.26)',
          backgroundColor: 'rgba(18, 22, 27, 0.90)',
          opacity: enter,
          transform: `scale(${interpolate(frame, [0, durationFrames], [0.99, 1.03])})`,
        }}
      >
        <div style={{ fontFamily: FONT_MONO, fontSize: 16, letterSpacing: '0.28em', color: '#95A5B8', marginBottom: 18 }}>
          AQUARIUS ELECTRICAL LOAD · EMERGENCY POWER-DOWN
        </div>
        <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between' }}>
          <div
            style={{
              fontFamily: FONT_MONO,
              fontSize: 136,
              fontWeight: 700,
              color: amps < 18 ? '#95C4E8' : P.tungsten,
              fontVariantNumeric: 'tabular-nums',
              lineHeight: 1,
            }}
          >
            {amps.toFixed(1)}
            <span style={{ fontSize: 42, marginLeft: 18, opacity: 0.85 }}>AMPS</span>
          </div>
          <div style={{ textAlign: 'right', fontFamily: FONT_MONO, color: P.paper, opacity: 0.78, fontSize: 18 }}>
            <div>NOMINAL DRAW: 55.0 A</div>
            <div style={{ marginTop: 8, color: '#95C4E8' }}>TARGET BUDGET: 12.0 A</div>
          </div>
        </div>
        <div style={{ marginTop: 42, height: 20, width: '100%', backgroundColor: 'rgba(241, 233, 220, 0.08)' }}>
          <div style={{ height: '100%', width: `${pct * 100}%`, backgroundColor: amps < 18 ? '#95C4E8' : P.tungsten }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Custom Sequence: Live CO2 Gauge (Act 4 Rising & Dropping!) ----------
const CO2GaugeCard: React.FC<{ mode: 'rising' | 'dropping'; durationFrames: number }> = ({ mode, durationFrames }) => {
  const frame = useCurrentFrame();
  const prog = interpolate(frame, [0, Math.max(1, durationFrames)], [0, 1], { extrapolateRight: 'clamp' });
  const mmhg = mode === 'rising' ? interpolate(prog, [0, 1], [3.8, 14.9]) : interpolate(prog, [0, 1], [14.9, 1.8]);
  const pct = interpolate(mmhg, [0, 15], [0, 100]);
  const danger = mmhg > 10;

  return (
    <AbsoluteFill style={{ backgroundColor: '#120D0A', alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
      <div style={{ width: 1120, textAlign: 'center', transform: `scale(${1 + prog * 0.03})` }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 17, letterSpacing: '0.3em', color: danger ? '#D44A2B' : P.tungsten, marginBottom: 18 }}>
          {mode === 'rising' ? 'ACT IV · THE SILENT KILLER' : 'LIFE SUPPORT RESTORED · THE MAILBOX'}
        </div>
        <div style={{ fontFamily: FONT_DISPLAY, fontSize: 78, color: P.paper }}>
          {mode === 'rising' ? 'CARBON DIOXIDE' : 'THEY COULD BREATHE AGAIN.'}
        </div>
        <div style={{ marginTop: 42, display: 'flex', justifyContent: 'space-between', fontFamily: FONT_MONO, fontSize: 22, color: P.paper }}>
          <span>CABIN CO₂ PARTIAL PRESSURE</span>
          <span style={{ color: danger ? '#D44A2B' : '#85C496', fontWeight: 700, fontVariantNumeric: 'tabular-nums' }}>
            {mmhg.toFixed(1)} mmHg {danger ? '· TOXIC REDLINE' : '· NOMINAL'}
          </span>
        </div>
        <div style={{ marginTop: 16, height: 18, width: '100%', backgroundColor: 'rgba(241,233,220,0.1)' }}>
          <div style={{ height: '100%', width: `${pct}%`, backgroundColor: danger ? '#D44A2B' : '#85C496' }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Custom Sequence: Animated Square Peg vs Round Hole Diagram (Zero Dead Hold!) ----------
const SquareVsRoundDiagram: React.FC<{ durationFrames: number }> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pLeft = spring({ frame, fps, config: ORGANIC_SPRING });
  const pRight = spring({ frame: Math.max(0, frame - 22), fps, config: ORGANIC_SPRING });
  const pWarn = spring({ frame: Math.max(0, frame - 48), fps, config: ORGANIC_SPRING });
  const dashOffset = frame * 1.4;
  const pulse = 0.85 + 0.15 * Math.sin(frame * 0.16);
  const drift = interpolate(frame, [0, durationFrames], [-10, 10]);

  return (
    <AbsoluteFill style={{ backgroundColor: '#120F0C', alignItems: 'center', justifyContent: 'center', padding: '60px 120px' }}>
      <div style={{ position: 'absolute', top: 66, fontFamily: FONT_MONO, fontSize: 17, letterSpacing: '0.28em', color: P.tungsten }}>
        LITHIUM HYDROXIDE CO₂ SCRUBBER INCOMPATIBILITY
      </div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 110, transform: `translateX(${drift}px)` }}>
        <div style={{ textAlign: 'center', opacity: pLeft, transform: `translateY(${interpolate(pLeft, [0, 1], [30, 0])}px)` }}>
          <svg width="260" height="260" viewBox="0 0 260 260">
            <rect x="30" y="30" width="200" height="200" rx="6" fill="none" stroke={P.paper} strokeWidth="6" />
            <rect x="52" y="52" width="156" height="156" fill="rgba(241,233,220,0.08)" stroke={P.tungsten} strokeWidth="2.5" strokeDasharray="10 6" strokeDashoffset={dashOffset} />
          </svg>
          <div style={{ fontFamily: FONT_DISPLAY, fontSize: 32, color: P.paper, marginTop: 18 }}>ODYSSEY</div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 16, letterSpacing: '0.18em', color: P.tungsten, marginTop: 6 }}>SQUARE CANISTERS</div>
        </div>

        <div style={{ textAlign: 'center', opacity: pWarn * pulse, transform: `scale(${interpolate(pWarn, [0, 1], [0.7, 1])})` }}>
          <div style={{ fontFamily: FONT_MONO, fontSize: 76, color: '#D44A2B', fontWeight: 700 }}>≠</div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 14, letterSpacing: '0.22em', color: '#D44A2B', marginTop: 8 }}>NO ADAPTER</div>
        </div>

        <div style={{ textAlign: 'center', opacity: pRight, transform: `translateY(${interpolate(pRight, [0, 1], [30, 0])}px)` }}>
          <svg width="260" height="260" viewBox="0 0 260 260">
            <circle cx="130" cy="130" r="102" fill="none" stroke={P.paper} strokeWidth="6" />
            <circle cx="130" cy="130" r="78" fill="rgba(241,233,220,0.08)" stroke={P.tungsten} strokeWidth="2.5" strokeDasharray="10 6" strokeDashoffset={-dashOffset} />
          </svg>
          <div style={{ fontFamily: FONT_DISPLAY, fontSize: 32, color: P.paper, marginTop: 18 }}>AQUARIUS</div>
          <div style={{ fontFamily: FONT_MONO, fontSize: 16, letterSpacing: '0.18em', color: P.tungsten, marginTop: 6 }}>ROUND SCRUBBER PORT</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Custom Sequence: Live Mission Control 4m 27s Blackout Clock + Radio Carrier Line ----------
const BlackoutClock: React.FC = () => {
  const frame = useCurrentFrame();
  const elapsedSec = interpolate(
    frame,
    [0, 99, 219, 339, 524, 599],
    [175, 180, 210, 240, 267, 267],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const mins = Math.floor(elapsedSec / 60);
  const secs = Math.floor(elapsedSec % 60);
  const clockStr = `0${mins}:${secs < 10 ? '0' : ''}${secs}`;
  const acquired = elapsedSec >= 267;
  const critical = elapsedSec >= 240;
  const overdue = elapsedSec >= 180;

  const statusText = acquired
    ? '04:27 · SIGNAL ACQUIRED'
    : critical
      ? 'RADIO BLACKOUT · OVERDUE +01:00'
      : overdue
        ? 'RADIO BLACKOUT · NO SIGNAL'
        : 'NOMINAL RE-ENTRY BLACKOUT · 03:00';
  const statusColor = acquired ? '#85C496' : critical ? '#D44A2B' : P.tungsten;
  const pulse = critical && !acquired ? 0.8 + 0.2 * Math.sin(frame * 0.28) : 1;

  // Live radio carrier oscillograph line (flat micro-static during blackout, spikes alive at 04:27!)
  const wavePts: string[] = [];
  for (let x = 0; x <= 900; x += 15) {
    const amp = acquired ? 24 * Math.sin(x * 0.08 + frame * 0.7) : 2.2 * Math.sin(x * 0.25 + frame * 0.9);
    wavePts.push(`${x === 0 ? 'M' : 'L'} ${x} ${(35 + amp).toFixed(1)}`);
  }

  return (
    <AbsoluteFill style={{ backgroundColor: '#0D0A08', alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
      <AbsoluteFill style={{ opacity: 0.24 }}>
        <Img
          src={staticFile('apollo13/nasa_mission_control_tension.jpg')}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${interpolate(frame, [0, 600], [1.03, 1.15])}) translateX(${interpolate(frame, [0, 600], [12, -18])}px)`,
            filter: 'grayscale(0.55) contrast(1.15) brightness(0.72)',
          }}
        />
      </AbsoluteFill>
      <div style={{ position: 'relative', textAlign: 'center' }}>
        <div style={{ fontFamily: FONT_MONO, fontSize: 18, letterSpacing: '0.32em', color: statusColor, opacity: pulse, marginBottom: 16 }}>
          {statusText}
        </div>
        <div
          style={{
            fontFamily: FONT_MONO,
            fontSize: 186,
            fontWeight: 700,
            color: P.paper,
            letterSpacing: '0.06em',
            fontVariantNumeric: 'tabular-nums',
            lineHeight: 1,
            textShadow: '0 12px 48px rgba(0,0,0,0.85)',
          }}
        >
          {clockStr}
        </div>
        <svg width="900" height="70" style={{ marginTop: 22 }}>
          <path d={wavePts.join(' ')} fill="none" stroke={statusColor} strokeWidth={acquired ? 3 : 1.8} opacity="0.85" />
        </svg>
        <div style={{ marginTop: 10, fontFamily: FONT_MONO, fontSize: 15, letterSpacing: '0.26em', color: P.paper, opacity: 0.58 }}>
          MISSION OPERATIONS CONTROL ROOM · HOUSTON · S-BAND CARRIER
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ==================== MASTER COMPOSITION: APOLLO 13 (11,640 FRAMES / 388s @ 30fps) ====================
export const Apollo13Doc: React.FC = () => {
  const frame = useCurrentFrame();
  const endFade = interpolate(frame, [11605, 11638], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const actCuts = [208, 1062, 1198, 2158, 4055, 6032, 8129, 9335, 10092, 10692, 11407];

  return (
    <AbsoluteFill style={{ backgroundColor: '#120D0A' }}>
      {/* ==================== ACT 1: THE SPARK IN THE DARK (0 -> 2158) ==================== */}
      <Sequence from={0} durationInFrames={208}>
        <EditorialCard
          kicker="APRIL 13, 1970 · 200,000 MILES FROM EARTH"
          headline="APOLLO 13"
          subline="THE RESCUE THAT SHOULD HAVE BEEN IMPOSSIBLE"
          bgPhoto="apollo13/nasa_earth_from_space.jpg"
          bgOpacity={0.56}
          durationFrames={208}
        />
      </Sequence>

      <Sequence from={208} durationInFrames={331}>
        <HumanFootage
          src="apollo13/clip_apollo13_launch_95s_12s.mp4"
          durationFrames={331}
          captionStamp="NASA 16MM ARCHIVE · MET 55:54:53 · CRYO O2 STIR"
        />
      </Sequence>

      <Sequence from={539} durationInFrames={214}>
        <ArchivalPrint
          src="apollo13/nasa_mission_control_tension.jpg"
          label="MISSION OPERATIONS CONTROL ROOM"
          sublabel="HOUSTON, TEXAS"
          year="55:54 MET"
          durationFrames={214}
          tiltDeg={-0.9}
        />
      </Sequence>

      <Sequence from={753} durationInFrames={64}>
        <EditorialCard
          kicker="SERVICE MODULE · BAY 4"
          headline="OXYGEN TANK #2"
          subline="DAMAGED TEFLON INSULATION · PURE OXYGEN · 900 PSI"
          accentColor="#D44A2B"
          durationFrames={64}
        />
      </Sequence>

      {/* Editorial NASA Schematic 1: Bay 4 Rupture (local frame 68 = 29.50s EXACTLY on "ruptures violently"!) */}
      <Sequence from={817} durationInFrames={180}>
        <Bay4RuptureSchematic durationFrames={180} />
      </Sequence>

      <Sequence from={997} durationInFrames={65}>
        <FullBleedPhoto
          src="apollo13/nasa_damaged_sm.jpg"
          label="HULL PANEL TORN FREE"
          sublabel="SERVICE MODULE SECTOR 4 · AS13-59-8500"
          year="55:55 MET"
          durationFrames={65}
        />
      </Sequence>

      {/* SCORE DROP #1: Vacuum of space silence */}
      <Sequence from={1062} durationInFrames={136}>
        <EditorialCard kicker="VACUUM OF SPACE" headline="THERE IS NO SOUND." bgColor="#080605" durationFrames={136} />
      </Sequence>

      <Sequence from={1198} durationInFrames={159}>
        <HumanFootage
          src="apollo13/clip_apollo13_mocr_240s_12s.mp4"
          durationFrames={159}
          captionStamp="HOUSTON · MASTER ALARM · MAIN BUS B UNDERVOLT"
        />
      </Sequence>

      <Sequence from={1357} durationInFrames={321}>
        <ArchivalPrint
          src="apollo13/nasa_crew_portrait.jpg"
          label="COMMANDER JIM LOVELL · JACK SWIGERT · FRED HAISE"
          sublabel="APOLLO 13 CREW"
          year="1970"
          durationFrames={321}
          tiltDeg={-1.0}
        />
      </Sequence>

      <Sequence from={1678} durationInFrames={231}>
        <FullBleedPhoto
          src="apollo13/nasa_earth_from_space.jpg"
          label="VENTING OXYGEN INTO CISLUNAR SPACE"
          sublabel="O₂ TANK 2: 0 PSI · FUEL CELLS FAILING"
          year="56:09 MET"
          durationFrames={231}
        />
      </Sequence>

      <Sequence from={1909} durationInFrames={249}>
        <ArchivalPrint
          src="apollo13/nasa_saturn_v_launch.jpg"
          label="A DEAD SHIP · 200,000 MILES FROM HOME"
          sublabel="LUNAR LANDING ABORTED"
          year="APRIL 13"
          durationFrames={249}
          tiltDeg={-1.1}
        />
      </Sequence>

      {/* ==================== ACT 2: TWO SHIPS, ONE LIFEBOAT (2158 -> 4055) ==================== */}
      <Sequence from={2158} durationInFrames={180}>
        <EditorialCard
          kicker="ACT II · SPACECRAFT ARCHITECTURE"
          headline="TWO SHIPS DOCKED NOSE-TO-NOSE"
          subline="ODYSSEY (CSM) · AQUARIUS (LM)"
          bgPhoto="apollo13/nasa_csm_odyssey.jpg"
          bgOpacity={0.44}
          durationFrames={180}
        />
      </Sequence>

      <Sequence from={2338} durationInFrames={139}>
        <FullBleedPhoto
          src="apollo13/nasa_saturn_v_launch.jpg"
          label="APOLLO SPACECRAFT STACK"
          sublabel="COMMAND & SERVICE MODULE + LUNAR MODULE"
          year="APRIL 1970"
          durationFrames={139}
        />
      </Sequence>

      <Sequence from={2477} durationInFrames={220}>
        <SplitCompare
          header="THE MOTHERSHIP VS. THE LANDER"
          left={{ src: 'apollo13/nasa_csm_odyssey.jpg', title: 'ODYSSEY (CSM)', year: '3 CREW · HEAT SHIELD' }}
          right={{ src: 'apollo13/nasa_lm_aquarius.jpg', title: 'AQUARIUS (LM)', year: '2 CREW · 45 HOURS' }}
        />
      </Sequence>

      <Sequence from={2697} durationInFrames={182}>
        <FullBleedPhoto
          src="apollo13/nasa_csm_odyssey.jpg"
          label="COMMAND MODULE ODYSSEY"
          sublabel="BUILT FOR 5,000°F RE-ENTRY"
          year="NORTH AMERICAN"
          durationFrames={182}
        />
      </Sequence>

      <Sequence from={2879} durationInFrames={316}>
        <ArchivalPrint
          src="apollo13/nasa_lm_aquarius.jpg"
          label="LUNAR MODULE AQUARIUS"
          sublabel="NO HEAT SHIELD · NEVER DESIGNED AS A LIFEBOAT"
          year="GRUMMAN"
          durationFrames={316}
          tiltDeg={1.0}
        />
      </Sequence>

      {/* Swapped from duplicate CSM photo to interior crew still! */}
      <Sequence from={3195} durationInFrames={359}>
        <ArchivalPrint
          src="apollo13/nasa_crew_portrait.jpg"
          label="ODYSSEY POWERED DOWN"
          sublabel="FUEL CELLS DEAD · RE-ENTRY BATTERIES SEALED"
          year="58:40 MET"
          durationFrames={359}
          tiltDeg={-0.9}
        />
      </Sequence>

      <Sequence from={3554} durationInFrames={273}>
        <HumanFootage
          src="apollo13/clip_apollo13_crew_560s_12s.mp4"
          durationFrames={273}
          captionStamp="NASA 16MM ARCHIVE · TRANSFER TO AQUARIUS"
        />
      </Sequence>

      <Sequence from={3827} durationInFrames={228}>
        <ArchivalPrint
          src="apollo13/nasa_mission_control_tension.jpg"
          label="MISSION CONTROL · HOUSTON"
          sublabel="UNPRECEDENTED CALL: TURN AQUARIUS INTO A LIFEBOAT"
          year="APRIL 14"
          durationFrames={228}
          tiltDeg={0.8}
        />
      </Sequence>

      {/* ==================== ACT 3: LUNAR SLINGSHOT & 12 AMPS (4055 -> 6032) ==================== */}
      <Sequence from={4055} durationInFrames={345}>
        <FullBleedPhoto
          src="apollo13/nasa_moon_far_side.jpg"
          label="FAR SIDE OF THE MOON · AS13-61-8783"
          sublabel="DIRECT ABORT IMPOSSIBLE"
          year="254 KM ALT"
          durationFrames={345}
        />
      </Sequence>

      {/* Editorial NASA Schematic 2: Free-Return Orbital Plotboard (real NASA Earth & Moon!) */}
      <Sequence from={4400} durationInFrames={180}>
        <LunarSlingshotSchematic durationFrames={180} />
      </Sequence>

      <Sequence from={4580} durationInFrames={142}>
        <EditorialCard
          kicker="RETURN TRANSIT"
          headline="FOUR DAYS. NINETY HOURS."
          subline="IN A TIN CAN BUILT FOR TWO"
          bgPhoto="apollo13/nasa_moon_far_side.jpg"
          bgOpacity={0.45}
          durationFrames={142}
        />
      </Sequence>

      <Sequence from={4722} durationInFrames={140}>
        <ArchivalPrint
          src="apollo13/nasa_lm_aquarius.jpg"
          label="AQUARIUS LIFEBOAT"
          sublabel="90 HOURS TO EARTH"
          year="DAY 2"
          durationFrames={140}
          tiltDeg={-0.8}
        />
      </Sequence>

      <Sequence from={4862} durationInFrames={308}>
        <ArchivalPrint
          src="apollo13/nasa_gene_kranz.jpg"
          label="FLIGHT DIRECTOR GENE KRANZ"
          sublabel="WHITE TEAM · POWER CRISIS"
          year="HOUSTON"
          durationFrames={308}
          tiltDeg={0.9}
        />
      </Sequence>

      <Sequence from={5170} durationInFrames={204}>
        <PowerDownMeter durationFrames={204} />
      </Sequence>

      {/* SCORE DROP #2: 12 amps — intentional cinematic breath */}
      <Sequence from={5374} durationInFrames={209}>
        <EditorialCard
          kicker="POWER BUDGET: 12 AMPS"
          headline="LESS POWER THAN A TOASTER."
          subline="HEATERS: OFF · GUIDANCE COMPUTER: DARK"
          accentColor="#95C4E8"
          bgColor="#0C1014"
          durationFrames={209}
        />
      </Sequence>

      <Sequence from={5583} durationInFrames={246}>
        <ArchivalPrint
          src="apollo13/nasa_crew_portrait.jpg"
          label="CABIN TEMPERATURE: 38°F (3°C)"
          sublabel="CONDENSATION COATING INSTRUMENT PANELS"
          year="DAY 3"
          durationFrames={246}
          tiltDeg={-0.8}
        />
      </Sequence>

      <Sequence from={5829} durationInFrames={203}>
        <HumanFootage
          src="apollo13/clip_apollo13_crew_560s_12s.mp4"
          framed
          durationFrames={203}
          captionStamp="NASA 16MM ARCHIVE · FROZEN CABIN"
        />
      </Sequence>

      {/* ==================== ACT 4: CARBON DIOXIDE & THE MAILBOX (6032 -> 8129) ==================== */}
      <Sequence from={6032} durationInFrames={257}>
        <CO2GaugeCard mode="rising" durationFrames={257} />
      </Sequence>

      <Sequence from={6289} durationInFrames={320}>
        <ArchivalPrint
          src="apollo13/nasa_co2_test_houston.jpg"
          label="LITHIUM HYDROXIDE SCRUBBERS"
          sublabel="AQUARIUS LIFE SUPPORT"
          year="DAY 3"
          durationFrames={320}
          tiltDeg={1.0}
        />
      </Sequence>

      <Sequence from={6609} durationInFrames={285}>
        <SquareVsRoundDiagram durationFrames={285} />
      </Sequence>

      <Sequence from={6894} durationInFrames={344}>
        <HumanFootage
          src="apollo13/clip_apollo13_mocr_240s_12s.mp4"
          durationFrames={344}
          captionStamp="HOUSTON · FLIGHT PLAN COVERS · HOSES · BUNGEE CORDS · DUCT TAPE"
        />
      </Sequence>

      <Sequence from={7238} durationInFrames={315}>
        <ArchivalPrint
          src="apollo13/nasa_mailbox_co2.jpg"
          label="THE 'MAILBOX' ADAPTER · HOUSTON"
          sublabel="ENGINEERED FROM ONBOARD PARTS IN < 24 HOURS"
          year="APRIL 15"
          durationFrames={315}
          tiltDeg={-0.9}
          highlightCircle={{ cx: 52, cy: 48, r: 28, triggerOffset: 24 }}
        />
      </Sequence>

      <Sequence from={7553} durationInFrames={420}>
        <ArchivalPrint
          src="apollo13/nasa_co2_test_houston.jpg"
          label="INSTALLED INSIDE AQUARIUS · AS13-62-8929"
          sublabel="BUILT BY RADIO 200,000 MILES AWAY"
          year="APRIL 15"
          durationFrames={420}
          tiltDeg={0.8}
          highlightCircle={{ cx: 48, cy: 52, r: 26, triggerOffset: 20 }}
        />
      </Sequence>

      <Sequence from={7973} durationInFrames={156}>
        <CO2GaugeCard mode="dropping" durationFrames={156} />
      </Sequence>

      {/* ==================== ACT 5: FROZEN STARTUP, THE WOUND & BLACKOUT (8129 -> 10692) ==================== */}
      <Sequence from={8129} durationInFrames={271}>
        <ArchivalPrint
          src="apollo13/nasa_csm_odyssey.jpg"
          label="FROZEN COMMAND MODULE ODYSSEY"
          sublabel="POWERED DOWN FOR FOUR DAYS · ZERO SHORT-CIRCUIT MARGIN"
          year="DAY 4"
          durationFrames={271}
          tiltDeg={-1.0}
        />
      </Sequence>

      <Sequence from={8400} durationInFrames={472}>
        <ArchivalPrint
          src="apollo13/nasa_mission_control_tension.jpg"
          label="STARTUP SEQUENCE REWRITTEN"
          sublabel="TWO-DAY CHECKLIST COMPRESSED INTO TWO HOURS"
          year="SIMULATORS"
          durationFrames={472}
          tiltDeg={0.9}
        />
      </Sequence>

      <Sequence from={8872} durationInFrames={463}>
        <FullBleedPhoto
          src="apollo13/nasa_damaged_sm.jpg"
          label="SERVICE MODULE JETTISON · AS13-59-8500"
          sublabel="PHOTOGRAPHED BY JIM LOVELL · THREE HOURS BEFORE RE-ENTRY"
          year="APRIL 17, 1970"
          durationFrames={463}
          zoomFrom={1.02}
          zoomTo={1.16}
        />
      </Sequence>

      {/* SCORE DROP #3: Iconic AS13-59-8500 wound close-up with hand-drawn highlight */}
      <Sequence from={9335} durationInFrames={215}>
        <FullBleedPhoto
          src="apollo13/nasa_damaged_sm.jpg"
          label="SERVICE MODULE BAY 4 · AS13-59-8500"
          sublabel="AN ENTIRE SIDE OF THE SHIP WAS SIMPLY GONE"
          year="APRIL 17, 1970"
          durationFrames={215}
          zoomFrom={1.18}
          zoomTo={1.28}
          highlightCircle={{ cx: 48, cy: 50, r: 24, triggerOffset: 16 }}
        />
      </Sequence>

      <Sequence from={9550} durationInFrames={223}>
        <ArchivalPrint
          src="apollo13/nasa_lm_aquarius.jpg"
          label="FAREWELL, AQUARIUS"
          sublabel="400,000 MILES OF EMPTY SPACE"
          year="JETTISONED"
          durationFrames={223}
          tiltDeg={-1.1}
        />
      </Sequence>

      {/* Editorial NASA Schematic 3: 25,000 MPH Ionized Plasma Entry Corridor */}
      <Sequence from={9773} durationInFrames={319}>
        <ReentryCorridorSchematic durationFrames={319} />
      </Sequence>

      {/* SCORE DROP #4: 4m 27s Mission Control Re-Entry Blackout Clock */}
      <Sequence from={10092} durationInFrames={600}>
        <BlackoutClock />
      </Sequence>

      {/* ==================== ACT 6: SPLASHDOWN & HUMAN RESOLVE (10692 -> 11640) ==================== */}
      <Sequence from={10692} durationInFrames={358}>
        <HumanFootage
          src="apollo13/clip_apollo13_splashdown_1420s_14s.mp4"
          durationFrames={358}
          captionStamp="NASA 16MM ARCHIVE · SOUTH PACIFIC OCEAN · APRIL 17, 1970"
        />
      </Sequence>

      <Sequence from={11050} durationInFrames={196}>
        <FullBleedPhoto
          src="apollo13/nasa_splashdown_chutes.jpg"
          label="THREE PARACHUTES · ALL THREE MEN ALIVE"
          sublabel="SOUTH PACIFIC RECOVERY · S70-35644"
          year="APRIL 17, 1970"
          durationFrames={196}
        />
      </Sequence>

      <Sequence from={11246} durationInFrames={161}>
        <SplitCompare
          header="APOLLO 13 · A SUCCESSFUL FAILURE"
          left={{ src: 'apollo13/nasa_recovery_crew.jpg', title: 'USS IWO JIMA', year: 'SAFE HOME' }}
          right={{ src: 'apollo13/nasa_mission_control_celebrate.jpg', title: 'MISSION CONTROL', year: 'HOUSTON' }}
        />
      </Sequence>

      {/* SCORE DROP #5: Final Human Coda */}
      <Sequence from={11407} durationInFrames={233}>
        <EditorialCard
          kicker="APOLLO 13 · APRIL 11–17, 1970"
          headline="IT'S THE PEOPLE WHO REFUSE TO LET GO."
          subline="ARCHIVAL MEDIA: NASA & INTERNET ARCHIVE · VIDEO STUDIO v2.2"
          bgPhoto="apollo13/nasa_earth_from_space.jpg"
          bgOpacity={0.28}
          durationFrames={233}
        />
      </Sequence>

      {/* Unified Warm Act Transitions + 35mm Optical Film Finish */}
      <DipCurtain cuts={actCuts} halfWidth={7} />
      <FilmFinish grainOpacity={0.05} vignetteStrength={0.44} warmth={0.06} />
      {endFade > 0.005 && (
        <AbsoluteFill style={{ backgroundColor: '#0E0A08', opacity: endFade, pointerEvents: 'none' }} />
      )}
    </AbsoluteFill>
  );
};
