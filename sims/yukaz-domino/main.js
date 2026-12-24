import {runSim} from '../kit/runtime.js';
import {
  COL, THREE, canvasTex, clamp01, createStudio, createText, cyl, ease, keyed, lerp, makeFrame,
  makeLamp, makePlant, makeRug, makeSofa, makeVan, mat, prog, rbox, spring,
} from '../yukaz-kit/kit.js';
import * as C from './chain.js';
import TL from './timeline.json';

// Yük.az · "Bir zəng. Domino. Yeni ev." — moving told as a domino effect.
// On a lilac studio floor a tiny yük.az van nudges the smallest packed box. Ten kraft-box
// dominoes, each 1.36× bigger than the last, topple one after another while the camera pulls
// back (powers-of-ten style). The last one is orange: it bursts the door of a big cream house
// open, falls flat into the hallway like a welcome mat, the lights come on inside, and the camera
// cranes up to show the whole fallen path from the van to the new home.
// Safe zone x 90–930, y 260–1480. render(t) is pure in t.

const DEFAULTS = {
  duration: TL.duration,
  fps: 60,
  theme: 'light',
  hud: {enabled: false, title: 'Yük.az', subtitle: ''},
  director: {enabled: false},
  watermark: '',
};

const hash = (i) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

// ---------- path by arc length ----------
const PATH = (() => {
  const pts = [];
  let len = 0, px = -0.0, pz = C.pathZ(0);
  for (let x = 0; x <= 20; x += 0.004) {
    const z = C.pathZ(x);
    len += Math.hypot(x - px, z - pz);
    pts.push([len, x, z]);
    px = x;
    pz = z;
  }
  return pts;
})();
const YAW0 = C.pathYaw(0);
/** world (x, z, yaw) at arc length s; straight extrapolation before the start */
const at = (s) => {
  if (s <= 0) return [s * Math.cos(YAW0), -s * Math.sin(YAW0), YAW0];
  let a = 0, b = PATH.length - 1;
  while (b - a > 1) {
    const m = (a + b) >> 1;
    if (PATH[m][0] < s) a = m;
    else b = m;
  }
  const [l0, x0, z0] = PATH[a], [l1, x1, z1] = PATH[b];
  const k = (s - l0) / (l1 - l0 || 1);
  const x = lerp(x0, x1, k);
  return [x, lerp(z0, z1, k), C.pathYaw(x)];
};
const DOOR = at(C.DOOR_S); // [x, z, yaw]: the house faces straight down the path
const HX = DOOR[0];

// ---------- materials ----------
const kraftCols = ['#C89A68', '#C29262', '#CFA273', '#BE8D5C'];
const labelTex = (accent) =>
  canvasTex(512, 900, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    // tape band down the middle
    x.fillStyle = accent ? 'rgba(255,255,255,0.22)' : 'rgba(236,220,196,0.85)';
    x.fillRect(w * 0.42, 0, w * 0.16, h);
    // label
    const lx = w * 0.14, ly = h * 0.6, lw = w * 0.72, lh = h * 0.24;
    x.fillStyle = accent ? '#FFFFFF' : '#FBF7F1';
    x.beginPath();
    x.roundRect(lx, ly, lw, lh, 26);
    x.fill();
    const s = 46, cx = lx + 78, cy = ly + lh / 2, a = s * 0.866;
    const face = (pts, c) => {
      x.fillStyle = c;
      x.beginPath();
      pts.forEach(([px, py], i) => (i ? x.lineTo(cx + px, cy + py) : x.moveTo(cx + px, cy + py)));
      x.closePath();
      x.fill();
    };
    face([[0, -s], [a, -s / 2], [0, 0], [-a, -s / 2]], COL.orange);
    face([[-a, -s / 2 + 4], [-3, 4], [-3, s], [-a, s / 2]], '#8A8785');
    face([[a, -s / 2 + 4], [3, 4], [3, s], [a, s / 2]], COL.orange);
    x.font = '700 64px Unbounded';
    x.textBaseline = 'middle';
    x.fillStyle = COL.ink;
    x.fillText('yük', cx + 70, cy + 4);
    const wy = x.measureText('yük').width;
    x.fillStyle = COL.orange;
    x.beginPath();
    x.arc(cx + 70 + wy + 15, cy + 4, 8, 0, Math.PI * 2);
    x.fill();
    x.fillStyle = COL.ink;
    x.fillText('az', cx + 70 + wy + 30, cy + 4);
    // this-side-up arrows
    x.strokeStyle = accent ? '#FFFFFF' : COL.ink;
    x.lineWidth = 16;
    x.lineCap = 'round';
    x.lineJoin = 'round';
    for (const ax of [w * 0.26, w * 0.74]) {
      x.beginPath();
      x.moveTo(ax, h * 0.27);
      x.lineTo(ax, h * 0.13);
      x.moveTo(ax - 32, h * 0.17);
      x.lineTo(ax, h * 0.13);
      x.lineTo(ax + 32, h * 0.17);
      x.stroke();
    }
  });

