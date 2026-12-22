import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {runSim} from '../kit/runtime.js';
import {createStage} from '../kit/stage3d.js';
import {clamp01, easeInOutCubic, easeOutCubic, keyed, lerp} from '../kit/util.js';

/** 0..1 progress of t between t0 and t1, clamped, then eased (the kit's prog doesn't clamp). */
const prog = (t, t0, t1, e = easeInOutCubic) => e(clamp01((t - t0) / (t1 - t0)));
import TL from './timeline.json';

// Yük.az · "Kəs. Daşı. Yapışdır." — moving explained as Ctrl+X / Ctrl+V.
// A miniature room on a warm studio floor; Ctrl+X lifts its furniture into a
// Yük.az van, the van drives to the new room, Ctrl+V sets everything down,
// then the camera dives into the orange V key and the CTA opens on orange.
// Layout 1080×1920 CSS px. Text stays in the Instagram safe zone:
// x 90–930, y 260–1480 (see src/yukaz/brand.ts SAFE).

const DEFAULTS = {
  duration: TL.duration,
  fps: 60,
  theme: 'light',
  hud: {enabled: false, title: 'Yük.az', subtitle: ''},
  director: {enabled: false},
  watermark: '',
};

const COL = {
  bg: '#FFFFFF',
  floor: '#F1EBE3',
  ink: '#1A1918',
  orange: '#FF4C00',
  orange3d: '#FF5E00',
  grey: '#55524E',
  greyLo: '#45423F',
  wallA: '#EAE3DA',
  floorA: '#D7BF9F',
  wallB: '#F8DFCF',
  floorB: '#E4CBAA',
  kraft: '#C89A68',
  kraftLo: '#B08250',
  leaf: '#2F6A55',
  cream: '#F6F2EC',
};
const SAFE = {left: 90, right: 930};
const PHONE = '050 209 62 99';
const ROOM_B_X = 15;
const VAN_Z = 4.6;

const ease = {o: easeOutCubic, io: easeInOutCubic};

/** Damped spring 0→1 (pure in t). */
const spring = (t, t0, w = 16, z = 0.42) => {
  const x = t - t0;
  if (x <= 0) return 0;
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * x) * (Math.cos(wd * x) + ((z * w) / wd) * Math.sin(wd * x));
};

const mat = (color, o = {}) =>
  new THREE.MeshPhysicalMaterial({color, roughness: o.r ?? 0.6, metalness: o.m ?? 0, clearcoat: o.cc ?? 0, clearcoatRoughness: 0.3, sheen: o.sheen ?? 0, sheenColor: new THREE.Color('#ffffff'), envMapIntensity: o.env ?? 0.7, ...(o.extra || {})});

const rbox = (w, h, d, r, m) => {
  const mesh = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 4, r), m);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
};
const cyl = (rt, rb, h, m, seg = 40, open = false) => {
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg, 1, open), m);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
};

const canvasTex = (w, h, draw) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  draw(c.getContext('2d'), w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
};

// ---------- furniture ----------
const makeSofa = () => {
  const g = new THREE.Group();
  const fabric = mat(COL.grey, {r: 0.92, sheen: 0.6});
  const fabricLo = mat(COL.greyLo, {r: 0.95, sheen: 0.5});
  const seat = rbox(2.3, 0.42, 0.95, 0.12, fabricLo);
  seat.position.set(0, 0.36, 0.05);
  const back = rbox(2.3, 0.8, 0.3, 0.13, fabric);
  back.position.set(0, 0.7, -0.36);
  const armL = rbox(0.3, 0.62, 1.0, 0.13, fabric);
  armL.position.set(-1.12, 0.42, 0.02);
  const armR = armL.clone();
  armR.position.x = 1.12;
  const c1 = rbox(0.62, 0.5, 0.17, 0.08, mat(COL.orange3d, {r: 0.85, sheen: 0.5}));
  c1.position.set(-0.5, 0.78, -0.12);
  c1.rotation.set(-0.25, 0, -0.12);
  const c2 = rbox(0.58, 0.46, 0.17, 0.08, mat(COL.cream, {r: 0.85, sheen: 0.5}));
  c2.position.set(0.45, 0.76, -0.12);
  c2.rotation.set(-0.25, 0, 0.1);
  const legM = mat(COL.ink, {r: 0.4});
  for (const [x, z] of [[-1.15, 0.4], [1.15, 0.4], [-1.15, -0.4], [1.15, -0.4]]) {
    const l = cyl(0.04, 0.03, 0.16, legM, 12);
    l.position.set(x, 0.08, z);
    g.add(l);
  }
  g.add(seat, back, armL, armR, c1, c2);
  return g;
};

