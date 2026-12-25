import {runSim} from '../kit/runtime.js';
import {
  COL, THREE, canvasTex, clamp01, createStudio, createText, cyl, ease, lerp, makeBoxes, makeFrame,
  makeLamp, makePlant, makeRug, makeSofa, mat, prog, rbox, spring,
} from '../yukaz-kit/kit.js';
import TL from './timeline.json';

// Yük.az · "Bas. Qalx. Yerləş." — moving told as an elevator ride.
// A dollhouse cut-away of a building on a light-peach set. Close-up: an orange "up" button on the
// wall of a dim old flat is pressed. The camera pulls back: a lift platform carries the furniture
// (sofa, lamp, plant, side table) up through the floors, past a packing floor and a loading floor,
// and stops flush with the floor of a bright new flat. The rails sink, the lights come on and every
// piece hops to its own place; the rug rolls out. Safe zone x 90–930, y 260–1480. render(t) is pure.

const DEFAULTS = {
  duration: TL.duration,
  fps: 60,
  theme: 'light',
  hud: {enabled: false, title: 'Yük.az', subtitle: ''},
  director: {enabled: false},
  watermark: '',
};

const FH = 4.6, PL = 0.4, R = 3.3, HH = 1.72, PH = 1.6, WT = 0.25, WH = FH - 0.4, TOPK = 3;
const yk = (k) => PL + k * FH;
const YTOP = yk(TOPK);

const hash = (i) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

// platform height: eased rise, small cable-stretch bounce on arrival
const platY = (t) => {
  const k = prog(t, TL.rise, TL.arrive, ease.io);
  let y = lerp(PL, YTOP, k);
  if (t > TL.arrive) y += -0.07 * Math.exp(-(t - TL.arrive) * 7) * Math.sin((t - TL.arrive) * 22);
  return y;
};

// ---------- building ----------
const slabWithHole = (y, m, hole = true) => {
  const g = new THREE.Group();
  const th = 0.4;
  const parts = hole
    ? [[-R, R, -R, -HH], [-R, R, HH, R], [-R, -HH, -HH, HH], [HH, R, -HH, HH]]
    : [[-R, R, -R, R]];
  for (const [x0, x1, z0, z1] of parts) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, th, z1 - z0), m);
    b.position.set((x0 + x1) / 2, y - th / 2, (z0 + z1) / 2);
    b.castShadow = b.receiveShadow = true;
    g.add(b);
  }
  return g;
};

const walls = (y, m) => {
  const g = new THREE.Group();
  const back = rbox(2 * R, WH, WT, 0.03, m);
  back.position.set(0, y + WH / 2, -R + WT / 2);
  const left = rbox(WT, WH, 2 * R, 0.03, m);
  left.position.set(-R + WT / 2, y + WH / 2, 0);
  g.add(back, left);
  return g;
};

const stripe = (y, h, color) => {
  const g = new THREE.Group();
  const m = mat(color, {r: 0.5, cc: 0.4});
  const a = rbox(2 * R - 2 * WT, h, 0.03, 0.01, m);
  a.position.set(WT / 2, y, -R + WT + 0.015);
  const b = rbox(0.03, h, 2 * R - 2 * WT, 0.01, m);
  b.position.set(-R + WT + 0.015, y, WT / 2);
  g.add(a, b);
  return g;
};

const makeHandTruck = () => {
  const g = new THREE.Group();
  const ink = mat(COL.ink, {r: 0.35, m: 0.4});
  for (const x of [-0.25, 0.25]) {
    const r = cyl(0.03, 0.03, 1.4, ink, 12);
    r.position.set(x, 0.75, 0);
    g.add(r);
  }
  const bar = cyl(0.03, 0.03, 0.56, ink, 12);
  bar.rotation.z = Math.PI / 2;
  bar.position.y = 1.43;
  const toe = rbox(0.62, 0.03, 0.3, 0.01, mat('#8D8881', {m: 0.8, r: 0.3}));
  toe.position.set(0, 0.06, 0.15);
  g.add(bar, toe);
  for (const x of [-0.33, 0.33]) {
    const w = cyl(0.13, 0.13, 0.08, mat('#1C1B1A', {r: 0.85}), 24);
    w.rotation.z = Math.PI / 2;
    w.position.set(x, 0.13, -0.08);
    g.add(w);
  }
  g.rotation.x = -0.12;
  return g;
};

