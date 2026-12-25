// MINT MARKET -- the page: build palette, panels (staff, stock, goals, report, help), inspector, input, loop, save.
import { TILE as T, FIXTURES, FACINGS, PRODUCTS, PROD, CATS, ROLES, GOALS, PIC, SHOPPER_PICS } from "./data.js";
import { Game } from "./sim.js";
import { Painter, preload } from "./draw.js";
import { W, H } from "./world.js";

const SAVE = "mintmarket-save-v2";
const $ = (id) => document.getElementById(id);
const money = (v) => "¤" + Math.round(v).toLocaleString("en");
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const icon = (id, cls = "") => `<img src="${PIC(id)}" alt="" class="${cls}">`;

let g = new Game();
try { const s = localStorage.getItem(SAVE); if (s) g.load(s); else g.newGame(); } catch (e) { console.warn("save unreadable, new game", e); g = new Game(); g.newGame(); }
const view = $("view");
const pt = new Painter(view, g);
let speed = 1, tool = null, panel = null;
preload([...Object.values(FIXTURES).map((f) => f.pic), ...SHOPPER_PICS, ...Object.values(ROLES).flatMap((r) => r.pics), ...PRODUCTS.map((p) => p.pic)]);

// ---- build palette ---------------------------------------------------------------------------------------------
const side = $("side");
const groups = {};
for (const f of Object.values(FIXTURES)) (groups[f.group] ||= []).push(f);
function palette() {
  let h = `<button class="tool${tool == null ? " on" : ""}" data-tool=""><img src="${PIC("objects/shop/shopping-list")}" alt=""><span>Select / inspect</span></button>`;
  for (const [name, list] of Object.entries(groups)) {
    h += `<h3>${name}</h3>`;
    for (const f of list) h += `<button class="tool${tool === f.key ? " on" : ""}${g.money < f.cost ? " poor" : ""}" data-tool="${f.key}" title="${esc(f.note || "")}">${icon(f.pic)}<span>${f.name}</span><small>${money(f.cost)}${f.build ? " ⚒" : ""}</small></button>`;
    if (name === "Building") {
      h += `<button class="tool${tool === "floor" ? " on" : ""}" data-tool="floor" title="drag a rectangle next to the shop; builders lay it">${icon("objects/tools/trowel")}<span>New floor</span><small>¤60/m² ⚒</small></button>`;
      h += `<button class="tool${tool === "demolish" ? " on" : ""}" data-tool="demolish" title="click a fixture: small things go at once (half back), big ones are taken down by builders">${icon("objects/tools/sledgehammer")}<span>Demolish</span><small></small></button>`;
    }
  }
  side.innerHTML = h;
}
side.addEventListener("click", (e) => {
  const b = e.target.closest("[data-tool]"); if (!b) return;
  tool = b.dataset.tool || null; pt.sel = null; closePanel(); palette(); hint();
});

// ---- top bar ---------------------------------------------------------------------------------------------------
for (const b of document.querySelectorAll("[data-speed]")) b.onclick = () => setSpeed(+b.dataset.speed);
function setSpeed(s) { speed = s; for (const b of document.querySelectorAll("[data-speed]")) b.classList.toggle("on", +b.dataset.speed === s); }
setSpeed(1);
$("price").value = String(g.priceLevel);
$("price").onchange = (e) => { g.priceLevel = +e.target.value; };
for (const b of document.querySelectorAll("[data-panel]")) b.onclick = () => (panel === b.dataset.panel ? closePanel() : openPanel(b.dataset.panel));

function topbar() {
  $("money").textContent = money(g.money);
  $("money").className = g.money < 0 ? "neg" : "";
  $("clock").textContent = `Day ${g.day} · ${g.clock()} ${g.open() ? "open" : "closed"}`;
  const st = Math.max(0, Math.min(5, g.rep / 20));
  $("stars").textContent = "★".repeat(Math.round(st)) + "☆".repeat(5 - Math.round(st));
  $("stars").title = `reputation ${g.rep.toFixed(0)} / 100`;
  $("people").textContent = `${g.people.filter((p) => p.type === "shopper").length} shoppers`;
}
function hint() {
  const h = $("hint");
  const k = tool && FIXTURES[tool];
  h.textContent = tool === "floor" ? "Drag a rectangle beside the shop. Builders lay new floor." :
    tool === "demolish" ? "Click a fixture to remove it, or bare floor at the shop's edge to give it back." :
    k ? `${k.name}: ${k.note ? k.note + ". " : ""}It opens to the south; keep the tile in front free. Right-click or Esc to stop.` :
    "Click a fixture or a person to inspect. Drag with the right mouse button to move, wheel to zoom.";
}

