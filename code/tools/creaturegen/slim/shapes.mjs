// The sculpt's shapes in a species' file, changed in the file's own text (its layout is by hand).
//   editShapes(text, f)     f(shape): the shape as it is to be (the same object: left alone, a new one: rewritten, null: taken out)
// Each element of the sculpt's `shape` list is found by where its braces open and close.
export function editShapes(text, f) {
  let i = text.indexOf("[", text.indexOf('"shape"', text.indexOf('"sculpt"'))) + 1, depth = 0, from = 0, quoted = false;
  const spans = [];
  for (; depth || text[i] !== "]"; i++) {
    const c = text[i];
    if (quoted) { if (c === "\\") i++; else if (c === '"') quoted = false; continue; }
    if (c === '"') quoted = true;
    else if (c === "{" || c === "[") { if (!depth++) from = i; }
    else if (c === "}" || c === "]") { if (!--depth) spans.push(text.slice(from, i + 1)); }
  }
  const first = text.indexOf(spans[0]), last = i - (text.slice(0, i).length - text.slice(0, i).trimEnd().length), rest = text.slice(first + spans[0].length);
  const between = rest.slice(0, rest.indexOf(spans[1]));   // (the comma and the line's end, as the list has them)
  const out = spans.flatMap((span) => { const s = JSON.parse(span), t = f(s); return t === null ? [] : t === s ? [span] : [one(t)]; });
  return text.slice(0, first) + out.join(between) + text.slice(last);
}
const one = (v) => (Array.isArray(v) ? `[${v.map(one).join(", ")}]` : v && typeof v === "object" ? `{${Object.entries(v).map(([k, x]) => `${JSON.stringify(k)}: ${one(x)}`).join(", ")}}` : JSON.stringify(v));