const makeDomino = (i) => {
  const accent = i === C.N - 1;
  const g = new THREE.Group();
  const pivot = new THREE.Group();
  pivot.position.x = C.D[i] / 2;
  g.add(pivot);
  const body = new THREE.Group();
  body.position.set(-C.D[i] / 2, C.H[i] / 2, 0);
  pivot.add(body);
  const m = accent ? mat(COL.orange3d, {r: 0.42, cc: 0.5, env: 0.8}) : mat(kraftCols[i % 4], {r: 0.86});
  const box = rbox(C.D[i], C.H[i], C.W[i], Math.min(0.06, C.D[i] * 0.12), m);
  body.add(box);
  const tm = new THREE.MeshStandardMaterial({map: accent ? LABEL_A : LABEL, transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -2});
  for (const sgn of [-1, 1]) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(C.W[i] * 0.94, C.H[i] * 0.96), tm);
    p.position.x = (sgn * C.D[i]) / 2 + sgn * 0.002;
    p.rotation.y = (sgn * Math.PI) / 2;
    p.receiveShadow = true;
    body.add(p);
  }
  // tape over the top edge
  const tape = rbox(C.D[i] * 1.02, 0.01 + C.H[i] * 0.004, C.W[i] * 0.16, 0.003, mat(accent ? '#FF8A4C' : '#E6D2B6', {r: 0.35, cc: 0.4}));
  tape.position.y = C.H[i] / 2;
  body.add(tape);
  g.userData = {pivot};
  return g;
};
let LABEL, LABEL_A;

