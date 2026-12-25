// MINT MARKET -- the simulation: clock, money, shoppers, staff, deliveries, building sites, dirt, reputation.
// Time is in game minutes; the shop opens 08:00-20:00. People walk on tile centres (x, y floats).
import { FIXTURES, FACINGS, PRODUCTS, PROD, CATS, ROLES, SHOPPER_PICS, DRIVER_PIC, GOALS } from "./data.js";
import { World, W, H, STREET, FLOOR, OUT } from "./world.js";

const OPEN = 8 * 60, CLOSE = 20 * 60, DAY_START = 7 * 60 + 30, DAY_END = 21 * 60;
const BOX = "objects/containers/cardboard-box", CAGE = "objects/shop/roll-cage";
const rnd = Math.random, pick = (a) => a[(rnd() * a.length) | 0];
const dist = (ax, ay, bx, by) => Math.abs(ax - bx) + Math.abs(ay - by);
const kindOf = (f) => FIXTURES[f.key].kind;
const SERVED = new Set(["counter", "kiosk", "info", "office", "checkout"]);

export class Game {
  constructor() {
    this.world = new World();
    this.people = [];
    this.nextPid = 1;
    this.money = 16000;
    this.day = 1;
    this.t = DAY_START;
    this.rep = 50;
    this.priceLevel = 1;
    this.stock = {};          // stock room: prod -> units
    this.orders = [];         // {prod, n, due}
    this.staffCount = {};     // role -> hired
    this.goalsDone = {};
    this.messages = [];       // toasts {text, t}
    this.log = [];            // the day's notable events
    this.stats = { servedTotal: 0, day: this.blankDay() };
    this.lastReport = null;
    this.autoOrder = true;
    this.paused = false;
  }
  blankDay() { return { served: 0, lost: 0, sat: 0, revenue: 0, goods: 0, wages: 0, running: 0, build: 0, stolen: 0, caught: 0, missing: {}, visitors: 0, sold: {} }; }

  // ---- set-up -------------------------------------------------------------------------------------------------
  newGame() {
    const w = this.world;
    w.startLayout();
    const y0 = STREET - 9;
    w.add("door", 16, STREET - 1);
    w.add("shelf", 10, y0 + 1); w.add("shelf", 12, y0 + 1);
    w.add("shelf", 10, y0 + 4); w.add("shelf", 12, y0 + 4);
    w.add("produce", 15, y0 + 1); w.add("chiller", 19, y0 + 1);
    w.add("eggstand", 21, y0 + 1);
    w.add("pallet", 9, y0); w.add("pallet", 22, y0); w.add("pallet", 23, y0); w.add("pallet", 24, y0);
    w.add("checkout", 19, STREET - 3);
    w.add("baskets", 13, STREET - 2);
    w.add("plant1", 9, STREET - 1);
    this.autoFill();
    for (const f of w.fixtures.values()) for (const s of f.slots) s.n = s.prod ? FIXTURES[f.key].cap : 0;
    for (const p of this.displayed()) this.stock[p] = Math.min(24, this.shelfCap(p));
    for (const r of ["cashier", "stacker", "stacker", "cleaner"]) this.hire(r);
    this.toast("Welcome to Mint Market. Hire a construction worker before building counters, kiosks or new floor.");
  }

  // give empty slots of stock fixtures products not yet on display (fixture's categories in order)
  autoFill(f = null) {
    const shown = new Set(this.displayed());
    for (const fx of f ? [f] : this.world.fixtures.values()) {
      const d = FIXTURES[fx.key];
      if (d.kind !== "stock") continue;
      const cats = fx.cats || d.cats;
      // facings come in groups (two or three side by side carry the same product, like a real shelf)
      const facings = FACINGS[d.layout], groups = new Map();
      fx.slots.forEach((s, i) => { if (!s.prod) { const g = facings[i].g; if (!groups.has(g)) groups.set(g, []); groups.get(g).push(s); } });
      for (const list of groups.values()) {
        const count = (c) => [...shown].filter((id) => PROD[id].cat === c).length;
        const order = [...cats].sort((a, b) => count(a) / CATS[a].w - count(b) / CATS[b].w);
        let choice = null;
        for (const c of order) { choice = PRODUCTS.find((p) => p.cat === c && !shown.has(p.id)); if (choice) break; }
        choice ||= PRODUCTS.find((p) => p.cat === cats[0]);
        for (const s of list) s.prod = choice.id;
        shown.add(choice.id);
      }
    }
  }
  displayed() { const out = []; for (const f of this.world.fixtures.values()) for (const s of f.slots) if (s.prod) out.push(s.prod); return [...new Set(out)]; }
  has(key) { return [...this.world.fixtures.values()].some((f) => f.key === key && f.built); }
  staffedKind(key, role = null) {
    return [...this.world.fixtures.values()].some((f) => f.key === key && f.built && f.staff && (!role || this.person(f.staff)?.role === role) && this.person(f.staff)?.state === "post");
  }
  person(id) { return this.people.find((p) => p.id === id); }
  atPostAt(f) { return !!(f.staff && this.person(f.staff)?.state === "post"); }
  roomCap() { let n = 0; for (const f of this.world.fixtures.values()) if (f.built && FIXTURES[f.key].kind === "store") n += FIXTURES[f.key].room; return n; }
  roomUsed() { let n = 0; for (const k in this.stock) n += this.stock[k]; for (const o of this.orders) n += o.n; return n; }
  open() { return this.t >= OPEN && this.t < CLOSE; }
  clock() { const m = Math.floor(this.t); return `${String((m / 60) | 0).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`; }
  toast(text) { this.messages.push({ text, t: performance.now() }); if (this.messages.length > 3) this.messages.shift();
    if (this.messages.slice(0, -1).some((m) => m.text === text)) this.messages = this.messages.filter((m, i, a) => m.text !== text || i === a.length - 1); }

  // ---- staff --------------------------------------------------------------------------------------------------
  hire(role) {
    this.staffCount[role] = (this.staffCount[role] || 0) + 1;
    const p = this.spawn("staff", pick(ROLES[role].pics));
    p.role = role; p.energy = 100; p.state = "idle";
    return p;
  }
  fire(role) {
    const list = this.people.filter((p) => p.type === "staff" && p.role === role && !p.leaving);
    if (!list.length) return;
    const p = list.find((q) => q.state === "idle") || list[list.length - 1];
    this.release(p);
    p.leaving = true; p.state = "leave"; this.goOut(p);
    this.staffCount[role]--;
  }
  release(p) {
    if (p.post) { const f = this.world.fixtures.get(p.post); if (f && f.staff === p.id) f.staff = null; p.post = null; }
    if (p.job) { const j = this.world.jobs.find((x) => x.id === p.job); if (j) j.workers.delete(p.id); p.job = null; }
    if (p.claim) { this.claims.delete(p.claim); p.claim = null; }
    if (p.claims) { for (const k of p.claims) this.claims.delete(k); p.claims = null; }
    if (p.loads) { for (const l of p.loads) this.stock[l.prod] = (this.stock[l.prod] || 0) + l.q; p.loads = null; }
    p.carry = null;
  }
  get claims() { return this._claims || (this._claims = new Set()); }
  boost() {
    if (this._bt !== this.t) { this._bt = this.t; this._b = this.people.some((p) => p.role === "manager" && !p.leaving) && this.has("office") ? 1.15 : 1; }
    return this._b;
  }

