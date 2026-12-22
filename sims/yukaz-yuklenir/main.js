import {runSim} from '../kit/runtime.js';
import {
  COL, THREE, canvasTex, clamp01, createStudio, createText, cyl, ease, easeOutCubic, keyed, lerp, makeBoxes, makeFrame,
  makeLamp, makePlant, makeSofa, makeVan, mat, prog, rbox, spring,
} from '../yukaz-kit/kit.js';
import TL from './timeline.json';

// Yük.az · "Yüklənir… Yolda… Yükləndi!" — moving told as a file download.
// "Yük" literally means load: the furniture is loaded into the van, a glossy 3D
// progress bar fills 0→45%, the van drives Bakı → Gəncə (45→90%), the items fly
// into the new house (→100%), its windows light up and a check badge pops.
// Then the camera dives into the orange front door and the CTA opens on orange.
// Light-blue set, road + house façade, tracking 3/4 camera. Safe zone x 90–930, y 260–1480.

const DEFAULTS = {
  duration: TL.duration,
  fps: 60,
  theme: 'light',
  hud: {enabled: false, title: 'Yük.az', subtitle: ''},
  director: {enabled: false},
  watermark: '',
};

const VX0 = 1.2;
const HX = 40;
const HZ = -4.7;
const VX1 = HX + 5.6;
const N = 5;

// ---------- props ----------
const makeHouse = () => {
  const g = new THREE.Group();
  const plinth = rbox(4.4, 0.32, 3.6, 0.08, mat('#E9E1D6', {r: 0.7}));
  plinth.position.y = 0.16;
  const walls = rbox(3.7, 2.35, 2.9, 0.08, mat('#FBF6EF', {r: 0.85}));
  walls.position.y = 0.32 + 1.175;
  const sh = new THREE.Shape();
  sh.moveTo(-2.25, 0);
  sh.lineTo(2.25, 0);
  sh.lineTo(0, 1.55);
  sh.closePath();
  const roofGeo = new THREE.ExtrudeGeometry(sh, {depth: 3.4, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.06, bevelSegments: 3});
  const roof = new THREE.Mesh(roofGeo, mat('#3A3633', {r: 0.55, cc: 0.4}));
  roof.position.set(0, 2.62, -1.7);
  roof.castShadow = true;
  roof.receiveShadow = true;
  const chim = rbox(0.42, 1.0, 0.42, 0.05, mat('#3A3633', {r: 0.6}));
  chim.position.set(1.15, 3.55, -0.5);
  const door = rbox(0.82, 1.5, 0.12, 0.05, mat(COL.orange3d, {r: 0.35, cc: 0.8, env: 0.9}));
  door.position.set(0.7, 0.32 + 0.75, 1.47);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.045, 16, 12), mat('#F2E6D4', {r: 0.2, m: 0.9}));
  knob.position.set(0.98, 1.05, 1.55);
  const step = rbox(1.2, 0.14, 0.55, 0.04, mat('#E9E1D6', {r: 0.7}));
  step.position.set(0.7, 0.07, 2.0);
  const frameM = mat('#FFFFFF', {r: 0.4});
  const glassM = [];
  const wins = [[-0.85, 1.55, 1.47, 0.95, 0.85], [0, 3.25, 1.75, 0.5, 0.5]];
  const lights = [];
  for (const [x, y, z, w, h] of wins) {
    const f = rbox(w + 0.14, h + 0.14, 0.1, 0.03, frameM);
    f.position.set(x, y, z);
    const gm = new THREE.MeshStandardMaterial({color: '#33414D', roughness: 0.15, metalness: 0.1, emissive: new THREE.Color('#FFB45E'), emissiveIntensity: 0});
    glassM.push(gm);
    const gl = new THREE.Mesh(new THREE.PlaneGeometry(w, h), gm);
    gl.position.set(x, y, z + 0.056);
    const bar = rbox(0.04, h, 0.03, 0.01, frameM);
    bar.position.set(x, y, z + 0.06);
    const bar2 = rbox(w, 0.04, 0.03, 0.01, frameM);
    bar2.position.set(x, y, z + 0.06);
    g.add(f, gl, bar, bar2);
    const pl = new THREE.PointLight('#FFB066', 0, 4.5, 1.6);
    pl.position.set(x, y, z + 0.8);
    lights.push(pl);
    g.add(pl);
  }
  // small sill box with a flower
  const sill = rbox(1.1, 0.12, 0.22, 0.03, frameM);
  sill.position.set(-0.85, 1.03, 1.6);
  g.add(plinth, walls, roof, chim, door, knob, step, sill);
  g.userData = {glassM, lights, door};
  return g;
};

