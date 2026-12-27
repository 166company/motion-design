import {runSim} from '../kit/runtime.js';
import {
  COL, THREE, canvasTex, clamp01, createStudio, createText, cyl, ease, keyed, lerp, makeVan, mat, prog, rbox, spring,
} from '../yukaz-kit/kit.js';
import TL from './timeline.json';

// Yük.az · "Gecə də, gündüz də." — moving told as a light switch.
// A giant wall switch stands behind a toy street. In daylight the crew loads boxes from the old house
// into a Yük.az van (Gündüz). The orange rocker flips: the sky turns navy, stars and moon come out,
// street lamps pop on, headlights cut the dark, and the van just keeps driving (Gecə?). At the new house
// the boxes hop inside and its windows light up, then the switch flips back to morning (7/24).
// The camera pushes into the orange rocker and the CTA opens. Safe zone x 90–930, y 260–1480.
// render(t) is pure.

const DEFAULTS = {
  duration: TL.duration,
  fps: 60,
  theme: 'light',
  hud: {enabled: false, title: 'Yük.az', subtitle: ''},
  director: {enabled: false},
  watermark: '',
};

const G = 1.0; // board top (a thick diorama block)
const VS = 0.78; // van scale
const ROADZ = 1.6;
const VX0 = -0.15; // van parked at the old house
const VX1 = 8.3; // van parked at the new house
const REAR = -1.75; // rear opening, world offset from van centre
const OLD = {x: -3.5, z: -0.9, door: -2.95};
const NEW = {x: 5.0, z: -0.9, door: 5.55};
const SW = {x: 2.9, z: -2.55, y: G + 2.7}; // switch plate centre

// deterministic pseudo random (setup only)
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

const glowTex = (inner, outer) =>
  canvasTex(256, 256, (x, w, h) => {
    const g = x.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    g.addColorStop(0, inner);
    g.addColorStop(0.25, outer);
    g.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = g;
    x.fillRect(0, 0, w, h);
  });

const makeHouse = (wall, roof, trim) => {
  const g = new THREE.Group();
  const W = 2.5, H = 2.0, D = 2.0;
  const body = rbox(W, H, D, 0.08, mat(wall, {r: 0.75}));
  body.position.y = H / 2;
  const sh = new THREE.Shape();
  sh.moveTo(-W / 2 - 0.22, 0);
  sh.lineTo(W / 2 + 0.22, 0);
  sh.lineTo(0, 1.25);
  sh.closePath();
  const roofGeo = new THREE.ExtrudeGeometry(sh, {depth: D + 0.3, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.04, bevelSegments: 3});
  roofGeo.translate(0, 0, -(D + 0.3) / 2);
  const roofM = new THREE.Mesh(roofGeo, mat(roof, {r: 0.5, cc: 0.4}));
  roofM.position.y = H - 0.02;
  roofM.castShadow = roofM.receiveShadow = true;
  const chim = rbox(0.32, 0.7, 0.32, 0.04, mat(wall, {r: 0.75}));
  chim.position.set(-0.65, H + 0.75, -0.3);
  const plinth = rbox(W + 0.12, 0.14, D + 0.12, 0.04, mat(trim, {r: 0.6}));
  plinth.position.y = 0.07;
  g.add(body, roofM, chim, plinth);
  // door
  const door = rbox(0.62, 1.12, 0.06, 0.03, mat(trim, {r: 0.45, cc: 0.5}));
  door.position.set(0.55, 0.63, D / 2 + 0.02);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 10), mat('#C9973F', {r: 0.3, m: 1}));
  knob.position.set(0.77, 0.62, D / 2 + 0.07);
  g.add(door, knob);
  // windows (shared material per house so they light together)
  const winM = new THREE.MeshStandardMaterial({color: '#3A4C66', roughness: 0.15, metalness: 0.1, emissive: new THREE.Color('#FFB866'), emissiveIntensity: 0});
  const frameM = mat('#FFFFFF', {r: 0.5});
  const wins = [[-0.55, 0.95, D / 2 + 0.01, 0.7, 0.66, 0], [0, 1.45, -D / 2 - 0.01, 0.5, 0.4, 0]];
  wins.push([-W / 2 - 0.01, 1.05, 0.15, 0.7, 0.62, 1]);
  for (const [x, y, z, w, h, side] of wins) {
    const grp = new THREE.Group();
    const f = rbox(w + 0.1, h + 0.1, 0.05, 0.02, frameM);
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), winM);
    p.position.z = 0.03;
    const bar = rbox(0.04, h, 0.03, 0.01, frameM);
    bar.position.z = 0.045;
    const bar2 = rbox(w, 0.04, 0.03, 0.01, frameM);
    bar2.position.z = 0.045;
    grp.add(f, p, bar, bar2);
    grp.position.set(x, y, z);
    if (side) grp.rotation.y = -Math.PI / 2;
    if (z < 0) grp.rotation.y = Math.PI;
    g.add(grp);
  }
  // gable round window
  const round = new THREE.Mesh(new THREE.CircleGeometry(0.2, 32), winM);
  round.position.set(0, H + 0.45, D / 2 + 0.17);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.21, 0.035, 8, 32), frameM);
  ring.position.copy(round.position);
  g.add(round, ring);
  g.userData = {winM};
  return g;
};