  // ---- people -------------------------------------------------------------------------------------------------
  spawn(type, pic) {
    const side = rnd() < 0.5, x = side ? 0 : W - 1, y = STREET + (rnd() < 0.5 ? 0 : 1);
    const p = { id: this.nextPid++, type, pic, x, y, path: [], speed: 1, state: "", timer: 0, face: side ? 1 : -1, carry: null, bob: rnd() * 6 };
    this.people.push(p);
    return p;
  }
  walkTo(p, tx, ty) {
    const path = this.world.path(p.x, p.y, tx, ty);
    if (!path) return false;
    p.path = path; p.goal = [tx, ty]; p.pathV = this.world.version; p.look = null;
    return true;
  }
  goOut(p) {
    const x = rnd() < 0.5 ? 0 : W - 1, y = STREET + (rnd() < 0.5 ? 0 : 1);
    if (!this.walkTo(p, x, y)) { p.gone = true; }
    p.exiting = true;
  }
  // the tile a person uses at a fixture
  front(f, slot = 0) {
    const d = FIXTURES[f.key];
    if (d.kind === "door") return [f.x + Math.min(slot, f.w - 1), f.y];
    if (d.kind === "checkout") return [f.x + f.w - 1, f.y + 1];
    const i = d.kind === "stock" && f.w > 1 ? (FACINGS[d.layout][slot]?.x < 128 ? 0 : 1) : (f.w > 1 && SERVED.has(d.kind) ? f.w - 1 : 0);
    return [f.x + i, f.y + 1];
  }
  nearest(p, list) {
    let best = null, bd = 1e9;
    for (const f of list) { const [fx, fy] = this.front(f); const d = dist(p.x, p.y, fx, fy); if (d < bd) { bd = d; best = f; } }
    return best;
  }
  fixturesOf(kinds, built = true) { return [...this.world.fixtures.values()].filter((f) => (!built || f.built) && kinds.includes(kindOf(f))); }

  // ---- main tick ----------------------------------------------------------------------------------------------
  tick(dtm) {
    if (this.paused || this.report) return;
    while (dtm > 0) { const s = Math.min(dtm, 0.25); this.step(s); dtm -= s; }
  }
  step(dt) {
    const prevHour = Math.floor(this.t / 60);
    this.t += dt;
    const hour = Math.floor(this.t / 60);
    if (hour !== prevHour) this.hourly(hour);
    if (this.open()) this.arrivals(dt);
    for (const p of this.people) this.think(p, dt);
    this.people = this.people.filter((p) => !p.gone);
    this.deliveries();
    if (this._gt == null || Math.abs(this.t - this._gt) > 1) { this._gt = this.t; this.checkGoals(); }
    if (this.t >= CLOSE && (this.t >= DAY_END || !this.people.some((p) => p.type === "shopper" && !p.exiting))) this.endDay();
  }

  hourly(hour) {
    const day = this.stats.day;
    if (hour * 60 > OPEN && hour * 60 <= CLOSE) {
      let wages = 0;
      for (const p of this.people) if (p.type === "staff" && !p.leaving) wages += ROLES[p.role].wage;
      let run = this.world.floorCount() * 0.03;
      for (const f of this.world.fixtures.values()) if (f.built) run += FIXTURES[f.key].run;
      this.money -= wages + run; day.wages += wages; day.running += run;
      // random breakage: a jar or bottle falls in an aisle
      for (const f of this.fixturesOf(["stock"])) if (rnd() < 0.025 && f.slots.some((s) => s.n > 0)) {
        const [x, y] = this.front(f); const i = this.world.idx(x, y);
        this.world.spill[i] = 1; this.world.dirt[i] = Math.max(this.world.dirt[i], 1.2);
      }
    }
    if (this.autoOrder && (this.canAutoOrder() || hour === 8 || hour === 14)) this.reorder(true);
    if (hour * 60 > OPEN && hour * 60 < CLOSE) this.warnings();
    for (const p of this.people) if (p.type === "staff") p.energy = Math.max(0, p.energy - 9);
  }
  warnings() {
    // a nudge when something keeps going wrong
    let empty = 0;
    for (const f of this.fixturesOf(["stock"])) for (const s of f.slots) if (s.prod && s.n === 0 && this.stock[s.prod] > 0) empty++;
    if (empty >= 3) this.toast(`${empty} shelf places are empty but there is stock in the room: hire another shelf stacker.`);
    const q = this.fixturesOf(["checkout", "selfcheck"]).reduce((a, f) => a + f.queue.length, 0);
    if (q > 6) this.toast("Long queues at the tills: more checkouts or cashiers.");
    const unstaffed = [...this.world.fixtures.values()].filter((f) => f.built && FIXTURES[f.key].role && !f.staff).map((f) => FIXTURES[f.key].name);
    if (unstaffed.length) this.toast(`Nobody works at: ${[...new Set(unstaffed)].join(", ")}.`);
    if (this.world.jobs.length && !(this.staffCount.builder > 0)) this.toast("Building sites wait for a construction worker.");
  }
  canAutoOrder() { return this.staffedKind("office", "office"); }