// ---------- house ----------
const WALL_H = 7.2, HW = 5.6, DEP = 8.5, DW = 3.5, DH = 5.9, WT = 0.35;
const makeHouse = () => {
  const g = new THREE.Group();
  const wallM = mat('#FBF5EC', {r: 0.85});
  const trimM = mat('#FFFFFF', {r: 0.45, cc: 0.3});
  const ink = mat(COL.ink, {r: 0.35, cc: 0.6, env: 0.9});
  // front wall in three pieces around the door (x = 0 is the outer face)
  const side = HW - DW / 2;
  for (const sgn of [-1, 1]) {
    const p = rbox(WT, WALL_H, side, 0.04, wallM);
    p.position.set(WT / 2, WALL_H / 2, sgn * (DW / 2 + side / 2));
    g.add(p);
  }
  const lintel = rbox(WT, WALL_H - DH, DW + 0.02, 0.03, wallM);
  lintel.position.set(WT / 2, DH + (WALL_H - DH) / 2, 0);
  g.add(lintel);
  // gable triangle
  const gs = new THREE.Shape();
  gs.moveTo(-HW, 0);
  gs.lineTo(HW, 0);
  gs.lineTo(0, 3.6);
  gs.closePath();
  const gable = new THREE.Mesh(new THREE.ExtrudeGeometry(gs, {depth: WT, bevelEnabled: false}), wallM);
  gable.rotation.y = Math.PI / 2;
  gable.position.set(0, WALL_H, 0);
  gable.castShadow = gable.receiveShadow = true;
  g.add(gable);
  // round window in the gable
  const ow = new THREE.Mesh(new THREE.CircleGeometry(0.62, 48), new THREE.MeshStandardMaterial({color: '#3A3550', emissive: new THREE.Color('#FFB866'), emissiveIntensity: 0, roughness: 0.15}));
  ow.rotation.y = -Math.PI / 2;
  ow.position.set(-0.01, WALL_H + 1.35, 0);
  const owr = new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.08, 12, 48), trimM);
  owr.rotation.y = Math.PI / 2;
  owr.position.set(-0.02, WALL_H + 1.35, 0);
  g.add(ow, owr);
  // side walls, back wall, inner floor
  for (const sgn of [-1, 1]) {
    const p = rbox(DEP, WALL_H, WT, 0.04, wallM);
    p.position.set(DEP / 2, WALL_H / 2, sgn * (HW - WT / 2));
    g.add(p);
  }
  const innerM = mat('#F8DFCF', {r: 0.9});
  const back = rbox(WT, WALL_H, HW * 2, 0.04, innerM);
  back.position.set(DEP - WT / 2, WALL_H / 2, 0);
  g.add(back);
  const floorM = mat('#D7BF9F', {r: 0.55, cc: 0.25});
  const fl = rbox(DEP - 0.2, 0.06, HW * 2 - 0.2, 0.02, floorM);
  fl.position.set(DEP / 2, 0.03, 0);
  g.add(fl);
  // roof: two slabs + ridge
  const pitch = Math.atan2(3.6, HW);
  const slabL = Math.hypot(3.6, HW) + 0.7;
  const roofM = mat('#2B2833', {r: 0.5, cc: 0.4, env: 0.8});
  for (const sgn of [-1, 1]) {
    const r = rbox(DEP + 1.0, 0.32, slabL, 0.08, roofM);
    r.rotation.x = sgn * pitch;
    r.position.set(DEP / 2 - 0.2, WALL_H + 1.8 + 0.16, sgn * (HW / 2) - sgn * 0.02);
    // push slab outward along its normal so it sits on the gable edge
    r.position.y += Math.cos(pitch) * 0.12;
    g.add(r);
  }
  const ridge = rbox(DEP + 1.1, 0.26, 0.4, 0.1, mat(COL.orange3d, {r: 0.35, cc: 0.8}));
  ridge.position.set(DEP / 2 - 0.2, WALL_H + 3.62, 0);
  g.add(ridge);
  // chimney
  const ch = rbox(0.9, 2.2, 0.9, 0.06, mat('#EDE3D6', {r: 0.8}));
  ch.position.set(DEP * 0.7, WALL_H + 3.0, -2.6);
  const chCap = rbox(1.1, 0.2, 1.1, 0.05, ink);
  chCap.position.set(DEP * 0.7, WALL_H + 4.1, -2.6);
  g.add(ch, chCap);
  // door frame + step
  for (const sgn of [-1, 1]) {
    const j = rbox(0.5, DH + 0.25, 0.22, 0.05, trimM);
    j.position.set(-0.1, (DH + 0.25) / 2, sgn * (DW / 2 + 0.11));
    g.add(j);
  }
  const head = rbox(0.5, 0.26, DW + 0.66, 0.05, trimM);
  head.position.set(-0.1, DH + 0.13, 0);
  const step = rbox(1.3, 0.12, DW + 1.0, 0.04, mat('#E9DDCD', {r: 0.7}));
  step.position.set(-0.4, 0.06, 0);
  g.add(head, step);
  // door (hinge on the -z jamb, swings inwards)
  const hinge = new THREE.Group();
  hinge.position.set(WT * 0.6, 0, -DW / 2);
  const doorM = mat(COL.ink, {r: 0.3, cc: 1, env: 0.9});
  const door = rbox(0.16, DH - 0.04, DW - 0.06, 0.04, doorM);
  door.position.set(0, DH / 2, DW / 2);
  const panelM = mat('#24232A', {r: 0.35, cc: 0.8});
  for (const y of [1.6, 4.1]) {
    const p = rbox(0.05, 1.9, DW - 0.9, 0.03, panelM);
    p.position.set(-0.09, y, DW / 2);
    hinge.add(p);
  }
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.12, 24, 16), mat('#D9A65A', {r: 0.25, m: 1, env: 1.2}));
  knob.position.set(-0.17, 2.9, DW - 0.4);
  knob.castShadow = true;
  hinge.add(door, knob);
  g.add(hinge);
  // windows either side of the door
  const winM = new THREE.MeshStandardMaterial({color: '#3A3550', emissive: new THREE.Color('#FFB866'), emissiveIntensity: 0, roughness: 0.12, metalness: 0.1});
  for (const sgn of [-1, 1]) {
    const z = sgn * 3.65;
    const gl = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 2.2), winM);
    gl.rotation.y = -Math.PI / 2;
    gl.position.set(-0.012, 3.55, z);
    g.add(gl);
    for (const [w, h, y, dz] of [[2.2, 0.16, 4.72, 0], [2.2, 0.16, 2.38, 0], [0.16, 2.5, 3.55, -1.02], [0.16, 2.5, 3.55, 1.02], [0.08, 2.2, 3.55, 0], [1.9, 0.08, 3.55, 0]]) {
      const b = rbox(0.14, h, w, 0.02, trimM);
      b.position.set(-0.06, y, z + dz);
      g.add(b);
    }
    const sill = rbox(0.4, 0.12, 2.4, 0.03, trimM);
    sill.position.set(-0.18, 2.3, z);
    g.add(sill);
    // planter under the window
    const pl = rbox(0.5, 0.5, 2.0, 0.06, mat(COL.orange3d, {r: 0.4, cc: 0.6}));
    pl.position.set(-0.4, 0.25, z);
    g.add(pl);
    for (let k = 0; k < 5; k++) {
      const b = new THREE.Mesh(new THREE.SphereGeometry(0.28 + 0.06 * hash(k + sgn * 7), 18, 12), mat(COL.leaf, {r: 0.6, sheen: 0.3}));
      b.position.set(-0.4, 0.62, z - 0.8 + k * 0.4);
      b.castShadow = true;
      g.add(b);
    }
  }
  // interior
  const sofa = makeSofa();
  sofa.scale.setScalar(1.55);
  sofa.rotation.y = -Math.PI / 2;
  sofa.position.set(DEP - 1.35, 0.06, 0.4);
  const rug = makeRug('#FF7A3A', 2.0);
  rug.position.set(DEP - 3.2, 0.07, 0.3);
  const lamp = makeLamp();
  lamp.scale.setScalar(1.6);
  lamp.position.set(DEP - 1.0, 0.06, -3.4);
  const plant = makePlant();
  plant.scale.setScalar(1.5);
  plant.position.set(DEP - 1.1, 0.06, 3.9);
  const frame = makeFrame();
  frame.scale.setScalar(1.5);
  frame.rotation.y = -Math.PI / 2;
  frame.position.set(DEP - WT - 0.04, 4.0, 0.4);
  g.add(sofa, rug, lamp, plant, frame);
  const inLight = new THREE.PointLight('#FFC27A', 0, 14, 1.4);
  inLight.position.set(DEP - 3, 5.2, 0);
  g.add(inLight);
  // warm light spilling out of the doorway onto the floor
  const spill = new THREE.Mesh(
    new THREE.PlaneGeometry(9, 6),
    new THREE.MeshBasicMaterial({
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      opacity: 0,
      map: canvasTex(512, 342, (x, w, h) => {
        const gr = x.createRadialGradient(w, h / 2, 10, w, h / 2, w * 0.95);
        gr.addColorStop(0, 'rgba(255,170,90,0.75)');
        gr.addColorStop(0.5, 'rgba(255,150,70,0.25)');
        gr.addColorStop(1, 'rgba(255,140,60,0)');
        x.fillStyle = gr;
        x.fillRect(0, 0, w, h);
      }),
    }),
  );
  spill.rotation.x = -Math.PI / 2;
  spill.position.set(-4.5, 0.015, 0);
  g.add(spill);
  g.userData = {hinge, winM, ow: ow.material, inLight, lamp, spill};
  return g;
};