const makeTree = (s) => {
  const g = new THREE.Group();
  const trunk = cyl(0.07, 0.09, 0.9, mat('#6B4A33', {r: 0.8}), 12);
  trunk.position.y = 0.45;
  const leaf = mat('#3E7D5E', {r: 0.65, sheen: 0.4});
  const c1 = new THREE.Mesh(new THREE.SphereGeometry(0.62, 28, 20), leaf);
  c1.position.y = 1.35;
  c1.scale.set(1, 1.12, 1);
  const c2 = new THREE.Mesh(new THREE.SphereGeometry(0.4, 24, 16), leaf);
  c2.position.set(0.32, 1.05, 0.15);
  for (const m of [c1, c2]) m.castShadow = m.receiveShadow = true;
  g.add(trunk, c1, c2);
  g.scale.setScalar(s);
  return g;
};

const makeLampPost = (glow) => {
  const g = new THREE.Group();
  const ink = mat('#2B2A33', {r: 0.35, m: 0.4});
  const pole = cyl(0.04, 0.055, 2.6, ink, 14);
  pole.position.y = 1.3;
  const arm = rbox(0.5, 0.05, 0.05, 0.02, ink);
  arm.position.set(0.0, 2.6, 0.2);
  arm.rotation.y = Math.PI / 2;
  const head = cyl(0.08, 0.2, 0.16, ink, 24);
  head.position.set(0, 2.55, 0.42);
  const bulbM = new THREE.MeshStandardMaterial({color: '#F2EDE4', emissive: new THREE.Color('#FFC778'), emissiveIntensity: 0});
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.09, 16, 12), bulbM);
  bulb.position.set(0, 2.45, 0.42);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({map: glow, color: '#FFC27A', transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false}));
  halo.position.copy(bulb.position);
  halo.scale.setScalar(1.6);
  const light = new THREE.PointLight('#FFB86B', 0, 5.5, 1.5);
  light.position.set(0, 2.3, 0.45);
  g.add(pole, arm, head, bulb, halo, light);
  g.userData = {bulbM, halo, light};
  return g;
};

const makeBox = () => {
  const g = new THREE.Group();
  const b = rbox(0.62, 0.5, 0.52, 0.035, mat(COL.kraft, {r: 0.85}));
  const tape = rbox(0.14, 0.012, 0.54, 0.004, mat(COL.orange3d, {r: 0.4, cc: 0.5}));
  tape.position.y = 0.252;
  const tape2 = rbox(0.14, 0.5, 0.012, 0.004, tape.material);
  tape2.position.z = 0.262;
  g.add(b, tape, tape2);
  return g;
};

