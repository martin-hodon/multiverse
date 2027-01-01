// THE LOADING SCREEN (index.html #loading: it stands in the page itself, so that it is there before a script is). Here: its bar,
// its lines, and when it goes.
//   const loading = createLoading({ wait })   wait: false -- gone the moment the world is ready (a page driven by a tool)
//   await loading.step("land")          the build begins this step (STEPS); a pause long enough for the page to be painted
//   loading.world(title, line)          what is being built, once that is known
//   loading.fail(html)                  what went wrong, on the screen; it stays
//   loading.leave(() => share, last)    the world runs: up until `share` (0..1, asked a few times a second) is 1, LONGEST s at most;
//                                       then `last()`, a promise: what is done just before the screen goes
//   loading.gone                        a promise: the screen is away
// The build holds the page's thread for seconds on end, so the bar is moved by the compositor alone: every step sets one
// transition, as long as the step is known to take, and it runs on while the thread is busy.
const STEPS = {   // its line, and the seconds it takes on a middling machine: the bar's shares are in proportion
  scripts: ["Unpacking the tools", 6], land: ["Raising the hills and cutting the river", 7.5], sites: ["Levelling the building sites", 2],
  ground: ["Laying the ground and the roads", 2.5], buildings: ["Raising the walls", 3], plants: ["Planting woods, fields and gardens", 7],
  people: ["Waking the people and their animals", 3], water: ["Letting in the water", 1.5], light: ["Lighting the scene", 3], country: ["Settling the country round about", 6],
};
const TIPS = [
  "Press 1 for the map: it leads you to what is still to be found.",   "Tab lists every control.", "In every town someone waits at the crossing with an errand for you.", "Y takes you on a tour flight over the sights.", "Click a horse to ride it; click again to dismount.", "R casts a fishing line from the bank -- strike when the float goes under.",
  "I turns the season, N brings the night, P changes the weather.", "The world goes on past the hills: follow a road and see where it leads.", "Click the church door's bell and the people come to church.",
  "X whistles up a dog; it fetches the stones you throw.", "F lets off fireworks. They are best after dark.", "The address keeps this world: share the link and a friend sees the same one.",
];
const LONGEST = 12, TIP = 5, FADE = .9;   // s

export function createLoading({ wait = true } = {}) {
  const box = document.getElementById("loading"), part = (c) => box.querySelector("." + c), bar = part("bar").firstElementChild, line = part("line"), tip = part("tip");
  const names = Object.keys(STEPS), total = names.reduce((s, k) => s + STEPS[k][1], 0), from = (k) => names.slice(0, names.indexOf(k)).reduce((s, q) => s + STEPS[q][1], 0) / total;
  let up = true, tipAt = -1e9, tipNo = Math.floor(Math.random() * TIPS.length), leave; const gone = new Promise((ok) => leave = ok);
  const run = (to, secs) => {   // the bar on its way to `to`, from wherever it is now
    if (bar.style.animation !== "none") { bar.style.transform = getComputedStyle(bar).transform; bar.style.animation = "none"; bar.getBoundingClientRect(); }   // (the page's own first stretch of it)
    bar.style.transition = `transform ${secs}s cubic-bezier(.25,.6,.5,1)`; bar.style.transform = `scaleX(${to})`;
  };
  const nextTip = () => { const t = performance.now() / 1000; if (t - tipAt < TIP) return; tipAt = t; tip.textContent = TIPS[tipNo++ % TIPS.length]; };
  const painted = () => new Promise((ok) => { setTimeout(ok, 120); requestAnimationFrame(() => setTimeout(ok, 0)); });   // (a hidden tab is never painted)
  const enter = (k) => { line.textContent = STEPS[k][0] + "\u2026"; nextTip(); };
  const quiet = (e) => { if (up) e.stopImmediatePropagation(); };   // (no key reaches a world that is not there to be seen)
  if (wait) for (const k of ["keydown", "keyup"]) addEventListener(k, quiet, true);
  const failed = (e) => api.fail(`The world could not be finished: ${String(e.error?.message ?? e.message ?? e.reason?.message ?? e.reason).replace(/[<&]/g, "")}`);
  addEventListener("error", failed); addEventListener("unhandledrejection", failed);
  function away() {
    up = false;
    for (const k of ["keydown", "keyup"]) removeEventListener(k, quiet, true);
    removeEventListener("error", failed); removeEventListener("unhandledrejection", failed);
    if (!wait) { box.remove(); return leave(); }
    run(1, .25); box.style.transition = `opacity ${FADE}s ease .25s`; box.style.opacity = 0; box.style.pointerEvents = "none";
    setTimeout(() => { box.remove(); leave(); }, (FADE + .3) * 1000);
  }
  const api = {
    gone,
    step(k) { enter(k); run(from(k) + STEPS[k][1] / total * .96, STEPS[k][1] * 1.2); return painted(); },
    world(title, text) { part("world").textContent = title; part("sights").textContent = text; },
    fail(html) { const e = part("wrong"); e.innerHTML = html; e.style.display = "block"; },
    leave(share, last = async () => {}) {
      if (!wait) return away();
      const t0 = performance.now(), a = from("country"); enter("country");
      const look = setInterval(() => {
        const s = share(), late = (performance.now() - t0) / 1000 / LONGEST; nextTip();
        if (s >= 1 || late >= 1) { clearInterval(look); last().finally(away); } else run(a + (1 - a) * Math.max(s, late) * .98, .5);
      }, 250);
    },
  };
  return api;
}