runSim(DEFAULTS, async ({cfg, canvas, capture}) => {
  const COVER = !!cfg.cover;
  const BG = new THREE.Color('#DCD2F2');
  const {st, scene, camera, sun, look} = await createStudio(canvas, capture, {bg: BG.clone().multiplyScalar(1.08).toArray()});
  scene.traverse((o) => {
    if (o.isMesh && o.material.isShadowMaterial) {
      o.material.color.set('#2A1E52');
      o.material.opacity = 0.36;
    }
    if (o.isHemisphereLight) o.groundColor.set('#CFC4EA');
  });
  for (const k of ['left', 'bottom']) sun.shadow.camera[k] = -32;
  for (const k of ['right', 'top']) sun.shadow.camera[k] = 32;
  sun.shadow.camera.far = 90;
  sun.shadow.mapSize.set(4096, 4096);
  sun.shadow.camera.updateProjectionMatrix();
  LABEL = labelTex(false);
  LABEL_A = labelTex(true);

  const dominoes = [];
  for (let i = 0; i < C.N; i++) {
    const d = makeDomino(i);
    const [x, z, yaw] = at(C.S[i]);
    d.position.set(x, 0, z);
    d.rotation.y = yaw;
    scene.add(d);
    dominoes.push(d);
  }
  const house = makeHouse();
  house.position.set(HX, 0, DOOR[1]);
  scene.add(house);
  const H = house.userData;

  const van = makeVan();
  const VS = 0.1;
  van.scale.setScalar(VS);
  scene.add(van);

  const text = createText({
    label: 'YÜK.AZ · DAŞINMA',
    heads: [
      ['Köç', '?', 'Domino kimi: bir toxunuş bəsdir.', TL.hook, TL.headA - 0.35],
      ['Başla', '.', 'Bir zəng və ya mesaj, 7/24.', TL.headA, TL.headB - 0.35],
      ['Ardıcıl', '.', 'Paketləmə, yükləmə, daşınma.', TL.headB, TL.headC - 0.35],
      ['Açıldı', '!', 'Yeni evinizə xoş gəldiniz.', TL.headC, TL.zoom],
    ],
    steps: [TL.headA, TL.headB, TL.headC],
    labelOut: TL.zoom,
    end: {iris: TL.iris, lockup: TL.lockup, words: [['Bir zəng.', TL.l1], ['Domino.', TL.l2], ['Yeni ev.', TL.l3]], slogan: TL.slogan, pill: TL.pill, cta: TL.cta, footer: TL.footer},
    cover: {lines: ['Bir zəng', 'Domino', 'Yeni ev']},
    isCover: COVER,
  });

  // van: rolls in, nudges domino 0 at PUSH, rolls a hair further and stops
  const BUMP = 2.81 * VS;
  const vanS = (t) => {
    const sc = -C.D[0] / 2 - BUMP;
    if (t < C.PUSH) return sc - 0.5 * (C.PUSH - t);
    return sc + 0.05 * (1 - Math.exp(-(t - C.PUSH) * 7));
  };

  // fractional front of the wave (which domino is falling now)
  const front = (t) => {
    if (t <= C.PUSH) return 0;
    for (let i = 0; i < C.N; i++) if (t < C.START[i + 1]) return i + (t - C.START[i]) / (C.START[i + 1] - C.START[i]);
    return C.N;
  };
  const followRaw = (t) => {
    const f = Math.min(front(t), C.N - 0.3);
    const h = C.H0 * C.GROW ** f;
    let s = lerp(C.S[Math.floor(f)], C.S[Math.min(C.N - 1, Math.floor(f) + 1)], f - Math.floor(f));
    if (t < C.PUSH + 0.6) s = lerp(lerp(vanS(Math.min(t, C.PUSH)), C.S[2], 0.45), s, prog(t, C.PUSH - 0.2, C.PUSH + 0.6));
    const [x, z] = at(s - 0.1 * h);
    const dist = 3.0 + 6.0 * h + 3.2 * (1 - prog(t, C.PUSH, C.PUSH + 1.6));
    return [x - 0.55 * dist, 0.3 * h + 0.42 * dist, z + 0.95 * dist, x, 0.3 * h + 0.13 * dist, z];
  };
  const follow = (t) => {
    const out = [0, 0, 0, 0, 0, 0];
    const K = 12;
    for (let k = 0; k <= K; k++) {
      const r = followRaw(t + ((k / K) - 0.5) * 1.1);
      for (let j = 0; j < 6; j++) out[j] += r[j] / (K + 1);
    }
    return out;
  };
  const HOUSE_CAM = [HX - 33, 20.5, 21, HX + 1.2, 8.2, 0.6];
  const TOP_CAM = [HX - 32, 40, 32.5, HX - 3, 3.5, 1.5];
  const camAt = (t) => {
    let c = follow(t);
    const k1 = prog(t, C.START[C.N - 1] - 0.2, TL.hero + 1.0, ease.io);
    const push = 1 - 0.1 * prog(t, TL.hero + 1.0, TL.crane + 0.5, ease.io);
    const hc = HOUSE_CAM.map((v, j) => (j < 3 ? HOUSE_CAM[j + 3] + (v - HOUSE_CAM[j + 3]) * push : v));
    c = c.map((v, j) => lerp(v, hc[j], k1));
    const k2 = prog(t, TL.crane, TL.craneEnd + 0.6, ease.io);
    c = c.map((v, j) => lerp(v, TOP_CAM[j], k2));
    return c;
  };

  return {
    render(t) {
      const tc = COVER ? TL.slam + 1.6 : t;
      const c = COVER ? [HX - 39, 21.5, 40, HX - 3.5, 13.6, 1.2] : camAt(t);
      const drift = COVER ? 0 : Math.sin(t * 0.5) * 0.04 * Math.abs(c[2] - c[5]) * 0.1;
      look(c[0] + drift, c[1], c[2], c[3], c[4], c[5]);
      // light from the camera side so the house front is lit
      sun.position.set(c[3] - 14, 16, c[5] + 8);

      // van
      const vs = vanS(tc);
      const [vx, vz, vyaw] = at(vs);
      van.position.set(vx, 0, vz);
      van.rotation.y = vyaw;
      const wr = vs / (0.42 * VS);
      for (const w of van.userData.wheels) w.rotation.z = -wr;
      van.userData.body.position.y = tc < C.PUSH ? Math.sin(tc * 31) * 0.004 : 0;
      van.userData.body.rotation.z = tc > C.PUSH ? -0.03 * Math.exp(-(tc - C.PUSH) * 6) * Math.sin((tc - C.PUSH) * 25) : 0;

      // dominoes
      const th = C.angles(tc);
      dominoes.forEach((d, i) => (d.userData.pivot.rotation.z = -th[i]));

      // door bursts open on the hit, swings in, bounces on the stop
      const dk = tc < TL.hero ? 0 : spring(tc, TL.hero, 10, 0.38);
      H.hinge.rotation.y = -1.85 * Math.min(1.08, dk);
      // lights on
      const on = COVER ? 1 : prog(tc, TL.lamp, TL.lamp + 0.45, ease.o);
      const flick = tc > TL.lamp && tc < TL.lamp + 0.18 ? 0.55 + 0.45 * Math.sin((tc - TL.lamp) * 90) : 1;
      H.winM.emissiveIntensity = 1.1 * on * flick;
      H.ow.emissiveIntensity = 1.1 * on * flick;
      H.inLight.intensity = 60 * on * flick;
      H.lamp.userData.bulb.intensity = 6 * on;
      H.lamp.userData.shadeM.emissiveIntensity = 0.45 * on;
      H.spill.material.opacity = 0.85 * on * flick;

      if (text.needs3d(t)) st.render();
      text.render(t);
      return {};
    },
    resize() {
      st.resize();
    },
  };
});