const makeLamp = () => {
  const g = new THREE.Group();
  const ink = mat(COL.ink, {r: 0.35, m: 0.3});
  const base = cyl(0.26, 0.28, 0.05, ink);
  base.position.y = 0.025;
  const pole = cyl(0.025, 0.025, 1.8, ink, 12);
  pole.position.y = 0.92;
  const shadeM = mat(COL.orange3d, {r: 0.7, extra: {side: THREE.DoubleSide, emissive: new THREE.Color('#ff7a2a'), emissiveIntensity: 0}});
  const shade = cyl(0.2, 0.42, 0.48, shadeM, 48, true);
  shade.position.y = 1.95;
  const bulb = new THREE.PointLight('#ffb070', 0, 6, 1.6);
  bulb.position.y = 1.82;
  g.add(base, pole, shade, bulb);
  g.userData = {shadeM, bulb};
  return g;
};

const makePlant = () => {
  const g = new THREE.Group();
  const pot = cyl(0.3, 0.23, 0.55, mat(COL.ink, {r: 0.5}));
  pot.position.y = 0.275;
  const band = cyl(0.302, 0.29, 0.1, mat(COL.orange3d, {r: 0.6}));
  band.position.y = 0.45;
  const leafM = mat(COL.leaf, {r: 0.55, sheen: 0.3});
  const leafGeo = new THREE.SphereGeometry(0.22, 18, 12);
  const L = [[0, 1.15, 0, 0, 1.6], [-0.22, 0.95, 0.05, 0.5, 1.3], [0.24, 0.98, -0.05, -0.5, 1.35], [0.05, 0.85, 0.22, 0.2, 1.1], [-0.08, 0.88, -0.22, -0.2, 1.15], [0.3, 0.75, 0.12, -0.9, 1.0], [-0.3, 0.72, -0.1, 0.9, 1.0]];
  for (const [x, y, z, rz, s] of L) {
    const m = new THREE.Mesh(leafGeo, leafM);
    m.scale.set(0.45, s, 0.18);
    m.position.set(x, y, z);
    m.rotation.set(0, Math.atan2(x, z || 0.01), rz);
    m.castShadow = true;
    g.add(m);
  }
  g.add(pot, band);
  return g;
};

const makeBoxes = () => {
  const g = new THREE.Group();
  const kraft = mat(COL.kraft, {r: 0.85});
  const tape = mat('#E6D2B6', {r: 0.35, cc: 0.4});
  const b1 = rbox(0.95, 0.72, 0.75, 0.04, kraft);
  b1.position.y = 0.36;
  const t1 = rbox(0.2, 0.012, 0.77, 0.004, tape);
  t1.position.y = 0.725;
  const b2 = rbox(0.72, 0.56, 0.6, 0.04, kraft);
  b2.position.set(0.05, 0.72 + 0.28, 0.02);
  b2.rotation.y = 0.28;
  const t2 = rbox(0.16, 0.012, 0.62, 0.004, tape);
  t2.position.set(0.05, 1.285, 0.02);
  t2.rotation.y = 0.28;
  g.add(b1, t1, b2, t2);
  return g;
};

const makeFrame = () => {
  const g = new THREE.Group();
  const frame = rbox(1.05, 0.8, 0.06, 0.02, mat(COL.ink, {r: 0.4}));
  const art = new THREE.Mesh(
    new THREE.PlaneGeometry(0.92, 0.67),
    new THREE.MeshStandardMaterial({
      roughness: 0.8,
      map: canvasTex(460, 335, (x, w, h) => {
        x.fillStyle = COL.cream;
        x.fillRect(0, 0, w, h);
        x.fillStyle = COL.orange;
        x.beginPath();
        x.arc(w * 0.64, h * 0.4, h * 0.17, 0, Math.PI * 2);
        x.fill();
        x.fillStyle = '#5A5651';
        x.beginPath();
        x.moveTo(0, h);
        x.lineTo(w * 0.32, h * 0.48);
        x.lineTo(w * 0.55, h * 0.78);
        x.lineTo(w * 0.72, h * 0.6);
        x.lineTo(w, h);
        x.fill();
      }),
    }),
  );
  art.position.z = 0.032;
  g.add(frame, art);
  return g;
};