  // shoppers per game minute
  rate() {
    const h = this.t / 60;
    const curve = h < 10 ? 0.7 : h < 13 ? 1.15 : h < 16 ? 0.85 : h < 19 ? 1.4 : 0.8;
    const cats = this.offeredCats();
    // fresh counters and kiosks with their people draw a crowd of their own
    const special = new Set(this.fixturesOf(["counter", "kiosk"]).filter((f) => this.atPostAt(f)).map((f) => f.key)).size;
    const variety = (0.55 + 0.08 * cats.size) * (1 + 0.12 * special);
    const size = Math.min(2.2, 0.5 + this.world.floorCount() / 220);
    const price = { 0.85: 1.25, 1: 1, 1.2: 0.82, 1.4: 0.62 }[this.priceLevel] || 1;
    const extras = 1 + 0.06 * this.fixturesOf(["extra"]).length;
    return 0.2 * (0.35 + this.rep / 70) * curve * variety * size * price * extras;
  }
  offeredCats() {
    if (this._oc && this._ocT === Math.floor(this.t)) return this._oc;
    const cats = new Set(this.displayed().map((id) => PROD[id].cat));
    for (const f of this.fixturesOf(["counter", "kiosk"])) if (this.atPostAt(f)) for (const c of FIXTURES[f.key].cats) cats.add(c);
    this._oc = cats; this._ocT = Math.floor(this.t);
    return cats;
  }
  arrivals(dt) {
    if (!this.world.doors().length) return;
    this._acc = (this._acc || 0) + this.rate() * dt;
    while (this._acc >= 1) { this._acc -= 1; this.newShopper(); }
  }
  newShopper() {
    const p = this.spawn("shopper", pick(SHOPPER_PICS));
    const slow = /elderly|wheelchair/.test(p.pic);
    p.speed = slow ? 0.65 : 0.85 + rnd() * 0.3;
    p.sat = 70; p.patience = 14 + rnd() * 14; p.items = []; p.spent = 0; p.cap = 4;
    p.thief = rnd() < 0.035;
    p.bottles = rnd() < 0.25;
    p.extra = rnd() < 0.15 ? pick(["atm", "vending"]) : null;
    // the shopping list: mostly what the shop carries (by popularity), now and then something it doesn't
    const n = /child/.test(p.pic) ? 1 + (rnd() * 2 | 0) : 3 + (rnd() * 10 | 0);
    const offered = this.offeredCats(), all = Object.keys(CATS);
    const draw = (keys) => { const tot = keys.reduce((a, k) => a + CATS[k].w, 0); let r = rnd() * tot; for (const k of keys) { r -= CATS[k].w; if (r <= 0) return k; } return keys[0]; };
    const shownAll = this.displayed();
    p.list = [];
    for (let i = 0; i < n; i++) {
      const cat = offered.size && rnd() < 0.82 ? draw([...offered]) : draw(all);
      const shown = shownAll.filter((id) => PROD[id].cat === cat);
      const pool = shown.length && rnd() < 0.85 ? shown : PRODUCTS.filter((q) => q.cat === cat).map((q) => q.id);
      const prod = pick(pool);
      if (!p.list.some((e) => e.prod === prod)) p.list.push({ prod, st: "todo" });
    }
    p.state = "arrive";
    this.stats.day.visitors++;
    const door = pick(this.world.doorTiles());
    if (!this.walkTo(p, door[0], door[1])) { p.gone = true; }
  }

  // ---- behaviour ----------------------------------------------------------------------------------------------
  think(p, dt) {
    if (p.wait != null) { p.wait += dt; }
    if (p.path.length) { this.move(p, dt); return; }
    if (p.timer > 0) { p.timer -= dt * (p.type === "staff" ? this.boost() * (p.energy < 25 ? 0.7 : 1) : 1); if (p.timer > 0) return; this.done(p); return; }
    if (p.exiting) { p.gone = true; return; }
    if (p.type === "shopper") this.shopper(p, dt);
    else if (p.type === "driver") this.driver(p);
    else this.staff(p, dt);
  }
  move(p, dt) {
    // the layout changed under a walker: plan again
    if (p.pathV !== this.world.version && p.goal) { const np = this.world.path(p.x, p.y, p.goal[0], p.goal[1]); p.pathV = this.world.version; if (np) p.path = np; }
    let left = dt * p.speed * (p.type === "staff" ? this.boost() : 1) * (p.energy != null && p.energy < 25 ? 0.75 : 1) * (p.carry && p.type === "driver" ? 0.8 : 1);
    while (left > 0 && p.path.length) {
      const [tx, ty] = p.path[0], dx = tx - p.x, dy = ty - p.y, d = Math.hypot(dx, dy);
      if (Math.abs(dx) > 0.01) p.face = dx > 0 ? 1 : -1;
      if (d > 0.001) { p.vx = dx / d; p.vy = dy / d; }
      p.ph = (p.ph || 0) + Math.min(d, left);   // walked distance: drives the walk cycle
      if (d <= left) {
        p.x = tx; p.y = ty; left -= d; p.path.shift();
        if (p.type === "shopper") this.footstep(p, tx, ty);
      } else { p.x += dx / d * left; p.y += dy / d * left; left = 0; }
      p.walked = (p.walked || 0) + 1;
    }
  }
  footstep(p, x, y) {
    const w = this.world, i = w.idx(x, y);
    if (w.floor[i] !== FLOOR) return;
    let add = 0.007;
    for (const f of w.fixtures.values()) if (f.key === "bin" && dist(f.x, f.y, x, y) <= 3) { add *= 0.5; break; }
    w.dirt[i] = Math.min(1.5, w.dirt[i] + add * (0.5 + rnd()));
    if (w.spill[i]) p.sat -= 3; else if (w.dirt[i] > 0.6) p.sat -= 0.4;
  }

