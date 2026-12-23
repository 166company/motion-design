import {runSim} from '../kit/runtime.js';
import {
  COL, THREE, canvasTex, clamp01, createStudio, createText, cyl, ease, keyed, lerp, makeBoxes, makeFrame,
  makeLamp, makePlant, makeRug, makeSofa, mat, prog, rbox, spring,
} from '../yukaz-kit/kit.js';
import TL from './timeline.json';

// Yük.az · "Seç. Tut. Çatdır." — moving told as a claw machine that never drops the prize.
// A glossy orange claw machine on a mint studio floor. Inside: a pit of balls with
// furniture prizes on the left, a tiny furnished room on the right. The joystick picks
// the sofa, the claw grabs it, wobbles (the classic slip)… and locks orange instead.
// It carries the sofa over and sets it down on the rug of the new room, the lamp turns
// on, then the camera dives into the orange start button and the CTA opens on orange.
// Safe zone x 90–930, y 260–1480. render(t) is pure in t.

const DEFAULTS = {
  duration: TL.duration,
  fps: 60,
  theme: 'light',
  hud: {enabled: false, title: 'Yük.az', subtitle: ''},
  director: {enabled: false},
  watermark: '',
};

const B = 2.2; // deck / pit floor
const GH = 3.3; // glass height
const TOP = B + GH;
const S = 0.48; // sofa scale
const HOME = [0.15, 0.55, 4.65];
const PICK = [-1.0, 0.1];
const SOFA_A = [-1.0, B + 0.36, 0.1];
const SOFA_B = [1.05, B + 0.14, -0.22];
const GRIP = 0.76; // hub centre above sofa base
const HY_GRAB = SOFA_A[1] + GRIP;
const HY_SET = SOFA_B[1] + GRIP;
const L = 0.82; // prong length
const R0 = 0.12;

// deterministic hash 0..1
const hash = (i) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

const chrome = mat('#D9DCDF', {r: 0.18, m: 1, env: 1.3});
const ink = mat(COL.ink, {r: 0.35, cc: 0.6, env: 0.9});
const orangeGloss = mat(COL.orange3d, {r: 0.28, cc: 1, env: 0.85});

const makeClaw = () => {
  const g = new THREE.Group();
  const cap = cyl(0.2, 0.2, 0.08, orangeGloss, 40);
  cap.position.y = 0.13;
  const hub = cyl(0.17, 0.2, 0.26, chrome, 40);
  const ring = cyl(0.205, 0.205, 0.05, ink, 40);
  ring.position.y = -0.1;
  g.add(cap, hub, ring);
  const prongs = [];
  const prongM = mat('#E2E4E6', {r: 0.2, m: 1, env: 1.3, extra: {emissive: new THREE.Color(COL.orange), emissiveIntensity: 0}});
  for (const [th, rc] of [[0, 0.66], [Math.PI, 0.66], [Math.PI / 2, 0.32], [-Math.PI / 2, 0.32]]) {
    const pivot = new THREE.Group();
    pivot.rotation.y = th;
    const hinge = new THREE.Group();
    hinge.position.set(R0, -0.12, 0);
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.055, 16, 12), chrome);
    knob.castShadow = true;
    const arm = cyl(0.036, 0.03, L, prongM, 14);
    arm.position.y = -L / 2;
    const knuckle = new THREE.Mesh(new THREE.SphereGeometry(0.042, 14, 10), prongM);
    knuckle.position.y = -L;
    knuckle.castShadow = true;
    const hook = cyl(0.03, 0.018, 0.2, prongM, 12);
    hook.position.set(-0.07, -L - 0.06, 0);
    hook.rotation.z = -1.0;
    hinge.add(knob, arm, knuckle, hook);
    pivot.add(hinge);
    g.add(pivot);
    prongs.push({hinge, rc});
  }
  g.userData = {prongs, prongM};
  return g;
};

// angle from vertical for a given tip radius
const phiFor = (r) => Math.asin(clamp01((r - R0) / L));

