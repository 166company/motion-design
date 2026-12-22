import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {clamp01, easeIn, easeInOut, easeOut, lerp, prog, sp} from '../lib';
import {Grain} from '../components/primitives';
import timeline from '../../yukaz/timeline-ctrlxv.json';
import {F, LC, PHONE, SAFE, SAFE_CX, useBrandFonts} from './brand';
import {BMask, Cube, PhoneIcon, Rise, SafeGuides} from './parts';
import {Cursor, Item, ItemKind, Key, RoomShell, SvgDefs, Truck} from './illustrations';

export const TL_CTRLXV = timeline;
const FPS = timeline.fps;
const ROOM = {y: 600, w: 840, h: 410};
const GROUND = 1232;
const PARK = SAFE_CX;
const WHEEL_R = 36;

type Spot = {kind: ItemKind; a: [number, number]; b: [number, number]; s?: number};
// a: old room, b: new room (room-local; floor items at floor line y=346)
const ITEMS: Spot[] = [
  {kind: 'frame', a: [205, 118], b: [330, 112]},
  {kind: 'lamp', a: [92, 346], b: [512, 346]},
  {kind: 'sofa', a: [345, 346], b: [330, 346]},
  {kind: 'plant', a: [565, 346], b: [745, 346]},
  {kind: 'boxes', a: [728, 346], b: [96, 346]},
];

const HEADS = [
  {text: 'Ev köçü', end: '?', sub: 'Əslində çox sadədir.'},
  {text: 'Kəs', end: '.', sub: 'Hər əşya ehtiyatla paketlənir.'},
  {text: 'Daşı', end: '.', sub: 'Təlimli komanda, sığortalı yol.'},
  {text: 'Yapışdır', end: '.', sub: 'Yeni evdə, öz yerində.'},
];

