import React from 'react';
import {clamp01, easeIn, easeInOut, easeOut, lerp, prog, sp} from '../lib';
import {C, F, PHONE, SAFE} from './brand';
import {BMask, Cube, PhoneIcon, Rise} from './parts';

type S4 = {land: number; line1: number; line2: number; line3: number; pill: number; wa: number; footer: number};
export type CubeFrom = {x: number; y: number; s: number; travelAt: number; assembleAt?: number; tape?: boolean};

/** Logo lockup position: the cube ends up here as the brand mark. */
export const LOCK = {x: 128, y: 350, s: 38};

export const Finale: React.FC<{frame: number; t: number; s4: S4; cube: CubeFrom; hero: boolean}> = ({frame, t, s4, cube, hero}) => {
  const start = cube.assembleAt ?? cube.travelAt;
  if (t < start) return null;

  // cube: optional assembly, then an arced travel into the lockup
  const fk = (i: number) => (cube.assembleAt === undefined ? 1 : sp(frame, cube.assembleAt + i * 0.12, {damping: 10, stiffness: 210, mass: 0.7}));
  const travel = prog(t, cube.travelAt, s4.land, easeInOut);
  const prevTravel = prog(t - 1 / 60, cube.travelAt, s4.land, easeInOut);
  const speed = Math.abs(travel - prevTravel) * 60;
  const cx = lerp(cube.x, LOCK.x, travel);
  const cy = lerp(cube.y, LOCK.y, travel) - Math.sin(travel * Math.PI) * 120;
  const settle = sp(frame, s4.land, {damping: 9, stiffness: 220, mass: 0.7});
  const squash = t > s4.land ? (1 - clamp01(settle)) * 0.18 : 0;
  const cs = lerp(cube.s, LOCK.s, travel) * (1 + squash);

  const word = (st: number, i = 0) => prog(t, st + i * 0.09, st + i * 0.09 + 0.8, easeOut);
  const wordmark = prog(t, s4.land + 0.05, s4.land + 0.7, easeOut);
  const ring = prog(t, s4.land, s4.land + (hero ? 0.9 : 0.6), easeOut);
  const pill = sp(frame, s4.pill, {damping: 14, stiffness: 160, mass: 0.8});
  const shine = prog(t, s4.pill + 0.35, s4.pill + 1.25, easeInOut);
  const wa = prog(t, s4.wa, s4.wa + 0.7, easeOut);
  const footer = prog(t, s4.footer, s4.footer + 0.7, easeOut);
  const breathe = 1 + 0.012 * Math.sin((t - s4.pill) * 2.4) * clamp01(t - s4.pill - 1);

  const big: React.CSSProperties = {
    position: 'absolute',
    left: SAFE.left,
    fontFamily: F.display,
    fontWeight: 700,
    fontSize: 118,
    lineHeight: 1,
    letterSpacing: '-0.03em',
    color: C.cream,
    whiteSpace: 'nowrap',
  };

  return (
    <>
      {t > s4.land && ring < 1 && (
        <div
          style={{
            position: 'absolute',
            left: LOCK.x - 60,
            top: LOCK.y - 60,
            width: 120,
            height: 120,
            borderRadius: 60,
            border: `${hero ? 5 : 3}px solid ${C.orange}`,
            transform: `scale(${1 + ring * (hero ? 5 : 2.6)})`,
            opacity: (1 - ring) * 0.85,
          }}
        />
      )}
      <div style={{filter: speed > 0.4 ? `blur(${Math.min(3, speed * 1.2)}px)` : undefined}}>
        <Cube
          x={cx}
          y={cy}
          s={cs}
          faces={[fk(0), fk(1), fk(2)]}
          tape={cube.tape ? 1 : 0}
          tapeAlpha={1 - prog(t, cube.travelAt, cube.travelAt + 0.35, easeIn)}
        />
      </div>

      <div
        style={{
          position: 'absolute',
          left: LOCK.x + 62,
          top: LOCK.y - 38,
          fontFamily: F.display,
          fontWeight: 600,
          fontSize: 60,
          lineHeight: 1,
          letterSpacing: '-0.02em',
          color: C.cream,
        }}
      >
        <BMask k={wordmark}>
          yük<span style={{color: C.orange}}>•</span>az
        </BMask>
      </div>

      <div style={{...big, top: 560}}>
        <BMask k={word(s4.line1)}>Yükünüz</BMask>
      </div>
      <div style={{...big, top: 700}}>
        <BMask k={word(s4.line2)}>bizə</BMask>
      </div>
      <div style={{...big, top: 840}}>
        <BMask k={word(s4.line3)} style={{color: C.orange}}>
          əmanət!
        </BMask>
      </div>

      <div
        style={{
          position: 'absolute',
          left: SAFE.left,
          top: 1050,
          opacity: clamp01(pill * 1.3),
          transform: `translateY(${(1 - pill) * 40}px) scale(${breathe})`,
          transformOrigin: '0% 50%',
        }}
      >
        <div
          style={{
            position: 'relative',
            overflow: 'hidden',
            display: 'flex',
            alignItems: 'center',
            gap: 26,
            height: 124,
            padding: '0 48px 0 16px',
            borderRadius: 62,
            background: `linear-gradient(180deg, ${C.orangeHi}, ${C.orange})`,
            boxShadow: '0 24px 60px rgba(255,76,0,0.35), inset 0 1px 0 rgba(255,255,255,0.35)',
          }}
        >
          <div style={{width: 92, height: 92, borderRadius: 46, background: C.ink, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <PhoneIcon size={44} color={C.orange} />
          </div>
          <span style={{fontFamily: F.mono, fontWeight: 600, fontSize: 58, color: C.ink, letterSpacing: '-0.01em'}}>{PHONE}</span>
          <div
            style={{
              position: 'absolute',
              top: 0,
              bottom: 0,
              width: 140,
              left: lerp(-200, 760, shine),
              background: 'linear-gradient(100deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.45) 50%, rgba(255,255,255,0) 100%)',
              transform: 'skewX(-18deg)',
            }}
          />
        </div>
      </div>

      <Rise k={wa} style={{position: 'absolute', left: SAFE.left + 8, top: 1210, fontFamily: F.sans, fontWeight: 500, fontSize: 38, color: C.creamDim}}>
        WhatsApp · pulsuz qiymət təklifi
      </Rise>

      <Rise k={footer} style={{position: 'absolute', left: SAFE.left, top: 1340, display: 'flex', alignItems: 'center', gap: 18}}>
        <div style={{width: 56, height: 4, background: C.orange, borderRadius: 2}} />
        <span style={{fontFamily: F.sans, fontWeight: 500, fontSize: 30, color: C.muted}}>Bakı · Sumqayıt · Gəncə · bütün Azərbaycan</span>
      </Rise>
    </>
  );
};