const makeJoystick = () => {
  const g = new THREE.Group();
  const base = cyl(0.17, 0.2, 0.05, chrome, 36);
  const stickG = new THREE.Group();
  const boot = cyl(0.07, 0.11, 0.1, mat('#2A2928', {r: 0.9}), 24);
  boot.position.y = 0.06;
  const stick = cyl(0.028, 0.028, 0.36, chrome, 14);
  stick.position.y = 0.2;
  const ball = new THREE.Mesh(new THREE.SphereGeometry(0.12, 32, 20), ink);
  ball.position.y = 0.4;
  ball.castShadow = true;
  stickG.add(boot, stick, ball);
  g.add(base, stickG);
  g.userData = {stickG};
  return g;
};

const makeButton = () => {
  const g = new THREE.Group();
  const ringB = cyl(0.27, 0.29, 0.07, mat('#FBF7F1', {r: 0.3, cc: 0.8}), 48);
  const domeM = mat(COL.orange3d, {r: 0.22, cc: 1, env: 0.9, extra: {emissive: new THREE.Color('#FF6A1A'), emissiveIntensity: 0}});
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.21, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2), domeM);
  dome.scale.y = 0.6;
  dome.position.y = 0.035;
  dome.castShadow = true;
  g.add(ringB, dome);
  g.userData = {dome, domeM};
  return g;
};