// ---------- rooms ----------
const makeRoom = (wall, floor, win) => {
  const g = new THREE.Group();
  const slab = rbox(5.2, 0.4, 5.2, 0.12, mat(floor, {r: 0.55, cc: 0.25}));
  slab.position.y = 0.2;
  const wm = mat(wall, {r: 0.9});
  const back = rbox(5.2, 2.75, 0.25, 0.06, wm);
  back.position.set(0, 1.775, -2.475);
  const left = rbox(0.25, 2.75, 5.2, 0.06, wm);
  left.position.set(-2.475, 1.775, 0);
  const base = rbox(4.9, 0.12, 0.05, 0.02, mat('#FFFFFF', {r: 0.5}));
  base.position.set(0.15, 0.46, -2.33);
  g.add(slab, back, left, base);
  if (win) {
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.5), new THREE.MeshStandardMaterial({color: '#DCEBF1', emissive: '#F4FAFF', emissiveIntensity: 0.55, roughness: 0.1}));
    glass.position.set(1.15, 2.05, -2.34);
    const fm = mat('#FFFFFF', {r: 0.4});
    for (const [w, h, x, y] of [[1.45, 0.08, 1.15, 2.8], [1.45, 0.08, 1.15, 1.3], [0.08, 1.58, 0.45, 2.05], [0.08, 1.58, 1.85, 2.05], [0.05, 1.5, 1.15, 2.05], [1.3, 0.05, 1.15, 2.05]]) {
      const b = rbox(w, h, 0.08, 0.02, fm);
      b.position.set(x, y, -2.31);
      g.add(b);
    }
    g.add(glass);
  }
  return g;
};

const makeRug = (color, r) => {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.02, 64), mat(color, {r: 0.95, sheen: 0.4}));
  m.receiveShadow = true;
  return m;
};

// ---------- van ----------
const makeVan = () => {
  const g = new THREE.Group();
  const body = new THREE.Group();
  const dark = mat(COL.ink, {r: 0.32, cc: 1, env: 0.9});
  const orange = mat(COL.orange3d, {r: 0.3, cc: 1, env: 0.9});
  const cargo = rbox(3.3, 2.0, 2.0, 0.16, dark);
  cargo.position.set(-0.55, 1.35, 0);
  const cab = rbox(1.35, 1.45, 1.95, 0.22, orange);
  cab.position.set(1.75, 1.07, 0);
  const hood = rbox(0.55, 0.75, 1.9, 0.18, orange);
  hood.position.set(2.45, 0.72, 0);
  const glassM = mat('#1F2A30', {r: 0.08, cc: 1, env: 1.2});
  const ws = rbox(0.06, 0.5, 1.6, 0.03, glassM);
  ws.position.set(2.42, 1.4, 0);
  const side = rbox(0.75, 0.55, 2.0, 0.05, glassM);
  side.position.set(1.65, 1.42, 0);
  const bumper = rbox(0.18, 0.28, 2.0, 0.06, mat('#2A2928', {r: 0.6}));
  bumper.position.set(2.72, 0.45, 0);
  const chassis = rbox(4.9, 0.25, 1.8, 0.06, mat('#222120', {r: 0.7}));
  chassis.position.set(0.25, 0.42, 0);
  const lightM = new THREE.MeshStandardMaterial({color: '#FFF6E8', emissive: '#FFF1D6', emissiveIntensity: 0.9});
  for (const z of [-0.72, 0.72]) {
    const hl = rbox(0.05, 0.16, 0.32, 0.03, lightM);
    hl.position.set(2.73, 0.78, z);
    body.add(hl);
  }
  const logo = canvasTex(1024, 360, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    const s = 96, cx = 150, cy = h / 2;
    const a = s * 0.866;
    const face = (pts, c) => {
      x.fillStyle = c;
      x.beginPath();
      pts.forEach(([px, py], i) => (i ? x.lineTo(cx + px, cy + py) : x.moveTo(cx + px, cy + py)));
      x.closePath();
      x.fill();
    };
    face([[0, -s], [a, -s / 2], [0, 0], [-a, -s / 2]], COL.orange);
    face([[-a, -s / 2 + 8], [-6, 8], [-6, s], [-a, s / 2]], '#8A8785');
    face([[a, -s / 2 + 8], [6, 8], [6, s], [a, s / 2]], COL.orange);
    x.font = '600 150px Unbounded';
    x.textBaseline = 'middle';
    x.fillStyle = '#FFFFFF';
    x.fillText('yük', 290, cy + 6);
    const wy = x.measureText('yük').width;
    x.fillStyle = COL.orange;
    x.beginPath();
    x.arc(290 + wy + 34, cy + 6, 18, 0, Math.PI * 2);
    x.fill();
    x.fillStyle = '#FFFFFF';
    x.fillText('az', 290 + wy + 70, cy + 6);
  });
  const decalM = new THREE.MeshStandardMaterial({map: logo, transparent: true, roughness: 0.5});
  for (const z of [1.005, -1.005]) {
    const d = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 0.98), decalM);
    d.position.set(-0.55, 1.4, z);
    if (z < 0) d.rotation.y = Math.PI;
    body.add(d);
  }
  body.add(cargo, cab, hood, ws, side, bumper, chassis);
  g.add(body);
  const wheels = [];
  const tire = mat('#1C1B1A', {r: 0.85});
  const rim = mat('#B9B4AD', {r: 0.3, m: 0.8});
  for (const [x, z] of [[-1.35, 0.95], [-1.35, -0.95], [1.75, 0.95], [1.75, -0.95]]) {
    const w = new THREE.Group();
    const t = cyl(0.42, 0.42, 0.32, tire, 36);
    t.rotation.x = Math.PI / 2;
    const r = cyl(0.22, 0.22, 0.34, rim, 24);
    r.rotation.x = Math.PI / 2;
    const spokeM = mat('#8D8881', {r: 0.4, m: 0.6});
    for (let k = 0; k < 5; k++) {
      const bolt = cyl(0.03, 0.03, 0.37, spokeM, 10);
      bolt.rotation.x = Math.PI / 2;
      bolt.position.set(Math.sin((k / 5) * Math.PI * 2) * 0.13, Math.cos((k / 5) * Math.PI * 2) * 0.13, 0);
      w.add(bolt);
    }
    w.add(t, r);
    w.position.set(x, 0.42, z);
    g.add(w);
    wheels.push(w);
  }
  g.userData = {body, wheels};
  return g;
};