  // shoppers ---------------------------------------------------------------------------------------------------
  shopper(p, dt) {
    const w = this.world;
    switch (p.state) {
      case "arrive": {
        p.state = "cart";
        const carts = this.fixturesOf(["carts"]);
        if (carts.length) {
          // a trolley for a long list if there is a bay, else a basket
          const want = p.list.length > 6 ? carts.find((f) => f.key === "trolleys") || this.nearest(p, carts) : this.nearest(p, carts.filter((f) => f.key === "baskets")) || this.nearest(p, carts);
          const [x, y] = this.front(want);
          if (this.walkTo(p, x, y)) { p.timer = 0.3; p.after = () => { p.cap = FIXTURES[want.key].carry; p.cart = want.key; }; return; }
        }
        return;
      }
      case "cart":
        p.state = "shop";
        if (p.bottles) {
          const m = this.nearest(p, this.fixturesOf(["extra"]).filter((f) => f.key === "bottles"));
          if (m) { const [x, y] = this.front(m); if (this.walkTo(p, x, y)) { p.timer = 1.2; p.after = () => { p.sat += 4; p.bottles = false; }; return; } }
        }
        return;
      case "shop": return this.shopNext(p);
      case "queue": return this.inQueue(p, dt);
      case "pay": return this.toCheckout(p);
      case "leave": this.leave(p); return;
    }
  }
  sources(prod) {
    const cat = PROD[prod].cat, out = [];
    for (const f of this.world.fixtures.values()) {
      if (!f.built) continue;
      const d = FIXTURES[f.key];
      if (d.kind === "stock") f.slots.forEach((q, s) => { if (q.prod === prod) out.push({ f, s }); });
      else if ((d.kind === "counter" || d.kind === "kiosk") && d.cats.includes(cat) && this.atPostAt(f)) out.push({ f, s: -1 });
    }
    return out;
  }
  shopNext(p) {
    // extras first when passing (cash machine, vending)
    if (p.extra) {
      const m = this.nearest(p, this.fixturesOf(["extra"]).filter((f) => f.key === p.extra)); const kind = p.extra; p.extra = null;
      if (m) { const [x, y] = this.front(m); if (this.walkTo(p, x, y)) { p.timer = 1; p.after = () => { const fee = kind === "atm" ? 1.5 : 2.2; this.money += fee; this.stats.day.revenue += fee; p.sat += 2; }; return; } }
    }
    const todo = p.list.filter((e) => e.st === "todo");
    if (!todo.length) { p.state = p.items.length ? "pay" : "leave"; return; }
    // the nearest place that has any wanted item
    let best = null, bd = 1e9;
    for (const e of todo) {
      const src = this.sources(e.prod);
      if (!src.length) { if (this.miss(p, e, "none")) return; continue; }
      for (const s of src) { const [x, y] = this.front(s.f, Math.max(0, s.s)); const d = dist(p.x, p.y, x, y) + (s.s >= 0 && s.f.slots[s.s].n === 0 ? 3 : 0); if (d < bd) { bd = d; best = { e, ...s, x, y }; } }
    }
    if (!best) return;
    if (p.items.length >= p.cap && PROD[best.e.prod].cat !== "news" && PROD[best.e.prod].cat !== "coffee" && PROD[best.e.prod].cat !== "flowers") {
      for (const e of todo) e.st = "skip";
      p.sat -= 3; return;
    }
    const [gx, gy] = best.s >= 0 ? [best.x, best.y] : this.queueTile(best.f, best.f.queue.length);
    if (!this.walkTo(p, gx, gy)) { best.e.st = "miss"; return; }
    const { f, s, e } = best;
    if (s >= 0) {
      p.look = "back"; p.timer = 0.4 + rnd() * 0.5;
      p.after = () => {
        const slot = f.slots[s];
        if (!slot || slot.prod !== e.prod || !this.world.fixtures.has(f.id)) { this.miss(p, e, "moved"); return; }
        if (slot.n > 0) { slot.n--; p.items.push(e.prod); e.st = "got"; p.sat += 2; this.stats.day.sold[e.prod] = (this.stats.day.sold[e.prod] || 0) + 1; }
        else this.miss(p, e, "empty");
      };
    } else {
      p.after = () => { this.joinQueue(p, f, e); };
      p.timer = 0.01;
    }
  }
  miss(p, e, why) {
    e.st = "miss";
    const name = PROD[e.prod].name, day = this.stats.day;
    day.missing[name] = (day.missing[name] || 0) + 1;
    if ((why === "empty" || rnd() < 0.3) && this.people.filter((q) => q.thoughtT > 0).length < 4) { p.thought = PROD[e.prod].pic; p.thoughtT = 5; }
    const info = this.fixturesOf(["info"]).find((f) => f.staff && this.person(f.staff)?.state === "post");
    if (info && !p.asked && why !== "moved") {
      // ask once at the information desk: they mind it much less
      p.asked = true; p.sat -= 2;
      const [x, y] = this.queueTile(info, info.queue.length);
      if (this.walkTo(p, x, y)) { p.timer = 0.8; p.after = () => { this.joinQueue(p, info, null); }; return true; }
    }
    p.sat -= why === "empty" ? 6 : why === "none" ? 2 : 4;
    return false;
  }
  joinQueue(p, f, e) {
    if (!this.world.fixtures.has(f.id)) { if (e) e.st = "miss"; return; }
    f.queue.push(p.id); p.state = "queue"; p.look = "back"; p.qf = f.id; p.qe = e; p.wait = 0;
  }
  // the line of free floor tiles a queue stands on: from the front tile south, turning aside at obstacles
  queueChain(f) {
    const w = this.world;
    if (f._qc && f._qcv === w.version) return f._qc;
    const [x0, y0] = this.front(f), chain = [[x0, y0]], seen = new Set([w.idx(x0, y0)]);
    const fronts = new Set();
    for (const g of w.fixtures.values()) if (g !== f && FIXTURES[g.key].kind !== "door") for (let i = 0; i < g.w; i++) fronts.add(w.idx(g.x + i, g.y + 1));
    let [cx, cy] = [x0, y0], side = f.x + f.w / 2 > W / 2 ? -1 : 1;
    while (chain.length < 6) {
      let next = null;
      for (const [dx, dy] of [[0, 1], [side, 0], [-side, 0]]) {
        const nx = cx + dx, ny = cy + dy, i = w.idx(nx, ny);
        if (!w.isFloor(nx, ny) || !w.free(nx, ny) || seen.has(i) || w.isDoor(nx, ny)) continue;
        if (fronts.has(i) && chain.length > 1) continue;
        next = [nx, ny]; break;
      }
      if (!next) break;
      chain.push(next); seen.add(w.idx(...next)); [cx, cy] = next;
    }
    f._qc = chain; f._qcv = w.version;
    return chain;
  }
  queueMax(f) { return this.queueChain(f).length * 2; }
  queueTile(f, k) { const c = this.queueChain(f); return c[Math.min(c.length - 1, k >> 1)]; }
  // two people per tile: the second half a tile on toward the next one
  queueSpot(f, k) {
    const c = this.queueChain(f), t = Math.min(c.length - 1, k >> 1), [x, y] = c[t];
    if (!(k & 1)) return [x, y];
    const n = c[t + 1] || [x, y + (this.world.isFloor(x, y + 1) && this.world.free(x, y + 1) ? 1 : 0)];
    return [x + (n[0] - x) * 0.45, y + (n[1] - y) * 0.45];
  }
  inQueue(p, dt) {
    const f = this.world.fixtures.get(p.qf);
    if (!f) { p.state = p.payQ ? "pay" : "shop"; p.wait = null; p.payQ = false; return; }
    const k = f.queue.indexOf(p.id);
    const [qx, qy] = this.queueSpot(f, k);
    // shuffle forward
    const dx = qx - p.x, dy = qy - p.y, d = Math.hypot(dx, dy);
    if (d > 0.02) { const s = Math.min(d, dt * 0.8); p.x += dx / d * s; p.y += dy / d * s; }
    if (p.wait > 3) p.sat -= 0.5 * dt;
    if (p.wait > p.patience * (p.payQ ? 1.5 : 1)) { this.abandon(p, f); return; }
    if (k !== 0 || d > 0.3) return;
    const kind = kindOf(f);
    const staffed = kind === "selfcheck" || (f.staff && this.person(f.staff)?.state === "post");
    if (!staffed || f.busy) return;
    f.busy = true;
    const n = p.items.length;
    const t = kind === "checkout" ? 0.6 + 0.22 * n : kind === "selfcheck" ? 1 + 0.42 * n : kind === "info" ? 1 : 1.2 + rnd();
    p.timer = t / (kind === "selfcheck" ? 1 : this.boost());
    p.after = () => this.served(p, f);
  }
  served(p, f) {
    f.busy = false;
    f.queue = f.queue.filter((id) => id !== p.id);
    p.wait = null;
    const kind = kindOf(f), day = this.stats.day;
    if (kind === "checkout" || kind === "selfcheck") {
      let total = 0;
      for (const id of p.items) total += PROD[id].price * this.priceLevel;
      if (kind === "selfcheck" && p.thief && !this.guardNear(p, 6)) { total *= 0.5; day.stolen += total; }
      this.money += total; day.revenue += total; p.spent += total;
      p.items = []; p.paid = true; p.payQ = false;
      p.state = "leave"; p.carry = p.cart === "trolleys" ? null : "objects/containers/shopping-bag";
      return;
    }
    if (kind === "info") { p.sat += 1; p.state = "shop"; return; }
    // counters and kiosks
    const e = p.qe, prod = PROD[e.prod];
    e.st = "got"; p.sat += 4;
    this.money -= prod.cost; day.goods += prod.cost;
    if (kind === "kiosk") { const v = prod.price * this.priceLevel; this.money += v; day.revenue += v; p.spent += v; }
    else p.items.push(e.prod);
    p.state = "shop";
  }
  abandon(p, f) {
    f.queue = f.queue.filter((id) => id !== p.id);
    if (f.queue.length === 0) f.busy = false;
    p.wait = null; p.sat -= 18; p.thought = "objects/household/hourglass"; p.thoughtT = 10;
    if (p.payQ) { p.items = []; this.stats.day.lost++; p.state = "leave"; p.payQ = false; p.abandoned = true; return; }
    if (p.qe) { p.qe.st = "miss"; }
    p.state = "shop";
  }
  guardNear(p, r) { return this.people.some((q) => q.role === "guard" && dist(q.x, q.y, p.x, p.y) <= r); }
  toCheckout(p) {
    let all = this.fixturesOf(["checkout", "selfcheck"]);
    if (p.thief && p.items.length) {
      // a guard nearby stops them; otherwise they cheat at a self-checkout, or walk out with it all
      if (this.guardNear(p, 7) && rnd() < 0.85) { p.thief = false; this.stats.day.caught++; p.thought = "objects/money-trade/receipt"; p.thoughtT = 6; }
      else if (all.some((f) => kindOf(f) === "selfcheck")) all = all.filter((f) => kindOf(f) === "selfcheck");
      else {
        let v = 0; for (const id of p.items) v += PROD[id].price; this.stats.day.stolen += v; p.items = [];
        p.state = "leave"; p.stole = true; return;
      }
    }
    if (!all.length) { p.sat -= 30; p.items = []; this.stats.day.lost++; p.thought = "objects/shop/checkout-counter"; p.thoughtT = 10; p.state = "leave"; return; }
    let best = null, bs = 1e9;
    for (const f of all) {
      const staffed = kindOf(f) === "selfcheck" || this.atPostAt(f);
      const [x, y] = this.front(f);
      const full = f.queue.length >= this.queueMax(f);
      const s = f.queue.length * 3 + dist(p.x, p.y, x, y) / 4 + (staffed ? 0 : 40) + (full ? 60 : 0) + (kindOf(f) === "selfcheck" ? p.items.length * 0.4 : 0);
      if (s < bs) { bs = s; best = f; }
    }
    const [x, y] = this.queueTile(best, best.queue.length);
    p.payQ = true;
    if (!this.walkTo(p, x, y) && !this.walkTo(p, ...this.front(best))) { p.state = "leave"; return; }
    p.timer = 0.01; p.after = () => this.joinQueue(p, best, null);
    p.state = "queued-pay";
  }
  leave(p) {
    const day = this.stats.day;
    if (!p.counted) {
      p.counted = true;
      let sat = p.sat + (1 - this.priceLevel) * 45;
      sat = Math.max(0, Math.min(100, sat));
      p.finalSat = sat;
      if (p.paid) { day.served++; this.stats.servedTotal++; day.sat += sat; }
      this.rep += (sat - this.rep) * 0.012;
    }
    p.state = "out"; this.goOut(p);
  }
  done(p) { const f = p.after; p.after = null; if (f) f(); }

