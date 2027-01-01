// THE START SCREEN: one page of dropdowns -- the age, its monument, the land, the climate it weathered in, the water -- each
// "random" until the traveller chooses. What is left random is drawn anew at every start, the world's seed too.
//   const choice = await askWorld({ ages, lands, climates, waters })
//     ages:     [{ key, name, monuments: [{ key, name }] }]      a monument chosen under a random age brings its age with it
//     lands:    [{ key, name, note, bare }]                      bare: rock, that has a climate of its own to choose
//     climates: [{ key, name, note }]    waters: [{ key, name, note }]
//   -> { seed, period, monument, land, climate, water }: keys, null where the seed decides
const el = (tag, attrs = {}, ...kids) => { const e = Object.assign(document.createElement(tag), attrs); e.append(...kids); return e; };
const any = (list) => list[Math.floor(Math.random() * list.length)];
export const newSeed = () => Math.floor(Math.random() * 2 ** 31) + 1;

export function askWorld({ ages, lands, climates, waters }) {
  const option = ({ key, name }) => el("option", { value: key, textContent: name }), random = () => el("option", { value: "", textContent: "Random" });
  const pick = (label, id) => { const list = el("select", { id: "setup-" + id }), note = el("small"); return { list, note, row: el("label", { htmlFor: list.id }, el("span", { textContent: label }), list, note) }; };
  const age = pick("Age", "age"), monument = pick("Monument", "monument"), land = pick("Land", "land"), climate = pick("Climate", "climate"), water = pick("Water", "water");
  const all = [age, monument, land, climate, water], find = (list, p) => list.find((q) => q.key === p.list.value);

  // the monuments of the age; of every age, sorted under them, while it is random
  function fillMonuments() {
    const was = monument.list.value, A = find(ages, age), of = (a) => a.monuments.map(option);
    monument.list.replaceChildren(random(), ...(A ? of(A) : ages.map((a) => { const g = el("optgroup", { label: a.name }); g.append(...a.monuments.map((m) => el("option", { value: m.key, textContent: m.name }))); return g; })));
    monument.list.value = !A || A.monuments.some((m) => m.key === was) ? was : "";
    if (monument.list.selectedIndex < 0) monument.list.value = "";
  }
  function tell() {
    const A = find(ages, age), M = monument.list.value, L = find(lands, land);
    age.note.textContent = A ? "its people, their dress, its houses, fields and trees" : M ? "the monument\u2019s own" : "any of " + ages.length;
    monument.note.textContent = M ? "the town grows round it; others stand in the country beyond" : `any of ${(A ? A.monuments : ages.flatMap((a) => a.monuments)).length}`;
    land.note.textContent = L?.note ?? "river country or bare rock";
    climate.list.disabled = !!L && !L.bare; climate.row.classList.toggle("off", climate.list.disabled);
    climate.note.textContent = climate.list.disabled ? "the age\u2019s own" : find(climates, climate)?.note ?? "for a land of rock";
    water.note.textContent = find(waters, water)?.note ?? "the river alone, a lake or a coast";
    again.style.visibility = all.some((p) => p.list.value) ? "visible" : "hidden";
  }
  const again = el("button", { type: "button", className: "again", textContent: "everything random" });
  const form = el("form", {}, ...all.map((p) => p.row), el("button", { className: "go", textContent: "Set out" }), again);
  const box = el("div", { id: "setup" }, el("h1", { textContent: "Bannerfield" }), el("p", { className: "sub", textContent: "Choose a world, or leave it to chance" }), form);
  age.list.append(random(), ...ages.map(option)); land.list.append(random(), ...lands.map(option)); climate.list.append(random(), ...climates.map(option)); water.list.append(random(), ...waters.map(option));
  fillMonuments(); tell();
  age.list.onchange = () => { fillMonuments(); tell(); };
  for (const p of [monument, land, climate, water]) p.list.onchange = tell;
  again.onclick = () => { for (const p of all) p.list.value = ""; fillMonuments(); tell(); form.querySelector(".go").focus(); };
  for (const k of ["keydown", "keyup"]) box.addEventListener(k, (e) => e.stopPropagation());   // (no key of these is the world's)
  document.body.append(box); form.querySelector(".go").focus();

  return new Promise((done) => {
    form.onsubmit = (e) => {
      e.preventDefault(); box.remove();
      const M = monument.list.value || null, A = find(ages, age) ?? (M && any(ages.filter((a) => a.monuments.some((m) => m.key === M))));
      // (the land drawn here: under the seed alone it is always the river's. As often that as all the rocks together)
      const L = find(lands, land) ?? (climate.list.value || Math.random() < .5 ? any(lands.filter((l) => l.bare)) : lands.find((l) => !l.bare));
      done({ seed: newSeed(), period: A?.key ?? null, monument: M, land: L.key, climate: L.bare ? climate.list.value || any(climates).key : null, water: water.list.value || null });
    };
  });
}
