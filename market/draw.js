// MINT MARKET -- drawing: the lot, floor, walls, dirt, fixtures with their goods, building sites, people.
// Fixtures and people are the flat SVG pictures of assets2d/, rasterised once per size bucket.
// Fixture pictures follow the shop brief's geometry (256 box, ground at y 240): shelf boards at y 100/160/220,
// freezer rim 176, produce crate lips 150/214, counters' tops ~155 with the person showing above.
import { TILE as T, FIXTURES, FACINGS, PROD, PIC, ROLES } from "./data.js";
import { W, H, STREET, FLOOR } from "./world.js";

const cache = new Map();
// the yard behind/beside the shop: [picture, tile x, tile y (its ground row), size in tiles, mirrored]
const YARD = [
  ["vehicles/road/car", 2, 4, 2.2], ["vehicles/road/suv", 5, 4, 2.3, true], ["vehicles/road/van", 27, 4, 2.4], ["vehicles/road/saloon", 30, 4, 2.2, true],
  ["vehicles/road/car-1950s-fins", 2, 8, 2.3], ["vehicles/road/pickup", 28, 8, 2.4, true], ["vehicles/road/bicycle", 6, 19, 1.2],
  ["plants/trees/beech", 13, 2, 2.6], ["plants/trees/birch", 17, 2, 2.4], ["plants/trees/maple", 21, 2, 2.6], ["plants/trees/beech", 1, 18, 2.4], ["plants/trees/birch", 31, 18, 2.4],
];
function bucket(px) { return Math.min(512, 2 ** Math.ceil(Math.log2(Math.max(16, px)))); }
// -> canvas, undefined while loading, null if missing
export function sprite(id, px) {
  let e = cache.get(id);
  if (!e) {
    e = { img: new Image(), ok: false, bad: false, cv: new Map() };
    e.img.onload = () => { e.ok = true; };
    e.img.onerror = () => { e.bad = true; };
    e.img.src = PIC(id);
    cache.set(id, e);
  }
  if (!e.ok) return e.bad ? null : undefined;
  const b = bucket(px);
  let c = e.cv.get(b);
  if (!c) {
    c = document.createElement("canvas"); c.width = c.height = b;
    c.getContext("2d").drawImage(e.img, 0, 0, b, b);
    e.cv.set(b, c);
  }
  return c;
}
// walk sheets (assets2d/people/walk/<name>.svg): 4 frames x 3 rows (front, back, side facing right), 256 cells
const sheets = new Map();
export function walkSheet(name, cellPx) {
  let e = sheets.get(name);
  if (!e) {
    e = { img: new Image(), ok: false, bad: false, cv: new Map() };
    e.img.onload = () => { e.ok = true; }; e.img.onerror = () => { e.bad = true; };
    e.img.src = PIC("people/walk/" + name);
    sheets.set(name, e);
  }
  if (!e.ok) return null;
  const b = bucket(cellPx);
  let c = e.cv.get(b);
  if (!c) { c = document.createElement("canvas"); c.width = 4 * b; c.height = 3 * b; c.getContext("2d").drawImage(e.img, 0, 0, 4 * b, 3 * b); e.cv.set(b, c); }
  return { c, b };
}
export function preload(ids) { for (const id of ids) sprite(id, 64); }

export class Painter {
  constructor(canvas, game) {
    this.cv = canvas; this.g = game;
    this.cx = canvas.getContext("2d");
    this.cam = { x: 6 * T, y: 8 * T, z: 0.8 };
    this.hover = null;   // {key, x, y, ok}
    this.sel = null;     // {fixture} | {person}
    this.drag = null;    // floor rectangle preview: {x0,y0,x1,y1}
    this.t = 0;
  }
  resize() {
    const r = this.cv.getBoundingClientRect(), d = devicePixelRatio || 1;
    this.cv.width = Math.round(r.width * d); this.cv.height = Math.round(r.height * d);
    this.dpr = d;
  }
  toWorld(sx, sy) { const c = this.cam; return [sx / c.z + c.x, sy / c.z + c.y]; }
  img(id, x, y, s, flip = false, alpha = 1) {
    const cx = this.cx, sp = sprite(id, s * this.cam.z * this.dpr);
    if (sp === undefined) return;
    if (alpha !== 1) cx.globalAlpha = alpha;
    if (sp === null) {
      // a stand-in while a picture is missing
      cx.fillStyle = "#d9d2c3"; cx.strokeStyle = "#8b8375"; cx.lineWidth = 2;
      cx.beginPath(); cx.roundRect(x + s * 0.1, y + s * 0.2, s * 0.8, s * 0.74, 6); cx.fill(); cx.stroke();
      cx.fillStyle = "#5d564b"; cx.font = `${Math.max(8, s * 0.11)}px system-ui`; cx.textAlign = "center";
      cx.fillText(id.split("/").pop().slice(0, 14), x + s / 2, y + s * 0.6);
    } else if (flip) {
      cx.save(); cx.translate(x + s, y); cx.scale(-1, 1); cx.drawImage(sp, 0, 0, s, s); cx.restore();
    } else cx.drawImage(sp, x, y, s, s);
    if (alpha !== 1) cx.globalAlpha = 1;
  }

