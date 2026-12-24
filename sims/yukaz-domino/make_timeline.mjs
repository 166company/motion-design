// node sims/yukaz-domino/make_timeline.mjs → writes timeline.json from chain.js (taps, door, slam) + text beats
import fs from 'node:fs';
import * as C from './chain.js';
const r = (x) => Math.round(x * 1000) / 1000;
const hero = r(C.DOOR_HIT);
const TL = {
  duration: 17.2,
  hook: 0.2,
  headA: 1.9,
  push: C.PUSH,
  headB: 4.35,
  taps: C.START.slice(1, C.N).map(r),
  hero,
  slam: r(C.SLAM),
  headC: r(hero + 0.4),
  lamp: r(hero + 0.32),
  crane: 10.0,
  craneEnd: 11.6,
  zoom: 10.2,
  iris: 12.4,
  lockup: 12.8,
  l1: 13.0,
  l2: 13.25,
  l3: 13.5,
  slogan: 14.1,
  pill: 14.5,
  cta: 14.8,
  footer: 15.0,
};
fs.writeFileSync(new URL('./timeline.json', import.meta.url), JSON.stringify(TL, null, 2) + '\n');
console.log(TL);