// ---------- keycaps (screen-fixed, children of the camera) ----------
const makeKey = (label, w, accent) => {
  const g = new THREE.Group();
  const cap = rbox(w, 0.26, 0.5, 0.07, mat(accent ? COL.orange3d : '#FAF8F5', {r: 0.42, cc: 0.6, env: 0.9}));
  cap.castShadow = false;
  const labelTex = canvasTex(Math.round(512 * (w / 0.5)), 512, (x, cw, ch) => {
    x.clearRect(0, 0, cw, ch);
    x.fillStyle = accent ? '#FFFFFF' : COL.ink;
    x.textAlign = 'center';
    x.textBaseline = 'middle';
    x.font = label.length > 1 ? '600 170px InterAZ' : '700 260px Unbounded';
    x.fillText(label, cw / 2, ch / 2 + 10);
  });
  const lm = new THREE.MeshStandardMaterial({map: labelTex, transparent: true, roughness: 0.5, emissive: new THREE.Color(COL.orange), emissiveIntensity: 0, emissiveMap: labelTex});
  const top = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.86, 0.43), lm);
  top.rotation.x = -Math.PI / 2;
  top.position.y = 0.132;
  g.add(cap, top);
  g.userData = {lm};
  return g;
};

// ---------- DOM overlay ----------
const css = `
.yk-ov{position:absolute;inset:0;pointer-events:none;font-family:'InterAZ',sans-serif;color:${COL.ink};}
.yk-ov .yk-lbl{position:absolute;left:${SAFE.left}px;right:${1080 - SAFE.right}px;top:276px;display:flex;justify-content:space-between;align-items:center;}
.yk-ov .yk-lbl b{font-family:'Unbounded';font-weight:500;font-size:22px;letter-spacing:.24em;color:rgba(26,25,24,.62)}
.yk-ov .yk-lbl i{font-style:normal;font-family:'JetBrains Mono';font-weight:600;font-size:24px;color:rgba(26,25,24,.4)}
.yk-ov .yk-lbl i span{color:${COL.orange}}
.yk-ov .yk-h{position:absolute;left:${SAFE.left}px;top:332px;font-family:'Unbounded';font-weight:700;font-size:108px;line-height:1.25;letter-spacing:-.035em;white-space:nowrap;overflow:hidden;padding:0 10px;margin-left:-10px}
.yk-ov .yk-h span{display:inline-block}
.yk-ov .yk-h em{font-style:normal;color:${COL.orange}}
.yk-ov .yk-s{position:absolute;left:${SAFE.left + 4}px;top:478px;font-weight:500;font-size:38px;color:rgba(26,25,24,.62)}
.yk-cov{position:absolute;inset:0;pointer-events:none;color:${COL.ink}}
.yk-cov .lock{position:absolute;left:${SAFE.left}px;top:440px;display:flex;align-items:center;gap:16px;font-family:'Unbounded';font-weight:600;font-size:46px;letter-spacing:-.02em}
.yk-cov .cw{position:absolute;left:${SAFE.left}px;font-family:'Unbounded';font-weight:700;font-size:118px;line-height:1.1;letter-spacing:-.035em;white-space:nowrap}
.yk-cov .cw em{font-style:normal;color:${COL.orange}}
.yk-fin{position:absolute;inset:0;background:${COL.orange};opacity:0;color:#fff;font-family:'InterAZ',sans-serif}
.yk-fin .glow{position:absolute;inset:0;background:radial-gradient(ellipse 70% 45% at 30% 30%,rgba(255,255,255,.18),rgba(255,255,255,0) 70%)}
.yk-fin .lock{position:absolute;left:${SAFE.left}px;top:312px;display:flex;align-items:center;gap:20px;font-family:'Unbounded';font-weight:600;font-size:56px;letter-spacing:-.02em}
.yk-fin .w{position:absolute;left:${SAFE.left}px;font-family:'Unbounded';font-weight:700;font-size:112px;line-height:1.25;letter-spacing:-.035em;overflow:hidden;padding:0 10px;margin-left:-10px;white-space:nowrap}
.yk-fin .w span{display:inline-block}
.yk-fin .slogan{position:absolute;left:${SAFE.left + 4}px;top:930px;font-weight:600;font-size:46px}
.yk-fin .pill{position:absolute;left:${SAFE.left}px;top:1030px;display:flex;align-items:center;gap:24px;height:120px;padding:0 46px 0 14px;border-radius:60px;background:${COL.ink};box-shadow:0 24px 60px rgba(26,25,24,.3)}
.yk-fin .pill .ic{width:92px;height:92px;border-radius:46px;background:${COL.orange};display:flex;align-items:center;justify-content:center}
.yk-fin .pill b{font-family:'JetBrains Mono';font-weight:600;font-size:56px}
.yk-fin .cta{position:absolute;left:${SAFE.left + 6}px;top:1186px;font-weight:500;font-size:36px;color:rgba(255,255,255,.9)}
.yk-fin .foot{position:absolute;left:${SAFE.left}px;top:1320px;display:flex;align-items:center;gap:18px;font-weight:600;font-size:30px;color:rgba(26,25,24,.75)}
.yk-fin .foot i{display:block;width:56px;height:4px;border-radius:2px;background:${COL.ink}}
`;