// ---- panels ----------------------------------------------------------------------------------------------------
const pe = $("panel");
function openPanel(name) { panel = name; pe.classList.add("show"); renderPanel(true); }
function closePanel() { panel = null; pe.classList.remove("show"); }
let lastPanelHtml = "";
function renderPanel(force = false) {
  if (!panel) return;
  if (!force && document.activeElement && pe.contains(document.activeElement) && document.activeElement.tagName === "SELECT") return;
  let h = "";
  if (panel === "staff") h = staffPanel();
  else if (panel === "stock") h = stockPanel();
  else if (panel === "goals") h = goalsPanel();
  else if (panel === "report") h = reportHtml(g.lastReport) || `<h2>Report<button class="x" data-close>×</button></h2><p class="note">The first report comes at the end of day ${g.day}.</p>${todayHtml()}`;
  else if (panel === "help") h = helpPanel();
  else if (panel === "inspect") h = inspectPanel();
  if (h !== lastPanelHtml || force) { pe.innerHTML = h; lastPanelHtml = h; }
}
pe.addEventListener("click", (e) => {
  const t = e.target.closest("button"); if (!t) return;
  if (t.dataset.close != null) { closePanel(); pt.sel = null; return; }
  if (t.dataset.hire) { g.hire(t.dataset.hire); }
  if (t.dataset.fire) { g.fire(t.dataset.fire); }
  if (t.dataset.order) { const r = g.order(t.dataset.order, 20); if (r) g.toast(r); }
  if (t.dataset.reorder != null) { g.reorder(false); g.toast("Ordered stock for every shelf."); }
  if (t.dataset.demolish) { const f = g.world.fixtures.get(+t.dataset.demolish); if (f) { const r = g.demolish(f); if (r) g.toast(r); else { pt.sel = null; closePanel(); } } }
  const sf = pt.sel?.f;
  if (sf && t.dataset.fc != null) { const i = +t.dataset.fc; fsel.set.has(i) ? fsel.set.delete(i) : fsel.set.add(i); }
  if (sf && t.dataset.fcb != null) { FACINGS[FIXTURES[sf.key].layout].forEach((c, i) => { if (c.b === +t.dataset.fcb) fsel.set.add(i); }); }
  if (sf && t.dataset.fca != null) sf.slots.forEach((_, i) => fsel.set.add(i));
  if (sf && t.dataset.fcn != null) fsel.set.clear();
  if (sf && t.dataset.put) { if (!fsel.set.size) g.toast("Select facings first (click them on the picture)."); else putOn(sf, t.dataset.put); }
  if (t.dataset.newgame != null) { if (confirm("Start a new shop? The current one is lost.")) { localStorage.removeItem(SAVE); location.reload(); } return; }
  renderPanel(true);
});
pe.addEventListener("change", (e) => {
  const s = e.target;
  if (s.dataset.pcat != null) pickCat = s.value;
  if (s.dataset.auto != null) g.autoOrder = s.checked;
  renderPanel(true);
});

