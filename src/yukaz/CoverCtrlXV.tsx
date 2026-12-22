import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Grain} from '../components/primitives';
import {F, LC, SAFE, useBrandFonts} from './brand';
import {Cube, SafeGuides} from './parts';
import {Key, SvgDefs, Truck} from './illustrations';

/** Cover: everything that must read sits inside the 1:1 crop (y 420–1500), left of the action column. */
export const CoverCtrlXV: React.FC<{guides?: boolean}> = ({guides = false}) => {
  useBrandFonts();
  const line = (top: number, text: string, color: string): React.ReactNode => (
    <div style={{position: 'absolute', left: SAFE.left, top, fontFamily: F.display, fontWeight: 700, fontSize: 124, lineHeight: 1, letterSpacing: '-0.035em', color, whiteSpace: 'nowrap'}}>
      {text}
      <span style={{color: LC.orange}}>.</span>
    </div>
  );
  return (
    <AbsoluteFill style={{background: LC.bg, overflow: 'hidden'}}>
      <AbsoluteFill style={{background: `radial-gradient(ellipse 80% 50% at 30% 35%, #FFFFFF 0%, ${LC.bg} 70%)`}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 60% 40% at 85% 80%, rgba(255,76,0,0.10) 0%, rgba(255,76,0,0) 70%)'}} />
      <div style={{position: 'absolute', left: SAFE.left, top: 452, display: 'flex', alignItems: 'center', gap: 18}}>
        <div style={{position: 'relative', width: 60, height: 70}}>
          <Cube x={30} y={35} s={30} gap={LC.bg} />
        </div>
        <span style={{fontFamily: F.display, fontWeight: 600, fontSize: 46, color: LC.ink, letterSpacing: '-0.02em'}}>
          yük<span style={{color: LC.orange}}>•</span>az
        </span>
      </div>
      {line(590, 'Kəs', LC.ink)}
      {line(730, 'Daşı', LC.ink)}
      {line(870, 'Yapışdır', LC.ink)}
      <div style={{position: 'absolute', left: SAFE.left, top: 1050, display: 'flex', alignItems: 'center', gap: 18}}>
        <Key label="Ctrl" w={170} k={0} lit={0} />
        <span style={{fontFamily: F.display, fontWeight: 500, fontSize: 40, color: LC.muted}}>+</span>
        <Key label="X" w={112} k={0} lit={0} big />
        <span style={{fontFamily: F.display, fontWeight: 500, fontSize: 40, color: LC.orange, margin: '0 6px'}}>→</span>
        <Key label="V" w={112} k={1} lit={1} big />
      </div>
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
        <SvgDefs />
        <line x1={0} y1={1420} x2={1080} y2={1420} stroke="rgba(22,21,20,0.14)" strokeWidth={3} />
        <g transform="translate(640 1420) scale(0.78)">
          <Truck wheel={20} />
        </g>
      </svg>
      <Grain frame={0} opacity={0.05} />
      {guides && <SafeGuides />}
    </AbsoluteFill>
  );
};