const cubeSvg = (top, left, right, s = 70) =>
  `<svg width="${s}" height="${s * 1.14}" viewBox="-35 -40 70 80"><polygon points="0,-34 29,-17 0,0 -29,-17" fill="${top}"/><polygon points="-29,-14 -2,1 -2,34 -29,18" fill="${left}"/><polygon points="29,-14 2,1 2,34 29,18" fill="${right}"/></svg>`;

runSim(DEFAULTS, async ({cfg, canvas, capture}) => {
  const COVER = !!cfg.cover;
  await Promise.all([document.fonts.load('700 100px Unbounded'), document.fonts.load('600 100px InterAZ'), document.fonts.load('500 100px InterAZ')]).catch(() => {});

  const hud = {viewport: () => ({top: 0, bottom: 0})};
  const st = createStage(canvas, hud, {bg: COL.bg, fov: 30, bloom: {strength: 0.0, radius: 0.2, threshold: 1.0}, capture, exposure: 0.95});
  const {scene, camera, renderer} = st;
  // Neutral keeps brand colours true; ACES washes saturated orange out.
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.42;
  scene.background = new THREE.Color(2.0, 1.985, 1.95); // above 1 so it stays white after tone mapping
  scene.add(camera);

  // studio floor
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({color: '#5A3A22', opacity: 0.62}));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);

  const hemi = new THREE.HemisphereLight('#FFFFFF', '#E3D3C0', 0.7);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight('#FFF4E8', 1.75);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -15;
  sun.shadow.camera.right = 15;
  sun.shadow.camera.top = 15;
  sun.shadow.camera.bottom = -15;
  sun.shadow.camera.far = 60;
  sun.shadow.radius = 6;
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.02;
  scene.add(sun, sun.target);
  const rim = new THREE.DirectionalLight('#FFD9C2', 0.35);
  rim.position.set(-10, 8, -12);
  scene.add(rim);

  // rooms
  const roomA = makeRoom(COL.wallA, COL.floorA, false);
  const roomB = makeRoom(COL.wallB, COL.floorB, true);
  roomB.position.x = ROOM_B_X;
  const rugA = makeRug('#CFC6BB', 1.5);
  rugA.position.set(-0.2, 0.41, 0.0);
  const rugB = makeRug('#F3A57E', 1.55);
  rugB.position.set(ROOM_B_X + 0.1, 0.41, 0.05);
  scene.add(roomA, roomB, rugA, rugB);

  // items: [maker, room A pose, room B pose] — poses are [x, y, z, rotY] in world space
  const F0 = 0.4;
  const defs = [
    [makeFrame, [-0.1, 2.15, -2.33, 0], [ROOM_B_X - 1.0, 2.1, -2.33, 0]],
    [makeLamp, [-1.85, F0, -1.85, 0], [ROOM_B_X - 1.95, F0, -1.7, 0]],
    [makeSofa, [-0.35, F0, -1.45, 0], [ROOM_B_X - 0.35, F0, -1.4, 0]],
    [makePlant, [1.75, F0, -1.75, 0], [ROOM_B_X + 1.95, F0, -1.55, 0]],
    [makeBoxes, [1.45, F0, 0.95, -0.3], [ROOM_B_X - 1.55, F0, 1.2, 0.35]],
  ];
  const items = defs.map(([mk, a, b], i) => {
    const g = mk();
    // per-item emissive for the selection glow
    g.traverse((o) => {
      if (o.isMesh && o.material.isMeshPhysicalMaterial) {
        o.material = o.material.clone();
        o.material.emissive = new THREE.Color(COL.orange);
        o.material.emissiveIntensity = 0;
      }
    });
    scene.add(g);
    return {g, a, b, i};
  });

  const van = makeVan();
  scene.add(van);

  // keys
  const keys = new THREE.Group();
  const plate = rbox(1.62, 0.12, 0.78, 0.06, mat('#3A3937', {r: 0.35, m: 0.6, env: 0.9}));
  plate.castShadow = false;
  plate.position.y = -0.14;
  const kCtrl = makeKey('Ctrl', 0.78, false);
  kCtrl.position.x = -0.35;
  const kX = makeKey('X', 0.5, false);
  kX.position.x = 0.4;
  const kV = makeKey('V', 0.5, true);
  kV.position.x = 0.4;
  keys.add(plate, kCtrl, kX, kV);
  camera.add(keys);
  const keyLight = new THREE.DirectionalLight('#FFFFFF', 0.15);
  keyLight.position.set(1, 3, 2);
  keyLight.target = keys;
  camera.add(keyLight);

  // DOM overlay
  const style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);
  const app = document.getElementById('app');
  const ov = document.createElement('div');
  ov.className = 'yk-ov';
  ov.innerHTML = `<div class="yk-lbl"><b>YÜK.AZ · EV KÖÇÜ</b><i><span>01</span> / 03</i></div>` +
    [0, 1, 2, 3].map((i) => `<div class="yk-h" data-h="${i}"><span></span></div><div class="yk-s" data-s="${i}"></div>`).join('');
  const fin = document.createElement('div');
  fin.className = 'yk-fin';
  fin.innerHTML = `<div class="glow"></div><div class="lock">${cubeSvg('#FFFFFF', COL.ink, 'rgba(255,255,255,.82)')}<span>yük<span style="color:${COL.ink}">•</span>az</span></div>` +
    ['Kəs.', 'Daşı.', 'Yapışdır.'].map((w, i) => `<div class="w" data-w="${i}" style="top:${490 + i * 140}px;color:${i === 2 ? COL.ink : '#fff'}"><span>${w}</span></div>`).join('') +
    `<div class="slogan">Yükünüz bizə əmanət!</div><div class="pill"><div class="ic"><svg width="44" height="44" viewBox="0 0 24 24"><path fill="#fff" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg></div><b>${PHONE}</b></div>` +
    `<div class="cta">Zəng edin və ya WhatsApp-da yazın</div><div class="foot"><i></i>yuk.az · 7/24 · Bakı · Sumqayıt · Gəncə</div>`;
  app.append(ov, fin);
  const cov = document.createElement('div');
  cov.className = 'yk-cov';
  cov.innerHTML = `<div class="lock">${cubeSvg(COL.orange, '#8A8785', COL.orange, 60)}<span>yük<span style="color:${COL.orange}">•</span>az</span></div>` +
    ['Kəs', 'Daşı', 'Yapışdır'].map((w, i) => `<div class="cw" style="top:${560 + i * 132}px">${w}<em>.</em></div>`).join('');
  if (COVER) {
    app.append(cov);
    ov.style.display = 'none';
  }
  const HEADS = [
    ['Ev köçü', '?', 'Əslində çox sadədir.', TL.hook, TL.headA - 0.35],
    ['Kəs', '.', 'Hər əşya ehtiyatla paketlənir.', TL.headA, TL.headB - 0.35],
    ['Daşı', '.', 'Təlimli komanda, sığortalı yol.', TL.headB, TL.headC - 0.35],
    ['Yapışdır', '.', 'Yeni evdə, öz yerində.', TL.headC, TL.zoom],
  ];
  const hEls = HEADS.map((h, i) => {
    const el = ov.querySelector(`[data-h="${i}"] span`);
    el.innerHTML = `${h[0]}<em>${h[1]}</em>`;
    const s = ov.querySelector(`[data-s="${i}"]`);
    s.textContent = h[2];
    return {el, s, box: ov.querySelector(`[data-h="${i}"]`)};
  });
  const lbl = ov.querySelector('.yk-lbl');
  const counter = ov.querySelector('.yk-lbl i span');
  const counterBox = ov.querySelector('.yk-lbl i');
  const wEls = [0, 1, 2].map((i) => fin.querySelector(`[data-w="${i}"] span`));
  const q = (s) => fin.querySelector(s);
  const finEls = {lock: q('.lock'), slogan: q('.slogan'), pill: q('.pill'), cta: q('.cta'), foot: q('.foot')};
  const rise = (el, k, dy = 22) => {
    el.style.opacity = k;
    el.style.transform = `translateY(${(1 - k) * dy}px)`;
    el.style.filter = k < 1 ? `blur(${(1 - k) * 5}px)` : 'none';
  };
  const mask = (el, k, out = 0) => {
    el.style.transform = `translateY(${((1 - k) - out) * 115}%) rotate(${(1 - k) * 4}deg)`;
    el.style.opacity = 1 - out;
  };

  const vanX = (t) => {
    if (t < TL.vanStop) return lerp(-16, 0.2, ease.o(prog(t, TL.vanIn, TL.vanStop, (x) => x)));
    if (t < TL.drive) return 0.2;
    if (t < TL.driveEnd) return lerp(0.2, ROOM_B_X + 0.2, prog(t, TL.drive, TL.driveEnd, ease.io));
    return ROOM_B_X + 0.2;
  };
  const door = (t) => new THREE.Vector3(vanX(t) - 2.1, 1.4, VAN_Z);
  const pose = (p) => ({pos: new THREE.Vector3(p[0], p[1], p[2]), ry: p[3]});

  const camKeys = (t) => {
    // [pos, target] keyed over the shot; tracks the van during the drive
    const k = [
      [0, [18.4, 14.2, 29.2, 0.2, 1.0, 1.0]],
      [2.2, [19.6, 14.2, 31.2, 0.6, 0.6, 1.8]],
      [TL.drive, [19.6, 14.2, 31.2, 0.6, 0.6, 1.8]],
      [TL.driveEnd, [ROOM_B_X + 19.6, 14.2, 31.2, ROOM_B_X + 0.6, 0.6, 1.8]],
      [TL.zoom, [ROOM_B_X + 18.6, 13.6, 29.4, ROOM_B_X + 0.4, 0.8, 1.4]],
    ];
    const c = [...keyed(k, t, ease.io)];
    // while driving there are no keys on screen: let the scene dip so walls clear the subtitle
    c[4] += 1.5 * prog(t, TL.drive - 0.25, TL.drive + 0.35) * (1 - prog(t, TL.driveEnd - 0.45, TL.driveEnd + 0.15));
    return c;
  };

  return {
    render(t) {
      // camera (slow breathing drift on top of the keys)
      const c = COVER ? [ROOM_B_X + 17.5, 12.6, 27.5, ROOM_B_X - 0.6, 5.4, 1.6] : camKeys(t);
      camera.position.set(c[0] + Math.sin(t * 0.35) * 0.25, c[1], c[2]);
      camera.lookAt(c[3], c[4], c[5]);
      sun.position.set(c[3] + 9, 16, c[5] + 7);
      sun.target.position.set(c[3], 0, c[5]);

      // van
      const vx = vanX(t);
      van.position.set(vx, 0, VAN_Z);
      const moving = (t > TL.vanIn && t < TL.vanStop) || (t > TL.drive && t < TL.driveEnd);
      const dist = vx + 16;
      van.userData.wheels.forEach((w) => (w.rotation.z = -dist / 0.42));
      van.userData.body.position.y = moving ? Math.sin(t * 34) * 0.012 : Math.sin(t * 50) * 0.003;
      const brake = Math.max(spring(t, TL.vanStop, 12, 0.5) - 1, -1) * 0;
      van.userData.body.rotation.z = (t > TL.vanStop - 0.1 ? (1 - spring(t, TL.vanStop - 0.1, 14, 0.35)) * 0.025 : 0) + brake;

      // items
      for (const it of items) {
        const A = pose(it.a);
        const B = pose(it.b);
        const c0 = TL.cut + it.i * 0.15;
        const p0 = TL.paste + it.i * 0.15;
        const sel = prog(t, TL.lift, TL.lift + 0.25, ease.o) * (1 - prog(t, c0, c0 + 0.3, ease.o));
        let pos = A.pos.clone();
        let s = 1;
        let ry = A.ry;
        let visible = true;
        if (t < c0) {
          pos.y += 0.18 * sel + Math.sin(t * 6 + it.i) * 0.02 * sel;
        } else if (t < p0) {
          const k = prog(t, c0, c0 + 0.6, ease.io);
          const d = door(c0 + 0.6);
          pos = A.pos.clone().lerp(d, k);
          pos.y += Math.sin(k * Math.PI) * 1.3 + 0.18 * (1 - k);
          s = lerp(1, 0.15, k);
          ry = A.ry + k * 1.2;
          visible = k < 0.98;
        } else {
          const k = prog(t, p0, p0 + 0.55, ease.io);
          const d = door(p0);
          pos = d.clone().lerp(B.pos, k);
          pos.y += Math.sin(k * Math.PI) * 1.4;
          const land = k >= 1 ? 1 + (1 - spring(t, p0 + 0.55, 22, 0.32)) * -0.12 : 1;
          s = lerp(0.15, 1, easeOutCubic(k));
          it.g.scale.set(s, s * land, s);
          ry = lerp(A.ry - 1.2, B.ry, k);
        }
        it.g.position.copy(pos);
        it.g.rotation.y = ry;
        if (t < p0) it.g.scale.setScalar(s);
        it.g.visible = visible;
        it.g.traverse((o) => {
          if (o.isMesh && o.material.emissive && o.material.isMeshPhysicalMaterial) o.material.emissiveIntensity = 0.12 * sel;
        });
        if (it.g.userData.bulb) {
          const on = prog(t, TL.lamp, TL.lamp + 0.6, ease.o);
          it.g.userData.bulb.intensity = 3.5 * on;
          it.g.userData.shadeM.emissiveIntensity = 0.35 * on;
        }
      }

      // keys: screen-fixed group in front of the camera
      const inA = spring(t, TL.keysA, 15, 0.55) * (1 - prog(t, TL.keysAOut, TL.keysAOut + 0.3, ease.o));
      const inB = spring(t, TL.keysB, 15, 0.55);
      const isB = t >= TL.drive;
      const kin = isB ? inB : inA;
      const zoom = prog(t, TL.zoom, TL.iris + 0.25, (x) => x * x * x);
      const press = (d, u) => prog(t, d, d + 0.07, ease.o) * (1 - prog(t, u, u + 0.12, ease.o));
      const pc = isB ? press(TL.ctrlB, TL.releaseB + 0.05) : press(TL.ctrlA, TL.releaseA + 0.05);
      const pl = isB ? press(TL.vB, TL.releaseB) : press(TL.xA, TL.releaseA);
      keys.visible = kin > 0.001 && !COVER;
      keys.position.set(lerp(-0.02, -0.4, zoom), lerp(-0.68, -0.05, ease.io(zoom)) - (1 - kin) * 0.6, lerp(-6.6, -0.9, zoom));
      keys.rotation.set(lerp(0.78, 1.45, zoom), lerp(0, 0, zoom), 0);
      keys.scale.setScalar(Math.max(0.0001, kin) * lerp(0.66, 1, zoom));
      kCtrl.children[0].position.y = -pc * 0.09;
      kCtrl.children[1].position.y = 0.132 - pc * 0.09;
      const letter = isB ? kV : kX;
      kX.visible = !isB;
      kV.visible = isB;
      letter.children[0].position.y = -pl * 0.09;
      letter.children[1].position.y = 0.132 - pl * 0.09;
      kCtrl.userData.lm.emissiveIntensity = pc * 0.9;
      kX.userData.lm.emissiveIntensity = pl * 0.9;
      plate.visible = zoom < 0.5;
      kCtrl.visible = zoom < 0.6;

      if (COVER || t < TL.iris + 0.35) st.render();

      // overlay text
      const step = t < TL.headA ? 0 : t < TL.headB ? 1 : t < TL.headC ? 2 : 3;
      counter.textContent = '0' + Math.max(1, step);
      counterBox.style.opacity = prog(t, TL.headA, TL.headA + 0.5, ease.o);
      lbl.style.opacity = 1 - prog(t, TL.zoom, TL.zoom + 0.3, ease.o);
      HEADS.forEach((h, i) => {
        const k = prog(t, h[3], h[3] + 0.8, ease.o);
        const out = prog(t, h[4], h[4] + 0.35, (x) => x * x);
        mask(hEls[i].el, k, out);
        hEls[i].box.style.visibility = t > h[3] - 0.05 && t < h[4] + 0.5 ? 'visible' : 'hidden';
        rise(hEls[i].s, prog(t, h[3] + 0.35, h[3] + 1.0, ease.o) * (1 - prog(t, h[4] - 0.05, h[4] + 0.25, ease.o)));
      });

      // finale
      fin.style.opacity = COVER ? 0 : prog(t, TL.iris, TL.iris + 0.3, ease.o);
      const w = (st0) => prog(t, st0, st0 + 0.8, ease.o);
      [TL.l1, TL.l2, TL.l3].forEach((s0, i) => mask(wEls[i], w(s0)));
      rise(finEls.lock, w(TL.lockup));
      rise(finEls.slogan, w(TL.slogan));
      const pill = spring(t, TL.pill, 14, 0.5);
      finEls.pill.style.opacity = clamp01(pill * 1.3);
      finEls.pill.style.transform = `translateY(${(1 - pill) * 40}px)`;
      rise(finEls.cta, w(TL.cta));
      rise(finEls.foot, w(TL.footer));
      return {};
    },
    resize() {
      st.resize();
    },
  };
});