function staffPanel() {
  let wages = 0;
  let h = `<h2>Staff<button class="x" data-close>×</button></h2><table>`;
  for (const [k, r] of Object.entries(ROLES)) {
    const n = g.staffCount[k] || 0; wages += n * r.wage;
    h += `<tr><td>${icon(r.pics[0])}</td><td><b>${r.name}</b><div class="note">${r.about} · ${money(r.wage)}/h</div></td><td class="n">${n}</td><td><button data-fire="${k}" ${n ? "" : "disabled"}>−</button> <button data-hire="${k}">+</button></td></tr>`;
  }
  return h + `</table><p class="note">Wages ${money(wages)} an open hour. Staff tire in the afternoon and rest at staff lockers.</p>`;
}
function stockPanel() {
  const cap = g.roomCap(), used = g.roomUsed();
  let h = `<h2>Stock room<button class="x" data-close>×</button></h2>
    <div class="meter"><i style="width:${cap ? Math.min(100, used / cap * 100) : 0}%"></i></div>
    <p class="note">${used} / ${cap} units (stock pallets hold 160 each). Deliveries come about an hour after ordering.</p>
    <p><label><input type="checkbox" data-auto ${g.autoOrder ? "checked" : ""}> automatic reordering</label>
    <span class="note">${g.canAutoOrder() ? " every hour, by what sells, 10 % cheaper (office clerk)" : " at opening and at 14:00; an office clerk at an office desk makes it hourly and cheaper"}</span></p>
    <p><button class="main" data-reorder>Order for every shelf</button></p><table>`;
  const shown = g.displayed().sort((a, b) => PROD[a].cat.localeCompare(PROD[b].cat) || PROD[a].name.localeCompare(PROD[b].name));
  let onShelf = {};
  for (const f of g.world.fixtures.values()) for (const s of f.slots) if (s.prod) onShelf[s.prod] = (onShelf[s.prod] || 0) + s.n;
  h += `<tr><td></td><td class="note">product</td><td class="n note">sold</td><td class="n note">shelf</td><td class="n note">room</td><td class="n note">due</td><td></td></tr>`;
  for (const id of shown) {
    const p = PROD[id];
    h += `<tr><td>${icon(p.pic)}</td><td>${p.name}<div class="note">${money(p.cost * 20)} / 20</div></td><td class="n">${(g.stats.day.sold[id] || 0)}<div class="note">${g.lastSold?.[id] ? "y " + g.lastSold[id] : ""}</div></td><td class="n">${onShelf[id] || 0}</td><td class="n">${g.stock[id] || 0}</td><td class="n">${g.onOrder(id) || ""}</td><td><button data-order="${id}">+20</button></td></tr>`;
  }
  return h + `</table><p class="note">Counters and kiosks make their own goods; they are paid per sale.</p>`;
}
function goalsPanel() {
  let h = `<h2>Goals<button class="x" data-close>×</button></h2><ul class="list">`;
  for (const q of GOALS) h += `<li class="${g.goalsDone[q.id] ? "got" : ""}">${g.goalsDone[q.id] ? "✔" : "○"} ${q.text}${q.reward ? ` <small>(+${money(q.reward)})</small>` : ""}</li>`;
  return h + `</ul><p><button data-newgame>New game</button></p>`;
}
function helpPanel() {
  return `<h2>${icon("objects/shop/info-desk")}How to play<button class="x" data-close>×</button></h2>
  <p>Build a supermarket and keep its shoppers happy. Fixtures face south: shoppers and staff use the tile in front.</p>
  <ul>
  <li><b>Shelves, chillers, freezers, produce stands</b> hold three or two products each (click one to choose). <b>Shelf stackers</b> refill them from the <b>stock pallets</b>; order stock in the Stock panel.</li>
  <li><b>Counters</b> (bakery, meat, fish, cheese) and <b>kiosks</b> (papers, coffee, flowers) need their own staff: baker, butcher, fishmonger, vendor, barista, florist.</li>
  <li>Shoppers pay at <b>checkouts</b> (a cashier each) or <b>self-checkouts</b>. Long queues and missing goods cost stars.</li>
  <li><b>Cleaners</b> mop the dirt shoppers bring in and the odd broken jar. A <b>security guard</b> stops shoplifters.</li>
  <li>Counters, kiosks, chillers, doors and <b>new floor</b> are built by <b>construction workers</b>: hire at least one.</li>
  <li>An <b>information desk</b> calms shoppers who miss something. An <b>office clerk</b> at an office desk reorders by itself; a <b>store manager</b> there speeds everyone up.</li>
  </ul>
  <p class="note">Keys: space pause, 1–4 speed, arrows/WASD move, +/− zoom, Esc stop building. The shop saves itself every evening.</p>`;
}
function todayHtml() {
  const d = g.stats.day;
  return `<table><tr><td>Shoppers served today</td><td class="n">${d.served}</td></tr><tr><td>Sales so far</td><td class="n">${money(d.revenue)}</td></tr><tr><td>Left without paying for their goods</td><td class="n">${d.lost}</td></tr></table>`;
}
function reportHtml(r, modal = false) {
  if (!r) return "";
  const row = (a, v, cls = "") => `<tr><td>${a}</td><td class="n ${cls}">${v}</td></tr>`;
  return `<h2>${icon("objects/money-trade/receipt")}Day ${r.day}${modal ? "" : `<button class="x" data-close>×</button>`}</h2><table>
    ${row("Shoppers served", `${r.served} of ${r.visitors}`)}${row("Gave up in a queue / no checkout", r.lost, r.lost ? "neg" : "")}
    ${row("Average satisfaction", r.sat.toFixed(0) + " %")}${row("Reputation", "★".repeat(Math.round(r.rep / 20)) + ` (${r.rep.toFixed(0)})`)}
    ${row("Sales", money(r.revenue), "pos")}${row("Goods bought", "−" + money(r.goods))}${row("Wages", "−" + money(r.wages))}
    ${row("Running costs", "−" + money(r.running))}${row("Building", "−" + money(r.build))}${row("Stolen", money(r.stolen), r.stolen ? "neg" : "")}${row("Shoplifters stopped", r.caught)}
    ${row("<b>Result</b>", `<b>${money(r.profit)}</b>`, r.profit >= 0 ? "pos" : "neg")}</table>
    ${r.missing.length ? `<p class="note">Most missed: ${r.missing.map(([n, k, why]) => `${esc(n)} (${k}${why ? ", " + esc(why) : ""})`).join(", ")}</p>` : ""}`;
}

