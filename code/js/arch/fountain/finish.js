// A FOUNTAIN'S FINISH from its recipe (build.js): its stone, its trim, its metal and its paving, each { pattern, palette }.
const AS = { stone: { pattern: "stone/ashlar fine", palette: "limestone" }, trim: null, metal: { pattern: "stone/plaster", palette: "iron" }, rock: { pattern: "stone/rock face", palette: "travertine" },
             paving: { pattern: "floors/flagstones", palette: "stone" }, roof: { pattern: "stone/plaster", palette: "lead" }, wood: { pattern: "timber/planks", palette: "straw" } };
// which parts are of what (each name with its numbered fellows)
const OF = {
  paving: /^(paving|step)/, rock: /^(rock|rocks .*)$/, metal: /^(pipes|nozzles?|taps|hub|stem|finial)$/, wood: /^bamboo/, roof: /^(canopy roof|eaves)$/,
  trim: /^(basin coping|bowl \d+|stem \d+|capital|shaft|wall cornice|wall head|crown beast|beasts .*|masks|ball|pinecone|urn|lotus.*|plinth|spirelet|.* shafts|beam|posts|pedestals? ?\d*|figures.*)$/,
};
export function fountainFinish(doc) {
  const F = doc.fountain, of = (k) => ({ ...AS[k], ...(k === "trim" ? { ...AS.stone, ...F.stone } : {}), ...(k === "paving" ? F.paving && { ...(F.paving.pattern && { pattern: F.paving.pattern }), ...(F.paving.palette && { palette: F.paving.palette }) } : F[k]) });
  const names = doc.build ?? [], rules = Object.entries(OF).map(([k, re]) => ({ parts: names.filter((n) => re.test(n) && doc.parts[n].type !== "marker"), ...of(k) })).filter((r) => r.parts.length);
  return { name: doc.name, building: null, open: true, rules: [...rules, of("stone")] };
}
