// AN ERA as the assets write it (2026-12-01): "-500-1900", "-800--146", "1960-today", "any" -> [from, to] in years
// (BC negative; "any", nothing or a word this does not read: always). Shared by the game (index.html: what a period sets out) and the checks that set a thing against a
// time: build/furnishcheck.mjs (an item in its house), build/periodcheck.mjs (a building in its period).
export const span = (e) => {
  if (!e || e === "any") return [-1e9, 1e9];
  const m = String(e).match(/^(-?\d+)-(-?\d+|today)$/);
  return m ? [+m[1], m[2] === "today" ? 3000 : +m[2]] : [-1e9, 1e9];
};
export const overlaps = (a, b) => { const [a0, a1] = span(a), [b0, b1] = span(b); return a1 >= b0 && a0 <= b1; };
