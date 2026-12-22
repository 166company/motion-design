import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {clamp01, easeIn, easeOut, lerp, prog, sp} from '../lib';
import {Grain} from '../components/primitives';
import timeline from '../../yukaz/timeline-qiymet.json';
import {C, F, SAFE, SAFE_W, useBrandFonts} from './brand';
import {BMask, BrandBackground, Label, Rise, SafeGuides} from './parts';
import {Finale} from './Finale';

export const TL_QIYMET = timeline;
const FPS = timeline.fps;
const CARD = {x: SAFE.left, y: 470, w: SAFE_W, h: 820};
const ROWS: [string, string | null][] = [
  ['Paketləmə', null],
  ['Yükləmə', null],
  ['Çatdırılma', null],
  ['Sığorta', 'pulsuz'],
];
export const STAMP = {x: 655, y: 1262};

export const Stamp: React.FC<{k: number; scale?: number}> = ({k, scale = 1}) => (
  <div
    style={{
      position: 'absolute',
      left: STAMP.x - 270,
      top: STAMP.y - 90,
      width: 540,
      height: 180,
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      border: `7px solid ${C.orange}`,
      borderRadius: 22,
      background: 'rgba(20,19,18,0.92)',
      boxShadow: '0 20px 60px rgba(0,0,0,0.5), 0 0 40px rgba(255,76,0,0.25)',
      fontFamily: F.display,
      fontWeight: 700,
      color: C.orange,
      letterSpacing: '0.06em',
      lineHeight: 1.1,
      opacity: clamp01(k * 2),
      transform: `rotate(-7deg) scale(${lerp(1.9, 1, clamp01(k)) * (k > 1 ? 1 + (k - 1) * 0.6 : 1) * scale})`,
    }}
  >
    <span style={{fontSize: 44}}>ƏLAVƏ ÖDƏNİŞ</span>
    <span style={{fontSize: 60}}>YOXDUR</span>
  </div>
);

const Check: React.FC<{k: number}> = ({k}) => (
  <svg width={54} height={54} viewBox="-27 -27 54 54">
    <circle r={25} fill={C.orange} opacity={clamp01(k * 2)} transform={`scale(${0.6 + 0.4 * clamp01(k * 1.5)})`} />
    <path d="M-11 0 L-3 8 L12 -8" fill="none" stroke={C.ink} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={40} strokeDashoffset={40 * (1 - clamp01(k * 1.6 - 0.4))} />
  </svg>
);