const makeMachine = () => {
  const g = new THREE.Group();
  // base cabinet
  const base = rbox(4.4, B, 3.0, 0.16, orangeGloss);
  base.position.y = B / 2;
  const plinth = rbox(4.5, 0.18, 3.1, 0.06, ink);
  plinth.position.y = 0.09;
  // prize door
  const recess = rbox(1.0, 0.82, 0.08, 0.06, ink);
  recess.position.set(1.15, 0.78, 1.5);
  const flap = rbox(0.86, 0.66, 0.05, 0.04, mat('#2E2D2C', {r: 0.25, cc: 0.8, env: 1}));
  flap.position.set(1.15, 0.8, 1.55);
  const coin = rbox(0.42, 0.62, 0.06, 0.04, chrome);
  coin.position.set(-1.1, 0.85, 1.52);
  const slot = rbox(0.05, 0.26, 0.03, 0.01, ink);
  slot.position.set(-1.1, 0.92, 1.56);
  // a cream stripe along the base
  const stripe = rbox(4.42, 0.08, 3.02, 0.03, mat('#FBF7F1', {r: 0.35, cc: 0.6}));
  stripe.position.y = 1.45;
  g.add(base, plinth, recess, flap, coin, slot, stripe);

  // control panel
  const panel = new THREE.Group();
  panel.position.set(0, B - 0.08, 1.78);
  panel.rotation.x = 0.16;
  const deck = rbox(4.4, 0.22, 0.78, 0.08, ink);
  panel.add(deck);
  const joy = makeJoystick();
  joy.position.set(-0.95, 0.11, 0.02);
  const btn = makeButton();
  btn.position.set(0.75, 0.11, 0.02);
  const btn2 = makeButton();
  btn2.position.set(1.45, 0.11, 0.06);
  btn2.scale.setScalar(0.6);
  btn2.userData.domeM.color.set('#FBF7F1');
  panel.add(joy, btn, btn2);
  g.add(panel);

  // pit floor + back panel
  const pitFloor = rbox(4.1, 0.06, 2.8, 0.02, mat('#F4EEE6', {r: 0.7}));
  pitFloor.position.y = B + 0.03;
  g.add(pitFloor);
  const backTex = canvasTex(1024, 820, (x, w, h) => {
    const gr = x.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, '#FFF6EC');
    gr.addColorStop(1, '#F7E1CF');
    x.fillStyle = gr;
    x.fillRect(0, 0, w, h);
    x.strokeStyle = 'rgba(255,76,0,0.07)';
    x.lineWidth = 34;
    for (let i = -h; i < w; i += 110) {
      x.beginPath();
      x.moveTo(i, h);
      x.lineTo(i + h, 0);
      x.stroke();
    }
  });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(4.2, GH), new THREE.MeshStandardMaterial({map: backTex, roughness: 0.8}));
  back.position.set(0, B + GH / 2, -1.46);
  back.receiveShadow = true;
  g.add(back);

  // pillars
  for (const [x, z] of [[-2.13, 1.43], [2.13, 1.43], [-2.13, -1.43], [2.13, -1.43]]) {
    const p = rbox(0.16, GH, 0.16, 0.05, ink);
    p.position.set(x, B + GH / 2, z);
    g.add(p);
  }
  // glass
  const glassM = new THREE.MeshPhysicalMaterial({color: '#FFFFFF', transparent: true, opacity: 0.07, roughness: 0.02, metalness: 0, clearcoat: 1, envMapIntensity: 1.2, depthWrite: false, side: THREE.DoubleSide});
  for (const [w, x, z, ry] of [[4.1, 0, 1.45, 0], [2.7, -2.13, 0, Math.PI / 2], [2.7, 2.13, 0, Math.PI / 2]]) {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, GH), glassM);
    p.position.set(x, B + GH / 2, z);
    p.rotation.y = ry;
    g.add(p);
  }
  // reflection streaks on the front glass
  const streakM = new THREE.MeshBasicMaterial({color: '#FFFFFF', transparent: true, opacity: 0.16, depthWrite: false});
  for (const [x, w, a] of [[-1.35, 0.32, 0.07], [-0.9, 0.1, 0.06], [1.75, 0.22, 0.05]]) {
    const s = new THREE.Mesh(new THREE.PlaneGeometry(w, GH * 1.25), streakM.clone());
    s.material.opacity = a;
    s.position.set(x, B + GH / 2, 1.47);
    s.rotation.z = -0.42;
    g.add(s);
  }
  // clip streak overflow with a thin frame top/bottom
  const rimTop = rbox(4.4, 0.12, 0.2, 0.04, ink);
  rimTop.position.set(0, TOP - 0.02, 1.43);
  g.add(rimTop);

  // crown
  const crown = rbox(4.6, 0.72, 3.2, 0.18, orangeGloss);
  crown.position.y = TOP + 0.36;
  const crownTop = rbox(4.3, 0.12, 2.9, 0.06, mat('#FBF7F1', {r: 0.35, cc: 0.6}));
  crownTop.position.y = TOP + 0.76;
  const logo = canvasTex(1400, 260, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    x.font = '700 190px Unbounded';
    x.textBaseline = 'middle';
    x.textAlign = 'left';
    const a = x.measureText('yük').width;
    const b = x.measureText('az').width;
    const tot = a + 70 + b;
    const x0 = (w - tot) / 2;
    x.fillStyle = '#FFFFFF';
    x.fillText('yük', x0, h / 2 + 8);
    x.fillStyle = COL.ink;
    x.beginPath();
    x.arc(x0 + a + 35, h / 2 + 8, 22, 0, Math.PI * 2);
    x.fill();
    x.fillStyle = '#FFFFFF';
    x.fillText('az', x0 + a + 70, h / 2 + 8);
  });
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 0.48), new THREE.MeshStandardMaterial({map: logo, transparent: true, roughness: 0.4}));
  sign.position.set(-0.2, TOP + 0.38, 1.605);
  g.add(crown, crownTop, sign);
  // marquee bulbs
  const bulbs = [];
  for (let i = 0; i < 14; i++) {
    const m = new THREE.MeshStandardMaterial({color: '#FFF3E2', emissive: new THREE.Color('#FFE2B8'), emissiveIntensity: 0.4, roughness: 0.3});
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.055, 14, 10), m);
    b.position.set(-2.05 + i * (4.1 / 13), TOP + 0.08, 1.62);
    g.add(b);
    bulbs.push(m);
  }
  // gantry rails under the crown
  for (const z of [-1.25, 1.25]) {
    const r = rbox(4.0, 0.06, 0.06, 0.02, chrome);
    r.position.set(0, TOP - 0.1, z);
    g.add(r);
  }
  const bridge = rbox(0.1, 0.08, 2.6, 0.02, chrome);
  bridge.position.y = TOP - 0.16;
  const carriage = rbox(0.34, 0.16, 0.34, 0.05, ink);
  carriage.position.y = TOP - 0.24;
  const cable = cyl(0.012, 0.012, 1, mat('#8F8C88', {r: 0.4, m: 0.8}), 8);
  g.add(bridge, carriage, cable);
  g.userData = {joy, btn, bulbs, bridge, carriage, cable};
  return g;
};

