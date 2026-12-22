import React from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import {clamp01} from '../lib';
import {C, CROP_11, CROP_34, F, H, SAFE, W} from './brand';

/** Masked reveal with room for Azerbaijani diacritics (İ, Ö, Ü, Ç, Ş tails). */
export const BMask: React.FC<{k: number; out?: number; children: React.ReactNode; style?: React.CSSProperties; tilt?: number}> = ({
  k,
  out = 0,
  children,
  style,
  tilt = 4,
}) => (
  <span style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom', padding: '0.24em 0.08em 0.24em', margin: '-0.24em -0.08em -0.24em'}}>
    <span
      style={{
        display: 'inline-block',
        transform: `translateY(${((1 - k) - out) * 135}%) rotate(${(1 - k) * tilt}deg)`,
        transformOrigin: '0% 100%',
        ...style,
      }}
    >
      {children}
    </span>
  </span>
);

/** Fade-up with a touch of blur, for supporting lines. */
export const Rise: React.FC<{k: number; children: React.ReactNode; style?: React.CSSProperties}> = ({k, children, style}) => (
  <div
    style={{
      opacity: k,
      transform: `translateY(${(1 - k) * 22}px)`,
      filter: k < 1 ? `blur(${(1 - k) * 5}px)` : undefined,
      ...style,
    }}
  >
    {children}
  </div>
);

/** The Yük.az isometric cube. Faces arrive from an exploded state; `tape` draws a strip over top and right face. */
export const Cube: React.FC<{
  x: number;
  y: number;
  s: number;
  faces?: [number, number, number];
  tape?: number;
  tapeAlpha?: number;
  gap?: string;
}> = ({x, y, s, faces = [1, 1, 1], tape = 0, tapeAlpha = 1, gap = C.bg}) => {
  const a = s * 0.866;
  const h = s / 2;
  const pts = (p: number[][]) => p.map((q) => q.join(',')).join(' ');
  const top = [[0, -s], [a, -h], [0, 0], [-a, -h]];
  const left = [[-a, -h], [0, 0], [0, s], [-a, h]];
  const right = [[a, -h], [0, 0], [0, s], [a, h]];
  const off = [
    [0, -1],
    [-0.866, 0.5],
    [0.866, 0.5],
  ];
  const fills = [C.orange, C.grey, C.orange];
  const tapeLen = Math.hypot(a, s * 0.5) + s;
  return (
    <svg
      width={s * 4}
      height={s * 4}
      viewBox={`${-s * 2} ${-s * 2} ${s * 4} ${s * 4}`}
      style={{position: 'absolute', left: x - s * 2, top: y - s * 2, overflow: 'visible'}}
    >
      {[top, left, right].map((f, i) => {
        const k = faces[i];
        if (k <= 0.001) return null;
        const d = (1 - k) * s * 0.9;
        return (
          <polygon
            key={i}
            points={pts(f)}
            fill={fills[i]}
            stroke={gap}
            strokeWidth={s * 0.07}
            strokeLinejoin="round"
            opacity={clamp01(k * 1.4)}
            transform={`translate(${off[i][0] * d} ${off[i][1] * d})`}
          />
        );
      })}
      {tape > 0.001 && (
        <polyline
          points={pts([[-a / 2, -0.75 * s], [a / 2, -0.25 * s], [a / 2, 0.75 * s]])}
          fill="none"
          stroke={`rgba(246,243,238,${0.88 * tapeAlpha})`}
          strokeWidth={s * 0.13}
          strokeLinejoin="round"
          strokeDasharray={tapeLen}
          strokeDashoffset={tapeLen * (1 - tape)}
        />
      )}
    </svg>
  );
};

/** Small tracked label with a cube mark. */
export const Label: React.FC<{text: string; style?: React.CSSProperties; color?: string}> = ({text, style, color = C.creamDim}) => (
  <div style={{display: 'flex', alignItems: 'center', gap: 18, ...style}}>
    <div style={{position: 'relative', width: 30, height: 30}}>
      <Cube x={15} y={15} s={14} />
    </div>
    <span style={{fontFamily: F.display, fontWeight: 500, fontSize: 22, letterSpacing: '0.24em', color}}>{text}</span>
  </div>
);

export const BrandBackground: React.FC<{t: number; glow: number; glowX?: number; glowY?: number}> = ({t, glow, glowX = 50, glowY = 42}) => {
  const {width, height} = useVideoConfig();
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 75% 45% at ${glowX}% ${glowY}%, rgba(255,76,0,${0.05 + 0.17 * glow}) 0%, rgba(255,76,0,0) 70%)`,
        }}
      />
      <svg width={width} height={height} style={{position: 'absolute', inset: 0}}>
        <defs>
          <pattern id="ydots" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform={`translate(${-t * 4} ${-t * 8})`}>
            <circle cx="20" cy="20" r="1.2" fill="rgba(246,243,238,0.12)" />
          </pattern>
          <radialGradient id="ygridFade" cx="50%" cy="45%" r="60%">
            <stop offset="0%" stopColor="#fff" stopOpacity="1" />
            <stop offset="75%" stopColor="#fff" stopOpacity="0.25" />
            <stop offset="100%" stopColor="#fff" stopOpacity="0" />
          </radialGradient>
          <mask id="ygridMask">
            <rect width={width} height={height} fill="url(#ygridFade)" />
          </mask>
        </defs>
        <rect width={width} height={height} fill="url(#ydots)" mask="url(#ygridMask)" />
      </svg>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 90% 70% at 50% 45%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.6) 100%)'}} />
    </AbsoluteFill>
  );
};

/** Review overlay: Instagram UI zones in red, cover crops dashed. Never on in a final render. */
export const SafeGuides: React.FC = () => {
  const zone = (s: React.CSSProperties) => <div style={{position: 'absolute', background: 'rgba(255,0,60,0.22)', ...s}} />;
  const dash = (y: number, label: string) => (
    <div style={{position: 'absolute', left: 0, width: W, top: y, borderTop: '3px dashed rgba(0,220,255,0.8)'}}>
      <span style={{fontFamily: F.mono, fontSize: 22, color: 'rgba(0,220,255,0.9)', marginLeft: 8}}>{label}</span>
    </div>
  );
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {zone({left: 0, top: 0, width: W, height: SAFE.top})}
      {zone({left: 0, top: SAFE.bottom, width: W, height: H - SAFE.bottom})}
      {zone({left: SAFE.right, top: SAFE.top, width: W - SAFE.right, height: SAFE.bottom - SAFE.top})}
      {zone({left: 0, top: SAFE.top, width: SAFE.left, height: SAFE.bottom - SAFE.top})}
      {dash(CROP_34.top, '3:4')}
      {dash(CROP_34.bottom, '3:4')}
      {dash(CROP_11.top, '1:1')}
      {dash(CROP_11.bottom, '1:1')}
    </AbsoluteFill>
  );
};

export const PhoneIcon: React.FC<{size: number; color: string}> = ({size, color}) => (
  <svg width={size} height={size} viewBox="0 0 24 24">
    <path
      d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"
      fill={color}
    />
  </svg>
);
