import React from 'react';
import {clamp01} from '../lib';
import {F, LC} from './brand';
import {Cube} from './parts';

/** Fill or, in ghost mode, a dashed outline: what's left behind after Ctrl+X. */
type P = {ghost?: boolean};
const paint = (ghost: boolean | undefined, fill: string): React.SVGProps<SVGElement> =>
  ghost ? {fill: 'none', stroke: LC.ghost, strokeWidth: 3, strokeDasharray: '9 7'} : {fill};

// All floor items are drawn with origin at bottom-centre; wall items at their centre.

export const Sofa: React.FC<P> = ({ghost}) => (
  <g>
    {!ghost && <ellipse cx={0} cy={-2} rx={165} ry={9} fill="rgba(22,21,20,0.10)" />}
    <rect x={-150} y={-150} width={300} height={95} rx={22} {...(paint(ghost, LC.grey) as object)} />
    <rect x={-140} y={-78} width={280} height={46} rx={14} {...(paint(ghost, LC.greyLo) as object)} />
    <rect x={-168} y={-108} width={42} height={80} rx={16} {...(paint(ghost, LC.grey) as object)} />
    <rect x={126} y={-108} width={42} height={80} rx={16} {...(paint(ghost, LC.grey) as object)} />
    {!ghost && (
      <>
        <rect x={-150} y={-30} width={8} height={26} rx={3} fill={LC.ink} />
        <rect x={142} y={-30} width={8} height={26} rx={3} fill={LC.ink} />
        <rect x={-108} y={-132} width={84} height={62} rx={16} fill={LC.orange} transform="rotate(-7 -66 -101)" />
        <rect x={22} y={-128} width={80} height={58} rx={16} fill={LC.cream} transform="rotate(5 62 -99)" />
      </>
    )}
  </g>
);

export const Lamp: React.FC<P & {glow?: number}> = ({ghost, glow = 0}) => (
  <g>
    {!ghost && glow > 0 && <circle cx={0} cy={-250} r={120} fill="url(#lampGlow)" opacity={glow} />}
    <ellipse cx={0} cy={-6} rx={36} ry={8} {...(paint(ghost, LC.ink) as object)} />
    <rect x={-3} y={-240} width={6} height={234} {...(paint(ghost, LC.ink) as object)} />
    <path d="M-34 -300 L34 -300 L60 -232 L-60 -232 Z" strokeLinejoin="round" {...(paint(ghost, LC.orange) as object)} />
  </g>
);

export const Plant: React.FC<P> = ({ghost}) => (
  <g>
    {!ghost &&
      [
        [-34, -150, -28],
        [30, -160, 24],
        [-10, -190, -6],
        [44, -112, 52],
        [-46, -108, -54],
      ].map(([x, y, r], i) => <ellipse key={i} cx={x} cy={y} rx={20} ry={52} fill={i % 2 ? LC.leafHi : LC.leaf} transform={`rotate(${r} ${x} ${y})`} />)}
    {ghost && <ellipse cx={0} cy={-150} rx={60} ry={70} {...(paint(true, '') as object)} />}
    <path d="M-42 -84 L42 -84 L32 0 L-32 0 Z" strokeLinejoin="round" {...(paint(ghost, LC.ink) as object)} />
    {!ghost && <rect x={-40} y={-74} width={80} height={10} fill={LC.orange} />}
  </g>
);

export const Boxes: React.FC<P> = ({ghost}) => (
  <g>
    {!ghost && <ellipse cx={0} cy={-2} rx={78} ry={7} fill="rgba(22,21,20,0.10)" />}
    <rect x={-66} y={-96} width={132} height={96} rx={6} {...(paint(ghost, LC.kraft) as object)} />
    <rect x={-48} y={-176} width={100} height={80} rx={6} {...(paint(ghost, LC.kraft) as object)} />
    {!ghost && (
      <>
        <rect x={-66} y={-96} width={132} height={14} fill={LC.kraftLo} />
        <rect x={-10} y={-96} width={20} height={96} fill="rgba(255,255,255,0.35)" />
        <rect x={-48} y={-176} width={100} height={12} fill={LC.kraftLo} />
        <rect x={-6} y={-176} width={16} height={80} fill="rgba(255,255,255,0.35)" />
        <path d="M-50 -40 l8 -10 l8 10 M-34 -40 l8 -10 l8 10" stroke={LC.ink} strokeWidth={3} fill="none" opacity={0.6} />
      </>
    )}
  </g>
);