const makeMiniRoom = () => {
  const g = new THREE.Group();
  const floorM = mat(COL.floorB, {r: 0.55, cc: 0.25});
  const slab = rbox(1.85, 0.12, 2.55, 0.04, floorM);
  slab.position.set(1.08, B + 0.06, -0.08);
  const wm = mat(COL.wallB, {r: 0.9});
  const bw = rbox(1.85, 1.2, 0.08, 0.03, wm);
  bw.position.set(1.08, B + 0.72, -1.32);
  const rw = rbox(0.08, 1.2, 2.55, 0.03, wm);
  rw.position.set(1.97, B + 0.72, -0.08);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.5), new THREE.MeshStandardMaterial({color: '#DCEBF1', emissive: '#F4FAFF', emissiveIntensity: 0.5, roughness: 0.1}));
  win.position.set(1.93, B + 0.85, -0.5);
  win.rotation.y = -Math.PI / 2;
  const winF = rbox(0.04, 0.58, 0.5, 0.01, mat('#FFFFFF', {r: 0.4}));
  winF.position.set(1.94, B + 0.85, -0.5);
  g.add(slab, bw, rw, winF, win);
  const rug = makeRug('#FF7A3A', 0.62);
  rug.position.set(1.05, B + 0.13, 0.05);
  g.add(rug);
  const frame = makeFrame();
  frame.scale.setScalar(0.42);
  frame.position.set(1.0, B + 0.92, -1.27);
  const lamp = makeLamp();
  lamp.scale.setScalar(0.42);
  lamp.position.set(1.72, B + 0.12, -0.95);
  const plant = makePlant();
  plant.scale.setScalar(0.38);
  plant.position.set(0.42, B + 0.12, -1.0);
  g.add(frame, lamp, plant);
  g.userData = {lamp};
  return g;
};