const makeSwitch = () => {
  const g = new THREE.Group();
  const cream = mat('#F5EFE6', {r: 0.32, cc: 0.8, env: 1.0});
  const plate = rbox(3.7, 5.4, 0.32, 0.36, cream);
  const bezel = rbox(2.12, 3.36, 0.14, 0.14, mat('#E6DDD0', {r: 0.4, cc: 0.5}));
  bezel.position.z = 0.2;
  const well = rbox(1.92, 3.14, 0.1, 0.1, mat('#2A2626', {r: 0.7}));
  well.position.z = 0.24;
  const screwM = mat('#BDB6AC', {r: 0.25, m: 0.9, env: 1.4});
  for (const y of [-2.25, 2.25]) {
    const s = cyl(0.17, 0.17, 0.06, screwM, 32);
    s.rotation.x = Math.PI / 2;
    s.position.set(0, y, 0.18);
    const slot = rbox(0.24, 0.035, 0.03, 0.01, mat('#6E6861', {r: 0.5}));
    slot.position.set(0, y, 0.215);
    slot.rotation.z = y > 0 ? 0.5 : -0.3;
    g.add(s, slot);
  }
  // rocker on a pivot
  const pivot = new THREE.Group();
  pivot.position.z = 0.32;
  const rockM = mat(COL.orange3d, {r: 0.3, cc: 1, env: 0.8});
  const rocker = rbox(1.78, 3.0, 0.34, 0.16, rockM);
  const icons = canvasTex(512, 860, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    x.fillStyle = 'rgba(255,255,255,.95)';
    x.strokeStyle = 'rgba(255,255,255,.95)';
    // sun (top)
    const cx = w / 2, sy = h * 0.24;
    x.beginPath();
    x.arc(cx, sy, 58, 0, Math.PI * 2);
    x.fill();
    x.lineWidth = 20;
    x.lineCap = 'round';
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2;
      x.beginPath();
      x.moveTo(cx + Math.cos(a) * 92, sy + Math.sin(a) * 92);
      x.lineTo(cx + Math.cos(a) * 124, sy + Math.sin(a) * 124);
      x.stroke();
    }
    // moon (bottom)
    const my = h * 0.76;
    x.beginPath();
    x.arc(cx, my, 100, 0, Math.PI * 2);
    x.fill();
    x.globalCompositeOperation = 'destination-out';
    x.beginPath();
    x.arc(cx + 52, my - 40, 88, 0, Math.PI * 2);
    x.fill();
    x.globalCompositeOperation = 'source-over';
    // centre groove
  });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 2.52), new THREE.MeshStandardMaterial({map: icons, transparent: true, roughness: 0.4}));
  face.position.z = 0.172;
  pivot.add(rocker, face);
  g.add(plate, bezel, well, pivot);
  g.userData = {pivot};
  return g;
};

// rear doors + dark load opening for the kit van (same as yukaz-terezi)
const addRearDoors = (van) => {
  const body = van.userData.body;
  const hole = new THREE.Mesh(new THREE.PlaneGeometry(1.78, 1.72), new THREE.MeshStandardMaterial({color: '#0C0B0A', roughness: 1}));
  hole.rotation.y = -Math.PI / 2;
  hole.position.set(-2.212, 1.35, 0);
  body.add(hole);
  const dm = mat(COL.ink, {r: 0.32, cc: 1, env: 0.9});
  const om = mat(COL.orange3d, {r: 0.35, cc: 0.8});
  return [-1, 1].map((s) => {
    const hinge = new THREE.Group();
    hinge.position.set(-2.24, 1.35, s * 0.97);
    const leaf = rbox(0.06, 1.8, 0.95, 0.03, dm);
    leaf.position.z = -s * 0.475;
    const stripe = rbox(0.065, 0.14, 0.95, 0.02, om);
    stripe.position.set(0, -0.55, -s * 0.475);
    hinge.add(leaf, stripe);
    body.add(hinge);
    return {hinge, s};
  });
};