const makeTable = () => {
  const g = new THREE.Group();
  const top = cyl(0.36, 0.36, 0.05, mat('#FBF7F1', {r: 0.35, cc: 0.6}), 40);
  top.position.y = 0.6;
  const leg = cyl(0.03, 0.05, 0.58, mat(COL.ink, {r: 0.4}), 16);
  leg.position.y = 0.3;
  const foot = cyl(0.2, 0.22, 0.03, mat(COL.ink, {r: 0.4}), 32);
  foot.position.y = 0.015;
  const vase = cyl(0.07, 0.1, 0.32, mat(COL.orange3d, {r: 0.3, cc: 0.8}), 24);
  vase.position.y = 0.79;
  const stem = cyl(0.008, 0.008, 0.35, mat(COL.leaf), 6);
  stem.position.set(0.02, 1.1, 0);
  stem.rotation.z = 0.15;
  const bloom = new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 12), mat('#FFFFFF', {r: 0.7, sheen: 0.4}));
  bloom.position.set(0.045, 1.28, 0);
  bloom.castShadow = true;
  g.add(top, leg, foot, vase, stem, bloom);
  return g;
};

const arrowTex = (up, light) =>
  canvasTex(128, 128, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    x.fillStyle = light ? '#FFFFFF' : '#3A3836';
    x.beginPath();
    if (up) {
      x.moveTo(w / 2, h * 0.24);
      x.lineTo(w * 0.78, h * 0.7);
      x.lineTo(w * 0.22, h * 0.7);
    } else {
      x.moveTo(w / 2, h * 0.76);
      x.lineTo(w * 0.78, h * 0.3);
      x.lineTo(w * 0.22, h * 0.3);
    }
    x.closePath();
    x.fill();
  });

const makePanel = () => {
  const g = new THREE.Group();
  const plate = rbox(0.56, 1.0, 0.05, 0.05, mat('#D6D2CC', {r: 0.28, m: 0.85, env: 1.1}));
  g.add(plate);
  const mk = (y, up) => {
    const b = new THREE.Group();
    const bez = new THREE.Mesh(new THREE.TorusGeometry(0.135, 0.022, 14, 48), mat('#B9B4AD', {r: 0.2, m: 1, env: 1.2}));
    bez.position.z = 0.03;
    const capM = up ? mat(COL.orange3d, {r: 0.35, cc: 1, env: 0.9, extra: {emissive: new THREE.Color('#FF6A1A'), emissiveIntensity: 0}}) : mat('#F2EFEA', {r: 0.35, cc: 0.8});
    const cap = cyl(0.11, 0.115, 0.06, capM, 40);
    cap.rotation.x = Math.PI / 2;
    cap.position.z = 0.04;
    const ar = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 0.15), new THREE.MeshStandardMaterial({map: arrowTex(up, up), transparent: true, roughness: 0.5}));
    ar.position.z = 0.072;
    const push = new THREE.Group();
    push.add(cap, ar);
    b.add(bez, push);
    b.position.y = y;
    g.add(b);
    return {push, capM};
  };
  const upB = mk(0.2, true);
  mk(-0.2, false);
  // glow ring halo behind the up button
  const halo = new THREE.Mesh(
    new THREE.CircleGeometry(0.3, 48),
    new THREE.MeshBasicMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0, map: canvasTex(256, 256, (x, w, h) => {
      const gr = x.createRadialGradient(w / 2, h / 2, w * 0.18, w / 2, h / 2, w / 2);
      gr.addColorStop(0, 'rgba(255,120,40,0.9)');
      gr.addColorStop(1, 'rgba(255,110,30,0)');
      x.fillStyle = gr;
      x.fillRect(0, 0, w, h);
    })}),
  );
  halo.position.set(0, 0.2, 0.028);
  g.add(halo);
  g.userData = {up: upB, halo};
  return g;
};