// ---- the planogram: every facing of a shelf, chiller, freezer or stand gets its own product ------------------
const ROWS = { boards: ["top board", "middle board", "bottom board"], crates: ["upper crates", "lower crates"], heap: ["the freezer"], egg: ["the stand"], bins: ["the bins"] };
let fsel = { fid: -1, set: new Set() }, pickCat = null;
function planogram(f, d) {
  if (fsel.fid !== f.id) { fsel = { fid: f.id, set: new Set() }; pickCat = d.cats[0]; }
  const P = 300, k = P / 256, facings = FACINGS[d.layout];
  let h = `<div class="plano" style="width:${P}px;height:${P}px">${icon(d.pic)}`;
  facings.forEach((c, i) => {
    const s = f.slots[i], sz = c.s || 64, sel = fsel.set.has(i);
    const fill = s.prod ? Math.round(s.n / d.cap * 100) : 0;
    h += `<button class="fc${sel ? " sel" : ""}" data-fc="${i}" title="${s.prod ? esc(PROD[s.prod].name) + ` · ${s.n}/${d.cap}` : "empty"}" style="left:${(c.x - sz / 2) * k}px;top:${(c.y - sz) * k}px;width:${sz * k}px;height:${sz * k}px">${s.prod ? icon(PROD[s.prod].pic) : ""}<i style="width:${fill}%"></i></button>`;
  });
  h += `</div><p class="note">Click facings to select them, then click a product to put it there. Old goods go back to the stock room.</p><p>`;
  const rows = [...new Set(facings.map((c) => c.b))];
  if (rows.length > 1) for (const b of rows) h += `<button data-fcb="${b}">${ROWS[d.layout][b]}</button> `;
  h += `<button data-fca>all</button> <button data-fcn>none</button> <b>${fsel.set.size}</b> selected</p>`;
  h += `<p><select data-pcat>${d.cats.map((c) => `<option value="${c}" ${c === pickCat ? "selected" : ""}>${CATS[c].name}</option>`).join("")}</select></p><div class="picker">`;
  for (const p of PRODUCTS.filter((q) => q.cat === pickCat)) h += `<button data-put="${p.id}" title="${esc(p.name)} · ${money(p.price * g.priceLevel)}${g.stock[p.id] ? ` · ${g.stock[p.id]} in the stock room` : ""}">${icon(p.pic)}<span>${esc(p.name)}</span></button>`;
  h += `</div>`;
  // what is on it
  const sum = {};
  f.slots.forEach((s) => { if (s.prod) { const e = sum[s.prod] ||= { n: 0, cap: 0, faces: 0 }; e.n += s.n; e.cap += d.cap; e.faces++; } });
  h += `<table>`;
  for (const [id, e] of Object.entries(sum)) h += `<tr><td>${icon(PROD[id].pic)}</td><td>${esc(PROD[id].name)}<div class="meter"><i style="width:${e.n / e.cap * 100}%"></i></div></td><td class="n">${e.faces}×</td><td class="n">${e.n}/${e.cap}</td></tr>`;
  return h + `</table>`;
}
function putOn(f, prod) {
  for (const i of fsel.set) {
    const s = f.slots[i];
    if (s.prod === prod) continue;
    if (s.prod && s.n) g.stock[s.prod] = (g.stock[s.prod] || 0) + s.n;
    s.prod = prod; s.n = 0;
  }
  g.stockUp(f);
}