runSim(DEFAULTS, async ({cfg, canvas, capture}) => {
  const COVER = !!cfg.cover;
  const BG = new THREE.Color('#CDEBDD');
  const {st, scene, camera, look} = await createStudio(canvas, capture, {bg: BG.clone().multiplyScalar(1.1).toArray()});
  scene.traverse((o) => {
    if (o.isMesh && o.material.isShadowMaterial) {
      o.material.color.set('#123F2E');
      o.material.opacity = 0.4;
    }
    if (o.isHemisphereLight) o.groundColor.set('#C2DDCF');
  });

  const machine = makeMachine();
  scene.add(machine);
  const room = makeMiniRoom();
  scene.add(room);
  const {joy, btn, bulbs, bridge, carriage, cable} = machine.userData;

  // ball pit (left half)
  const ballGeo = new THREE.SphereGeometry(1, 20, 14);
  const ballCols = [COL.orange3d, '#FBF7F1', '#2B2A29', '#7FC7A6', '#F6B48A'];
  const balls = ballCols.map((c) => {
    const m = new THREE.InstancedMesh(ballGeo, mat(c, {r: 0.25, cc: 0.8, env: 0.9}), 60);
    m.castShadow = true;
    m.receiveShadow = true;
    m.count = 0;
    scene.add(m);
    return m;
  });
  const dummy = new THREE.Object3D();
  let n = 0;
  for (let layer = 0; layer < 2; layer++) {
    for (let ix = 0; ix < 8; ix++) {
      for (let iz = 0; iz < 7; iz++) {
        const h = hash(n * 3.1 + 7);
        const r = 0.12 + hash(n * 5.7 + 1) * 0.05;
        const x = -2.0 + ix * 0.27 + (layer ? 0.13 : 0) + (hash(n + 0.5) - 0.5) * 0.06;
        const z = -1.25 + iz * 0.38 + (layer ? 0.19 : 0) + (hash(n + 9.5) - 0.5) * 0.06;
        if (x > -0.05) continue;
        if (layer === 1 && hash(n * 2.3) < 0.25) continue;
        dummy.position.set(x, B + 0.06 + r + layer * 0.17, z);
        dummy.scale.setScalar(r);
        dummy.updateMatrix();
        const m = balls[Math.floor(h * ballCols.length)];
        m.setMatrixAt(m.count++, dummy.matrix);
        n++;
      }
    }
  }
  balls.forEach((m) => (m.instanceMatrix.needsUpdate = true));

  // prizes
  const sofa = makeSofa();
  sofa.scale.setScalar(S);
  sofa.traverse((o) => {
    if (o.isMesh && o.material.isMeshPhysicalMaterial) {
      o.material = o.material.clone();
      o.material.emissive = new THREE.Color(COL.orange);
      o.material.emissiveIntensity = 0;
    }
  });
  scene.add(sofa);
  const boxes = makeBoxes();
  boxes.scale.setScalar(0.42);
  boxes.position.set(-1.62, B + 0.34, -0.85);
  boxes.rotation.y = 0.4;
  const box2 = rbox(0.42, 0.34, 0.36, 0.03, mat(COL.kraft, {r: 0.85}));
  box2.position.set(-1.7, B + 0.48, 0.85);
  box2.rotation.set(0.12, -0.35, 0.08);
  const plantP = makePlant();
  plantP.scale.setScalar(0.36);
  plantP.position.set(-0.4, B + 0.32, -0.95);
  plantP.rotation.z = 0.12;
  const chair = new THREE.Group();
  const cs = rbox(0.5, 0.12, 0.46, 0.05, mat('#55524E', {r: 0.9, sheen: 0.5}));
  cs.position.y = 0.3;
  const cb = rbox(0.5, 0.42, 0.1, 0.05, mat('#55524E', {r: 0.9, sheen: 0.5}));
  cb.position.set(0, 0.55, -0.2);
  chair.add(cs, cb);
  for (const [x, z] of [[-0.2, 0.18], [0.2, 0.18], [-0.2, -0.18], [0.2, -0.18]]) {
    const l = cyl(0.025, 0.02, 0.26, mat('#C89A68', {r: 0.6}), 10);
    l.position.set(x, 0.13, z);
    chair.add(l);
  }
  chair.position.set(-0.45, B + 0.3, 0.8);
  chair.rotation.set(0.1, 0.7, -0.15);
  scene.add(boxes, box2, plantP, chair);

  const claw = makeClaw();
  scene.add(claw);

  const text = createText({
    label: 'YÜK.AZ · DAŞINMA',
    heads: [
      ['Ağır yük', '?', 'Bizim pəncə onu da tutur.', TL.hook, TL.headA - 0.35],
      ['Seç', '.', 'Nəyi, nə vaxt istəsəniz: 7/24.', TL.headA, TL.headB - 0.35],
      ['Tut', '.', 'Möhkəm tutur, heç vaxt salmır.', TL.headB, TL.headC - 0.35],
      ['Çatdır', '.', 'Yeni evdə, düz yerinə.', TL.headC, TL.zoom],
    ],
    steps: [TL.headA, TL.headB, TL.headC],
    labelOut: TL.zoom,
    end: {iris: TL.iris, lockup: TL.lockup, words: [['Seç.', TL.l1], ['Tut.', TL.l2], ['Çatdır.', TL.l3]], slogan: TL.slogan, pill: TL.pill, cta: TL.cta, footer: TL.footer},
    cover: {lines: ['Seç', 'Tut', 'Çatdır']},
    isCover: COVER,
  });

  // claw carriage (x, z) and hub height
  const clawXZ = (t) => {
    const k = [
      [0, [HOME[0], HOME[1]]],
      [TL.glide, [HOME[0], HOME[1]]],
      [TL.glideEnd, [PICK[0], PICK[1]]],
      [TL.carry, [PICK[0], PICK[1]]],
      [TL.carryEnd, [SOFA_B[0], SOFA_B[2]]],
      [TL.riseEnd - 0.2, [SOFA_B[0], SOFA_B[2]]],
      [TL.duration, [SOFA_B[0] - 0.5, SOFA_B[2] + 0.4]],
    ];
    return keyed(k, t, ease.io);
  };
  const hubY = (t) => {
    const k = [
      [0, [HOME[2]]],
      [TL.drop, [HOME[2]]],
      [TL.dropEnd, [HY_GRAB]],
      [TL.lift, [HY_GRAB]],
      [TL.liftEnd, [HOME[2] - 0.1]],
      [TL.lower, [HOME[2] - 0.1]],
      [TL.lowerEnd, [HY_SET]],
      [TL.rise, [HY_SET]],
      [TL.riseEnd, [HOME[2]]],
    ];
    return keyed(k, t, ease.io)[0];
  };
  // tip radius per prong: open → close → loosen (jiggle) → lock → open
  const grip = (t, rc) => {
    const open = 0.82;
    let r = open;
    r = lerp(open, rc, prog(t, TL.close, TL.closeEnd, ease.o));
    if (t > TL.jiggle) r += 0.05 * prog(t, TL.jiggle, TL.jiggle + 0.25) * (1 - prog(t, TL.hero - 0.06, TL.hero + 0.04));
    if (t > TL.open) r = lerp(rc, open, prog(t, TL.open, TL.openEnd, ease.o));
    if (t < TL.close - 0.6) r = lerp(0.42, open, prog(t, TL.drop - 0.2, TL.drop + 0.4, ease.o));
    return r;
  };
  const held = (t) => t >= TL.closeEnd - 0.05 && t < TL.open + 0.05;

  const camKeys = (t) => {
    const k = [
      [0, [9.0, 8.6, 23.0, 0.3, 4.75, 0]],
      [2.0, [7.6, 8.3, 22.0, 0.1, 4.7, 0]],
      [4.3, [4.0, 8.0, 21.2, -0.25, 4.6, 0]],
      [7.25, [2.6, 7.6, 20.4, -0.1, 4.55, 0]],
      [9.4, [6.6, 8.0, 21.0, 0.4, 4.6, 0]],
      [TL.press, [5.4, 7.8, 20.0, 0.35, 4.5, 0.2]],
    ];
    const c = [...keyed(k, t, ease.io)];
    // dive into the start button
    const z = prog(t, TL.zoom, TL.iris + 0.1, (x) => x * x * (3 - 2 * x));
    if (z > 0) {
      const bp = new THREE.Vector3();
      btn.getWorldPosition(bp);
      const end = [bp.x + 0.01, bp.y + 0.32, bp.z + 0.16, bp.x, bp.y, bp.z];
      const zz = Math.pow(z, 1.15);
      for (let i = 0; i < 6; i++) c[i] = lerp(c[i], end[i], i < 3 ? zz : Math.min(1, z * 1.6));
    }
    return c;
  };

  const tmpV = new THREE.Vector3();
  return {
    render(t) {
      machine.updateMatrixWorld(true);
      const c = COVER ? [3.4, 7.6, 24.5, -0.1, 6.4, 0] : camKeys(t);
      const drift = COVER || t > TL.zoom ? 0 : Math.sin(t * 0.4) * 0.18;
      look(c[0] + drift, c[1], c[2], c[3], c[4], c[5]);

      const tc = COVER ? TL.hero + 0.3 : t;
      // carriage + claw
      const [cx, cz] = clawXZ(tc);
      // pendulum lag from carriage acceleration
      const acc = (a) => (clawXZ(tc + 0.06)[a] - 2 * clawXZ(tc)[a] + clawXZ(tc - 0.06)[a]) / 0.0036;
      let swingX = -acc(0) * 0.012;
      let swingZ = acc(1) * 0.012;
      // jiggle (the classic slip) then the lock
      const jig = tc > TL.jiggle && tc < TL.hero + 0.1 ? Math.sin((tc - TL.jiggle) * 46) * 0.05 * prog(tc, TL.jiggle, TL.jiggle + 0.15) * (1 - prog(tc, TL.hero - 0.08, TL.hero + 0.05)) : 0;
      const lockKick = tc > TL.hero ? (1 - spring(tc, TL.hero, 18, 0.35)) * 0.06 : 0;
      swingX = Math.max(-0.14, Math.min(0.14, swingX)) + jig;
      swingZ = Math.max(-0.14, Math.min(0.14, swingZ));
      const hy = hubY(tc) + lockKick;
      bridge.position.x = cx;
      carriage.position.set(cx, TOP - 0.24, cz);
      claw.position.set(cx, hy, cz);
      claw.rotation.set(swingZ, 0, swingX);
      const cableTop = TOP - 0.3;
      const cableLen = cableTop - (hy + 0.18);
      cable.scale.y = Math.max(0.01, cableLen);
      cable.position.set(cx, hy + 0.18 + cableLen / 2, cz);
      cable.rotation.set(swingZ * 0.5, 0, swingX * 0.5);

      // prongs
      const flash = COVER ? 0.5 : prog(tc, TL.hero - 0.02, TL.hero + 0.1, ease.o) * (1 - prog(tc, TL.hero + 0.5, TL.hero + 1.3, ease.io)) + 0.0;
      claw.userData.prongM.emissiveIntensity = 0.85 * flash;
      claw.userData.prongM.color.set(flash > 0.02 ? '#FFB48A' : '#E2E4E6');
      claw.userData.prongM.color.lerp(new THREE.Color('#E2E4E6'), 1 - flash);
      for (const p of claw.userData.prongs) {
        p.hinge.rotation.z = phiFor(grip(tc, p.rc));
      }

      // sofa
      const sel = COVER ? 0 : prog(t, TL.stick + 0.2, TL.stick + 0.5, ease.o) * (1 - prog(t, TL.closeEnd, TL.closeEnd + 0.4, ease.o));
      const pulse = 0.5 + 0.5 * Math.sin(t * 9);
      sofa.traverse((o) => {
        if (o.isMesh && o.material.emissive && o.material.isMeshPhysicalMaterial) o.material.emissiveIntensity = (0.1 + 0.1 * pulse) * sel;
      });
      if (held(tc)) {
        // hang under the hub, following its swing
        tmpV.set(0, -GRIP - (tc > TL.jiggle ? 0.04 * prog(tc, TL.jiggle, TL.jiggle + 0.3) * (1 - prog(tc, TL.hero - 0.06, TL.hero + 0.06)) : 0), 0);
        tmpV.applyEuler(claw.rotation);
        sofa.position.set(cx + tmpV.x, hy + tmpV.y, cz + tmpV.z);
        sofa.rotation.set(claw.rotation.x * 1.3, 0, claw.rotation.z * 1.3);
        sofa.scale.set(S, S, S);
      } else if (tc < TL.close) {
        sofa.position.set(...SOFA_A);
        sofa.rotation.set(0, 0, 0);
        sofa.scale.setScalar(S);
      } else {
        sofa.position.set(...SOFA_B);
        sofa.rotation.set(0, 0, 0);
        const land = 1 - spring(tc, TL.lowerEnd, 22, 0.32);
        sofa.scale.set(S * (1 + land * 0.04), S * (1 - land * 0.07), S * (1 + land * 0.04));
      }
      // the balls under the sofa nudge when the claw sinks in
      const dip = prog(t, TL.dropEnd - 0.15, TL.dropEnd + 0.1, ease.o) * (1 - prog(t, TL.lift, TL.lift + 0.5));
      chair.rotation.z = -0.15 + dip * 0.05;
      box2.position.y = B + 0.48 + dip * 0.015;

      // lamp in the new room
      const on = COVER ? 1 : prog(t, TL.lamp, TL.lamp + 0.5, ease.o);
      room.userData.lamp.userData.bulb.intensity = 1.6 * on;
      room.userData.lamp.userData.shadeM.emissiveIntensity = 0.35 * on;

      // marquee chase
      bulbs.forEach((m, i) => {
        const ph = (t * 6 - i) % 3;
        m.emissiveIntensity = (COVER ? i % 2 === 0 : ph >= 0 && ph < 1) ? 1.4 : 0.25;
      });

      // joystick
      const sx = -0.38 * prog(t, TL.stick, TL.stick + 0.2, ease.o) * (1 - prog(t, TL.glideEnd - 0.2, TL.glideEnd + 0.05, ease.o));
      const sx2 = 0.38 * prog(t, TL.carry, TL.carry + 0.2, ease.o) * (1 - prog(t, TL.carryEnd - 0.2, TL.carryEnd + 0.05, ease.o));
      const sz = -0.25 * prog(t, TL.stick, TL.stick + 0.2, ease.o) * (1 - prog(t, TL.glideEnd - 0.2, TL.glideEnd + 0.05, ease.o)) + 0.25 * prog(t, TL.carry, TL.carry + 0.2) * (1 - prog(t, TL.carryEnd - 0.2, TL.carryEnd));
      joy.userData.stickG.rotation.set(-sz * 0.9 * (COVER ? 0 : 1), 0, (sx + sx2) * (COVER ? 0 : 1) * -1);
      // start button press (drop + hero) and glow before the dive
      const pr = (d) => prog(t, d, d + 0.06, ease.o) * (1 - prog(t, d + 0.14, d + 0.26, ease.o));
      const press = Math.max(pr(TL.drop - 0.2), pr(TL.press));
      btn.userData.dome.position.y = 0.035 - press * 0.06;
      btn.userData.domeM.emissiveIntensity = 0.6 * prog(t, TL.press, TL.zoom + 0.3, ease.o);

      if (text.needs3d(t)) st.render();
      text.render(t);
      return {};
    },
    resize() {
      st.resize();
    },
  };
});
