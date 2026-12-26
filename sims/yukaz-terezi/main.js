import {runSim} from '../kit/runtime.js';
import {
  COL, THREE, canvasTex, clamp01, createStudio, createText, cyl, ease, keyed, lerp, makeVan, mat, prog, rbox, spring,
} from '../yukaz-kit/kit.js';
import TL from './timeline.json';

// Yük.az · "Ağır yük? Lələk kimi." — moving told as a balance scale.
// A cream-and-brass scale on a round plinth, deep teal set. A wardrobe lands on the left pan and
// slams it down. It is wrapped in a quilted blanket and strapped in orange (Paketlə). A single
// feather drifts down onto the right pan and the scale swings level: in trained hands the heaviest
// piece weighs as much as a feather (Yüngül). The bundle floats, feather-light, into a Yük.az van that
// backs up to the plinth (Daşı); the camera pushes into the orange "level" tick and the CTA opens.
// Safe zone x 90–930, y 260–1480. render(t) is pure.

const DEFAULTS = {
  duration: TL.duration,
  fps: 60,
  theme: 'light',
  hud: {enabled: false, title: 'Yük.az', subtitle: ''},
  director: {enabled: false},
  watermark: '',
};

const PT = 0.35; // plinth top
const BODY_TOP = 1.65;
const XP = 1.95; // pan offset
const PANY = 2.55; // pan centre height when level
const A_MAX = 0.4;
const VX = 7.2; // van parking x
const VZ = 0.2;

// beam angle (+ = left pan down)
const tilt = (t) => {
  if (t < TL.land) return 0;
  const down = A_MAX * spring(t, TL.land, 9, 0.32);
  if (t < TL.hero) return down;
  return down * (1 - spring(t, TL.hero, 7.5, 0.28));
};
const panL = (t) => PANY - XP * Math.sin(tilt(t));
const panR = (t) => PANY + XP * Math.sin(tilt(t));

// ---------- props ----------
const brass = () => mat('#C9973F', {r: 0.26, m: 1, env: 1.9, cc: 0.4});

const makeScale = () => {
  const g = new THREE.Group();
  const cream = mat('#F2EADF', {r: 0.42, cc: 0.6, env: 0.9});
  const body = rbox(5.4, BODY_TOP - PT, 1.5, 0.22, cream);
  body.position.y = (BODY_TOP + PT) / 2;
  const band = rbox(5.44, 0.12, 1.54, 0.05, mat(COL.orange3d, {r: 0.35, cc: 0.8}));
  band.position.y = PT + 0.22;
  const foot = rbox(5.7, 0.1, 1.75, 0.05, mat('#2A2726', {r: 0.5}));
  foot.position.y = PT + 0.05;
  g.add(body, band, foot);
  const dark = mat('#141312', {r: 0.6});
  for (const s of [-1, 1]) {
    const slot = cyl(0.2, 0.2, 0.02, dark, 32);
    slot.position.set(s * XP, BODY_TOP + 0.001, 0);
    g.add(slot);
  }
  // pointer arc
  const plateTex = canvasTex(1024, 512, (x, w, h) => {
    x.fillStyle = '#FBF7F1';
    x.fillRect(0, 0, w, h);
    const cx = w / 2, cy = h;
    for (let i = -9; i <= 9; i++) {
      const a = (i / 9) * (Math.PI * 0.42);
      const r0 = h * (i % 3 === 0 ? 0.7 : 0.78), r1 = h * 0.9;
      x.strokeStyle = i === 0 ? COL.orange : '#3A3633';
      x.lineWidth = i === 0 ? 0 : i % 3 === 0 ? 9 : 5;
      if (i === 0) continue;
      x.beginPath();
      x.moveTo(cx + Math.sin(a) * r0, cy - Math.cos(a) * r0);
      x.lineTo(cx + Math.sin(a) * r1, cy - Math.cos(a) * r1);
      x.stroke();
    }
    x.fillStyle = '#E9E0D4';
    x.beginPath();
    x.arc(cx, cy, h * 0.22, Math.PI, 0);
    x.fill();
  });
  const plate = new THREE.Mesh(new THREE.CircleGeometry(0.82, 64, 0, Math.PI), new THREE.MeshStandardMaterial({map: plateTex, roughness: 0.5, side: THREE.DoubleSide}));
  plate.position.set(0, BODY_TOP, 0.0);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.82, 0.04, 10, 64, Math.PI), brass());
  rim.position.copy(plate.position);
  rim.castShadow = true;
  const back = new THREE.Mesh(new THREE.CircleGeometry(0.82, 64, 0, Math.PI), cream);
  back.position.set(0, BODY_TOP, -0.03);
  back.rotation.y = Math.PI;
  const tickM = mat(COL.orange3d, {r: 0.4, extra: {emissive: new THREE.Color(COL.orange), emissiveIntensity: 0}});
  const tick = rbox(0.07, 0.2, 0.05, 0.02, tickM);
  tick.position.set(0, BODY_TOP + 0.68, 0.03);
  const needle = new THREE.Group();
  const nm = mat('#1A1918', {r: 0.3, m: 0.5});
  const shaft = rbox(0.035, 0.66, 0.02, 0.01, nm);
  shaft.position.y = 0.33;
  const hub = cyl(0.07, 0.07, 0.06, brass(), 24);
  hub.rotation.x = Math.PI / 2;
  needle.add(shaft, hub);
  needle.position.set(0, BODY_TOP + 0.04, 0.06);
  g.add(plate, rim, back, tick, needle);
  // pans on posts
  const pans = [-1, 1].map((s) => {
    const p = new THREE.Group();
    const bm = brass();
    const dish = cyl(1.0, 0.8, 0.1, bm, 64);
    const lip = new THREE.Mesh(new THREE.TorusGeometry(1.0, 0.035, 10, 64), bm);
    lip.rotation.x = Math.PI / 2;
    lip.position.y = 0.05;
    lip.castShadow = true;
    const post = cyl(0.085, 0.085, 1.6, bm, 20);
    post.position.y = -0.82;
    const collar = cyl(0.22, 0.16, 0.08, bm, 32);
    collar.position.y = -0.08;
    p.add(dish, lip, post, collar);
    g.add(p);
    return p;
  });
  g.userData = {pans, needle, tickM};
  return g;
};