export const Frame: React.FC<P> = ({ghost}) => (
  <g>
    <rect x={-66} y={-50} width={132} height={100} rx={6} {...(paint(ghost, LC.ink) as object)} />
    {!ghost && (
      <>
        <rect x={-56} y={-40} width={112} height={80} fill={LC.cream} />
        <circle cx={18} cy={-8} r={18} fill={LC.orange} />
        <path d="M-56 40 L-20 4 L6 26 L24 12 L56 40 Z" fill={LC.grey} />
      </>
    )}
  </g>
);

export type ItemKind = 'frame' | 'lamp' | 'sofa' | 'plant' | 'boxes';
export const Item: React.FC<{kind: ItemKind; ghost?: boolean; glow?: number}> = ({kind, ghost, glow}) =>
  kind === 'frame' ? <Frame ghost={ghost} /> : kind === 'lamp' ? <Lamp ghost={ghost} glow={glow} /> : kind === 'sofa' ? <Sofa ghost={ghost} /> : kind === 'plant' ? <Plant ghost={ghost} /> : <Boxes ghost={ghost} />;

export const SvgDefs: React.FC = () => (
  <defs>
    <radialGradient id="lampGlow">
      <stop offset="0%" stopColor="#FFB27F" stopOpacity="0.7" />
      <stop offset="100%" stopColor="#FFB27F" stopOpacity="0" />
    </radialGradient>
    <linearGradient id="glassG" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stopColor="#F4F9FA" />
      <stop offset="100%" stopColor={LC.glass} />
    </linearGradient>
    <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.55" />
      <stop offset="100%" stopColor="#FFFFFF" stopOpacity="0" />
    </linearGradient>
  </defs>
);

/** Room "card": wall, floor planks, optional window with a light beam. */
export const RoomShell: React.FC<{w: number; h: number; wall: string; floor: string; window?: boolean; floorH?: number}> = ({w, h, wall, floor, window, floorH = 64}) => (
  <g>
    <rect width={w} height={h} fill={wall} />
    {window && (
      <>
        <polygon points={`${w - 270},${70} ${w - 120},${70} ${w - 60},${h - floorH} ${w - 380},${h - floorH}`} fill="url(#beam)" opacity={0.7} />
        <rect x={w - 270} y={60} width={150} height={176} rx={8} fill="url(#glassG)" stroke={LC.paper} strokeWidth={10} />
        <line x1={w - 195} y1={60} x2={w - 195} y2={236} stroke={LC.paper} strokeWidth={6} />
        <line x1={w - 270} y1={148} x2={w - 120} y2={148} stroke={LC.paper} strokeWidth={6} />
      </>
    )}
    <rect y={h - floorH} width={w} height={floorH} fill={floor} />
    {Array.from({length: Math.ceil(w / 120)}).map((_, i) => (
      <line key={i} x1={i * 120 + (i % 2) * 40} y1={h - floorH} x2={i * 120 + (i % 2) * 40} y2={h} stroke="rgba(22,21,20,0.07)" strokeWidth={2} />
    ))}
    <rect y={h - floorH - 8} width={w} height={8} fill="rgba(22,21,20,0.06)" />
  </g>
);