const makePlatform = (woodM) => {
  const g = new THREE.Group();
  const plate = rbox(2 * PH, 0.22, 2 * PH, 0.04, woodM);
  plate.position.y = -0.11;
  const trimM = mat(COL.orange3d, {r: 0.35, cc: 0.8});
  for (const [w, d, x, z] of [[2 * PH + 0.02, 0.07, 0, PH - 0.02], [2 * PH + 0.02, 0.07, 0, -PH + 0.02], [0.07, 2 * PH, PH - 0.02, 0], [0.07, 2 * PH, -PH + 0.02, 0]]) {
    const b = rbox(w, 0.235, d, 0.015, trimM);
    b.position.set(x, -0.11, z);
    g.add(b);
  }
  const under = rbox(2 * PH - 0.1, 0.25, 2 * PH - 0.1, 0.05, mat('#2A2928', {r: 0.6, m: 0.4}));
  under.position.y = -0.34;
  g.add(plate, under);
  // safety rails on three sides (back, left, right); they sink into the deck on arrival
  const rails = new THREE.Group();
  const railM = mat(COL.orange3d, {r: 0.3, cc: 1, env: 0.9});
  const RI = PH - 0.1, RH = 1.0;
  for (const [x, z] of [[-RI, -RI], [RI, -RI], [-RI, RI], [RI, RI], [0, -RI], [-RI, 0], [RI, 0]]) {
    const p = cyl(0.035, 0.035, RH, railM, 14);
    p.position.set(x, RH / 2, z);
    rails.add(p);
  }
  const tube = (len, x, z, rotY, y) => {
    const c = cyl(0.04, 0.04, len, railM, 14);
    c.rotation.set(0, rotY, Math.PI / 2);
    c.position.set(x, y, z);
    rails.add(c);
  };
  for (const y of [RH, RH * 0.5]) {
    tube(2 * RI, 0, -RI, 0, y);
    tube(2 * RI, -RI, 0, Math.PI / 2, y);
    tube(2 * RI, RI, 0, Math.PI / 2, y);
  }
  g.add(rails);
  g.userData = {rails};
  return g;
};