const makeWardrobe = () => {
  const g = new THREE.Group();
  const wood = mat('#C9925E', {r: 0.5, cc: 0.35});
  const woodHi = mat('#D6A473', {r: 0.48, cc: 0.35});
  const body = rbox(1.3, 2.05, 0.72, 0.05, wood);
  body.position.y = 0.12 + 1.025;
  const crown = rbox(1.42, 0.09, 0.82, 0.03, woodHi);
  crown.position.y = 2.2;
  g.add(body, crown);
  for (const s of [-1, 1]) {
    const door = rbox(0.6, 1.88, 0.03, 0.02, woodHi);
    door.position.set(s * 0.315, 1.15, 0.37);
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.04, 16, 12), brass());
    knob.position.set(s * 0.07, 1.2, 0.41);
    g.add(door, knob);
  }
  const legM = mat('#2A2726', {r: 0.4});
  for (const [x, z] of [[-0.55, 0.28], [0.55, 0.28], [-0.55, -0.28], [0.55, -0.28]]) {
    const l = cyl(0.045, 0.035, 0.12, legM, 12);
    l.position.set(x, 0.06, z);
    g.add(l);
  }
  return g;
};

const quiltTex = () =>
  canvasTex(512, 512, (x, w, h) => {
    x.fillStyle = '#D3CCC2';
    x.fillRect(0, 0, w, h);
    // puffy diamonds: soft radial shading between stitches
    const n = 6;
    for (let i = -1; i <= n; i++)
      for (let j = -1; j <= n * 2; j++) {
        const cx = (i + (j % 2 ? 0.5 : 0)) * (w / n), cy = j * (h / (n * 2));
        const gr = x.createRadialGradient(cx, cy, 2, cx, cy, w / n / 1.6);
        gr.addColorStop(0, 'rgba(255,255,255,.35)');
        gr.addColorStop(1, 'rgba(90,80,70,.18)');
        x.fillStyle = gr;
        x.beginPath();
        x.moveTo(cx, cy - h / n / 2);
        x.lineTo(cx + w / n / 2, cy);
        x.lineTo(cx, cy + h / n / 2);
        x.lineTo(cx - w / n / 2, cy);
        x.fill();
      }
    x.strokeStyle = 'rgba(70,62,55,.55)';
    x.lineWidth = 3;
    x.setLineDash([10, 7]);
    for (let k = -n; k <= n * 2; k++) {
      x.beginPath();
      x.moveTo((k * w) / n, 0);
      x.lineTo((k * w) / n + w, h);
      x.stroke();
      x.beginPath();
      x.moveTo((k * w) / n, 0);
      x.lineTo((k * w) / n - w, h);
      x.stroke();
    }
  });

