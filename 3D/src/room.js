// Бөлме: еден, қабырғалар, өлшем сызықтары.
// Бірлік — миллиметр. Координаттар: X — бөлменің ені (сол қабырғадан оңға),
// Z — тереңдігі (артқы қабырғадан алға), Y — биіктігі (еденнен жоғары).
import * as THREE from 'three';
import { CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';

export const DEFAULT_ROOM = {
  W: 3600, D: 3000, H: 2700,
  // shape: 'rect' — тік бұрышты; 'step' — артқы-сол бұрышында екі сатылы ойығы бар (төбеден қарағанда)
  shape: 'rect',
  // Сатылы пішіннің ойығы: a1×b1 — үлкен сатысы (сол жақта), a2×b2 — кіші сатысы (оның оң жағында)
  cut: { a1: 1350, b1: 800, a2: 250, b2: 350 },
  walls: { back: true, left: true, right: false },
  wallColor: '#ebe8e1',
  floor: 'oak',
};

const FLOORS = {
  oak: { name: 'Ламинат емен', base: '#c8a57a', plank: true },
  grey: { name: 'Сұр ламинат', base: '#a9a49c', plank: true },
  tile: { name: 'Плитка', base: '#d9d7d2', tile: true },
  concrete: { name: 'Бетон', base: '#9b9d9a' },
};
export const FLOOR_OPTIONS = Object.entries(FLOORS).map(([id, f]) => ({ id, ...f }));
export const WALL_COLORS = ['#ebe8e1', '#f5f5f2', '#d8d3c8', '#c9d1cc', '#c7ced8', '#5a5f63'];

// ---------- пішін: контур, қабырғалар, ойықтар, бұрыштар ----------
// Контур сағат тілімен (төбеден қарағанда), артқы қабырға z = 0.
// Әр қабырғаның ішкі нормалі n = (-dz, dx); rot — шкафтың арты осы қабырғаға тиетін бұрылысы.
const ROT_BY_NORMAL = { '0,1': 0, '1,0': 1, '0,-1': 2, '-1,0': 3 };

export function roomOutline(room) {
  const { W, D } = room;
  if (room.shape !== 'step') return [[0, 0], [W, 0], [W, D], [0, D]];
  const { a1, b1, a2, b2 } = stepCut(room);
  const raw = [[a1 + a2, 0], [W, 0], [W, D], [0, D], [0, b1], [a1, b1], [a1, b2], [a1 + a2, b2]];
  // Ұзындығы нөл қабырғаларды және бір түзудегі нүктелерді алып тастау (мысалы a2 = 0 — Г-тәрізді)
  let pts = raw.filter((p, i) => { const q = raw[(i + 1) % raw.length]; return p[0] !== q[0] || p[1] !== q[1]; });
  pts = pts.filter((p, i) => {
    const a = pts[(i + pts.length - 1) % pts.length], b = pts[(i + 1) % pts.length];
    return (a[0] - p[0]) * (b[1] - p[1]) - (a[1] - p[1]) * (b[0] - p[0]) !== 0;
  });
  return pts;
}

// Ойық өлшемдерін бөлме ішіне сыйғызу
export function stepCut(room) {
  const { W, D } = room;
  const c = { ...DEFAULT_ROOM.cut, ...(room.cut || {}) };
  const a1 = Math.max(0, Math.min(c.a1, W - 600));
  const a2 = Math.max(0, Math.min(c.a2, W - 600 - a1));
  const b1 = Math.max(0, Math.min(c.b1, D - 600));
  const b2 = Math.max(0, Math.min(c.b2, b1));
  return { a1, b1, a2: b2 > 0 ? a2 : 0, b2: a2 > 0 ? b2 : 0 };
}

// Қабырғалар: { x1, z1, x2, z2, nx, nz, rot, len }
export function roomWalls(room) {
  const pts = roomOutline(room);
  const rectOn = [room.walls.back, room.walls.right, false, room.walls.left];
  const out = [];
  pts.forEach((p, i) => {
    const q = pts[(i + 1) % pts.length];
    if (room.shape !== 'step' && !rectOn[i]) return;
    const len = Math.hypot(q[0] - p[0], q[1] - p[1]);
    const nx = -Math.sign(q[1] - p[1]), nz = Math.sign(q[0] - p[0]);
    out.push({ x1: p[0], z1: p[1], x2: q[0], z2: q[1], nx, nz, rot: ROT_BY_NORMAL[`${nx},${nz}`], len });
  });
  return out;
}

// Еденге кірмейтін тік бұрышты аймақтар (ойықтар)
export function roomCuts(room) {
  if (room.shape !== 'step') return [];
  const { a1, b1, a2, b2 } = stepCut(room);
  const cuts = [];
  if (a1 > 0 && b1 > 0) cuts.push({ x1: 0, z1: 0, x2: a1, z2: b1 });
  if (a2 > 0 && b2 > 0) cuts.push({ x1: a1, z1: 0, x2: a1 + a2, z2: b2 });
  return cuts;
}

// Бұрыштық шкаф қоюға болатын ішкі бұрыштар: rot 0 — артқы+сол қабырға, rot 3 — артқы+оң қабырға
export function roomCorners(room) {
  const ws = roomWalls(room);
  const res = [];
  for (const a of ws) for (const b of ws) {
    if (a === b || a.rot !== 0) continue;
    // a — артқы (нормалі +z), b — сол (+x) немесе оң (-x); ортақ ұшы болуы керек
    for (const [px, pz] of [[a.x1, a.z1], [a.x2, a.z2]]) {
      const touches = (b.x1 === px && b.z1 === pz) || (b.x2 === px && b.z2 === pz);
      if (!touches) continue;
      if (b.rot === 1 && px === Math.min(a.x1, a.x2)) res.push({ x: px, z: pz, rot: 0 });
      if (b.rot === 3 && px === Math.max(a.x1, a.x2)) res.push({ x: px, z: pz, rot: 3 });
    }
  }
  return res.sort((p, q) => p.z - q.z || p.x - q.x);
}

const floorTexCache = {};
function floorTexture(id) {
  if (floorTexCache[id]) return floorTexCache[id];
  const f = FLOORS[id] || FLOORS.oak;
  const c = document.createElement('canvas');
  c.width = c.height = 512;
  const g = c.getContext('2d');
  g.fillStyle = f.base;
  g.fillRect(0, 0, 512, 512);
  let rnd = 7;
  const r = () => ((rnd = (rnd * 16807) % 2147483647) / 2147483647);
  if (f.plank) {
    // 4 тақтай × 128px; текстура 1 метрге = 512px болып созылады
    for (let row = 0; row < 4; row++) {
      const y = row * 128;
      const shift = r() * 512;
      for (let k = 0; k < 2; k++) {
        const tone = (r() - 0.5) * 18;
        g.fillStyle = `rgba(${tone > 0 ? 255 : 0},${tone > 0 ? 240 : 0},${tone > 0 ? 220 : 0},${Math.abs(tone) / 255 * 3})`;
        g.fillRect((shift + k * 256) % 512, y, 256, 128);
      }
      for (let i = 0; i < 26; i++) {
        g.strokeStyle = `rgba(70,45,20,${0.04 + r() * 0.08})`;
        g.lineWidth = 0.6 + r() * 1.6;
        const yy = y + r() * 128;
        g.beginPath();
        for (let x = 0; x <= 512; x += 32) g.lineTo(x, yy + Math.sin(x / 70 + i) * 2.5);
        g.stroke();
      }
      g.fillStyle = 'rgba(40,25,10,.35)';
      g.fillRect(0, y, 512, 2);
      g.fillRect(shift % 512, y, 2, 128);
      g.fillRect((shift + 256) % 512, y, 2, 128);
    }
  } else if (f.tile) {
    g.strokeStyle = 'rgba(0,0,0,.18)';
    g.lineWidth = 3;
    for (let i = 0; i <= 512; i += 256) {
      g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 512); g.stroke();
      g.beginPath(); g.moveTo(0, i); g.lineTo(512, i); g.stroke();
    }
  } else {
    for (let i = 0; i < 4000; i++) {
      g.fillStyle = `rgba(${r() > 0.5 ? 255 : 0},${r() > 0.5 ? 255 : 0},${r() > 0.5 ? 255 : 0},0.05)`;
      g.fillRect(r() * 512, r() * 512, 2, 2);
    }
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  floorTexCache[id] = t;
  return t;
}

function label(text, cls) {
  const el = document.createElement('div');
  el.className = 'dim ' + (cls || '');
  el.textContent = text;
  return new CSS2DObject(el);
}

// Өлшем сызығы: екі нүкте арасында сызық, ұштарында белгі, ортасында мәтін.
export function dimensionLine(a, b, text, color, tickDir, cls) {
  const g = new THREE.Group();
  const mat = new THREE.LineBasicMaterial({ color, depthTest: false, transparent: true });
  const t = tickDir.clone().multiplyScalar(60);
  const pts = [a, b, a.clone().sub(t), a.clone().add(t), b.clone().sub(t), b.clone().add(t)];
  const geo = new THREE.BufferGeometry().setFromPoints(pts);
  geo.setIndex([0, 1, 2, 3, 4, 5]);
  const lines = new THREE.LineSegments(geo, mat);
  lines.renderOrder = 10;
  g.add(lines);
  const l = label(text, cls);
  l.position.copy(a).add(b).multiplyScalar(0.5);
  g.add(l);
  return g;
}

export function buildRoom(room, accent) {
  const { W, D, H } = room;
  const g = new THREE.Group();
  g.name = 'room';

  const pts = roomOutline(room);
  const P = (x, y, z) => new THREE.Vector3(x, y, z);

  // Еден (контур бойынша)
  const tex = floorTexture(room.floor).clone();
  tex.needsUpdate = true;
  tex.repeat.set(1 / 1000, 1 / 1000);
  const shape = new THREE.Shape(pts.map(([x, z]) => new THREE.Vector2(x, -z)));
  const floor = new THREE.Mesh(
    new THREE.ShapeGeometry(shape),
    new THREE.MeshStandardMaterial({ map: tex, roughness: 0.8 })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  floor.userData.isFloor = true;
  g.add(floor);

  // Қабырғалар: тек ішкі жағы көрінеді (сырттан қарағанда мөлдір), сондықтан камера бөлмені кез келген жақтан көреді.
  const wallMat = new THREE.MeshStandardMaterial({ color: room.wallColor, roughness: 0.95, side: THREE.FrontSide });
  const walls = roomWalls(room);
  const segs = [];
  pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length]; segs.push(P(p[0], 0, p[1]), P(q[0], 0, q[1])); });
  const corners = new Set();
  for (const w of walls) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w.len, H), wallMat);
    m.position.set((w.x1 + w.x2) / 2, H / 2, (w.z1 + w.z2) / 2);
    m.rotation.y = Math.atan2(w.nx, w.nz);
    m.receiveShadow = true;
    g.add(m);
    segs.push(P(w.x1, H, w.z1), P(w.x2, H, w.z2));
    corners.add(`${w.x1},${w.z1}`); corners.add(`${w.x2},${w.z2}`);
  }
  // Бөлменің контуры (еден, төбе және бұрыш сызықтары) — сызба сияқты көрінуі үшін
  for (const c of corners) { const [x, z] = c.split(',').map(Number); segs.push(P(x, 0, z), P(x, H, z)); }
  const edge = new THREE.LineBasicMaterial({ color: 0x55605a, transparent: true, opacity: 0.55 });
  g.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(segs), edge));

  // Еденнің 500 мм торы (ойықтарды айналып өтеді)
  const cuts = roomCuts(room);
  const inCut = (x, z) => cuts.some((c) => x > c.x1 && x < c.x2 && z > c.z1 && z < c.z2);
  const gm = new THREE.LineBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.06 });
  const gp = [];
  const STEP = 50;
  for (let x = 500; x < W; x += 500) for (let z = 0; z < D; z += STEP) if (!inCut(x, z + STEP / 2)) gp.push(P(x, 1, z), P(x, 1, Math.min(D, z + STEP)));
  for (let z = 500; z < D; z += 500) for (let x = 0; x < W; x += STEP) if (!inCut(x + STEP / 2, z)) gp.push(P(x, 1, z), P(Math.min(W, x + STEP), 1, z));
  g.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(gp), gm));

  // Бөлме өлшемдері
  const dims = new THREE.Group();
  dims.name = 'roomDims';
  const off = 260;
  if (room.shape === 'step') {
    // Әр қабырғаның ұзындығы — қабырғаның сыртында
    pts.forEach((p, i) => {
      const q = pts[(i + 1) % pts.length];
      const nx = -Math.sign(q[1] - p[1]), nz = Math.sign(q[0] - p[0]);
      const len = Math.round(Math.hypot(q[0] - p[0], q[1] - p[1]));
      const o = off * 0.7;
      dims.add(dimensionLine(P(p[0] - nx * o, 2, p[1] - nz * o), P(q[0] - nx * o, 2, q[1] - nz * o), `${len}`, accent, P(nx, 0, nz), 'room'));
    });
    dims.add(dimensionLine(P(W + off, 0, -2), P(W + off, H, -2), `${H}`, accent, P(1, 0, 0), 'room'));
  } else {
    dims.add(dimensionLine(P(0, 2, D + off), P(W, 2, D + off), `${W}`, accent, P(0, 0, 1), 'room'));
    dims.add(dimensionLine(P(-off, 2, 0), P(-off, 2, D), `${D}`, accent, P(1, 0, 0), 'room'));
    dims.add(dimensionLine(P(-off, 0, -2), P(-off, H, -2), `${H}`, accent, P(1, 0, 0), 'room'));
  }
  g.add(dims);

  return g;
}