  frame(dt) {
    this.t += dt;
    const { cx, cam, g } = this, w = g.world;
    cx.setTransform(1, 0, 0, 1, 0, 0);
    cx.fillStyle = "#8f9a86"; cx.fillRect(0, 0, this.cv.width, this.cv.height);
    const z = cam.z * this.dpr;
    cx.setTransform(z, 0, 0, z, -cam.x * z, -cam.y * z);
    this.ground();
    this.walls();
    // everything standing, back to front
    const items = [];
    for (const f of w.fixtures.values()) items.push({ y: (f.y + 1) * T, f });
    for (const p of g.people) items.push({ y: (p.y + (p.state === "post" ? 0.55 : 0.6)) * T + 0.01, p });
    for (const j of w.jobs) if (j.type === "floor") items.push({ y: (Math.max(...j.tiles.map((i) => (i / W) | 0)) + 1) * T - 1, j });
    items.sort((a, b) => a.y - b.y);
    for (const it of items) it.f ? this.fixture(it.f) : it.p ? this.person(it.p) : this.floorSite(it.j);
    this.overlays();
  }

  ground() {
    const { cx, g } = this, w = g.world;
    // the car park / yard and the pavement
    cx.fillStyle = "#b9bfae"; cx.fillRect(0, 0, W * T, STREET * T);
    cx.strokeStyle = "rgba(255,255,255,.45)"; cx.lineWidth = 3;
    for (let x = 1; x < W; x += 3) { cx.beginPath(); cx.moveTo(x * T, 0.6 * T); cx.lineTo(x * T, 2.4 * T); cx.stroke(); }
    cx.fillStyle = "#d8d2c6"; cx.fillRect(0, STREET * T, W * T, 2 * T);
    // parked cars and a few trees in the yard, where the shop has not grown
    for (const [pic, x, y, s, flip] of YARD) {
      let clear = true;
      for (let dy = -1; dy <= 0 && clear; dy++) for (let dx = 0; dx < Math.ceil(s); dx++) { const i = w.idx(x + dx, y + dy); if (w.floor[i] === FLOOR || w.jobs.some((j) => j.tiles.includes(i))) clear = false; }
      if (clear) this.img(pic, x * T, (y + 1) * T - s * T * 0.94, s * T, flip);
    }
    cx.fillStyle = "#c9c2b4";
    for (let x = 0; x < W; x++) for (let y = STREET; y < H; y++) if ((x + y) & 1) cx.fillRect(x * T, y * T, T, T);
    cx.fillStyle = "#8b857a"; cx.fillRect(0, H * T - 6, W * T, 6);
    // floor: a pale chequer
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = w.idx(x, y);
      if (w.floor[i] !== FLOOR) continue;
      cx.fillStyle = (x + y) & 1 ? "#ece6d8" : "#f6f1e6";
      cx.fillRect(x * T, y * T, T, T);
      const d = w.dirt[i];
      if (d > 0.25) {
        cx.fillStyle = `rgba(110, 84, 52, ${Math.min(0.45, d * 0.32)})`;
        for (let k = 0; k < 3; k++) { const a = ((x * 7 + y * 13 + k * 5) % 11) / 11; cx.beginPath(); cx.ellipse(x * T + T * (0.25 + 0.5 * a), y * T + T * (0.3 + 0.4 * ((k * 0.37 + a) % 1)), T * 0.16 * (0.6 + d * 0.5), T * 0.1 * (0.6 + d * 0.5), a * 3, 0, 7); cx.fill(); }
      }
      if (w.spill[i]) {
        cx.fillStyle = "rgba(170, 60, 40, .55)"; cx.beginPath(); cx.ellipse(x * T + T / 2, y * T + T * 0.55, T * 0.36, T * 0.2, 0.2, 0, 7); cx.fill();
        cx.fillStyle = "rgba(210, 235, 245, .9)";
        for (const [a, b] of [[0.3, 0.45], [0.62, 0.6], [0.5, 0.42]]) { cx.beginPath(); cx.moveTo(x * T + a * T, y * T + b * T); cx.lineTo(x * T + a * T + 6, y * T + b * T + 3); cx.lineTo(x * T + a * T + 1, y * T + b * T + 6); cx.fill(); }
      }
    }
  }
  walls() {
    const { cx, g } = this, w = g.world;
    const door = w.doorSet();
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      if (!w.isFloor(x, y)) continue;
      const X = x * T, Y = y * T;
      if (!w.isFloor(x, y - 1)) { // back wall, seen from the front
        cx.fillStyle = "#c7d6cf"; cx.fillRect(X, Y - T * 0.55, T, T * 0.55);
        cx.fillStyle = "#9fb5ad"; cx.fillRect(X, Y - T * 0.12, T, T * 0.12);
        cx.fillStyle = "#6f8781"; cx.fillRect(X, Y - T * 0.62, T, T * 0.08);
      }
      if (!w.isFloor(x - 1, y)) { cx.fillStyle = "#7f9690"; cx.fillRect(X - 5, Y - T * 0.62, 6, T * 1.62); }
      if (!w.isFloor(x + 1, y)) { cx.fillStyle = "#7f9690"; cx.fillRect(X + T - 1, Y - T * 0.62, 6, T * 1.62); }
      if (!w.isFloor(x, y + 1) && !door.has(w.idx(x, y))) { // shop window
        cx.fillStyle = "#6f8781"; cx.fillRect(X, Y + T - 5, T, 10);
        cx.fillStyle = "rgba(190, 225, 235, .85)"; cx.fillRect(X + 3, Y + T - 26, T - 6, 22);
        cx.strokeStyle = "#6f8781"; cx.lineWidth = 3; cx.strokeRect(X + 3, Y + T - 26, T - 6, 22);
        cx.strokeStyle = "rgba(255,255,255,.8)"; cx.lineWidth = 2; cx.beginPath(); cx.moveTo(X + 10, Y + T - 8); cx.lineTo(X + 22, Y + T - 22); cx.stroke();
      }
    }
  }

  fixture(f) {
    const d = FIXTURES[f.key], g = this.g;
    const S = d.w === 1 ? 1.3 * T : d.w * T;
    const dx = f.x * T + d.w * T / 2 - S / 2, base = (f.y + 1) * T - 2, dy = base - (240 / 256) * S;
    if (!f.built) {
      this.img(d.pic, dx, dy, S, false, 0.3);
      const job = g.world.jobs.find((j) => j.fx === f.id);
      this.site(f.x, f.y, f.w, job);
      return;
    }
    const dem = g.world.jobs.find((j) => j.fx === f.id && j.type === "demolish");
    this.img(d.pic, dx, dy, S);
    if (d.kind === "stock") this.goods(f, d, dx, dy, S);
    if (dem) this.site(f.x, f.y, f.w, dem);
    if (this.sel?.f === f) {
      this.cx.strokeStyle = "#ffb43b"; this.cx.lineWidth = 3;
      this.cx.strokeRect(f.x * T + 2, f.y * T + 2, f.w * T - 4, T - 4);
    }
    // a staffed place without its person shows a little sign
    if (d.role && !(f.staff && g.person(f.staff)?.state === "post")) this.badge(f.x * T + f.w * T / 2, dy + S * 0.1, ROLES[d.role].pics[0]);
  }
  goods(f, d, dx, dy, S) {
    const u = (v) => v / 256 * S, facings = FACINGS[d.layout];
    if (!facings[0].s) {
      // fixed pictures (egg stand, pick and mix): show only how full it is
      const r = f.slots.reduce((a, s) => a + (s.prod ? s.n : 0), 0) / (d.cap * f.slots.length);
      if (r < 0.5) this.bar(f.x * T + f.w * T / 2, dy + u(20), r, "#d9534f");
      return;
    }
    // one picture per facing; a facing running low shows faded, an empty one only its price tag
    f.slots.forEach((s, i) => {
      const k = facings[i];
      if (!s.prod) return;
      if (s.n > 0) this.img(PROD[s.prod].pic, dx + u(k.x - k.s / 2), dy + u(k.y - k.s), u(k.s), false, s.n < d.cap * 0.34 ? 0.55 : 1);
      else { this.cx.fillStyle = "rgba(217, 83, 79, .75)"; this.cx.fillRect(dx + u(k.x - 7), dy + u(k.y - 9), u(14), u(8)); }
    });
  }
  site(x, y, w, job) {
    // a fence, a few sacks and the progress
    const S = w * T, base = (y + 1) * T;
    this.img("objects/shop/construction-fence", x * T, base - S * 0.94, S);
    if (w > 1) this.img("objects/shop/cement-bags", x * T + S * 0.62, base - T * 0.62, T * 0.6);
    if (job) this.bar(x * T + w * T / 2, y * T - T * 0.25, job.done / job.work, "#f0ad4e", job.workers.size ? "" : "waiting for builders");
  }
  floorSite(j) {
    const cx = this.cx;
    let sx = 0, sy = 0;
    for (const i of j.tiles) {
      const x = i % W, y = (i / W) | 0;
      sx += x; sy += y;
      cx.fillStyle = "#e0c98b"; cx.fillRect(x * T, y * T, T, T);
      cx.strokeStyle = "rgba(120, 90, 40, .35)"; cx.lineWidth = 4;
      cx.beginPath(); for (let k = -1; k < 2; k++) { cx.moveTo(x * T + k * T / 2, y * T + T); cx.lineTo(x * T + k * T / 2 + T, y * T); } cx.stroke();
    }
    const n = j.tiles.length, mx = sx / n, my = sy / n;
    this.img("objects/street/traffic-cone", (mx + 0.1) * T, (my + 0.05) * T, T * 0.8);
    this.img("objects/shop/scaffold-tower", (mx - 0.6) * T, (my - 0.9) * T, T * 1.4);
    this.bar((mx + 0.5) * T, (my - 0.9) * T, j.done / j.work, "#f0ad4e", j.workers.size ? "" : "waiting for builders");
  }
  bar(x, y, r, col, label = "") {
    const cx = this.cx, w = 56;
    cx.fillStyle = "rgba(30,30,30,.55)"; cx.fillRect(x - w / 2 - 2, y - 2, w + 4, 10);
    cx.fillStyle = col; cx.fillRect(x - w / 2, y, w * Math.max(0, Math.min(1, r)), 6);
    if (label) { cx.fillStyle = "#222"; cx.font = "bold 11px system-ui"; cx.textAlign = "center"; cx.fillText(label, x, y - 5); }
  }
  badge(x, y, pic) {
    const cx = this.cx, r = 15;
    cx.fillStyle = "rgba(255,255,255,.9)"; cx.strokeStyle = "#d9534f"; cx.lineWidth = 2.5;
    cx.beginPath(); cx.arc(x, y, r, 0, 7); cx.fill(); cx.stroke();
    this.img(pic, x - r, y - r * 1.05, r * 2, false, 0.65);
  }

  person(p) {
    const cx = this.cx, S = 1.45 * T;
    const walking = p.path.length > 0;
    const bob = walking ? Math.abs(Math.sin(this.t * 9 + p.bob)) * 3 : 0;
    const fx = (p.x + 0.5) * T, fy = (p.y + 0.6) * T;
    // a soft shadow (not for those behind a counter)
    if (p.state !== "post") { cx.fillStyle = "rgba(40,40,30,.18)"; cx.beginPath(); cx.ellipse(fx, fy - 3, T * 0.26, T * 0.09, 0, 0, 7); cx.fill(); }
    // the walk sheet: the row by the direction of travel, the frame by the distance walked
    const sh = walkSheet(p.pic.split("/").pop(), S * this.cam.z * this.dpr);
    if (sh) {
      let row = p.row ?? 0;
      if (walking && p.vx != null) row = Math.abs(p.vy) > Math.abs(p.vx) * 1.1 ? (p.vy > 0 ? 0 : 1) : 2;
      else if (p.look === "back") row = 1;
      else if (p.look === "front") row = 0;
      p.row = row;
      const frame = walking ? Math.floor((p.ph || 0) / 0.27) % 4 : 1, flip = row === 2 && p.vx < 0;
      const X = fx - S / 2, Y = fy - S * (238 / 256);
      if (flip) { cx.save(); cx.translate(X + S, Y); cx.scale(-1, 1); cx.drawImage(sh.c, frame * sh.b, row * sh.b, sh.b, sh.b, 0, 0, S, S); cx.restore(); }
      else cx.drawImage(sh.c, frame * sh.b, row * sh.b, sh.b, sh.b, X, Y, S, S);
    } else this.img(p.pic, fx - S / 2, fy - S * (238 / 256) - bob, S, p.face < 0);
    if (p.carry && !(sh && p.role === "stacker")) this.img(p.carry, fx + (p.face < 0 ? -S * 0.42 : S * 0.08), fy - S * 0.5 - bob, S * 0.36);
    if (p.state === "clean" && p.mopAt != null && this.g.world.spill[p.mopAt]) this.img("objects/shop/wet-floor-sign", fx + T * 0.3, fy - T * 0.7, T * 0.6);
    if (p.state === "build") {
      const k = (this.t * 3 + p.id) % 1;
      if (k < 0.3) { cx.fillStyle = "#ffd75a"; for (let s = 0; s < 4; s++) { cx.beginPath(); cx.arc(fx + (p.face < 0 ? -20 : 20) + Math.cos(s * 1.6 + this.t * 20) * 8, fy - S * 0.45 + Math.sin(s * 2.1 + this.t * 17) * 8, 2.2, 0, 7); cx.fill(); } }
    }
    if (p.thought && p.thoughtT > 0) this.thought(fx, fy - S * 0.85, p.thought);
    if (this.sel?.p === p) { cx.strokeStyle = "#ffb43b"; cx.lineWidth = 3; cx.beginPath(); cx.ellipse(fx, fy - 3, T * 0.34, T * 0.13, 0, 0, 7); cx.stroke(); }
  }
  thought(x, y, pic) {
    const cx = this.cx;
    cx.fillStyle = "rgba(255,255,255,.95)"; cx.strokeStyle = "#9a9387"; cx.lineWidth = 1.5;
    cx.beginPath(); cx.ellipse(x + 14, y, 22, 19, 0, 0, 7); cx.fill(); cx.stroke();
    cx.beginPath(); cx.arc(x + 2, y + 22, 4, 0, 7); cx.fill(); cx.stroke();
    this.img(pic, x - 3, y - 17, 34);
    cx.strokeStyle = "#d9534f"; cx.lineWidth = 3; cx.beginPath(); cx.moveTo(x - 1, y + 13); cx.lineTo(x + 29, y - 13); cx.stroke();
  }

  overlays() {
    const { cx, hover, drag } = this;
    if (drag) {
      const x0 = Math.min(drag.x0, drag.x1), x1 = Math.max(drag.x0, drag.x1), y0 = Math.min(drag.y0, drag.y1), y1 = Math.max(drag.y0, drag.y1);
      cx.fillStyle = drag.remove ? "rgba(217, 83, 79, .25)" : "rgba(240, 173, 78, .35)"; cx.fillRect(x0 * T, y0 * T, (x1 - x0 + 1) * T, (y1 - y0 + 1) * T);
      cx.strokeStyle = "#c27c1a"; cx.lineWidth = 3; cx.strokeRect(x0 * T, y0 * T, (x1 - x0 + 1) * T, (y1 - y0 + 1) * T);
    }
    if (hover && hover.key) {
      const d = FIXTURES[hover.key];
      const S = d.w === 1 ? 1.3 * T : d.w * T, dx = hover.x * T + d.w * T / 2 - S / 2, dy = (hover.y + 1) * T - 2 - (240 / 256) * S;
      cx.fillStyle = hover.ok ? "rgba(92, 184, 92, .3)" : "rgba(217, 83, 79, .35)";
      cx.fillRect(hover.x * T, hover.y * T, d.w * T, T);
      if (d.kind !== "door" && d.kind !== "decor") { cx.fillStyle = "rgba(92, 140, 184, .18)"; cx.fillRect(hover.x * T, (hover.y + 1) * T, d.w * T, T); }
      this.img(d.pic, dx, dy, S, false, 0.6);
    } else if (hover && hover.tile) {
      cx.strokeStyle = "rgba(255,255,255,.7)"; cx.lineWidth = 2; cx.strokeRect(hover.x * T + 1, hover.y * T + 1, T - 2, T - 2);
    }
  }
}
