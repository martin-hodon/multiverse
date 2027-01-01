// THE TOWN'S TRADE (2026-12-31): who makes what of what, what lies in each store, and what has to be carried where. The people are
// village-life.js's -- they ask here what there is to do; the goods and trades are the asset's (assets/world/economy.json).
//
//   const eco = createEconomy(table, sites)         sites: [{ key, trade?, role?, farm?, crop?, home? }] -> the places among them
//   eco.at(site) -> place | undefined               { site, trade, spec, store (good -> units), coming }
//   eco.work(place) -> "made" | "short" | "full"    a bout of work done there: its goods taken and made
//   eco.haul(to?) -> { good, n, from, to } | null   what is most wanted somewhere (or at `to`) and lies ready elsewhere; it is spoken for
//   eco.lift(haul), eco.lay(haul), eco.drop(haul)   taken up there; laid down here; given up on the way
//   eco.shopping(r) -> { good, at } | null          what a household goes out for (r: 0..1), and where it is to be had
//   eco.buy(good, place) -> bool                    one unit, over the counter
//   eco.eat(place)                                  a meal at the inn
//   eco.tick(minutes)                               what comes by itself: eggs, the barge's goods
//   eco.price(good), eco.says(place, pick)          pence; what the one who works there says about it (pick: list -> one of it)
//
// EVERY CHAIN IS CLOSED: a good nobody in this town makes comes in at the landing (`imports`); without a landing, whoever would need
// it does without -- a potter with no clay to be had digs his own.
const LOAD = 4;                      // units a carrier takes at once
const STORE = 10;                    // a maker stops at so many of what it makes
const WANT = 4;                      // what a trade likes to have of what it takes
const BARGE = 1.5;                   // units a minute, of each good that comes in

