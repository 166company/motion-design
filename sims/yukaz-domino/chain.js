// Domino chain for yukaz-domino: pure geometry + timing, shared by main.js and the timeline script.
// Ten kraft-box dominoes, each 1.36× the last, then the house door. Every angle is a pure function of t.

export const N = 10;
export const GROW = 1.36;
export const H0 = 0.32;
export const PUSH = 2.4; // the toy van touches domino 0
export const SPEED = 0.205; // seconds of free fall per sqrt(height / H0), stylised

export const H = Array.from({length: N}, (_, i) => H0 * GROW ** i);
export const D = H.map((h) => 0.2 * h); // thickness along the path
export const W = H.map((h) => 0.56 * h); // width across the path
export const GAP = H.map((h) => 0.55 * h); // front face of i → back face of i+1

// centre of each base along the path (s), the door plane after the last one
export const S = [];
{
  let s = 0;
  for (let i = 0; i < N; i++) {
    if (i) s += D[i - 1] / 2 + GAP[i - 1] + D[i] / 2;
    S.push(s);
  }
}
export const DOOR_S = S[N - 1] + D[N - 1] / 2 + GAP[N - 1]; // door plane, s

// gentle curve in the small part of the chain, straight into the door
export const pathZ = (s) => 0.9 * Math.sin(s * 0.62) * Math.exp(-s * 0.16) * (1 - Math.min(1, s / 13));
export const pathYaw = (s) => {
  const e = 0.01;
  return -Math.atan2(pathZ(s + e) - pathZ(s - e), 2 * e);
};

// signed distance of domino i's top-front corner from domino i+1's back face (pivot frames, i+1 at θn)
const clear = (i, th, thn) => {
  const h = H[i];
  const cx = h * Math.sin(th), cy = h * Math.cos(th);
  const px = GAP[i] + D[i + 1];
  const qx = px - D[i + 1] * Math.cos(thn), qy = D[i + 1] * Math.sin(thn);
  // normal of the back face, pointing backwards
  const nx = -Math.cos(thn), ny = Math.sin(thn);
  // the face is a segment of length H[i+1]; past its top the corner is free
  return (cx - qx) * nx + (cy - qy) * ny;
};
/** Largest angle domino i can reach before resting on domino i+1 tilted by thn. */
export const contactAngle = (i, thn) => {
  let a = 0, b = Math.PI / 2;
  if (clear(i, b, thn) > 0) return b;
  for (let k = 0; k < 30; k++) {
    const m = (a + b) / 2;
    if (clear(i, m, thn) > 0) a = m;
    else b = m;
  }
  return a;
};

const fallShape = (x) => 0.3 * x + 0.7 * x * x; // impulsive start, then gravity
export const T = H.map((h) => SPEED * Math.sqrt(h / H0)); // time to reach first contact
export const TH_C = H.map((_, i) => (i < N - 1 ? contactAngle(i, 0) : Math.asin(Math.min(1, GAP[N - 1] / H[N - 1]))));

// start times: i+1 starts when i first touches it; the door when the last one reaches the door plane
export const START = [PUSH];
for (let i = 0; i < N; i++) START.push(START[i] + T[i]);
export const DOOR_HIT = START[N];

/** Free-fall angle (no neighbour), continues past the contact angle to π/2. */
const free = (i, t) => {
  const tau = t - START[i];
  if (tau <= 0) return 0;
  return Math.min(Math.PI / 2, TH_C[i] * fallShape(tau / T[i]));
};
// the last one: once flat it bounces once, a tiny bit
export const SLAM = (() => {
  // solve free(N-1) = π/2
  let a = START[N - 1], b = START[N - 1] + 5;
  for (let k = 0; k < 40; k++) {
    const m = (a + b) / 2;
    if (free(N - 1, m) < Math.PI / 2) a = m;
    else b = m;
  }
  return b;
})();

/** All angles at time t, last to first. */
export const angles = (t) => {
  const th = new Array(N).fill(0);
  th[N - 1] = free(N - 1, t);
  if (t > SLAM) {
    const x = t - SLAM;
    th[N - 1] = Math.PI / 2 - 0.05 * Math.exp(-x * 9) * Math.abs(Math.sin(x * 22));
  }
  for (let i = N - 2; i >= 0; i--) th[i] = Math.min(free(i, t), contactAngle(i, th[i + 1]));
  return th;
};
