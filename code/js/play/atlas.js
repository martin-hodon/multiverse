// THE MAP (index.html #atlas, #lead): the land round the traveller as a chart, its roads and rivers, its towns by name, its monuments --
// one not yet found is only a mark, or a name in italics if somebody told of it. Drag moves it, the wheel zooms; a click on a place found travels there, on another leads
// the way (finds.goal: an arrow and the metres at the top of the picture).
//   const atlas = createAtlas({ land, finds, tile, home, nameOf, eye, travel })
//     tile({ x, z, S, n }) -> a promise of its picture (country/chart.js)       home: { sites: [{ x, z, w, d, name }] }
//     eye() -> { x, z, yaw }        travel(place): go there (`null`: home)
//   atlas.toggle(); atlas.open; atlas.update()      every frame
const TILE = 640, N = 80, KEEP = 220, ASK = 3;            // (a tile's side, m, and pixels; how many are kept, and asked for at once)
const ZOOM = { from: .18, least: .05, most: 1.2 };         // pixels a metre
const INK = "#4a3a28", ROAD = "#f3e7c8", RED = "#a5402d", GOLD = "#c08a2a", HIT = 14;

export function createAtlas({ land, finds, tile, home, nameOf, eye, travel }) {
  const box = document.getElementById("atlas"), lead = document.getElementById("lead"), canvas = box.querySelector("canvas"), foot = box.querySelector("p"), g = canvas.getContext("2d");
  const tiles = new Map(), roads = new Map(); let asked = 0, mid = { x: 0, z: 0 }, k = ZOOM.from, W = 0, H = 0, dirty = true, hover = null, drag = null, marks = [];
  const at = (x, z) => [W / 2 + (x - mid.x) * k, H / 2 + (z - mid.z) * k], ground = (px, py) => [mid.x + (px - W / 2) / k, mid.z + (py - H / 2) / k];

  function picture(i, j) {   // tile (i, j)'s canvas, or null while it is made
    const key = i + "," + j, q = tiles.get(key);
    if (q) { tiles.delete(key); tiles.set(key, q); return q.canvas; }
    if (asked >= ASK) return null;
    const T = { canvas: null }; tiles.set(key, T); asked++;
    tile({ x: i * TILE, z: j * TILE, S: TILE, n: N }).then((rgba) => { const c = document.createElement("canvas"); c.width = c.height = N; c.getContext("2d").putImageData(new ImageData(rgba, N, N), 0, 0); T.canvas = c; }).finally(() => { asked--; dirty = true; });
    if (tiles.size > KEEP) tiles.delete(tiles.keys().next().value);
    return null;
  }
  const roadsOf = (i, j) => { const key = i + "," + j; if (!roads.has(key)) roads.set(key, land.roadsIn(i * TILE, j * TILE, (i + 1) * TILE, (j + 1) * TILE)); return roads.get(key); };

  const text = (s, x, y, size, colour = INK, style = "") => { g.font = `${style} ${size}px Georgia, serif`; g.textAlign = "center"; g.lineWidth = 3.5; g.strokeStyle = "#f4ead0dd"; g.strokeText(s, x, y); g.fillStyle = colour; g.fillText(s, x, y); };
  function symbol(p, x, y, known) {
    const r = p === hover?.p ? 1.35 : 1;
    g.fillStyle = known ? (p.monument ? RED : INK) : "#f4ead0"; g.strokeStyle = known ? "#fff8e6" : INK; g.lineWidth = 1.4; g.beginPath();
    if (p.monument) { const s = 7 * r; g.moveTo(x, y - s); g.lineTo(x + s, y); g.lineTo(x, y + s); g.lineTo(x - s, y); } else g.arc(x, y, (p.kind === "town" ? 5 : 3.5) * r, 0, 7);
    g.closePath(); g.fill(); g.stroke();
  }
  function draw() {
    dirty = false; marks = [];
    const dpr = devicePixelRatio || 1; W = canvas.clientWidth; H = canvas.clientHeight;
    if (canvas.width !== Math.round(W * dpr) || canvas.height !== Math.round(H * dpr)) { canvas.width = Math.round(W * dpr); canvas.height = Math.round(H * dpr); }
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = "#d9cfa9"; g.fillRect(0, 0, W, H);
    const [x0, z0] = ground(0, 0), [x1, z1] = ground(W, H), i0 = Math.floor(x0 / TILE), i1 = Math.floor(x1 / TILE), j0 = Math.floor(z0 / TILE), j1 = Math.floor(z1 / TILE), cells = [];
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) cells.push([i, j, Math.hypot((i + .5) * TILE - mid.x, (j + .5) * TILE - mid.z)]);
    cells.sort((a, b) => a[2] - b[2]);
    const got = cells.filter(([i, j]) => { const c = picture(i, j); if (c) { const [x, y] = at(i * TILE, j * TILE); g.drawImage(c, x, y, TILE * k + .6, TILE * k + .6); } return c; });
    const line = (pts, w, c) => { g.beginPath(); pts.forEach((p, n) => g[n ? "lineTo" : "moveTo"](...at(p[0], p[1]))); g.lineWidth = w; g.strokeStyle = c; g.stroke(); };
    g.lineJoin = g.lineCap = "round";
    const ways = new Set([...home.ways, ...got.flatMap(([i, j]) => [...roadsOf(i, j)])]);
    for (const r of ways) line(r.pts, Math.max(3, 6 * k + 1.6), INK + "88"); for (const r of ways) line(r.pts, Math.max(1.6, 6 * k), ROAD);
    g.fillStyle = INK + "bb"; for (const s of home.sites) { const [x, y] = at(s.x - s.w / 2, s.z - s.d / 2); g.fillRect(x, y, Math.max(1.5, s.w * k), Math.max(1.5, s.d * k)); }
    for (const p of land.placesIn(x0, z0, x1, z1)) {
      if (p.kind === "lake") { if (finds.has(p)) text(nameOf(p), ...at(p.x, p.z), 12, "#3d6478", "italic"); continue; }
      const [x, y] = at(p.x, p.z), known = finds.has(p); symbol(p, x, y, known); marks.push({ p, x, y });
      if (known || finds.knows(p)) text(nameOf(p), x, y + 20, p.kind === "hamlet" ? 11 : 13, INK, known ? "" : "italic"); else if (hover?.p === p) text(p.monument ? "A monument, not yet found" : `A ${p.kind}, not yet found`, x, y + 20, 12, INK, "italic");
    }
    if (finds.goal) { g.beginPath(); g.arc(...at(finds.goal.x, finds.goal.z), 13, 0, 7); g.strokeStyle = GOLD; g.lineWidth = 2.5; g.stroke(); }
    { const [x, y] = at(0, 0); marks.push({ p: null, x, y }); text(home.name, x, y - 8, 15, hover && hover.p === null ? RED : INK, "bold"); }
    const e = eye(), [x, y] = at(e.x, e.z); g.save(); g.translate(x, y); g.rotate(-e.yaw); g.beginPath(); g.moveTo(0, -11); g.lineTo(7, 8); g.lineTo(0, 4); g.lineTo(-7, 8); g.closePath(); g.fillStyle = GOLD; g.strokeStyle = "#fff"; g.lineWidth = 1.6; g.fill(); g.stroke(); g.restore();
    const m = [100, 250, 500, 1000, 2000].find((v) => v * k > 60) ?? 5000; g.fillStyle = INK; g.fillRect(18, H - 20, m * k, 2.5); text(m >= 1000 ? `${m / 1000} km` : `${m} m`, 18 + m * k / 2, H - 26, 12);
  }

  const under = (e) => { const r = canvas.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; return marks.map((m) => ({ ...m, d: Math.hypot(m.x - x, m.y - y) })).filter((m) => m.d < HIT).sort((a, b) => a.d - b.d)[0] ?? null; };
  const say = () => { foot.textContent = !hover ? `${finds.count()} place${finds.count() === 1 ? "" : "s"} found \u00b7 drag to move, wheel to zoom, 1 or Esc to close` : hover.p === null || finds.has(hover.p) ? `Click to travel to ${hover.p ? nameOf(hover.p) : home.name}` : "Click to be led there"; };
  canvas.addEventListener("pointerdown", (e) => { drag = { x: e.clientX, y: e.clientY, mid: { ...mid }, far: false }; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointermove", (e) => {
    if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.far ||= Math.hypot(dx, dy) > 4; if (drag.far) { mid = { x: drag.mid.x - dx / k, z: drag.mid.z - dy / k }; dirty = true; } return; }
    const h = under(e); if (h?.p !== hover?.p || !h !== !hover) { hover = h; dirty = true; canvas.style.cursor = h ? "pointer" : "grab"; say(); }
  });
  canvas.addEventListener("pointerup", (e) => {
    const far = drag?.far, h = under(e); drag = null; if (far || !h) return;
    if (h.p === null || finds.has(h.p)) { atlas.toggle(); travel(h.p); } else { finds.goal = finds.goal === h.p ? null : h.p; dirty = true; }
  });
  canvas.addEventListener("wheel", (e) => {
    e.preventDefault(); const r = canvas.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top, [x, z] = ground(px, py);
    k = Math.max(ZOOM.least, Math.min(ZOOM.most, k * Math.exp(-e.deltaY * .0012))); mid = { x: x - (px - W / 2) / k, z: z - (py - H / 2) / k }; dirty = true;
  }, { passive: false });
  addEventListener("resize", () => { dirty = true; });

  const atlas = {
    open: false,
    toggle(on = !atlas.open) {
      atlas.open = on; box.style.display = on ? "block" : "none"; if (!on) return;
      const e = eye(); mid = { x: e.x, z: e.z }; hover = null; dirty = true; say();
    },
    update() {
      if (atlas.open && dirty) draw();
      const p = finds.goal; lead.style.display = p && !atlas.open ? "block" : "none"; if (!p || atlas.open) return;
      const e = eye(), dx = p.x - e.x, dz = p.z - e.z, a = Math.atan2(dx, -dz) + e.yaw;   // (0: straight ahead)
      lead.firstElementChild.style.transform = `rotate(${a}rad)`; lead.lastElementChild.textContent = `${Math.max(0, Math.round((Math.hypot(dx, dz) - Math.max(p.hx, p.hz)) / 10) * 10)} m`;
    },
  };
  return atlas;
}