  // staff ------------------------------------------------------------------------------------------------------
  staff(p, dt) {
    if (p.leaving) { p.exiting = true; this.goOut(p); return; }
    const r = ROLES[p.role];
    if (p.state === "post") {
      const f = this.world.fixtures.get(p.post);
      if (!f) { p.post = null; p.state = "idle"; return; }
      if (p.energy < 20 && this.fixturesOf(["staff"]).length && !(f.queue.length && f.busy)) { this.rest(p); return; }
      return;
    }
    if (p.energy < 20 && this.fixturesOf(["staff"]).length) { this.rest(p); return; }
    // a post?
    if (r.post) {
      const f = this.nearest(p, this.world.fixtures.size ? [...this.world.fixtures.values()].filter((f) => f.built && r.post.includes(f.key) && !f.staff) : []);
      if (f) {
        // an office: the manager and the clerk each take their own desk
        f.staff = p.id; p.post = f.id;
        const [x, y] = this.front(f, 0);
        if (this.walkTo(p, f.x + f.w - 1, f.y + 1) || this.walkTo(p, x, y)) { p.state = "topost"; p.timer = 0.01; p.after = () => this.atPost(p, f); return; }
        f.staff = null; p.post = null;
      }
      return this.idle(p);
    }
    if (p.role === "stacker") return this.stackTask(p) || this.idle(p);
    if (p.role === "cleaner") return this.cleanTask(p) || this.idle(p);
    if (p.role === "builder") return this.buildTask(p) || this.idle(p);
    if (p.role === "guard" || p.role === "manager") return this.patrol(p);
  }
  atPost(p, f) {
    if (!this.world.fixtures.has(f.id) || f.staff !== p.id) { p.state = "idle"; p.post = null; return; }
    p.state = "post"; p.look = "front";
    p.x = f.x + (f.w - 1) / 2; p.y = f.y + 0.2; p.face = 1;
  }
  rest(p) {
    const lk = this.nearest(p, this.fixturesOf(["staff"]));
    this.release(p);
    if (p.state === "post") { p.x = Math.round(p.x); p.y = Math.round(p.y) + 1; }
    p.state = "torest";
    const [x, y] = this.front(lk);
    if (this.walkTo(p, x, y)) { p.timer = 25; p.after = () => { p.energy = 100; p.state = "idle"; }; }
    else { p.state = "idle"; p.energy = 60; }
  }
  idle(p) {
    p.state = "idle";
    // wander a little near a staff room, or anywhere on the floor
    if (rnd() < 0.4) {
      const lk = this.fixturesOf(["staff"])[0];
      let tx, ty;
      if (lk && rnd() < 0.6) { [tx, ty] = this.front(lk); tx += (rnd() * 3 | 0) - 1; }
      else { const fl = this.randomFloor(); if (!fl) return; [tx, ty] = fl; }
      if (this.world.free(tx, ty) && this.world.isFloor(tx, ty)) this.walkTo(p, tx, ty);
    }
    p.timer = 2 + rnd() * 4; p.after = null;
  }
  randomFloor() {
    for (let k = 0; k < 30; k++) { const x = rnd() * W | 0, y = rnd() * H | 0; if (this.world.isFloor(x, y) && this.world.free(x, y)) return [x, y]; }
    return null;
  }
  patrol(p) {
    const fl = this.randomFloor();
    if (fl) this.walkTo(p, fl[0], fl[1]);
    p.timer = 2 + rnd() * 3; p.after = null;
  }
  stackTask(p) {
    const pallets = this.fixturesOf(["store"]);
    if (!pallets.length) return false;
    // the emptiest slots that have stock in the room; one box run serves up to three slots close together
    const cand = [];
    for (const f of this.fixturesOf(["stock"])) {
      const cap = FIXTURES[f.key].cap;
      f.slots.forEach((s, i) => {
        const key = `s${f.id}:${i}`;
        if (!s.prod || this.claims.has(key) || !(this.stock[s.prod] > 0)) return;
        const r = s.n / cap - (s.n === 0 ? 0.3 : 0);
        if (r < 0.7) cand.push({ f, i, key, r });
      });
    }
    if (!cand.length) return false;
    cand.sort((a, b) => a.r - b.r);
    if (cand[0].r >= 0.55) return false;
    const run = [cand[0]];
    let units = FIXTURES[cand[0].f.key].cap - cand[0].f.slots[cand[0].i].n;
    for (const c of cand.slice(1)) if (run.length < 6 && units < 30 && dist(c.f.x, c.f.y, cand[0].f.x, cand[0].f.y) <= 5) { run.push(c); units += FIXTURES[c.f.key].cap - c.f.slots[c.i].n; }
    // fill the run in walking order along the fixtures
    run.sort((a, b) => a.f.y - b.f.y || a.f.x - b.f.x || a.i - b.i);
    for (const c of run) this.claims.add(c.key);
    p.claims = run.map((c) => c.key);
    const pal = this.nearest(p, pallets), [px, py] = this.front(pal);
    const drop = () => { for (const c of run) this.claims.delete(c.key); p.claims = null; };
    if (!this.walkTo(p, px, py)) { drop(); return false; }
    p.state = "fetch"; p.timer = 0.8;
    p.after = () => {
      p.loads = [];
      for (const c of run) {
        const slot = c.f.slots[c.i], cap = FIXTURES[c.f.key].cap;
        const q = Math.min(cap - slot.n, this.stock[slot.prod] || 0);
        if (q > 0) { this.stock[slot.prod] -= q; p.loads.push({ ...c, prod: slot.prod, q }); }
      }
      if (!p.loads.length) { drop(); p.state = "idle"; return; }
      p.carry = BOX;
      this.nextLoad(p, drop);
    };
    return true;
  }
  nextLoad(p, drop) {
    const back = () => { for (const l of p.loads) this.stock[l.prod] = (this.stock[l.prod] || 0) + l.q; p.loads = []; };
    const l = p.loads[0];
    if (!l) { p.carry = null; drop(); p.state = "idle"; return; }
    const [x, y] = this.front(l.f, l.i);
    if (!this.world.fixtures.has(l.f.id) || !this.walkTo(p, x, y)) { back(); p.carry = null; drop(); p.state = "idle"; return; }
    p.state = "stock"; p.timer = 0.6; p.look = "back";
    p.after = () => {
      const slot = l.f.slots[l.i], cap = FIXTURES[l.f.key].cap;
      if (this.world.fixtures.has(l.f.id) && slot && slot.prod === l.prod) { const put = Math.min(l.q, cap - slot.n); slot.n += put; this.stock[l.prod] = (this.stock[l.prod] || 0) + l.q - put; }
      else this.stock[l.prod] = (this.stock[l.prod] || 0) + l.q;
      this.claims.delete(l.key);
      p.loads.shift();
      this.nextLoad(p, drop);
    };
  }
  cleanTask(p) {
    const w = this.world;
    let best = -1, bs = 0.3;
    for (let i = 0; i < w.dirt.length; i++) {
      if (w.dirt[i] < 0.3 || this.claims.has("d" + i) || w.occ[i]) continue;
      const s = w.dirt[i] + (w.spill[i] ? 1 : 0) - dist(p.x, p.y, i % W, (i / W) | 0) * 0.02;
      if (s > bs) { bs = s; best = i; }
    }
    if (best < 0) return false;
    const key = "d" + best, x = best % W, y = (best / W) | 0;
    if (!this.walkTo(p, x, y)) return false;
    this.claims.add(key); p.claim = key;
    p.state = "clean"; p.timer = 1 + w.dirt[best] * 2.5 + (w.spill[best] ? 2 : 0);
    p.after = () => { w.dirt[best] = 0; w.spill[best] = 0; this.claims.delete(key); p.claim = null; p.state = "idle"; p.mopping = null; };
    p.mopAt = best;
    return true;
  }
  buildTask(p) {
    const w = this.world;
    const job = w.jobs.filter((j) => j.workers.size < 2).sort((a, b) => a.id - b.id)[0];
    if (!job) return false;
    // stand next to the site
    const spots = [];
    for (const i of job.tiles) { const x = i % W, y = (i / W) | 0; for (const [dx, dy] of [[0, 1], [0, -1], [1, 0], [-1, 0], [0, 0]]) { const nx = x + dx, ny = y + dy; if (w.inside(nx, ny) && w.free(nx, ny) && !(dx === 0 && dy === 0 && job.type === "fix")) spots.push([nx, ny]); } }
    spots.sort((a, b) => dist(p.x, p.y, ...a) - dist(p.x, p.y, ...b));
    for (const [x, y] of spots.slice(0, 6)) {
      if (this.walkTo(p, x, y)) {
        job.workers.add(p.id); p.job = job.id; p.state = "tobuild";
        p.timer = 0.01; p.after = () => { p.state = "build"; p.timer = 0.01; p.after = () => this.working(p, job); };
        return true;
      }
    }
    return false;
  }
  working(p, job) {
    if (!this.world.jobs.includes(job)) { p.job = null; p.state = "idle"; return; }
    job.done += 1 * this.boost() * (p.energy < 25 ? 0.7 : 1);
    p.state = "build";
    if (job.done >= job.work) { this.finishJob(job); p.job = null; p.state = "idle"; return; }
    p.timer = 1; p.after = () => this.working(p, job);
  }