export function createEconomy(table, sites) {
  const { goods, trades } = table;
  const tradeOf = (s) => (trades[s.trade] ? s.trade : s.role === "inn" ? "inn" : table.sites[s.key.replace(/\d+$/, "")] ?? (s.farm ? table.crops[s.crop] : undefined));
  const places = sites.flatMap((site) => { const trade = tradeOf(site); return trade ? [{ site, trade, spec: trades[trade], store: {}, coming: {}, keeps: {} }] : []; });
  const port = places.find((p) => p.trade === table.imports), bySite = new Map(places.map((p) => [p.site, p]));

  // who makes a good; the landing where none does; nobody without a landing
  const makers = Object.fromEntries(Object.keys(goods).map((g) => [g, places.filter((p) => p.spec.makes?.[g])]));
  const wanted = new Set(places.flatMap((p) => [...Object.keys(p.spec.takes ?? {}), ...Object.keys(p.spec.keeps ?? {})]));
  const imports = [...wanted].filter((g) => !makers[g].length);
  if (port) for (const g of imports) makers[g] = [port];
  for (const p of places) {
    for (const g of Object.keys(p.spec.takes ?? {})) if (makers[g].length) p.keeps[g] = WANT;
    for (const [g, n] of Object.entries(p.spec.keeps ?? {})) if (makers[g].length) p.keeps[g] = n;
    for (const g of [...Object.keys(p.keeps), ...Object.keys(p.spec.makes ?? {})]) p.store[g] = 2;   // (a day begun with something in the store)
  }
  if (port) for (const g of imports) port.store[g] = STORE / 2;
  const has = (p, g) => p.store[g] ?? 0, add = (p, g, n) => { p.store[g] = has(p, g) + n; };
  const sellers = (g) => places.filter((p) => p !== port && has(p, g) >= 1 && (p.spec.makes?.[g] || (p.spec.keeps?.[g] && p.trade !== "inn")));

  // how badly a place needs a good, 0 (enough) .. 1 (none, and none coming)
  const need = (p, g) => 1 - (has(p, g) + (p.coming[g] ?? 0)) / p.keeps[g];
  const price = (g) => {
    const users = places.filter((p) => p.keeps[g]), lack = users.length ? users.reduce((a, p) => a + need(p, g), 0) / users.length : 0;
    return Math.max(1, Math.round(goods[g].price * (1 + Math.max(-.3, lack))));
  };
  const come = (h, n) => { h.to.coming[h.good] = Math.max(0, (h.to.coming[h.good] ?? 0) + n); };
  const one = (o, cond) => Object.keys(o ?? {}).find(cond);

  return {
    places, goods, at: (site) => bySite.get(site), price, sellers,
    work(p) {
      const { takes, makes, alone } = p.spec;
      if (!makes || alone) return "made";
      if (Object.keys(makes).every((g) => has(p, g) >= STORE)) return "full";
      if (one(takes, (g) => p.keeps[g] && has(p, g) < takes[g])) return "short";
      for (const g in takes) if (p.keeps[g]) add(p, g, -takes[g]);
      for (const g in makes) add(p, g, makes[g]);
      return "made";
    },
    haul(to = null) {
      let best = null, most = .2;   // (not for the last tenth of a store)
      for (const p of to ? [to] : places) for (const g in p.keeps) {
        const w = need(p, g) + (p.spec.takes ? .1 : 0);   // (work before the shops' shelves)
        if (w <= most) continue;
        const from = makers[g].filter((q) => q !== p && has(q, g) >= 1).sort((a, b) => has(b, g) - has(a, g))[0];
        if (from) { most = w; best = { good: g, n: Math.min(LOAD, has(from, g), Math.max(1, Math.ceil(need(p, g) * p.keeps[g]))), from, to: p }; }
      }
      if (best) { come(best, best.n); add(best.from, best.good, -best.n); }
      return best;
    },
    lift(h) { h.up = true; },
    lay(h) { come(h, -h.n); add(h.to, h.good, h.n); },
    drop(h) { come(h, -h.n); if (!h.up) add(h.from, h.good, h.n); },
    shopping(r) {
      const list = Object.entries(table.homes).filter(([g]) => sellers(g).length);
      let u = r * list.reduce((a, [, w]) => a + w, 0);
      for (const [good, w] of list) if ((u -= w) <= 0) return { good, at: sellers(good).sort((a, b) => (b.trade === "market") - (a.trade === "market") || has(b, good) - has(a, good))[0] };
      return null;
    },
    buy(g, p) { if (has(p, g) < 1) return false; add(p, g, -1); return true; },
    eat(p) { for (const g in p.keeps) if (g !== "barrels" && has(p, g) >= .5) add(p, g, -.5); },
    tick(minutes) {
      for (const p of places) if (p.spec.alone) for (const g in p.spec.makes) if (has(p, g) < STORE) add(p, g, p.spec.alone * minutes);
      if (port) for (const g of imports) if (has(port, g) < STORE) add(port, g, BARGE * minutes);
    },
    says(p, pick) {
      const S = table.says, { takes, makes } = p.spec, short = one(takes, (g) => p.keeps[g] && has(p, g) < takes[g]), low = one(takes, (g) => p.keeps[g] && has(p, g) < 2);
      const good = one(makes, (g) => has(p, g) >= STORE) ?? one(makes, () => true), shelf = Object.keys(p.spec.keeps ?? {}).filter((g) => has(p, g) >= 1);
      const kind = short ? "short" : low ? "low" : !makes ? (shelf.length ? "sells" : "bare") : has(p, good) >= STORE ? "full" : "well";
      const about = short ?? low ?? good, list = shelf.map((g) => goods[g].say), text = pick(S[kind])
        .replace("{short}", goods[short ?? low]?.say).replace("{good}", goods[good]?.say).replace("{price}", about ? price(about) : "").replace("{stock}", Math.floor(has(p, good)))
        .replace("{list}", list.length > 1 ? list.slice(0, -1).join(", ") + " and " + list.at(-1) : list[0]);
      return text[0].toUpperCase() + text.slice(1);
    },
  };
}