/** Yük.az van, side view, facing right. Origin bottom-centre on the ground. */
export const Truck: React.FC<{wheel: number; bounce?: number}> = ({wheel, bounce = 0}) => {
  const W = ({x}: {x: number}) => (
    <g transform={`translate(${x} -34)`}>
      <circle r={36} fill={LC.ink} />
      <circle r={18} fill="#A7A29B" />
      <g transform={`rotate(${wheel})`}>
        {[0, 72, 144, 216, 288].map((a) => (
          <line key={a} x1={0} y1={0} x2={0} y2={-16} stroke="#6E6A64" strokeWidth={4} transform={`rotate(${a})`} strokeLinecap="round" />
        ))}
      </g>
      <circle r={5} fill={LC.ink} />
    </g>
  );
  return (
    <g>
      <ellipse cx={0} cy={0} rx={230} ry={12} fill="rgba(22,21,20,0.14)" />
      <g transform={`translate(0 ${bounce})`}>
        <rect x={-222} y={-236} width={304} height={192} rx={16} fill={LC.ink} />
        <rect x={-222} y={-236} width={304} height={10} rx={5} fill="rgba(255,255,255,0.08)" />
        <foreignObject x={-200} y={-186} width={270} height={90}>
          <div style={{display: 'flex', alignItems: 'center', gap: 14, height: 90}}>
            <svg width={60} height={70} viewBox="-30 -35 60 70" style={{overflow: 'visible'}}>
              <polygon points="0,-30 26,-15 0,0 -26,-15" fill={LC.orange} />
              <polygon points="-26,-13 -2,1 -2,30 -26,16" fill="#8A8785" />
              <polygon points="26,-13 2,1 2,30 26,16" fill={LC.orange} />
            </svg>
            <span style={{fontFamily: F.display, fontWeight: 600, fontSize: 40, color: LC.paper, letterSpacing: '-0.02em'}}>
              yük<span style={{color: LC.orange}}>•</span>az
            </span>
          </div>
        </foreignObject>
        <path d="M86 -176 L168 -176 L220 -108 L220 -44 L86 -44 Z" fill={LC.orange} strokeLinejoin="round" />
        <path d="M104 -160 L160 -160 L198 -110 L104 -110 Z" fill="url(#glassG)" />
        <rect x={206} y={-86} width={16} height={12} rx={3} fill={LC.cream} />
        <rect x={-230} y={-54} width={460} height={14} rx={6} fill={LC.ink} />
        <rect x={86} y={-100} width={20} height={4} rx={2} fill="rgba(22,21,20,0.35)" />
      </g>
      <W x={-138} />
      <W x={142} />
    </g>
  );
};

/** A 3D keycap. k = press 0..1. */
export const Key: React.FC<{label: string; w: number; k: number; lit: number; big?: boolean}> = ({label, w, k, lit, big}) => {
  const h = 112;
  const depth = 14;
  return (
    <div style={{position: 'relative', width: w, height: h + depth}}>
      <div style={{position: 'absolute', left: 0, top: depth, width: w, height: h, borderRadius: 24, background: '#D7D1C8', boxShadow: `0 ${18 - k * 10}px ${34 - k * 16}px rgba(22,21,20,${0.18 - k * 0.06})`}} />
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: k * (depth - 3),
          width: w,
          height: h,
          borderRadius: 24,
          background: 'linear-gradient(180deg, #FFFFFF 0%, #F2EEE8 100%)',
          boxShadow: `inset 0 -6px 0 rgba(22,21,20,0.05), inset 0 0 0 ${2 + lit * 2}px rgba(255,76,0,${0.12 + 0.75 * lit})`,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontFamily: big ? F.display : F.sans,
          fontWeight: big ? 700 : 600,
          fontSize: big ? 56 : 40,
          color: lit > 0.5 ? LC.orange : LC.ink,
        }}
      >
        {label}
      </div>
    </div>
  );
};

export const Cursor: React.FC<{x: number; y: number; press?: number; opacity?: number}> = ({x, y, press = 0, opacity = 1}) => (
  <svg width={60} height={80} style={{position: 'absolute', left: x - 4, top: y - 2, overflow: 'visible', opacity}} viewBox="0 0 30 44">
    <g transform={`scale(${1 - press * 0.12})`} style={{filter: 'drop-shadow(0 3px 4px rgba(22,21,20,0.25))'}}>
      <path d="M2 2 L2 34 L10 26.5 L15.5 39 L21 36.5 L15.5 24.5 L26 24.5 Z" fill={LC.ink} stroke={LC.paper} strokeWidth={2.2} strokeLinejoin="round" />
    </g>
  </svg>
);

export const clampK = clamp01;
export {Cube};