  // ---- building -----------------------------------------------------------------------------------------------
  place(key, x, y) {
    const d = FIXTURES[key], w = this.world;
    const why = w.canPlace(key, x, y);
    if (why) return why;
    if (this.people.some((p) => !p.exiting && Math.round(p.y) === y && Math.round(p.x) >= x && Math.round(p.x) < x + d.w && p.state !== "post")) return "someone is standing there";
    if (this.money < d.cost) return "not enough money";
    this.money -= d.cost; this.stats.day.build += d.cost;
    if (!d.build) { const f = w.add(key, x, y); this.autoFill(f); this.stockUp(f); return ""; }
    const f = w.add(key, x, y, { built: false });
    w.jobs.push({ id: f.id, type: "fix", fx: f.id, tiles: Array.from({ length: d.w }, (_, i) => w.idx(x + i, y)), work: d.build, done: 0, workers: new Set(), name: d.name });
    if (!(this.staffCount.builder > 0)) this.toast("A building site waits: hire a construction worker (Staff).");
    return "";
  }
  floorCost(tiles) { return tiles.length * 60; }
  // new floor: tiles must touch the floor (or each other), not the street, not in front of a door
  addFloor(tiles) {
    const w = this.world;
    const doorFront = new Set(w.doorTiles().map(([x, y]) => w.idx(x, y + 1)));
    const ok = tiles.filter((i) => { const y = (i / W) | 0, x = i % W; return y < STREET && y > 0 && x > 0 && x < W - 1 && w.floor[i] === OUT && !doorFront.has(i) && !w.jobs.some((j) => j.tiles.includes(i)); });
    if (!ok.length) return "nothing to build there";
    const set = new Set(ok);
    const touch = ok.some((i) => [1, -1, W, -W].some((d) => w.floor[i + d] === FLOOR));
    if (!touch) return "new floor must join the shop";
    // it must be reachable once laid (not only touching the floor behind a fixture)
    const before = w.unreachable();
    for (const i of ok) w.floor[i] = FLOOR;
    w.version++;
    const after = w.unreachable();
    for (const i of ok) w.floor[i] = OUT;
    w.version++;
    if (after > before) return "new floor must open onto a free part of the shop";
    const cost = this.floorCost(ok);
    if (this.money < cost) return "not enough money";
    this.money -= cost; this.stats.day.build += cost;
    w.jobs.push({ id: 100000 + w.nextId++, type: "floor", tiles: [...set], work: ok.length * 2.2 + 6, done: 0, workers: new Set(), name: `${ok.length} m² of floor` });
    if (!(this.staffCount.builder > 0)) this.toast("A building site waits: hire a construction worker (Staff).");
    return "";
  }
  // the demolish tool on bare floor at the shop's edge: give the tile back to the yard
  removeFloor(x, y) {
    const w = this.world, i = w.idx(x, y);
    if (!w.isFloor(x, y)) return "that is not shop floor";
    if (w.occ[i] || w.isDoor(x, y)) return "clear the fixture first";
    if (![[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => !w.isFloor(x + dx, y + dy))) return "only floor at the shop's edge can go";
    if (this.people.some((p) => Math.round(p.x) === x && Math.round(p.y) === y)) return "someone is standing there";
    if (w.floorCount() <= 40) return "the shop can't get any smaller";
    const before = w.unreachable();
    w.floor[i] = OUT; w.version++;
    // nothing may be cut off, and no fixture may lose the tile in front of it
    const front = w.fixtureAt(x, y - 1);
    if (w.unreachable() > before || (front && FIXTURES[front.key].kind !== "decor")) { w.floor[i] = FLOOR; w.version++; return "that would cut something off"; }
    w.dirt[i] = 0; w.spill[i] = 0;
    this.money += 20;
    return "";
  }
  finishJob(job) {
    const w = this.world;
    w.jobs = w.jobs.filter((j) => j !== job);
    for (const id of job.workers) { const q = this.person(id); if (q) { q.job = null; q.state = "idle"; q.timer = 0; q.after = null; } }
    if (job.type === "fix") { const f = w.fixtures.get(job.fx); if (f) { f.built = true; this.autoFill(f); this.stockUp(f); this.toast(`${FIXTURES[f.key].name} is ready.`); } }
    else if (job.type === "floor") { for (const i of job.tiles) w.floor[i] = FLOOR; w.version++; this.toast(`New floor is open (${job.tiles.length} m²).`); }
    else if (job.type === "demolish") { const f = w.fixtures.get(job.fx); if (f) this.removeFixture(f, 0.4); }
  }
  demolish(f) {
    const d = FIXTURES[f.key], w = this.world;
    if (w.jobs.some((j) => j.fx === f.id && j.type === "demolish")) return "already being taken down";
    if (!f.built) { // cancel a site: most money back
      w.jobs = w.jobs.filter((j) => j.fx !== f.id);
      this.removeFixture(f, 0.9); return "";
    }
    if (d.kind === "door" && w.doors().length <= 1) return "the shop needs a door";
    if (!d.build) { this.removeFixture(f, 0.5); return ""; }
    w.jobs.push({ id: 200000 + f.id, type: "demolish", fx: f.id, tiles: Array.from({ length: f.w }, (_, i) => w.idx(f.x + i, f.y)), work: Math.ceil(d.build / 3), done: 0, workers: new Set(), name: `taking down ${d.name}` });
    return "";
  }
  removeFixture(f, refund) {
    const d = FIXTURES[f.key];
    for (const s of f.slots) if (s.prod && s.n) this.stock[s.prod] = (this.stock[s.prod] || 0) + s.n;
    if (f.staff) { const q = this.person(f.staff); if (q) { q.post = null; q.state = "idle"; q.timer = 0; q.after = null; q.y = f.y + 1; q.x = Math.round(q.x); } }
    for (const id of f.queue) { const q = this.person(id); if (q) { q.state = q.payQ ? "pay" : "shop"; q.wait = null; } }
    this.world.remove(f);
    this.money += Math.round(d.cost * refund);
  }

  // ---- stock --------------------------------------------------------------------------------------------------
  // a fixture that just got products: order them now (when reordering is on)
  stockUp(f) {
    if (!this.autoOrder) return;
    for (const s of f.slots) if (s.prod) {
      const want = this.shelfCap(s.prod) * 2 - (this.stock[s.prod] || 0) - this.onOrder(s.prod);
      if (want > 0) this.order(s.prod, want);
    }
  }
  shelfCap(prod) { let n = 0; for (const f of this.world.fixtures.values()) for (const s of f.slots) if (s.prod === prod) n += FIXTURES[f.key].cap; return n; }
  onOrder(prod) { return this.orders.filter((o) => o.prod === prod).reduce((a, o) => a + o.n, 0); }
  order(prod, n) {
    const room = this.roomCap() - this.roomUsed();
    n = Math.min(n, room);
    if (n <= 0) return "the stock room is full (add stock pallets)";
    const c = n * PROD[prod].cost * (this.canAutoOrder() ? 0.9 : 1);
    if (this.money < c) return "not enough money";
    this.money -= c; this.stats.day.goods += c;
    this.orders.push({ prod, n, due: this.t + 45 + rnd() * 30 });
    return "";
  }
  reorder(auto = false) {
    // bring every product on display up to twice its shelf room, shared out fairly when the stock room is small
    const want = [];
    for (const prod of this.displayed()) {
      // enough for the shelves and for about what sold yesterday
      const target = Math.max(this.shelfCap(prod) * 1.5, Math.ceil((this.lastSold?.[prod] || 0) * 1.3)), have = (this.stock[prod] || 0) + this.onOrder(prod);
      if (have < target * (auto ? 0.6 : 0.95)) want.push([prod, target - have]);
    }
    const total = want.reduce((a, [, n]) => a + n, 0), room = this.roomCap() - this.roomUsed();
    const k = total > room ? room / total : 1;
    let n = 0;
    for (const [prod, q] of want) { const m = Math.floor(q * k); if (m > 0 && !this.order(prod, m)) n++; }
    return n;
  }
  deliveries() {
    const due = this.orders.filter((o) => o.due <= this.t);
    if (!due.length) return;
    if (this.t < 7 * 60 || this.t > DAY_END) return;
    const pallets = this.fixturesOf(["store"]);
    this.orders = this.orders.filter((o) => o.due > this.t);
    const d = this.spawn("driver", DRIVER_PIC);
    d.carry = CAGE; d.load = due; d.speed = 0.9; d.state = "deliver";
    const pal = this.nearest(d, pallets);
    const tgt = pal ? this.front(pal) : this.world.doorTiles()[0];
    if (!tgt || !this.walkTo(d, tgt[0], tgt[1])) { for (const o of due) this.stock[o.prod] = (this.stock[o.prod] || 0) + o.n; d.gone = true; return; }
    d.timer = 1.5; d.after = () => { for (const o of d.load) this.stock[o.prod] = (this.stock[o.prod] || 0) + o.n; d.carry = null; d.load = null; d.state = "out"; this.goOut(d); };
  }
  driver(p) { if (!p.exiting) { p.state = "out"; this.goOut(p); } }

  // ---- day ----------------------------------------------------------------------------------------------------
  endDay() {
    const d = this.stats.day;
    const goodsTotal = d.goods, profit = d.revenue - goodsTotal - d.wages - d.running - d.build;
    // the most missed, with what the shop would need to sell them
    const shown = new Set(this.displayed());
    const missing = Object.entries(d.missing).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([name, n]) => {
      const p = PRODUCTS.find((q) => q.name === name);
      let needs = "";
      if (p && !shown.has(p.id)) {
        const f = Object.values(FIXTURES).find((x) => x.cats && x.cats.includes(p.cat));
        const has = this.fixturesOf(["counter", "kiosk"]).find((x) => FIXTURES[x.key].cats.includes(p.cat));
        needs = has ? `needs a ${ROLES[FIXTURES[has.key].role].name.toLowerCase()}` : f ? (f.kind === "stock" ? `put it on a ${f.name.toLowerCase()}` : `needs a ${f.name.toLowerCase()}`) : "";
      }
      return [name, n, needs];
    });
    this.lastSold = d.sold; this.repDay = this.rep;
    if (this.money < -3000) this.bankrupt = true;
    this.report = { day: this.day, served: d.served, lost: d.lost, visitors: d.visitors, sat: d.served ? d.sat / d.served : 0, revenue: d.revenue, goods: goodsTotal, wages: d.wages, running: d.running, build: d.build, stolen: d.stolen, caught: d.caught, profit, missing, rep: this.rep, bankrupt: !!this.bankrupt };
    // the night: shoppers gone, staff rested, the night crew wipes some dirt, people reset to the street
    for (const p of this.people) this.release(p);
    this.people = this.people.filter((p) => p.type === "staff" && !p.leaving);
    for (const f of this.world.fixtures.values()) { f.queue = []; f.busy = false; f.staff = null; }
    for (const p of this.people) { p.energy = 100; p.state = "idle"; p.path = []; p.timer = 0; p.after = null; p.post = null; p.job = null; p.x = rnd() < 0.5 ? 0 : W - 1; p.y = STREET; }
    for (const j of this.world.jobs) j.workers.clear();
    this._claims = new Set();
    const w = this.world;
    for (let i = 0; i < w.dirt.length; i++) w.dirt[i] *= 0.6;
    for (const o of this.orders) o.due = Math.min(o.due, DAY_END);
  }
  nextDay() {
    this.report = null;
    this.day++; this.t = DAY_START;
    for (const o of this.orders) o.due = this.t + 20;
    this.stats.day = this.blankDay();
  }
  checkGoals() {
    for (const g of GOALS) if (!this.goalsDone[g.id] && g.test(this)) {
      this.goalsDone[g.id] = true; this.money += g.reward;
      this.toast(`Goal: ${g.text}${g.reward ? ` (+¤${g.reward.toLocaleString()})` : ""}`);
    }
  }