export const CtrlXVVideo: React.FC<{guides?: boolean}> = ({guides = false}) => {
  useBrandFonts();
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const {s1, s2, s3, s4, s5} = timeline;

  // ---------- camera pan between the two homes ----------
  const pan = prog(t, s3.pan, s3.panEnd, easeInOut);
  const oldX = SAFE.left - 1080 * pan;
  const newX = SAFE.left + 1080 - 1080 * pan;

  // ---------- truck ----------
  const tIn = prog(t, s2.truckIn, s2.truckStop, easeOut);
  const tOut = prog(t, s4.truckOut, s4.truckOut + 0.6, easeIn);
  const tPass = prog(t, s5.curtain, s5.curtainEnd, easeInOut);
  const truckX = t < s4.truckOut ? lerp(-420, PARK, tIn) : t < s5.curtain ? lerp(PARK, 1560, tOut) : lerp(-280, 1620, tPass);
  const dist = (PARK + 420) * tIn + 1080 * pan + (1560 - PARK) * tOut + 1900 * tPass;
  const wheel = (dist / WHEEL_R) * (180 / Math.PI);
  const moving = (t > s2.truckIn && t < s2.truckStop) || (t > s3.pan && t < s3.panEnd) || t > s4.truckOut;
  const bounce = moving ? Math.sin(t * 38) * 1.6 : Math.sin(t * 55) * 0.5;
  const door = {x: truckX - 150, y: GROUND - 140};

  // ---------- cursor + marquee ----------
  const mStart = {x: 112, y: 616};
  const mEnd = {x: 914, y: 996};
  const cIn = prog(t, s1.cursorIn, s1.dragStart, easeOut);
  const drag = prog(t, s1.dragStart, s1.dragEnd, easeInOut);
  const cAway = prog(t, s1.dragEnd + 0.25, s1.dragEnd + 0.75, easeIn);
  const cx = t < s1.dragStart ? lerp(980, mStart.x, cIn) : lerp(lerp(mStart.x, mEnd.x, drag), 1100, cAway);
  const cy = t < s1.dragStart ? lerp(1460, mStart.y, cIn) : lerp(lerp(mStart.y, mEnd.y, drag), 1500, cAway);
  const press = t > s1.dragStart - 0.05 && t < s1.dragEnd + 0.05 ? 1 : 0;
  const marquee = t > s1.dragStart && t < s2.cut + 0.6 ? 1 - prog(t, s2.cut, s2.cut + 0.4, easeIn) : 0;

  // ---------- items ----------
  const flights = ITEMS.map((it, i) => {
    const c0 = s2.cut + i * 0.14;
    const p0 = s4.paste + i * 0.14;
    const cut = prog(t, c0, c0 + 0.55, easeInOut);
    const paste = prog(t, p0, p0 + 0.5, easeOut);
    const pop = sp(frame, p0 + 0.35, {damping: 9, stiffness: 220, mass: 0.6});
    const A = {x: oldX + it.a[0], y: ROOM.y + it.a[1]};
    const B = {x: newX + it.b[0], y: ROOM.y + it.b[1]};
    let x = A.x, y = A.y, s = 1, o = 1, show = true;
    if (t >= c0 && t < p0) {
      x = lerp(A.x, door.x, cut);
      y = lerp(A.y, door.y, cut) - Math.sin(cut * Math.PI) * 160;
      s = lerp(1, 0.22, cut);
      o = 1 - prog(t, c0 + 0.42, c0 + 0.55);
      show = cut < 1;
    } else if (t >= p0) {
      x = lerp(door.x, B.x, paste);
      y = lerp(door.y, B.y, paste) - Math.sin(paste * Math.PI) * 180;
      s = lerp(0.22, 1, paste) * (paste >= 1 ? 1 + (1 - clamp01(pop)) * 0.08 : 1);
      o = clamp01(paste * 4);
    }
    return {it, x, y, s, o, show, cutStarted: t >= c0};
  });

  // ---------- keys ----------
  const keysA = sp(frame, s2.keys, {damping: 14, stiffness: 160}) * (1 - prog(t, s2.keysOut, s2.keysOut + 0.35, easeIn));
  const keysB = sp(frame, s4.keys, {damping: 14, stiffness: 160}) * (1 - prog(t, s4.keysOut, s4.keysOut + 0.35, easeIn));
  const pressK = (down: number, up: number) => prog(t, down, down + 0.08, easeOut) * (1 - prog(t, up, up + 0.12, easeOut));
  const showA = t < s3.pan;
  const keysK = showA ? keysA : keysB;
  const kd = showA ? s2 : s4;
  const ctrlK = pressK(kd.ctrl, kd.release + 0.05);
  const letterK = pressK(kd.key, kd.release);

  // ---------- headline states ----------
  const heads = [
    {in: s1.head, out: s1.exit},
    {in: s2.head, out: s2.exit},
    {in: s3.head, out: s3.exit},
    {in: s4.head, out: s4.exit},
  ];
  const step = t < s2.head ? 0 : t < s3.head ? 1 : t < s4.head ? 2 : 3;

  // ---------- finale ----------
  const curtainW = t > s5.curtain ? Math.max(0, truckX - 200) : 0;
  const finale = t > s5.curtainEnd - 0.1;
  const w = (st: number, i = 0) => prog(t, st + i * 0.09, st + i * 0.09 + 0.8, easeOut);
  const lock = prog(t, s5.lockup, s5.lockup + 0.7, easeOut);
  const pill = sp(frame, s5.pill, {damping: 14, stiffness: 160, mass: 0.8});
  const lampGlow = prog(t, s4.paste + 0.6, s4.paste + 1.4, easeOut);
  const counterIn = prog(t, s2.head, s2.head + 0.5, easeOut) * (1 - prog(t, s4.exit, s4.exit + 0.3, easeIn));

  return (
    <AbsoluteFill style={{background: LC.bg, overflow: 'hidden'}}>
      {/* paper background: soft warm light + faint grid */}
      <AbsoluteFill style={{background: `radial-gradient(ellipse 80% 50% at 30% 30%, #FFFFFF 0%, ${LC.bg} 70%)`}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 60% 40% at 85% 75%, rgba(255,76,0,0.07) 0%, rgba(255,76,0,0) 70%)'}} />

      {/* top label + step counter */}
      <div style={{position: 'absolute', left: SAFE.left, right: 1080 - SAFE.right, top: 296, display: 'flex', justifyContent: 'space-between', alignItems: 'center', opacity: 1 - prog(t, s4.exit, s4.exit + 0.3, easeIn)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
          <div style={{position: 'relative', width: 30, height: 30}}>
            <Cube x={15} y={15} s={14} gap={LC.bg} />
          </div>
          <span style={{fontFamily: F.display, fontWeight: 500, fontSize: 22, letterSpacing: '0.24em', color: LC.inkDim}}>YÜK.AZ · EV KÖÇÜ</span>
        </div>
        <span style={{fontFamily: F.mono, fontWeight: 600, fontSize: 24, color: LC.muted, opacity: counterIn}}>
          <span style={{color: LC.orange}}>0{Math.max(1, step)}</span> / 03
        </span>
      </div>

      {/* headlines */}
      {HEADS.map((h, i) => {
        const hs = heads[i];
        if (t < hs.in - 0.05 || t > hs.out + 0.6) return null;
        const k = w(hs.in);
        const out = prog(t, hs.out, hs.out + 0.4, easeIn);
        const sub = prog(t, hs.in + 0.35, hs.in + 1.0, easeOut) * (1 - prog(t, hs.out - 0.05, hs.out + 0.25, easeIn));
        return (
          <React.Fragment key={i}>
            <div style={{position: 'absolute', left: SAFE.left, top: 372, fontFamily: F.display, fontWeight: 700, fontSize: 108, lineHeight: 1, letterSpacing: '-0.035em', color: LC.ink, whiteSpace: 'nowrap'}}>
              <BMask k={k} out={out}>
                {h.text}
                <span style={{color: LC.orange}}>{h.end}</span>
              </BMask>
            </div>
            <Rise k={sub} style={{position: 'absolute', left: SAFE.left + 4, top: 506, fontFamily: F.sans, fontWeight: 500, fontSize: 38, color: LC.inkDim}}>
              {h.sub}
            </Rise>
          </React.Fragment>
        );
      })}

      {/* the two homes + ground */}
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
        <SvgDefs />
        <defs>
          <clipPath id="roomA">
            <rect x={oldX} y={ROOM.y} width={ROOM.w} height={ROOM.h} rx={34} />
          </clipPath>
          <clipPath id="roomB">
            <rect x={newX} y={ROOM.y} width={ROOM.w} height={ROOM.h} rx={34} />
          </clipPath>
        </defs>
        {[{x: oldX, clip: 'roomA', wall: LC.wallA, floor: LC.floorA, win: false}, {x: newX, clip: 'roomB', wall: LC.wallB, floor: LC.floorB, win: true}].map((r) =>
          r.x > -900 && r.x < 1080 ? (
            <g key={r.clip}>
              <rect x={r.x} y={ROOM.y + 26} width={ROOM.w} height={ROOM.h} rx={34} fill="rgba(22,21,20,0.08)" style={{filter: 'blur(18px)'}} />
              <g clipPath={`url(#${r.clip})`}>
                <g transform={`translate(${r.x} ${ROOM.y})`}>
                  <RoomShell w={ROOM.w} h={ROOM.h} wall={r.wall} floor={r.floor} window={r.win} />
                </g>
              </g>
            </g>
          ) : null,
        )}
        {/* ghosts left behind in the old home */}
        <g clipPath="url(#roomA)">
          {flights.map((f, i) => (f.cutStarted ? <g key={i} transform={`translate(${oldX + f.it.a[0]} ${ROOM.y + f.it.a[1]})`} opacity={prog(t, s2.cut + i * 0.14, s2.cut + i * 0.14 + 0.3)}><Item kind={f.it.kind} ghost /></g> : null))}
        </g>
        {/* ground line with road dashes that scroll with the camera */}
        <line x1={0} y1={GROUND} x2={1080} y2={GROUND} stroke="rgba(22,21,20,0.14)" strokeWidth={3} />
        {Array.from({length: 14}).map((_, i) => {
          const x = ((i * 120 - 1080 * pan - 600 * tIn) % 1680 + 1680) % 1680 - 300;
          return <rect key={i} x={x} y={GROUND + 18} width={56} height={6} rx={3} fill="rgba(22,21,20,0.10)" />;
        })}
        {/* items: in place, in flight, pasted */}
        {flights.map((f, i) =>
          f.show ? (
            <g key={i} transform={`translate(${f.x} ${f.y}) scale(${f.s})`} opacity={f.o}>
              <Item kind={f.it.kind} glow={f.it.kind === 'lamp' ? lampGlow : 0} />
            </g>
          ) : null,
        )}
        {/* marquee selection */}
        {marquee > 0 && (
          <rect
            x={mStart.x}
            y={mStart.y}
            width={Math.max(0, lerp(mStart.x, mEnd.x, drag) - mStart.x)}
            height={Math.max(0, lerp(mStart.y, mEnd.y, drag) - mStart.y)}
            fill="rgba(255,76,0,0.07)"
            stroke={LC.orange}
            strokeWidth={4}
            strokeDasharray="16 10"
            strokeDashoffset={-t * 60}
            rx={6}
            opacity={marquee}
          />
        )}
        {/* orange curtain pulled by the van */}
        {curtainW > 0 && <rect x={0} y={0} width={curtainW} height={1920} fill={LC.orange} />}
        <g transform={`translate(${truckX} ${GROUND})`}>
          <Truck wheel={wheel} bounce={bounce} />
        </g>
      </svg>

      {t > s1.cursorIn && t < s1.dragEnd + 0.8 && <Cursor x={cx} y={cy} press={press} opacity={1 - cAway} />}

      {/* keycaps */}
      {keysK > 0.001 && (
        <div style={{position: 'absolute', left: 0, width: 1080 - (1080 - SAFE.right) + SAFE.left, top: 1300, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 22, opacity: clamp01(keysK * 1.4), transform: `translateY(${(1 - keysK) * 40}px)`}}>
          <Key label="Ctrl" w={190} k={ctrlK} lit={ctrlK} />
          <span style={{fontFamily: F.display, fontWeight: 500, fontSize: 44, color: LC.muted}}>+</span>
          <Key label={showA ? 'X' : 'V'} w={122} k={letterK} lit={letterK} big />
        </div>
      )}

      {/* finale on orange */}
      {finale && (
        <>
          <AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 45% at 30% 30%, rgba(255,255,255,0.16) 0%, rgba(255,255,255,0) 70%)'}} />
          <div style={{position: 'absolute', left: SAFE.left, top: 312, display: 'flex', alignItems: 'center', gap: 20}}>
            <div style={{position: 'relative', width: 70, height: 80, opacity: lock, transform: `scale(${0.6 + 0.4 * lock})`}}>
              <svg width={70} height={80} viewBox="-35 -40 70 80">
                <polygon points="0,-34 29,-17 0,0 -29,-17" fill={LC.paper} />
                <polygon points="-29,-14 -2,1 -2,34 -29,18" fill={LC.ink} />
                <polygon points="29,-14 2,1 2,34 29,18" fill="rgba(255,255,255,0.82)" />
              </svg>
            </div>
            <span style={{fontFamily: F.display, fontWeight: 600, fontSize: 56, color: LC.paper, letterSpacing: '-0.02em'}}>
              <BMask k={lock}>
                yük<span style={{color: LC.ink}}>•</span>az
              </BMask>
            </span>
          </div>
          {['Kəs.', 'Daşı.', 'Yapışdır.'].map((word, i) => (
            <div key={i} style={{position: 'absolute', left: SAFE.left, top: 500 + i * 130, fontFamily: F.display, fontWeight: 700, fontSize: 112, lineHeight: 1, letterSpacing: '-0.035em', color: i === 2 ? LC.ink : LC.paper, whiteSpace: 'nowrap'}}>
              <BMask k={w([s5.l1, s5.l2, s5.l3][i])}>{word}</BMask>
            </div>
          ))}
          <Rise k={w(s5.slogan)} style={{position: 'absolute', left: SAFE.left + 4, top: 920, fontFamily: F.sans, fontWeight: 600, fontSize: 46, color: LC.paper}}>
            Yükünüz bizə əmanət!
          </Rise>
          <div style={{position: 'absolute', left: SAFE.left, top: 1030, opacity: clamp01(pill * 1.3), transform: `translateY(${(1 - pill) * 40}px)`}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 24, height: 120, padding: '0 46px 0 14px', borderRadius: 60, background: LC.ink, boxShadow: '0 24px 60px rgba(22,21,20,0.30)'}}>
              <div style={{width: 92, height: 92, borderRadius: 46, background: LC.orange, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                <PhoneIcon size={44} color={LC.paper} />
              </div>
              <span style={{fontFamily: F.mono, fontWeight: 600, fontSize: 56, color: LC.paper}}>{PHONE}</span>
            </div>
          </div>
          <Rise k={w(s5.cta)} style={{position: 'absolute', left: SAFE.left + 6, top: 1186, fontFamily: F.sans, fontWeight: 500, fontSize: 36, color: 'rgba(255,255,255,0.88)'}}>
            Zəng edin və ya WhatsApp-da yazın
          </Rise>
          <Rise k={w(s5.footer)} style={{position: 'absolute', left: SAFE.left, top: 1320, display: 'flex', alignItems: 'center', gap: 18}}>
            <div style={{width: 56, height: 4, background: LC.ink, borderRadius: 2}} />
            <span style={{fontFamily: F.sans, fontWeight: 600, fontSize: 30, color: 'rgba(22,21,20,0.72)'}}>yuk.az · 7/24 · Bakı · Sumqayıt · Gəncə</span>
          </Rise>
        </>
      )}

      <Grain frame={frame} opacity={0.05} />
      {guides && <SafeGuides />}
    </AbsoluteFill>
  );
};
