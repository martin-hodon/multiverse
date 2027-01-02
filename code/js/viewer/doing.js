// WHAT A CREATURE ON THE STAND IS DOING WITH ITS HEAD AND MOUTH (assets.html, beside walk and fly): grazing, pecking, calling,
// yawning as the world has it (creatures/chewing.js), or its mouth held open by hand.
//   const D = createDoing({ host, pick, held });   // the bar's span, its select, its slider
//   D.show(an, { graze, peck })                     // a creature shown, as its asset says: only what it can do is offered (none: the span hidden)
//   D.update(dt)                                    // each frame, before the figures are
const AGAIN = { call: 1.1, yawn: 3.4 };              // (seconds a call or a yawn lasts, and as long a pause after it)
const LABELS = { graze: "grazing", peck: "pecking", call: "calling", yawn: "yawning", held: "mouth open" };

export function createDoing({ host, pick, held }) {
  let an = null, flags = {}, t = 0;
  const can = () => ({ graze: flags.graze > 0, peck: flags.peck > 0, call: !!an?.sculpted?.mouth, yawn: !!an?.sculpted?.mouth && !flags.peck, held: !!an?.sculpted?.mouth });
  let offered = "";
  const offer = () => {   // (its body comes a moment after it is shown, and with it what its mouth can do)
    const is = Object.entries(can()).filter(([, y]) => y).map(([k]) => k), key = is.join();
    if (key === offered) return;
    offered = key; const was = pick.value;
    pick.replaceChildren(new Option("at rest", ""), ...is.map((k) => new Option(LABELS[k], k)));
    pick.value = is.includes(was) ? was : ""; host.style.display = is.length ? "inline-flex" : "none"; held.style.display = pick.value === "held" ? "" : "none";
  };
  pick.onchange = () => { t = 0; held.style.display = pick.value === "held" ? "" : "none"; };
  return {
    get doing() { return pick.value; },
    set doing(k) { offer(); pick.value = k; pick.onchange(); },
    show(a, f = {}) { an = a; flags = f; t = 0; if (!an) { offered = ""; host.style.display = "none"; } },
    update(dt) {
      if (!an) return;
      offer(); t += dt;
      const k = pick.value, turn = AGAIN[k] ? t % (AGAIN[k] * 2) : 0;
      an.nodT = k === "graze" ? -flags.graze : 0;
      an.peck = k === "peck" ? flags.peck : 0;
      if (k === "call" && turn < dt) an.callS = AGAIN.call;
      an.mouthHeld = k === "held" ? +held.value : k === "yawn" ? Math.sin(Math.PI * Math.min(1, turn / AGAIN.yawn)) ** .6 : undefined;
    },
  };
}