function inspectPanel() {
  const s = pt.sel; if (!s) return "";
  if (s.f) {
    const f = s.f, d = FIXTURES[f.key];
    if (!g.world.fixtures.has(f.id)) { pt.sel = null; closePanel(); return ""; }
    let h = `<h2>${icon(d.pic)}${d.name}<button class="x" data-close>×</button></h2>`;
    if (!f.built) { const j = g.world.jobs.find((x) => x.fx === f.id); h += `<p>Building site: ${j ? Math.round(j.done / j.work * 100) : 0} % · ${j?.workers.size || 0} builder(s) at work.</p>`; }
    if (d.note) h += `<p class="note">${esc(d.note)}</p>`;
    if (d.kind === "stock") h += planogram(f, d);
    if (d.role) {
      const p = f.staff && g.person(f.staff);
      h += `<p>${p && p.state === "post" ? `Staffed by a ${ROLES[p.role].name.toLowerCase()}.` : p ? `A ${ROLES[p.role].name.toLowerCase()} is on the way.` : `<span class="neg">Nobody here: hire a ${ROLES[d.role].name.toLowerCase()} (Staff).</span>`}</p>`;
    }
    if (d.kind === "counter" || d.kind === "kiosk") h += `<p class="note">Sells: ${PRODUCTS.filter((p) => d.cats.includes(p.cat)).map((p) => p.name).join(", ")}.</p>`;
    if (f.queue.length) h += `<p>${f.queue.length} waiting.</p>`;
    if (d.kind === "store") h += `<p class="note">Stock room: ${g.roomUsed()} / ${g.roomCap()} units over all pallets.</p>`;
    h += `<p><button data-demolish="${f.id}">${f.built ? (d.build ? "Take down (builders)" : "Remove") : "Cancel site"}</button></p>`;
    return h;
  }
  const p = s.p;
  if (!g.people.includes(p)) { pt.sel = null; closePanel(); return ""; }
  if (p.type === "shopper") {
    let h = `<h2>${icon(p.pic)}Shopper<button class="x" data-close>×</button></h2>
      <p>Mood: ${p.sat >= 75 ? "happy" : p.sat >= 50 ? "fine" : p.sat >= 30 ? "grumpy" : "cross"} (${Math.round(p.sat)})${p.wait != null ? ` · waiting ${Math.round(p.wait)} min` : ""}${p.cart ? ` · has a ${p.cart === "trolleys" ? "trolley" : "basket"}` : ""}</p><ul class="list">`;
    for (const e of p.list) h += `<li class="${e.st === "got" ? "got" : e.st === "miss" || e.st === "skip" ? "miss" : ""}">${icon(PROD[e.prod].pic)} ${PROD[e.prod].name}${e.st === "miss" ? " – not found" : e.st === "skip" ? " – no room" : ""}</li>`;
    return h + `</ul>${p.spent ? `<p>Spent ${money(p.spent)}.</p>` : ""}`;
  }
  if (p.type === "driver") return `<h2>${icon(p.pic)}Delivery<button class="x" data-close>×</button></h2><p>Bringing ${p.load ? p.load.reduce((a, o) => a + o.n, 0) : 0} units to the stock pallets.</p>`;
  const r = ROLES[p.role];
  const what = { post: "at work", topost: "going to work", idle: "has nothing to do", fetch: "fetching stock", stock: "filling a shelf", clean: "mopping", tobuild: "going to a site", build: "building", torest: "on a break", rest: "on a break", leave: "going home" }[p.state] || p.state;
  return `<h2>${icon(p.pic)}${r.name}<button class="x" data-close>×</button></h2><p>${what}</p><p>Energy</p><div class="meter"><i style="width:${p.energy}%"></i></div><p class="note">${r.about} · ${money(r.wage)}/h</p>`;
}