const leafA = mat('#3E8A64', {r: 0.6, sheen: 0.3});
const leafB = mat('#2F6A55', {r: 0.6, sheen: 0.3});
const trunkM = mat('#8A6446', {r: 0.8});
const makeTree = (s = 1, alt = false) => {
  const g = new THREE.Group();
  const tr = cyl(0.09, 0.12, 1.1, trunkM, 12);
  tr.position.y = 0.55;
  g.add(tr);
  const m = alt ? leafB : leafA;
  for (const [x, y, z, r] of [[0, 1.55, 0, 0.62], [0.28, 1.3, 0.12, 0.42], [-0.3, 1.32, -0.08, 0.45], [0.05, 2.0, 0.02, 0.4]]) {
    const b = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 2), m);
    b.position.set(x, y, z);
    b.castShadow = true;
    g.add(b);
  }
  g.scale.setScalar(s);
  return g;
};
const makeBush = (s = 1) => {
  const g = new THREE.Group();
  for (const [x, z, r] of [[0, 0, 0.42], [0.38, 0.1, 0.32], [-0.36, 0.05, 0.3]]) {
    const b = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 2), leafA);
    b.position.set(x, r * 0.75, z);
    b.castShadow = true;
    g.add(b);
  }
  g.scale.setScalar(s);
  return g;
};

const makeSign = (name) => {
  const g = new THREE.Group();
  const ink = mat(COL.ink, {r: 0.4, m: 0.3});
  const post = cyl(0.06, 0.06, 2.1, ink, 14);
  post.position.y = 1.05;
  const board = rbox(1.9, 0.72, 0.1, 0.06, mat('#FFFFFF', {r: 0.45, cc: 0.5}));
  board.position.y = 2.25;
  const tex = canvasTex(760, 288, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    // pin
    x.fillStyle = COL.orange;
    x.beginPath();
    x.arc(110, 118, 54, Math.PI, 0);
    x.lineTo(110, 236);
    x.closePath();
    x.fill();
    x.beginPath();
    x.arc(110, 118, 54, 0, Math.PI * 2);
    x.fill();
    x.fillStyle = '#FFFFFF';
    x.beginPath();
    x.arc(110, 118, 22, 0, Math.PI * 2);
    x.fill();
    x.fillStyle = COL.ink;
    x.font = '700 120px Unbounded';
    x.textBaseline = 'middle';
    x.fillText(name, 200, 150);
  });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 0.68), new THREE.MeshStandardMaterial({map: tex, transparent: true, roughness: 0.5}));
  face.position.set(0, 2.25, 0.052);
  g.add(post, board, face);
  return g;
};

const makeBadge = () => {
  const g = new THREE.Group();
  const disc = cyl(0.62, 0.62, 0.18, mat(COL.orange3d, {r: 0.3, cc: 1, env: 1}), 64);
  disc.rotation.x = Math.PI / 2;
  const tex = canvasTex(512, 512, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    x.strokeStyle = '#FFFFFF';
    x.lineWidth = 56;
    x.lineCap = 'round';
    x.lineJoin = 'round';
    x.beginPath();
    x.moveTo(140, 270);
    x.lineTo(222, 350);
    x.lineTo(378, 176);
    x.stroke();
  });
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.5, 48), new THREE.MeshStandardMaterial({map: tex, transparent: true, roughness: 0.4}));
  face.position.z = 0.095;
  g.add(disc, face);
  return g;
};