const makeFeather = () => {
  const g = new THREE.Group();
  const L = 1.75, W = 0.62;
  const tex = canvasTex(256, 768, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    const cx = w / 2;
    // vane outline (tip at top, quill at bottom)
    const vane = new Path2D();
    vane.moveTo(cx, 8);
    vane.bezierCurveTo(w * 0.98, h * 0.2, w * 0.96, h * 0.62, cx + 6, h * 0.86);
    vane.lineTo(cx - 6, h * 0.86);
    vane.bezierCurveTo(w * 0.04, h * 0.6, w * 0.02, h * 0.22, cx, 8);
    const gr = x.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, '#FF7A2E');
    gr.addColorStop(0.2, '#FFB27A');
    gr.addColorStop(0.42, '#FFF6EC');
    gr.addColorStop(1, '#FFFFFF');
    x.fillStyle = gr;
    x.fill(vane);
    // barbs
    x.save();
    x.clip(vane);
    x.strokeStyle = 'rgba(150,110,80,.28)';
    x.lineWidth = 2;
    for (let y = 20; y < h * 0.88; y += 9) {
      x.beginPath();
      x.moveTo(cx, y);
      x.quadraticCurveTo(cx + 50, y - 20, w, y - 70);
      x.moveTo(cx, y);
      x.quadraticCurveTo(cx - 50, y - 20, 0, y - 70);
      x.stroke();
    }
    // two little splits in the vane
    x.globalCompositeOperation = 'destination-out';
    x.lineWidth = 7;
    for (const [y, s] of [[h * 0.36, 1], [h * 0.55, -1]]) {
      x.beginPath();
      x.moveTo(cx + s * 8, y);
      x.quadraticCurveTo(cx + s * 60, y - 18, cx + s * 120, y - 60);
      x.stroke();
    }
    x.restore();
    // shaft
    x.strokeStyle = '#E8D9C6';
    x.lineWidth = 7;
    x.beginPath();
    x.moveTo(cx, 10);
    x.lineTo(cx, h - 6);
    x.stroke();
  });
  const geo = new THREE.PlaneGeometry(W, L, 8, 24);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i), x = p.getX(i);
    p.setZ(i, 0.12 * Math.sin(((y + L / 2) / L) * Math.PI) + 0.08 * (x / W) * (x / W) * 4 * -1);
  }
  geo.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({map: tex, alphaTest: 0.35, side: THREE.DoubleSide, roughness: 0.85, emissive: new THREE.Color('#FFFFFF'), emissiveIntensity: 0.06, emissiveMap: tex});
  const mesh = new THREE.Mesh(geo, m);
  mesh.castShadow = true;
  mesh.customDepthMaterial = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.35});
  g.add(mesh);
  return g;
};

// rear doors + dark load opening for the kit van
const addRearDoors = (van) => {
  const body = van.userData.body;
  const hole = new THREE.Mesh(new THREE.PlaneGeometry(1.78, 1.72), new THREE.MeshStandardMaterial({color: '#0C0B0A', roughness: 1}));
  hole.rotation.y = -Math.PI / 2;
  hole.position.set(-2.212, 1.35, 0);
  body.add(hole);
  const dm = mat(COL.ink, {r: 0.32, cc: 1, env: 0.9});
  const om = mat(COL.orange3d, {r: 0.35, cc: 0.8});
  const doors = [-1, 1].map((s) => {
    const hinge = new THREE.Group();
    hinge.position.set(-2.24, 1.35, s * 0.97);
    const leaf = rbox(0.06, 1.8, 0.95, 0.03, dm);
    leaf.position.z = -s * 0.475;
    const stripe = rbox(0.065, 0.14, 0.95, 0.02, om);
    stripe.position.set(0, -0.55, -s * 0.475);
    const handle = rbox(0.08, 0.3, 0.05, 0.02, mat('#B9B4AD', {r: 0.3, m: 0.8}));
    handle.position.set(-0.04, 0.05, -s * 0.85);
    hinge.add(leaf, stripe, handle);
    body.add(hinge);
    return {hinge, s};
  });
  return doors;
};

