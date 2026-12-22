import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Grain} from '../components/primitives';
import {C, F, PHONE, SAFE, SAFE_CX, useBrandFonts} from './brand';
import {BrandBackground, Cube, PhoneIcon, SafeGuides} from './parts';
import {Stamp} from './QiymetVideo';

const big = (top: number, color: string, size: number): React.CSSProperties => ({
  position: 'absolute',
  left: SAFE.left,
  top,
  fontFamily: F.display,
  fontWeight: 700,
  fontSize: size,
  lineHeight: 1,
  letterSpacing: '-0.035em',
  color,
  whiteSpace: 'nowrap',
});

/** Everything that must read on the grid sits in the 1:1 crop (y 420–1500) and left of the action column. */
const Lockup: React.FC<{top: number}> = ({top}) => (
  <div style={{position: 'absolute', left: SAFE.left, top, display: 'flex', alignItems: 'center', gap: 20}}>
    <div style={{position: 'relative', width: 66, height: 76}}>
      <Cube x={33} y={38} s={34} />
    </div>
    <span style={{fontFamily: F.display, fontWeight: 600, fontSize: 50, color: C.cream, letterSpacing: '-0.02em'}}>
      yük<span style={{color: C.orange}}>•</span>az
    </span>
  </div>
);

const PhoneChip: React.FC<{top: number}> = ({top}) => (
  <div
    style={{
      position: 'absolute',
      left: SAFE.left,
      top,
      display: 'flex',
      alignItems: 'center',
      gap: 18,
      height: 88,
      padding: '0 34px 0 12px',
      borderRadius: 44,
      background: 'rgba(246,243,238,0.08)',
      border: `2px solid ${C.lineHi}`,
    }}
  >
    <div style={{width: 64, height: 64, borderRadius: 32, background: C.orange, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <PhoneIcon size={32} color={C.ink} />
    </div>
    <span style={{fontFamily: F.mono, fontWeight: 600, fontSize: 42, color: C.cream}}>{PHONE}</span>
  </div>
);

export const CoverTecili: React.FC<{guides?: boolean}> = ({guides = false}) => {
  useBrandFonts();
  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      <BrandBackground t={2} glow={0.7} glowX={70} glowY={46} />
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
        <g transform="translate(925 1335)">
          <circle r={230} fill="none" stroke={C.faint} strokeWidth={10} />
          <circle r={230} fill="none" stroke={C.orange} strokeWidth={10} strokeLinecap="round" strokeDasharray={`${2 * Math.PI * 230 * 0.72} 9999`} transform="rotate(-90)" opacity={0.55} />
        </g>
      </svg>
      <Lockup top={460} />
      <div style={big(650, C.cream, 168)}>Təcili</div>
      <div style={big(835, C.orange, 168)}>köç?</div>
      <div style={{position: 'absolute', left: SAFE.left + 4, top: 1070, fontFamily: F.display, fontWeight: 600, fontSize: 70, letterSpacing: '-0.02em', color: C.cream}}>
        <span style={{color: C.orange}}>7/24</span> hazırıq
      </div>
      <PhoneChip top={1240} />
      <Grain frame={0} opacity={0.07} />
      {guides && <SafeGuides />}
    </AbsoluteFill>
  );
};

export const CoverQiymet: React.FC<{guides?: boolean}> = ({guides = false}) => {
  useBrandFonts();
  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      <BrandBackground t={2} glow={0.65} glowX={55} glowY={50} />
      <Lockup top={460} />
      <div style={big(640, C.cream, 140)}>Sürpriz</div>
      <div style={big(800, C.orange, 140)}>ödəniş?</div>
      <div style={{position: 'absolute', left: SAFE.left + 6, top: 1000, fontFamily: F.sans, fontWeight: 500, fontSize: 44, lineHeight: 1.3, color: C.creamDim}}>
        Qiymət əvvəlcədən razılaşdırılır
      </div>
      <div style={{position: 'absolute', left: SAFE_CX - 655 - 10, top: 1250 - 1262, width: 1080, height: 1920}}>
        <Stamp k={1} scale={0.9} />
      </div>
      <Grain frame={0} opacity={0.07} />
      {guides && <SafeGuides />}
    </AbsoluteFill>
  );
};