  // ---- save -----------------------------------------------------------------------------------------------------
  save() {
    const w = this.world;
    return JSON.stringify({
      v: 2, t: this.report ? DAY_START : this.t, pending: !!this.report, statsDay: this.report ? null : this.stats.day, lastReport: this.report || this.lastReport,
      repDay: this.repDay, lastSold: this.lastSold, money: this.money, day: this.day, rep: this.rep, priceLevel: this.priceLevel, stock: this.stock, orders: this.orders,
      staff: this.staffCount, goals: this.goalsDone, servedTotal: this.stats.servedTotal, autoOrder: this.autoOrder,
      floor: Array.from(w.floor).join(""), dirt: Array.from(w.dirt, (v) => Math.min(9, Math.round(v * 9))).join(""),
      fixtures: [...w.fixtures.values()].map((f) => ({ key: f.key, x: f.x, y: f.y, built: f.built, slots: f.slots })),
      jobs: w.jobs.map((j) => ({ type: j.type, tiles: j.tiles, work: j.work, done: j.done, name: j.name, fx: j.fx != null ? [...w.fixtures.values()].findIndex((f) => f.id === j.fx) : null })),
    });
  }
  load(text) {
    const s = JSON.parse(text), w = this.world;
    this.money = s.money; this.day = s.day; this.rep = s.rep; this.priceLevel = s.priceLevel; this.stock = s.stock; this.orders = s.orders;
    this.goalsDone = s.goals; this.stats.servedTotal = s.servedTotal; this.autoOrder = s.autoOrder ?? true;
    for (let i = 0; i < w.floor.length; i++) { w.floor[i] = +s.floor[i]; w.dirt[i] = +s.dirt[i] / 9; }
    const made = s.fixtures.map((f) => { const x = w.add(f.key, f.x, f.y, { built: f.built }); x.slots = f.slots; return x; });
    w.jobs = s.jobs.map((j, k) => ({ ...j, id: j.type === "floor" ? 100000 + k : made[j.fx].id, fx: j.fx != null ? made[j.fx].id : null, workers: new Set() }));
    for (const [r, n] of Object.entries(s.staff)) for (let i = 0; i < n; i++) this.hire(r);
    this.lastReport = s.lastReport || null; this.repDay = s.repDay; this.lastSold = s.lastSold || {};
    if (s.pending) { this.day++; this.t = DAY_START; }
    else { this.t = Math.max(DAY_START, s.t || DAY_START); if (s.statsDay) this.stats.day = { ...this.blankDay(), ...s.statsDay }; }
    w.version++;
  }
}