// ---- modal: end of day -----------------------------------------------------------------------------------------
function showReport() {
  if (g.report.bankrupt) {
    $("card").innerHTML = reportHtml(g.report, true) + `<p class="neg"><b>The bank has closed the shop: more than ¤3,000 in debt.</b></p><button id="next">Start again</button>`;
    $("modal").classList.add("show");
    $("next").onclick = () => { localStorage.removeItem(SAVE); location.reload(); };
    return;
  }
  $("card").innerHTML = reportHtml(g.report, true) + `${g.money < 0 ? `<p class="neg">You are in debt: the bank closes the shop below −¤3,000.</p>` : ""}<button id="next">Open day ${g.day + 1}</button>`;
  $("modal").classList.add("show");
  $("next").onclick = () => { g.lastReport = g.report; g.nextDay(); $("modal").classList.remove("show"); save(); };
}
function save() { try { localStorage.setItem(SAVE, g.save()); } catch (e) { console.warn("save failed", e); } }
addEventListener("beforeunload", save);

// ---- input -----------------------------------------------------------------------------------------------------
let panning = null, mouse = null;
const tileAt = (e) => { const r = view.getBoundingClientRect(); const [x, y] = pt.toWorld(e.clientX - r.left, e.clientY - r.top); return [x / T, y / T]; };
view.addEventListener("contextmenu", (e) => e.preventDefault());
view.addEventListener("pointerdown", (e) => {
  view.setPointerCapture(e.pointerId);
  if (e.button === 2 || e.button === 1) { panning = { x: e.clientX, y: e.clientY, cx: pt.cam.x, cy: pt.cam.y, moved: false }; return; }
  const [fx, fy] = tileAt(e), x = Math.floor(fx), y = Math.floor(fy);
  if (tool === "floor") { pt.drag = { x0: x, y0: y, x1: x, y1: y }; return; }
  if (tool === "demolish") {
    const f = g.world.fixtureAt(x, y) || [...g.world.fixtures.values()].find((q) => FIXTURES[q.key].kind === "door" && y === q.y && x >= q.x && x < q.x + q.w);
    const r = f ? g.demolish(f) : g.removeFloor(x, y);
    if (r) g.toast(r);
    return;
  }
  if (tool && FIXTURES[tool]) {
    const d = FIXTURES[tool], px = Math.round(fx - d.w / 2);
    const r = g.place(tool, px, y);
    if (r) g.toast(r); else palette();
    return;
  }
  // select: a person under the pointer first, then a fixture (its picture reaches one tile up)
  const here = g.world.fixtureAt(x, y);
  if (here) { pt.sel = { f: here }; openPanel("inspect"); return; }
  let best = null, bd = 0.6;
  for (const p of g.people) { const d = Math.hypot(p.x + 0.5 - fx, p.y + 0.1 - fy); if (d < bd) { bd = d; best = p; } }
  if (best) { pt.sel = { p: best }; openPanel("inspect"); return; }
  const f = g.world.fixtureAt(x, y + 1);
  if (f) { pt.sel = { f }; openPanel("inspect"); return; }
  pt.sel = null; if (panel === "inspect") closePanel();
});
view.addEventListener("pointermove", (e) => {
  mouse = e;
  if (panning) { const dx = e.clientX - panning.x, dy = e.clientY - panning.y; if (Math.abs(dx) + Math.abs(dy) > 4) panning.moved = true; pt.cam.x = panning.cx - dx / pt.cam.z; pt.cam.y = panning.cy - dy / pt.cam.z; clampCam(); return; }
  const [fx, fy] = tileAt(e), x = Math.floor(fx), y = Math.floor(fy);
  if (pt.drag) { pt.drag.x1 = x; pt.drag.y1 = y; return; }
  if (tool && FIXTURES[tool]) { const d = FIXTURES[tool], px = Math.round(fx - d.w / 2); pt.hover = { key: tool, x: px, y, ok: !g.world.canPlace(tool, px, y) && g.money >= d.cost }; }
  else pt.hover = { tile: true, x, y };
});
view.addEventListener("pointerup", (e) => {
  if (panning) { const m = panning.moved; panning = null; if (!m && e.button === 2) { tool = null; pt.hover = null; palette(); hint(); } return; }
  if (pt.drag) {
    const d = pt.drag; pt.drag = null;
    const tiles = [];
    for (let y = Math.min(d.y0, d.y1); y <= Math.max(d.y0, d.y1); y++) for (let x = Math.min(d.x0, d.x1); x <= Math.max(d.x0, d.x1); x++) if (g.world.inside(x, y)) tiles.push(g.world.idx(x, y));
    const r = g.addFloor(tiles); if (r) g.toast(r); else palette();
  }
});
view.addEventListener("wheel", (e) => {
  e.preventDefault();
  const r = view.getBoundingClientRect(), sx = e.clientX - r.left, sy = e.clientY - r.top;
  const [wx, wy] = pt.toWorld(sx, sy);
  pt.cam.z = Math.max(0.35, Math.min(2.2, pt.cam.z * Math.exp(-e.deltaY * 0.0015)));
  pt.cam.x = wx - sx / pt.cam.z; pt.cam.y = wy - sy / pt.cam.z; clampCam();
}, { passive: false });
function clampCam() {
  const r = view.getBoundingClientRect(), vw = r.width / pt.cam.z, vh = r.height / pt.cam.z;
  pt.cam.x = Math.max(-vw * 0.5, Math.min(W * T - vw * 0.5, pt.cam.x));
  pt.cam.y = Math.max(-vh * 0.5, Math.min(H * T - vh * 0.5, pt.cam.y));
}
const keys = new Set();
addEventListener("keydown", (e) => {
  if (e.target.tagName === "SELECT" || e.target.tagName === "INPUT") return;
  keys.add(e.key.toLowerCase());
  if (e.key === " ") { e.preventDefault(); setSpeed(speed ? 0 : 1); }
  if (e.key >= "1" && e.key <= "4") setSpeed([1, 2, 4, 8][+e.key - 1]);
  if (e.key === "Escape") { tool = null; pt.hover = null; pt.drag = null; pt.sel = null; closePanel(); palette(); hint(); }
  if (e.key === "+" || e.key === "=") pt.cam.z = Math.min(2.2, pt.cam.z * 1.15);
  if (e.key === "-") pt.cam.z = Math.max(0.35, pt.cam.z / 1.15);
});
addEventListener("keyup", (e) => keys.delete(e.key.toLowerCase()));