runSim(DEFAULTS, async ({cfg, canvas, capture}) => {
  const COVER = !!cfg.cover;
  const DAY = new THREE.Color('#C9E6F1');
  const NIGHT = new THREE.Color('#0E1A38');
  const {st, scene, camera, sun, look} = await createStudio(canvas, capture, {bg: DAY.toArray()});
  let hemi, rim, shadowFloor;
  scene.traverse((o) => {
    if (o.isMesh && o.material.isShadowMaterial) shadowFloor = o;
    if (o.isHemisphereLight) hemi = o;
    if (o.isDirectionalLight && o !== sun) rim = o;
  });
  shadowFloor.material.color.set('#16233F');
  for (const k of ['left', 'bottom']) sun.shadow.camera[k] = -16;
  for (const k of ['right', 'top']) sun.shadow.camera[k] = 16;
  sun.shadow.mapSize.set(4096, 4096);
  sun.shadow.camera.updateProjectionMatrix();

  // street board
  const board = rbox(16, G, 6.6, 0.14, mat('#E9DFCD', {r: 0.7, cc: 0.2}));
  board.position.set(1.8, G / 2, 0.15);
  const band = rbox(16.04, 0.14, 6.64, 0.05, mat(COL.orange3d, {r: 0.4, cc: 0.6}));
  band.position.set(1.8, G - 0.32, 0.15);
  const foot = rbox(16.3, 0.12, 6.9, 0.05, mat('#2B2A33', {r: 0.5}));
  foot.position.set(1.8, 0.06, 0.15);
  scene.add(band, foot);
  const grass = rbox(15.6, 0.04, 2.7, 0.02, mat('#B9CF9E', {r: 0.9, sheen: 0.4}));
  grass.position.set(1.8, G + 0.02, -1.5);
  const road = rbox(16, 0.03, 1.75, 0.01, mat('#3B3C45', {r: 0.85}));
  road.position.set(1.8, G + 0.015, ROADZ);
  const kerb = rbox(16, 0.08, 0.12, 0.02, mat('#FFFFFF', {r: 0.6}));
  kerb.position.set(1.8, G + 0.04, ROADZ - 0.94);
  scene.add(board, grass, road, kerb);
  const dashM = mat('#F4EFE6', {r: 0.6});
  for (let x = -5.6; x < 9.6; x += 1.1) {
    const d = rbox(0.55, 0.012, 0.08, 0.004, dashM);
    d.position.set(x, G + 0.035, ROADZ);
    scene.add(d);
  }
  // paths from doors to the kerb
  for (const h of [OLD, NEW]) {
    const p = rbox(0.7, 0.05, 1.0, 0.02, mat('#F3ECDF', {r: 0.7}));
    p.position.set(h.door, G + 0.03, 0.55);
    scene.add(p);
  }

  const sw = makeSwitch();
  sw.position.set(SW.x, SW.y, SW.z);
  scene.add(sw);
  const {pivot} = sw.userData;

  const oldH = makeHouse('#E8DCCB', '#6F7C8E', '#8E7C6A');
  oldH.position.set(OLD.x, G, OLD.z);
  const newH = makeHouse('#FFFFFF', COL.orange3d, '#2B2A33');
  newH.position.set(NEW.x, G, NEW.z);
  scene.add(oldH, newH);

  for (const [x, z, s] of [[-5.55, -1.5, 1.0], [-0.7, -1.9, 0.85], [0.35, -1.4, 1.1], [7.15, -1.6, 1.0], [8.4, -0.7, 0.8]]) {
    const tr = makeTree(s);
    tr.position.set(x, G, z);
    scene.add(tr);
  }
  const glow = glowTex('rgba(255,255,255,1)', 'rgba(255,255,255,.35)');
  const lamps = [-1.25, 1.2, 3.0, 9.1].map((x) => {
    const l = makeLampPost(glow);
    l.position.set(x, G, 0.45);
    scene.add(l);
    // warm pool of light on the pavement/road
    const pool = new THREE.Mesh(new THREE.CircleGeometry(1.5, 48), new THREE.MeshBasicMaterial({map: glow, color: '#FFB060', transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false}));
    pool.rotation.x = -Math.PI / 2;
    pool.position.set(x, G + 0.05, 1.05);
    scene.add(pool);
    l.userData.pool = pool;
    return l;
  });

  // sky: sun, moon, stars
  const sunDisk = new THREE.Mesh(new THREE.SphereGeometry(0.62, 32, 24), new THREE.MeshBasicMaterial({color: '#FFD36B'}));
  const sunGlow = new THREE.Sprite(new THREE.SpriteMaterial({map: glow, color: '#FFE3A0', transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending, depthWrite: false}));
  sunGlow.scale.setScalar(4.2);
  const sunG = new THREE.Group();
  sunG.add(sunDisk, sunGlow);
  const moonTex = canvasTex(256, 256, (x, w, h) => {
    x.fillStyle = '#FFF4DC';
    x.fillRect(0, 0, w, h);
    for (const [cx, cy, r, a] of [[80, 90, 30, 0.1], [170, 150, 22, 0.08], [120, 190, 16, 0.07], [190, 70, 12, 0.06]]) {
      x.fillStyle = `rgba(150,130,100,${a})`;
      x.beginPath();
      x.arc(cx, cy, r, 0, Math.PI * 2);
      x.fill();
    }
  });
  const moonDisk = new THREE.Mesh(new THREE.SphereGeometry(0.55, 32, 24), new THREE.MeshBasicMaterial({map: moonTex}));
  const moonGlow = new THREE.Sprite(new THREE.SpriteMaterial({map: glow, color: '#BFD2FF', transparent: true, opacity: 0.7, blending: THREE.AdditiveBlending, depthWrite: false}));
  moonGlow.scale.setScalar(3.6);
  const moonG = new THREE.Group();
  moonG.add(moonDisk, moonGlow);
  camera.add(sunG, moonG);
  for (const g of [sunG, moonG]) g.scale.setScalar(1.4);

  // stars live in camera space (they're infinitely far): a band below the headline, never behind text
  const SD = 52, HW = SD * Math.tan((15 * Math.PI) / 180), HH = HW, WW = HW * 0.5625;
  const pxY = (py) => ((960 - py) / 960) * HH;
  const pxX = (px) => ((px - 540) / 540) * WW;
  const NS = 120;
  const starPos = new Float32Array(NS * 3);
  for (let i = 0; i < NS; i++) {
    starPos[i * 3] = pxX(rnd() * 1080);
    starPos[i * 3 + 1] = pxY(600 + rnd() * 650);
    starPos[i * 3 + 2] = -SD;
  }
  const starGeo = new THREE.BufferGeometry();
  starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
  const starTex = glowTex('rgba(255,255,255,1)', 'rgba(255,255,255,.5)');
  const stars = new THREE.Points(starGeo, new THREE.PointsMaterial({size: 8, sizeAttenuation: false, map: starTex, color: '#FFF6E0', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending}));
  stars.frustumCulled = false;
  camera.add(stars);
  const bigStars = [[160, 700], [420, 640], [760, 690], [960, 760], [610, 830], [90, 900]].map(([x, y], i) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({map: starTex, color: '#FFF1D0', transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false}));
    s.position.set(pxX(x), pxY(y), -SD + 1);
    s.userData.ph = i * 1.7;
    camera.add(s);
    return s;
  });
  const CEL = {x: pxX(250) * 44 / SD, z: -44, up: pxY(740) * 44 / SD, down: pxY(1050) * 44 / SD};

  // van
  const van = makeVan();
  van.scale.setScalar(VS);
  const doors = addRearDoors(van);
  scene.add(van);
  const beamTex = canvasTex(64, 256, (x, w, h) => {
    const g = x.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, 'rgba(255,255,255,0)');
    g.addColorStop(0.7, 'rgba(255,255,255,.55)');
    g.addColorStop(1, 'rgba(255,255,255,1)');
    x.fillStyle = g;
    x.fillRect(0, 0, w, h);
  });
  const beamM = new THREE.MeshBasicMaterial({map: beamTex, color: '#FFE6A8', transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide});
  for (const z of [-0.72, 0.72]) {
    const cone = new THREE.Mesh(new THREE.ConeGeometry(1.0, 3.6, 32, 1, true), beamM);
    cone.rotation.z = Math.PI / 2; // apex → -x (at the lamp), base ahead
    cone.position.set(2.75 + 1.8, 0.72, z);
    cone.rotation.x = 0;
    van.add(cone);
  }
  const hlGlow = [-0.72, 0.72].map((z) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({map: glow, color: '#FFF0C8', transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false}));
    s.position.set(2.85, 0.78, z);
    s.scale.setScalar(0.9);
    van.add(s);
    return s;
  });
  const roadPool = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 2.2), new THREE.MeshBasicMaterial({map: glow, color: '#FFDFA0', transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false}));
  roadPool.rotation.x = -Math.PI / 2;
  scene.add(roadPool);
  const tail = new THREE.PointLight('#FF5E00', 0, 3, 1.6);
  scene.add(tail);

  const boxes = [0, 1, 2].map(() => {
    const b = makeBox();
    scene.add(b);
    return b;
  });

  const text = createText({
    label: 'YÜK.AZ · 7/24',
    heads: [
      ['Köç vaxtı', '?', 'Səhər, axşam, ya gecə yarısı.', TL.hook, TL.headA - 0.35],
      ['Gündüz', '.', 'Paketləyir, yükləyirik.', TL.headA, TL.hero - 0.35],
      ['Gecə', '?', 'Yenə yoldayıq.', TL.hero, TL.headC - 0.35],
      ['7/24', '.', 'İstənilən gün və saatda.', TL.headC, TL.zoom],
    ],
    steps: [TL.headA, TL.hero, TL.headC],
    labelOut: TL.zoom,
    end: {iris: TL.iris, lockup: TL.lockup, words: [['Gecə də,', TL.l1], ['gündüz də', TL.l2], ['7/24.', TL.l3]], slogan: TL.slogan, pill: TL.pill, cta: TL.cta, footer: TL.footer},
    cover: {lines: ['Gecə də', 'Gündüz də']},
    isCover: COVER,
    dark: COVER,
  });
  // headline colour follows the sky
  const inkEls = [...document.querySelectorAll('.yk-ov .yk-h')];
  const subEls = [...document.querySelectorAll('.yk-ov .yk-s')];
  const lblB = document.querySelector('.yk-ov .yk-lbl b');
  const lblI = document.querySelector('.yk-ov .yk-lbl i');
  const rgba = (n, a0, a1) => {
    const c = Math.round(lerp(26, 255, n));
    return `rgba(${c},${Math.round(lerp(25, 255, n))},${Math.round(lerp(24, 255, n))},${lerp(a0, a1, n)})`;
  };

  // ---- state ----
  const night = (t) => prog(t, TL.hero, TL.hero + 0.45, ease.o) * (1 - prog(t, TL.dawn, TL.dawn + 0.9, ease.io));
  const vanX = (t) => lerp(VX0, VX1, prog(t, TL.drive, TL.vanStop, ease.io));
  const boxAt = (t, i) => {
    const t0 = TL.hops[i], t1 = t0 + TL.hopDur;
    const u0 = TL.unhops[i], u1 = u0 + TL.hopDur;
    const doorOld = new THREE.Vector3(OLD.door, G + 0.3, 0.35);
    const inOld = new THREE.Vector3(VX0 + REAR + 0.45, G + 0.95, ROADZ);
    const outNew = new THREE.Vector3(VX1 + REAR + 0.45, G + 0.95, ROADZ);
    const doorNew = new THREE.Vector3(NEW.door, G + 0.3, 0.35);
    let a, b, k, s = 1, vis = true, spin = 0;
    if (t < u0 - 0.1) {
      a = doorOld;
      b = inOld;
      k = prog(t, t0, t1, ease.io);
      s = prog(t, t0 - 0.25, t0, ease.o) * (1 - 0.35 * prog(t, t1 - 0.12, t1));
      vis = t > t0 - 0.25 && t < t1;
      spin = k * Math.PI * (i % 2 ? -1 : 1);
    } else {
      a = outNew;
      b = doorNew;
      k = prog(t, u0, u1, ease.io);
      s = prog(t, u0 - 0.1, u0 + 0.05, ease.o) * (1 - prog(t, u1 - 0.12, u1 + 0.05));
      vis = t > u0 - 0.1 && t < u1 + 0.05;
      spin = k * Math.PI * (i % 2 ? 1 : -1);
    }
    const p = a.clone().lerp(b, k);
    p.y += Math.sin(k * Math.PI) * 1.5;
    return {p, s, vis, spin};
  };

  // ---- camera ----
  const KEYS = [
    [0, [1.4, 12.5, 27.5, -0.9, 3.6, -0.4]],
    [TL.drive, [1.2, 12.2, 26.5, -0.7, 3.6, -0.4]],
    [TL.hero + 0.2, [5.0, 12.8, 29.5, 2.8, 3.9, -0.6]],
    [TL.vanStop + 0.4, [8.3, 12.2, 27.6, 5.6, 3.6, -0.4]],
    [TL.zoom, [8.6, 12.3, 27.0, 5.75, 3.65, -0.4]],
  ];
  const END = [SW.x + 0.01, SW.y + 0.02, SW.z + 1.45, SW.x, SW.y, SW.z];
  const camAt = (t) => {
    if (t <= TL.zoom) return [...keyed(KEYS, t, ease.io)];
    const from = KEYS[KEYS.length - 1][1];
    const kz = prog(t, TL.zoom, TL.iris - 0.05, ease.io);
    const kp = prog(t, TL.zoom, TL.iris - 0.05, (x) => x * x);
    return from.map((v, j) => lerp(v, END[j], j === 2 ? kp : kz));
  };
  const COVER_CAM = [5.6, 12.2, 33.0, 3.7, 5.75, -0.6];
  const COVER_T = 9.9;

  const cDay = new THREE.Color('#FFF4E8'), cMoon = new THREE.Color('#9FB4FF');
  const hSky0 = new THREE.Color('#FFFFFF'), hSky1 = new THREE.Color('#5F77C2');
  const hGr0 = new THREE.Color('#E3D3C0'), hGr1 = new THREE.Color('#222842');
  const tmp = new THREE.Color();

  return {
    render(t) {
      const tc = COVER ? COVER_T : t;
      const N = night(tc);
      const c = COVER ? COVER_CAM : camAt(t);
      const drift = COVER || t > TL.zoom ? 0 : Math.sin(t * 0.45) * 0.2;
      // tiny jolt when the switch snaps
      const jolt = COVER ? 0 : Math.exp(-Math.max(0, t - TL.hero) * 9) * (t > TL.hero ? Math.sin((t - TL.hero) * 50) : 0) * 0.05;
      look(c[0] + drift, c[1] + jolt, c[2], c[3], c[4] + jolt, c[5]);
      sun.position.set(lerp(c[3] + 8, c[3] - 7, N), lerp(16, 13, N), 10);
      sun.target.position.set(c[3], 0, 0);

      // sky + light
      scene.background = tmp.copy(DAY).lerp(NIGHT, N).clone();
      sun.intensity = lerp(1.85, 0.6, N);
      sun.color.copy(cDay).lerp(cMoon, N);
      hemi.intensity = lerp(0.72, 0.42, N);
      hemi.color.copy(hSky0).lerp(hSky1, N);
      hemi.groundColor.copy(hGr0).lerp(hGr1, N);
      rim.intensity = lerp(0.35, 0.6, N);
      rim.color.set(N > 0.5 ? '#7F9CFF' : '#FFD9C2');
      scene.environmentIntensity = lerp(0.42, 0.16, N);
      shadowFloor.material.opacity = lerp(0.5, 0.35, N);

      // switch rocker
      const flipN = tc < TL.dawn ? spring(tc, TL.hero - 0.06, 26, 0.38) : 1 - spring(tc, TL.dawn - 0.06, 26, 0.38);
      pivot.rotation.x = lerp(0.16, -0.16, flipN);

      // sun & moon
      const sk = 1 - N;
      sunG.position.set(CEL.x, lerp(CEL.up, CEL.down, N), CEL.z);
      sunG.scale.setScalar(Math.max(0.001, sk) * 1.4);
      sunG.visible = sk > 0.01;
      const mk = COVER ? 1 : spring(tc, TL.hero + 0.1, 8, 0.6) * (1 - prog(tc, TL.dawn, TL.dawn + 0.8, ease.io));
      moonG.position.set(COVER ? pxX(930) * 44 / SD : CEL.x, COVER ? pxY(960) * 44 / SD : lerp(CEL.down, CEL.up, clamp01(mk)), CEL.z);
      moonG.scale.setScalar(Math.max(0.001, Math.min(1.1, mk)) * 1.4);
      moonG.visible = mk > 0.01;
      moonDisk.rotation.y = 0.3;
      const starK = prog(tc, TL.hero + 0.15, TL.hero + 0.9, ease.o) * (1 - prog(tc, TL.dawn, TL.dawn + 0.6));
      stars.material.opacity = 0.9 * starK;
      stars.visible = starK > 0.01;
      stars.position.y = COVER ? pxY(1300) - pxY(960) : 0;
      bigStars.forEach((s, i) => {
        const on = prog(tc, TL.hero + 0.2 + i * 0.12, TL.hero + 0.5 + i * 0.12, ease.o) * (1 - prog(tc, TL.dawn, TL.dawn + 0.6));
        s.material.opacity = on * (0.75 + 0.25 * Math.sin(tc * 3 + s.userData.ph));
        s.scale.setScalar(0.9 + 0.4 * on);
        s.visible = on > 0.01 && !(COVER && s.position.y > pxY(880));
      });

      // street lamps pop on one by one
      lamps.forEach((l, i) => {
        const t0 = TL.lamps[Math.min(i, 2)] + (i === 3 ? 0.2 : 0);
        const on = (COVER ? 1 : clamp01(spring(tc, t0, 30, 0.5))) * (1 - prog(tc, TL.dawn + 0.1, TL.dawn + 0.6));
        const flick = tc > t0 && tc < t0 + 0.12 ? 0.5 : 1;
        l.userData.bulbM.emissiveIntensity = 2.4 * on * flick;
        l.userData.halo.material.opacity = 0.75 * on * flick;
        l.userData.light.intensity = 7 * on;
        l.userData.pool.material.opacity = 0.42 * on;
      });

      // windows: old house stays dark (it's empty now), new one lights up when the boxes are in
      oldH.userData.winM.emissiveIntensity = 0;
      const lit = COVER ? 1 : spring(tc, TL.lit, 22, 0.5);
      newH.userData.winM.emissiveIntensity = 1.6 * clamp01(lit) * N;
      newH.userData.winM.color.set(N * lit > 0.3 ? '#FFD39A' : '#3A4C66');

      // van
      const vx = vanX(tc);
      van.position.set(vx, G, ROADZ);
      van.userData.wheels.forEach((w) => (w.rotation.z = -vx / (0.42 * VS)));
      const moving = tc > TL.drive && tc < TL.vanStop;
      van.userData.body.position.y = moving ? Math.sin(tc * 31) * 0.014 : 0;
      const brakeK = tc > TL.vanStop - 0.15 ? (1 - spring(tc, TL.vanStop - 0.15, 14, 0.35)) : 0;
      const startK = tc > TL.drive ? (1 - spring(tc, TL.drive, 12, 0.4)) : 0;
      van.userData.body.rotation.z = -brakeK * 0.025 + startK * 0.02;
      const open = prog(tc, 0.3, 0.7, ease.io) * (1 - prog(tc, TL.close, TL.close + 0.3, (x) => x * x)) +
        prog(tc, TL.doors, TL.doors + 0.4, ease.io);
      doors.forEach(({hinge, s}) => (hinge.rotation.y = s * clamp01(open) * 1.9));
      const hl = N * (tc > TL.drive - 0.3 ? 1 : 0.0);
      const hlOn = COVER ? 1 : clamp01(hl);
      beamM.opacity = 0.2 * hlOn;
      hlGlow.forEach((s) => (s.material.opacity = 0.9 * hlOn));
      roadPool.position.set(vx + 2.2 * VS + 2.0, G + 0.05, ROADZ);
      roadPool.material.opacity = 0.5 * hlOn;
      tail.position.set(vx + REAR - 0.1, G + 0.7, ROADZ);
      tail.intensity = 2.5 * N;

      // boxes
      boxes.forEach((b, i) => {
        const s = boxAt(tc, i);
        b.visible = !COVER && s.vis && s.s > 0.01;
        b.position.copy(s.p);
        b.scale.setScalar(Math.max(0.001, s.s));
        b.rotation.set(0, s.spin * 0.5, s.spin * 0.25);
      });

      // headline colour
      const n2 = COVER ? 1 : N;
      inkEls.forEach((e) => (e.style.color = rgba(n2, 1, 1)));
      subEls.forEach((e) => (e.style.color = rgba(n2, 0.62, 0.82)));
      lblB.style.color = rgba(n2, 0.62, 0.7);
      lblI.style.color = rgba(n2, 0.4, 0.55);

      if (text.needs3d(t)) st.render();
      text.render(t);
      return {};
    },
    resize() {
      st.resize();
    },
  };
});