export const QiymetVideo: React.FC<{guides?: boolean}> = ({guides = false}) => {
  useBrandFonts();
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const {s1, s2, s3, s4} = timeline;

  const w = (st: number, i = 0) => prog(t, st + i * 0.09, st + i * 0.09 + 0.8, easeOut);
  const o = (i: number) => prog(t, s1.exit + i * 0.05, s1.exit + 0.42 + i * 0.05, easeIn);
  const sub = prog(t, s1.sub, s1.sub + 0.7, easeOut) * (1 - prog(t, s1.exit, s1.exit + 0.35, easeIn));
  const labelOut = prog(t, s1.exit, s1.exit + 0.35, easeIn);

  const cardIn = prog(t, s2.card, s2.card + 1.0, easeOut);
  const cardOut = prog(t, s2.exit, s2.exit + 0.45, easeIn);
  const count = prog(t, s2.count, s2.countEnd, easeOut);
  const amount = Math.round(20 * count);
  const totalIn = prog(t, s2.total, s2.total + 0.7, easeOut);
  const stamp = sp(frame, s2.stamp, {damping: 8, stiffness: 200, mass: 0.8});
  const stampOut = prog(t, s3.cube - 0.1, s3.cube + 0.25, easeIn);
  const shake = t > s2.stamp + 0.12 && t < s2.stamp + 0.45 ? Math.sin((t - s2.stamp) * 90) * 6 * (1 - (t - s2.stamp - 0.12) / 0.33) : 0;
  const glow = t < s2.card ? 0.25 : t < s2.stamp ? 0.35 : t < s4.land ? 0.65 : 0.5;

  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      <BrandBackground t={t} glow={glow} glowY={t < s2.stamp ? 40 : 52} />

      {t < s1.exit + 0.6 && (
        <>
          <Label text="YÜK.AZ  ·  QİYMƏT" style={{position: 'absolute', left: SAFE.left, top: 320, opacity: 1 - labelOut}} />
          <div style={{position: 'absolute', left: SAFE.left, top: 560, fontFamily: F.display, fontWeight: 700, fontSize: 138, lineHeight: 1, letterSpacing: '-0.035em', color: C.cream}}>
            <BMask k={w(s1.line1)} out={o(0)}>
              Sürpriz
            </BMask>
          </div>
          <div style={{position: 'absolute', left: SAFE.left, top: 720, fontFamily: F.display, fontWeight: 700, fontSize: 138, lineHeight: 1, letterSpacing: '-0.035em', color: C.orange}}>
            <BMask k={w(s1.line2)} out={o(1)}>
              ödəniş?
            </BMask>
          </div>
          <Rise k={sub} style={{position: 'absolute', left: SAFE.left + 6, top: 960, fontFamily: F.sans, fontWeight: 500, fontSize: 46, lineHeight: 1.35, color: C.creamDim}}>
            Qiymət əvvəlcədən
            <br />
            razılaşdırılır.
          </Rise>
        </>
      )}

      {t > s2.card - 0.05 && t < s2.exit + 0.5 && (
        <div
          style={{
            position: 'absolute',
            left: CARD.x,
            top: CARD.y,
            width: CARD.w,
            height: CARD.h,
            borderRadius: 40,
            background: `linear-gradient(180deg, ${C.panelHi}, ${C.panel})`,
            border: `2px solid ${C.lineHi}`,
            boxShadow: '0 40px 90px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.05)',
            opacity: cardIn * (1 - cardOut),
            transform: `translateY(${(1 - cardIn) * 80 - cardOut * 60}px) translateX(${shake}px) scale(${0.96 + 0.04 * cardIn})`,
            padding: '56px 56px',
            boxSizing: 'border-box',
          }}
        >
          <Label text="KÖÇ TƏKLİFİ" />
          <div style={{marginTop: 36, borderTop: `3px dashed ${C.lineHi}`}} />
          {ROWS.map(([name, value], i) => {
            const k = prog(t, s2.rows[i], s2.rows[i] + 0.6, easeOut);
            const ck = prog(t, s2.rows[i] + 0.2, s2.rows[i] + 0.75, easeOut);
            return (
              <div
                key={i}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  height: 92,
                  borderBottom: `2px solid ${C.line}`,
                  opacity: k,
                  transform: `translateX(${(1 - k) * -30}px)`,
                }}
              >
                <span style={{fontFamily: F.sans, fontWeight: 600, fontSize: 44, color: C.cream}}>{name}</span>
                {value ? (
                  <span style={{fontFamily: F.display, fontWeight: 600, fontSize: 36, color: C.orange, opacity: ck}}>{value}</span>
                ) : (
                  <Check k={ck} />
                )}
              </div>
            );
          })}
          <div style={{marginTop: 34, display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between', opacity: totalIn, transform: `translateY(${(1 - totalIn) * 20}px)`}}>
            <div>
              <div style={{fontFamily: F.display, fontWeight: 500, fontSize: 20, letterSpacing: '0.24em', color: C.muted}}>MİNİMUM</div>
              <div style={{marginTop: 10, fontFamily: F.sans, fontWeight: 500, fontSize: 40, color: C.creamDim}}>Bakı daxili</div>
            </div>
            <div style={{display: 'flex', alignItems: 'baseline', gap: 14}}>
              <span style={{fontFamily: F.display, fontWeight: 700, fontSize: 112, lineHeight: 1, letterSpacing: '-0.04em', color: C.cream, minWidth: 150, textAlign: 'right'}}>{amount}</span>
              <span style={{fontFamily: F.sans, fontWeight: 600, fontSize: 38, color: C.creamDim}}>AZN-dən</span>
            </div>
          </div>
        </div>
      )}

      {t > s2.stamp - 0.02 && t < s3.cube + 0.3 && <Stamp k={stamp} scale={1 - stampOut} />}
      {t > s2.stamp && t < s2.stamp + 0.7 && (
        <div
          style={{
            position: 'absolute',
            left: STAMP.x - 300,
            top: STAMP.y - 120,
            width: 600,
            height: 240,
            borderRadius: 40,
            border: `4px solid ${C.orange}`,
            transform: `rotate(-7deg) scale(${1 + prog(t, s2.stamp + 0.1, s2.stamp + 0.7, easeOut) * 0.5})`,
            opacity: (1 - prog(t, s2.stamp + 0.1, s2.stamp + 0.7)) * 0.8 * (t > s2.stamp + 0.1 ? 1 : 0),
          }}
        />
      )}

      <Finale frame={frame} t={t} s4={s4} cube={{x: STAMP.x, y: STAMP.y, s: 80, assembleAt: s3.cube, travelAt: s3.cube + 0.55}} hero={false} />

      <Grain frame={frame} opacity={0.08} />
      {guides && <SafeGuides />}
    </AbsoluteFill>
  );
};