runSim(DEFAULTS, async ({cfg, canvas, capture}) => {
  const COVER = !!cfg.cover;
  const BG = new THREE.Color('#1D4248');
  const {st, scene, camera, sun, look} = await createStudio(canvas, capture, {bg: BG.toArray()});
  scene.environmentIntensity = 0.55;
  scene.traverse((o) => {
    if (o.isMesh && o.material.isShadowMaterial) {
      o.material.color.set('#06161A');
      o.material.opacity = 0.55;
    }
    if (o.isHemisphereLight) {
      o.groundColor.set('#2C5359');
      o.intensity = 0.8;
    }
    if (o.isDirectionalLight && o !== sun) {
      o.color.set('#9FE0E8');
      o.intensity = 0.9;
    }
  });
  sun.intensity = 2.0;
  for (const k of ['left', 'bottom']) sun.shadow.camera[k] = -14;
  for (const k of ['right', 'top']) sun.shadow.camera[k] = 14;
  sun.shadow.mapSize.set(4096, 4096);
  sun.shadow.camera.updateProjectionMatrix();

  // plinth
  const plinth = cyl(5.4, 5.55, PT, mat('#24525A', {r: 0.55, cc: 0.4}), 96);
  plinth.position.y = PT / 2;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(5.42, 0.03, 8, 128), mat(COL.orange3d, {r: 0.4, extra: {emissive: new THREE.Color(COL.orange), emissiveIntensity: 0.25}}));
  ring.rotation.x = Math.PI / 2;
  ring.position.y = PT;
  scene.add(plinth, ring);
  const wave = new THREE.Mesh(new THREE.TorusGeometry(1, 0.04, 8, 128), new THREE.MeshBasicMaterial({color: COL.orange, transparent: true, opacity: 0}));
  wave.rotation.x = Math.PI / 2;
  wave.position.y = PT + 0.01;
  scene.add(wave);

  const scale = makeScale();
  scene.add(scale);
  const {pans, needle, tickM} = scale.userData;

  // bundle = wardrobe + blanket + straps (origin bottom centre)
  const bundle = new THREE.Group();
  bundle.add(makeWardrobe());
  const blanket = rbox(1.48, 2.36, 0.9, 0.12, new THREE.MeshPhysicalMaterial({map: quiltTex(), roughness: 0.95, sheen: 0.8, sheenColor: new THREE.Color('#ffffff')}));
  bundle.add(blanket);
  const strapM = mat(COL.orange3d, {r: 0.45, cc: 0.5});
  const straps = [0.55, 1.75].map((y) => {
    const s = new THREE.Group();
    s.add(rbox(1.54, 0.15, 0.96, 0.05, strapM));
    const buckle = rbox(0.2, 0.2, 0.05, 0.02, mat('#B9B4AD', {r: 0.3, m: 0.85}));
    buckle.position.z = 0.49;
    s.add(buckle);
    s.userData.y = y;
    bundle.add(s);
    return s;
  });
  scene.add(bundle);

  const feather = makeFeather();
  scene.add(feather);

  const van = makeVan();
  const doors = addRearDoors(van);
  scene.add(van);

  const text = createText({
    label: 'YÜK.AZ · AĞIR YÜK',
    heads: [
      ['Ağır şkaf', '?', 'Gəlin, tərəzidə yoxlayaq.', TL.hook, TL.headA - 0.35],
      ['Paketlə', '.', 'Hər künc yumşaq örtük altında.', TL.headA, TL.headB - 0.35],
      ['Yüngül', '!', 'Təlimli əllərdə lələk kimi.', TL.headB, TL.headC - 0.35],
      ['Daşı', '.', 'Hər daşınma pulsuz sığortalıdır.', TL.headC, TL.zoom],
    ],
    steps: [TL.headA, TL.headB, TL.headC],
    labelOut: TL.zoom,
    end: {iris: TL.iris, lockup: TL.lockup, words: [['Ağır yük?', TL.l1], ['Lələk', TL.l2], ['kimi.', TL.l3]], slogan: TL.slogan, pill: TL.pill, cta: TL.cta, footer: TL.footer},
    cover: {lines: ['Ağır yük', 'Lələk kimi']},
    isCover: COVER,
    dark: true,
  });

  // ---- motion helpers ----
  const vanX = (t) => {
    if (t < TL.vanStop) return lerp(24, VX, ease.o(prog(t, TL.vanIn, TL.vanStop, (x) => x)));
    if (t < TL.drive) return VX;
    return lerp(VX, 34, prog(t, TL.drive, TL.drive + 1.5, (x) => x * x));
  };
  const DOOR = () => new THREE.Vector3(VX - 2.3, 0.62, VZ);
  const bundleAt = (t) => {
    const onPan = new THREE.Vector3(-XP, panL(t) + 0.06, 0);
    let pos = onPan, s = 1, rz = 0, rx = 0;
    if (t < TL.land) {
      const k = prog(t, TL.drop, TL.land, (x) => x * x);
      pos = new THREE.Vector3(-XP, PANY + 0.06 + 0.9 * (1 - k), 0);
      s = lerp(0.7, 1, ease.o(prog(t, 0, TL.land)));
    } else if (t > TL.lift) {
      const k = prog(t, TL.lift, TL.load, ease.io);
      const a = new THREE.Vector3(-XP, PANY + 0.06, 0);
      pos = a.clone().lerp(DOOR(), k);
      pos.y += Math.sin(k * Math.PI) * 0.8;
      pos.z += Math.sin(k * Math.PI * 2) * 0.5 * (1 - k);
      rz = Math.sin(k * Math.PI * 3) * 0.12 * (1 - k);
      rx = Math.sin(k * Math.PI * 2 + 1) * 0.08 * (1 - k);
      s = lerp(1, 0.32, prog(t, TL.load - 0.45, TL.load, ease.io));
    }
    // landing squash
    const sq = t > TL.land ? 1 - 0.06 * Math.exp(-(t - TL.land) * 8) * Math.cos((t - TL.land) * 26) : 1;
    return {pos, s, sq, rz, rx};
  };
  const qLand = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2 + 0.55, 0.25, -1.0, 'XYZ'));
  const qTop = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2 + 0.05, 0, -0.35, 'XYZ'));
  const tmpQ = new THREE.Quaternion();
  const featherAt = (t, b) => {
    const k = prog(t, TL.feather, TL.hero, (x) => x);
    const ke = 1 - (1 - k) * (1 - k) * 0.35 - 0.65 * (1 - k); // gentle, slows near the pan
    const landY = panR(t) + 0.3;
    const sway = Math.sin(k * Math.PI * 3) * (1 - k);
    const pos = new THREE.Vector3(XP - 0.25 + 0.6 * sway, lerp(5.0, landY, ke), 0.25 + 0.25 * Math.cos(k * Math.PI * 3) * (1 - k));
    const qFall = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.35 + 0.25 * Math.cos(k * Math.PI * 3), 0.4 * sway, 1.0 + 0.55 * sway, 'XYZ'));
    const q = qFall.clone().slerp(qLand, prog(t, TL.hero - 0.55, TL.hero, ease.io));
    if (t >= TL.hero) {
      pos.set(XP + 0.15, panR(t) + 0.3, 0.25);
      q.copy(qLand);
    }
    let s = ease.o(prog(t, TL.feather, TL.feather + 0.45));
    if (t > TL.lift) {
      const kk = prog(t, TL.lift, TL.lift + 0.5, ease.io);
      const top = b.pos.clone().add(new THREE.Vector3(0.05, 2.43 * b.s, 0.05));
      pos.lerp(top, kk);
      pos.y += Math.sin(kk * Math.PI) * 0.6;
      q.slerp(qTop, kk);
      s *= lerp(1, b.s, kk);
    }
    return {pos, q, s};
  };

  // ---- camera ----
  const camAt = (t) => {
    const k = [
      [0, [3.4, 6.8, 25.0, 0.05, 3.55, 0]],
      [TL.truck, [3.0, 6.6, 23.2, 0.15, 3.6, 0]],
      [TL.vanStop + 0.2, [10.0, 7.0, 29.5, 2.9, 4.4, 0]],
      [TL.zoom, [9.4, 6.8, 28.2, 2.7, 4.3, 0]],
      [TL.iris + 0.2, [0.25, BODY_TOP + 0.75, 1.6, 0, BODY_TOP + 0.68, 0]],
    ];
    const c = [...keyed(k, t, ease.io)];
    // the push accelerates into the tick
    if (t > TL.zoom) {
      const kz = prog(t, TL.zoom, TL.iris + 0.1, (x) => x * x);
      const kt = prog(t, TL.zoom, TL.zoom + 0.45, ease.io);
      const from = k[3][1], to = k[4][1];
      return from.map((v, j) => lerp(v, to[j], j < 3 ? kz : kt));
    }
    return c;
  };
  const COVER_CAM = [7.2, 9.6, 23.0, -0.6, 5.3, 0];

  return {
    render(t) {
      const tc = COVER ? TL.hero + 0.9 : t;
      const c = COVER ? COVER_CAM : camAt(t);
      const drift = COVER || t > TL.zoom ? 0 : Math.sin(t * 0.5) * 0.25;
      look(c[0] + drift, c[1], c[2] - drift, c[3], c[4], c[5]);
      sun.position.set(c[3] + 7, 15, 9);
      sun.target.position.set(c[3], 0, 0);

      // scale
      const a = tilt(tc);
      pans[0].position.set(-XP, panL(tc), 0);
      pans[1].position.set(XP, panR(tc), 0);
      needle.rotation.z = a * 1.7;
      const lvl = tc > TL.hero ? prog(tc, TL.hero + 0.15, TL.hero + 0.5, ease.o) : 0;
      tickM.emissiveIntensity = 1.1 * lvl;

      // hero wave
      const kw = prog(tc, TL.hero, TL.hero + 1.1, ease.o);
      wave.visible = tc > TL.hero && kw < 1 && !COVER;
      wave.scale.setScalar(lerp(1.2, 5.4, kw));
      wave.material.opacity = 0.9 * (1 - kw);

      // bundle
      const b = bundleAt(tc);
      bundle.position.copy(b.pos);
      bundle.scale.set(b.s, b.s * b.sq, b.s);
      bundle.rotation.set(b.rx, 0, b.rz);
      bundle.visible = tc < TL.load - 0.02;
      const kb = COVER ? 1 : prog(tc, TL.wrap, TL.wrapEnd, ease.io);
      blanket.visible = kb > 0.01;
      blanket.scale.set(1, Math.max(0.01, kb), 1);
      blanket.position.y = 1.18 * kb;
      straps.forEach((s, i) => {
        const t0 = TL.straps[i];
        const ks = COVER ? 1 : spring(tc, t0, 15, 0.45);
        s.visible = tc > t0 || COVER;
        s.position.y = s.userData.y + 0.9 * (1 - prog(tc, t0, t0 + 0.22, ease.o));
        const w = lerp(1.22, 1, clamp01(ks));
        s.scale.set(w + (ks - clamp01(ks)) * 0.1, 1, w);
      });

      // feather
      const f = featherAt(tc, b);
      feather.visible = tc > TL.feather && tc < TL.load - 0.02;
      feather.position.copy(f.pos);
      feather.quaternion.copy(f.q);
      feather.scale.setScalar(Math.max(0.001, f.s) * 1.2);

      // van
      const vx = vanX(tc);
      van.position.set(vx, 0, VZ);
      van.visible = vx < 30;
      van.userData.wheels.forEach((w) => (w.rotation.z = -vx / 0.42));
      const moving = (tc > TL.vanIn && tc < TL.vanStop) || tc > TL.drive;
      van.userData.body.position.y = moving ? Math.sin(tc * 34) * 0.012 : 0;
      van.userData.body.rotation.z = tc > TL.vanStop - 0.1 && tc < TL.drive ? -(1 - spring(tc, TL.vanStop - 0.1, 14, 0.35)) * 0.02 : 0;
      const open = prog(tc, TL.doors, TL.doors + 0.45, ease.io) * (1 - prog(tc, TL.close, TL.close + 0.28, (x) => x * x));
      doors.forEach(({hinge, s}) => (hinge.rotation.y = s * open * 1.9));

      if (text.needs3d(t)) st.render();
      text.render(t);
      return {};
    },
    resize() {
      st.resize();
    },
  };
});
