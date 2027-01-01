// THE BEASTS' PANEL (2026-12-31, key 2): a mount to call up beside you, or a creature to be. The kinds are the asset's
// (assets/world/beasts.json); here only the sheet of paper they are written on, and what is chosen told on.
//
//   const beasts = createBeasts({ el, kinds, can, summon, become })
//     can(name) -> bool: the world has that species;  summon(kind), become(kind | null: yourself again)
//   beasts.toggle(on?), beasts.open, beasts.now = the kind you are (null: yourself)
export function createBeasts({ el, kinds, can, summon, become }) {
  const button = (say, act) => { const b = document.createElement("button"); b.textContent = say; b.onclick = () => { api.toggle(false); act(); }; return b; };
  const row = (title, items) => { const d = document.createElement("div"); d.append(Object.assign(document.createElement("i"), { textContent: title }), ...items); return d; };
  const side = (head, groups, act) => {
    const d = document.createElement("section");
    d.append(Object.assign(document.createElement("b"), { textContent: head }), ...Object.entries(groups).map(([title, list]) => [title, list.filter((k) => can(k.name))]).filter(([, list]) => list.length)
      .map(([title, list]) => row(title, list.map((k) => button(k.say ?? k.name, () => act(k))))));
    return d;
  };
  const again = button("Yourself again", () => become(null));
  const be = side("Be a creature", kinds.become, become);
  be.append(again);
  el.append(side("Call a mount", kinds.summon, summon), be);
  const api = {
    now: null, get open() { return el.style.display === "flex"; },
    toggle(on = !api.open) { again.style.display = api.now ? "" : "none"; el.style.display = on ? "flex" : "none"; },
  };
  return api;
}