runSim(DEFAULTS, async ({cfg, canvas, capture}) => {
  const COVER = !!cfg.cover;
  const BG = new THREE.Color('#CFE3F4');
  const {st, scene, camera, look} = await createStudio(canvas, capture, {bg: BG.clone().multiplyScalar(1.12).toArray()});
  scene.traverse((o) => {
    if (o.isMesh && o.material.isShadowMaterial) {
      o.material.color.set('#1F3A5A');
      o.material.opacity = 0.42;
    }
    if (o.isHemisphereLight) o.groundColor.set('#C7D6E4');
  });

  // road
  const road = rbox(130, 0.06, 3.4, 0.03, mat('#41454C', {r: 0.8}));
  road.position.set(40, 0.03, 0);
  road.castShadow = false;
  scene.add(road);
  const dashM = mat('#F4F1EA', {r: 0.6});
  for (let x = -20; x < 100; x += 2.2) {
    const d = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.012, 0.12), dashM);
    d.position.set(x, 0.066, 0);
    d.receiveShadow = true;
    scene.add(d);
  }
  const curbM = mat('#E6EEF5', {r: 0.7});
  for (const z of [-1.82, 1.82]) {
    const c = rbox(130, 0.1, 0.24, 0.04, curbM);
    c.position.set(40, 0.05, z);
    c.castShadow = false;
    scene.add(c);
  }

  // old home spot: a soft round pad with the furniture + Bakı sign
  const pad = new THREE.Mesh(new THREE.CylinderGeometry(3.1, 3.1, 0.08, 72), mat('#F7F2EA', {r: 0.9}));
  pad.position.set(-2.4, 0.04, 4.6);
  pad.receiveShadow = true;
  scene.add(pad);
  const signA = makeSign('Bakı');
  signA.position.set(-4.6, 0, -3.0);
  signA.rotation.y = 0.35;
  const signB = makeSign('Gəncə');
  signB.position.set(HX - 6.2, 0, -3.0);
  signB.rotation.y = 0.35;
  scene.add(signA, signB);

  // scenery along the road
  const T = [[-9, -4.4, 1.1], [3.5, -4.8, 1.0], [8, -4.2, 1.25], [12.5, -5.2, 0.9], [17, -4.4, 1.15], [21.5, -5.0, 1.0], [26, -4.3, 1.2], [30.5, -5.1, 0.95], [44.6, -5.6, 1.25], [47.5, -4.3, 0.95]];
  T.forEach(([x, z, s], i) => {
    const tr = makeTree(s, i % 2 === 1);
    tr.position.set(x, 0, z);
    tr.rotation.y = i * 1.3;
    scene.add(tr);
  });
  [[6, 3.2, 0.8], [14.5, 3.4, 1.0], [23, 3.1, 0.85], [31, 3.4, 0.9], [HX + 5, 3.0, 0.8]].forEach(([x, z, s]) => {
    const b = makeBush(s);
    b.position.set(x, 0, z);
    scene.add(b);
  });

  const house = makeHouse();
  house.position.set(HX, 0, HZ);
  scene.add(house);
  const path = rbox(1.1, 0.04, 1.4, 0.02, mat('#F7F2EA', {r: 0.9}));
  path.position.set(HX + 0.7, 0.02, HZ + 2.7);
  path.castShadow = false;
  scene.add(path);
  const DOOR = new THREE.Vector3(HX + 0.7, 1.07, HZ + 1.55);

  const badge = makeBadge();
  badge.position.set(HX + 0.15, 5.2, HZ + 0.6);
  scene.add(badge);

  // furniture on the pad: [maker, x, z, rotY, weight]
  const defs = [
    [makeBoxes, -1.0, 6.0, -0.4],
    [makeLamp, -4.4, 3.5, 0],
    [makeSofa, -2.5, 3.6, 0.2],
    [makePlant, -0.4, 4.0, 0],
    [makeFrame, -2.9, 6.4, 0.4],
  ];
  const items = defs.map(([mk, x, z, ry], i) => {
    const g = mk();
    const y = mk === makeFrame ? 0.48 : 0.08;
    if (mk === makeFrame) g.rotation.x = -0.12;
    scene.add(g);
    return {g, home: new THREE.Vector3(x, y, z), ry, i, frame: mk === makeFrame};
  });

  const van = makeVan();
  scene.add(van);

  // screen-fixed 3D progress bar (child of the camera)
  const D = 6;
  const hh = D * Math.tan((15 * Math.PI) / 180);
  const px2y = (py) => -((py - 960) / 960) * hh;
  const px2x = (px) => ((px - 540) / 540) * hh * (1080 / 1920);
  const BW = px2x(930) - px2x(90);
  const BARY = 640;
  const barG = new THREE.Group();
  const track = rbox(BW, 0.062, 0.05, 0.03, mat('#FFFFFF', {r: 0.35, cc: 1, env: 1.1}));
  track.castShadow = false;
  track.receiveShadow = false;
  const fillM = mat(COL.orange3d, {r: 0.28, cc: 1, env: 1, extra: {emissive: new THREE.Color('#FF5E00'), emissiveIntensity: 0.12}});
  const fill = rbox(BW, 0.04, 0.056, 0.02, fillM);
  fill.castShadow = false;
  fill.receiveShadow = false;
  const shine = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.04), new THREE.MeshBasicMaterial({color: '#FFFFFF', transparent: true, opacity: 0.0}));
  shine.position.z = 0.031;
  barG.add(track, fill, shine);
  barG.position.set(px2x(510), px2y(BARY), -D);
  camera.add(barG);
  const barLight = new THREE.DirectionalLight('#FFFFFF', 1.1);
  barLight.position.set(0.5, 2, 2);
  barLight.target = barG;
  camera.add(barLight);

  // DOM label for the bar
  const lab = document.createElement('div');
  lab.style.cssText = 'position:absolute;left:90px;right:150px;top:556px;display:flex;justify-content:space-between;align-items:baseline;pointer-events:none;';
  lab.innerHTML = `<span style="font-family:'Unbounded';font-weight:600;font-size:26px;letter-spacing:.12em;color:rgba(26,25,24,.7)">BAKI <span style="color:${COL.orange}">→</span> GƏNCƏ</span><span style="font-family:'JetBrains Mono';font-weight:700;font-size:50px;color:${COL.ink}"><b class="pc">0</b><span style="color:${COL.orange}">%</span></span>`;
  const pcEl = lab.querySelector('.pc');

  const text = createText({
    label: 'YÜK.AZ · EV KÖÇÜ',
    heads: [
      ['Köç günü', '?', 'Fayl yükləmək qədər asandır.', TL.hook, TL.headA - 0.35],
      ['Yüklənir', '…', 'Hər əşya paketlənir və yüklənir.', TL.headA, TL.headB - 0.35],
      ['Yolda', '…', 'Sığortalı yol, təlimli komanda.', TL.headB, TL.headC - 0.35],
      ['Yükləndi', '!', 'Yeni evdə, hər şey yerində.', TL.headC, TL.zoom],
    ],
    steps: [TL.headA, TL.headB, TL.headC],
    labelOut: TL.zoom,
    end: {iris: TL.iris, lockup: TL.lockup, words: [['Yüklənir.', TL.l1], ['Yolda.', TL.l2], ['Yükləndi.', TL.l3]], slogan: TL.slogan, pill: TL.pill, cta: TL.cta, footer: TL.footer},
    cover: {lines: ['Yüklənir', 'Yolda', 'Yükləndi']},
    isCover: COVER,
  });
  const app = document.getElementById('app');
  app.insertBefore(lab, document.querySelector('.yk-fin'));
  if (COVER) lab.style.display = 'none';

  // ---------- motion ----------
  const loadT = (i) => TL.load + i * TL.loadStep;
  const unloadT = (i) => TL.unload + i * TL.unloadStep;
  const vanX = (t) => VX0 + (VX1 - VX0) * prog(t, TL.drive, TL.driveEnd, ease.io);
  const rear = (t) => new THREE.Vector3(vanX(t) - 2.35, 1.45, 0.2);

  const pct = (t) => {
    let p = 0;
    for (let i = 0; i < N; i++) p += 9 * prog(t, loadT(i) + 0.45, loadT(i) + 0.75, ease.o);
    p += 45 * prog(t, TL.drive, TL.driveEnd, ease.io);
    for (let i = 0; i < N; i++) p += 2 * prog(t, unloadT(i) + 0.45, unloadT(i) + 0.6, ease.o);
    return Math.min(100, p);
  };

  // camera = target + offset; the drive keeps a fixed offset to the van so it tracks rigidly
  const V = [8.0, 9.0, 20.0];
  const cam = (tx, ty, tz, k = 1) => [tx + V[0] * k, ty + V[1] * k, tz + V[2] * k, tx, ty, tz];
  const A0 = cam(-1.5, 4.7, 2.4, 1.13);
  const A1 = cam(-1.1, 4.5, 2.0, 1.07);
  const drv = (x) => cam(x - 1.6, 4.9, 0.6, 1.08);
  const C1 = cam(HX + 2.0, 5.3, -1.2, 1.12);
  const C2 = cam(HX + 1.8, 5.1, -1.4, 1.06);
  const Z = [DOOR.x + 0.2, DOOR.y + 0.2, DOOR.z + 1.3, DOOR.x, DOOR.y, DOOR.z];
  const camKeys = (t) => {
    if (t < TL.drive - 0.3) return keyed([[0, A0], [TL.drive - 0.3, A1]], t, (x) => 1 - Math.pow(1 - x, 2));
    if (t < TL.drive + 0.35) return keyed([[TL.drive - 0.3, A1], [TL.drive + 0.35, drv(vanX(TL.drive + 0.35))]], t, ease.io);
    if (t < TL.driveEnd - 0.3) return drv(vanX(t));
    if (t < TL.zoom) return keyed([[TL.driveEnd - 0.3, drv(vanX(TL.driveEnd - 0.3))], [TL.driveEnd + 0.8, C1], [TL.zoom, C2]], t, ease.io);
    return keyed([[TL.zoom, C2], [TL.iris + 0.25, Z]], t, (x) => x * x * x);
  };

  return {
    render(t) {
      const c = COVER ? cam(HX + 2.1, 7.4, -1.4, 1.22) : camKeys(t);
      const drift = COVER ? 0 : Math.sin(t * 0.4) * 0.2;
      look(c[0] + drift, c[1], c[2], c[3], c[4], c[5]);

      // van
      const vx = COVER ? VX1 : vanX(t);
      van.position.set(vx, 0.06, 0);
      const speed = COVER ? 0 : (VX1 - VX0) * (prog(t + 0.01, TL.drive, TL.driveEnd, ease.io) - prog(t - 0.01, TL.drive, TL.driveEnd, ease.io)) / 0.02;
      van.userData.wheels.forEach((w) => (w.rotation.z = -(vx - VX0) / 0.42));
      const moving = speed > 0.5;
      van.userData.body.position.y = moving ? Math.sin(t * 31) * 0.014 : Math.sin(t * 47) * 0.003;
      // squat on take-off, nose-dip on braking
      const acc = COVER ? 0 : (prog(t + 0.05, TL.drive, TL.driveEnd, ease.io) - 2 * prog(t, TL.drive, TL.driveEnd, ease.io) + prog(t - 0.05, TL.drive, TL.driveEnd, ease.io)) / 0.0025;
      van.userData.body.rotation.z = clamp01(Math.abs(acc) / 60) * Math.sign(acc) * 0.03 + (t > TL.driveEnd ? (1 - spring(t, TL.driveEnd, 13, 0.3)) * -0.03 : 0);
      // each item landing in the cargo gives the van a small bounce
      let bump = 0;
      for (let i = 0; i < N; i++) {
        const l = loadT(i) + 0.6;
        if (t > l) bump += Math.exp(-(t - l) * 9) * Math.sin((t - l) * 40) * 0.018;
      }
      van.userData.body.position.y -= bump;

      // items
      for (const it of items) {
        const l0 = loadT(it.i);
        const u0 = unloadT(it.i);
        let pos;
        let s = 1;
        let ry = it.ry;
        let vis = true;
        if (COVER) {
          vis = false;
        } else if (t < l0) {
          pos = it.home.clone();
          // anticipation: a little hop just before take-off
          const a = prog(t, l0 - 0.25, l0, ease.o);
          pos.y += Math.sin(a * Math.PI) * 0.12;
        } else if (t < u0) {
          const k = prog(t, l0, l0 + 0.6, ease.io);
          const r = rear(l0 + 0.6);
          pos = it.home.clone().lerp(r, k);
          pos.y += Math.sin(k * Math.PI) * 2.2;
          s = lerp(1, 0.12, easeOutCubic(k));
          ry = it.ry + k * 1.6;
          vis = k < 0.98;
        } else {
          const k = prog(t, u0, u0 + 0.6, ease.io);
          const r = rear(u0);
          pos = r.clone().lerp(DOOR, k);
          pos.y += Math.sin(k * Math.PI) * 2.0;
          s = Math.sin(k * Math.PI) * 0.62 + 0.08;
          ry = it.ry - 1.4 + k * 1.4;
          vis = k > 0.01 && k < 0.97;
        }
        it.g.visible = vis;
        if (vis) {
          it.g.position.copy(pos);
          it.g.rotation.y = ry;
          it.g.scale.setScalar(s);
        }
        if (it.g.userData.bulb) it.g.userData.bulb.intensity = 0;
      }

      // house lights + badge at the hero beat
      const on = COVER ? 1 : prog(t, TL.hero - 0.05, TL.hero + 0.35, ease.o);
      house.userData.glassM.forEach((m, i) => (m.emissiveIntensity = 1.5 * clamp01(on * 1.4 - i * 0.3)));
      house.userData.lights.forEach((l) => (l.intensity = 4 * on));
      const bk = COVER ? 1 : spring(t, TL.badge, 13, 0.42);
      badge.visible = bk > 0.001;
      badge.scale.setScalar(Math.max(0.001, bk));
      badge.position.y = 4.75 + (COVER ? 0 : Math.sin(t * 2.2) * 0.06);
      badge.rotation.y = COVER ? -0.25 : (1 - clamp01(bk)) * 2.4 - 0.25 + Math.sin(t * 1.3) * 0.06;

      // progress bar
      const p = pct(t);
      const barIn = spring(t, TL.headA - 0.1, 14, 0.6) * (1 - prog(t, TL.zoom, TL.zoom + 0.35, ease.o));
      barG.visible = !COVER && barIn > 0.002;
      barG.position.y = px2y(BARY) + (1 - clamp01(barIn)) * 0.08;
      const fw = Math.max(0.02, (BW - 0.012) * (p / 100));
      fill.scale.x = fw / BW;
      fill.position.x = -BW / 2 + fw / 2 + 0.006;
      const flash = prog(t, TL.hero, TL.hero + 0.12, ease.o) * (1 - prog(t, TL.hero + 0.15, TL.hero + 0.9, ease.o));
      fillM.emissiveIntensity = 0.12 + 0.9 * flash;
      // a glint travels along the filled part
      const g = (t * 0.55) % 1;
      shine.position.x = -BW / 2 + fw * g;
      shine.material.opacity = 0.35 * Math.sin(g * Math.PI) * clamp01(fw * 4);
      barG.scale.setScalar(Math.max(0.001, clamp01(barIn)) * (1 + 0.04 * flash));
      pcEl.textContent = String(Math.floor(p + 0.0001));
      lab.style.opacity = clamp01(barIn);
      lab.style.transform = `translateY(${(1 - clamp01(barIn)) * 20}px) scale(${1 + 0.05 * flash})`;
      lab.style.transformOrigin = 'right center';

      if (text.needs3d(t)) st.render();
      text.render(t);
      return {};
    },
    resize() {
      st.resize();
    },
  };
});
