import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {clamp01, easeIn, easeInOut, easeOut, lerp, prog, sp} from '../lib';
import {Grain, Roll} from '../components/primitives';
import timeline from '../../yukaz/timeline-tecili.json';
import {C, F, SAFE, SAFE_CX, useBrandFonts} from './brand';
import {BMask, BrandBackground, Cube, Label, Rise, SafeGuides} from './parts';
import {Finale} from './Finale';

export const TL_TECILI = timeline;
const FPS = timeline.fps;
const CENTER = {x: SAFE_CX, y: 760};
const R = 270;
const CUBE_S = 200;
const STEPS = ['Paketləmə', 'Yükləmə', 'Çatdırılma'];

export const TeciliVideo: React.FC<{guides?: boolean}> = ({guides = false}) => {
  useBrandFonts();
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const {s1, s2, s3, s4} = timeline;

  // ---------- scene 1: hook ----------
  const w = (st: number, i = 0) => prog(t, st + i * 0.09, st + i * 0.09 + 0.8, easeOut);
  const o = (i: number) => prog(t, s1.exit + i * 0.05, s1.exit + 0.42 + i * 0.05, easeIn);
  const sub = prog(t, s1.sub, s1.sub + 0.7, easeOut) * (1 - prog(t, s1.exit, s1.exit + 0.35, easeIn));
  const labelOut = prog(t, s1.exit, s1.exit + 0.35, easeIn);

  // ---------- scene 2: 24-hour ring ----------
  const ringIn = sp(frame, s2.ring, {damping: 15, stiffness: 150});
  const sweep = prog(t, s2.sweepStart, s2.sweepEnd, easeInOut);
  const collapse = prog(t, s2.exit, s2.exit + 0.45, easeIn);
  const rr = R * (0.6 + 0.4 * ringIn) * (1 - collapse);
  const hours = Math.min(24, Math.floor(sweep * 24.999));
  const roll = prog(t, s2.roll, s2.roll + 0.55, easeInOut);
  const lineOut = (i: number) => prog(t, s2.exit - 0.15 + i * 0.05, s2.exit + 0.25 + i * 0.05, easeIn);
  const centerOut = prog(t, s2.exit - 0.2, s2.exit + 0.1, easeIn);
  const circ = 2 * Math.PI * rr;

  // ---------- scene 3: the box packs itself ----------
  const faces = s3.faces.map((f) => sp(frame, f, {damping: 10, stiffness: 210, mass: 0.7})) as [number, number, number];
  const tape = prog(t, s3.tape, s3.tape + 0.7, easeInOut);
  const dot = t > s2.exit && t < s3.faces[0] + 0.15 ? clamp01((t - s2.exit) / 0.3) * (1 - prog(t, s3.faces[0], s3.faces[0] + 0.15)) : 0;
  const glow = t < s2.ring ? 0.25 : t < s3.cube ? 0.15 + 0.6 * sweep : t < s4.land ? 0.6 : 0.5;

  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      <BrandBackground t={t} glow={glow} glowY={t < s4.land - 0.3 ? 40 : 35} />

      {/* scene 1 */}
      {t < s1.exit + 0.6 && (
        <>
          <Label text="YÜK.AZ  ·  7/24" style={{position: 'absolute', left: SAFE.left, top: 320, opacity: 1 - labelOut}} />
          <div style={{position: 'absolute', left: SAFE.left, top: 560, fontFamily: F.display, fontWeight: 700, fontSize: 160, lineHeight: 1, letterSpacing: '-0.035em', color: C.cream}}>
            <BMask k={w(s1.line1)} out={o(0)}>
              Təcili
            </BMask>
          </div>
          <div style={{position: 'absolute', left: SAFE.left, top: 740, fontFamily: F.display, fontWeight: 700, fontSize: 160, lineHeight: 1, letterSpacing: '-0.035em', color: C.orange}}>
            <BMask k={w(s1.line2)} out={o(1)}>
              köç?
            </BMask>
          </div>
          <Rise k={sub} style={{position: 'absolute', left: SAFE.left + 6, top: 980, fontFamily: F.sans, fontWeight: 500, fontSize: 46, lineHeight: 1.35, color: C.creamDim}}>
            İstənilən gün,
            <br />
            istənilən saat.
          </Rise>
        </>
      )}

      {/* scene 2 */}
      {t > s2.ring - 0.05 && t < s2.exit + 0.5 && (
        <>
          <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, opacity: clamp01(ringIn * 1.5)}}>
            <g transform={`translate(${CENTER.x} ${CENTER.y})`}>
              <circle r={rr} fill="none" stroke={C.faint} strokeWidth={10} />
              <circle
                r={rr}
                fill="none"
                stroke={C.orange}
                strokeWidth={10}
                strokeLinecap="round"
                strokeDasharray={`${circ * sweep} ${circ}`}
                transform="rotate(-90)"
                style={{filter: 'drop-shadow(0 0 14px rgba(255,76,0,0.6))'}}
              />
              {Array.from({length: 24}).map((_, i) => {
                const lit = sweep * 24 > i;
                const major = i % 6 === 0;
                return (
                  <line
                    key={i}
                    x1={0}
                    y1={-rr + 34}
                    x2={0}
                    y2={-rr + 34 + (major ? 30 : 16) * (1 - collapse)}
                    transform={`rotate(${i * 15})`}
                    stroke={lit ? C.orangeHi : C.muted}
                    strokeWidth={major ? 6 : 3}
                    strokeLinecap="round"
                    opacity={1 - collapse}
                  />
                );
              })}
              <g transform={`rotate(${sweep * 360})`} opacity={sweep > 0 ? 1 : 0}>
                <circle cx={0} cy={-rr} r={16} fill={C.cream} stroke={C.orange} strokeWidth={5} />
              </g>
            </g>
          </svg>
          <div
            style={{
              position: 'absolute',
              left: CENTER.x - 250,
              width: 500,
              top: CENTER.y - 90,
              textAlign: 'center',
              opacity: clamp01(ringIn * 1.5) * (1 - centerOut),
            }}
          >
            <div style={{fontFamily: F.mono, fontWeight: 600, fontSize: 140, lineHeight: 1, color: C.cream, letterSpacing: '-0.04em'}}>
              <Roll a={String(hours).padStart(2, '0')} b={<span style={{color: C.orange}}>7/24</span>} k={roll} />
            </div>
            <div style={{marginTop: 18, fontFamily: F.display, fontWeight: 500, fontSize: 22, letterSpacing: '0.3em', color: C.muted}}>
              {roll < 0.5 ? 'SAAT' : 'HƏR GÜN'}
            </div>
          </div>
          <div style={{position: 'absolute', left: SAFE.left, width: SAFE.right - SAFE.left, top: 1140, textAlign: 'center', fontFamily: F.display, fontWeight: 700, fontSize: 84, lineHeight: 1, letterSpacing: '-0.03em', color: C.cream}}>
            <BMask k={w(s2.line1)} out={lineOut(0)}>
              Gecə də,
            </BMask>
          </div>
          <div style={{position: 'absolute', left: SAFE.left, width: SAFE.right - SAFE.left, top: 1250, textAlign: 'center', fontFamily: F.display, fontWeight: 700, fontSize: 84, lineHeight: 1, letterSpacing: '-0.03em', color: C.cream}}>
            <BMask k={w(s2.line2)} out={lineOut(1)}>
              <span style={{color: C.orange}}>gündüz</span> də.
            </BMask>
          </div>
        </>
      )}

      {/* scene 3 */}
      {dot > 0 && (
        <div style={{position: 'absolute', left: CENTER.x - 14, top: CENTER.y - 14, width: 28, height: 28, borderRadius: 14, background: C.orange, opacity: dot, boxShadow: '0 0 30px rgba(255,76,0,0.8)'}} />
      )}
      {t > s3.cube && t < s3.exit + 0.06 && <Cube x={CENTER.x} y={CENTER.y} s={CUBE_S} faces={faces} tape={tape} />}
      {t > s3.chips[0] - 0.05 && t < s3.exit + 0.5 &&
        STEPS.map((label, i) => {
          const k = prog(t, s3.chips[i], s3.chips[i] + 0.7, easeOut);
          const out = prog(t, s3.exit - 0.25 + i * 0.05, s3.exit + 0.1 + i * 0.05, easeIn);
          return (
            <div
              key={i}
              style={{
                position: 'absolute',
                left: SAFE.left,
                top: 1100 + i * 112,
                width: SAFE.right - SAFE.left,
                display: 'flex',
                alignItems: 'baseline',
                gap: 28,
                paddingBottom: 18,
                borderBottom: `2px solid ${C.line}`,
                opacity: k * (1 - out),
                transform: `translateX(${(1 - k) * -40 + out * 30}px)`,
              }}
            >
              <span style={{fontFamily: F.mono, fontWeight: 600, fontSize: 30, color: C.orange}}>0{i + 1}</span>
              <span style={{fontFamily: F.display, fontWeight: 600, fontSize: 60, lineHeight: 1, letterSpacing: '-0.02em', color: C.cream}}>{label}</span>
            </div>
          );
        })}

      {/* scene 4 */}
      <Finale frame={frame} t={t} s4={s4} cube={{x: CENTER.x, y: CENTER.y, s: CUBE_S, travelAt: s3.exit, tape: true}} hero />

      <Grain frame={frame} opacity={0.08} />
      {guides && <SafeGuides />}
    </AbsoluteFill>
  );
};