runSim(DEFAULTS, async ({cfg, canvas, capture}) => {
  const COVER = !!cfg.cover;
  const BG = new THREE.Color('#FFE6D4');
  const {st, scene, camera, sun, look} = await createStudio(canvas, capture, {bg: BG.clone().multiplyScalar(1.22).toArray()});
  scene.traverse((o) => {
    if (o.isMesh && o.material.isShadowMaterial) {
      o.material.color.set('#7A3A1A');
      o.material.opacity = 0.3;
    }
    if (o.isHemisphereLight) o.groundColor.set('#E9D2C2');
  });
  for (const k of ['left', 'bottom']) sun.shadow.camera[k] = -16;
  for (const k of ['right', 'top']) sun.shadow.camera[k] = 16;
  sun.shadow.camera.far = 80;
  sun.shadow.mapSize.set(4096, 4096);
  sun.shadow.camera.updateProjectionMatrix();

  // ---- floors ----
  const woodM = mat('#D9B98F', {r: 0.5, cc: 0.3});
  const oldFloorM = mat('#B9B1A7', {r: 0.75});
  const oldWallM = mat('#D3CCC3', {r: 0.92});
  const midFloorM = mat('#E6D9C8', {r: 0.7});
  const midWallM = mat('#F3EADF', {r: 0.9});
  const newWallM = mat('#FCF7F0', {r: 0.88});
  const slabEdgeM = mat('#EFE6DA', {r: 0.8});

  // ground plinth
  scene.add(slabWithHole(PL, oldFloorM));
  const pit = rbox(2 * HH, 0.02, 2 * HH, 0.01, mat('#2A2726', {r: 0.9}));
  pit.position.y = 0.02;
  scene.add(pit);
  for (let k = 0; k <= TOPK; k++) {
    const y = yk(k);
    if (k > 0) scene.add(slabWithHole(y, k === TOPK ? woodM : midFloorM));
    // thin slab-edge trim on the two open faces so floors read as a cut-away
    if (k > 0) {
      for (const [w, d, x, z] of [[2 * R, 0.04, 0, R], [0.04, 2 * R, R, 0]]) {
        const e = rbox(w, 0.4, d, 0.01, k === TOPK ? mat(COL.orange3d, {r: 0.35, cc: 0.6}) : slabEdgeM);
        e.position.set(x, y - 0.2, z);
        scene.add(e);
      }
    }
    scene.add(walls(y, k === 0 ? oldWallM : k === TOPK ? newWallM : midWallM));
    if (k === 1 || k === 2) scene.add(stripe(y + 1.25, 0.14, COL.orange3d));
  }
  // lift guide rails through every floor
  const steelM = mat('#3A3836', {r: 0.3, m: 0.8, env: 1});
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
    const p = cyl(0.05, 0.05, YTOP - 0.2, steelM, 12);
    p.position.set(x * (HH - 0.06), (YTOP - 0.2) / 2 + 0.1, z * (HH - 0.06));
    scene.add(p);
  }

  // ---- ground floor: the old flat (dim, packed) ----
  const boxes = makeBoxes();
  boxes.position.set(-2.3, PL, -2.3);
  boxes.rotation.y = 0.2;
  const boxes2 = makeBoxes();
  boxes2.scale.setScalar(0.8);
  boxes2.position.set(-2.4, PL, 2.0);
  boxes2.rotation.y = -0.5;
  scene.add(boxes, boxes2);
  const ghost = rbox(1.05, 0.8, 0.02, 0.01, mat('#C6BEB3', {r: 0.95}));
  ghost.position.set(0, PL + 2.6, -R + WT + 0.012);
  scene.add(ghost);
  const panel = makePanel();
  panel.position.set(2.4, PL + 1.45, -R + WT + 0.03);
  scene.add(panel);

  // ---- floor 1: packing (tape, stretch film) ----
  {
    const y = yk(1);
    const shelf = rbox(2.2, 0.08, 0.5, 0.02, mat('#F8F3EC', {r: 0.5}));
    shelf.position.set(-1.2, y + 1.9, -R + WT + 0.25);
    scene.add(shelf);
    for (let i = 0; i < 4; i++) {
      const roll = cyl(0.17, 0.17, 0.1, mat('#E7CFA9', {r: 0.3, cc: 0.6}), 32);
      roll.rotation.x = Math.PI / 2;
      roll.position.set(-2.0 + i * 0.42, y + 2.11, -R + WT + 0.25);
      const core = cyl(0.1, 0.1, 0.105, mat('#8A6A48', {r: 0.8}), 24);
      core.rotation.x = Math.PI / 2;
      core.position.copy(roll.position);
      scene.add(roll, core);
    }
    for (let i = 0; i < 3; i++) {
      const film = cyl(0.2, 0.2, 1.0, mat('#E9F1F4', {r: 0.15, cc: 1, env: 1.1}), 32);
      film.position.set(-2.65 + (i % 2) * 0.1, y + 0.5, -1.6 + i * 0.48);
      scene.add(film);
    }
    const b = makeBoxes();
    b.scale.setScalar(0.75);
    b.position.set(2.3, y, -2.3);
    scene.add(b);
  }
  // ---- floor 2: loading (hand truck, moving blankets) ----
  {
    const y = yk(2);
    const ht = makeHandTruck();
    ht.position.set(-2.3, y, -2.2);
    ht.rotation.y = 0.5;
    scene.add(ht);
    const cols = [COL.orange3d, '#3A3836', COL.orange3d, '#55524E'];
    for (let i = 0; i < 4; i++) {
      const bl = rbox(1.0, 0.16, 0.75, 0.07, mat(cols[i], {r: 0.95, sheen: 0.6}));
      bl.position.set(2.2 + hash(i) * 0.08, y + 0.08 + i * 0.165, -2.3 + hash(i + 9) * 0.08);
      bl.rotation.y = (hash(i + 3) - 0.5) * 0.25;
      scene.add(bl);
    }
    const s = makeBoxes();
    s.scale.setScalar(0.9);
    s.position.set(-2.5, y, 1.6);
    s.rotation.y = 0.9;
    scene.add(s);
  }

  // ---- top floor: the new flat ----
  const glassM = new THREE.MeshStandardMaterial({color: '#BFD3DA', emissive: new THREE.Color('#FFF3DE'), emissiveIntensity: 0.0, roughness: 0.1});
  const winGlass = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.9), glassM);
  winGlass.position.set(2.1, YTOP + 2.2, -R + WT + 0.01);
  scene.add(winGlass);
  {
    const fm = mat('#FFFFFF', {r: 0.4, cc: 0.4});
    for (const [w, h, x, y] of [[1.66, 0.08, 2.1, 3.19], [1.66, 0.08, 2.1, 1.21], [0.08, 2.06, 1.29, 2.2], [0.08, 2.06, 2.91, 2.2], [0.05, 1.9, 2.1, 2.2], [1.5, 0.05, 2.1, 2.2]]) {
      const b = rbox(w, h, 0.08, 0.02, fm);
      b.position.set(x, YTOP + y, -R + WT + 0.04);
      scene.add(b);
    }
    const sill = rbox(1.9, 0.08, 0.26, 0.02, fm);
    sill.position.set(2.1, YTOP + 1.16, -R + WT + 0.12);
    scene.add(sill);
  }
  const frame = makeFrame();
  frame.position.set(-R + WT + 0.04, YTOP + 2.35, -0.9);
  frame.rotation.y = Math.PI / 2;
  scene.add(frame);
  // wall sconce
  const sconceM = mat('#FFF4E2', {r: 0.4, extra: {emissive: new THREE.Color('#FFC58A'), emissiveIntensity: 0}});
  const sconce = cyl(0.14, 0.2, 0.28, sconceM, 32);
  sconce.position.set(-0.4, YTOP + 3.25, -R + WT + 0.2);
  scene.add(sconce);
  const room = new THREE.PointLight('#FFC27A', 0, 12, 1.5);
  room.position.set(0.2, YTOP + 3.2, -1.2);
  scene.add(room);
  const rug = new THREE.Group();
  const rugA = makeRug(COL.orange3d, 1.35);
  const rugB = makeRug('#F6EDE2', 1.12);
  rugB.position.y = 0.012;
  rug.add(rugA, rugB);
  scene.add(rug);
  const RUG = [0.15, -0.85];

  // ---- platform + furniture ----
  const plat = makePlatform(woodM);
  scene.add(plat);
  const sofa = makeSofa();
  sofa.scale.setScalar(0.85);
  const lamp = makeLamp();
  lamp.scale.setScalar(0.78);
  const plant = makePlant();
  plant.scale.setScalar(0.85);
  const table = makeTable();
  scene.add(sofa, lamp, plant, table);
  // [object, platform-local (x, z), final world (x, z), glide start]
  const items = [
    [sofa, [0, -0.78], [0.15, -2.45], TL.glides[0]],
    [lamp, [-1.02, 0.85], [-2.5, -2.5], TL.glides[1]],
    [plant, [1.05, 0.9], [2.62, -2.35], TL.glides[2]],
    [table, [0.0, 0.85], [1.75, -2.05], TL.glides[3]],
  ];

  // peach scrim behind the headline block: nothing in the scene reads through the text
  const scrim = document.createElement('div');
  scrim.style.cssText = `position:absolute;left:0;top:0;width:100%;height:${COVER ? 1060 : 800}px;pointer-events:none;background:linear-gradient(180deg,var(--sc) 0%,var(--sc) ${COVER ? 80 : 68}%,rgba(0,0,0,0) 100%)`;
  scrim.style.setProperty('--sc', 'rgb(244,220,202)');
  canvas.insertAdjacentElement('afterend', scrim);

  const text = createText({
    label: 'YÜK.AZ · DAŞINMA',
    heads: [
      ['Köç', '?', 'Lift qədər sadədir.', TL.hook, TL.headA - 0.35],
      ['Bas', '.', 'Bir zəng və ya WhatsApp, 7/24.', TL.headA, TL.headB - 0.35],
      ['Qalx', '.', 'Paketləmə, yükləmə, çatdırılma.', TL.headB, TL.headC - 0.35],
      ['Yerləş', '!', 'Hər şey yeni evdə öz yerində.', TL.headC, TL.push],
    ],
    steps: [TL.headA, TL.headB, TL.headC],
    labelOut: TL.push,
    end: {iris: TL.iris, lockup: TL.lockup, words: [['Bas.', TL.l1], ['Qalx.', TL.l2], ['Yerləş.', TL.l3]], slogan: TL.slogan, pill: TL.pill, cta: TL.cta, footer: TL.footer},
    cover: {lines: ['Bas', 'Qalx', 'Yerləş']},
    isCover: COVER,
  });

  // ---- camera ----
  const BTN = [2.4, PL + 1.65, -R + WT + 0.06];
  const CLOSE = [3.5, BTN[1] + 0.9, 1.9, BTN[0] - 0.35, BTN[1] + 0.62, BTN[2]];
  const VIEW = (py) => [14.8, py + 9.2, 24.0, -0.3, py + 4.6, -0.5];
  const HERO = [7.4, YTOP + 7.0, 18.6, -0.1, YTOP + 2.5, -0.9];
  const PUSH = [4.4, YTOP + 3.9, 8.4, 0.1, YTOP + 1.45, -2.2];
  const COVER_CAM = [8.6, YTOP + 10.4, 22.5, -0.2, YTOP + 5.3, -0.8];
  // the camera trails the platform a little (smoothed in t)
  const camY = (t) => {
    let s = 0;
    const K = 10;
    for (let k = 0; k <= K; k++) s += platY(t + (k / K - 0.5) * 0.9 - 0.12);
    return s / (K + 1);
  };
  const camAt = (t) => {
    let c = CLOSE.slice();
    const kp = prog(t, TL.pull, TL.pullEnd, ease.io);
    const v = VIEW(camY(t) - PL);
    c = c.map((x, j) => lerp(x, v[j], kp));
    const kh = prog(t, TL.arrive - 0.6, TL.hero + 0.4, ease.io);
    c = c.map((x, j) => lerp(x, HERO[j], kh));
    const kpu = prog(t, TL.push, TL.iris + 0.2, (x) => x * x * (3 - 2 * x));
    c = c.map((x, j) => lerp(x, PUSH[j], kpu));
    return c;
  };

  return {
    render(t) {
      const tc = COVER ? TL.rug + 2 : t;
      const c = COVER ? COVER_CAM : camAt(t);
      const drift = COVER ? 0 : Math.sin(t * 0.6) * 0.12;
      look(c[0] + drift, c[1], c[2] - drift, c[3], c[4], c[5]);
      sun.position.set(c[3] + 8, c[4] + 14, c[5] + 10);
      sun.target.position.set(c[3], c[4] - 4, c[5]);

      // button press
      const P = panel.userData;
      const pr = tc < TL.press ? 0 : Math.max(0, 1 - Math.abs(tc - TL.press - 0.06) / 0.09);
      P.up.push.position.z = -0.03 * Math.min(1, pr * 1.5);
      const lit = prog(tc, TL.press, TL.press + 0.12, ease.o);
      P.up.capM.emissiveIntensity = 0.9 * lit;
      P.halo.material.opacity = 0.8 * lit;

      // platform
      const py = platY(tc);
      plat.position.set(0, py, 0);
      const rs = prog(tc, TL.rails, TL.rails + 0.32, ease.io);
      plat.userData.rails.position.y = -1.05 * rs;
      plat.userData.rails.visible = rs < 0.999;
      // micro-vibration while moving (pure in t)
      const moving = tc > TL.rise && tc < TL.arrive ? Math.sin(Math.PI * prog(tc, TL.rise, TL.arrive, (x) => x)) : 0;
      plat.position.x = Math.sin(tc * 47) * 0.004 * moving;

      // furniture: ride along, then hop to its own spot
      for (const [o, [lx, lz], [fx, fz], g0] of items) {
        const k = prog(tc, g0, g0 + 0.55, ease.io);
        const hop = Math.sin(Math.PI * clamp01((tc - g0) / 0.55)) * 0.45;
        const squash = tc > g0 + 0.55 ? 1 - 0.05 * Math.exp(-(tc - g0 - 0.55) * 9) * Math.cos((tc - g0 - 0.55) * 30) : 1;
        o.position.set(lerp(lx, fx, k) + plat.position.x, py + hop, lerp(lz, fz, k));
        o.scale.y = o.scale.x * squash;
      }

      // lights on in the new flat
      const on = COVER ? 1 : prog(tc, TL.hero, TL.hero + 0.4, ease.o);
      const flick = tc > TL.hero && tc < TL.hero + 0.16 ? 0.55 + 0.45 * Math.sin((tc - TL.hero) * 90) : 1;
      room.intensity = 8 * on * flick;
      lamp.userData.bulb.intensity = 2.5 * on * flick;
      lamp.userData.shadeM.emissiveIntensity = 0.5 * on * flick;
      sconceM.emissiveIntensity = 1.2 * on * flick;
      glassM.emissiveIntensity = 0.9 * on;

      // rug rolls out
      const ru = COVER ? 1 : prog(tc, TL.rug, TL.rug + 0.55, ease.o);
      rug.visible = ru > 0.001;
      rug.scale.set(Math.max(0.001, ru), 1, Math.max(0.001, 0.35 + 0.65 * ru));
      rug.position.set(RUG[0] - 1.35 * (1 - ru), YTOP + 0.012, RUG[1]);

      if (text.needs3d(t)) st.render();
      text.render(t);
      return {};
    },
    resize() {
      st.resize();
    },
  };
});