// ---- loop ------------------------------------------------------------------------------------------------------
addEventListener("resize", () => { pt.resize(); clampCam(); });
pt.resize();
// frame the shop
{ const r = view.getBoundingClientRect(); pt.cam.z = Math.max(0.45, Math.min(1.1, r.width / (19 * T), r.height / (13 * T))); pt.cam.x = 17 * T - r.width / pt.cam.z / 2; pt.cam.y = 16.5 * T - r.height / pt.cam.z / 2; }
palette(); hint();
let last = performance.now(), uiT = 0, reportShown = false;
function loop(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now;
  const pan = 600 * dt / pt.cam.z;
  if (keys.has("arrowleft") || keys.has("a")) pt.cam.x -= pan;
  if (keys.has("arrowright") || keys.has("d")) pt.cam.x += pan;
  if (keys.has("arrowup") || keys.has("w")) pt.cam.y -= pan;
  if (keys.has("arrowdown") || keys.has("s")) pt.cam.y += pan;
  if (keys.size) clampCam();
  g.tick(dt * speed * 3);
  for (const p of g.people) if (p.thoughtT > 0) p.thoughtT -= dt * Math.max(1, speed);
  pt.frame(dt);
  if (g.report && !reportShown) { reportShown = true; save(); showReport(); }
  if (!g.report) reportShown = false;
  uiT += dt;
  if (uiT > 0.25) {
    uiT = 0; topbar(); renderPanel();
    const box = $("toasts"), now2 = performance.now();
    g.messages = g.messages.filter((m) => now2 - m.t < 5000);
    box.innerHTML = g.messages.map((m) => `<div>${esc(m.text)}</div>`).join("");
    if (tool) for (const b of side.querySelectorAll(".tool[data-tool]")) { const f = FIXTURES[b.dataset.tool]; if (f) b.classList.toggle("poor", g.money < f.cost); }
  }
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
window.mintMarket = { game: g, painter: pt, setSpeed };   // for tests and the curious
